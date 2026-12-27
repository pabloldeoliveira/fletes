#include "FletesHyperbolicView.h"
#include "FletesTunnelGeometrySubsystem.h"

#include "Camera/CameraTypes.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/TextRenderActor.h"
#include "EngineUtils.h"
#include "GameFramework/Pawn.h"
#include "GameFramework/PlayerController.h"
#include "PrimitiveSceneDesc.h"
#include "ProceduralMeshComponent.h"
#include "SceneInterface.h"

namespace
{
TAutoConsoleVariable<float> CVarRadius(TEXT("fletes.HyperbolicRadius"), 29000.0f,
	TEXT("Workshop exit: upper half-space curvature radius in cm (minimum 10000)."));
TAutoConsoleVariable<float> CVarPoincareRadius(TEXT("fletes.PoincareRadius"), 2600.0f,
	TEXT("Highway exit: hyperbolic plane curvature radius in cm (minimum 1000)."));
TAutoConsoleVariable<bool> CVarPoincareOverview(TEXT("fletes.PoincareOverview"), false,
	TEXT("Highway exit: show the whole Poincare disk above the player. 0 restores the driving camera."));

double GetPoincareRadius()
{
	return FMath::Max(1000.0f, CVarPoincareRadius.GetValueOnGameThread());
}

// The road and its wheel marks are separated by only 1 cm. A coarse chord
// across a large quad can cover the marks even if the corners are all correct.
constexpr double MaxSurfaceCellSize = 120.0;

struct FSurfaceBuilder
{
	TArray<FVector> Positions;
	TArray<FVector> Normals;
	TArray<FVector2D> UVs;
	TArray<int32> Triangles;
};

void AddFace(FSurfaceBuilder& Batch, const FBox& Bounds, const FTransform& Transform,
	const FVector& FaceNormal, double CellSize)
{
	const FVector Extent = Bounds.GetExtent();
	const FVector U = FaceNormal.X != 0.0 ? FVector::RightVector : FVector::ForwardVector;
	const FVector V = FVector::CrossProduct(U, FaceNormal);
	const FVector FaceCenter = Bounds.GetCenter() + FaceNormal * Extent;
	const FVector SpanU = U * Extent * 2.0;
	const FVector SpanV = V * Extent * 2.0;
	const int32 Columns = FMath::Max(1, FMath::CeilToInt(Transform.TransformVector(SpanU).Size() / CellSize));
	const int32 Rows = FMath::Max(1, FMath::CeilToInt(Transform.TransformVector(SpanV).Size() / CellSize));
	const FVector WorldNormal = Transform.TransformVector(FaceNormal).GetSafeNormal();
	const int32 FirstVertex = Batch.Positions.Num();

	for (int32 Row = 0; Row <= Rows; ++Row)
	{
		const double VFraction = static_cast<double>(Row) / Rows;
		for (int32 Column = 0; Column <= Columns; ++Column)
		{
			const double UFraction = static_cast<double>(Column) / Columns;
			const FVector Vertex = Transform.TransformPosition(FaceCenter + (UFraction - 0.5) * SpanU + (VFraction - 0.5) * SpanV);
			Batch.Positions.Add(Vertex);
			Batch.Normals.Add(WorldNormal);
			Batch.UVs.Emplace(UFraction, VFraction);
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
				Batch.Triangles.Append({ TopLeft, BottomLeft, TopRight, TopRight, BottomLeft, BottomRight });
			}
			else
			{
				Batch.Triangles.Append({ TopLeft, TopRight, BottomLeft, TopRight, BottomRight, BottomLeft });
			}
		}
	}
}

// The highway bends and the stream use flat cylinders. A single tangent
// plane can cut through the road or extend past the edge of the disk.
void AddDisc(FSurfaceBuilder& Batch, const FBox& Bounds, const FTransform& Transform)
{
	const FVector Extent = Bounds.GetExtent();
	const FVector Center = Bounds.GetCenter() + FVector::UpVector * Extent.Z;
	const double Radius = (Transform.GetScale3D() * Extent).GetAbsMax();
	const int32 Rings = FMath::CeilToInt(Radius / MaxSurfaceCellSize);
	const int32 Sides = FMath::Max(32, 6 * Rings);
	const int32 First = Batch.Positions.Num();
	for (int32 Ring = 0; Ring <= Rings; ++Ring)
	{
		for (int32 Index = 0; Index < (Ring ? Sides : 1); ++Index)
		{
			const double Angle = UE_TWO_PI * Index / Sides;
			const FVector Offset = FVector(FMath::Cos(Angle), FMath::Sin(Angle), 0) * (double(Ring) / Rings);
			Batch.Positions.Add(Transform.TransformPosition(Center + Offset * Extent));
			Batch.Normals.Add(FVector::UpVector);
			Batch.UVs.Emplace(0.5 + Offset.X * 0.5, 0.5 + Offset.Y * 0.5);
			if (Ring == 0)
			{
				continue;
			}
			const int32 A = First + 1 + (Ring - 1) * Sides + Index;
			const int32 B = Index + 1 == Sides ? A + 1 - Sides : A + 1;
			Batch.Triangles.Append({ Ring == 1 ? First : A - Sides, B, A });
			if (Ring > 1)
			{
				Batch.Triangles.Append({ A - Sides, B - Sides, B });
			}
		}
	}
}

