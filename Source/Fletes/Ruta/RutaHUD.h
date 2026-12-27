#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "RutaHUD.generated.h"

/** @brief Presenta el objetivo, el progreso de la entrega, los controles y la pausa. */
UCLASS()
class ARutaHUD : public AHUD
{
	GENERATED_BODY()

public:
	/** @brief Dibuja la interfaz adaptada a la resolución de la ventana. */
	virtual void DrawHUD() override;
};
