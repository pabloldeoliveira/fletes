#include "RutaConversation.h"

#include "Engine/World.h"
#include "Sound/SoundBase.h"

URutaConversation::URutaConversation()
{
	bAutoActivate = false;
	bStopWhenOwnerDestroyed = true;
}

bool URutaConversation::InReach(const FVector& Location) const
{
	const FVector Offset = GetComponentLocation() - Location;
	constexpr double MaxHeightCm = 135;
	return FMath::Abs(Offset.Z) < MaxHeightCm && Offset.SizeSquared2D() <= FMath::Square(RadiusCm);
}

TArray<int32, TInlineAllocator<8>> URutaConversation::AvailableLines() const
{
	TArray<int32, TInlineAllocator<8>> Options;
	const bool bRecorded = Lines.ContainsByPredicate([](const FRutaLine& Line) { return IsValid(Line.Voice); });

	for (int32 I = 0; I < Lines.Num(); ++I)
	{

		if (bRecorded ? IsValid(Lines[I].Voice) : !Lines[I].Subtitle.IsEmpty())
		{
			Options.Add(I);
		}

	}

	return Options;
}

float URutaConversation::Speak()
{
	auto Options = AvailableLines();

	if (Options.IsEmpty())
	{
		return 0;
	}

	if (Options.Num() > 1)
	{
		Options.RemoveSingleSwap(LastLine);
	}

	Silence();
	LastLine = Options[FMath::RandHelper(Options.Num())];
	const auto& Line = Lines[LastLine];
	float Duration = ReadingSeconds;

	if (Line.Voice)
	{
		SetSound(Line.Voice);
		Play();
		Duration = FMath::Max(1.f, Line.Voice->GetDuration());
	}

	SubtitleUntil = GetWorld()->GetTimeSeconds() + Duration;
	return Duration;
}

void URutaConversation::Silence()
{
	Stop();
	SubtitleUntil = 0;
}

FText URutaConversation::CurrentLine() const
{
	return Lines.IsValidIndex(LastLine) && GetWorld()->GetTimeSeconds() < SubtitleUntil ? Lines[LastLine].Subtitle
	                                                                                    : FText::GetEmpty();
}
