#pragma once

#include "CoreMinimal.h"

/** @brief Próxima acción válida del encargo. */
enum class ERutaStep : uint8
{
	Collect, ///< Levantar un cajón en el galpón.
	Load,    ///< Apoyar el cajón en la camioneta.
	Unload,  ///< Retirar un cajón en destino.
	Deliver, ///< Dejar el cajón en el playón.
	Complete ///< Todos los cajones llegaron a destino.
};

/** @brief Controla el orden de carga y descarga sin depender de los actores del nivel. */
class FRutaManifest
{
public:
	/** @brief Cantidad de cajones que entran en la caja de la camioneta. */
	static constexpr int32 Capacity = 3;

	/** @brief Devuelve cuántos cajones siguen en la camioneta. */
	int32 Loaded() const { return OnBoard; }

	/** @brief Devuelve cuántos cajones quedaron en el playón de entrega. */
	int32 Delivered() const { return AtStore; }

	/** @brief Indica qué acción espera el encargo. */
	ERutaStep Step() const { return Current; }

	/** @brief Indica si el fletero tiene las manos ocupadas. */
	bool Carrying() const { return Current == ERutaStep::Load || Current == ERutaStep::Deliver; }

	/**
	 * @brief Selecciona el próximo cajón desde el frente de la caja al cargar y desde el portón al descargar.
	 * @return Índice del cajón en curso o INDEX_NONE si terminó el encargo.
	 */
	int32 BoxIndex() const
	{

		switch (Current)
		{
		case ERutaStep::Unload:
			return OnBoard - 1;
		case ERutaStep::Complete:
			return INDEX_NONE;
		default:
			return OnBoard;
		}

	}

	/**
	 * @brief Aplica una sola acción de carga o descarga.
	 * @param bInReach El fletero está al alcance del punto de interacción.
	 * @param bDriving El jugador controla la camioneta.
	 * @return Verdadero si cambió la etapa. Una acción rechazada conserva los contadores.
	 */
	bool Advance(bool bInReach, bool bDriving)
	{

		if (bDriving || !bInReach || Current == ERutaStep::Complete)
		{
			return false;
		}

		switch (Current)
		{
		case ERutaStep::Collect:
			Current = ERutaStep::Load;
			break;
		case ERutaStep::Load:
			++OnBoard;
			Current = OnBoard == Capacity ? ERutaStep::Unload : ERutaStep::Collect;
			break;
		case ERutaStep::Unload:
			--OnBoard;
			Current = ERutaStep::Deliver;
			break;
		case ERutaStep::Deliver:
			++AtStore;
			Current = AtStore == Capacity ? ERutaStep::Complete : ERutaStep::Unload;
			break;
		default:
			return false;
		}

		return true;
	}

private:
	ERutaStep Current = ERutaStep::Collect;
	int32 OnBoard = 0;
	int32 AtStore = 0;
};
