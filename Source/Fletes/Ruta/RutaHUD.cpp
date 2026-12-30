#include "RutaHUD.h"

#include "RutaGame.h"
#include "RutaGeometryCamera.h"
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

	const auto* Camera = Cast<ARutaGeometryCamera>(PC->PlayerCameraManager);
	const bool bHyperLens = Camera && Camera->UsesAlternative(ERutaGeometry::Hyperbolic);
	const bool bSphereLens = Camera && Camera->UsesAlternative(ERutaGeometry::Spherical);
	const FLinearColor Blue(.28f, .78f, 1.f);
	const FLinearColor Orange(1.f, .59f, .31f);

	if (UGameplayStatics::IsGamePaused(this))
	{
		const float Left = WidthUnits * .5f - 306;
		const float Top = HeightUnits * .5f - 190;
		Rect(0, 0, WidthUnits, HeightUnits, FLinearColor(.006f, .023f, .025f, .62f));
		Rect(Left, Top, 612, 380, Panel);
		Rect(Left, Top, 612, 6, Amber);
		Label(TEXT("FLETES   /   PAUSA"), Left + 30, Top + 47, 29, Amber);
		Label(TEXT("GEOMETRÍAS"), Left + 30, Top + 103, 19, Mint);
		Label(TEXT("Elegí una vista para cada salida"), Left + 229, Top + 103, 18, Paper);

		// Los mismos atajos sirven en la ruta euclídea, antes de entrar en el túnel.
		const auto Option = [&](float Y, const TCHAR* Name, FLinearColor Color, bool bOriginal)
		{
			Rect(Left + 30, Y, 552, 47, FLinearColor(.026f, .084f, .094f));
			Rect(Left + 30, Y, 4, 47, Color);
			Label(Name, Left + 50, Y + 23, 21, Color);
			Rect(Left + (bOriginal ? 414 : 250), Y + 5, 160, 37, Color);
			Label(TEXT("Proyección 3D"), Left + 330, Y + 23, 18, bOriginal ? Paper : Panel, true);
			Label(TEXT("Original"), Left + 494, Y + 23, 18, bOriginal ? Panel : Paper, true);
		};
		Option(Top + 129, TEXT("[1]   Hiperbólica"), Blue, bHyperLens);
		Option(Top + 184, TEXT("[2]   Esférica"), Orange, bSphereLens);
		Label(TEXT("Usá 1 o 2 para elegir. En viaje, V cambia la vista activa."), Left + 30, Top + 262, 18, Paper);
		Rect(Left + 30, Top + 298, 552, 1, FLinearColor(.1f, .22f, .22f));
		Label(TEXT("[P]   Continuar"), Left + 30, Top + 337, 20, Mint);
		Label(TEXT("[R]   Reiniciar viaje"), Left + 225, Top + 337, 20, Paper);
		Label(TEXT("[Q]   Salir"), Left + 491, Top + 337, 20, Paper);
		return;
	}

	// Reservar espacio para los FPS, que mantienen su tamaño en ventanas chicas.
	const float PauseTop = FMath::Max(32.f, (FrameRateHeightPx + 2 * FrameRateMarginPx) / UIScale);
	Rect(WidthUnits - 229, PauseTop, 197, 31, Panel);
	Label(TEXT("P   Pausa y vistas"), WidthUnits - 130, PauseTop + 15, 17, Paper, true);
	Rect(32, 32, 349, 106, Panel);
	Rect(32, 32, 6, 106, Accent);
	const auto* Geometry = GetWorld()->GetSubsystem<URutaGeometry>();
	const TCHAR* Heading = TEXT("FLETE 01    /    GEOMETRÍA EUCLÍDEA");
	FLinearColor Tint = Accent;

	const auto Mode = Geometry->Current();

	if (Mode != ERutaGeometry::Euclidean)
	{
		const bool bHyperbolic = Mode == ERutaGeometry::Hyperbolic;
		const bool bLens = bHyperbolic ? bHyperLens : bSphereLens;
		Tint = bHyperbolic ? Blue : Orange;

		if (bHyperbolic)
		{
			Heading = bLens ? TEXT("FLETE 01    /    HIPERBÓLICA ORIGINAL") : TEXT("FLETE 01    /    HIPERBÓLICA 3D");
		}
		else
		{
			Heading = bLens ? TEXT("FLETE 01    /    ESFÉRICA ORIGINAL") : TEXT("FLETE 01    /    ESFÉRICA 3D");
		}

		Rect(WidthUnits - 229, PauseTop + 37, 197, 31, Panel);
		Label(bLens ? TEXT("V   Proyección 3D") : TEXT("V   Vista original"), WidthUnits - 130, PauseTop + 52, 17, Tint,
		      true);
	}

	Label(Heading, 55, 55, 16, Tint);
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
		const bool bAhead = PC->ProjectMarker(Goal, Screen);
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
