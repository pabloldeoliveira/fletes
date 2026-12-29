#include "RutaTraffic.h"

#include "Algo/BinarySearch.h"
#include "Components/BoxComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr double HalfCarCm = 245;
	constexpr double GapCm = 105;
	constexpr double SightCm = 1900;
	constexpr float Braking = 600; // cm/s²
	constexpr float Acceleration = 320;
	constexpr double CmPerSecToKmh = .036;
}

bool FRutaLane::Build(const TArray<FVector>& Path)
{
	Points.Reset();
	Arc.Reset();

	if (Path.Num() < 3)
	{
		return false;
	}

	for (const FVector& P : Path)
	{

		if (Points.IsEmpty() || !P.Equals(Points.Last(), .01))
		{
			Arc.Add(Points.IsEmpty() ? 0 : Arc.Last() + FVector::Dist(P, Points.Last()));
			Points.Add(P);
		}

	}

	if (Points.Num() < 3)
	{
		return false;
	}

	if (!Points.Last().Equals(Points[0], .01))
	{
		Arc.Add(Arc.Last() + FVector::Dist(Points.Last(), Points[0]));
		const FVector Start = Points[0];
		Points.Add(Start);
	}

	return Arc.Last() > 2 * SightCm;
}

FVector FRutaLane::At(double Distance) const
{
	double S = FMath::Fmod(Distance, Arc.Last());

	if (S < 0)
	{
		S += Arc.Last();
	}

	const int32 I = FMath::Clamp(Algo::UpperBound(Arc, S), 1, Arc.Num() - 1);
	return FMath::Lerp(Points[I - 1], Points[I], (S - Arc[I - 1]) / (Arc[I] - Arc[I - 1]));
}

ARutaTraffic::ARutaTraffic()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PrePhysics;
	auto* Road = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Autopista"));
	SetRootComponent(Road);
	Road->SetMobility(EComponentMobility::Static);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Link(
	    TEXT("/Game/Ruta/Vial/Autopista/StaticMeshes/Autopista"));
	Road->SetStaticMesh(Link.Object);
	Road->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Road->SetCastShadow(false);
}

void ARutaTraffic::BeginPlay()
{
	Super::BeginPlay();
	// Los guardarraíles usan cajas simples. Los puntos llegan en pares del generador.

	for (int32 I = 1; I < Rails.Num(); I += 2)
	{
		const FVector Segment = Rails[I] - Rails[I - 1];
		auto* Rail = NewObject<UBoxComponent>(this);
		Rail->SetupAttachment(RootComponent);
		Rail->SetMobility(EComponentMobility::Static);
		Rail->InitBoxExtent(FVector(Segment.Size() * .5 + 6, 11, 42));
		Rail->SetRelativeLocationAndRotation((Rails[I] + Rails[I - 1]) * .5, Segment.Rotation());
		Rail->SetCollisionProfileName(TEXT("BlockAll"));
		Rail->SetGenerateOverlapEvents(false);
		Rail->RegisterComponent();
	}

	if (!Lanes[0].Build(Outbound) || !Lanes[1].Build(Inbound) || Fleet.IsEmpty())
	{
		SetActorTickEnabled(false);
		return;
	}

	for (int32 I = 0; I < Fleet.Num(); ++I)
	{

		if (!IsValid(Fleet[I]))
		{
			continue;
		}

		FRutaCar& Car = Cars.AddDefaulted_GetRef();
		Car.Lane = I % 2;
		const int32 Count = (Fleet.Num() + 1 - Car.Lane) / 2;
		Car.Distance = Lanes[Car.Lane].Arc.Last() * (I / 2 + .34) / Count;
		Car.Mesh = NewObject<UStaticMeshComponent>(this);
		Car.Mesh->SetMobility(EComponentMobility::Movable);
		Car.Mesh->SetStaticMesh(Fleet[I]);
		Car.Mesh->SetCollisionProfileName(TEXT("BlockAllDynamic"));
		Car.Mesh->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
		Car.Mesh->SetCanEverAffectNavigation(false);
		Car.Mesh->SetGenerateOverlapEvents(false);
		Place(Car);
		Car.Mesh->RegisterComponent();
	}

}

