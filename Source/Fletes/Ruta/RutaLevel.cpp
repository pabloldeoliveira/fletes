#include "RutaLevel.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/Texture2D.h"
#include "UObject/ConstructorHelpers.h"
#if WITH_EDITOR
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

	// Las referencias directas incluyen los modelos y atlas en la compilación de Windows.
	const auto AddPerson = [this](const FString& Id, const TCHAR* Motto, const TCHAR* First, const TCHAR* Second)
	{
		const FString Root = TEXT("/Game/Ruta/Cuadrilla/");
		FRutaPerson& Person = Crew.AddDefaulted_GetRef();
		Person.Name = TEXT("El ") + Id;
		Person.Motto = Motto;
		Person.Mesh =
		    ConstructorHelpers::FObjectFinder<USkeletalMesh>(*(Root + Id + TEXT("/SkeletalMeshes/") + Id)).Object;

		for (const TCHAR* Name : {First, Second})
		{
			const FString Path = Root + TEXT("T_") + Id + TEXT("_") + FString::FromInt(Person.Outfits.Num());
			FRutaOutfit& Outfit = Person.Outfits.AddDefaulted_GetRef();
			Outfit.Name = Name;
			Outfit.Atlas = ConstructorHelpers::FObjectFinder<UTexture2D>(*Path).Object;
		}

	};
	AddPerson(TEXT("Turro"), TEXT("Si hay partido, salimos temprano."), TEXT("De local"), TEXT("De visitante"));
	AddPerson(TEXT("Melenudo"), TEXT("Yo pongo la música, vos cebá."), TEXT("De gira"), TEXT("Recital"));
	AddPerson(TEXT("Rulo"), TEXT("¿Ese ropero? Lo llevo solo."), TEXT("De barrio"), TEXT("De verano"));
}

#if WITH_EDITOR
bool URutaTools::PrepareCrew(USkeletalMesh* Body, USkeletalMesh* Reference)
{

	if (!Body || !Reference || !Reference->GetSkeleton() ||
	    !Body->GetPathName().StartsWith(TEXT("/Game/Ruta/Cuadrilla/")))
	{
		return false;
	}

	const auto& Bones = Body->GetRefSkeleton();
	const auto& Rig = Reference->GetRefSkeleton();

	if (Bones.GetNum() != Rig.GetNum())
	{
		return false;
	}

	for (int32 I = 0; I < Bones.GetNum(); ++I)
	{

		if (Bones.GetBoneName(I) != Rig.GetBoneName(I) || Bones.GetParentIndex(I) != Rig.GetParentIndex(I) ||
		    !Bones.GetRefBonePose()[I].Equals(Rig.GetRefBonePose()[I], 0.001f))
		{
			return false;
		}

	}

	Body->Modify();
	Body->SetSkeleton(Reference->GetSkeleton());
	Body->SetPhysicsAsset(Reference->GetPhysicsAsset());
	return true;
}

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
