#include "RutaPickup.h"

#include "RutaAudio.h"
#include "Camera/CameraComponent.h"
#include "ChaosWheeledVehicleMovementComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "GameFramework/SpringArmComponent.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "UObject/ConstructorHelpers.h"

URutaFrontWheel::URutaFrontWheel()
{
	// Medidas en centímetros, masa en kg y dirección en grados.
	WheelRadius = 37;
	WheelWidth = 26;
	WheelMass = 28;
	AxleType = EAxleType::Front;
	bAffectedBySteering = true;
	MaxSteerAngle = 34;
	SuspensionMaxRaise = 14;
	SuspensionMaxDrop = 14;
	SpringRate = 355;
	SuspensionDampingRatio = .63f;
	FrictionForceMultiplier = 2.05f;
	bABSEnabled = true;
}

URutaRearWheel::URutaRearWheel()
{
	AxleType = EAxleType::Rear;
	bAffectedBySteering = false;
	bAffectedByHandbrake = true;
	bAffectedByEngine = true;
	MaxSteerAngle = 0;
}

ARutaPickup::ARutaPickup()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.TickGroup = TG_PostPhysics;
	static ConstructorHelpers::FObjectFinder<USkeletalMesh> Body(TEXT("/Game/Ruta/Modelos/Chata/SkeletalMeshes/Chata"));
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Rim(TEXT("/Game/Ruta/Modelos/Rueda/StaticMeshes/Rueda"));
	GetMesh()->SetSkeletalMesh(Body.Object);
	static ConstructorHelpers::FObjectFinder<UMaterialInterface> Paint(TEXT("/Game/Ruta/Taller/M_Esmalte"));
	Enamel = Paint.Object;
	GetMesh()->SetSimulatePhysics(true);
	GetMesh()->SetGenerateOverlapEvents(false);
	Sound = CreateDefaultSubobject<URutaAudio>(TEXT("Sonido"));
	Sound->SetupAttachment(GetMesh());
	Sound->SetAutoActivate(true);

	auto* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovementComponent());
	// Centro de masa bajo para estabilizar la chata en las curvas.
	Movement->Mass = 1650;
	Movement->bEnableCenterOfMassOverride = true;
	Movement->CenterOfMassOverride = FVector(0, 0, 55);
	Movement->DifferentialSetup.DifferentialType = EVehicleDifferential::RearWheelDrive;
	Movement->EngineSetup.MaxTorque = 395;
	Movement->EngineSetup.MaxRPM = 4900;
	// La curva expresa la fracción del par máximo disponible a cada régimen en RPM.
	auto* Curve = Movement->EngineSetup.TorqueCurve.GetRichCurve();
	Curve->AddKey(0, .58f);
	Curve->AddKey(1450, .9f);
	Curve->AddKey(2550, 1.f);
	Curve->AddKey(Movement->EngineSetup.MaxRPM, .7f);
	Movement->TransmissionSetup.FinalRatio = 3.65f;
	Movement->TransmissionSetup.ChangeUpRPM = 3950;
	Movement->TransmissionSetup.ChangeDownRPM = 1650;
	Movement->SetRequiresControllerForInputs(false);
	// pickup.py exporta primero las dos ruedas delanteras y luego las traseras.
	constexpr int32 FrontWheelCount = 2;
	constexpr int32 WheelCount = 4;
	Movement->WheelSetups.SetNum(WheelCount);

	for (int32 I = 0; I < WheelCount; ++I)
	{
		auto& Wheel = Movement->WheelSetups[I];
		Wheel.WheelClass = I < FrontWheelCount ? URutaFrontWheel::StaticClass() : URutaRearWheel::StaticClass();
		Wheel.BoneName = FName(*FString::Printf(TEXT("Eje%d"), I));
		auto* Tire = CreateDefaultSubobject<UStaticMeshComponent>(*FString::Printf(TEXT("Rueda%d"), I));
		Tire->SetupAttachment(GetMesh(), Wheel.BoneName);
		Tire->SetStaticMesh(Rim.Object);
		Tire->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Tires.Add(Tire);
	}

	Arm = CreateDefaultSubobject<USpringArmComponent>(TEXT("Seguimiento"));
	Arm->SetupAttachment(GetMesh());
	Arm->TargetArmLength = 695;
	Arm->TargetOffset = FVector(-10, 0, 174);
	Arm->bUsePawnControlRotation = true;
	Arm->bEnableCameraLag = true;
	Arm->CameraLagSpeed = 13;
	Arm->CameraLagMaxDistance = 95;
	auto* Camera = CreateDefaultSubobject<UCameraComponent>(TEXT("Camara"));
	Camera->SetupAttachment(Arm, USpringArmComponent::SocketName);
	Camera->FieldOfView = 79;
}

