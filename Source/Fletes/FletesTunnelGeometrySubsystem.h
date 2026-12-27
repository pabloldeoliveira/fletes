#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "FletesTunnelGeometrySubsystem.generated.h"

class APawn;
class FFletesHyperbolicView;

UENUM(BlueprintType)
enum class EFletesTunnelProjection : uint8
{
	Euclidean,
	Horosphere,
	Poincare
};

UCLASS()
class FLETES_API UFletesTunnelGeometrySubsystem : public UTickableWorldSubsystem
{
	GENERATED_BODY()

public:
	virtual bool DoesSupportWorldType(EWorldType::Type WorldType) const override;
	virtual void OnWorldBeginPlay(UWorld& InWorld) override;
	virtual void OnWorldEndPlay(UWorld& InWorld) override;
	virtual void Tick(float DeltaTime) override;
	virtual TStatId GetStatId() const override;

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	bool IsHyperbolic() const { return Projection != EFletesTunnelProjection::Euclidean; }

	UFUNCTION(BlueprintPure, Category="Fletes|Tunnel")
	EFletesTunnelProjection GetProjection() const { return Projection; }

private:
	void SetProjection(EFletesTunnelProjection NewProjection);

	EFletesTunnelProjection Projection = EFletesTunnelProjection::Euclidean;
	TSharedPtr<FFletesHyperbolicView> HyperbolicView;
	TWeakObjectPtr<APawn> TrackedPawn;
	FVector Junction = FVector::ZeroVector;
	FVector PreviousLocation = FVector::ZeroVector;
	int32 EntryPortal = INDEX_NONE;
	bool bHasTunnel = false;
};
