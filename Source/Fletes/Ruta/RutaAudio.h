#pragma once

#include "CoreMinimal.h"
#include "Components/SynthComponent.h"
#include "RutaAudio.generated.h"

/** @brief Comparte valores atómicos entre la partida y el mezclador sin transferir punteros a actores. */
struct FRutaSoundState
{
	TAtomic<float> Rpm{0};    ///< Régimen del motor, cero cuando está apagado.
	TAtomic<float> Load{0};   ///< Acelerador normalizado.
	TAtomic<float> Speed{0};  ///< Rapidez en km/h.
	TAtomic<float> Impact{0}; ///< Golpe que consumirá el siguiente bloque de audio.
};

/** @brief Conecta la simulación del vehículo y la manipulación de cajones con el mezclador. */
UCLASS()
class URutaAudio : public USynthComponent
{
	GENERATED_BODY()

public:
	/** @brief Régimen mínimo del motor en marcha, en revoluciones por minuto. */
	static constexpr float IdleRpm = 720.f;

	/**
	 * @brief Inicializa el estado compartido y la salida mono.
	 * @param ObjectInitializer Inicializador del componente provisto por Unreal.
	 */
	URutaAudio(const FObjectInitializer& ObjectInitializer);

	/**
	 * @brief Publica las condiciones de marcha para el próximo bloque de audio.
	 * @param Rpm Revoluciones por minuto o cero para silenciar el motor.
	 * @param Load Acelerador entre 0 y 1.
	 * @param Speed Rapidez horizontal en km/h.
	 */
	void SetMotor(float Rpm, float Load, float Speed);

	/**
	 * @brief Solicita un golpe de madera al levantar o dejar un cajón.
	 * @param Strength Amplitud inicial del golpe.
	 */
	void Impact(float Strength);

	/**
	 * @brief Crea una fuente con la frecuencia de muestreo del dispositivo.
	 * @param Params Configuración del mezclador.
	 * @return Generador que comparte el estado con este componente.
	 */
	virtual ISoundGeneratorPtr CreateSoundGenerator(const FSoundGeneratorInitParams& Params) override;

private:
	TSharedPtr<FRutaSoundState, ESPMode::ThreadSafe> State;
};
