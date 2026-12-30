#include "RutaGeometryCamera.h"

#include "Components/InstancedStaticMeshComponent.h"
#include "ProceduralMeshComponent.h"

namespace
{
	/** @brief Genera más muestras cerca del camino y espacia las externas hasta el borde del valle.
	 * @param Half Semiextensión del terreno en cm.
	 * @param Dense Distancia desde el centro con paso uniforme, en cm.
	 * @return Coordenadas locales ordenadas de menor a mayor.
	 */
	TArray<double> AxisSamples(double Half, double Dense)
	{
		TArray<double> Positive;
		double Step = 180.;

		for (double D = 0.; D < Half; D += Step)
		{
			Positive.Add(D);

			if (D >= Dense)
			{
				Step = FMath::Min(Step * 1.15, 1250.);
			}

		}

		Positive.Add(Half);
		TArray<double> Axis;

		for (int32 I = Positive.Num() - 1; I > 0; --I)
		{
			Axis.Add(-Positive[I]);
		}

		Axis.Append(Positive);
		return Axis;
	}

	/** @brief Superficie sin física, generada al cargar y proyectada en los mismos materiales que la ruta. */
	struct FRutaPatch
	{
		TArray<FVector> Points;
		TArray<int32> Indices;
		TArray<FColor> Colors;

		/** @brief Añade una muestra de pasto en coordenadas físicas del mapa.
		 * @param Point Posición de la muestra.
		 * @param Color Tinte lineal compatible con M_Pintura.
		 */
		void Add(FVector Point, FColor Color)
		{
			Points.Add(Point);
			Colors.Add(Color);
		}

		/** @brief Crea los buffers de una sección que no necesita colisión ni actualizaciones de CPU.
		 * @param Mesh Componente del suelo.
		 * @param Index Sección del valle o de su cierre.
		 */
		void Upload(UProceduralMeshComponent& Mesh, int32 Index) const
		{
			TArray<FVector> Normals;
			Normals.Init(FVector::UpVector, Points.Num());
			Mesh.CreateMeshSection(Index, Points, Indices, Normals, {}, Colors, {}, false);
		}
	};
}

void ARutaGeometryCamera::PrepareSurface(UInstancedStaticMeshComponent* Floor)
{
	FlatFloor = Floor;
	ValleyCenter = Floor->Bounds.Origin;
	ValleyCenter.Z += Floor->Bounds.BoxExtent.Z;
	// El juego conserva la caja física del nivel. El margen de 2 cm evita que una
	// cuerda de la superficie curva atraviese las capas de pintura del asfalto.
	const FVector Base = ValleyCenter - FVector(0, 0, 2);
	const auto X = AxisSamples(Floor->Bounds.BoxExtent.X, 18400.);
	const auto Y = AxisSamples(Floor->Bounds.BoxExtent.Y, 6200.);
	const int32 Width = X.Num();
	const int32 Height = Y.Num();
	FRutaPatch Field;
	FRutaPatch Cap;
	FRandomStream Random(77);
	const FColor Grass(75, 106, 25);
	const FColor Fields[] = {FColor(60, 97, 31), FColor(117, 130, 40), FColor(89, 126, 39), FColor(123, 112, 38)};

	for (int32 J = 0; J < Height; ++J)
	{

		for (int32 I = 0; I < Width; ++I)
		{
			const double Outside = FMath::Max(FMath::Abs(X[I]) - 18500., FMath::Abs(Y[J]) - 7300.);
			const int32 Plot = (I / 5 + 3 * (J / 6)) % UE_ARRAY_COUNT(Fields);
			const FColor Tint = Outside > 0 ? Fields[Plot] : Grass;
			const int32 Variation = Random.RandRange(-3, 3);
			Field.Add(Base + FVector(X[I], Y[J], 0), FColor(Tint.R + Variation, Tint.G + Variation, Tint.B));

			if (I > 0 && J > 0)
			{
				const int32 K = J * Width + I;
				Field.Indices.Append({K - Width - 1, K - 1, K, K - Width - 1, K, K - Width});
			}

		}

	}

	// El punto omitido por la carta estereográfica está en el infinito. Prolongar
	// el perímetro hacia él en anillos evita un hueco en cualquier dirección de la esfera.
	TArray<FVector> Rim;

	for (int32 I = 0; I < Width - 1; ++I)
	{
		Rim.Add(Field.Points[I]);
	}

	for (int32 J = 0; J < Height - 1; ++J)
	{
		Rim.Add(Field.Points[(J + 1) * Width - 1]);
	}

	for (int32 I = Width - 1; I > 0; --I)
	{
		Rim.Add(Field.Points[(Height - 1) * Width + I]);
	}

	for (int32 J = Height - 1; J > 0; --J)
	{
		Rim.Add(Field.Points[J * Width]);
	}

	constexpr int32 Rings = 12;
	const int32 N = Rim.Num();

	for (int32 Ring = 0; Ring <= Rings; ++Ring)
	{
		const double Scale = FMath::Pow(1.4, double(Ring));

		for (int32 I = 0; I < N; ++I)
		{
			Cap.Add(Base + (Rim[I] - Base) * Scale, Fields[(I / 8 + Ring) % UE_ARRAY_COUNT(Fields)]);

			if (Ring > 0)
			{
				const int32 A = (Ring - 1) * N + I;
				const int32 B = (Ring - 1) * N + (I + 1) % N;
				Cap.Indices.Append({A, B, A + N, B, B + N, A + N});
			}

		}

	}

	for (int32 I = 1; I < N - 1; ++I)
	{
		Cap.Indices.Append({Rings * N, Rings * N + I, Rings * N + I + 1});
	}

	Surface = NewObject<UProceduralMeshComponent>(Floor->GetOwner());
	Surface->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Surface->SetCanEverAffectNavigation(false);
	Surface->SetCastShadow(false);
	Surface->SetVisibility(false);
	Field.Upload(*Surface, 0);
	Cap.Upload(*Surface, 1);
	Surface->SetMeshSectionVisible(1, false);
	Surface->SetMaterial(0, Floor->GetMaterial(0));
	Surface->SetMaterial(1, Floor->GetMaterial(0));
	Surface->RegisterComponent();
}
