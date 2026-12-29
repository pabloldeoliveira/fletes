#pragma once

#include "CoreMinimal.h"
#include "WheeledVehiclePawn.h"
#include "ChaosVehicleWheel.h"
#include "RutaPickup.generated.h"

/** @brief Muestra de color para el taller y el material de la carrocería. */
struct FRutaPaint
{
	const TCHAR* Name;
	FColor Color;
};

/** @brief Rueda delantera con dirección, suspensión y freno ABS. */
UCLASS()
class URutaFrontWheel : public UChaosVehicleWheel
{
	GENERATED_BODY()

public:
	/** @brief Ajusta las dimensiones, el agarre y el recorrido de suspensión. */
	URutaFrontWheel();
};

/** @brief Rueda trasera motriz con freno de mano. */
UCLASS()
class URutaRearWheel : public URutaFrontWheel
{
	GENERATED_BODY()

public:
	/** @brief Reutiliza la suspensión delantera y configura las funciones del eje trasero. */
	URutaRearWheel();
};

/** @brief Camioneta de reparto con física de Chaos Vehicles y cámara de seguimiento. */
UCLASS()
class ARutaPickup : public AWheeledVehiclePawn
{
	GENERATED_BODY()

public:
	/** @brief Configura la carrocería, la transmisión y los componentes de sonido y cámara. */
	ARutaPickup();

	/** @brief Pinturas disponibles, en el mismo orden que las latas del mostrador. */
	static TConstArrayView<FRutaPaint> Palette();

	/** @brief Cambia la chapa y los centros de rueda sin alterar la física.
	 * @param Index Posición en la paleta, con el rojo original en cero.
	 * @return Verdadero si se aplicó el acabado.
	 */
	bool Repaint(int32 Index);

	/** @brief Índice del acabado visible, incluida la vista previa. */
	int32 FinishIndex() const { return Finish; }

	/**
	 * @brief Sincroniza cada rueda visible con su suspensión y giro después de la simulación.
	 * @param DeltaSeconds Tiempo transcurrido desde el cuadro anterior, en segundos.
	 */
	virtual void Tick(float DeltaSeconds) override;

	/**
	 * @brief Envía los mandos a Chaos y actualiza el sonido del motor.
	 * @param Throttle Intensidad de aceleración entre 0 y 1.
	 * @param Brake Intensidad de frenado entre 0 y 1, con reversa automática.
	 * @param Steering Dirección entre -1 a la izquierda y 1 a la derecha.
	 * @param bHandbrake Activa el freno de mano.
	 */
	void Drive(float Throttle, float Brake, float Steering, bool bHandbrake);

	/**
	 * @brief Restablece los mandos y alinea la cámara al entrar o salir.
	 * @param bPark Activa el freno de estacionamiento y silencia el motor al bajar.
	 */
	void Park(bool bPark);

	/**
	 * @brief Produce un golpe breve al manipular un cajón.
	 * @param bLift Distingue levantar el cajón de apoyarlo.
	 */
	void PlayBoxSound(bool bLift);

	/**
	 * @brief Reubica la camioneta sin conservar el impulso de una caída o choque.
	 * @param Pose Transformación mundial del punto de recuperación.
	 */
	void Recover(const FTransform& Pose);

	/** @brief Devuelve la posición mundial del centro de la caja en centímetros. */
	FVector Bed() const { return GetActorTransform().TransformPosition(FVector(-152, 0, 112)); }

	/** @brief Devuelve la rapidez horizontal en km/h, incluso en reversa. */
	float SpeedKmh() const { return GetVelocity().Size2D() * CmPerSecondToKmh; }

	/** @brief Indica si la velocidad es lo bastante baja para bajar de la chata. */
	bool Stopped() const { return SpeedKmh() < ExitSpeedKmh; }

	/**
	 * @brief Suaviza el giro de la cámara durante la conducción.
	 * @param DeltaTime Tiempo del cuadro en segundos.
	 * @param Orbit Ángulo horizontal relativo a la camioneta en grados.
	 * @param Pitch Inclinación vertical en grados.
	 * @return Orientación mundial de la cámara.
	 */
	FRotator ChaseAngle(float DeltaTime, float Orbit, float Pitch);

	/** @brief Conversión entre la velocidad de Unreal y la del tablero. */
	static constexpr double CmPerSecondToKmh = 0.036;

private:
	UPROPERTY()
	TObjectPtr<class UMaterialInterface> Enamel;

	UPROPERTY()
	TObjectPtr<class UMaterialInstanceDynamic> Coat;

	int32 Finish = 0;

	static constexpr float ExitSpeedKmh = 2.f;

	UPROPERTY()
	TArray<TObjectPtr<class UStaticMeshComponent>> Tires;

	UPROPERTY()
	TObjectPtr<class USpringArmComponent> Arm;

	UPROPERTY()
	TObjectPtr<class URutaAudio> Sound;

	float FollowYaw = 0;
};
