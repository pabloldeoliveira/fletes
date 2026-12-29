#include "RutaDriveCheck.h"

#if WITH_DEV_AUTOMATION_TESTS
#include "RutaConversation.h"
#include "RutaGame.h"
#include "RutaMover.h"
#include "RutaPickup.h"
#include "RutaWorkshop.h"

void FRutaDriveCheck::CheckWorkshop(ARutaController& PC)
{
	auto* Shop = PC.Shop.Get();

	if (!IsValid(Shop))
	{
		Finish(false, TEXT("No se encontró el taller de Peter"));
		return;
	}

	const double Now = FPlatformTime::Seconds();

	if (LastVisitFrame > 0)
	{
		VisitFrameTimes.Add(1000.0 * (Now - LastVisitFrame));
	}
	else
	{
		VisitStart = Now;
	}

	LastVisitFrame = Now;

	if (Elapsed < Next)
	{
		return;
	}

	const FVector Peter = Shop->Counter();
	const FVector Parking = Shop->ParkingSpot();
	const auto MoveTo = [&](const FVector& Location, float Yaw)
	{
		PC.Driver->SetActorLocationAndRotation(Location, FRotator(0, Yaw, 0), false, nullptr,
		                                       ETeleportType::TeleportPhysics);
		PC.SetControlRotation(FRotator(-10, Yaw, 0));
	};

	Next = Elapsed + 0.85;

	switch (Visit)
	{
	case EVisit::Approach:
		StartDriver = PC.Driver->GetActorTransform();
		StartTruck = PC.Truck->GetActorTransform();
		PC.UseTruck();
		PC.ChangeOutfit();

		if (PC.Painting() || PC.Driving() || !Shop->Conversation->CurrentLine().IsEmpty())
		{
			Finish(false, TEXT("Interacción fuera de alcance"));
			return;
		}

		MoveTo(FVector(-480, 90, 96), 68);
		Visit = EVisit::Speak;
		break;
	case EVisit::Speak:
	{

		if (!bVisitPhoto && FParse::Param(FCommandLine::Get(), TEXT("RutaPhotos")))
		{
			Photo(TEXT("RutaTaller"));
			bVisitPhoto = true;
			Next = Elapsed + 0.2;
			return;
		}

		bVisitPhoto = false;
		MoveTo(Peter + FVector(0, -152, 93), 90);
		PC.UseTruck();
		const FText First = Shop->Conversation->CurrentLine();
		const int32 FirstIndex = Shop->Conversation->LastLineIndex();
		PC.UseTruck();
		const FText Second = Shop->Conversation->CurrentLine();
		const bool Repeated =
		    Shop->Conversation->AvailableLines().Num() > 1 && FirstIndex == Shop->Conversation->LastLineIndex();
		PC.ChangeOutfit();

		if (First.IsEmpty() || Second.IsEmpty() || Repeated || PC.Painting() || PC.Driving())
		{
			Finish(false, TEXT("Falló el diálogo de Peter o se permitió pintar sin estacionar"));
			return;
		}

		Visit = EVisit::Park;
		break;
	}

	case EVisit::Park:

		if (!bVisitPhoto && FParse::Param(FCommandLine::Get(), TEXT("RutaPhotos")))
		{
			Photo(TEXT("RutaPeter"));
			bVisitPhoto = true;
			Next = Elapsed + 0.2;
			return;
		}

		bVisitPhoto = false;
		MoveTo(StartTruck.GetLocation() + FVector(60, -177, 84), 65);
		PC.UseTruck();

		if (!PC.Driving())
		{
			Finish(false, TEXT("No se pudo subir para ir al taller"));
			return;
		}

		// Aislar la interacción del estacionamiento de la trayectoria usada para medir la ruta.
		PC.Truck->Recover(FTransform(FRotator::ZeroRotator, Parking + FVector(0, 0, 24)));
		PC.Truck->Drive(0, 0, 0, true);
		Visit = EVisit::Exit;
		break;
	case EVisit::Exit:

		if (!Shop->Parked(*PC.Truck))
		{
			Finish(false, TEXT("El taller no reconoció la chata estacionada"));
			return;
		}

		PC.UseTruck();

		if (PC.Driving())
		{
			Finish(false, TEXT("No se pudo bajar en el taller"));
			return;
		}

		MoveTo(Peter + FVector(0, -152, 93), 90);
		Visit = EVisit::Counter;
		break;
	case EVisit::Counter:

		if (!bVisitPhoto && FParse::Param(FCommandLine::Get(), TEXT("RutaPhotos")))
		{
			Photo(TEXT("RutaMostrador"));
			bVisitPhoto = true;
			Next = Elapsed + 0.2;
			return;
		}

		bVisitPhoto = false;
		PC.ChangeOutfit();
		PC.PreviousPerson();
		PC.UseTruck();

		if (!PC.Painting() || PC.Truck->FinishIndex() != ARutaPickup::Palette().Num() - 1 || PC.Driving())
		{
			Finish(false, TEXT("Falló la vista previa de la pintura"));
			return;
		}

		PC.TogglePause();

		if (PC.Painting() || PC.Truck->FinishIndex() != 0)
		{
			Finish(false, TEXT("Cancelar no restauró el rojo"));
			return;
		}

		PC.ChangeOutfit();
		PC.NextPerson();
		Visit = EVisit::Colors;
		break;
	case EVisit::Colors:
		Photo(TEXT("RutaPintura"));
		Visit = EVisit::Accept;
		break;
	case EVisit::Accept:
		PC.RepeatTrip();

		if (PC.Painting() || PC.Truck->FinishIndex() != 1 || !PC.Painted())
		{
			Finish(false, TEXT("No se pudo confirmar el azul"));
			return;
		}

		Visit = EVisit::Return;
		break;
	case EVisit::Return:
	{

		if (!bVisitPhoto && FParse::Param(FCommandLine::Get(), TEXT("RutaPhotos")))
		{
			Photo(TEXT("RutaPintada"));
			bVisitPhoto = true;
			Next = Elapsed + 0.2;
			return;
		}

		bVisitPhoto = false;
		PC.Truck->Recover(StartTruck);
		PC.Driver->SetActorTransform(StartDriver, false, nullptr, ETeleportType::TeleportPhysics);
		PC.SetControlRotation(FRotator(-15, StartDriver.Rotator().Yaw, 0));
		VisitFrameTimes.Sort();
		const int32 Count = VisitFrameTimes.Num();
		int32 Slow = 0;

		for (const double Ms : VisitFrameTimes)
		{
			Slow += Ms > 1000. / 30. ? 1 : 0;
		}

		UE_LOG(LogTemp, Display, TEXT("RUTA_TALLER PASS frames=%d fps=%.1f p95_ms=%.2f max_ms=%.2f slow_frames=%d"),
		       Count, Count / (Now - VisitStart), VisitFrameTimes[int32(Count * 0.95)], VisitFrameTimes.Last(), Slow);
		Visit = EVisit::Done;
		Stage = EStage::Start;
		break;
	}
	case EVisit::Done:
		break;
	}
}
#endif
