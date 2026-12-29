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
};
