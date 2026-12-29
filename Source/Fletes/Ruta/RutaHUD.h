#pragma once

#include "CoreMinimal.h"
#include "GameFramework/HUD.h"
#include "RutaHUD.generated.h"

/** @brief Presenta la selección de fletero, el viaje, la pausa y los FPS. */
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

	/** @brief Presenta los avisos junto a Peter, la conversación o la carta de colores.
	 * @param PC Controlador local con su estado de interacción.
	 * @return Verdadero si este panel sustituye las indicaciones del flete.
	 */
	bool DrawWorkshop(const ARutaController& PC);

	/** @brief Traduce una muestra o botón del taller en una acción de pintura.
	 * @param PC Controlador del usuario que hizo clic.
	 * @param Button Identificador de la región del lienzo.
	 */
	void PaintClick(ARutaController& PC, FName Button);

	/**
	 * @brief Dibuja los indicadores del viaje o el menú de pausa.
	 * @param PC Controlador de la partida local ya inicializado.
	 */
	void DrawTrip(const ARutaController* PC);

	/** @brief Muestra los FPS suavizados por Unreal en la esquina superior derecha. */
	void DrawFrameRate();
};
