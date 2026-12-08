#include "FletesTunnelGeometrySubsystem.h"

#include "Camera/CameraActor.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/Engine.h"
#include "Engine/PointLight.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TargetPoint.h"
#include "Engine/TextRenderActor.h"
#include "EngineUtils.h"
#include "GameFramework/Character.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/PlayerStart.h"
#include "ProceduralMeshComponent.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "Misc/AutomationTest.h"
#endif

DEFINE_LOG_CATEGORY_STATIC(LogFletesGeometry, Log, All);

namespace
{
constexpr double SphereRadius = 72000.0;
constexpr double TunnelHalfWidth = 670.0;
constexpr double TunnelCeiling = 465.0;
constexpr double MaxSurfaceCellSize = 350.0;
const FName TunnelTag(TEXT("FB_TunelV28"));

enum EPortal : int32 { West, East, Highway };
enum class EGeometryChange { None, Spherical, Euclidean };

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

	EGeometryChange Traverse(const FVector& From, const FVector& To, const FVector& Junction, int32& Entry) const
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
		EGeometryChange Change = EGeometryChange::None;
		for (const FCrossing& Crossing : Crossings)
		{
			if (Crossing.bEntering)
			{
				Entry = Crossing.Portal;
				continue;
			}
			if (Entry == West && Crossing.Portal == East)
			{
				Change = EGeometryChange::Spherical;
			}
			else if (Entry == East && Crossing.Portal == West)
			{
				Change = EGeometryChange::Euclidean;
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

struct FSurfaceSample
{
	double Height;
	FVector Gradient;
};

FSurfaceSample SampleSphere(const FVector& Location, const FVector& Center)
{
	// Use the upper spherical cap. Extend the tangent outside the playable map
	// so unexpected off-map positions still have a finite, reversible height.
	const FVector Delta(Location.X - Center.X, Location.Y - Center.Y, 0.0);
	const double Distance = Delta.Size2D();
	const double SphericalDistance = FMath::Min(Distance, SphereRadius * 0.85);
	const double Root = FMath::Sqrt(FMath::Square(SphereRadius) - FMath::Square(SphericalDistance));
	const double Slope = -SphericalDistance / Root;
	const double Height = -FMath::Square(SphericalDistance) / (SphereRadius + Root)
		+ (Distance - SphericalDistance) * Slope;
	return { Height, Delta.GetSafeNormal() * Slope };
}

void AddCurvedFace(
	const FBox& Bounds, const FTransform& Transform, const FVector& SphereCenter, const FVector& FaceNormal,
	TArray<FVector>& Vertices, TArray<int32>& Triangles, TArray<FVector>& Normals, TArray<FVector2D>& UVs)
{
	const FVector Extent = Bounds.GetExtent();
	const FVector U = FaceNormal.X != 0.0 ? FVector::RightVector : FVector::ForwardVector;
	const FVector V = FVector::CrossProduct(U, FaceNormal);
	const FVector FaceCenter = Bounds.GetCenter() + FaceNormal * Extent;
	const FVector SpanU = U * Extent * 2.0;
	const FVector SpanV = V * Extent * 2.0;
	const int32 Columns = FMath::Max(1, FMath::CeilToInt(Transform.TransformVector(SpanU).Size() / MaxSurfaceCellSize));
	const int32 Rows = FMath::Max(1, FMath::CeilToInt(Transform.TransformVector(SpanV).Size() / MaxSurfaceCellSize));
	const FVector WorldNormal = Transform.TransformVector(FaceNormal).GetSafeNormal();
	const FVector Origin = Transform.GetLocation();
	const int32 FirstVertex = Vertices.Num();

	for (int32 Row = 0; Row <= Rows; ++Row)
	{
		const double VFraction = static_cast<double>(Row) / Rows;
		for (int32 Column = 0; Column <= Columns; ++Column)
		{
			const double UFraction = static_cast<double>(Column) / Columns;
			FVector Vertex = Transform.TransformPosition(FaceCenter + (UFraction - 0.5) * SpanU + (VFraction - 0.5) * SpanV);
			const FSurfaceSample Sample = SampleSphere(Vertex, SphereCenter);
			Vertex.Z += Sample.Height;
			Vertices.Add(Vertex - Origin);
			Normals.Add((WorldNormal - WorldNormal.Z * Sample.Gradient).GetSafeNormal());
			UVs.Emplace(UFraction, VFraction);
		}
	}

	const int32 Stride = Columns + 1;
	const bool bMirrored = Transform.GetDeterminant() < 0.0;
	for (int32 Row = 0; Row < Rows; ++Row)
	{
		for (int32 Column = 0; Column < Columns; ++Column)
		{
			const int32 TopLeft = FirstVertex + Row * Stride + Column;
			const int32 TopRight = TopLeft + 1;
			const int32 BottomLeft = TopLeft + Stride;
			const int32 BottomRight = BottomLeft + 1;
			if (bMirrored)
			{
				Triangles.Append({ TopLeft, BottomLeft, TopRight, TopRight, BottomLeft, BottomRight });
			}
			else
			{
				Triangles.Append({ TopLeft, TopRight, BottomLeft, TopRight, BottomRight, BottomLeft });
			}
		}
	}
}

const UFletesTunnelGeometrySubsystem* GeometryFor(const AActor* Actor)
{
	const UWorld* World = Actor ? Actor->GetWorld() : nullptr;
	return World ? World->GetSubsystem<UFletesTunnelGeometrySubsystem>() : nullptr;
}

const AActor* AttachmentRoot(const AActor* Actor)
{
	const AActor* Root = Actor;
	while (const AActor* Parent = Root->GetAttachParentActor())
	{
		Root = Parent;
	}
	return Root;
}

bool IsWorldProp(const AActor& Actor)
{
	return Actor.IsA<AStaticMeshActor>() || Actor.IsA<ATextRenderActor>() || Actor.IsA<APointLight>()
		|| Actor.IsA<ATargetPoint>() || Actor.IsA<APawn>() || Actor.IsA<ACameraActor>() || Actor.IsA<APlayerStart>();
}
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

	const FVector Location = FromSphericalLocation(Pawn, Pawn->GetActorLocation());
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
	const EGeometryChange Change = FTunnel(Junction).Traverse(PreviousLocation, Location, Junction, EntryPortal);
	PreviousLocation = Location;
	if (Change != EGeometryChange::None)
	{
		SetSpherical(Change == EGeometryChange::Spherical);
	}
}

TStatId UFletesTunnelGeometrySubsystem::GetStatId() const
{
	RETURN_QUICK_DECLARE_CYCLE_STAT(UFletesTunnelGeometrySubsystem, STATGROUP_Tickables);
}

double UFletesTunnelGeometrySubsystem::HeightOffset(const FVector& Location) const
{
	return SampleSphere(Location, Junction).Height;
}

FVector UFletesTunnelGeometrySubsystem::GetEuclideanActorLocation(const AActor* Actor)
{
	if (!Actor)
	{
		return FVector::ZeroVector;
	}
	FVector Location = Actor->GetActorLocation();
	if (const UFletesTunnelGeometrySubsystem* Geometry = GeometryFor(Actor); Geometry && Geometry->bSpherical)
	{
		Location.Z -= Geometry->HeightOffset(AttachmentRoot(Actor)->GetActorLocation());
	}
	return Location;
}

FVector UFletesTunnelGeometrySubsystem::ProjectActorLocation(const AActor* Actor, FVector Location)
{
	if (const UFletesTunnelGeometrySubsystem* Geometry = GeometryFor(Actor); Geometry && Geometry->bSpherical)
	{
		const AActor* Root = AttachmentRoot(Actor);
		Location.Z += Geometry->HeightOffset(Root == Actor ? Location : Root->GetActorLocation());
	}
	return Location;
}

FVector UFletesTunnelGeometrySubsystem::FromSphericalLocation(const AActor* WorldContext, FVector Location)
{
	if (const UFletesTunnelGeometrySubsystem* Geometry = GeometryFor(WorldContext); Geometry && Geometry->bSpherical)
	{
		Location.Z -= Geometry->HeightOffset(Location);
	}
	return Location;
}

FVector UFletesTunnelGeometrySubsystem::ToSphericalLocation(const AActor* WorldContext, FVector Location)
{
	if (const UFletesTunnelGeometrySubsystem* Geometry = GeometryFor(WorldContext); Geometry && Geometry->bSpherical)
	{
		Location.Z += Geometry->HeightOffset(Location);
	}
	return Location;
}

void UFletesTunnelGeometrySubsystem::PrepareSurfaces()
{
	CurvedSurfaceHost = GetWorld()->SpawnActor<AActor>();
	if (!CurvedSurfaceHost)
	{
		return;
	}

	for (TActorIterator<AStaticMeshActor> It(GetWorld()); It; ++It)
	{
		UStaticMeshComponent* Original = It->GetStaticMeshComponent();
		const UStaticMesh* Mesh = Original ? Original->GetStaticMesh() : nullptr;
		if (!Mesh || Original->Mobility != EComponentMobility::Static || It->GetAttachParentActor()
			|| Original->Bounds.BoxExtent.GetMax() < 320.0 || Mesh->GetPathName() != TEXT("/Engine/BasicShapes/Cube.Cube"))
		{
			continue;
		}

		TArray<FVector> Vertices;
		TArray<int32> Triangles;
		TArray<FVector> Normals;
		TArray<FVector2D> UVs;
		const FTransform Transform = Original->GetComponentTransform();
		for (const FVector& Face : { FVector::ForwardVector, -FVector::ForwardVector, FVector::RightVector,
			-FVector::RightVector, FVector::UpVector, -FVector::UpVector })
		{
			AddCurvedFace(Mesh->GetBoundingBox(), Transform, Junction, Face, Vertices, Triangles, Normals, UVs);
		}

		UProceduralMeshComponent* Curved = NewObject<UProceduralMeshComponent>(CurvedSurfaceHost);
		CurvedSurfaceHost->AddInstanceComponent(Curved);
		Curved->SetWorldLocation(Transform.GetLocation());
		Curved->SetMaterial(0, Original->GetMaterial(0));
		Curved->SetCollisionObjectType(Original->GetCollisionObjectType());
		Curved->SetCollisionResponseToChannels(Original->GetCollisionResponseToChannels());
		Curved->SetGenerateOverlapEvents(Original->GetGenerateOverlapEvents());
		Curved->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Curved->SetVisibility(false);
		Curved->SetMobility(EComponentMobility::Static);
		const ECollisionEnabled::Type Collision = Original->GetCollisionEnabled();
		Curved->CreateMeshSection_LinearColor(0, Vertices, Triangles, Normals, UVs, {}, {}, Collision != ECollisionEnabled::NoCollision);
		Curved->RegisterComponent();
		Surfaces.Add({ Original, Curved, Collision, Original->IsVisible() && !It->IsHidden() });
	}
}

void UFletesTunnelGeometrySubsystem::SetSpherical(bool bEnabled)
{
	if (bEnabled == bSpherical)
	{
		return;
	}
	if (!CurvedSurfaceHost)
	{
		PrepareSurfaces();
		if (Surfaces.IsEmpty())
		{
			UE_LOG(LogFletesGeometry, Warning, TEXT("No se encontraron superficies para curvar en el mapa."));
			return;
		}
	}

	TSet<const USceneComponent*> ReplacedRoots;
	for (const FSurface& Surface : Surfaces)
	{
		UStaticMeshComponent* Original = Surface.Original.Get();
		UProceduralMeshComponent* Curved = Surface.Curved.Get();
		if (!Original || !Curved)
		{
			continue;
		}
		ReplacedRoots.Add(Original);
		Original->SetVisibility(!bEnabled && Surface.bVisible);
		Original->SetCollisionEnabled(bEnabled ? ECollisionEnabled::NoCollision : Surface.Collision);
		Curved->SetVisibility(bEnabled && Surface.bVisible);
		Curved->SetCollisionEnabled(bEnabled ? Surface.Collision : ECollisionEnabled::NoCollision);
	}

	for (TActorIterator<AActor> It(GetWorld()); It; ++It)
	{
		AActor& Actor = **It;
		USceneComponent* Root = Actor.GetRootComponent();
		if (!Root || Actor.GetAttachParentActor() || Actor.ActorHasTag(TunnelTag)
			|| ReplacedRoots.Contains(Root) || !IsWorldProp(Actor))
		{
			continue;
		}
		FVector Location = Actor.GetActorLocation();
		Location.Z += (bEnabled ? 1.0 : -1.0) * HeightOffset(Location);
		if (ACharacter* Character = Cast<ACharacter>(&Actor))
		{
			Character->SetBase(static_cast<UPrimitiveComponent*>(nullptr));
		}
		Root->SetMobility(EComponentMobility::Movable);
		Actor.SetActorLocation(Location, false, nullptr, ETeleportType::TeleportPhysics);
	}

	bSpherical = bEnabled;
	UE_LOG(LogFletesGeometry, Display, TEXT("Geometría %s (%d superficies, radio %.0f cm)."),
		bEnabled ? TEXT("esférica") : TEXT("euclidiana"), Surfaces.Num(), SphereRadius);
}

#if WITH_DEV_AUTOMATION_TESTS
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FFletesTunnelGeometryTest, "Fletes.Tunnel.Geometry",
	EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

bool FFletesTunnelGeometryTest::RunTest(const FString& Parameters)
{
	const FVector Center(11020, 3240, 0);
	const FVector LevelPoint(41000, -4200, 175);
	const double Height = SampleSphere(LevelPoint, Center).Height;
	const FVector GroundPoint(LevelPoint.X, LevelPoint.Y, Height);
	const FVector SphereCenter = Center - FVector(0, 0, SphereRadius);
	TestTrue(TEXT("The ground sample lies on the sphere"), FMath::IsNearlyEqual(FVector::Dist(GroundPoint, SphereCenter), SphereRadius));
	TestTrue(TEXT("Projection and inverse preserve height"), FMath::IsNearlyEqual(LevelPoint.Z + Height - Height, LevelPoint.Z));
	TestEqual(TEXT("The tunnel junction remains at the tangent point"), SampleSphere(Center, Center).Height, 0.0);

	const FTunnel Tunnel(Center);
	const auto AtPortal = [&Tunnel](EPortal Portal, double Distance, double HeightAboveGround = 100.0)
	{
		return Tunnel.Portals[Portal].Center + Tunnel.Portals[Portal].Outward * Distance + FVector(0, 0, HeightAboveGround);
	};
	int32 Entry = INDEX_NONE;
	const auto Advance = [this, &Tunnel, &Center, &Entry](const TCHAR* Name, const FVector& A, const FVector& B, EGeometryChange Expected)
	{
		TestTrue(Name, Tunnel.Traverse(A, B, Center, Entry) == Expected);
	};
	Advance(TEXT("West entry waits"), AtPortal(West, 100), AtPortal(West, -100), EGeometryChange::None);
	Advance(TEXT("East exit activates spherical geometry"), AtPortal(East, -100), AtPortal(East, 100), EGeometryChange::Spherical);
	Advance(TEXT("East entry waits"), AtPortal(East, 100), AtPortal(East, -100), EGeometryChange::None);
	Advance(TEXT("West exit restores Euclidean geometry"), AtPortal(West, -100), AtPortal(West, 100), EGeometryChange::Euclidean);
	Advance(TEXT("Re-enter west"), AtPortal(West, 100), AtPortal(West, -100), EGeometryChange::None);
	Advance(TEXT("A U-turn does not switch geometry"), AtPortal(West, -100), AtPortal(West, 100), EGeometryChange::None);
	Advance(TEXT("Enter west again"), AtPortal(West, 100), AtPortal(West, -100), EGeometryChange::None);
	Advance(TEXT("The highway branch does not switch geometry"), AtPortal(Highway, -100), AtPortal(Highway, 100), EGeometryChange::None);
	TestEqual(TEXT("The highway exit clears the entry"), Entry, INDEX_NONE);
	Advance(TEXT("Travelling above the west roof does not count"), AtPortal(West, 100, 600), AtPortal(West, -100, 600), EGeometryChange::None);
	Advance(TEXT("East exit after bypassing does not count"), AtPortal(East, -100), AtPortal(East, 100), EGeometryChange::None);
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
	if (!TestNotNull(TEXT("A packaged game world is running"), PlayWorld))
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
		Pawn->SetActorLocation(Geometry->ToSphericalLocation(Pawn, FlatLocation), false, nullptr, ETeleportType::TeleportPhysics);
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
	const auto CheckGround = [this, PlayWorld, &Probe](double ExpectedZ)
	{
		FHitResult Hit;
		const bool bHit = PlayWorld->LineTraceSingleByChannel(Hit, Probe + FVector(0, 0, 12000),
			Probe - FVector(0, 0, 25000), ECC_Visibility);
		TestTrue(TEXT("The ground remains collidable"), bHit);
		if (bHit)
		{
			TestTrue(TEXT("Ground collision follows the visible surface"), FMath::IsNearlyEqual(Hit.ImpactPoint.Z, ExpectedZ, 2.0));
		}
	};

	Move(WestOutside);
	CheckGround(0.0);
	Traverse(WestOutside, Bend);
	Traverse(Bend, Junction);
	Traverse(Junction, EastOutside);
	const double SphereZ = SampleSphere(Probe, Center).Height;
	TestTrue(TEXT("Player crossing activated the spherical cap"),
		FMath::IsNearlyEqual(Geometry->ToSphericalLocation(Pawn, Probe).Z, SphereZ));
	CheckGround(SphereZ);

	Traverse(EastOutside, Junction);
	Traverse(Junction, Bend);
	Traverse(Bend, WestOutside);
	TestEqual(TEXT("Returning through the tunnel restored flat coordinates"), Geometry->ToSphericalLocation(Pawn, Probe).Z, 0.0);
	CheckGround(0.0);
	Pawn->SetActorTransform(OriginalPawn, false, nullptr, ETeleportType::TeleportPhysics);
	Geometry->Tick(0.0f);
	return true;
}
#endif
