#include "RutaHUD.h"

#include "RutaGame.h"
#include "RutaLevel.h"
#include "Engine/Canvas.h"
#include "Engine/Engine.h"
#include "Engine/Font.h"
#include "CanvasItem.h"
#include "Styling/CoreStyle.h"

namespace
{
	const FName OutfitButton(TEXT("Vestuario"));
	const FName StartButton(TEXT("Arrancar"));
	const FName PersonButtons[] = {TEXT("Primero"), TEXT("Segundo"), TEXT("Tercero")};
}

void ARutaHUD::NotifyHitBoxClick(FName BoxName)
{
	Super::NotifyHitBoxClick(BoxName);
	auto* PC = Cast<ARutaController>(PlayerOwner);

	if (PC && PC->Painting())
	{
		PaintClick(*PC, BoxName);
		return;
	}

	if (!PC || !PC->Selecting())
	{
		return;
	}

	if (BoxName == StartButton)
	{
		PC->ConfirmPerson();
	}
	else if (BoxName == OutfitButton)
	{
		PC->ChangeOutfit();
	}
	else
	{

		for (int32 I = 0; I < UE_ARRAY_COUNT(PersonButtons); ++I)
		{

			if (BoxName == PersonButtons[I])
			{
				PC->SelectPerson(I);
				return;
			}

		}

	}

}

