#include "RutaGame.h"

#include "RutaHUD.h"
#include "RutaGeometryCamera.h"
#include "RutaLevel.h"
#include "RutaMover.h"
#include "RutaPickup.h"
#include "RutaWorkshop.h"
#include "RutaConversation.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/InputComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerInput.h"
#include "Kismet/GameplayStatics.h"
#include "Kismet/KismetSystemLibrary.h"
#include "UObject/ConstructorHelpers.h"
#if WITH_DEV_AUTOMATION_TESTS
#include "RutaDriveCheck.h"
#endif

namespace
{
	// Distancias en cm respecto del centro de la cabina y de la caja.
	constexpr double MaxCabHeightCm = 210;
	constexpr double MaxCabLengthCm = 326;
	constexpr double MaxCabWidthCm = 253;
	constexpr double MinTruckUpZ = 0.55;
	constexpr double BedReachCm = 227;
	constexpr double CrateReachCm = 175;
	constexpr double VerticalReachCm = 160;
	constexpr double CrateSpacingCm = 103;
	constexpr double MinGroundNormalZ = 0.7;
	constexpr float DefaultPitchDegrees = -15.f;
	// Separar las caras en pantalla sin bloquear el giro libre del mouse al hablar.
	constexpr float ConversationPitchDegrees = -7.f;
	constexpr float ConversationYawOffsetDegrees = -42.f;
	constexpr float MouseYawScale = 0.22f;
	constexpr float MousePitchScale = 0.19f;
} // namespace

ARutaMode::ARutaMode()
{
	DefaultPawnClass = ARutaMover::StaticClass();
	PlayerControllerClass = ARutaController::StaticClass();
	HUDClass = ARutaHUD::StaticClass();
}

ARutaController::ARutaController()
{
	PlayerCameraManagerClass = ARutaGeometryCamera::StaticClass();
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Box(TEXT("/Game/Ruta/Modelos/Cajon/StaticMeshes/Cajon"));
	Crate = Box.Object;
}

void ARutaController::OnPossess(APawn* InPawn)
{
	Super::OnPossess(InPawn);
	GetWorld()->GetSubsystem<URutaGeometry>()->ForgetPath();

	if (ARutaMover* Walker = Cast<ARutaMover>(InPawn))
	{
		Driver = Walker;

		if (bSelecting && Ready())
		{
			SelectPerson(Person);
		}

	}

	Pitch = DefaultPitchDegrees;
	Orbit = 0;
	SetControlRotation(FRotator(Pitch, InPawn->GetActorRotation().Yaw, 0));
}

bool ARutaController::ProjectMarker(const FVector& Point, FVector2D& Screen) const
{
	const auto* Camera = Cast<ARutaGeometryCamera>(PlayerCameraManager);
	return ProjectWorldLocationToScreen(Camera ? Camera->View().Project(Point) : Point, Screen, true);
}

bool ARutaController::PostProcessWorldToScreen(FVector WorldLocation, FVector2D& ScreenLocation,
                                               bool bPlayerViewportRelative) const
{

	if (!Super::PostProcessWorldToScreen(WorldLocation, ScreenLocation, bPlayerViewportRelative))
	{
		return false;
	}

	const auto* Camera = Cast<ARutaGeometryCamera>(PlayerCameraManager);

	if (Camera && Camera->Amount() != 0)
	{
		int32 Width = 0, Height = 0;
		GetViewportSize(Width, Height);

		if (Width > 0 && Height > 0)
		{
			const FVector2D Center(Width * .5, Height * .5);
			ScreenLocation = Center + Center * FRutaLens::Display((ScreenLocation - Center) / Center, Camera->Amount());
		}

	}

	return true;
}

