#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RutaWorkshop.generated.h"

class ARutaPickup;

/** @brief Taller de Paso del Pino. Agrupa el edificio, el mecánico y el espacio de pintura. */
UCLASS()
class ARutaWorkshop : public AActor
{
	GENERATED_BODY()

public:
	/** @brief Configura la fachada, los volúmenes físicos y las intervenciones de Peter. */
	ARutaWorkshop();

	/** @brief Anima el saludo únicamente durante el diálogo.
	 * @param DeltaSeconds Tiempo transcurrido desde el cuadro anterior.
	 */
	virtual void Tick(float DeltaSeconds) override;

	/** @brief Comprueba la proximidad al mecánico en el playón.
	 * @param Location Centro de la cápsula del fletero en el mundo.
	 * @return Verdadero si Peter está al alcance.
	 */
	bool InReach(const FVector& Location) const;

	/** @brief Comprueba la parada en el área amarilla.
	 * @param Truck Camioneta de la partida.
	 * @return Verdadero si está derecha, detenida y con su centro en el recuadro.
	 */
	bool Parked(const ARutaPickup& Truck) const;

	/** @brief Dirige la mirada de Peter hacia el fletero y dispara una intervención.
	 * @param Listener Posición del interlocutor a pie.
	 */
	void Talk(const FVector& Listener);

	/** @brief Devuelve la ubicación de Peter a nivel del piso. */
	FVector Counter() const;

	/** @brief Devuelve el centro de la zona de estacionamiento a nivel del piso. */
	FVector ParkingSpot() const;

	/** @brief Ajusta la cámara de pintura para la posición de la chata estacionada.
	 * @param Truck Vehículo que se mostrará en primer plano.
	 */
	void FrameTruck(const ARutaPickup& Truck);

	/** @brief Diálogos de Peter, editables desde el actor colocado en el nivel. */
	UPROPERTY(VisibleAnywhere, Category = "Taller")
	TObjectPtr<class URutaConversation> Conversation;

private:
	UPROPERTY(VisibleAnywhere, Category = "Taller")
	TObjectPtr<class UPoseableMeshComponent> Mechanic;

	UPROPERTY(VisibleAnywhere, Category = "Taller")
	TObjectPtr<class UBoxComponent> Bay;

	UPROPERTY()
	TObjectPtr<class UCameraComponent> PreviewCamera;

	float SpeechTime = 0;
	float SpeechDuration = 0;
	float GreetingYaw = -90;
};
