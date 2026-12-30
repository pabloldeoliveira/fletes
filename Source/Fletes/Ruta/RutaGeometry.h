#pragma once

#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "RutaGeometry.generated.h"

class URutaPortal;

/** @brief Geometría lógica que pueden consultar las misiones, la cámara y la interfaz. */
UENUM(BlueprintType, meta = (ScriptName = "RutaGeometryMode"))
enum class ERutaGeometry : uint8
{
	Euclidean UMETA(DisplayName = "Euclídea"),
	Hyperbolic UMETA(DisplayName = "Hiperbólica"),
	Spherical UMETA(DisplayName = "Esférica")
};

/** @brief Cambio confirmado una sola vez al salir por una boca con otro destino. */
DECLARE_DYNAMIC_MULTICAST_DELEGATE_TwoParams(FRutaGeometryChanged, ERutaGeometry, Previous, ERutaGeometry, Current);

/** @brief Estado de la partida individual. Los portales se registran al cargar su nivel. */
UCLASS()
class URutaGeometry : public UWorldSubsystem
{
	GENERATED_BODY()

public:
	/** @brief Devuelve el modo de la partida, independientemente de la transición visual. */
	UFUNCTION(BlueprintPure, Category = "Ruta|Geometría")
	ERutaGeometry Current() const { return Active; }

	/** @brief Cambia el modo desde un túnel o una regla de misión.
	 * @param Mode Geometría de destino.
	 * @return Verdadero si se cambió el modo y se notificó a los observadores.
	 */
	UFUNCTION(BlueprintCallable, Category = "Ruta|Geometría")
	bool SetGeometry(ERutaGeometry Mode);

	/** @brief Permite reaccionar al cambio sin consultar la cámara ni sondear el estado por cuadro. */
	UPROPERTY(BlueprintAssignable, Category = "Ruta|Geometría")
	FRutaGeometryChanged OnGeometryChanged;

	/** @brief Incorpora la boca de un túnel cargado al registro del mundo.
	 * @param Gate Componente cuyo eje X positivo apunta al exterior.
	 */
	void RegisterPortal(URutaPortal* Gate);

	/** @brief Retira la boca y descarta entradas pendientes por ella.
	 * @param Gate Componente que abandona el nivel.
	 */
	void UnregisterPortal(URutaPortal* Gate);

	/** @brief Procesa el desplazamiento real del jugador en orden de cruce.
	 * @param Location Centro de la persona o de la chata en centímetros mundiales.
	 */
	void Observe(const FVector& Location);

	/** @brief Descarta la trayectoria al reaparecer o cambiar de cuerpo. Conserva la geometría. */
	void ForgetPath();

	/** @brief Indica si se ingresó por una boca y falta resolver la salida. */
	bool InPassage() const { return Entry.IsValid(); }

private:
	ERutaGeometry Active = ERutaGeometry::Euclidean;
	TArray<TWeakObjectPtr<URutaPortal>> Gates;
	TWeakObjectPtr<URutaPortal> Entry;
	TOptional<FVector> PreviousLocation;
};
