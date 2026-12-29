#include "RutaWorkshop.h"

#include "RutaConversation.h"
#include "RutaPickup.h"
#include "Camera/CameraComponent.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/PoseableMeshComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

ARutaWorkshop::ARutaWorkshop()
{
	PrimaryActorTick.bCanEverTick = true;
	PrimaryActorTick.bStartWithTickEnabled = false;
	auto* Base = CreateDefaultSubobject<USceneComponent>(TEXT("Taller"));
	Base->SetMobility(EComponentMobility::Static);
	SetRootComponent(Base);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Building(
	    TEXT("/Game/Ruta/Taller/TallerPeter/StaticMeshes/TallerPeter"));
	auto* Exterior = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Galpon"));
	Exterior->SetupAttachment(Base);
	Exterior->SetMobility(EComponentMobility::Static);
	Exterior->SetStaticMesh(Building.Object);
	Exterior->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Las dimensiones son las de taller.py. Mantener libre el vano del portón y el suelo de Chaos.
	const auto Block = [&](FName Name, FVector Center, FVector Size)
	{
		auto* Box = CreateDefaultSubobject<UBoxComponent>(Name);
		Box->SetupAttachment(Base);
		Box->SetMobility(EComponentMobility::Static);
		Box->SetRelativeLocation(Center);
		Box->InitBoxExtent(Size * 0.5);
		Box->SetCollisionProfileName(TEXT("BlockAll"));
		Box->SetGenerateOverlapEvents(false);
	};
	Block(TEXT("Oficina"), {-430, 630, 196}, {570, 585, 392});
	Block(TEXT("Mostrador"), {-233, 302, 76}, {252, 90, 152});
	Block(TEXT("Fondo"), {0, 909, 199}, {1430, 22, 390});
	Block(TEXT("Lateral"), {699, 630, 200}, {40, 600, 390});
	Block(TEXT("Techo"), {0, 608, 400}, {1520, 690, 30});
	Block(TEXT("Banco"), {125, 858, 55}, {423, 77, 110});
	Block(TEXT("Carro"), {527, 771, 70}, {157, 78, 138});
	Block(TEXT("Cubiertas"), {590, 471, 69}, {180, 94, 135});
	Block(TEXT("Repuestos"), {-727, 304, 56}, {88, 88, 110});
	Block(TEXT("Persiana"), {272, 347, 365}, {807, 35, 82});

	auto* Sign = CreateDefaultSubobject<UTextRenderComponent>(TEXT("Cartel"));
	Sign->SetupAttachment(Base);
	Sign->SetMobility(EComponentMobility::Static);
	Sign->SetRelativeLocationAndRotation(FVector(0, 224, 460), FRotator(0, -90, 0));
	Sign->SetText(NSLOCTEXT("Ruta", "Workshop", "TALLER DE PETER"));
	Sign->SetHorizontalAlignment(EHTA_Center);
	Sign->SetVerticalAlignment(EVRTA_TextCenter);
	Sign->SetWorldSize(113);
	Sign->SetTextRenderColor(FColor(255, 235, 174));
	Sign->SetCastShadow(false);

	Bay = CreateDefaultSubobject<UBoxComponent>(TEXT("Estacionamiento"));
	Bay->SetupAttachment(Base);
	Bay->SetRelativeLocation(FVector(205, 0, 0));
	Bay->InitBoxExtent(FVector(440, 230, 95));
	Bay->SetCollisionEnabled(ECollisionEnabled::NoCollision);
	Bay->SetGenerateOverlapEvents(false);

	static ConstructorHelpers::FObjectFinder<USkeletalMesh> Peter(
	    TEXT("/Game/Ruta/Cuadrilla/Peter/SkeletalMeshes/Peter"));
	auto* Capsule = CreateDefaultSubobject<UCapsuleComponent>(TEXT("Cuerpo"));
	Capsule->SetupAttachment(Base);
	Capsule->SetMobility(EComponentMobility::Static);
	Capsule->InitCapsuleSize(39, 96);
	Capsule->SetRelativeLocation(FVector(-500, 142, 103));
	Capsule->SetCollisionProfileName(TEXT("BlockAll"));
	Capsule->SetGenerateOverlapEvents(false);
	Mechanic = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Peter"));
	Mechanic->SetupAttachment(Capsule);
	Mechanic->SetRelativeLocationAndRotation(FVector(0, 0, -96), FRotator(0, -90, 0));
	Mechanic->SetSkinnedAssetAndUpdate(Peter.Object);
	Mechanic->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	Conversation = CreateDefaultSubobject<URutaConversation>(TEXT("Conversacion"));
	Conversation->SetupAttachment(Capsule);
	Conversation->SetRelativeLocation(FVector(0, 0, 54));
	Conversation->Speaker = FText::FromString(TEXT("Peter"));

	for (const TCHAR* Subtitle :
	     {TEXT("¡Epetacular! ¿Te pinto esa camioneta?"), TEXT("¿Cómo andás, fiera? Acá estamos, pintando."),
	      TEXT("¿De qué color la querés? Mirá que tengo de todo."),
	      TEXT("Te la dejo como nueva. ¡Hasta el perro se va a mirar en la chapa!"),
	      TEXT("¿Otro flete? Pará un rato, que recién puse la pava.")})
	{
		Conversation->Lines.AddDefaulted_GetRef().Subtitle = FText::FromString(Subtitle);
	}

	PreviewCamera = CreateDefaultSubobject<UCameraComponent>(TEXT("VistaPintura"));
	PreviewCamera->SetupAttachment(Base);
	PreviewCamera->FieldOfView = 53;
	PreviewCamera->bConstrainAspectRatio = false;
}

