#pragma once

#include "CoreMinimal.h"
#include "Camera/PlayerCameraManager.h"
#include "RutaGeometry.h"
#include "RutaGeometryCamera.generated.h"

/** @brief Variante bidimensional que deforma la imagen después de renderizar el mundo. */
struct FRutaLens
{
	/** @brief Replica el muestreo del material para poder invertirlo en los indicadores.
	 * @param Point Punto de pantalla en el cuadrado centrado [-1,1].
	 * @param Amount Intensidad firmada de la curvatura.
	 * @return Coordenada de la escena original que lee el shader.
	 */
	static FVector2D Sample(FVector2D Point, double Amount);

	/** @brief Lleva un marcador proyectado por Unreal al mismo punto de la escena deformada.
	 * @param Source Posición original en el cuadrado centrado [-1,1].
	 * @param Amount Intensidad firmada de la curvatura.
	 * @return Posición en la imagen mostrada.
	 */
	static FVector2D Display(FVector2D Source, double Amount);
};

/** @brief Coordenadas del observador y cambio de origen que comparten la GPU y los marcadores. */
struct FRutaProjection
{
	FVector Eye = FVector::ZeroVector;
	FVector Shift = FVector::ZeroVector;
	/** @brief Posición transversal adimensional del ojo, factor de Lorentz e inversa del radio en cm⁻¹. */
	FVector4 Frame = FVector4(0, 0, 1, 0);

	/** @brief Obtiene el marco del ojo en el hiperboloide y en la esfera tridimensional.
	 * @param Eye Posición del ojo sobre el valle en cm.
	 * @param Center Centro de la base del mapa a la altura del suelo.
	 * @param HyperbolicRadiusCm Radio de curvatura del hiperboloide.
	 * @param SphericalRadiusCm Radio de la esfera en la carta estereográfica.
	 * @param Hyperbolic Fracción de la transformación hiperbólica.
	 * @param Spherical Fracción de la transformación esférica.
	 * @return Proyección instantánea, incluida la transición por el espacio plano.
	 */
	static FRutaProjection FromEye(FVector Eye, FVector Center, double HyperbolicRadiusCm, double SphericalRadiusCm,
	                               float Hyperbolic, float Spherical);

	/** @brief Calcula la posición aparente de un punto con la misma fórmula que el material.
	 * @param Point Coordenadas físicas en cm.
	 * @return Punto sobre el rayo que ve la cámara.
	 */
	FVector Project(const FVector& Point) const;
};

/** @brief Intensidades de las lentes de pantalla y los dos espacios durante una transición. */
struct FRutaViewWeights
{
	float Lens = 0;
	float Hyperbolic = 0;
	float Spherical = 0;
};

/** @brief Coordina la proyección del mundo y las variantes de pantalla a pie y en la chata. */
UCLASS()
class ARutaGeometryCamera : public APlayerCameraManager
{
	GENERATED_BODY()
public:
	/** @brief Incluye los materiales y los parámetros compartidos en el paquete de Windows. */
	ARutaGeometryCamera();

	/** @brief Conecta la vista al estado de la partida. */
	virtual void BeginPlay() override;

	/** @brief Desconecta el receptor al cerrar el viaje.
	 * @param Reason Motivo de cierre.
	 */
	virtual void EndPlay(const EEndPlayReason::Type Reason) override;

	/** @brief Sincroniza el origen de la proyección con la vista y aplica la lente sólo si corresponde.
	 * @param DeltaTime Segundos transcurridos.
	 * @param InOutPOV Vista de la cámara que sigue al jugador.
	 */
	virtual void ApplyCameraModifiers(float DeltaTime, FMinimalViewInfo& InOutPOV) override;

	/** @brief Devuelve la intensidad firmada de la lente de pantalla. */
	float Amount() const { return Applied.Lens; }

	/** @brief Devuelve las intensidades de la última imagen. */
	const FRutaViewWeights& Weights() const { return Applied; }

