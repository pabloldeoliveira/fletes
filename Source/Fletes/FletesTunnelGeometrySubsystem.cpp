#include "FletesTunnelGeometrySubsystem.h"

#include "FletesHyperbolicView.h"
#include "Engine/Engine.h"
#include "Engine/TargetPoint.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogFletesGeometry, Log, All);

namespace
{
constexpr double TunnelHalfWidth = 670.0;
constexpr double TunnelCeiling = 465.0;
const FName TunnelTag(TEXT("FB_TunelV28"));

// East is the dirt road on the left in the map view ("Taller de Peter").
// Highway is the paved branch on the right. West leads back to the starting area.
enum EPortal : int32 { West, East, Highway };
using FGeometryChange = TOptional<EFletesTunnelProjection>;

struct FPortal
{
	FVector Center;
	FVector Outward;
};

struct FTunnel
{
	explicit FTunnel(const FVector& Junction)
	{
		// The V58 tunnel turns once between the west mouth and the central junction.
		const FVector WestApproach = FVector(4100, 1300, 0).GetSafeNormal();
		const FVector MainAxis = FVector(3800, 1800, 0).GetSafeNormal();
		const FVector South = FVector::CrossProduct(MainAxis, FVector::UpVector);
		Bend = Junction - 2900.0 * MainAxis;
		Portals[West] = { Bend - (2950.0 / WestApproach.X) * WestApproach, -WestApproach };
		Portals[East] = { Junction + 1050.0 * MainAxis, MainAxis };
		Portals[Highway] = { Junction + 1450.0 * South, South };
	}

	bool Contains(const FVector& Position, const FVector& Junction) const
	{
		if (Position.Z < Junction.Z - 20.0 || Position.Z > Junction.Z + TunnelCeiling)
		{
			return false;
		}

		const FVector Flat(Position.X, Position.Y, Junction.Z);
		return FMath::PointDistToSegmentSquared(Flat, Portals[West].Center, Bend) <= FMath::Square(TunnelHalfWidth + 12.0)
			|| FMath::PointDistToSegmentSquared(Flat, Bend, Portals[East].Center) <= FMath::Square(TunnelHalfWidth + 12.0)
			|| FMath::PointDistToSegmentSquared(Flat, Junction, Portals[Highway].Center) <= FMath::Square(TunnelHalfWidth + 12.0);
	}

	FGeometryChange Traverse(const FVector& From, const FVector& To, const FVector& Junction, int32& Entry) const
	{
		struct FCrossing
		{
			double Time;
			int32 Portal;
			bool bEntering;
		};
		TArray<FCrossing, TInlineAllocator<3>> Crossings;
		for (int32 Index = 0; Index < UE_ARRAY_COUNT(Portals); ++Index)
		{
			const FPortal& Portal = Portals[Index];
			const double Start = FVector::DotProduct(From - Portal.Center, Portal.Outward);
			const double End = FVector::DotProduct(To - Portal.Center, Portal.Outward);
			if ((Start > 0.0) == (End > 0.0))
			{
				continue;
			}

			const double Time = Start / (Start - End);
			const FVector LocalIntersection = FMath::Lerp(From, To, Time) - Portal.Center;
			if (LocalIntersection.SizeSquared2D() <= FMath::Square(TunnelHalfWidth)
				&& LocalIntersection.Z >= -20.0 && LocalIntersection.Z <= TunnelCeiling)
			{
				Crossings.Add({ Time, Index, End <= 0.0 });
			}
		}

		Crossings.Sort([](const FCrossing& A, const FCrossing& B) { return A.Time < B.Time; });
		FGeometryChange Change;
		for (const FCrossing& Crossing : Crossings)
		{
			if (Crossing.bEntering)
			{
				Entry = Crossing.Portal;
				continue;
			}
			if (Entry != INDEX_NONE && Entry != Crossing.Portal)
			{
				switch (Crossing.Portal)
				{
				case West: Change = EFletesTunnelProjection::Euclidean; break;
				case East: Change = EFletesTunnelProjection::Horosphere; break;
				case Highway: Change = EFletesTunnelProjection::Poincare; break;
				}
			}
			Entry = INDEX_NONE;
		}

		if (Entry != INDEX_NONE && !Contains(To, Junction))
		{
			Entry = INDEX_NONE;
		}
		return Change;
	}

