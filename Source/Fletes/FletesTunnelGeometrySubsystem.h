#pragma once

#include "CoreMinimal.h"
#include "Engine/EngineTypes.h"
#include "Subsystems/WorldSubsystem.h"
#include "FletesTunnelGeometrySubsystem.generated.h"

class APawn;
class UProceduralMeshComponent;
class UStaticMeshComponent;

UCLASS()
class FLETES_API UFletesTunnelGeometrySubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool DoesSupportWorldType(EWorldType::Type WorldType) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	static FVector GetEuclideanActorLocation(const AActor* Actor);

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	static FVector ProjectActorLocation(const AActor* Actor, FVector Location);

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	static FVector FromSphericalLocation(const AActor* WorldContext, FVector Location);

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	static FVector ToSphericalLocation(const AActor* WorldContext, FVector Location);

private:
	struct FSurface
	{
		TWeakObjectPtr<UStaticMeshComponent> Original;
		TWeakObjectPtr<UProceduralMeshComponent> Curved;
		ECollisionEnabled::Type Collision = ECollisionEnabled::NoCollision;
		bool bVisible = true;
	};

	double HeightOffset(const FVector& Location) const;
	void PrepareSurfaces();
	void SetSpherical(bool bEnabled);

	TArray<FSurface> Surfaces;
	UPROPERTY(Transient)
	TObjectPtr<AActor> CurvedSurfaceHost;
	TWeakObjectPtr<APawn> TrackedPawn;
	FVector Junction = FVector::ZeroVector;
	FVector PreviousLocation = FVector::ZeroVector;
	int32 EntryPortal = INDEX_NONE;
	bool bHasTunnel = false;
	bool bSpherical = false;
};
