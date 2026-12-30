#pragma once

#include "CoreMinimal.h"

#if WITH_DEV_AUTOMATION_TESTS
class ARutaController;

/** @brief Reproduce un flete completo con las físicas de la partida y mide el tiempo entre cuadros. */
class FRutaDriveCheck
{
public:
	/**
	 * @brief Ejecuta la etapa actual del recorrido automático.
	 * @param PC Controlador local de la partida de prueba.
	 * @param Dt Segundos transcurridos desde el cuadro anterior.
	 */
	void Tick(ARutaController& PC, float Dt);

private:
	/** @brief Secuencia de la prueba, independiente del estado de cada cajón. */
	enum class EStage : uint8
	{
		Selection,
		Workshop,
		Start,
		Geometry,
		Crossing,
		Loading,
		Driving,
		Parking,
		Unloading,
		Verify,
		Finished
	};

	/**
	 * @brief Comprueba los modelos y texturas antes de confirmar el personaje del viaje.
	 * @param PC Controlador local con el selector abierto.
	 */
	void CheckCrew(ARutaController& PC);

	/**
	 * @brief Comprueba el taller y devuelve al fletero al recorrido habitual con la pintura elegida.
	 * @param PC Controlador de prueba en el playón.
	 */
	void CheckWorkshop(ARutaController& PC);

	/**
	 * @brief Camina hasta el cajón o la caja y ejecuta la interacción correspondiente.
	 * @param PC Controlador que usa las mismas reglas que el jugador.
	 */
	void HandleFreight(ARutaController& PC);

	/** @brief Verifica el túnel y barre ambos carriles con el volumen de la camioneta.
	 * @param PC Controlador de la prueba de recorrido.
	 * @return Verdadero si la ruta y el circuito lateral están despejados.
	 */
	bool CheckLanes(ARutaController& PC);

	/** @brief Comprueba que un auto ceda el paso y reanude la marcha en el ramal.
	 * @param PC Controlador que sitúa al peatón en el cruce de prueba.
	 */
	void CheckCrossing(ARutaController& PC);

	/** @brief Ensaya las distintas bocas y permite comparar las vistas desde un mismo lugar.
	 * @param PC Controlador de la partida de prueba.
	 */
	void CheckGeometry(ARutaController& PC);

	/**
	 * @brief Sigue la ruta y detiene la camioneta al llegar al playón.
	 * @param PC Controlador de la camioneta.
	 * @param Dt Duración del cuadro en segundos.
	 */
	void Drive(ARutaController& PC, float Dt);

	/**
	 * @brief Registra los tiempos de conducción una vez detenido el vehículo.
	 * @param Position Posición final de la camioneta en centímetros.
	 */
	void ReportDrive(const FVector& Position);

	/**
	 * @brief Comprueba la cantidad entregada y la posición física de cada cajón.
	 * @param PC Controlador del encargo completado.
	 */
	void Verify(const ARutaController& PC);

	/**
	 * @brief Solicita una captura solo si se activó el parámetro RutaPhotos.
	 * @param Name Nombre base del archivo PNG.
	 */
	void Photo(const TCHAR* Name);

	/**
	 * @brief Registra el resultado y solicita la salida de la partida de prueba.
	 * @param bPassed Indica si se completaron todas las verificaciones.
	 * @param Details Motivo del resultado para el registro.
	 */
	void Finish(bool bPassed, const FString& Details);

	EStage Stage = EStage::Selection;
	/** @brief Pasos de la visita opcional a Peter antes de iniciar el encargo. */
	enum class EVisit : uint8
	{
		Approach,
		Speak,
		Park,
		Exit,
		Counter,
		Colors,
		Accept,
		Return,
		Done
	};
	EVisit Visit = EVisit::Approach;
	FTransform StartDriver;
	FTransform StartTruck;
	bool bVisitPhoto = false;
	double VisitStart = 0;
	double LastVisitFrame = 0;
	TArray<double> VisitFrameTimes;
	int32 Profile = 0;
	int32 Style = 0;
	bool bWaitingForPreview = false;
	double Elapsed = 0;       ///< Tiempo simulado en segundos.
	double Next = 1.8;        ///< Espera inicial para estabilizar la suspensión.
	double DriveStart = 0;    ///< Reloj real al tomar el control de la chata.
	double PreviousFrame = 0; ///< Reloj real del cuadro de conducción anterior.
	int32 RoadIndex = 0;
	bool bPhoto = false;
	TWeakObjectPtr<class ARutaTraffic> Traffic;
	TWeakObjectPtr<class ARutaTunnel> Passage;
	int32 GeometryStep = 0;
	TArray<double> CurvedFramesMs;
	bool bCrossing = false;
	double CrossingStart = 0;
	TWeakObjectPtr<class UStaticMeshComponent> WaitingCar;
	FVector StoppedAt = FVector::ZeroVector;
	int32 NextPortal = 0;
	TArray<double> TunnelFramesMs;
	TArray<double> FrameTimesMs;
};
#endif
