#include "RutaAudio.h"

namespace
{
	/** @brief Sintetiza el motor y los golpes en el hilo de audio. */
	class FRutaGenerator final : public ISoundGenerator
	{
	public:
		/**
		 * @brief Calcula el período de muestreo y el decaimiento del golpe.
		 * @param Rate Frecuencia de muestreo en Hz.
		 * @param InState Valores publicados por el vehículo.
		 */
		FRutaGenerator(float Rate, TSharedPtr<FRutaSoundState, ESPMode::ThreadSafe> InState)
		    : State(MoveTemp(InState)), Period(1.f / Rate), Decay(FMath::Exp(-Period * 26.f))
		{
		}

		/** @brief Devuelve un canal para la señal mono. */
		virtual int32 GetNumChannels() const override { return 1; }

		/**
		 * @brief Mezcla el ruido de marcha y los golpes con los armónicos del motor.
		 * @param[out] Out Búfer de salida del mezclador.
		 * @param Count Cantidad de muestras solicitadas.
		 * @return Cantidad de muestras escritas en Out.
		 */
		virtual int32 OnGenerateAudio(float* Out, int32 Count) override
		{
			constexpr float SilenceThreshold = 0.0001f;
			constexpr float PeakLimit = 0.95f;
			const float Rpm = State->Rpm.Load();
			const float Gain = Rpm > 0 ? .065f + .066f * State->Load.Load() : 0;
			const float Air = State->Speed.Load() * .001f;
			// Consumir una sola vez el último golpe recibido entre dos bloques.
			const float Knock = State->Impact.Exchange(0);

			if (Knock > 0)
			{
				Envelope = Knock;
				Age = 0;
			}

			// En seis cilindros de cuatro tiempos hay tres encendidos por vuelta.
			const float FiringHz = FMath::Max(URutaAudio::IdleRpm, Rpm) / 20.f;

			for (int32 I = 0; I < Count; ++I)
			{
				const float Noise = Random.FRand() * 2 - 1;
				Low += .14f * (Noise - Low);
				Level += Period * 18 * (Gain - Level);
				Hz += Period * 14 * (FiringHz - Hz);
				Phase = FMath::Fmod(Phase + UE_TWO_PI * Period * Hz, UE_TWO_PI * 2);
				const float Engine =
				    FMath::Sin(Phase) + .48f * FMath::Sin(2 * Phase) + .26f * FMath::Sin(Phase * .5f) + Low * .65f;
				float Sample = Engine * Level + Air * Low;

				if (Envelope > SilenceThreshold)
				{
					Age += Period;
					Sample += Envelope * (FMath::Sin(UE_TWO_PI * 152 * Age) + .5f * FMath::Sin(UE_TWO_PI * 341 * Age) +
					                      Low + Noise * .15f);
					Envelope *= Decay;
				}

				Out[I] = FMath::Clamp(Sample, -PeakLimit, PeakLimit);
			}

			return Count;
		}

	private:
		TSharedPtr<FRutaSoundState, ESPMode::ThreadSafe> State;
		FRandomStream Random{711};
		const float Period; ///< Segundos por muestra.
		const float Decay;  ///< Fracción de amplitud restante después de cada muestra.
		float Low = 0;      ///< Ruido de rodadura filtrado.
		float Level = 0;    ///< Ganancia suavizada para evitar saltos de volumen.
		float Phase = 0;    ///< Fase en radianes. Dos ciclos conservan el subarmónico.
		float Hz = URutaAudio::IdleRpm / 20.f;
		float Envelope = 0; ///< Amplitud actual del impacto.
		float Age = 0;      ///< Segundos desde el último golpe.
	};
} // namespace

URutaAudio::URutaAudio(const FObjectInitializer& ObjectInitializer)
    : Super(ObjectInitializer), State(MakeShared<FRutaSoundState, ESPMode::ThreadSafe>())
{
	NumChannels = 1;
	bAllowSpatialization = false;
}

ISoundGeneratorPtr URutaAudio::CreateSoundGenerator(const FSoundGeneratorInitParams& Params)
{
	return MakeShared<FRutaGenerator, ESPMode::ThreadSafe>(Params.SampleRate, State);
}

void URutaAudio::SetMotor(float Rpm, float Load, float Speed)
{
	State->Rpm.Store(Rpm);
	State->Load.Store(Load);
	State->Speed.Store(Speed);
}

void URutaAudio::Impact(float Strength)
{
	State->Impact.Store(Strength);
}
