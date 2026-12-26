#pragma once
#include "CoreMinimal.h"
#include "Kismet/BlueprintFunctionLibrary.h"
#include "ByImport.generated.h"
class UStaticMesh; class UWorld; class UMaterialInterface; class AActor;
/** Reads the .bin/.json files that tools/export_area.py writes. Called from Python as unreal.ByImport.* */
UCLASS() class UByImport : public UBlueprintFunctionLibrary
{
	GENERATED_BODY()
public:
	/** Builds every mesh record of Dir/Area.json into Package/NAME. Materials: slot key "kind|name" -> material. Returns the number built. Only: empty = all, else wildcard on the name. */
	UFUNCTION(BlueprintCallable, Category="By") static int32 BuildMeshes(const FString& Dir, const FString& Area, const FString& Package, const TMap<FString, UMaterialInterface*>& Materials, const FString& Only);
	/** One static mesh actor. Pos in cm. */
	UFUNCTION(BlueprintCallable, Category="By") static AActor* PlaceMesh(UWorld* World, UStaticMesh* Mesh, FVector Pos, FRotator Rot, FVector Scale, const FString& Label, bool bMovable);
	/** Adds one actor with an instanced component. Dir/Name.inst = float32 4x4 row-major matrices, column vectors, already in Unreal axes and cm. Optional Dir/Name.cust = NumCustom floats per instance. */
	UFUNCTION(BlueprintCallable, Category="By") static AActor* PlaceInstances(UWorld* World, UStaticMesh* Mesh, const FString& Dir, const FString& Name, int32 NumCustom, bool bCollision, float CullEndCm);
};