	FPortal Portals[3];
	FVector Bend;
};
}

bool UFletesTunnelGeometrySubsystem::DoesSupportWorldType(EWorldType::Type WorldType) const
{
	return WorldType == EWorldType::Game || WorldType == EWorldType::PIE;
}

void UFletesTunnelGeometrySubsystem::OnWorldBeginPlay(UWorld& InWorld)
{
	Super::OnWorldBeginPlay(InWorld);
	for (TActorIterator<ATargetPoint> It(&InWorld); It; ++It)
	{
		if (It->ActorHasTag(TunnelTag))
		{
			Junction = It->GetActorLocation();
			bHasTunnel = true;
			break;
		}
	}
}

void UFletesTunnelGeometrySubsystem::Tick(float DeltaTime)
{
	Super::Tick(DeltaTime);
	if (!bHasTunnel)
	{
		return;
	}

	const APlayerController* Player = GetWorld()->GetFirstPlayerController();
	APawn* Pawn = Player ? Player->GetPawn() : nullptr;
	if (!Pawn || !Player->IsLocalController())
	{
		TrackedPawn.Reset();
		EntryPortal = INDEX_NONE;
		return;
	}

	const FVector Location = Pawn->GetActorLocation();
	if (Pawn != TrackedPawn.Get())
	{
		TrackedPawn = Pawn;
		PreviousLocation = Location;
		EntryPortal = INDEX_NONE;
		return;
	}

	// A respawn or travel cannot count as a tunnel crossing. A swept crossing
	// still works if a fast car moves across a portal between frames.
	if (FVector::DistSquared(PreviousLocation, Location) > FMath::Square(2200.0))
	{
		PreviousLocation = Location;
		EntryPortal = INDEX_NONE;
		return;
	}
	const FGeometryChange Change = FTunnel(Junction).Traverse(PreviousLocation, Location, Junction, EntryPortal);
	PreviousLocation = Location;
	if (Change.IsSet())
	{
		SetProjection(Change.GetValue());
	}
}

TStatId UFletesTunnelGeometrySubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UFletesTunnelGeometrySubsystem, STATGROUP_Tickables);
}

void UFletesTunnelGeometrySubsystem::OnWorldEndPlay(UWorld& InWorld)
{
	SetProjection(EFletesTunnelProjection::Euclidean);
	Super::OnWorldEndPlay(InWorld);
}

