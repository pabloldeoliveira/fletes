#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Character.h"
#include "RutaMover.generated.h"

/** @brief Fletero a pie con marcha procedural y una postura específica para llevar cajones. */
UCLASS()
class ARutaMover : public ACharacter
{
	GENERATED_BODY()

public:
	/** @brief Configura cápsula, esqueleto, velocidad y cámara a pie. */
	ARutaMover();

	/**
	 * @brief Anima brazos y piernas de acuerdo con la distancia recorrida.
	 * @param Dt Segundos transcurridos desde el cuadro anterior.
	 */
	virtual void Tick(float Dt) override;

	/**
	 * @brief Ajusta la postura y la velocidad al cambiar la carga.
	 * @param bLoaded Indica si el fletero sostiene un cajón.
	 */
	void Carry(bool bLoaded);

	/**
	 * @brief Suspende o restaura el movimiento, la visibilidad y las colisiones del peatón.
	 * @param bSeated Verdadero mientras el jugador está en la camioneta.
	 */
	void SetSeated(bool bSeated);

private:
	UPROPERTY()
	TObjectPtr<class UPoseableMeshComponent> Body;

	// Fase del ciclo de marcha en radianes.
	float Phase = 0;
	bool bCarrying = false;
	bool bStanding = false;
};