void ARutaController::SetupInputComponent()
{
	Super::SetupInputComponent();
	InputComponent->BindKey(EKeys::Left, IE_Pressed, this, &ARutaController::PreviousPerson);
	InputComponent->BindKey(EKeys::Up, IE_Pressed, this, &ARutaController::PreviousPerson);
	InputComponent->BindKey(EKeys::Right, IE_Pressed, this, &ARutaController::NextPerson);
	InputComponent->BindKey(EKeys::Down, IE_Pressed, this, &ARutaController::NextPerson);
	InputComponent->BindKey(EKeys::C, IE_Pressed, this, &ARutaController::ChangeOutfit);
	InputComponent->BindKey(EKeys::V, IE_Pressed, this, &ARutaController::SwitchView);
	InputComponent->BindKey(EKeys::One, IE_Pressed, this, &ARutaController::ChooseHyperbolic).bExecuteWhenPaused = true;
	InputComponent->BindKey(EKeys::Two, IE_Pressed, this, &ARutaController::ChooseSpherical).bExecuteWhenPaused = true;
	InputComponent->BindKey(EKeys::G, IE_Pressed, this, &ARutaController::Cargo);
	InputComponent->BindKey(EKeys::E, IE_Pressed, this, &ARutaController::UseTruck);
	InputComponent->BindKey(EKeys::Enter, IE_Pressed, this, &ARutaController::RepeatTrip);
	InputComponent->BindKey(EKeys::Escape, IE_Pressed, this, &ARutaController::TogglePause).bExecuteWhenPaused = true;
	InputComponent->BindKey(EKeys::P, IE_Pressed, this, &ARutaController::TogglePause).bExecuteWhenPaused = true;
	InputComponent->BindKey(EKeys::Q, IE_Pressed, this, &ARutaController::QuitFromPause).bExecuteWhenPaused = true;
	InputComponent->BindKey(EKeys::R, IE_Pressed, this, &ARutaController::HandleReset).bExecuteWhenPaused = true;
}

void ARutaController::SwitchView()
{
	auto* Camera = Cast<ARutaGeometryCamera>(PlayerCameraManager);

	if (Camera && CanInteract())
	{
		Camera->ToggleVariant(GetWorld()->GetSubsystem<URutaGeometry>()->Current());
	}

}

void ARutaController::ChooseHyperbolic()
{

	if (UGameplayStatics::IsGamePaused(this))
	{
		CastChecked<ARutaGeometryCamera>(PlayerCameraManager)->ToggleVariant(ERutaGeometry::Hyperbolic);
	}

}

void ARutaController::ChooseSpherical()
{

	if (UGameplayStatics::IsGamePaused(this))
	{
		CastChecked<ARutaGeometryCamera>(PlayerCameraManager)->ToggleVariant(ERutaGeometry::Spherical);
	}

}

void ARutaController::TogglePause()
{

	if (Painting())
	{
		ClosePaint(false);
		return;
	}

	if (bSelecting)
	{
		return;
	}

	SetPause(!UGameplayStatics::IsGamePaused(this));
}

void ARutaController::QuitFromPause()
{

	if (bSelecting || UGameplayStatics::IsGamePaused(this))
	{
		UKismetSystemLibrary::QuitGame(this, this, EQuitPreference::Quit, false);
	}

}

void ARutaController::HandleReset()
{

	if (UGameplayStatics::IsGamePaused(this))
	{
		UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
	}
	else if (CanInteract())
	{
		Recover();
	}

}

void ARutaController::RepeatTrip()
{

	if (Painting())
	{
		ClosePaint(true);
		return;
	}

	if (bSelecting)
	{
		ConfirmPerson();
		return;
	}

	if (CanInteract() && Freight.Step() == ERutaStep::Complete)
	{
		UGameplayStatics::OpenLevel(this, FName(*UGameplayStatics::GetCurrentLevelName(this)));
	}

}

void ARutaController::BeginPlay()
{
	Super::BeginPlay();

	for (TActorIterator<ARutaWorkshop> It(GetWorld()); It; ++It)
	{
		Shop = *It;
		break;
	}

	for (TActorIterator<ARutaJob> It(GetWorld()); It; ++It)
	{
		Route = *It;
		break;
	}

	if (!ensure(Route && Route->Road.Num() >= 2 && Crate))
	{
		return;
	}

	FActorSpawnParameters Params;
	Params.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn;
	Truck = GetWorld()->SpawnActor<ARutaPickup>(
	    ARutaPickup::StaticClass(), Route->GetActorLocation() + FVector(0, 0, 21), Route->GetActorRotation(), Params);

	if (!ensure(IsValid(Truck)))
	{
		return;
	}

	Truck->Park(true);

	for (int32 I = 0; I < FRutaManifest::Capacity; ++I)
	{
		auto* Box = GetWorld()->SpawnActor<AStaticMeshActor>(AStaticMeshActor::StaticClass(), Slot(false, I),
		                                                     FRotator::ZeroRotator, Params);

		if (!ensure(IsValid(Box)))
		{
			return;
		}

		auto* Mesh = Box->GetStaticMeshComponent();
		Mesh->SetMobility(EComponentMobility::Movable);
		Mesh->SetCollisionEnabled(ECollisionEnabled::NoCollision);
		Mesh->SetStaticMesh(Crate);
		Boxes.Add(Box);
	}

	bShowMouseCursor = true;
	bEnableClickEvents = true;
	SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
	SelectPerson(0);
#if WITH_DEV_AUTOMATION_TESTS

	if (FParse::Param(FCommandLine::Get(), TEXT("RutaCheck")))
	{
		Check = MakeShared<FRutaDriveCheck>();
	}

#endif
}