bool CanSubdivide(const UStaticMeshComponent& Component)
{
	return Component.Mobility == EComponentMobility::Static && Component.IsVisible()
		&& !Component.bHiddenInGame && !Component.GetOwner()->IsHidden() && !Component.GetAttachParent()
		&& Component.Bounds.BoxExtent.GetMax() > MaxSurfaceCellSize && Component.GetStaticMesh();
}

bool IsIsolatedScenery(const UStaticMeshComponent& Component)
{
	const UMaterialInterface* Material = Component.GetMaterial(0);
	if (!Material || Component.GetAttachParent() || Component.Mobility != EComponentMobility::Static)
	{
		return false;
	}
	// The pines are stacks of cones and cylinders sharing one XY anchor.
	// The hills and rocks are separate ellipsoids. Shrink all three axes
	// together so they do not smear into arcs around the disk's perimeter.
	const FName Name = Material->GetFName();
	return Name == TEXT("M_Pino") || Name == TEXT("M_Copa") || Name == TEXT("M_Brote")
		|| Name == TEXT("M_Corteza") || Name == TEXT("M_Pasto")
		|| (Name == TEXT("M_Grava") && Component.GetStaticMesh() && Component.GetStaticMesh()->GetFName() == TEXT("Sphere"));
}

const FName DistrictTag(TEXT("FB_EdificioV21"));

TArray<FBox> GetBuildingFootprints(UWorld* World)
{
	// V58 tags the whole district as one group. Each tower has one solid
	// exterior box. Its footprint identifies the rest of that building.
	TArray<FBox> Footprints;
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		const UStaticMeshComponent* Component = It->GetStaticMeshComponent();
		if (It->ActorHasTag(DistrictTag) && Component->GetCollisionEnabled() != ECollisionEnabled::NoCollision
			&& Component->Bounds.BoxExtent.Z > 300)
		{
			Footprints.Add(Component->Bounds.GetBox().ExpandBy(115.0));
		}
	}
	return Footprints;
}
}

