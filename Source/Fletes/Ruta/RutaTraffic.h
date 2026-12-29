#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RutaTraffic.generated.h"

/** @brief Polilínea cerrada con distancias acumuladas en centímetros. */
struct FRutaLane
{
	TArray<FVector> Points;
	TArray<double> Arc;
	/** @brief Prepara la búsqueda por distancia, cerrando el último tramo.
	 * @param Path Muestras consecutivas orientadas según la circulación.
	 * @return Verdadero si hay un circuito válido.
	 */
	bool Build(const TArray<FVector>& Path);
	/** @brief Interpola una estación del circuito, incluso al cruzar el origen.
	 * @param Distance Recorrido firmado en cm.
	 * @return Posición del centro del carril.
	 */
	FVector At(double Distance) const;
};

/** @brief Estado de un auto cinemático. Cada carril se actualiza desde un solo actor. */
struct FRutaCar
{
	UStaticMeshComponent* Mesh = nullptr;
	int32 Lane = 0;
	double Distance = 0;
	double Travel = 0;
	float Speed = 0;
};

/** @brief Autopista de enlace y tránsito de ambos sentidos entre los dos cruces. */
UCLASS()
class ARutaTraffic : public AActor
{
	GENERATED_BODY()
public:
	/** @brief Configura la calzada sin escalones ni cálculos de navegación. */
	ARutaTraffic();
	/** @brief Prepara los carriles y reparte la flota una sola vez. */
	virtual void BeginPlay() override;
	/** @brief Avanza los vehículos, desacelera en curvas y respeta obstáculos.
	 * @param DeltaSeconds Tiempo de simulación transcurrido.
	 */
	virtual void Tick(float DeltaSeconds) override;
	/** @brief Mide la separación respecto del auto en el camino de la camioneta.
	 * @param Truck Transformación del vehículo de prueba.
	 * @return Distancia libre entre centros en cm, acotada a 30 metros.
	 */
	double Headway(const FTransform& Truck) const;
	/** @brief Verifica que ambos sentidos circularon y las mallas se mantienen sobre su recorrido. */
	bool Circulating() const;

	UPROPERTY(EditAnywhere, Category = "Tráfico")
	TArray<FVector> Outbound;
	UPROPERTY(EditAnywhere, Category = "Tráfico")
	TArray<FVector> Inbound;
	UPROPERTY(EditAnywhere, Category = "Tráfico")
	TArray<TObjectPtr<class UStaticMesh>> Fleet;
	UPROPERTY(EditAnywhere, Category = "Tráfico", meta = (ClampMin = "10", ClampMax = "65"))
	float CruiseKmh = 49;
	UPROPERTY(EditAnywhere, Category = "Tráfico")
	TArray<FVector> Rails;

private:
	/** @brief Coloca un auto con la tangente promedio entre ejes.
	 * @param Car Estado actualizado del vehículo.
	 */
	void Place(FRutaCar& Car);
	/** @brief Estima cuánto puede avanzar un auto hasta el próximo obstáculo.
	 * @param Car Auto que consulta el paso.
	 * @return Distancia en centímetros descontando el margen de seguridad.
	 */
	double Clearance(const FRutaCar& Car) const;
	FRutaLane Lanes[2];
	TArray<FRutaCar> Cars;
};
