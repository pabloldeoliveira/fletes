#include "RutaMover.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/SpringArmComponent.h"
#include "UObject/ConstructorHelpers.h"

namespace
{
	constexpr float WalkSpeedCmPerSec = 435.f;
	constexpr float LoadedSpeedCmPerSec = 280.f;
	constexpr float CapsuleHalfHeightCm = 94.f;
	constexpr float StillSpeedCmPerSec = 1.f;
	constexpr float FullStrideSpeedCmPerSec = 300.f;
	// Una zancada completa cada 190 cm, independientemente de los FPS.
	constexpr float StrideRadiansPerCm = 0.033f;
} // namespace

ARutaMover::ARutaMover()
{
	PrimaryActorTick.bCanEverTick = true;
	GetCapsuleComponent()->InitCapsuleSize(37, CapsuleHalfHeightCm);
	bUseControllerRotationYaw = false;
	GetCharacterMovement()->bOrientRotationToMovement = true;
	GetCharacterMovement()->RotationRate = FRotator(0, 660, 0);
	GetCharacterMovement()->MaxWalkSpeed = WalkSpeedCmPerSec;
	GetCharacterMovement()->MaxStepHeight = 31;

	static ConstructorHelpers::FObjectFinder<USkeletalMesh> Model(
	    TEXT("/Game/Ruta/Modelos/Fletero/SkeletalMeshes/Fletero"));
	Body = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Fletero"));
	Body->SetupAttachment(GetRootComponent());
	Body->SetRelativeLocation(FVector(0, 0, -CapsuleHalfHeightCm));
	Body->SetSkinnedAssetAndUpdate(Model.Object);
	Body->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	auto* Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Seguimiento"));
	Arm->SetupAttachment(GetRootComponent());
	Arm->bUsePawnControlRotation = true;
	Arm->TargetOffset = FVector(0, 0, 61);
	Arm->SocketOffset = FVector(0, 55, 0);
	Arm->TargetArmLength = 447;
	Arm->bEnableCameraLag = true;
	Arm->CameraLagSpeed = 17;
	auto* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camara"));
	Camera->SetupAttachment(Arm, USpringArmComponent::SocketName);
	Camera->FieldOfView = 76;
}

void ARutaMover::SetSeated(bool bSeated)
{
	SetActorHiddenInGame(bSeated);
	SetActorEnableCollision(!bSeated);
	SetActorTickEnabled(!bSeated);

	if (bSeated)
	{
		GetCharacterMovement()->StopMovementImmediately();
		GetCharacterMovement()->DisableMovement();
	}
	else
	{
		GetCharacterMovement()->SetMovementMode(MOVE_Walking);
	}

}

void ARutaMover::Carry(bool bLoaded)
{
	bCarrying = bLoaded;
	bStanding = false;
	GetCharacterMovement()->MaxWalkSpeed = bLoaded ? LoadedSpeedCmPerSec : WalkSpeedCmPerSec;
}

void ARutaMover::Tick(float Dt)
{
	Super::Tick(Dt);
	const float Speed = GetVelocity().Size2D();

	if (Speed < StillSpeedCmPerSec && bStanding)
	{
		return;
	}

	bStanding = Speed < StillSpeedCmPerSec;
	const float Stride = FMath::Min(Speed / FullStrideSpeedCmPerSec, 1.f);
	Phase = FMath::Fmod(Phase + Dt * Speed * StrideRadiansPerCm, 2.f * PI);
	const float Swing = Stride * FMath::Sin(Phase);
	const float Lift = Stride * FMath::Cos(Phase);
	auto& Pose = Body->BoneSpaceTransforms;
	// Cada hueso gira en su espacio local. Los ángulos de la postura están en grados.
	const auto Rotate = [&](FName Bone, float Angle)
	{
		const int32 Index = Body->GetBoneIndex(Bone);

		if (Pose.IsValidIndex(Index))
		{
			Pose[Index].SetRotation(FRotator(Angle, 0, 0).Quaternion());
		}

	};
	Rotate(TEXT("Muslo_I"), 30 * Swing);
	Rotate(TEXT("Muslo_D"), -30 * Swing);
	Rotate(TEXT("Pierna_I"), -36 * FMath::Max(Lift, 0.f));
	Rotate(TEXT("Pierna_D"), -36 * FMath::Max(-Lift, 0.f));
	Rotate(TEXT("Brazo_I"), bCarrying ? 13 : -24 * Swing);
	Rotate(TEXT("Brazo_D"), bCarrying ? 13 : 24 * Swing);
	Rotate(TEXT("Codo_I"), bCarrying ? 85 : 9);
	Rotate(TEXT("Codo_D"), bCarrying ? 85 : 9);
	Body->SetRelativeLocation(FVector(0, 0, -CapsuleHalfHeightCm + FMath::Abs(Lift) * 2));
	Body->MarkRefreshTransformDirty();
}