FFletesHyperbolicView::FFletesHyperbolicView(const FAutoRegister& AutoRegister, UWorld* World,
	double InGroundZ, EFletesTunnelProjection InMode)
	: FWorldSceneViewExtension(AutoRegister, World), Mode(InMode), GroundZ(InGroundZ)
{
	AActor* Host = World->SpawnActor<AActor>();
	SurfaceHost = Host;
	const bool bPlane = Mode == EFletesTunnelProjection::Poincare;
	const TArray<FBox> Buildings = bPlane ? GetBuildingFootprints(World) : TArray<FBox>();
	TMap<TPair<UMaterialInterface*, bool>, FSurfaceBuilder> Batches;
	for (TActorIterator<AStaticMeshActor> It(World); It; ++It)
	{
		UStaticMeshComponent* Component = It->GetStaticMeshComponent();
		if (bPlane && It->ActorHasTag(DistrictTag) && Component->Bounds.BoxExtent.Z + Component->Bounds.Origin.Z > GroundZ + 10)
		{
			const FBox* Building = Buildings.FindByPredicate([Component](const FBox& Box)
			{
				return Box.IsInsideXY(Component->Bounds.Origin);
			});
			if (Building)
			{
				const FVector Center = Building->GetCenter();
				Primitives.Add({ Component, FVector(Center.X, Center.Y, GroundZ) });
				continue;
			}
		}

		const FString Path = Host && CanSubdivide(*Component) ? Component->GetStaticMesh()->GetPathName() : FString();
		UMaterialInterface* Material = Component->GetMaterial(0);
		const bool bWater = bPlane && Material && Material->GetFName() == TEXT("M_ArroyoProfundoV33");
		const bool bDisc = Path == TEXT("/Engine/BasicShapes/Cylinder.Cylinder") && Component->Bounds.BoxExtent.Z < 25
			&& (bWater || Component->Bounds.BoxExtent.X > 500);
		if (!bDisc && Path != TEXT("/Engine/BasicShapes/Cube.Cube"))
		{
			if (bPlane && IsIsolatedScenery(*Component))
			{
				const FVector Center = Component->Bounds.Origin;
				const FVector Half = Component->Bounds.BoxExtent;
				Primitives.Add({ Component, FVector(Center.X, Center.Y, GroundZ), FMath::Max(Half.X, Half.Y) });
			}
			else
			{
				Primitives.Add({ Component, {} });
			}
			continue;
		}

		FTransform Transform = Component->GetComponentTransform();
		const FBox Bounds = Component->GetStaticMesh()->GetBoundingBox();
		const double Top = Component->Bounds.Origin.Z + Component->Bounds.BoxExtent.Z - GroundZ;
		// The continuous ground and its thin pavement layers would otherwise
		// shadow the entire valley as the distant horizon bends over the sun.
		const bool bPavement = Top <= 8.0 && Transform.GetUnitAxis(EAxis::Z).Equals(FVector::UpVector);
		const bool bShadow = Component->CastShadow && !bPavement && !bWater;
		FSurfaceBuilder& Batch = Batches.FindOrAdd({ Material, bShadow });
		if (bDisc)
		{
			AddDisc(Batch, Bounds, Transform);
		}
		else
		{
			// Gravel pads share the exact road/track heights in the authored map.
			// Separate these visual layers by 5 mm before tessellating them.
			if (bPavement && Material && Material->GetFName() == TEXT("M_Grava"))
			{
				Transform.AddToTranslation(FVector::UpVector * 0.5);
			}
			const double CellSize = bPavement && Top <= 0 ? 180.0 : MaxSurfaceCellSize;
			const bool bBuriedBottom = bPavement && Top <= 2 * Component->Bounds.BoxExtent.Z;
			for (const FVector& Face : { FVector::ForwardVector, -FVector::ForwardVector, FVector::RightVector,
				-FVector::RightVector, FVector::UpVector, -FVector::UpVector })
			{
				if (!bBuriedBottom || Face.Z >= 0)
				{
					AddFace(Batch, Bounds, Transform, Face, CellSize);
				}
			}
		}
		Originals.Add(Component);
		Component->SetHiddenInGame(true);
	}

	for (auto& Pair : Batches)
	{
		FSurfaceBuilder& Batch = Pair.Value;
		UProceduralMeshComponent* Mesh = NewObject<UProceduralMeshComponent>(Host);
		Host->AddInstanceComponent(Mesh);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetGenerateOverlapEvents(false);
		Mesh->SetCanEverAffectNavigation(false);
		Mesh->SetCastShadow(Pair.Key.Value);
		Mesh->SetMaterial(0, Pair.Key.Key);
		Mesh->CreateMeshSection_LinearColor(0, Batch.Positions, Batch.Triangles, Batch.Normals, Batch.UVs, {}, {}, false);
		Mesh->RegisterComponent();
		Surfaces.Add({ Mesh, MoveTemp(Batch.Positions), MoveTemp(Batch.Normals) });
	}

	for (TActorIterator<ATextRenderActor> It(World); It; ++It)
	{
		Primitives.Add({ It->GetTextRender(), {} });
	}
	for (TActorIterator<APawn> It(World); It; ++It)
	{
		TInlineComponentArray<UMeshComponent*> Meshes(*It);
		for (UMeshComponent* Mesh : Meshes)
		{
			Primitives.Add({ Mesh, {} });
		}
	}
}

template<class TProjection>
void FFletesHyperbolicView::UpdatePrimitives(const TProjection* Projection)
{
	// Send the render matrix and matching culling bounds together. The next
	// frame starts from the component's real transform, including moving traffic.
	FSceneInterface* Scene = GetWorld()->Scene;
	auto* Updater = Scene->CreatePrimitiveTransformUpdater(Primitives.Num());
	{
		FSceneInterface::FPrimitiveTransformUpdateScope Scope(Updater);
		for (const FPrimitive& Primitive : Primitives)
		{
			UPrimitiveComponent* Component = Primitive.Component.Get();
			if (!Component || !Component->GetSceneProxy())
			{
				continue;
			}
			FPrimitiveSceneDesc Desc;
			Desc.PrimitiveUObject = Component;
			Desc.PrimitiveSceneData = &Component->GetSceneData();
			Desc.LocalBounds = Component->GetLocalBounds();
			Desc.Bounds = Component->Bounds;
			Desc.RenderMatrix = Component->GetRenderMatrix();
			Desc.AttachmentRootPosition = Component->GetActorPositionForRenderer();
			if (Projection)
			{
				const FMatrix Warp = [&]()
				{
					if constexpr (std::is_same_v<TProjection, FFletesPoincareProjection>)
					{
						if (Primitive.Anchor)
						{
							return Projection->AssemblyProjection(*Primitive.Anchor, Primitive.Extent);
						}
					}
					return Projection->LocalProjection(Desc.Bounds.Origin);
				}();
				Desc.RenderMatrix *= Warp;
				Desc.Bounds = Desc.Bounds.TransformBy(Warp);
				Desc.AttachmentRootPosition = Projection->Project(Desc.AttachmentRootPosition);
			}
			Scene->UpdatePrimitiveTransform(&Desc);
		}
	}
	Scene->UpdatePrimitiveTransforms(Updater);
}

