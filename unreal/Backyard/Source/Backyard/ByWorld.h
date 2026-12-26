#pragma once
#include "CoreMinimal.h"
#include "ByWalker.h"
#include "Subsystems/WorldSubsystem.h"
#include "ByWorld.generated.h"
class AByDoor; class USoundBase; class USoundAttenuation; class UStaticMeshComponent; class ULocalLightComponent; class UMaterialInstanceDynamic; class UPrimitiveComponent;
/** one small thing from world/interact */
USTRUCT() struct FByThing
{
	GENERATED_BODY()
	FString Id, Type, Prompt, Text, Sound; FVector At = FVector::ZeroVector; float Reach = 180, Hold = 40; bool bOn = false; FBySeat Seat;
	UPROPERTY() TArray<TObjectPtr<UStaticMeshComponent>> Parts; UPROPERTY() TArray<TObjectPtr<ULocalLightComponent>> Lights; UPROPERTY() TArray<TObjectPtr<UMaterialInstanceDynamic>> Glow; TArray<FTransform> Home; TArray<float> Lumens;
};
struct FByPick { AByDoor* Door = nullptr; int32 Thing = -1; FVector At = FVector::ZeroVector; FString Prompt; explicit operator bool() const { return Door || Thing >= 0; } };
struct FByZone { FString Id, Reverb; FBox Box = FBox(ForceInit); float Wet = .3f, Outdoor = .3f; TArray<FString> Doors; };
/** Everything the areas describe in world/*.json, made alive: doors, seats, lamps, things to pick up, footstep surfaces, rooms that sound like rooms. */
UCLASS() class UByWorld : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override; virtual void OnWorldBeginPlay(UWorld& W) override; virtual void Tick(float Dt) override; virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UByWorld, STATGROUP_Tickables); }
	/** finds the mesh of a Blender object. Near decides between several */
	UStaticMeshComponent* FindMesh(const FString& BlenderName, const FVector& Near);
	/** what the foot stands on; Where = the ground point */
	FString SurfaceAt(const FVector& Foot, const AActor* Ignore, FVector& Where);
	USoundBase* StepSound(const FString& Surface, bool bRun, int32 Foot, int32& Last); USoundAttenuation* NearAttenuation();
	void PlayAt(const FString& Path, const FVector& At, float Volume = 1);
	FByPick Pick(const FVector& Eye, const FVector& Dir, const AActor* Ignore) const;
	void Use(const FByPick& P, AByWalker* Who); AByDoor* FindDoor(const FString& Id) const;
	/** looking at something in the hand */
	bool Holding() const { return Held >= 0; } void TurnHeld(float Dx, float Dy); void PutBack(); FString Line; float LineTime = 0;
	bool IsIndoor(const FVector& P) const { const FByZone* Z = ZoneAt(P); return Z && Z->Outdoor < .99f; }
	/** height of the water surface over this place, or -1e9. From world/game/water.json */
	double WaterAt(const FVector& P) const;
	UPROPERTY() TArray<TObjectPtr<AByDoor>> Doors; UPROPERTY() TArray<FByThing> Things; int32 Missing = 0;
private:
	const FByZone* ZoneAt(const FVector& P) const; void IndexMeshes(); void MakeThings(); FString Lookup(const FString& Name) const;
	TMultiMap<FString, TWeakObjectPtr<UStaticMeshComponent>> Meshes; bool bIndexed = false; TArray<TPair<FString, FString>> Surfaces; TMap<TWeakObjectPtr<const UObject>, FString> SurfCache; TSet<FString> Told; TArray<FByZone> Zones; int32 LastAny = -1;
	UPROPERTY() TObjectPtr<USoundAttenuation> Atten; int32 Held = -1; float HeldT = 0; bool bBack = false; FQuat HeldTurn = FQuat::Identity; FQuat HeldBase = FQuat::Identity; FString NowReverb; float OutVol = 1; bool bMuffled = false; struct FWater { TArray<FVector> P; TArray<float> Half; bool bEllipse = false; FBox2D Box = FBox2D(ForceInit); }; TArray<FWater> Waters; void LoadWater(); void Ambient(float Dt, const FVector& Eye);
	struct FEventSound { TWeakObjectPtr<class AAmbientSound> A; float Every = 20, Next = 0; }; TArray<FEventSound> Events; UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Wind;
};
