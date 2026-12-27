#include "RutaLevel.h"
#include "Components/InstancedStaticMeshComponent.h"
#if WITH_EDITOR
#include "Engine/SkeletalMesh.h"
#include "PhysicsEngine/PhysicsAsset.h"
#include "PhysicsEngine/SkeletalBodySetup.h"
#endif

ARutaScenery::ARutaScenery()
{
	Instances = CreateDefaultSubobject<UInstancedStaticMeshComponent>(TEXT("Instancias"));
	Instances->SetMobility(EComponentMobility::Static);
	Instances->SetCanEverAffectNavigation(false);
	SetRootComponent(Instances);
}

ARutaJob::ARutaJob()
{
	SetRootComponent(CreateDefaultSubobject<USceneComponent>(TEXT("Origen")));
}

#if WITH_EDITOR
bool URutaTools::PreparePickup(USkeletalMesh* Truck)
{

	if (!Truck || !Truck->GetPathName().StartsWith(TEXT("/Game/Ruta/Modelos/Chata/")) || !Truck->GetPhysicsAsset() ||
	    Truck->GetRefSkeleton().FindBoneIndex(TEXT("Chasis")) == INDEX_NONE)
	{
		return false;
	}

	// Chaos resuelve el contacto de las ruedas mediante trazas de suspensión.
	UPhysicsAsset* Asset = Truck->GetPhysicsAsset();
	Asset->Modify();
	Asset->ConstraintSetup.Reset();
	Asset->SkeletalBodySetups.Reset();
	Asset->CollisionDisableTable.Reset();
	USkeletalBodySetup* Body = NewObject<USkeletalBodySetup>(Asset, NAME_None, RF_Transactional);
	Body->BoneName = TEXT("Chasis");
	// Dimensiones completas en cm respecto del hueso Chasis. La caja inferior deja libres las ruedas.
	FKBoxElem Base(476, 186, 72);
	Base.Center = FVector(0, 0, 78);
	FKBoxElem Cab(114, 167, 63);
	Cab.Center = FVector(54, 0, 145);
	Body->AggGeom.BoxElems = {Base, Cab};
	Asset->SkeletalBodySetups.Add(Body);
	Asset->UpdateBodySetupIndexMap();
	Asset->UpdateBoundsBodiesArray();
	Asset->InvalidateAllPhysicsMeshes();
	Asset->PostEditChange();
	return true;
}
#endif
