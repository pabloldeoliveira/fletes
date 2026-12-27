#include "RutaMover.h"

#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "GameFramework/PlayerController.h"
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

bool ARutaMover::Dress(USkeletalMesh* NewBody, UTexture2D* Atlas)
{

	if (!NewBody || !Atlas || !Body->GetSkinnedAsset() ||
	    NewBody->GetSkeleton() != Body->GetSkinnedAsset()->GetSkeleton())
	{
		return false;
	}

	if (Body->GetSkinnedAsset() != NewBody)
	{
		Body->SetSkinnedAssetAndUpdate(NewBody);
		bStanding = false;
	}

	if (!Wardrobe)
	{
		Wardrobe = Body->CreateDynamicMaterialInstance(0);
	}

	if (!Wardrobe)
	{
		return false;
	}

	Body->SetMaterial(0, Wardrobe);
	Wardrobe->SetTextureParameterValue(TEXT("Vestuario"), Atlas);
	return true;
}

bool ARutaMover::Wearing(const USkeletalMesh* ExpectedBody, const UTexture2D* Atlas) const
{
	UTexture* Actual = nullptr;
	return Wardrobe && Atlas && Body->GetSkinnedAsset() == ExpectedBody && Body->GetMaterial(0) == Wardrobe &&
	       Wardrobe->GetTextureParameterValue(FMaterialParameterInfo(TEXT("Vestuario")), Actual) && Actual == Atlas;
}

void ARutaMover::Preview(bool bEnabled)
{
	bPreview = bEnabled;
	Body->SetRelativeRotation(FRotator(0, bEnabled ? 195 - GetActorRotation().Yaw : 0, 0));
}

void ARutaMover::CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult)
{

	if (!bPreview)
	{
		Super::CalcCamera(DeltaTime, OutResult);
		return;
	}

	int32 Width = 0, Height = 0;

	if (const auto* PC = Cast<APlayerController>(GetController()))
	{
		PC->GetViewportSize(Width, Height);
	}

	// Reservar el lado izquierdo para el menú y dejar margen arriba y abajo del modelo.
	const float Aspect = Height > 0 ? float(Width) / Height : 16.f / 9.f;
	constexpr float DistanceCm = 320;
	const float ViewWidth = 263 * Aspect;
	const FRotator Facing(0, -6, 0);
	OutResult.Location = GetActorLocation() + Facing.RotateVector(FVector(-DistanceCm, -0.14f * ViewWidth, 29));
	OutResult.Rotation = FRotator(-5, Facing.Yaw, 0);
	OutResult.AspectRatio = Aspect;
	OutResult.AspectRatioAxisConstraint = AspectRatio_MaintainXFOV;
	OutResult.FOV = FMath::RadiansToDegrees(2.f * FMath::Atan(ViewWidth / (2 * DistanceCm)));
	OutResult.bConstrainAspectRatio = false;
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
