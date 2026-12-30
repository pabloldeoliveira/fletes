#include "RutaGeometryCamera.h"

#include "RutaGame.h"
#include "RutaLevel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Misc/ConfigCacheIni.h"
#include "ProceduralMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr const TCHAR* ViewSection = TEXT("Fletes.Ruta.Vistas");
}

FRutaProjection FRutaProjection::FromEye(FVector Eye, FVector Center, double HyperbolicRadiusCm,
                                         double SphericalRadiusCm, float Hyperbolic, float Spherical)
{
	// El eje X sigue la dirección principal de la carretera. En el hiperboloide
	// la distancia longitudinal es una rapidez y la sección YZ tiene simetría radial.
	const double K = Hyperbolic / HyperbolicRadiusCm;
	const double Y = (Eye.Y - Center.Y) * K;
	const double Z = (Eye.Z - Center.Z) * K;
	const FVector4 Frame(Y, Z, FMath::Sqrt(1. + Y * Y + Z * Z), K > 1.e-7 ? K : 0.);

	// S³ en coordenadas estereográficas. El origen está debajo del valle para que
	// el polo opuesto al ojo quede siempre bajo tierra. La superficie cierra por arriba.
	const FVector LocalEye = Eye - Center + FVector::UpVector * (1.5 * SphericalRadiusCm);
	const FVector Sphere = LocalEye / (4. * FMath::Square(SphericalRadiusCm) + LocalEye.SizeSquared());
	return {Eye, Sphere * Spherical, Frame};
}

FVector FRutaProjection::Project(const FVector& Point) const
{
	FVector D = Point - Eye;

	if (Frame.W > 0.)
	{
		// Llevar el ojo al origen con una transformación de Lorentz y proyectar en la
		// bola de Poincaré. Ancho y alto se reducen juntos siguiendo la misma geodésica.
		const FVector2D Observer(Frame.X, Frame.Y);
		const FVector2D YZ = Observer + FVector2D(D.Y, D.Z) * Frame.W;
		const double A = FMath::Sqrt(1. + YZ.SizeSquared());
		const double P = FMath::Exp(FMath::Clamp(D.X * Frame.W, -30., 30.));
		const double Time = .5 * A * (P + 1. / P);
		const double X = .5 * A * (P - 1. / P);
		const double Dot = FVector2D::DotProduct(Observer, YZ);
		const FVector2D Local = YZ + Observer * (Dot / (1. + Frame.Z) - Time);
		const double LocalTime = Frame.Z * Time - Dot;
		D = FVector(X, Local.X, Local.Y) * (2. / (Frame.W * (1. + LocalTime)));
	}

	const double D2 = D.SizeSquared();
	const double Denominator = 1. + 2. * FVector::DotProduct(Shift, D) + Shift.SizeSquared() * D2;
	return Eye + (D + Shift * D2) / FMath::Max(Denominator, 1.e-6);
}

FVector2D FRutaLens::Sample(FVector2D Point, double Amount)
{
	const double X = Point.X, Y = Point.Y;
	return {X - Amount * (1 - X * X) * X, Y - Amount * (1 - Y * Y) * (.9 * X * X + .38 * Y)};
}

FVector2D FRutaLens::Display(FVector2D Source, double Amount)
{

	if (Amount == 0 || FMath::Abs(Source.X) > 1 || FMath::Abs(Source.Y) > 1)
	{
		return Source;
	}

	// Con intensidad <= 0,35 ambos ejes son monótonos. Resolver X primero porque Y depende de X.
	// 16 pasos por eje dan un error inferior a un décimo de píxel en 4K.
	FVector2D Result = Source;

	for (int32 Axis = 0; Axis < 2; ++Axis)
	{
		double Low = -1, High = 1;

		for (int32 Step = 0; Step < 16; ++Step)
		{
			Result[Axis] = (Low + High) * .5;

			if (Sample(Result, Amount)[Axis] < Source[Axis])
			{
				Low = Result[Axis];
			}
			else
			{
				High = Result[Axis];
			}

		}

	}

	return Result;
}

ARutaGeometryCamera::ARutaGeometryCamera()
{
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Lens(TEXT("/Game/Ruta/Geometria/M_VistaCurva"));
	Material = Lens.Object;
	static ConstructorHelpers::FObjectFinder<UMaterialParameterCollection> Parameters(
	    TEXT("/Game/Ruta/Geometria/MPC_Proyeccion"));
	Projection = Parameters.Object;
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Signs(TEXT("/Game/Ruta/Geometria/M_Carteles"));
	Lettering = Signs.Object;
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Plain(TEXT("/Game/Ruta/M_Pintura"));
	Paint = Plain.Object;
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Landscape(
	    TEXT("/Game/Ruta/Geometria/MI_PaisajeCurvo"));
	CurvedPaint = Landscape.Object;
}