bool ARutaController::Ready() const
{
	return IsValid(Driver) && IsValid(Truck) && IsValid(Route) && GetPawn() && Boxes.Num() == FRutaManifest::Capacity;
}

bool ARutaController::CanInteract() const
{
	return !bSelecting && !Painting() && Ready() && !UGameplayStatics::IsGamePaused(this);
}

bool ARutaController::NearPeter() const
{
	return IsValid(Shop) && IsValid(Driver) && !Driving() && Shop->InReach(Driver->GetActorLocation());
}

bool ARutaController::Painted() const
{
	return GetWorld()->GetTimeSeconds() < PaintedUntil;
}

void ARutaController::PreviewPaint(int32 Index)
{

	if (Painting() && Ready())
	{
		Truck->Repaint(Index);
	}

}

void ARutaController::ClosePaint(bool bApply)
{

	if (!Painting())
	{
		return;
	}

	if (bApply && NearPeter() && Shop->Parked(*Truck))
	{
		PaintedUntil = GetWorld()->GetTimeSeconds() + 3;
	}
	else if (IsValid(Truck))
	{
		Truck->Repaint(OriginalPaint);
	}

	OriginalPaint = INDEX_NONE;
	SetViewTarget(Driver);
	bShowMouseCursor = false;
	bEnableClickEvents = false;
	SetInputMode(FInputModeGameOnly());
}

void ARutaController::ShowPerson(int32 Index, int32 Style)
{

	if (!bSelecting || !Ready() || !Route->Crew.IsValidIndex(Index))
	{
		return;
	}

	const auto& Profile = Route->Crew[Index];

	if (Profile.Outfits.IsValidIndex(Style) && Driver->Dress(Profile.Mesh, Profile.Outfits[Style].Atlas))
	{
		Person = Index;
		Outfit = Style;
		Driver->Preview(true);
	}

}

void ARutaController::SelectPerson(int32 Index)
{
	ShowPerson(Index, 0);
}

void ARutaController::NextPerson()
{

	if (Painting())
	{
		PreviewPaint((Truck->FinishIndex() + 1) % ARutaPickup::Palette().Num());
		return;
	}

	if (bSelecting && Route && !Route->Crew.IsEmpty())
	{
		SelectPerson((Person + 1) % Route->Crew.Num());
	}

}

void ARutaController::PreviousPerson()
{

	if (Painting())
	{
		const int32 Count = ARutaPickup::Palette().Num();
		PreviewPaint((Truck->FinishIndex() + Count - 1) % Count);
		return;
	}

	if (bSelecting && Route && !Route->Crew.IsEmpty())
	{
		SelectPerson((Person + Route->Crew.Num() - 1) % Route->Crew.Num());
	}

}

void ARutaController::ChangeOutfit()
{

	if (Painting())
	{
		ClosePaint(false);
		return;
	}

	if (CanInteract() && NearPeter() && !Freight.Carrying() && Shop->Parked(*Truck))
	{
		Driver->GetCharacterMovement()->StopMovementImmediately();
		OriginalPaint = Truck->FinishIndex();
		Shop->Conversation->Silence();
		Shop->FrameTruck(*Truck);
		SetViewTarget(Shop);
		bShowMouseCursor = true;
		bEnableClickEvents = true;
		SetInputMode(FInputModeGameAndUI().SetHideCursorDuringCapture(false));
		return;
	}

	if (bSelecting && Route && Route->Crew.IsValidIndex(Person))
	{
		const int32 Count = Route->Crew[Person].Outfits.Num();

		if (Count > 0)
		{
			ShowPerson(Person, (Outfit + 1) % Count);
		}

	}

}

