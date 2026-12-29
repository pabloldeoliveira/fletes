#include "RutaHUD.h"

#include "RutaConversation.h"
#include "RutaGame.h"
#include "RutaPickup.h"
#include "RutaWorkshop.h"
#include "Application/SlateApplicationBase.h"
#include "Fonts/FontMeasure.h"
#include "Rendering/SlateRenderer.h"
#include "CanvasItem.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FName ApplyPaint(TEXT("ConfirmarEsmalte"));
	const FName UndoPaint(TEXT("CancelarEsmalte"));

	/** @brief Identifica un botón de la paleta por su índice de pintura.
	 * @param Index Índice de color a partir de cero.
	 * @return Nombre de la región interactiva del HUD.
	 */
	FName Swatch(int32 Index)
	{
		return FName(TEXT("MuestraTaller"), Index + 1);
	}
}

void ARutaHUD::PaintClick(ARutaController& PC, FName Button)
{

	if (Button == ApplyPaint || Button == UndoPaint)
	{
		PC.ClosePaint(Button == ApplyPaint);
		return;
	}

	for (int32 I = 0; I < ARutaPickup::Palette().Num(); ++I)
	{

		if (Button == Swatch(I))
		{
			PC.PreviewPaint(I);
			return;
		}

	}

}

bool ARutaHUD::DrawWorkshop(const ARutaController& PC)
{
	const auto* Shop = PC.Workshop();

	if (!IsValid(Shop))
	{
		return false;
	}

	const FVector Player = PC.GetPawn()->GetActorLocation();
	const FVector Peter = Shop->Counter();
	constexpr float MarkerRangeCm = 3650;
	const double Distance = FVector::Dist2D(Player, Peter);

	if (!PC.Painting() && Distance > MarkerRangeCm)
	{
		return false;
	}

	const float S = FMath::Min(Canvas->SizeY / 768.f, Canvas->SizeX / 1100.f);
	const float Center = Canvas->SizeX / (2 * S);
	const float Bottom = Canvas->SizeY / S;
	const auto Ink = FLinearColor::FromSRGBColor(FColor(15, 39, 46));
	const auto Tile = FLinearColor::FromSRGBColor(FColor(38, 67, 73));
	const auto Cream = FLinearColor::FromSRGBColor(FColor(255, 246, 220));
	const auto Gold = FLinearColor::FromSRGBColor(FColor(255, 186, 65));
	const auto Mint = FLinearColor::FromSRGBColor(FColor(123, 240, 193));
	const auto Panel = [&](float X, float Y, float W, float H, FLinearColor Tint)
	{ DrawRect(Tint, X * S, Y * S, W * S, H * S); };
	// Limitar el ancho de los subtítulos para que las frases largas no salgan del panel.
	const auto Label = [&](const FString& Text, float X, float Y, float Size, FLinearColor Tint, float MaxWidth)
	{
		FCanvasTextItem Item(FVector2D(X * S, Y * S), FText::FromString(Text), GEngine->GetLargeFont(), Tint);
		Item.SlateFontInfo = FCoreStyle::GetDefaultFontStyle(TEXT("Bold"), FMath::Max(9, FMath::RoundToInt(S * Size)));
		Item.bCentreY = true;
		Item.bCentreX = true;
		const float Width = FSlateApplicationBase::Get()
		                        .GetRenderer()
		                        ->GetFontMeasureService()
		                        ->Measure(Text, Item.SlateFontInfo.GetValue())
		                        .X;
		const float Scale = FMath::Min(1.f, MaxWidth * S / FMath::Max(1.f, Width));
		Item.Scale = FVector2D(Scale, Scale);
		Canvas->DrawItem(Item);
	};

	const auto Colors = ARutaPickup::Palette();
	const auto* Truck = PC.Vehicle();
	const int32 Current = Truck->FinishIndex();

	if (PC.Painting())
	{
		const float Y = Bottom - 173;
		Panel(Center - 420, Y, 840, 153, Ink);
		Panel(Center - 420, Y, 840, 4, Gold);
		Label(TEXT("TALLER DE PETER    /    ELEGÍ EL COLOR"), Center, Y + 25, 14, Gold, 710);
		const float Step = 788.f / Colors.Num();

		for (int32 I = 0; I < Colors.Num(); ++I)
		{
			const float X = Center - 394 + I * Step;
			const bool Active = I == Current;
			Panel(X + 3, Y + 45, Step - 6, 50, Active ? Cream : Tile);
			Panel(X + 13, Y + 54, 36, 32, FLinearColor::FromSRGBColor(Colors[I].Color));
			Label(Colors[I].Name, X + Step / 2 + 20, Y + 70, 16, Active ? Ink : Cream, Step - 64);
			AddHitBox(FVector2D((X + 3) * S, (Y + 45) * S), FVector2D((Step - 6) * S, 50 * S), Swatch(I), true);
		}

		Label(TEXT("FLECHAS   Cambiar"), Center - 273, Y + 123, 12, Cream, 202);
		Panel(Center - 96, Y + 106, 192, 34, Gold);
		Label(TEXT("ENTER   Pintar"), Center, Y + 123, 13, Ink, 178);
		Label(TEXT("C   Cancelar"), Center + 273, Y + 123, 13, Cream, 181);
		AddHitBox(FVector2D((Center - 96) * S, (Y + 106) * S), FVector2D(192 * S, 34 * S), ApplyPaint, true);
		AddHitBox(FVector2D((Center + 177) * S, (Y + 106) * S), FVector2D(192 * S, 34 * S), UndoPaint, true);
		return true;
	}

	const auto* Voice = Shop->Conversation.Get();
	const bool Parked = Shop->Parked(*Truck);
	const bool Close = PC.NearPeter();
	const bool Carry = PC.Manifest().Carrying();
	FVector2D Screen;

	if (PC.ProjectWorldLocationToScreen(Peter + FVector(0, 0, 239), Screen, true) && Screen.X > 80 * S &&
	    Screen.X < Canvas->SizeX - 80 * S && Screen.Y > 48 * S && Screen.Y < Canvas->SizeY - 160 * S)
	{
		const float X = Screen.X / S, Y = Screen.Y / S;
		const FString Marker =
		    Close ? TEXT("PETER") : FString::Printf(TEXT("PETER   %d m"), FMath::CeilToInt(Distance * 0.01));
		Panel(X - 69, Y - 17, 138, 34, Ink);
		Label(Marker, X, Y, 13, Gold, 126);
		Panel(X - 4, Y + 17, 8, 8, Gold);
	}
	else if (!Close && Distance < 2400 && !PC.Driving() && !Carry)
	{
		const bool Right = PC.GetControlRotation().UnrotateVector(Peter - Player).Y > 0;
		const FString Guide = FString::Printf(TEXT("%s Taller de Peter    %d m %s"), Right ? TEXT("") : TEXT("<"),
		                                      FMath::CeilToInt(Distance * 0.01), Right ? TEXT(">") : TEXT(""));
		Panel(32, 146, 230, 34, Ink);
		Label(Guide, 147, 163, 12, Gold, 212);
	}

	if (Close)
	{
		const FText Phrase = Voice->CurrentLine();
		const float Y = Bottom - 158;
		Panel(Center - 401, Y, 802, 136, Ink);
		Panel(Center - 401, Y, 6, 136, Gold);
		Label(TEXT("TALLER DE PETER    /    CHAPA Y PINTURA"), Center, Y + 25, 13, Gold, 700);
		const FString Hint = Carry ? TEXT("Dejá el cajón antes de elegir el color.")
		                           : (Parked ? TEXT("La chata está lista para pintar.")
		                                     : TEXT("Estacioná la chata en el recuadro amarillo para pintarla."));
		const FString Confirmed =
		    FString::Printf(TEXT("¡Listo! La chata quedó de color %s."), *FString(Colors[Current].Name).ToLower());
		Label(!Phrase.IsEmpty() ? Phrase.ToString() : (PC.Painted() ? Confirmed : Hint), Center, Y + 64, 18, Cream,
		      751);
		const FString Action = Parked && !Carry ? TEXT("[E]   Hablar con Peter          [C]   Pintar la chata")
		                                        : TEXT("[E]   Hablar con Peter");
		Label(Action, Center, Y + 107, 15, Mint, 766);
		return true;
	}

	if (PC.Driving() && Parked)
	{
		Panel(Center - 322, 32, 644, 58, Ink);
		Label(TEXT("TALLER DE PETER      [E]   Bajá y acercate a Peter"), Center, 61, 16, Mint, 615);
		return true;
	}

	return false;
}