void ARutaGeometryCamera::BeginPlay()
{
	Super::BeginPlay();

	if (!FParse::Param(FCommandLine::Get(), TEXT("RutaCheck")))
	{
		GConfig->GetBool(ViewSection, TEXT("HiperbolicaOriginal"), bHyperbolicLens, GGameUserSettingsIni);
		GConfig->GetBool(ViewSection, TEXT("EsfericaOriginal"), bSphericalLens, GGameUserSettingsIni);
	}

	for (TActorIterator<ARutaScenery> It(GetWorld()); It; ++It)
	{
		auto* Floor = It->Instances.Get();

		if (Floor && Floor->GetStaticMesh() &&
		    Floor->GetStaticMesh()->GetPathName() == TEXT("/Game/Ruta/Modelos/Suelo/StaticMeshes/Suelo.Suelo"))
		{
			PrepareSurface(Floor);
			break;
		}

	}

	// Vincular una sola vez los textos del nivel que usan el material predeterminado de Unreal.

	if (Lettering)
	{

		for (TActorIterator<AActor> It(GetWorld()); It; ++It)
		{
			TInlineComponentArray<UTextRenderComponent*> Signs(*It);

			for (auto* Sign : Signs)
			{

				if (Sign->GetMaterial(0) == GetDefault<UTextRenderComponent>()->GetMaterial(0))
				{
					Sign->SetTextMaterial(Lettering);
					ProjectedSigns.Add(Sign);
				}

			}

		}

	}

	auto* State = GetWorld()->GetSubsystem<URutaGeometry>();
	State->OnGeometryChanged.AddDynamic(this, &ARutaGeometryCamera::OnChanged);
	OnChanged(ERutaGeometry::Euclidean, State->Current());
}

void ARutaGeometryCamera::EndPlay(const EEndPlayReason::Type Reason)
{
	UpdateWorldView(FVector::ZeroVector, {});

	if (IsValid(Surface))
	{
		Surface->DestroyComponent();
	}

	if (auto* State = GetWorld()->GetSubsystem<URutaGeometry>())
	{
		State->OnGeometryChanged.RemoveDynamic(this, &ARutaGeometryCamera::OnChanged);
	}

	Super::EndPlay(Reason);
}

FRutaViewWeights ARutaGeometryCamera::Interpolated() const
{

	if (TransitionSeconds <= 0 || GetWorld()->GetTimeSeconds() >= StartedAt + TransitionSeconds)
	{
		return Target;
	}

	const float T = FMath::Clamp(float((GetWorld()->GetTimeSeconds() - StartedAt) / TransitionSeconds), 0.f, 1.f);
	const float Alpha = T * T * (3 - 2 * T);
	return {FMath::Lerp(Initial.Lens, Target.Lens, Alpha), FMath::Lerp(Initial.Hyperbolic, Target.Hyperbolic, Alpha),
	        FMath::Lerp(Initial.Spherical, Target.Spherical, Alpha)};
}

bool ARutaGeometryCamera::UsesAlternative(ERutaGeometry Mode) const
{
	return (Mode == ERutaGeometry::Hyperbolic && bHyperbolicLens) ||
	       (Mode == ERutaGeometry::Spherical && bSphericalLens);
}

void ARutaGeometryCamera::ToggleVariant(ERutaGeometry Mode)
{

	if (Mode != ERutaGeometry::Hyperbolic && Mode != ERutaGeometry::Spherical)
	{
		return;
	}

	const bool bHyperbolic = Mode == ERutaGeometry::Hyperbolic;
	bool& Lens = bHyperbolic ? bHyperbolicLens : bSphericalLens;
	Lens = !Lens;

	if (!FParse::Param(FCommandLine::Get(), TEXT("RutaCheck")))
	{
		GConfig->SetBool(ViewSection, bHyperbolic ? TEXT("HiperbolicaOriginal") : TEXT("EsfericaOriginal"), Lens,
		                 GGameUserSettingsIni);
		GConfig->Flush(false, GGameUserSettingsIni);
	}

	if (GetWorld()->GetSubsystem<URutaGeometry>()->Current() == Mode)
	{
		OnChanged(Mode, Mode);
	}

}

void ARutaGeometryCamera::OnChanged(ERutaGeometry Previous, ERutaGeometry Current)
{
	Initial = Interpolated();
	StartedAt = GetWorld()->GetTimeSeconds();
	const float Limit = FMath::Clamp(Strength, 0.f, .35f);

	switch (Current)
	{
	case ERutaGeometry::Spherical:
		Target = bSphericalLens ? FRutaViewWeights{Limit, 0, 0} : FRutaViewWeights{0, 0, 1};
		break;
	case ERutaGeometry::Hyperbolic:
		Target = bHyperbolicLens ? FRutaViewWeights{-Limit, 0, 0} : FRutaViewWeights{0, 1, 0};
		break;
	default:
		Target = {};
		break;
	}

}

bool ARutaGeometryCamera::IsClosed() const
{
	return IsValid(Surface) && Surface->IsVisible() && Surface->IsMeshSectionVisible(1);
}

