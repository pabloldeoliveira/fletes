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

	/**
	 * @brief Aplica una silueta compatible y actualiza la textura del material sin recrear al actor.
	 * @param NewBody Cuerpo que usa el esqueleto original del fletero.
	 * @param Atlas Textura sRGB con la distribución UV de la cuadrilla.
	 * @return Verdadero si el cambio pudo aplicarse.
	 */
	bool Dress(USkeletalMesh* NewBody, UTexture2D* Atlas);

	/**
	 * @brief Comprueba el cuerpo y el parámetro de textura efectivos en el componente visible.
	 * @param ExpectedBody Silueta elegida.
	 * @param Atlas Textura esperada del vestuario.
	 * @return Verdadero si la malla y su material muestran la combinación solicitada.
	 */
	bool Wearing(const USkeletalMesh* ExpectedBody, const UTexture2D* Atlas) const;

	/** @brief Orienta el cuerpo hacia la cámara del selector o restaura la marcha.
	 * @param bEnabled Activa la vista de cuerpo entero.
	 */
	void Preview(bool bEnabled);

	/**
	 * @brief Encuadra la vista previa sin mover la cápsula del jugador.
	 * @param DeltaTime Duración del cuadro en segundos.
	 * @param OutResult Vista que recibirá la cámara local.
	 */
	virtual void CalcCamera(float DeltaTime, FMinimalViewInfo& OutResult) override;

private:
	UPROPERTY()
	TObjectPtr<class UPoseableMeshComponent> Body;

	UPROPERTY()
	TObjectPtr<class UMaterialInstanceDynamic> Wardrobe;

	bool bPreview = false;

	// Fase del ciclo de marcha en radianes.
	float Phase = 0;
	bool bCarrying = false;
	bool bStanding = false;
};
