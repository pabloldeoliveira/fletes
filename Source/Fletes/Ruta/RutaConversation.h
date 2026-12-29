#pragma once

#include "CoreMinimal.h"
#include "Components/AudioComponent.h"
#include "RutaConversation.generated.h"

/** @brief Una intervención completa de un personaje, con subtítulo y voz opcional. */
USTRUCT()
struct FRutaLine
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Diálogo", meta = (MultiLine = true))
	FText Subtitle;

	/** @brief Clip individual sin bucle. Al asignar voces, se sortean solo las frases grabadas. */
	UPROPERTY(EditAnywhere, Category = "Diálogo")
	TObjectPtr<class USoundBase> Voice = nullptr;
};

/** @brief Punto de conversación reutilizable. Un único canal impide superponer intervenciones. */
UCLASS(ClassGroup = (Fletes), meta = (BlueprintSpawnableComponent))
class URutaConversation : public UAudioComponent
{
	GENERATED_BODY()

public:
	/** @brief Evita que la voz se reproduzca al iniciar el nivel. */
	URutaConversation();

	/** @brief Comprueba el alcance de una persona a pie.
	 * @param Location Centro de la cápsula del fletero en centímetros mundiales.
	 * @return Verdadero al estar a distancia de conversación y en el mismo piso.
	 */
	bool InReach(const FVector& Location) const;

	/** @brief Devuelve los índices disponibles para el sorteo, dando prioridad a los clips grabados. */
	TArray<int32, TInlineAllocator<8>> AvailableLines() const;

	/** @brief Identifica la última intervención aunque varias grabaciones compartan subtítulo. */
	int32 LastLineIndex() const { return LastLine; }

	/** @brief Sortea una línea válida, sin repetir la anterior si hay alternativas.
	 * @return Duración en segundos de la intervención o cero si no hay frases disponibles.
	 */
	float Speak();

	/** @brief Interrumpe la voz y oculta el subtítulo. */
	void Silence();

	/** @brief Devuelve el subtítulo de la intervención durante su tiempo de lectura. */
	FText CurrentLine() const;

	UPROPERTY(EditAnywhere, Category = "Diálogo")
	FText Speaker;

	UPROPERTY(EditAnywhere, Category = "Diálogo", meta = (TitleProperty = "Subtitle"))
	TArray<FRutaLine> Lines;

	UPROPERTY(EditAnywhere, Category = "Diálogo", meta = (ClampMin = "1", Units = "cm"))
	float RadiusCm = 220;

	UPROPERTY(EditAnywhere, Category = "Diálogo", meta = (ClampMin = "1", Units = "s"))
	float ReadingSeconds = 4.5f;

private:
	int32 LastLine = INDEX_NONE;
	double SubtitleUntil = 0;
};