void ARutaGeometryCamera::UpdateVisibilityBounds(bool Active)
{

	if (!Paint || !CurvedPaint)
	{
		return;
	}

	// Al primer cruce ya existen los autos del tráfico y la escenografía del nivel.
	// El casquete no usa este material porque alcanza el infinito de la carta esférica.

	if (Active && ProjectedScenery.IsEmpty())
	{

		for (TActorIterator<AActor> It(GetWorld()); It; ++It)
		{
			TInlineComponentArray<UStaticMeshComponent*> Meshes(*It);

			for (auto* Mesh : Meshes)
			{

				if (Mesh != FlatFloor.Get() && Mesh->GetStaticMesh() && Mesh->GetMaterial(0) == Paint)
				{
					ProjectedScenery.Add(Mesh);
				}

			}

		}

	}

	// El margen de desplazamiento del material llega a la GPU por instancia.
	// Conservar la pintura personalizada si el jugador la cambió durante el viaje.
	auto* Previous = Active ? Paint.Get() : CurvedPaint.Get();
	auto* Next = Active ? CurvedPaint.Get() : Paint.Get();

	for (const auto& Ref : ProjectedScenery)
	{

		if (auto* Mesh = Ref.Get(); Mesh && Mesh->GetMaterial(0) == Previous)
		{
			Mesh->SetMaterial(0, Next);
		}

	}

	for (const auto& Ref : ProjectedSigns)
	{

		if (auto* Sign = Ref.Get())
		{
			Sign->UpdateOcclusionBoundsSlack(Active && FlatFloor.IsValid() ? FlatFloor->Bounds.SphereRadius : 0.f);
		}

	}

}

void ARutaGeometryCamera::UpdateWorldView(FVector Eye, FRutaViewWeights Weights)
{
	const bool bActive = Weights.Hyperbolic > 0 || Weights.Spherical > 0;
	const bool bWasActive = Applied.Hyperbolic > 0 || Applied.Spherical > 0;

	if (!Projection || (!bActive && !bWasActive))
	{
		return;
	}

	auto* Shared = GetWorld()->GetParameterCollectionInstance(Projection);
	static const FName EyeName(TEXT("Disco"));
	static const FName FrameName(TEXT("MarcoHiperbolico"));
	static const FName ShiftName(TEXT("Curvatura3D"));
	const FRutaProjection ViewFrame = FRutaProjection::FromEye(Eye, ValleyCenter, HyperbolicRadiusCm, SphericalRadiusCm,
	                                                           Weights.Hyperbolic, Weights.Spherical);
	const auto& B = ViewFrame.Shift;
	const auto& H = ViewFrame.Frame;

	if (!Shared || !Shared->SetVectorParameterValue(FrameName, FLinearColor(H.X, H.Y, H.Z, H.W)) ||
	    !Shared->SetVectorParameterValue(ShiftName, FLinearColor(B.X, B.Y, B.Z, 0.f)) ||
	    !Shared->SetVectorParameterValue(EyeName, FLinearColor(Eye.X, Eye.Y, Eye.Z, bActive ? 1.f : 0.f)))
	{
		return;
	}

	AppliedView = ViewFrame;

	if (bActive != bWasActive)
	{

		if (FlatFloor.IsValid() && IsValid(Surface))
		{
			FlatFloor->SetVisibility(!bActive);
			Surface->SetVisibility(bActive);
		}

		UpdateVisibilityBounds(bActive);
	}

	// El casquete de cierre sólo existe en S³. Cerca del plano el polo aún queda fuera del mapa.

	if (IsValid(Surface) && (Weights.Spherical >= .25f) != (Applied.Spherical >= .25f))
	{
		Surface->SetMeshSectionVisible(1, Weights.Spherical >= .25f);
	}

	Applied.Hyperbolic = Weights.Hyperbolic;
	Applied.Spherical = Weights.Spherical;
}

void ARutaGeometryCamera::ApplyCameraModifiers(float DeltaTime, FMinimalViewInfo& InOutPOV)
{
	Super::ApplyCameraModifiers(DeltaTime, InOutPOV);
	const auto* Player = Cast<ARutaController>(GetOwningPlayerController());
	const bool bPlaying = Player && !Player->Selecting() && !Player->Painting();
	const FRutaViewWeights Weights = bPlaying ? Interpolated() : FRutaViewWeights{};
	UpdateWorldView(InOutPOV.Location, Weights);

	if (bPlaying)
	{
		InOutPOV.Rotation.Pitch += Player->UpwardLook();
	}

	const float Curve = Weights.Lens;

	if (FMath::IsNearlyZero(Curve) || !Material)
	{
		Applied.Lens = 0;
		return;
	}

	if (!Instance)
	{
		Instance = UMaterialInstanceDynamic::Create(Material, this);
		Pass.WeightedBlendables.Array.Emplace(1.f, Instance.Get());
	}

	if (Curve != Applied.Lens)
	{
		Instance->SetScalarParameterValue(TEXT("Curvatura"), Curve);
		Applied.Lens = Curve;
	}

	AddCachedPPBlend(Pass, 1.f);
}
