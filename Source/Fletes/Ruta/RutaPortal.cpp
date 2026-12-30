#include "RutaPortal.h"

#include "Engine/World.h"

URutaPortal::URutaPortal()
{
	SetMobility(EComponentMobility::Static);
	SetCollisionEnabled(ECollisionEnabled::NoCollision);
	SetGenerateOverlapEvents(false);
	SetCanEverAffectNavigation(false);
	SetHiddenInGame(true);
	ShapeColor = FColor(24, 208, 189);
	InitBoxExtent(FVector(10, 765, 290));
}

void URutaPortal::BeginPlay()
{
	Super::BeginPlay();
	GetWorld()->GetSubsystem<URutaGeometry>()->RegisterPortal(this);
}

void URutaPortal::EndPlay(const EEndPlayReason::Type Reason)
{

	if (auto* Geometry = GetWorld()->GetSubsystem<URutaGeometry>())
	{
		Geometry->UnregisterPortal(this);
	}

	Super::EndPlay(Reason);
}

TOptional<double> URutaPortal::Intersect(const FVector& From, const FVector& To, const FVector& HalfSize)
{
	// Asignar el plano al exterior evita contar dos veces una parada justo en el umbral.

	if ((From.X < 0) == (To.X < 0))
	{
		return {};
	}

	const double Time = From.X / (From.X - To.X);
	const FVector Hit = FMath::Lerp(From, To, Time);

	if (FMath::Abs(Hit.Y) > HalfSize.Y || FMath::Abs(Hit.Z) > HalfSize.Z)
	{
		return {};
	}

	return Time;
}