void ARutaController::ConfirmPerson()
{

	if (!bSelecting || !Ready())
	{
		return;
	}

	bSelecting = false;
	Driver->Preview(false);
	bShowMouseCursor = false;
	bEnableClickEvents = false;
	SetInputMode(FInputModeGameOnly());
}

bool ARutaController::Driving() const
{
	return Truck && GetPawn() == Truck;
}

FVector ARutaController::Slot(bool bDelivery, int32 Index) const
{
	const double Center = (FRutaManifest::Capacity - 1) * 0.5;
	// Los playones están 7 cm por encima del plano usado para las colisiones.
	return (bDelivery ? Route->Delivery : Route->Pickup) + FVector((Index - Center) * CrateSpacingCm, 0, 7);
}

bool ARutaController::CanEnter() const
{
	const FVector Local = Truck->GetActorTransform().InverseTransformPosition(Driver->GetActorLocation());
	return !Freight.Carrying() && FMath::Abs(Local.Z) < MaxCabHeightCm && FMath::Abs(Local.X) < MaxCabLengthCm &&
	       FMath::Abs(Local.Y) < MaxCabWidthCm && Truck->GetActorUpVector().Z > MinTruckUpZ;
}

bool ARutaController::NearStore() const
{
	return FVector::Dist2D(Truck->Bed(), Route->Delivery) < Route->ParkingRadiusCm;
}

FRutaInteraction ARutaController::Interaction() const
{
	FRutaInteraction Result;
	const ERutaStep Step = Freight.Step();

	if (Step == ERutaStep::Complete || Driving() || (Step == ERutaStep::Unload && !NearStore()))
	{
		return Result;
	}

	const bool bBed = Step == ERutaStep::Load || Step == ERutaStep::Unload;
	Result.Target = bBed ? Truck->Bed() : Slot(Step == ERutaStep::Deliver, Freight.BoxIndex());
	const FVector Here = Driver->GetActorLocation();
	Result.bInReach = FVector::Dist2D(Here, Result.Target) < (bBed ? BedReachCm : CrateReachCm) &&
	                  FMath::Abs(Here.Z - Result.Target.Z) < VerticalReachCm;
	return Result;
}

FRutaPrompt ARutaController::Prompt() const
{
	FRutaPrompt PromptData;
	const auto Step = Freight.Step();

	if (Step == ERutaStep::Complete)
	{
		PromptData.Task = TEXT("¡Flete entregado!");
		PromptData.Action = TEXT("[ENTER]   Hacer otro viaje");
		return PromptData;
	}

	const bool bTravel = Step == ERutaStep::Unload && !NearStore();

	if (Driving() || bTravel)
	{
		const bool bDestination = Step == ERutaStep::Unload;
		PromptData.Target = bDestination ? Route->Delivery : Route->Pickup;
		PromptData.Task = bDestination ? Route->Destination.ToString() : TEXT("Volvé al galpón");

		if (!Driving())
		{
			PromptData.Target = Truck->GetActorLocation();
			PromptData.Action = CanEnter() ? TEXT("[E]   Subir a la chata") : TEXT("Acercate a la chata");
		}
		else if (FVector::Dist2D(Truck->Bed(), PromptData.Target) < Route->ParkingRadiusCm)
		{
			PromptData.Action = Truck->Stopped() ? TEXT("[E]   Bajar") : TEXT("Frená junto al playón");
		}
		else
		{
			PromptData.Action = TEXT("Seguí el camino hasta el playón");
		}

		return PromptData;
	}

	const FRutaInteraction Point = Interaction();
	PromptData.Target = Point.Target;

	switch (Step)
	{
	case ERutaStep::Collect:
		PromptData.Task = TEXT("Buscá un cajón");
		PromptData.Action = Point.bInReach ? TEXT("[G]   Levantar cajón") : TEXT("Acercate al cajón marcado");
		break;
	case ERutaStep::Load:
		PromptData.Task = TEXT("Cargá la chata");
		PromptData.Action = Point.bInReach ? TEXT("[G]   Cargar cajón") : TEXT("Llevalo a la caja de la chata");
		break;
	case ERutaStep::Unload:
		PromptData.Task = TEXT("Descargá la chata");
		PromptData.Action = Point.bInReach ? TEXT("[G]   Retirar cajón") : TEXT("Acercate a la caja de la chata");
		break;
	case ERutaStep::Deliver:
		PromptData.Task = TEXT("Entregá el cajón");
		PromptData.Action = Point.bInReach ? TEXT("[G]   Dejar cajón") : TEXT("Llevalo al playón verde");
		break;
	default:
		break;
	}

	return PromptData;
}