void UFletesTunnelGeometrySubsystem::SetProjection(EFletesTunnelProjection NewProjection)
{
	if (NewProjection == Projection)
	{
		return;
	}
	// The two branches subdivide different pieces. Restore the original render
	// state first even on a direct trip from one branch to the other.
	if (HyperbolicView)
	{
		HyperbolicView->Restore();
		HyperbolicView.Reset();
	}
	if (NewProjection != EFletesTunnelProjection::Euclidean)
	{
		HyperbolicView = FSceneViewExtensions::NewExtension<FFletesHyperbolicView>(GetWorld(), Junction.Z, NewProjection);
	}

	Projection = NewProjection;
	UE_LOG(LogFletesGeometry, Display, TEXT("Proyección del túnel = %s"),
		*UEnum::GetValueAsString(Projection));
}

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFletesTunnelGeometryTest, "Fletes.Tunnel.Geometry",
	EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FFletesTunnelGeometryTest::RunTest(const FString& Parameters)
{
	const FVector Center(11020, 3240, 0);
	const FFletesKleinProjection Projection{ Center, 10000.0 };
	TestTrue(TEXT("The camera is the fixed point"), Projection.Project(Center).Equals(Center));
	const FVector FarPoint = Center + FVector(20000, 0, 0);
	const FVector K = Projection.Project(FarPoint) - Center;
	TestTrue(TEXT("The far end of the road is inside the Klein ball"), K.Size() < Projection.EyeHeight);
	TestTrue(TEXT("At two radii the ground rises to 45 degrees"), K.Equals(FVector(20000, 0, 20000) / 3.0));
	const FVector Prop = Center + FVector(12400, 2700, 180);
	const FMatrix Local = Projection.LocalProjection(Prop);
	TestTrue(TEXT("The prop center matches the projected surface"), FVector(Local.TransformPosition(Prop)).Equals(Projection.Project(Prop)));
	const FVector Tangent = Projection.Project(Prop + FVector::ForwardVector) - Projection.Project(Prop - FVector::ForwardVector);
	TestTrue(TEXT("The differential matches the projected direction"), FVector(Local.TransformVector(FVector::ForwardVector)).Equals(Tangent * 0.5));
	TestTrue(TEXT("The projected normal is perpendicular to the surface"),
		FMath::IsNearlyZero(FVector::DotProduct(Projection.ProjectNormal(Prop, FVector::UpVector), Tangent), 1e-7));

	const FTunnel Tunnel(Center);
	const auto AtPortal = [&Tunnel](EPortal Portal, double Distance, double HeightAboveGround = 100.0)
	{
		return Tunnel.Portals[Portal].Center + Tunnel.Portals[Portal].Outward * Distance + FVector(0, 0, HeightAboveGround);
	};
	int32 Entry = INDEX_NONE;
	const auto Advance = [this, &Tunnel, &Center, &Entry](const TCHAR* Name, const FVector& A, const FVector& B, FGeometryChange Expected)
	{
		TestTrue(Name, Tunnel.Traverse(A, B, Center, Entry) == Expected);
	};
	Advance(TEXT("West entry waits"), AtPortal(West, 100), AtPortal(West, -100), {});
	Advance(TEXT("East exit activates hyperbolic geometry"), AtPortal(East, -100), AtPortal(East, 100), EFletesTunnelProjection::Horosphere);
	Advance(TEXT("East entry waits"), AtPortal(East, 100), AtPortal(East, -100), {});
	Advance(TEXT("West exit restores Euclidean geometry"), AtPortal(West, -100), AtPortal(West, 100), EFletesTunnelProjection::Euclidean);
	Advance(TEXT("Re-enter west"), AtPortal(West, 100), AtPortal(West, -100), {});
	Advance(TEXT("A U-turn does not switch geometry"), AtPortal(West, -100), AtPortal(West, 100), {});
	Advance(TEXT("Enter west again"), AtPortal(West, 100), AtPortal(West, -100), {});
	Advance(TEXT("The highway exit activates the disk"), AtPortal(Highway, -100), AtPortal(Highway, 100), EFletesTunnelProjection::Poincare);
	TestEqual(TEXT("The highway exit clears the entry"), Entry, INDEX_NONE);
	Advance(TEXT("Enter from highway"), AtPortal(Highway, 100), AtPortal(Highway, -100), {});
	Advance(TEXT("Turn around on highway"), AtPortal(Highway, -100), AtPortal(Highway, 100), {});
	Advance(TEXT("Return via highway"), AtPortal(Highway, 100), AtPortal(Highway, -100), {});
	Advance(TEXT("Highway to west restores the standard view"), AtPortal(West, -100), AtPortal(West, 100), EFletesTunnelProjection::Euclidean);
	Advance(TEXT("Travelling above the west roof does not count"), AtPortal(West, 100, 600), AtPortal(West, -100, 600), {});
	Advance(TEXT("East exit after bypassing does not count"), AtPortal(East, -100), AtPortal(East, 100), {});
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFletesPoincareTest, "Fletes.Tunnel.Poincare",
	EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FFletesPoincareTest::RunTest(const FString& Parameters)
{
	const FVector Origin(11020, 3240, 70);
	const double Radius = 2600;
	const FFletesPoincareProjection Disk{ Origin, Radius };
	TestTrue(TEXT("The center has unit scale"), Disk.LocalProjection(Origin).Equals(FMatrix::Identity));
	double Previous = 0.0;
	for (double D : { 0.01, 0.5, 1.0, 2.0, 4.0, 9.0 })
	{
		const FVector Point = Origin + FVector(Radius * D, 0, 0);
		const FVector P = Disk.Project(Point);
		const double Distance = FVector::Dist(P, Origin);
		TestTrue(TEXT("Every ground point stays level"), P.Z == Origin.Z);
		TestTrue(TEXT("Distance increases towards a finite horizon"), Distance > Previous && Distance < 2 * Radius);
		TestTrue(TEXT("The disk preserves radial hyperbolic distance"),
			FMath::IsNearlyEqual(FMath::Loge((2 * Radius + Distance) / (2 * Radius - Distance)), D, 1.e-8));
		const double LocalScale = 1.0 - FMath::Square(Distance / (2 * Radius));
		const FVector Top = Disk.Project(Point + FVector(0, 0, 300));
		TestTrue(TEXT("Height falls with the conformal scale"), FMath::IsNearlyEqual(Top.Z - Origin.Z, 300 * LocalScale));
		const FMatrix Prop = Disk.AssemblyProjection(Point);
		TestTrue(TEXT("Isolated props keep their proportions"), FMath::IsNearlyEqual(
			FVector(Prop.TransformVector(FVector::RightVector)).Size(), LocalScale));
		const FMatrix Hill = Disk.AssemblyProjection(Point, 4000);
		TestTrue(TEXT("The projected hill fits in the disk"), FVector::Dist2D(Origin,
			FVector(Hill.TransformPosition(Point + FVector(4000, 0, 0)))) <= 2 * Radius + 1.e-6);
		Previous = Distance;
	}

	const FVector Point = Origin + FVector(3500, -2300, 500);
	const FMatrix Local = Disk.LocalProjection(Point);
	FVector Projected, Normal;
	Disk.ProjectVertex(Point, FVector::UpVector, Projected, Normal);
	TestTrue(TEXT("The local transform and the surface agree"), FVector(Local.TransformPosition(Point)).Equals(Projected));
	for (const FVector& Axis : { FVector::ForwardVector, FVector::RightVector })
	{
		const FVector Tangent = (Disk.Project(Point + Axis) - Disk.Project(Point - Axis)) * 0.5;
		TestTrue(TEXT("The transformed tangent follows the surface"), FVector(Local.TransformVector(Axis)).Equals(Tangent, 1.e-6));
		TestTrue(TEXT("The normal is perpendicular"), FMath::IsNearlyZero(FVector::DotProduct(Normal, Tangent), 1.e-6));
	}
	return true;
}

IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFletesTunnelPlayTest, "Fletes.Tunnel.PlayableMap",
	EAutomationTestFlags::ClientContext | EAutomationTestFlags::ProductFilter)

