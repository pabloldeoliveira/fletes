#include "RutaDriveCheck.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "RutaGame.h"
#include "RutaGeometryCamera.h"
#include "RutaPortal.h"
#include "RutaLevel.h"
#include "RutaMover.h"
#include "RutaPickup.h"
#include "RutaTraffic.h"
#include "RutaTunnel.h"
#include "Components/StaticMeshComponent.h"
#include "EngineUtils.h"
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

	if (Stage == EStage::Workshop)
	{
		CheckWorkshop(PC);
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
	case EStage::Workshop:
		break;
	case EStage::Start:

		if (!CheckLanes(PC))
		{
			Finish(false, TEXT("Túnel ausente o carril obstruido"));
			return;
		}

		Photo(TEXT("RutaInicio"));
		Stage = FParse::Param(FCommandLine::Get(), TEXT("RutaTrafico")) ? EStage::Crossing : EStage::Loading;
		CrossingStart = Elapsed;

		if (FParse::Param(FCommandLine::Get(), TEXT("RutaGeometria")))
		{
			Stage = EStage::Geometry;
		}

		Next = Elapsed + 0.6;
		break;
	case EStage::Geometry:
		CheckGeometry(PC);
		break;
	case EStage::Crossing:
		CheckCrossing(PC);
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
		Stage = FParse::Param(FCommandLine::Get(), TEXT("RutaTaller")) ? EStage::Workshop : EStage::Start;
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

		// El mismo recorrido y la misma semilla permiten comparar las vistas. Nunca se guarda el nivel.

		if (Passage.IsValid() && FParse::Param(FCommandLine::Get(), TEXT("RutaHiperbolica")))
		{
			Passage->LaPosta->Destination = ERutaGeometry::Hyperbolic;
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

bool FRutaDriveCheck::CheckLanes(ARutaController& PC)
{
	UWorld* World = PC.GetWorld();
	TActorIterator<ARutaTraffic> Road(World);
	TActorIterator<ARutaTunnel> Tunnel(World);

	if (!Road || !Tunnel)
	{
		return false;
	}

	Traffic = *Road;
	Passage = *Tunnel;
	const FCollisionObjectQueryParams Static(ECC_WorldStatic);
	const FCollisionShape Truck = FCollisionShape::MakeBox(FVector(238, 96, 86));
	const FVector Lift(0, 0, 100);

	for (const auto* Lane : {&Traffic->Outbound, &Traffic->Inbound})
	{

		for (int32 I = 0; I < Lane->Num(); ++I)
		{
			const FVector A = (*Lane)[I] + Lift;
			const FVector B = (*Lane)[(I + 1) % Lane->Num()] + Lift;
			FHitResult Hit;

			if (World->SweepSingleByObjectType(Hit, A, B, (B - A).Rotation().Quaternion(), Static, Truck))
			{
				UE_LOG(LogTemp, Error, TEXT("RUTA_TUNEL Bloqueo en %s por %s"), *A.ToString(),
				       *GetNameSafe(Hit.GetComponent()));
				return false;
			}

		}

	}

	return Traffic->Outbound.Num() > 2 && Traffic->Inbound.Num() > 2;
}

void FRutaDriveCheck::CheckCrossing(ARutaController& PC)
{
	// El carril de salida va hacia Y negativo en la recta después del túnel.
	const FVector Spot(15224, -2140, 98);
	constexpr double MaxWaitSeconds = 18;

	if (Elapsed - CrossingStart > MaxWaitSeconds)
	{
		Finish(false, TEXT("El tráfico no dio paso al peatón o no retomó la marcha"));
		return;
	}

	if (WaitingCar.IsValid())
	{

		if (bCrossing)
		{

			if (FVector::Dist(StoppedAt, WaitingCar->GetComponentLocation()) > 3)
			{
				Finish(false, TEXT("Un auto avanzó con el peatón en su carril"));
				return;
			}

			PC.Driver->SetActorTransform(StartDriver, false, nullptr, ETeleportType::TeleportPhysics);
			PC.SetControlRotation(FRotator(-15, StartDriver.Rotator().Yaw, 0));

			if (FParse::Param(FCommandLine::Get(), TEXT("RutaHiperbolica")))
			{
				PC.GetWorld()->GetSubsystem<URutaGeometry>()->SetGeometry(ERutaGeometry::Euclidean);
			}

			bCrossing = false;
		}
		else if (WaitingCar->GetComponentLocation().Y < Spot.Y - 250)
		{
			UE_LOG(LogTemp, Display, TEXT("RUTA_TRAFICO PASS frenado y reanudación"));
			Stage = EStage::Loading;
		}

		return;
	}

	TInlineComponentArray<UStaticMeshComponent*> Meshes(Traffic.Get());

	for (UStaticMeshComponent* Mesh : Meshes)
	{
		const FVector Delta = Mesh->GetComponentLocation() - Spot;

		if (FMath::Abs(Delta.X) > 130 || Delta.Y < -350 || Delta.Y > 2350)
		{
			continue;
		}

		if (!bCrossing)
		{
			return;
		}

		// 245 de semilargo, 105 de margen, 37 de cápsula y 18 de sonda. Tolerar 2 cm.

		if (FMath::Abs(Delta.Y - 405) < 2)
		{
			WaitingCar = Mesh;
			StoppedAt = Mesh->GetComponentLocation();
			Photo(TEXT("RutaRamal"));
			Next = Elapsed + .6;
			return;
		}

	}

	if (!bCrossing)
	{
		StartDriver = PC.Driver->GetActorTransform();
		PC.Driver->SetActorLocationAndRotation(Spot, FRotator(0, 90, 0), false, nullptr,
		                                       ETeleportType::TeleportPhysics);
		PC.SetControlRotation(FRotator(-11, 90, 0));

		// En el ensayo combinado se observa el frenado desde el destino de la boca lateral.

		if (Passage.IsValid() && FParse::Param(FCommandLine::Get(), TEXT("RutaHiperbolica")))
		{
			PC.GetWorld()->GetSubsystem<URutaGeometry>()->SetGeometry(Passage->Autopista->Destination);
		}

		bCrossing = true;
	}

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

	// Entrar al carril derecho tras el playón y volver al centro para descargar.
	const double LaneWeight =
	    FMath::Clamp(FMath::Min(Road[RoadIndex].X, Road.Last().X - Road[RoadIndex].X) / 3500., 0., 1.);
	const FVector Aim = Road[RoadIndex] + FVector(0, 224 * LaneWeight, 0) - Position;
	const float Error = FMath::FindDeltaAngleDegrees(float(Truck.GetActorRotation().Yaw), float(Aim.Rotation().Yaw));
	const float Steer = FMath::Clamp(Error / FullSteerDegrees, -1.f, 1.f);
	const double Remaining = Road.Last().X - Position.X;
	const float Speed = Truck.SpeedKmh();

	// Distancia de frenado v²/(2a) con desaceleración estimada en cm/s².
	constexpr double DecelerationCmPerSec2 = 575;
	const double BrakingCm = FMath::Square(Speed / ARutaPickup::CmPerSecondToKmh) / (2 * DecelerationCmPerSec2);
	const bool bStop = Remaining < ArrivalToleranceCm || Remaining < BrakingCm;
	const double Gap = Traffic->Headway(Truck.GetActorTransform());
	const float Limit = FMath::Clamp(float((Gap - 715) * .042), 0.f, CruiseKmh);
	const bool Brake = bStop || Speed > Limit + 2;
	Truck.Drive(!bStop && Speed < Limit, Brake && Speed > BrakeReleaseKmh, Steer,
	            (bStop || Gap < 715) && Speed < HandbrakeKmh);
	PC.SetControlRotation(Truck.ChaseAngle(Dt, 0, -14));

	if (Position.X >= 11150 && Position.X < 16950 && !FrameTimesMs.IsEmpty())
	{
		TunnelFramesMs.Add(FrameTimesMs.Last());
	}
	else if (Position.X >= 16950 && !FrameTimesMs.IsEmpty())
	{
		CurvedFramesMs.Add(FrameTimesMs.Last());
	}

	constexpr double Stations[] = {9710, 12000, 14350, 17800, 21400};
	const TCHAR* Captures[] = {TEXT("RutaPortal"), TEXT("RutaTunel"), TEXT("RutaCruce"), TEXT("RutaSalida"),
	                           TEXT("RutaCurva")};

	if (NextPortal < UE_ARRAY_COUNT(Stations) && Position.X >= Stations[NextPortal])
	{
		Photo(Captures[NextPortal++]);
	}

	if (!bPhoto && Position.X > Road.Last().X * 0.27)
	{
		Photo(TEXT("RutaViaje"));
		bPhoto = true;
	}

	if (bStop && Truck.Stopped() && PC.NearStore() && !FrameTimesMs.IsEmpty())
	{

		if (TunnelFramesMs.IsEmpty() || !Traffic->Circulating())
		{
			Finish(false, TEXT("Sin tráfico o sin cruce del túnel"));
			return;
		}

		if (CurvedFramesMs.IsEmpty() || !Passage.IsValid() || PC.GetWorld()->GetSubsystem<URutaGeometry>()->InPassage())
		{
			Finish(false, TEXT("No se completó el cruce de la galería"));
			return;
		}

		const auto Report = [&](const TCHAR* Id, TArray<double>& Times)
		{
			Times.Sort();
			const int32 Samples = Times.Num();
			double Total = 0;
			int32 Slow = 0;

			for (double Ms : Times)
			{
				Total += Ms;
				Slow += Ms > 1000. / 30.;
			}

			UE_LOG(LogTemp, Display, TEXT("%s PASS autos=%d frames=%d fps=%.1f p95_ms=%.2f max_ms=%.2f slow_frames=%d"),
			       Id, Traffic->Fleet.Num(), Samples, Samples * 1000. / Total, Times[int32(Samples * .95)],
			       Times.Last(), Slow);
		};
		Report(TEXT("RUTA_TUNEL"), TunnelFramesMs);
		Report(TEXT("RUTA_SALIDA"), CurvedFramesMs);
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

	if (!Passage.IsValid())
	{
		Finish(false, TEXT("El túnel ya no está en la ruta de prueba"));
		return;
	}

	const auto* Exit = Passage->LaPosta.Get();
	const auto Expected = Exit->bChangeOnExit ? Exit->Destination : ERutaGeometry::Euclidean;

	if (PC.GetWorld()->GetSubsystem<URutaGeometry>()->Current() != Expected)
	{
		Finish(false, TEXT("No se conservó el modo de La Posta tras bajar de la chata"));
		return;
	}

	const auto* Camera = Cast<ARutaGeometryCamera>(PC.PlayerCameraManager);

	if (Expected == ERutaGeometry::Spherical && (!Camera || !Camera->IsClosed() || Camera->Weights().Spherical != 1))
	{
		Finish(false, TEXT("No se conservó la vista esférica al descargar"));
		return;
	}

	if (FParse::Param(FCommandLine::Get(), TEXT("RutaHiperbolica")))
	{

		if (Expected != ERutaGeometry::Hyperbolic || !Camera || Camera->Weights().Hyperbolic != 1 ||
		    Camera->Amount() != 0)
		{
			Finish(false, TEXT("No se conservó la vista hiperbólica al bajar de la chata"));
			return;
		}

		UE_LOG(LogTemp, Display, TEXT("RUTA_HIPERBOLICA PASS"));
	}

	if (Visit == EVisit::Done && PC.Truck->FinishIndex() != 1)
	{
		Finish(false, TEXT("La chata perdió la pintura al completar el viaje"));
		return;
	}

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
