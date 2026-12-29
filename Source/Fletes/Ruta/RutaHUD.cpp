#include "RutaHUD.h"

#include "RutaGame.h"
#include "RutaPickup.h"
#include "Application/SlateApplicationBase.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Fonts/FontMeasure.h"
#include "Kismet/GameplayStatics.h"
#include "Rendering/SlateRenderer.h"
#include "Styling/CoreStyle.h"

extern ENGINE_API float GAverageFPS;

namespace
{
	constexpr float FrameRateMarginPx = 12.f;
	constexpr float FrameRateHeightPx = 25.f;
	// En la negrita de Slate, 26 puntos dan 25 píxeles visibles de alto en los dígitos.
	constexpr float FrameRateFontPoints = 26.f;
}

void ARutaHUD::DrawHUD()
{
	Super::DrawHUD();
	const ARutaController* PC = Cast<ARutaController>(PlayerOwner);

	if (!PC || !PC->Ready() || !Canvas || Canvas->SizeX <= 0 || Canvas->SizeY <= 0)
	{
		return;
	}

	if (PC->Selecting())
	{
		DrawCrew(*PC);
	}
	else if (UGameplayStatics::IsGamePaused(this) || !DrawWorkshop(*PC))
	{
		DrawTrip(PC);
	}

	DrawFrameRate();
}

void ARutaHUD::DrawFrameRate()
{
	const FString Label = FString::Printf(TEXT("%d FPS"), FMath::RoundToInt(GAverageFPS));
	const auto Font = FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), FrameRateFontPoints);
	const auto Measure = FSlateApplicationBase::Get().GetRenderer()->GetFontMeasureService();
	const FVector2D Size = Measure->Measure(Label, Font);
	const FVector2D Position(Canvas->SizeX - FrameRateMarginPx - Size.X,
	                         FrameRateMarginPx - (Size.Y - FrameRateHeightPx) * .5);
	const auto DarkGreen = FLinearColor::FromSRGBColor(FColor(0, 100, 0));
	FCanvasTextStringViewItem Item(Position, Label, GEngine->GetLargeFont(), DarkGreen);
	Item.SlateFontInfo = Font;
	Item.bOutlined = true;
	Item.OutlineColor = FLinearColor(1.f, 1.f, 1.f, .8f);
	Canvas->DrawItem(Item);
}

