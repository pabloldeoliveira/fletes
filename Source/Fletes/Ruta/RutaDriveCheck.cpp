#include "RutaDriveCheck.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "RutaGame.h"
#include "RutaLevel.h"
#include "RutaMover.h"
#include "RutaPickup.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "Misc/AutomationTest.h"
#include "UnrealClient.h"

/** @brief Prueba la secuencia del encargo sin cargar un mapa. */
IMPLEMENT_SIMPLE_AUTOMATION_TEST(FRutaManifestTest, "Fletes.Ruta.Manifest",
                                 EAutomationTestFlags_ApplicationContextMask | EAutomationTestFlags::ProductFilter)

/**
 * @brief Verifica orden, conservación de cajones y rechazo de acciones inválidas.
 * @param Parameters Parámetros opcionales del ejecutor de Unreal.
 * @return Verdadero al completar la secuencia de comprobaciones.
 */
bool FRutaManifestTest::RunTest(const FString& Parameters)
{
	FRutaManifest Manifest;

	for (int32 Action = 0; Action < 2 * FRutaManifest::Capacity; ++Action)
	{
		const bool bLoading = Action < FRutaManifest::Capacity;
		const int32 Index = bLoading ? Action : 2 * FRutaManifest::Capacity - Action - 1;
		TestEqual(TEXT("Cajón antes de tomarlo"), Manifest.BoxIndex(), Index);
		TestFalse(TEXT("Fuera de alcance"), Manifest.Advance(false, false));
		TestFalse(TEXT("Al volante"), Manifest.Advance(true, true));
		TestTrue(TEXT("Levantar cajón"), Manifest.Advance(true, false));
		TestEqual(TEXT("Conservar el mismo cajón"), Manifest.BoxIndex(), Index);
		TestTrue(TEXT("Manos ocupadas"), Manifest.Carrying());
		TestFalse(TEXT("No soltar lejos del destino"), Manifest.Advance(false, false));
		TestTrue(TEXT("Conservar la carga al rechazar la acción"), Manifest.Carrying());
		TestTrue(TEXT("Apoyar cajón"), Manifest.Advance(true, false));
		TestFalse(TEXT("Manos libres"), Manifest.Carrying());
		TestEqual(TEXT("Cajones en la chata"), Manifest.Loaded(), bLoading ? Index + 1 : Index);
		TestEqual(TEXT("Cajones en destino"), Manifest.Delivered(), bLoading ? 0 : FRutaManifest::Capacity - Index);
	}

	TestTrue(TEXT("Entrega completa"), Manifest.Step() == ERutaStep::Complete);
	TestEqual(TEXT("Sin cajón pendiente"), Manifest.BoxIndex(), INDEX_NONE);
	TestFalse(TEXT("Impedir entrega duplicada"), Manifest.Advance(true, false));
	TestEqual(TEXT("Total entregado"), Manifest.Delivered(), FRutaManifest::Capacity);
	return true;
}

void FRutaDriveCheck::Photo(const TCHAR* Name)
{

	if (FParse::Param(FCommandLine::Get(), TEXT("RutaPhotos")))
	{
		FScreenshotRequest::RequestScreenshot(FString(Name) + TEXT(".png"), false, false);
	}

}

void FRutaDriveCheck::Finish(bool bPassed, const FString& Details)
{
	Stage = EStage::Finished;
	UE_LOG(LogTemp, Display, TEXT("RUTA_CHECK %s %s"), bPassed ? TEXT("PASS") : TEXT("FAIL"), *Details);
	FPlatformMisc::RequestExitWithStatus(false, bPassed ? 0 : 1);
}

void FRutaDriveCheck::Tick(ARutaController& PC, float Dt)
{

	if (Stage == EStage::Finished)
	{
		return;
	}

	constexpr double TimeoutSeconds = 78;
	constexpr double MaxHeightErrorCm = 250;
	Elapsed += Dt;
	const FVector Position = PC.Truck->GetActorLocation();

	if (Elapsed > TimeoutSeconds || FMath::Abs(Position.Z) > MaxHeightErrorCm ||
	    PC.Driver->GetActorLocation().Z < -MaxHeightErrorCm)
	{
		Finish(false, FString::Printf(TEXT("Etapa %d, chata %s, fletero %s"), static_cast<int32>(Stage),
		                              *Position.ToString(), *PC.Driver->GetActorLocation().ToString()));
		return;
	}

	if (Elapsed < Next)
	{
		return;
	}

	// Dejar tiempo entre acciones discretas. El movimiento se actualiza cada cuadro.
	Next = Elapsed + 0.25;

	switch (Stage)
	{
	case EStage::Selection:
		CheckCrew(PC);
		break;
	case EStage::Start:
		Photo(TEXT("RutaInicio"));
		Stage = EStage::Loading;
		Next = Elapsed + 0.6;
		break;
	case EStage::Loading:
	case EStage::Unloading:
		HandleFreight(PC);
		break;
	case EStage::Driving:
		Drive(PC, Dt);
		break;
	case EStage::Parking:
		PC.UseTruck();

		if (PC.Driving())
		{
			Finish(false, TEXT("El fletero no pudo bajar"));
			return;
		}

		Stage = EStage::Unloading;
		break;
	case EStage::Verify:
		Verify(PC);
		break;
	case EStage::Finished:
		break;
	}

}

