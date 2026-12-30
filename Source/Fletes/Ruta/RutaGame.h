#pragma once

#include "CoreMinimal.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "RutaManifest.h"
#include "RutaGame.generated.h"

class ARutaPickup;
class ARutaMover;
class ARutaJob;

/** @brief Define el personaje, el controlador y la interfaz de Paso del Pino. */
UCLASS()
class ARutaMode : public AGameModeBase
{
	GENERATED_BODY()

public:
	/** @brief Selecciona las clases que usa la partida individual. */
	ARutaMode();
};

/** @brief Punto físico de la siguiente acción y condiciones para ejecutarla. */
struct FRutaInteraction
{
	FVector Target = FVector::ZeroVector;
	bool bInReach = false;
};

/** @brief Información que necesita la interfaz para mostrar el objetivo actual. */
struct FRutaPrompt
{
	FString Task;
	FString Action;
	FVector Target = FVector::ZeroVector;
};

/** @brief Coordina el encargo y transfiere el control entre el fletero y su camioneta. */
UCLASS()
class ARutaController : public APlayerController
{
	GENERATED_BODY()

public:
	/** @brief Resuelve la malla que se compartirá entre los cajones del encargo. */
	ARutaController();

	/** @brief Localiza el encargo del mapa y crea la camioneta y la carga una sola vez. */
	virtual void BeginPlay() override;

	/** @brief Vincula las acciones discretas y habilita las opciones de pausa. */
	virtual void SetupInputComponent() override;

	/**
	 * @brief Actualiza cámara y movimiento continuos o cede el control a la prueba.
	 * @param Dt Segundos desde el cuadro anterior.
	 */
	virtual void PlayerTick(float Dt) override;

	/**
	 * @brief Alinea la cámara con el actor que acaba de recibir el control.
	 * @param InPawn Personaje o camioneta de la partida.
	 */
	virtual void OnPossess(APawn* InPawn) override;

	/** @brief Aplica la proyección del escenario al objetivo antes de convertirlo a píxeles.
	 * @param Point Posición física en centímetros.
	 * @param Screen Posición visible relativa a la ventana del jugador.
	 * @return Verdadero si se puede dibujar el objetivo delante de la cámara.
	 */
	bool ProjectMarker(const FVector& Point, FVector2D& Screen) const;

	/** @brief Ajusta los indicadores del mundo a la vista actual sin deformar el HUD.
	 * @param WorldLocation Posición original del objeto.
	 * @param ScreenLocation Posición en píxeles, corregida al regresar.
	 * @param bPlayerViewportRelative Indica si la coordenada es relativa a la vista del jugador.
	 * @return Verdadero si se puede dibujar el indicador.
	 */
	virtual bool PostProcessWorldToScreen(FVector WorldLocation, FVector2D& ScreenLocation,
	                                      bool bPlayerViewportRelative) const override;

	/** @brief Indica si los actores necesarios están disponibles para jugar. */
	bool Ready() const;

	/** @brief Indica si el jugador está al volante. */
	bool Driving() const;

	/** @brief Indica si la cuadrilla está en pantalla y la partida espera confirmación. */
	bool Selecting() const { return bSelecting; }

	/** @brief Índice del fletero visible en el selector. */
	int32 PersonIndex() const { return Person; }

	/** @brief Índice de la textura actual del fletero. */
	int32 OutfitIndex() const { return Outfit; }

	/**
	 * @brief Presenta un fletero y su primera vestimenta.
	 * @param Index Puesto en la cuadrilla del encargo.
	 */
	void SelectPerson(int32 Index);

	/** @brief Con C, alterna la ropa en el selector o abre y cancela la pintura en el taller. */
	void ChangeOutfit();

	/** @brief Con V, alterna entre la lente original y la proyección 3D de la geometría activa. */
	void SwitchView();

	/** @brief Elige la variante hiperbólica con la tecla 1 del menú de pausa. */
	void ChooseHyperbolic();

	/** @brief Elige la variante esférica con la tecla 2 del menú de pausa. */
	void ChooseSpherical();

	/** @brief Permite mirar hasta el cenit sin enterrar el brazo de cámara en la ruta. */
	float UpwardLook() const { return FMath::Max(0.f, Pitch - MaxArmPitch); }

	/** @brief Cierra el selector y entrega el control al jugador. */
	void ConfirmPerson();

	/** @brief Construye la indicación de la etapa actual para la interfaz. */
	FRutaPrompt Prompt() const;

	/** @brief Devuelve el estado del encargo para consultas de solo lectura. */
	const FRutaManifest& Manifest() const { return Freight; }

	/** @brief Devuelve la camioneta del encargo, si ya fue creada. */
	const ARutaPickup* Vehicle() const { return Truck; }

