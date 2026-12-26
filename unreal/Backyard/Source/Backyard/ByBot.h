#pragma once
#include "CoreMinimal.h"
#include "HAL/PlatformProcess.h"
#include "ByPlayer.h"
#include "Subsystems/WorldSubsystem.h"
#include "ByBot.generated.h"
class AByWalker; class AByPlayer; class AByDoor;
/** The walking robot. Command line:
 *  -ByWalk [-BySpeed=run|walk] [-ByFrom=m] [-ByTo=m] [-ByPath=file.json] [-ByOut=folder] [-ByVideo=file.mp4] [-ByFast]     walks the loop like a player, with the real movement code
 *  -ByDoors     goes through every door of world/doors from both sides
 *  -ByAt="7.3|command;command#9|command"     console commands at these seconds of the walk.   -ByTex   once a second: video memory, texture pool, how many textures are not at full size
 *  -ByPlay=file.json   presses keys and takes pictures at given times, to test menus.   -ByTestLook   tests the remote desktop mouse logic */
UCLASS() class UByBot : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override; virtual void OnWorldBeginPlay(UWorld& W) override; virtual void Deinitialize() override; virtual void Tick(float Dt) override; virtual bool IsTickableWhenPaused() const override { return true; } virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UByBot, STATGROUP_Tickables); }
private:
	struct FEvent { FString Kind, Text; double S; FVector At; }; struct FFrame { float Ms, Gpu, Game, Render; double S; FVector At; float Ev = 0, Warm = 0; int32 Rays = 0; }; bool bFlown = false;
	void Walk(float Dt); void Doors(float Dt); void Play(float Dt); void Say(const TCHAR* Kind, const FString& T); void Finish(); void Probe(); void Frame(); void OpenVideo(); FString What(const FHitResult& H) const; bool Free(const FVector& Feet) const; bool Settle(const FVector& Near, FVector& Out, float Up = 200, float Down = 400) const;
	AByPlayer* PC() const; AByWalker* Me() const; enum class EMode : uint8 { Off, Walk, Doors, Play } Mode = EMode::Off;
	FByLoop Loop; FString Out, Video, Wav; float Glance = 0; double Pace = 0; int64 PaceN = 0; void WavStart(); void WavStop(); TWeakObjectPtr<class AByDoor> Through; double ThroughT = 0; bool bRun = true, bFast = false, bDone = false, bBegun = false; double From = 0, To = 0, S = 0, BestS = 0, T = 0, StartT = 0, StuckT = 0, SideT = 0, LastProbe = -9, Gone = 0, FallFrom = 0, Teleported = 0, LastWall = 0; int32 Idx = 1, Tries = 0, Side = 1, Wait = 0, Steps = 0; bool bFalling = false; FVector FallAt = FVector::ZeroVector, ProbeAt = FVector(1e9); TArray<FEvent> Events; TArray<FString> Eyes; TArray<FFrame> Frames; TArray<double> GroundZ; double PrevZ = 0; bool bPrevZ = false; FVector2D Yaws = FVector2D::ZeroVector; float LookYaw = 0, LookPitch = -3; TMap<FString, int32> Surf; TArray<TPair<double, double>> OffPlan;
	int32 DoorI = 0, DoorSide = 0, DoorStage = 0, DoorOk = 0; double StageT = 0; FVector DoorA = FVector::ZeroVector, DoorB = FVector::ZeroVector; TWeakObjectPtr<AByDoor> UsedDoor;
	struct FCue { double T; FString Key, Shot, Say; double Hold; double Value = 0; FVector2D Look; TArray<double> Place; bool bUp; }; TArray<FCue> Cues; TArray<TPair<double, FKey>> Ups; int32 Cue = 0;
	TArray<TPair<double, FString>> At; bool bTex = false; double TexT = 0, WaitFrom = 0, VramMax = 0; void Extras();
	void* PipeRead = nullptr; void* PipeWrite = nullptr; FProcHandle Ff; FDelegateHandle DrawHandle, StepHandle; int32 VideoFrames = 0, VideoW = 0, VideoH = 0;
};
