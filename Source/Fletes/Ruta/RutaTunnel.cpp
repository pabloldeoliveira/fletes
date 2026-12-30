#include "RutaTunnel.h"

#include "RutaPortal.h"
#include "Components/BoxComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Components/TextRenderComponent.h"
#include "Engine/StaticMesh.h"
#include "UObject/ConstructorHelpers.h"

ARutaTunnel::ARutaTunnel()
{
	auto* Structure = CreateDefaultSubobject<UStaticMeshComponent>(TEXT("Galeria"));
	SetRootComponent(Structure);
	Structure->SetMobility(EComponentMobility::Static);
	static ConstructorHelpers::FObjectFinder<UStaticMesh> Gallery(TEXT("/Game/Ruta/Vial/Tunel/StaticMeshes/Tunel"));
	Structure->SetStaticMesh(Gallery.Object);
	Structure->SetCollisionEnabled(ECollisionEnabled::NoCollision);

	// Las bocas viajan con el túnel. El eje X local siempre apunta fuera de la galería.
	const auto Portal = [&](FName Name, FVector Position, float Yaw, ERutaGeometry Destination)
	{
		auto* Gate = CreateDefaultSubobject<URutaPortal>(Name);
		Gate->SetupAttachment(Structure);
		Gate->SetRelativeLocationAndRotation(Position, FRotator(0, Yaw, 0));
		Gate->Destination = Destination;
		return Gate;
	};
	ElPinar = Portal(TEXT("BocaElPinar"), {-3850, 0, 270}, 180, ERutaGeometry::Euclidean);
	LaPosta = Portal(TEXT("BocaLaPosta"), {1950, 0, 270}, 0, ERutaGeometry::Spherical);
	Autopista = Portal(TEXT("BocaAutopista"), {0, -2100, 270}, -90, ERutaGeometry::Hyperbolic);

	// Medidas locales en cm. El suelo continuo evita escalones en los tres portales.
	const auto Block = [&](FName Id, FVector Center, FVector Size)
	{
		auto* Wall = CreateDefaultSubobject<UBoxComponent>(Id);
		Wall->SetupAttachment(Structure);
		Wall->SetMobility(EComponentMobility::Static);
		Wall->InitBoxExtent(Size * .5);
		Wall->SetRelativeLocation(Center);
		Wall->SetCollisionProfileName(TEXT("BlockAll"));
		Wall->SetGenerateOverlapEvents(false);
	};
	Block(TEXT("Losa"), {-950, 0, 595}, {5800, 1650, 90});
	Block(TEXT("LosaRamal"), {0, -1462.5, 595}, {1650, 1275, 90});
	Block(TEXT("Derecha"), {-950, 865, 275}, {5930, 200, 550});
	Block(TEXT("Izquierda"), {-2307.5, -865, 275}, {3085, 200, 550});
	Block(TEXT("Salida"), {1357.5, -865, 275}, {1185, 200, 550});
	Block(TEXT("RamalOeste"), {-865, -1432.5, 275}, {200, 1335, 550});
	Block(TEXT("RamalEste"), {865, -1432.5, 275}, {200, 1335, 550});
	Block(TEXT("LaderaSur"), {-990, 1420, 300}, {5460, 1010, 650});
	Block(TEXT("LaderaNorte"), {-2200, -1420, 300}, {2900, 1010, 650});
	const auto Sign = [&](FName Name, const TCHAR* Caption, FVector Position, float Yaw, float Size)
	{
		auto* Text = CreateDefaultSubobject<UTextRenderComponent>(Name);
		Text->SetupAttachment(Structure);
		Text->SetMobility(EComponentMobility::Static);
		Text->SetRelativeLocationAndRotation(Position, FRotator(0, Yaw, 0));
		Text->SetHorizontalAlignment(EHTA_Center);
		Text->SetVerticalAlignment(EVRTA_TextCenter);
		Text->SetWorldSize(Size);
		Text->SetText(FText::FromString(Caption));
		Text->SetTextRenderColor(FColor(255, 245, 207));
		Text->SetCastShadow(false);
	};
	Sign(TEXT("Entrada"), TEXT("TÚNEL DEL FLETE"), {-3945, 0, 652}, 180, 128);
	Sign(TEXT("Vuelta"), TEXT("EL PINAR  /  TALLER DE PETER"), {2045, 0, 652}, 0, 84);
	Sign(TEXT("Lateral"), TEXT("TÚNEL DEL FLETE"), {0, -2195, 652}, -90, 128);
	Sign(TEXT("Destinos"), TEXT("<   AUTOPISTA       |       LA POSTA   ^"), {-1167, 0, 467}, 180, 62);
	Sign(TEXT("Retorno"), TEXT("AUTOPISTA    /    EL PINAR"), {0, -1763, 467}, 90, 66);
	Sign(TEXT("Cruce"), TEXT("<   LA POSTA        |        EL PINAR   >"), {0, 739, 314}, -90, 61);
	int32 Index = 0;

	for (const FVector Position :
	     {FVector(-2820, 0, 445), FVector(-1060, 0, 445), FVector(830, 0, 445), FVector(0, -1450, 445)})
	{
		auto* Lamp = CreateDefaultSubobject<UPointLightComponent>(*FString::Printf(TEXT("Luz%d"), ++Index));
		Lamp->SetupAttachment(Structure);
		Lamp->SetMobility(EComponentMobility::Movable);
		Lamp->SetRelativeLocation(Position);
		Lamp->SetCastShadows(false);
		Lamp->SetIntensity(2600);
		Lamp->SetLightColor(FLinearColor(1, .81f, .54f));
		Lamp->SetAttenuationRadius(1030);
	}

}