void ARutaTraffic::Place(FRutaCar& Car)
{
	const FRutaLane& Lane = Lanes[Car.Lane];
	const FVector Tangent = Lane.At(Car.Distance + 120) - Lane.At(Car.Distance - 120);
	Car.Mesh->SetWorldLocationAndRotation(Lane.At(Car.Distance), Tangent.Rotation());
}

double ARutaTraffic::Clearance(const FRutaCar& Car) const
{
	const FRutaLane& Lane = Lanes[Car.Lane];
	double Free = SightCm;

	for (const auto& Other : Cars)
	{

		if (&Other != &Car && Other.Lane == Car.Lane)
		{
			const double Delta = Other.Distance - Car.Distance;
			Free = FMath::Min(Free, (Delta < 0 ? Delta + Lane.Arc.Last() : Delta) - 2 * HalfCarCm - GapCm);
		}

	}

	// Barridos cortos siguen la curva sin detectar la fila del carril opuesto.
	FCollisionObjectQueryParams Targets;
	Targets.AddObjectTypesToQuery(ECC_Pawn);
	Targets.AddObjectTypesToQuery(ECC_Vehicle);
	const auto Probe = FCollisionShape::MakeBox(FVector(18, 100, 66));
	const FVector Lift(0, 0, 77);
	constexpr double SegmentCm = 475;
	const double Look = FMath::Min(Free + HalfCarCm + GapCm, Car.Speed * Car.Speed / (2 * Braking) + 780.);
	FVector Start = Lane.At(Car.Distance) + Lift;

	for (double D = 0; D < Look; D += SegmentCm)
	{
		const FVector End = Lane.At(Car.Distance + D + SegmentCm) + Lift;
		FHitResult Hit;

		if (GetWorld()->SweepSingleByObjectType(Hit, Start, End, (End - Start).Rotation().Quaternion(), Targets, Probe))
		{
			Free = FMath::Min(Free, D + Hit.Distance - HalfCarCm - GapCm);
			break;
		}

		Start = End;
	}

	return FMath::Max(0., Free);
}

void ARutaTraffic::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);

	for (auto& Car : Cars)
	{
		const auto& Lane = Lanes[Car.Lane];
		const double S = Car.Distance;
		const FVector A = Lane.At(S + 435) - Lane.At(S - 125);
		const FVector B = Lane.At(S + 995) - Lane.At(S + 435);
		const bool Bend = FVector::DotProduct(A.GetSafeNormal(), B.GetSafeNormal()) < .972;
		const double Free = Clearance(Car);
		const float Target = FMath::Min(FMath::Min(double(CruiseKmh), Bend ? 27. : 65.) / CmPerSecToKmh,
		                                FMath::Sqrt(2 * Braking * Free));
		Car.Speed =
		    FMath::FInterpConstantTo(Car.Speed, Target, DeltaSeconds, Car.Speed < Target ? Acceleration : Braking);
		const double Step = FMath::Min(Free, double(Car.Speed * DeltaSeconds));

		if (Step > 0)
		{
			Car.Distance = FMath::Fmod(S + Step, Lane.Arc.Last());
			Car.Travel += Step;
			Place(Car);
		}

	}

}

double ARutaTraffic::Headway(const FTransform& Truck) const
{
	double Ahead = 3000;

	for (const auto& Car : Cars)
	{
		const FVector Local = Truck.InverseTransformPosition(Car.Mesh->GetComponentLocation());

		if (Local.X > 0 && FMath::Abs(Local.Y) < 245)
		{
			Ahead = FMath::Min(Ahead, Local.X);
		}

	}

	return Ahead;
}

bool ARutaTraffic::Circulating() const
{

	if (Cars.Num() < 2 || Cars.Num() != Fleet.Num())
	{
		return false;
	}

	for (const auto& Car : Cars)
	{

		if (Car.Travel < 3500 || !Car.Mesh->GetComponentLocation().Equals(Lanes[Car.Lane].At(Car.Distance), 1.))
		{
			return false;
		}

	}

	return true;
}
