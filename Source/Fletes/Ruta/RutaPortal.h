#pragma once

#include "CoreMinimal.h"
#include "Components/BoxComponent.h"
#include "RutaGeometry.h"
#include "RutaPortal.generated.h"

/** @brief Umbral de una boca de túnel. Las bocas de un mismo actor forman un pasaje. */
UCLASS(ClassGroup = (Fletes), meta = (BlueprintSpawnableComponent, DisplayName = "Boca de geometría"))
class URutaPortal : public UBoxComponent
{
	GENERATED_BODY()
public:
	/** @brief Define un plano visible en el editor y sin participación en la física. */
	URutaPortal();

	/** @brief Registra el umbral cuando el nivel está disponible. */
	virtual void BeginPlay() override;

	/** @brief Desvincula el umbral al retirar el túnel.
	 * @param Reason Causa del cierre de la instancia.
	 */
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** @brief El destino se aplica al salir tras entrar por otra boca del mismo actor. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geometría", meta = (EditCondition = "bChangeOnExit"))
	ERutaGeometry Destination = ERutaGeometry::Euclidean;

	/** @brief Desactivar para que esta salida conserve el modo vigente. */
	UPROPERTY(EditAnywhere, BlueprintReadWrite, Category = "Geometría")
	bool bChangeOnExit = true;

	/** @brief Interseca el plano X local con el segmento de movimiento y comprueba el ancho y la altura.
	 * @param From Extremo inicial en coordenadas locales.
	 * @param To Extremo final en coordenadas locales.
	 * @param HalfSize Semiextensiones locales de la boca. X solo da grosor a la guía del editor.
	 * @return Fracción del recorrido hasta el plano si lo atraviesa por la abertura.
	 */
	static TOptional<double> Intersect(const FVector& From, const FVector& To, const FVector& HalfSize);
};