bool ARutaWorkshop::InReach(const FVector& Location) const
{
	return Conversation->InReach(Location);
}

FVector ARutaWorkshop::Counter() const
{
	return Mechanic->GetComponentLocation();
}

FVector ARutaWorkshop::ParkingSpot() const
{
	return Bay->GetComponentLocation();
}

bool ARutaWorkshop::Parked(const ARutaPickup& Truck) const
{
	const FVector Local = Bay->GetComponentTransform().InverseTransformPosition(Truck.GetActorLocation());
	return Truck.Stopped() && Truck.GetActorUpVector().Z > 0.85 &&
	       FBox::BuildAABB(FVector::ZeroVector, Bay->GetUnscaledBoxExtent()).IsInsideOrOn(Local);
}

void ARutaWorkshop::Talk(const FVector& Listener)
{

	if (!InReach(Listener))
	{
		return;
	}

	SpeechTime = 0;
	SpeechDuration = Conversation->Speak();
	const FVector ToPlayer = GetActorTransform().InverseTransformVectorNoScale(Listener - Counter());
	GreetingYaw = ToPlayer.Rotation().Yaw;
	SetActorTickEnabled(SpeechDuration > 0);
}

void ARutaWorkshop::Tick(float DeltaSeconds)
{
	Super::Tick(DeltaSeconds);
	SpeechTime += DeltaSeconds;
	// Entrada y salida suaves del gesto, en segundos. Los giros son locales y en grados.
	const float Blend = FMath::Clamp(FMath::Min(SpeechTime, SpeechDuration - SpeechTime) * 4.f, 0.f, 1.f);
	const float Wave = FMath::Sin(SpeechTime * 9.f);
	Mechanic->SetRelativeRotation(FRotator(0, -90 + Blend * FMath::FindDeltaAngleDegrees(-90.f, GreetingYaw), 0));
	const auto Pose = [this](FName Bone, FRotator Angle)
	{
		const int32 I = Mechanic->GetBoneIndex(Bone);

		if (Mechanic->BoneSpaceTransforms.IsValidIndex(I))
		{
			Mechanic->BoneSpaceTransforms[I].SetRotation(Angle.Quaternion());
		}

	};
	Pose(TEXT("Cabeza"), FRotator(Blend * (4 * Wave - 4), 0, Blend * 3));
	Pose(TEXT("Brazo_I"), FRotator(Blend * 32, 0, 0));
	Pose(TEXT("Codo_I"), FRotator(Blend * (93 + Wave * 16), 0, 0));
	Pose(TEXT("Codo_D"), FRotator(Blend * 18, 0, 0));
	Mechanic->MarkRefreshTransformDirty();

	if (SpeechTime >= SpeechDuration)
	{
		SetActorTickEnabled(false);
	}

}

void ARutaWorkshop::FrameTruck(const ARutaPickup& Truck)
{
	const FVector Focus = Truck.GetActorLocation() + FVector(0, 0, 48);
	const FVector Offset = GetActorRotation().RotateVector(FVector(412, -785, 263));
	PreviewCamera->SetWorldLocationAndRotation(Focus + Offset, (-Offset).Rotation());
}