TConstArrayView<FRutaPaint> ARutaPickup::Palette()
{
	static const FRutaPaint Colors[] = {{TEXT("Rojo"), FColor(216, 63, 37)},
	                                    {TEXT("Azul"), FColor(35, 106, 190)},
	                                    {TEXT("Verde"), FColor(36, 132, 88)},
	                                    {TEXT("Crema"), FColor(233, 211, 165)},
	                                    {TEXT("Negro"), FColor(28, 32, 43)}};
	return MakeArrayView(Colors);
}

bool ARutaPickup::Repaint(int32 Index)
{

	if (!Enamel || !Palette().IsValidIndex(Index))
	{
		return false;
	}

	if (Index != 0)
	{

		if (!Coat)
		{
			Coat = UMaterialInstanceDynamic::Create(Enamel, this);
		}

		if (!Coat)
		{
			return false;
		}

		Coat->SetVectorParameterValue(TEXT("Esmalte"), FLinearColor::FromSRGBColor(Palette()[Index].Color));
	}

	// Quitar la instancia recupera los colores por vértice originales, incluidos los reflejos del capó.
	UMaterialInterface* Material = Index == 0 ? nullptr : Coat.Get();
	GetMesh()->SetMaterial(0, Material);

	for (auto& Tire : Tires)
	{
		Tire->SetMaterial(0, Material);
	}

	Finish = Index;
	return true;
}

void ARutaPickup::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	constexpr float IdleToleranceCmPerSec = 1.f;

	if (!Controller && GetVelocity().IsNearlyZero(IdleToleranceCmPerSec))
	{
		return;
	}

	const auto* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovementComponent());

	for (int32 I = 0; I < Movement->Wheels.Num(); ++I)
	{
		const auto* Wheel = Movement->Wheels[I].Get();
		Tires[I]->SetRelativeLocationAndRotation(FVector(0, 0, Wheel->GetSuspensionOffset()),
		                                         FRotator(Wheel->GetRotationAngle(), Wheel->GetSteerAngle(), 0));
	}

}

void ARutaPickup::Drive(float Throttle, float Brake, float Steering, bool bHandbrake)
{
	auto* Movement = CastChecked<UChaosWheeledVehicleMovementComponent>(GetVehicleMovementComponent());
	Sound->SetMotor(FMath::Max(Movement->GetEngineRotationSpeed(), URutaAudio::IdleRpm), Throttle, SpeedKmh());
	Movement->SetThrottleInput(Throttle);
	Movement->SetBrakeInput(Brake);
	Movement->SetSteeringInput(Steering);
	Movement->SetHandbrakeInput(bHandbrake);
}

void ARutaPickup::Park(bool bPark)
{
	Drive(0, 0, 0, bPark);

	if (bPark)
	{
		Sound->SetMotor(0, 0, 0);
	}

	GetVehicleMovementComponent()->SetParked(bPark);
	FollowYaw = GetActorRotation().Yaw;
}

void ARutaPickup::PlayBoxSound(bool bLift)
{
	Sound->Impact(bLift ? .11f : .27f);
}

void ARutaPickup::Recover(const FTransform& Pose)
{
	GetVehicleMovementComponent()->ResetVehicle();
	SetActorTransform(Pose, false, nullptr, ETeleportType::TeleportPhysics);
	GetMesh()->SetPhysicsLinearVelocity(FVector::ZeroVector);
	GetMesh()->SetPhysicsAngularVelocityInDegrees(FVector::ZeroVector);
	Park(Controller == nullptr);
}

FRotator ARutaPickup::ChaseAngle(float DeltaTime, float Orbit, float Pitch)
{
	FollowYaw =
	    FMath::RInterpTo(FRotator(0, FollowYaw, 0), FRotator(0, GetActorRotation().Yaw, 0), DeltaTime, 6.5f).Yaw;
	return FRotator(Pitch, FollowYaw + Orbit, 0);
}