void ARutaHUD::DrawCrew(const ARutaController& PC)
{
	const auto& Crew = PC.Job()->Crew;
	const int32 Selected = PC.PersonIndex();

	if (!Crew.IsValidIndex(Selected))
	{
		return;
	}

	// Diseño de 496 × 768. El panel se centra verticalmente en ventanas angostas.
	const float S = FMath::Min(Canvas->SizeY / 768.f, Canvas->SizeX / 1070.f);
	const float Top = (Canvas->SizeY - 768 * S) * 0.5f;
	const float PanelWidth = FMath::Max(496.f, Canvas->SizeX * 0.35f / S);
	const float Left = (PanelWidth - 496) * 0.5f;
	float MouseX = -1, MouseY = -1;
	PC.GetMousePosition(MouseX, MouseY);
	const auto Ink = FLinearColor::FromSRGBColor(FColor(15, 39, 46));
	const auto Shade = FLinearColor::FromSRGBColor(FColor(29, 58, 64));
	const auto Rule = FLinearColor::FromSRGBColor(FColor(57, 86, 90));
	const auto Pale = FLinearColor::FromSRGBColor(FColor(175, 201, 197));
	const auto Cream = FLinearColor::FromSRGBColor(FColor(255, 246, 220));
	const auto Sun = FLinearColor::FromSRGBColor(FColor(255, 186, 65));
	const auto Active = FLinearColor::FromSRGBColor(FColor(255, 213, 123));

	// Cada control usa la misma transformación para el dibujo y el área de clic.
	const auto Point = [=](float X, float Y) { return FVector2D((X + Left) * S, Y * S + Top); };
	const auto Rect = [&](float X, float Y, float W, float H, FLinearColor C)
	{
		const auto A = Point(X, Y);
		DrawRect(C, A.X, A.Y, W * S, H * S);
	};
	const auto Line = [&](float X, float Y, float U, float V, float Thickness, FLinearColor C)
	{
		const auto A = Point(X, Y), B = Point(U, V);
		DrawLine(A.X, A.Y, B.X, B.Y, C, Thickness * S);
	};
	const auto Label =
	    [&](const FString& Text, float X, float Y, float Size, FLinearColor C, FName Style = TEXT("Bold"))
	{
		const auto Font = FCoreStyle::GetDefaultFontStyle(Style, FMath::Max(8, FMath::RoundToInt(Size * S)));
		// Canvas exige un UFont válido incluso al usar la tipografía de Slate.
		FCanvasTextItem Item(Point(X, Y), FText::FromString(Text), GEngine->GetLargeFont(), C);
		Item.SlateFontInfo = Font;
		Item.bCentreY = true;
		Canvas->DrawItem(Item);
	};
	const auto Button = [&](float Y, float H, FName Id)
	{
		const FVector2D Pos = Point(40, Y), Extent(416 * S, H * S);
		AddHitBox(Pos, Extent, Id, true);
		return MouseX >= Pos.X && MouseX < Pos.X + Extent.X && MouseY >= Pos.Y && MouseY < Pos.Y + Extent.Y;
	};

	DrawRect(Ink, 0, 0, PanelWidth * S, Canvas->SizeY);
	DrawRect(Sun, (PanelWidth - 4) * S, 0, 4 * S, Canvas->SizeY);
	// Franjas de la insignia de ruta.

	for (int32 I = 0; I < 3; ++I)
	{
		Line(43 + 10 * I, 58, 52 + 10 * I, 36, 6, Sun);
	}

	Label(TEXT("FLETES"), 84, 46, 21, Sun, TEXT("BoldItalic"));
	Label(TEXT("PASO DEL PINO"), 329, 46, 12, Pale);
	Rect(40, 83, 416, 1, Rule);
	Label(TEXT("Elegí tu fletero"), 39, 136, 40, Cream, TEXT("Black"));
	Label(TEXT("Usá las flechas o hacé clic en un nombre."), 41, 185, 14, Pale, TEXT("Regular"));

	for (int32 I = 0; I < FMath::Min<int32>(Crew.Num(), UE_ARRAY_COUNT(PersonButtons)); ++I)
	{
		const float Y = 226 + 96 * I;
		const bool Chosen = I == Selected;
		const bool Hover = Button(Y, 84, PersonButtons[I]);
		const auto Fill = Chosen ? Cream : (Hover ? Rule : Shade);
		const auto Color = Chosen ? Ink : Cream;
		Rect(40, Y, 416, 84, Fill);
		Rect(40, Y, 5, 84, Chosen ? Sun : Fill);
		const float X = 86;
		const float Mid = Y + 42;
		const auto Icon = Chosen ? Ink : Sun;

		if (I == 0)
		{
			// Gorra con visera.
			Rect(X - 15, Mid - 6, 28, 13, Icon);
			Rect(X - 11, Mid - 12, 20, 7, Icon);
			Rect(X - 4, Mid - 15, 6, 3, Icon);
			Rect(X - 15, Mid + 7, 38, 4, Icon);
			Rect(X - 15, Mid + 4, 29, 2, Fill);
			Rect(X + 3, Mid - 6, 5, 5, Fill);
		}
		else if (I == 1)
		{
			// Rayo de la remera.
			Line(X + 6, Mid - 17, X - 9, Mid + 2, 7, Icon);
			Line(X - 11, Mid, X + 11, Mid, 6, Icon);
			Line(X + 9, Mid - 2, X - 6, Mid + 17, 7, Icon);
		}
		else
		{
			// Mancuerna.
			Rect(X - 21, Mid - 2, 42, 4, Icon);

			for (int32 Side : {-1, 1})
			{
				Rect(X + Side * 11 - 3, Mid - 12, 6, 24, Icon);
				Rect(X + Side * 17 - 2, Mid - 8, 4, 16, Icon);
			}

		}

		Label(Crew[I].Name, 131, Y + 27, 20, Color);
		Label(Crew[I].Motto, 132, Y + 57, 13, Chosen ? Shade : Pale, TEXT("Regular"));

		if (Chosen)
		{
			Line(414, Mid, 421, Mid + 7, 3, Ink);
			Line(420, Mid + 7, 434, Mid - 8, 3, Ink);
		}

	}

	const auto& Styles = Crew[Selected].Outfits;
	const int32 Choice = PC.OutfitIndex();
	const bool HoverStyle = Button(528, 68, OutfitButton);
	Rect(40, 528, 416, 1, Rule);
	Rect(40, 595, 416, 1, Rule);
	Label(TEXT("VESTUARIO"), 42, 562, 12, Pale);

	if (Styles.IsValidIndex(Choice))
	{
		Label(Styles[Choice].Name, 169, 561, 17, HoverStyle ? Sun : Cream);
	}

	Rect(410, 546, 36, 32, HoverStyle ? Sun : Rule);
	Label(TEXT("C"), 422, 562, 14, HoverStyle ? Ink : Cream);
	const bool HoverStart = Button(625, 66, StartButton);
	Rect(40, 625, 416, 66, HoverStart ? Active : Sun);
	Label(TEXT("Arrancar"), 65, 657, 22, Ink, TEXT("Black"));
	Label(TEXT("ENTER"), 338, 658, 12, Ink);
	Line(403, 658, 430, 658, 3, Ink);
	Line(421, 649, 430, 658, 3, Ink);
	Line(421, 667, 430, 658, 3, Ink);
	Label(TEXT("Q    Salir"), 41, 728, 13, Pale);
	Label(TEXT("EL PINAR    /    LA POSTA"), 264, 728, 12, Pale);
}