	/** @brief Devuelve los puntos y el destino definidos en el nivel. */
	const ARutaJob* Job() const { return Route; }

	/** @brief Acceso al taller del nivel para las indicaciones del HUD. */
	const class ARutaWorkshop* Workshop() const { return Shop; }

	/** @brief Indica si E corresponde al mecánico en vez de a la camioneta. */
	bool NearPeter() const;

	/** @brief Indica si se abrió la vista previa de la pintura. */
	bool Painting() const { return OriginalPaint != INDEX_NONE; }

	/** @brief Indica si se acaba de confirmar el color durante este viaje. */
	bool Painted() const;

	/** @brief Muestra un color sin confirmarlo.
	 * @param Index Posición de la muestra en la paleta de la camioneta.
	 */
	void PreviewPaint(int32 Index);

	/** @brief Restituye la cámara a pie y termina la prueba del color.
	 * @param bApply Verdadero para conservar el color o falso para recuperar el anterior.
	 */
	void ClosePaint(bool bApply);

private:
	/** @brief Retrocede un puesto de la cuadrilla o de la paleta de pintura. */
	void PreviousPerson();

	/** @brief Avanza un puesto de la cuadrilla o de la paleta de pintura. */
	void NextPerson();

	/**
	 * @brief Verifica los índices y aplica el modelo y la textura elegidos.
	 * @param Index Puesto dentro del encargo.
	 * @param Style Variante del vestuario de ese puesto.
	 */
	void ShowPerson(int32 Index, int32 Style);

	bool bSelecting = true;
	int32 Person = 0;
	int32 Outfit = 0;
	int32 OriginalPaint = INDEX_NONE;
	double PaintedUntil = 0;

	UPROPERTY()
	TObjectPtr<class ARutaWorkshop> Shop;

	/** @brief Comprueba si la entrada manual está habilitada en esta partida. */
	bool CanInteract() const;

	/** @brief Calcula el punto de carga y su alcance sin generar textos de interfaz. */
	FRutaInteraction Interaction() const;

	/** @brief Mueve el cajón correspondiente si la acción es válida. */
	void Cargo();

	/** @brief Prioriza bajar al conducir y hablar con Peter al estar cerca de él a pie. */
	void UseTruck();

	/** @brief Recupera la camioneta en el punto de ruta más cercano. */
	void Recover();

	/**
	 * @brief Orienta la camioneta según los puntos vecinos y recoloca al fletero a pie.
	 * @param Index Índice válido dentro de la ruta del encargo.
	 */
	void ReturnToRoad(int32 Index);

	/**
	 * @brief Distribuye los cajones alrededor del centro del playón.
	 * @param bDelivery Selecciona el destino si es verdadero o el origen en otro caso.
	 * @param Index Posición del cajón en el encargo, desde cero.
	 * @return Posición mundial en centímetros.
	 */
	FVector Slot(bool bDelivery, int32 Index) const;

	/** @brief Comprueba proximidad, orientación de la chata y manos libres para subir. */
	bool CanEnter() const;

	/** @brief Indica si la caja de la camioneta llegó al área de descarga. */
	bool NearStore() const;

	/**
	 * @brief Prueba las dos puertas y luego el portón como puntos de salida.
	 * @return Verdadero si reubicó al fletero sobre suelo transitable y sin obstáculos.
	 */
	bool PlaceDriver();

	/** @brief Alterna entre partida y pausa. */
	void TogglePause();

	/** @brief Sale del juego si se abrió el menú de pausa. */
	void QuitFromPause();

	/** @brief Reinicia desde el menú o recupera el vehículo durante el viaje. */
	void HandleReset();

	/** @brief Con Enter, confirma los menús o repite el viaje tras la última entrega. */
	void RepeatTrip();

	UPROPERTY()
	TObjectPtr<ARutaMover> Driver;

	UPROPERTY()
	TObjectPtr<ARutaPickup> Truck;

	UPROPERTY()
	TObjectPtr<ARutaJob> Route;

	UPROPERTY()
	TObjectPtr<class UStaticMesh> Crate;

	UPROPERTY()
	TArray<TObjectPtr<class AStaticMeshActor>> Boxes;

	FRutaManifest Freight;
	float Orbit = 0;
	static constexpr float MaxArmPitch = 13.f; // Límite del brazo antes de tocar el piso.
	float Pitch = -15;

#if WITH_DEV_AUTOMATION_TESTS
	friend class FRutaDriveCheck;

	/**
	 * @brief Libera el recorrido de prueba al abandonar el nivel.
	 * @param Reason Motivo de finalización indicado por Unreal.
	 */
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	TSharedPtr<class FRutaDriveCheck> Check;
#endif
};
