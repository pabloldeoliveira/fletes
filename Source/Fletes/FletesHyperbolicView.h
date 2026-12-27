#pragma once

#include "CoreMinimal.h"
#include "SceneViewExtension.h"

class UPrimitiveComponent;
class UProceduralMeshComponent;
enum class EFletesTunnelProjection : uint8;

// The map occupies the upper half-space (X, Y, Radius + Z - GroundZ).
// Translate and dilate so the eye is at (0,0,1), then divide the spatial
// hyperboloid coordinates by W. Scale the Klein ball back to cm at the eye.
struct FFletesKleinProjection
{
	FVector Eye;
	double EyeHeight;

	FVector Project(const FVector& Point) const
	{
		const FVector D = Point - Eye;
		const double Lift = D.SizeSquared() / (2.0 * EyeHeight);
		return Eye + (D + FVector::UpVector * Lift) / (1.0 + (D.Z + Lift) / EyeHeight);
	}

	// First-order projection for compact props. The columns of the differential
	// transform all mesh axes, not just the prop's center or distance to the eye.
	FMatrix LocalProjection(const FVector& Center) const
	{
		const FVector D = (Center - Eye) / EyeHeight;
		const FVector K = (Project(Center) - Eye) / EyeHeight;
		const auto Axis = [&D, &K](const FVector& V)
		{
			const double Slope = FVector::DotProduct(D, V);
			return (V + FVector::UpVector * Slope - K * (V.Z + Slope)) * (1.0 - K.Z);
		};
		FMatrix Result(Axis(FVector::ForwardVector), Axis(FVector::RightVector), Axis(FVector::UpVector), FVector::ZeroVector);
		Result.SetOrigin(Eye + K * EyeHeight - Result.TransformVector(Center));
		return Result;
	}

	// Inverse transpose of the same differential, up to normalization.
	FVector ProjectNormal(const FVector& Point, const FVector& Normal) const
	{
		const FVector D = (Point - Eye) / EyeHeight;
		const FVector Numerator = D + FVector::UpVector * (0.5 * D.SizeSquared());
		return (Normal + FVector::UpVector * FVector::DotProduct(Normal, D)
			- Numerator * (Normal.Z / (1.0 + D.Z))).GetSafeNormal();
	}

	void ProjectVertex(const FVector& Point, const FVector& Normal, FVector& PositionOut, FVector& NormalOut) const
	{
		PositionOut = Project(Point);
		NormalOut = ProjectNormal(Point, Normal);
	}
};

// The highway uses the hyperbolic plane H². The foot of the eye is the
// disk origin. A radial map distance d becomes 2R tanh(d/2R) in the disk,
// with unit scale at its center. Heights use the local Poincaré length scale.
struct FFletesPoincareProjection
{
	FVector Origin;
	double Radius;

	struct FSample
	{
		FVector Position;
		FVector Radial;
		double Scale;
		double Tangential;
		double Shear;
	};

	FSample Sample(const FVector& Point) const
	{
		const FVector D = Point - Origin;
		const double Distance = D.Size2D();
		if (Distance < UE_DOUBLE_SMALL_NUMBER)
		{
			return { Point, FVector::ForwardVector, 1.0, 1.0, 0.0 };
		}

		const FVector N(D.X / Distance, D.Y / Distance, 0.0);
		// Evaluate tanh(d/2R) and sech²(d/2R) with one bounded exponential.
		const double E = FMath::Exp(-Distance / Radius);
		const double A = (1.0 - E) / (1.0 + E);
		const double Scale = 4.0 * E / FMath::Square(1.0 + E);
		const double Rho = 2.0 * Radius * A;
		return { Origin + Rho * N + FVector::UpVector * (Scale * D.Z),
			N, Scale, Rho / Distance, -D.Z * A / Radius };
	}

	FVector Project(const FVector& Point) const { return Sample(Point).Position; }

	void ProjectVertex(const FVector& Point, const FVector& Normal, FVector& PositionOut, FVector& NormalOut) const
	{
		const FSample S = Sample(Point);
		PositionOut = S.Position;
		// Inverse transpose of the road's differential in the radial basis.
		const FVector Lateral = FVector::CrossProduct(FVector::UpVector, S.Radial);
		NormalOut = (Normal - S.Radial * (S.Shear * Normal.Z)
			+ Lateral * (FVector::DotProduct(Lateral, Normal) * (S.Scale / S.Tangential - 1.0))).GetSafeNormal();
	}

	FMatrix LocalProjection(const FVector& Center) const
	{
		const FSample S = Sample(Center);
		const double Scale = FMath::Max(S.Scale, 0.0001);
		const auto Axis = [&S, Scale](const FVector& V)
		{
			const double Along = FVector::DotProduct(V, S.Radial);
			return V * S.Tangential + Along * (S.Radial * (Scale - S.Tangential)
				+ FVector::UpVector * (Scale * S.Shear));
		};
		FMatrix Result(Axis(FVector::ForwardVector), Axis(FVector::RightVector),
			FVector::UpVector * Scale, FVector::ZeroVector);
		Result.SetOrigin(S.Position - Result.TransformVector(Center));
		return Result;
	}

	// Keep each freestanding assembly in one local frame, including details
	// such as windows and balconies. Limit large hills to the remaining disk.
	FMatrix AssemblyProjection(const FVector& Anchor, double Extent = 0.0) const
	{
		const FSample S = Sample(Anchor);
		const double Margin = 2.0 * Radius - FVector::Dist2D(Origin, S.Position);
		const double Scale = FMath::Max(0.0001, Extent > 0 ? FMath::Min(S.Scale, Margin / Extent) : S.Scale);
		FMatrix Result = FScaleMatrix(Scale);
		Result.SetOrigin(S.Position - Anchor * Scale);
		return Result;
	}
};

// Single-player view of the V58 map. Never change a gameplay transform or body.
class FFletesHyperbolicView final : public FWorldSceneViewExtension
{
public:
	FFletesHyperbolicView(const FAutoRegister& AutoRegister, UWorld* World, double InGroundZ, EFletesTunnelProjection InMode);
	void Restore();
	virtual bool IsActiveThisFrame_Internal(const FSceneViewExtensionContext& Context) const override;
	virtual void SetupViewPoint(APlayerController* Player, FMinimalViewInfo& View) override;
	virtual void BeginRenderViewFamily(FSceneViewFamily& Family) override;

private:
	struct FSurface
	{
		TWeakObjectPtr<UProceduralMeshComponent> Mesh;
		TArray<FVector> Positions;
		TArray<FVector> Normals;
	};

	struct FPrimitive
	{
		TWeakObjectPtr<UPrimitiveComponent> Component;
		TOptional<FVector> Anchor;
		double Extent = 0.0;
	};

	template<class TProjection> void UpdatePrimitives(const TProjection* Projection);
	template<class TProjection> void ProjectScene(const TProjection& Projection, bool bUpdateSurfaces);
	TArray<FPrimitive> Primitives;
	TArray<TWeakObjectPtr<UPrimitiveComponent>> Originals;
	TWeakObjectPtr<AActor> SurfaceHost;
	TArray<FSurface> Surfaces;
	TArray<FVector> Positions;
	TArray<FVector> Normals;
	const EFletesTunnelProjection Mode;
	FVector LastEye = FVector::ZeroVector;
	double LastRadius = 0.0;
	double GroundZ;
	bool bActive = true;
};