void ARutaController::Cargo()
{

	if (!CanInteract())
	{
		return;
	}

	const ERutaStep Step = Freight.Step();
	const int32 I = Freight.BoxIndex();

	if (!Boxes.IsValidIndex(I) || !IsValid(Boxes[I]) || !Freight.Advance(Interaction().bInReach, Driving()))
	{
		return;
	}

	auto* Box = Boxes[I].Get();
	Driver->Carry(Freight.Carrying());
	Truck->PlayBoxSound(Freight.Carrying());

	if (Freight.Carrying())
	{
		Box->AttachToActor(Driver, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		Box->SetActorRelativeLocation(FVector(47, 0, 7));
		Box->SetActorRelativeRotation(FRotator(0, 90, 0));
	}
	else if (Step == ERutaStep::Load)
	{
		Box->AttachToActor(Truck, FAttachmentTransformRules::SnapToTargetNotIncludingScale);
		// El piso está a 115 cm. Los cajones se cargan desde la cabina hacia el portón.
		Box->SetActorRelativeLocation(FVector(-59 - 71 * I, 0, 115));
	}
	else
	{
		Box->DetachFromActor(FDetachmentTransformRules::KeepWorldTransform);
		Box->SetActorLocationAndRotation(Slot(true, I), FRotator::ZeroRotator);
	}

}

bool ARutaController::PlaceDriver()
{
	const FRotationMatrix Frame(FRotator(0, Truck->GetActorRotation().Yaw, 0));
	// Dejar 1 cm alrededor de la cápsula y 4 cm de despeje sobre el suelo.
	const auto* Capsule = Driver->GetCapsuleComponent();
	const float HalfHeight = Capsule->GetScaledCapsuleHalfHeight();
	const auto Clearance = FCollisionShape::MakeCapsule(Capsule->GetScaledCapsuleRadius() + 1, HalfHeight + 1);
	FCollisionQueryParams Query(SCENE_QUERY_STAT(RutaExit), false, Driver);

	for (const FVector& Offset : {FVector(25, -182, 0), FVector(25, 182, 0), FVector(-321, 0, 0)})
	{
		const FVector Point = Truck->GetActorLocation() + Frame.TransformVector(Offset);
		FHitResult Hit;

		if (!GetWorld()->LineTraceSingleByChannel(Hit, Point + FVector(0, 0, 175), Point - FVector(0, 0, 285),
		                                          ECC_Visibility, Query) ||
		    Hit.ImpactNormal.Z < MinGroundNormalZ || Hit.GetActor() == Truck)
		{
			continue;
		}

		const FVector Spot = Hit.ImpactPoint + FVector(0, 0, HalfHeight + 4);

		if (!GetWorld()->OverlapBlockingTestByChannel(Spot, FQuat::Identity, ECC_Pawn, Clearance, Query))
		{
			Driver->SetActorLocationAndRotation(Spot, FRotator(0, Truck->GetActorRotation().Yaw - 115, 0), false,
			                                    nullptr, ETeleportType::TeleportPhysics);
			return true;
		}

	}

	return false;
}

void ARutaController::UseTruck()
{

	if (!CanInteract())
	{
		return;
	}

	if (Driving())
	{

		if (!Truck->Stopped() || !PlaceDriver())
		{
			return;
		}

		Truck->Park(true);
		Driver->SetSeated(false);
		Possess(Driver);
	}
	else if (NearPeter())
	{
		PaintedUntil = 0;
		const FVector Listener = Driver->GetActorLocation();
		const float Bearing = (Shop->Counter() - Listener).Rotation().Yaw;
		Pitch = ConversationPitchDegrees;
		SetControlRotation(FRotator(Pitch, Bearing + ConversationYawOffsetDegrees, 0));
		Shop->Talk(Listener);
	}
	else if (CanEnter())
	{
		Driver->SetSeated(true);
		Possess(Truck);
		Truck->Park(false);
	}

}

void ARutaController::ReturnToRoad(int32 Index)
{
	GetWorld()->GetSubsystem<URutaGeometry>()->ForgetPath();
	const auto& Road = Route->Road;
	const FVector Direction = Road[FMath::Min(Index + 1, Road.Num() - 1)] - Road[FMath::Max(0, Index - 1)];
	Truck->Recover(FTransform(Direction.Rotation(), Road[Index] + FVector(0, 0, 32)));

	if (!Driving())
	{
		PlaceDriver();
		SetControlRotation(FRotator(DefaultPitchDegrees, Driver->GetActorRotation().Yaw, 0));
	}

}

void ARutaController::Recover()
{
	const auto& Road = Route->Road;
	const FVector Here = Truck->GetActorLocation();
	int32 Nearest = 0;

	for (int32 I = 1; I < Road.Num(); ++I)
	{

		if (FVector::DistSquared2D(Here, Road[I]) < FVector::DistSquared2D(Here, Road[Nearest]))
		{
			// Evitar que R coloque la chata encima de un auto que está pasando.
			const FCollisionObjectQueryParams Traffic(ECC_WorldDynamic);
			const auto Clearance = FCollisionShape::MakeBox(FVector(460, 310, 92));

			if (GetWorld()->OverlapAnyTestByObjectType(
			        Road[I] + FVector(0, 0, 110), FQuat::Identity, Traffic, Clearance,
			        FCollisionQueryParams(SCENE_QUERY_STAT(RutaRecover), false, Truck)))
			{
				continue;
			}

			Nearest = I;
		}

	}

	ReturnToRoad(Nearest);
}

void ARutaController::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt);

	if (!Ready() || UGameplayStatics::IsGamePaused(this))
	{
		return;
	}

	if (!bSelecting && !Painting() && IsLocalController())
	{
		GetWorld()->GetSubsystem<URutaGeometry>()->Observe(GetPawn()->GetActorLocation());
	}

