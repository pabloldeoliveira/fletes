#include "RutaGeometry.h"

#include "RutaPortal.h"
#include "GameFramework/Actor.h"

namespace
{
	/** @brief Cruce pendiente de procesar en un segmento con una o más bocas. */
	struct FRutaCrossing
	{
		double Time;
		TWeakObjectPtr<URutaPortal> Gate;
		bool bEntering;
	};
	// Un salto de más de 20 m en un solo cuadro equivale a una reubicación en este prototipo.
	constexpr double MaxStepCm = 2000;
}

bool URutaGeometry::SetGeometry(ERutaGeometry Mode)
{

	if (Active == Mode || !StaticEnum<ERutaGeometry>()->IsValidEnumValue(static_cast<int64>(Mode)) ||
	    Mode > ERutaGeometry::Spherical)
	{
		return false;
	}

	const ERutaGeometry Previous = Active;
	Active = Mode;
	UE_LOG(LogTemp, Display, TEXT("RUTA_GEOMETRIA %s -> %s"), *UEnum::GetValueAsString(Previous),
	       *UEnum::GetValueAsString(Mode));
	OnGeometryChanged.Broadcast(Previous, Active);
	return true;
}

void URutaGeometry::RegisterPortal(URutaPortal* Gate)
{
	Gates.AddUnique(Gate);
}

void URutaGeometry::UnregisterPortal(URutaPortal* Gate)
{
	Gates.Remove(Gate);

	if (Entry.Get() == Gate)
	{
		Entry.Reset();
	}

}

void URutaGeometry::ForgetPath()
{
	Entry.Reset();
	PreviousLocation.Reset();
}

void URutaGeometry::Observe(const FVector& Location)
{
	const FVector From = PreviousLocation.Get(Location);
	PreviousLocation = Location;

	if (FVector::DistSquared(From, Location) > FMath::Square(MaxStepCm))
	{
		Entry.Reset();
		return;
	}

	if (From == Location || Gates.IsEmpty())
	{
		return;
	}

	TArray<FRutaCrossing, TInlineAllocator<4>> Hits;
	const FBox Sweep(From.ComponentMin(Location), From.ComponentMax(Location));

	for (const auto& WeakGate : Gates)
	{
		const auto* Gate = WeakGate.Get();

		if (!Gate || !Gate->Bounds.GetBox().Intersect(Sweep))
		{
			continue;
		}

		const FTransform& Frame = Gate->GetComponentTransform();
		const FVector A = Frame.InverseTransformPosition(From);
		const FVector B = Frame.InverseTransformPosition(Location);
		const auto Hit = URutaPortal::Intersect(A, B, Gate->GetUnscaledBoxExtent());

		if (Hit.IsSet())
		{
			Hits.Add({Hit.GetValue(), WeakGate, B.X < 0});
		}

	}

	Hits.Sort([](const FRutaCrossing& A, const FRutaCrossing& B) { return A.Time < B.Time; });

	for (const FRutaCrossing& Hit : Hits)
	{
		auto* Gate = Hit.Gate.Get();

		if (!Gate)
		{
			continue;
		}

		if (Hit.bEntering)
		{
			Entry = Gate;
			continue;
		}

		const auto* Start = Entry.Get();
		Entry.Reset();

		if (Start && Start != Gate && Start->GetOwner() == Gate->GetOwner() && Gate->bChangeOnExit)
		{
			SetGeometry(Gate->Destination);
		}

	}

}
