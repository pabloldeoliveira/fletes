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

	/**
	 * @brief Ejecuta la acción del botón seleccionado con el mouse.
	 * @param BoxName Nombre registrado en el lienzo del selector.
	 */
	virtual void NotifyHitBoxClick(FName BoxName) override;

private:
	/**
	 * @brief Presenta la cuadrilla y sus opciones sobre la vista real del fletero.
	 * @param PC Controlador de la partida local.
	 */
	void DrawCrew(const class ARutaController& PC);
};