bool FFletesTunnelPlayTest::RunTest(const FString& Parameters)
{
	UWorld* PlayWorld = nullptr;
	for (const FWorldContext& Context : GEngine->GetWorldContexts())
	{
		if (Context.WorldType == EWorldType::Game && Context.World() && Context.World()->HasBegunPlay())
		{
			PlayWorld = Context.World();
			break;
		}
	}
	if (!TestNotNull(TEXT("A game world is running"), PlayWorld))
	{
		return false;
	}
	UFletesTunnelGeometrySubsystem* Geometry = PlayWorld->GetSubsystem<UFletesTunnelGeometrySubsystem>();
	APlayerController* Player = PlayWorld->GetFirstPlayerController();
	APawn* Pawn = Player ? Player->GetPawn() : nullptr;
	if (!TestNotNull(TEXT("Geometry subsystem"), Geometry) || !TestNotNull(TEXT("Local player pawn"), Pawn))
	{
		return false;
	}

	const ATargetPoint* Marker = nullptr;
	for (TActorIterator<ATargetPoint> It(PlayWorld); It; ++It)
	{
		if (It->ActorHasTag(TunnelTag))
		{
			Marker = *It;
			break;
		}
	}
	if (!TestNotNull(TEXT("V58 tunnel marker in the map"), Marker))
	{
		return false;
	}

	const FVector Center = Marker->GetActorLocation();
	const FTunnel Tunnel(Center);
	const FVector AboveGround(0, 0, 125);
	const FVector WestOutside = Tunnel.Portals[West].Center + Tunnel.Portals[West].Outward * 110.0 + AboveGround;
	const FVector EastOutside = Tunnel.Portals[East].Center + Tunnel.Portals[East].Outward * 110.0 + AboveGround;
	const FVector Bend = Tunnel.Bend + AboveGround;
	const FVector Junction = Center + AboveGround;
	const FTransform OriginalPawn = Pawn->GetActorTransform();
	const auto Move = [Pawn, Geometry](const FVector& FlatLocation)
	{
		Pawn->SetActorLocation(FlatLocation, false, nullptr, ETeleportType::TeleportPhysics);
		Geometry->Tick(0.0f);
	};
	const auto Traverse = [&Move](const FVector& A, const FVector& B)
	{
		const int32 Steps = FMath::Max(1, FMath::CeilToInt(FVector::Dist(A, B) / 350.0));
		for (int32 Step = 1; Step <= Steps; ++Step)
		{
			Move(FMath::Lerp(A, B, static_cast<double>(Step) / Steps));
		}
	};
	const FVector Probe(44300, 18000, 0);
	const auto CheckGround = [this, PlayWorld, &Probe]()
	{
		FHitResult Hit;
		const bool bHit = PlayWorld->LineTraceSingleByChannel(Hit, Probe + FVector(0, 0, 12000),
			Probe - FVector(0, 0, 25000), ECC_Visibility);
		TestTrue(TEXT("The ground remains collidable"), bHit);
		if (bHit)
		{
			TestTrue(TEXT("Ground collision remains at its original height"), FMath::IsNearlyZero(Hit.ImpactPoint.Z, 2.0));
		}
	};

	Move(WestOutside);
	TestFalse(TEXT("The game starts in Euclidean space"), Geometry->IsHyperbolic());
	CheckGround();
	const FVector HighwayOutside = Tunnel.Portals[Highway].Center + Tunnel.Portals[Highway].Outward * 110.0 + AboveGround;
	Traverse(WestOutside, Bend);
	Traverse(Bend, Junction);
	Traverse(Junction, HighwayOutside);
	TestTrue(TEXT("Highway exit activates the disk"), Geometry->GetProjection() == EFletesTunnelProjection::Poincare);
	CheckGround();
	Traverse(HighwayOutside, Junction);
	Traverse(Junction, Bend);
	TestTrue(TEXT("Keep the disk until the return is complete"), Geometry->GetProjection() == EFletesTunnelProjection::Poincare);
	Traverse(Bend, WestOutside);
	TestFalse(TEXT("Returning from highway restores the standard view"), Geometry->IsHyperbolic());
	CheckGround();
	Traverse(WestOutside, Bend);
	Traverse(Bend, Junction);
	TestFalse(TEXT("Inside the tunnel the view is still Euclidean"), Geometry->IsHyperbolic());
	Traverse(Junction, EastOutside);
	TestTrue(TEXT("Workshop exit keeps the original projection"), Geometry->GetProjection() == EFletesTunnelProjection::Horosphere);
	TestTrue(TEXT("Projection does not move the player"), Pawn->GetActorLocation().Equals(EastOutside, 0.1));
	CheckGround();

	Traverse(EastOutside, Junction);
	Traverse(Junction, EastOutside);
	TestTrue(TEXT("A U-turn at the workshop exit keeps the projection"), Geometry->IsHyperbolic());
	Traverse(EastOutside, Junction);
	Traverse(Junction, HighwayOutside);
	TestTrue(TEXT("Workshop to highway switches to the disk"), Geometry->GetProjection() == EFletesTunnelProjection::Poincare);
	Traverse(HighwayOutside, Junction);
	Traverse(Junction, EastOutside);
	TestTrue(TEXT("Highway to workshop restores the original projection"), Geometry->GetProjection() == EFletesTunnelProjection::Horosphere);

	Traverse(EastOutside, Junction);
	Traverse(Junction, Bend);
	TestTrue(TEXT("The return journey keeps the projection until the exit"), Geometry->IsHyperbolic());
	Traverse(Bend, WestOutside);
	TestFalse(TEXT("Returning through the tunnel restores the standard view"), Geometry->IsHyperbolic());
	CheckGround();
	Pawn->SetActorTransform(OriginalPawn, false, nullptr, ETeleportType::TeleportPhysics);
	Geometry->Tick(0.0f);
	return true;
}
#endif
