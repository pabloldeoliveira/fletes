#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "RutaLevel.generated.h"

/** @brief Textura de color y nombre que aparece en el vestuario. */
USTRUCT()
struct FRutaOutfit
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Vestuario")
	FString Name;

	UPROPERTY(EditAnywhere, Category = "Vestuario")
	TObjectPtr<class UTexture2D> Atlas;
};

/** @brief Silueta sobre el esqueleto del fletero y opciones de vestimenta del nivel. */
USTRUCT()
struct FRutaPerson
{
	GENERATED_BODY()

	UPROPERTY(EditAnywhere, Category = "Cuadrilla")
	FString Name;

	UPROPERTY(EditAnywhere, Category = "Cuadrilla")
	FString Motto;

	UPROPERTY(EditAnywhere, Category = "Cuadrilla")
	TObjectPtr<class USkeletalMesh> Mesh;

	UPROPERTY(EditAnywhere, Category = "Cuadrilla", meta = (TitleProperty = "Name"))
	TArray<FRutaOutfit> Outfits;
};

/** @brief Agrupa instancias de una malla fija en un actor guardado con el mapa. */
UCLASS()
class ARutaScenery : public AActor
{
	GENERATED_BODY()

public:
	/** @brief Crea un único componente estático para todas las instancias del grupo. */
	ARutaScenery();

	/** @brief Conjunto de transformaciones y malla compartida de este grupo. */
	UPROPERTY(VisibleAnywhere)
	TObjectPtr<class UInstancedStaticMeshComponent> Instances;
};

/** @brief Define el encargo en coordenadas mundiales y el punto inicial de la camioneta. */
UCLASS()
class ARutaJob : public AActor
{
	GENERATED_BODY()

public:
	/** @brief Crea el origen que fija la posición y el rumbo de salida de la chata. */
	ARutaJob();

	/** @brief Tres puestos del selector. La primera textura de cada lista se usa por defecto. */
	UPROPERTY(EditAnywhere, EditFixedSize, Category = "Flete", meta = (TitleProperty = "Name"))
	TArray<FRutaPerson> Crew;

	/** @brief Centro del playón de carga en centímetros. */
	UPROPERTY(EditAnywhere, Category = "Flete")
	FVector Pickup = FVector(-165, -446, 0);

	/** @brief Centro de descarga en centímetros. */
	UPROPERTY(EditAnywhere, Category = "Flete")
	FVector Delivery = FVector(29835, -446, 0);

	/** @brief Distancia horizontal desde la caja al destino para habilitar la descarga. */
	UPROPERTY(EditAnywhere, Category = "Flete", meta = (ClampMin = "1.0", Units = "cm"))
	float ParkingRadiusCm = 830.f;

	/** @brief Puntos ordenados del camino para la recuperación y el recorrido automático. */
	UPROPERTY(EditAnywhere, Category = "Flete")
	TArray<FVector> Road;

	/** @brief Nombre del establecimiento que ve el jugador durante el viaje. */
	UPROPERTY(EditAnywhere, Category = "Flete")
	FText Destination = NSLOCTEXT("Ruta", "Store", "Almacén La Posta");
};

/** @brief Operaciones de autoría que se ejecutan en el editor. */
UCLASS()
class URutaTools : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()

public:
#if WITH_EDITOR
	/**
	 * @brief Vincula un cuerpo compatible al esqueleto y las colisiones del fletero.
	 * @param Body Malla de la cuadrilla importada en el editor.
	 * @param Reference Malla de referencia de Paso del Pino.
	 * @return Verdadero si la jerarquía y los pivotes coinciden.
	 */
	UFUNCTION(BlueprintCallable, Category = "Fletes|Editor")
	static bool PrepareCrew(USkeletalMesh* Body, USkeletalMesh* Reference);

	/**
	 * @brief Reemplaza las colisiones de la chata por dos cajas para el chasis y la cabina.
	 * @param Truck Malla esquelética del modelo de Ruta con el hueso Chasis.
	 * @return Verdadero si se actualizó el recurso de física.
	 */
	UFUNCTION(BlueprintCallable, Category = "Fletes|Editor")
	static bool PreparePickup(USkeletalMesh* Truck);
#endif
};