	/** @brief Proyección con la que se dibujó el mundo en el último cuadro. */
	const FRutaProjection& View() const { return AppliedView; }

	/** @brief Consulta la variante elegida aunque el túnel todavía no se haya cruzado.
	 * @param Mode Familia de geometrías.
	 * @return Verdadero si está elegida la lente original.
	 */
	bool UsesAlternative(ERutaGeometry Mode) const;

	/** @brief Cambia la variante elegida sin alterar la geometría de la misión.
	 * @param Mode Familia que se configura desde pausa o con V.
	 */
	void ToggleVariant(ERutaGeometry Mode);

	/** @brief Indica si el terreno cubre también la dirección del polo de la esfera. */
	bool IsClosed() const;

private:
	/** @brief Genera una sola vez la superficie que se curva en la GPU.
	 * @param Floor Componente de suelo del valle que mantiene su colisión.
	 */
	void PrepareSurface(class UInstancedStaticMeshComponent* Floor);

	/** @brief Comienza o redirige una transición.
	 * @param Previous Geometría anterior de la misión.
	 * @param Current Nuevo modo de la misión.
	 */
	UFUNCTION()
	void OnChanged(ERutaGeometry Previous, ERutaGeometry Current);

	/** @brief Devuelve las intensidades interpoladas según el reloj de la partida. */
	FRutaViewWeights Interpolated() const;

	/** @brief Actualiza el material por mundo y cambia la superficie sólo al entrar o salir.
	 * @param Eye Posición efectiva del ojo en centímetros.
	 * @param Weights Intensidades que se aplicarán al cuadro.
	 */
	void UpdateWorldView(FVector Eye, FRutaViewWeights Weights);

	UPROPERTY(EditDefaultsOnly, Category = "Geometría", meta = (ClampMin = "0", Units = "s"))
	float TransitionSeconds = .8f;

	UPROPERTY(EditDefaultsOnly, Category = "Geometría", meta = (ClampMin = "0", ClampMax = ".35"))
	float Strength = .32f;

	UPROPERTY(EditDefaultsOnly, Category = "Geometría", meta = (ClampMin = "5000", Units = "cm"))
	float HyperbolicRadiusCm = 6700.f;

	UPROPERTY(EditDefaultsOnly, Category = "Geometría", meta = (ClampMin = "3500", Units = "cm"))
	float SphericalRadiusCm = 5200.f;

	bool bHyperbolicLens = false;
	bool bSphericalLens = false;
	FVector ValleyCenter = FVector::ZeroVector;
	TWeakObjectPtr<class UInstancedStaticMeshComponent> FlatFloor;
	UPROPERTY(Transient)
	TObjectPtr<class UProceduralMeshComponent> Surface;

	UPROPERTY()
	TObjectPtr<class UMaterialParameterCollection> Projection;

	UPROPERTY()
	TObjectPtr<class UMaterialInterface> Lettering;

	/** @brief Conserva en el encuadre el paisaje que la proyección lleva sobre el observador.
	 * @param Active Indica si se debe usar el margen curvo o restaurar los límites del mapa.
	 */
	void UpdateVisibilityBounds(bool Active);

	UPROPERTY()
	TObjectPtr<class UMaterialInterface> Paint;

	UPROPERTY()
	TObjectPtr<class UMaterialInterface> CurvedPaint;

	TArray<TWeakObjectPtr<class UStaticMeshComponent>> ProjectedScenery;
	TArray<TWeakObjectPtr<class UTextRenderComponent>> ProjectedSigns;

	UPROPERTY()
	TObjectPtr<class UMaterialInterface> Material;

	UPROPERTY(Transient)
	TObjectPtr<class UMaterialInstanceDynamic> Instance;

	FPostProcessSettings Pass;
	double StartedAt = 0;
	FRutaViewWeights Initial;
	FRutaViewWeights Target;
	FRutaProjection AppliedView;
	FRutaViewWeights Applied;
};