void FRutaDriveCheck::CheckCrew(ARutaController& PC)
{
	const auto& Crew = PC.Route->Crew;

	if (!PC.Selecting() || Crew.Num() != 3)
	{
		Finish(false, TEXT("Falta el selector de la cuadrilla"));
		return;
	}

	if (Profile == Crew.Num())
	{
		int32 Number = 1;
		FParse::Value(FCommandLine::Get(), TEXT("RutaPersona="), Number);
		Profile = Number - 1;

		if (!Crew.IsValidIndex(Profile))
		{
			Finish(false, TEXT("RutaPersona fuera de rango"));
			return;
		}

		PC.SelectPerson(Profile);

		if (FParse::Param(FCommandLine::Get(), TEXT("RutaAlternativa")))
		{
			PC.ChangeOutfit();
		}

		Style = PC.OutfitIndex();
		PC.RepeatTrip();

		if (PC.Selecting() || PC.PersonIndex() != Profile)
		{
			Finish(false, TEXT("No se pudo confirmar el fletero"));
			return;
		}

		UE_LOG(LogTemp, Display, TEXT("RUTA_CREW PASS %s / %s"), *Crew[Profile].Name,
		       *Crew[Profile].Outfits[Style].Name);
		Stage = EStage::Start;
		Next = Elapsed + 0.7;
		return;
	}

	const auto& Person = Crew[Profile];

	if (bWaitingForPreview)
	{
		Photo(*FString::Printf(TEXT("RutaPersona%d_%d"), Profile + 1, Style));
		bWaitingForPreview = false;
		++Style;

		if (Style == Person.Outfits.Num())
		{
			Style = 0;
			++Profile;
		}

		return;
	}

	if (Style == 0)
	{
		PC.SelectPerson(Profile);
	}
	else
	{
		PC.ChangeOutfit();
	}

	if (!Person.Outfits.IsValidIndex(Style) || PC.PersonIndex() != Profile || PC.OutfitIndex() != Style ||
	    !PC.Driver->Wearing(Person.Mesh, Person.Outfits[Style].Atlas))
	{
		Finish(false, TEXT("Modelo o textura incorrectos en la cuadrilla"));
		return;
	}

	// El suavizado temporal necesita varios cuadros tras sustituir el cuerpo.
	bWaitingForPreview = true;
	Next = Elapsed + 0.45;
}

void FRutaDriveCheck::HandleFreight(ARutaController& PC)
{
	const ERutaStep Step = PC.Freight.Step();

	if (Step == ERutaStep::Complete)
	{
		Photo(TEXT("RutaEntrega"));
		Stage = EStage::Verify;
		Next = Elapsed + 1;
		return;
	}

	if (Stage == EStage::Loading && PC.Freight.Loaded() == FRutaManifest::Capacity)
	{
		PC.UseTruck();

		if (!PC.Driving())
		{
			Finish(false, TEXT("El fletero no pudo subir"));
			return;
		}

		Stage = EStage::Driving;
		Next = Elapsed + 0.65;
		return;
	}

	const FRutaInteraction Point = PC.Interaction();
	FVector Target = Point.Target;

	if (Step == ERutaStep::Load || Step == ERutaStep::Unload)
	{
		// Llegar por el lateral, fuera del chasis y al alcance de la caja.
		Target = PC.Truck->GetActorTransform().TransformPosition(FVector(-152, -162, 0));
	}

	constexpr double WalkToleranceCm = 35;
	const FVector Delta = Target - PC.Driver->GetActorLocation();
	PC.SetControlRotation(FRotator(-18, Delta.Rotation().Yaw, 0));

	if (Delta.Size2D() > WalkToleranceCm)
	{
		PC.Driver->AddMovementInput(Delta.GetSafeNormal2D());
		Next = Elapsed;
		return;
	}

	if (!Point.bInReach)
	{
		Finish(false, FString::Printf(TEXT("Fuera de alcance, fletero %s, carga %s"),
		                              *PC.Driver->GetActorLocation().ToString(), *Point.Target.ToString()));
		return;
	}

	PC.Cargo();
}

