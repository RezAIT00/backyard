#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "ByShots.generated.h"
/** -ByShots=<file.json> on the command line: goes to each camera, waits for streaming and lighting to settle, saves a PNG and the frame time, quits. */
UCLASS() class UByShots : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override;
	virtual void OnWorldBeginPlay(UWorld& World) override;
	virtual void Tick(float Dt) override;
	bool Begin(const FString& File); bool Busy() const { return Shots.Num() > 0; } bool Ended() const { return bEnded; } void Reset() { bEnded = false; }
	virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UByShots, STATGROUP_Tickables); }
private:
	struct FShot { FString Name; FVector Pos; FVector Fwd; FVector Up; float Fov = 78; float EV = 0; float Warm = -1; int32 Settle = 0; bool bEV = false; TArray<FString> Open, Cmds; };
	TArray<FShot> Shots; FString Out; int32 Cur = -1, Frame = 0, Turn0 = 0, Settle = 240, Measure = 60; double T0 = 0, Start = 0, Least = 1.5; bool bFresh = true, bTurn = false, bEnded = false, bHeld = false, bNear = false, bDoors = false, bProfile = false; float Way = 0; int32 Rest() const; TArray<float> Gpu; UPROPERTY() TObjectPtr<class ACameraActor> Cam; TArray<FString> Report;
};