#if WITH_DEV_AUTOMATION_TESTS

	if (Check)
	{
		Check->Tick(*this, Dt);
		return;
	}

#endif

	if (bSelecting || Painting())
	{
		return;
	}

	const float X = PlayerInput->GetRawKeyValue(EKeys::MouseX);
	const float Y = PlayerInput->GetRawKeyValue(EKeys::MouseY);
	Pitch = FMath::Clamp(Pitch + Y * MousePitchScale, -56.f, 89.f);
	const float ArmPitch = FMath::Min(Pitch, MaxArmPitch);
	const float Steer = float(IsInputKeyDown(EKeys::D)) - float(IsInputKeyDown(EKeys::A));
	const bool bForward = IsInputKeyDown(EKeys::W);
	const bool bBack = IsInputKeyDown(EKeys::S);

	if (Driving())
	{
		Orbit =
		    IsInputKeyDown(EKeys::RightMouseButton) ? Orbit + X * MouseYawScale : FMath::FInterpTo(Orbit, 0.f, Dt, 5.f);
		SetControlRotation(Truck->ChaseAngle(Dt, Orbit, ArmPitch));
		Truck->Drive(bForward, bBack, Steer, IsInputKeyDown(EKeys::SpaceBar));
	}
	else
	{
		const float Yaw = GetControlRotation().Yaw + X * MouseYawScale;
		SetControlRotation(FRotator(ArmPitch, Yaw, 0));
		const FRotationMatrix Frame(FRotator(0, Yaw, 0));
		Driver->AddMovementInput(Frame.GetUnitAxis(EAxis::X), float(bForward) - float(bBack));
		Driver->AddMovementInput(Frame.GetUnitAxis(EAxis::Y), Steer);
	}

}

#if WITH_DEV_AUTOMATION_TESTS
void ARutaController::EndPlay(const EEndPlayReason::Type Reason)
{
	Check.Reset();
	Super::EndPlay(Reason);
}
#endif