void FRutaDriveCheck::Drive(ARutaController& PC, float Dt)
{
	const double Now = FPlatformTime::Seconds();

	if (PreviousFrame > 0)
	{
		FrameTimesMs.Add((Now - PreviousFrame) * 1000.);
	}
	else
	{
		DriveStart = Now;
	}

	PreviousFrame = Now;
	Next = Elapsed;

	// En Paso del Pino la coordenada X aumenta desde el galpón hasta el almacén.
	constexpr double LookAheadCm = 1260;
	constexpr float FullSteerDegrees = 28.f;
	constexpr float CruiseKmh = 62.f;
	constexpr double ArrivalToleranceCm = 140;
	constexpr float BrakeReleaseKmh = 3.f;
	constexpr float HandbrakeKmh = 8.f;
	const auto& Road = PC.Route->Road;
	auto& Truck = *PC.Truck;
	const FVector Position = Truck.GetActorLocation();

	while (RoadIndex + 1 < Road.Num() && Road[RoadIndex].X < Position.X + LookAheadCm)
	{
		++RoadIndex;
	}

	const FVector Aim = Road[RoadIndex] - Position;
	const float Error = FMath::FindDeltaAngleDegrees(float(Truck.GetActorRotation().Yaw), float(Aim.Rotation().Yaw));
	const float Steer = FMath::Clamp(Error / FullSteerDegrees, -1.f, 1.f);
	const double Remaining = Road.Last().X - Position.X;
	const float Speed = Truck.SpeedKmh();

	// Distancia de frenado v²/(2a) con desaceleración estimada en cm/s².
	constexpr double DecelerationCmPerSec2 = 575;
	const double BrakingCm = FMath::Square(Speed / ARutaPickup::CmPerSecondToKmh) / (2 * DecelerationCmPerSec2);
	const bool bStop = Remaining < ArrivalToleranceCm || Remaining < BrakingCm;
	Truck.Drive(!bStop && Speed < CruiseKmh, bStop && Speed > BrakeReleaseKmh, Steer, bStop && Speed < HandbrakeKmh);
	PC.SetControlRotation(Truck.ChaseAngle(Dt, 0, -14));

	if (!bPhoto && Position.X > Road.Last().X * 0.27)
	{
		Photo(TEXT("RutaViaje"));
		bPhoto = true;
	}

	if (bStop && Truck.Stopped() && PC.NearStore() && !FrameTimesMs.IsEmpty())
	{
		Truck.Park(true);
		ReportDrive(Position);
		Stage = EStage::Parking;
		Next = Elapsed + 0.5;
	}

}

void FRutaDriveCheck::ReportDrive(const FVector& Position)
{
	constexpr double FrameBudgetMs = 1000. / 30.;
	const double Seconds = PreviousFrame - DriveStart;
	const int32 Count = FrameTimesMs.Num();
	FrameTimesMs.Sort();

	// Al ordenar, los cuadros fuera de presupuesto quedan agrupados al final.
	int32 SlowFrames = 0;

	while (SlowFrames < Count && FrameTimesMs[Count - SlowFrames - 1] > FrameBudgetMs)
	{
		++SlowFrames;
	}

	UE_LOG(LogTemp, Display,
	       TEXT("RUTA_DRIVE frames=%d seconds=%.2f fps=%.1f p95_ms=%.2f max_ms=%.2f slow_frames=%d position=%s"), Count,
	       Seconds, Count / Seconds, FrameTimesMs[int32(Count * .95)], FrameTimesMs.Last(), SlowFrames,
	       *Position.ToString());
}

void FRutaDriveCheck::Verify(const ARutaController& PC)
{
	const auto& Person = PC.Route->Crew[Profile];

	if (!PC.Driver->Wearing(Person.Mesh, Person.Outfits[Style].Atlas))
	{
		Finish(false, TEXT("Cambió la apariencia al subir o bajar de la chata"));
		return;
	}

	for (int32 I = 0; I < PC.Boxes.Num(); ++I)
	{

		if (!PC.Boxes[I]->GetActorLocation().Equals(PC.Slot(true, I), 1))
		{
			Finish(false, TEXT("Falta un cajón en el playón de entrega"));
			return;
		}

	}

	Finish(PC.Freight.Delivered() == FRutaManifest::Capacity,
	       FString::Printf(TEXT("Entregados %d/%d"), PC.Freight.Delivered(), FRutaManifest::Capacity));
}
#endif