void ARutaHUD::DrawTrip(const ARutaController* PC)
{
	const FRutaManifest& Job = PC->Manifest();
	const FRutaPrompt Prompt = PC->Prompt();
	const bool bDone = Job.Step() == ERutaStep::Complete;
	const bool bUnloading = Job.Step() == ERutaStep::Unload || Job.Step() == ERutaStep::Deliver || bDone;
	// Las posiciones del diseño se expresan en un lienzo de 1366 × 768.
	const float UIScale = FMath::Min(Canvas->SizeX / 1366.f, Canvas->SizeY / 768.f);
	const float WidthUnits = Canvas->SizeX / UIScale;
	const float HeightUnits = Canvas->SizeY / UIScale;
	const FLinearColor Panel(.009f, .035f, .044f, .94f);
	const FLinearColor Paper(1.f, .94f, .78f);
	const FLinearColor Amber(1.f, .53f, .1f);
	const FLinearColor Mint(.26f, .95f, .69f);
	const auto Accent = bUnloading ? Mint : Amber;
	UFont* Font = GEngine->GetLargeFont();

	// Convertir a píxeles físicos solo al dibujar cada elemento.
	const auto Rect = [&](float X, float Y, float Width, float Height, FLinearColor Color)
	{ DrawRect(Color, UIScale * X, UIScale * Y, UIScale * Width, UIScale * Height); };
	// Ajustar el tamaño de la fuente por altura para conservar la alineación.
	const auto Label = [&](const FString& Text, float X, float Y, float Height, FLinearColor Color, bool Center = false)
	{
		float TextWidth, TextHeight;
		GetTextSize(Text, TextWidth, TextHeight, Font);
		const float Scale = Height / FMath::Max(1.f, TextHeight);
		DrawText(Text, Color, UIScale * (X - (Center ? TextWidth * Scale * .5f : 0)), UIScale * (Y - Height * .5f),
		         Font, UIScale * Scale);
	};

	if (UGameplayStatics::IsGamePaused(this))
	{
		Rect(0, 0, WidthUnits, HeightUnits, FLinearColor(.006f, .023f, .025f, .62f));
		Rect(WidthUnits / 2 - 240, HeightUnits / 2 - 100, 480, 200, Panel);
		Rect(WidthUnits / 2 - 240, HeightUnits / 2 - 100, 480, 6, Amber);
		Label(TEXT("FLETES   /   PAUSA"), WidthUnits / 2, HeightUnits / 2 - 53, 29, Amber, true);
		Label(TEXT("[P]   Continuar"), WidthUnits / 2, HeightUnits / 2 - 8, 21, Paper, true);
		Label(TEXT("[R]   Reiniciar viaje"), WidthUnits / 2, HeightUnits / 2 + 27, 21, Paper, true);
		Label(TEXT("[Q]   Salir"), WidthUnits / 2, HeightUnits / 2 + 62, 21, Paper, true);
		return;
	}

	// Reservar espacio para los FPS, que mantienen su tamaño en ventanas chicas.
	const float PauseTop = FMath::Max(32.f, (FrameRateHeightPx + 2 * FrameRateMarginPx) / UIScale);
	Rect(WidthUnits - 142, PauseTop, 110, 31, Panel);
	Label(TEXT("P   Pausa"), WidthUnits - 87, PauseTop + 15, 17, Paper, true);
	Rect(32, 32, 349, 106, Panel);
	Rect(32, 32, 6, 106, Accent);
	Label(TEXT("PASO DEL PINO    /    FLETE 01"), 55, 55, 16, Accent);
	Label(Prompt.Task, 54, 88, 28, Paper);
	const int32 Count = bUnloading ? Job.Delivered() : Job.Loaded();
	constexpr float SegmentWidth = 309.f / FRutaManifest::Capacity;

	for (int32 I = 0; I < FRutaManifest::Capacity; ++I)
	{
		Rect(56 + I * SegmentWidth, 115, SegmentWidth - 6, 6, I < Count ? Accent : FLinearColor(.1f, .18f, .18f));
	}

	if (bDone)
	{
		Rect(WidthUnits / 2 - 220, HeightUnits * .36f, 440, 126, Panel);
		Rect(WidthUnits / 2 - 220, HeightUnits * .36f, 440, 5, Mint);
		Label(TEXT("FLETE COMPLETADO"), WidthUnits / 2, HeightUnits * .36f + 48, 32, Mint, true);
		Label(FString::Printf(TEXT("%d de %d cajones entregados"), Job.Delivered(), FRutaManifest::Capacity),
		      WidthUnits / 2, HeightUnits * .36f + 89, 21, Paper, true);
	}
	else
	{
		FVector2D Screen;
		// Elevar la marca para que quede por encima del cajón o del vehículo.
		const FVector Goal = Prompt.Target + FVector(0, 0, PC->Driving() ? 320 : 106);
		const bool bAhead = PC->ProjectWorldLocationToScreen(Goal, Screen, true);
		const FVector Local = PC->GetControlRotation().UnrotateVector(Goal - PC->GetPawn()->GetActorLocation());
		const float X = bAhead ? FMath::Clamp(float(Screen.X / UIScale), 80.f, WidthUnits - 80.f)
		                       : (Local.Y > 0 ? WidthUnits - 80 : 80);
		const float Y =
		    bAhead ? FMath::Clamp(float(Screen.Y / UIScale), 165.f, HeightUnits - 177.f) : HeightUnits * .5f;
		const float Meters = FVector::Dist2D(PC->GetPawn()->GetActorLocation(), Prompt.Target) * .01;
		const FString Distance = FString::Printf(TEXT("%d m"), FMath::CeilToInt(Meters));
		Rect(X - 37, Y - 36, 74, 28, Panel);
		Label(bAhead ? Distance : (Local.Y > 0 ? TEXT(">>") : TEXT("<<")), X, Y - 23, 18, Paper, true);
		DrawLine(UIScale * (X - 10), UIScale * (Y - 6), UIScale * X, UIScale * (Y + 4), Accent, 5 * UIScale);
		DrawLine(UIScale * (X + 10), UIScale * (Y - 6), UIScale * X, UIScale * (Y + 4), Accent, 5 * UIScale);
	}

	Rect(WidthUnits / 2 - 223, HeightUnits - 107, 446, 46, Panel);
	Label(Prompt.Action, WidthUnits / 2, HeightUnits - 84, 22, Accent, true);
	Rect(WidthUnits / 2 - 327, HeightUnits - 51, 654, 32, Panel);
	Label(PC->Driving() ? TEXT("WASD  Manejar     ESPACIO  Freno de mano     E  Bajar     R  Volver a ruta")
	                    : TEXT("WASD  Caminar     MOUSE  Mirar     G  Carga     E  Subir     R  Volver a ruta"),
	      WidthUnits / 2, HeightUnits - 35, 17, Paper, true);

	if (PC->Driving())
	{
		Rect(WidthUnits - 185, HeightUnits - 106, 151, 72, Panel);
		Label(FString::Printf(TEXT("%02d"), FMath::RoundToInt(PC->Vehicle()->SpeedKmh())), WidthUnits - 136,
		      HeightUnits - 71, 40, Paper, true);
		Label(TEXT("km/h"), WidthUnits - 73, HeightUnits - 66, 17, Amber, true);
	}

}