bool FFletesHyperbolicView::IsActiveThisFrame_Internal(const FSceneViewExtensionContext& Context) const
{
	return bActive && FWorldSceneViewExtension::IsActiveThisFrame_Internal(Context);
}

void FFletesHyperbolicView::SetupViewPoint(APlayerController* Player, FMinimalViewInfo& View)
{
	if (!bActive || Mode != EFletesTunnelProjection::Poincare || !CVarPoincareOverview.GetValueOnGameThread()
		|| !Player || !Player->GetPawn() || Player->GetWorld() != GetWorld())
	{
		return;
	}
	// Frame the full disk without moving the pawn, camera actor or aim.
	View.Location = Player->GetPawn()->GetActorLocation();
	View.Location.Z = GroundZ + 4.8 * GetPoincareRadius();
	View.Rotation = FRotator(-90, View.Rotation.Yaw, 0);
	View.FOV = 82.0f;
	View.AspectRatio = 16.0f / 9.0f;
	View.bConstrainAspectRatio = true;
}

void FFletesHyperbolicView::BeginRenderViewFamily(FSceneViewFamily& Family)
{
	if (!bActive || Family.Views.IsEmpty() || !GetWorld() || Family.Scene != GetWorld()->Scene)
	{
		return;
	}
	const FSceneView& View = *Family.Views[0];
	if (!View.bIsGameView || !View.IsPerspectiveProjection() || View.bIsSceneCapture || View.bIsReflectionCapture)
	{
		return;
	}

	const FVector Eye = View.ViewMatrices.GetViewOrigin();
	const bool bPlane = Mode == EFletesTunnelProjection::Poincare;
	const double Radius = bPlane ? GetPoincareRadius()
		: FMath::Max(10000.0f, CVarRadius.GetValueOnGameThread());
	const bool bUpdateSurfaces = Radius != LastRadius || Eye != LastEye;
	if (bPlane)
	{
		ProjectScene(FFletesPoincareProjection{ FVector(Eye.X, Eye.Y, GroundZ), Radius }, bUpdateSurfaces);
	}
	else
	{
		ProjectScene(FFletesKleinProjection{ Eye, FMath::Max(Radius + Eye.Z - GroundZ, 1.0) }, bUpdateSurfaces);
	}
	LastRadius = Radius;
	LastEye = Eye;
}

template<class TProjection>
void FFletesHyperbolicView::ProjectScene(const TProjection& Projection, bool bUpdateSurfaces)
{
	UpdatePrimitives(&Projection);
	if (!bUpdateSurfaces)
	{
		return;
	}

	for (const FSurface& Surface : Surfaces)
	{
		if (UProceduralMeshComponent* Mesh = Surface.Mesh.Get())
		{
			Positions.SetNumUninitialized(Surface.Positions.Num(), EAllowShrinking::No);
			Normals.SetNumUninitialized(Surface.Positions.Num(), EAllowShrinking::No);
			for (int32 I = 0; I < Positions.Num(); ++I)
			{
				Projection.ProjectVertex(Surface.Positions[I], Surface.Normals[I], Positions[I], Normals[I]);
			}
			Mesh->UpdateMeshSection(0, Positions, Normals, {}, {}, {});
		}
	}
}

void FFletesHyperbolicView::Restore()
{
	// A queued view family can still hold a shared reference after the subsystem
	// lets go. Stop projection before restoring any render proxy.
	bActive = false;
	UpdatePrimitives<FFletesKleinProjection>(nullptr);
	for (const TWeakObjectPtr<UPrimitiveComponent>& Weak : Originals)
	{
		if (UPrimitiveComponent* Original = Weak.Get())
		{
			Original->SetHiddenInGame(false);
		}
	}
	if (AActor* Host = SurfaceHost.Get())
	{
		Host->Destroy();
	}
}
