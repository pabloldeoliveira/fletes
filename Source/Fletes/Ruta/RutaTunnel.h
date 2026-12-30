#pragma once

#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "RutaTunnel.generated.h"

/** @brief Galería en T con dos destinos, señalización y gálibo para la cámara de conducción. */
UCLASS()
class ARutaTunnel : public AActor
{
	GENERATED_BODY()
public:
	/** @brief Alinea luces, carteles y volúmenes simples con la malla de tunel.py. */
	ARutaTunnel();

	/** @brief Entrada desde el galpón. Se puede editar el destino de cada boca en el nivel. */
	UPROPERTY(VisibleAnywhere, Category = "Geometría")
	TObjectPtr<class URutaPortal> ElPinar;

	/** @brief Salida recta hacia el almacén. */
	UPROPERTY(VisibleAnywhere, Category = "Geometría")
	TObjectPtr<class URutaPortal> LaPosta;

	/** @brief Salida lateral hacia el circuito de tránsito. */
	UPROPERTY(VisibleAnywhere, Category = "Geometría")
	TObjectPtr<class URutaPortal> Autopista;
};
