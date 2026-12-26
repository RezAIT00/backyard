#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "ByLife.generated.h"
class AActor; class AByWalker; class UMaterialInstanceDynamic; class USceneComponent; class UStaticMeshComponent;
/** Animals that notice the player. Every world/life/*.json, all lengths in metres, film axes, yaw counted from +X towards +Y:
 *  "flee":[{"parts":[objects],"at":[x,y,z],"yaw":heading of the model at home,"near":11,"path":[[x,y,z],..],"speed":6,"hide":true,"back":240,"sound":"/Game/SOUND/.."}]
 *  "birds":[{"id","mesh":asset,"fly":{"body","arm_L","arm_R","hand_L","hand_R","shoulder":[x,y,z],"wrist":[x,y,z] (right wing; wrist counted from the shoulder)},"flap":[Hz,deg],"perches":[[x,y,z,yaw,hop radius]..],"speed":8,"flee":3.2,"fleeRun":6,"stay":[8,40],"sound"}] */
UCLASS() class UByLife : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override; virtual void OnWorldBeginPlay(UWorld& W) override; virtual void Tick(float Dt) override; virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UByLife, STATGROUP_Tickables); }
private:
	struct FFlee { TArray<TWeakObjectPtr<AActor>> A; TArray<FTransform> Home; TArray<TWeakObjectPtr<UMaterialInstanceDynamic>> M; TArray<FVector> Path; TArray<double> S; FVector At; FString Sound; float Yaw = 90, Near = 10, Speed = 6, Back = 240, T = 0, V = 0, Turn = 0; double D = 0; bool bHide = true; int32 State = 0; };
	struct FPerch { FVector P; float Yaw, R; };
	struct FBird { FString Id, Sound; TWeakObjectPtr<AActor> A; TWeakObjectPtr<UStaticMeshComponent> Sit, Fly; TWeakObjectPtr<USceneComponent> Arm[2], Hand[2]; TArray<FPerch> Perch; int32 At = 0; float Hz = 18, Deg = 50, Speed = 8, Flee = 3.2f, FleeRun = 6, Stay0 = 8, Stay1 = 40, Left = 10, Next = 1, Move = 1, Yaw = 0, Yaw0 = 0, Yaw1 = 0, U = 0, Len = 1, Beat = 0; FVector P = FVector::ZeroVector, P0, P1, C[4]; bool bFly = false; };
	void Flee(FFlee& F, const FVector& Who, float Dt); void Bird(FBird& B, const FVector& Who, float Speed, float Dt); void TakeOff(FBird& B, const FVector& Who, bool bScared); FVector Floor(const FVector& P) const;
	TArray<FFlee> Fleers; TArray<FBird> Birds; UPROPERTY() TArray<TObjectPtr<UObject>> Keep;
};
