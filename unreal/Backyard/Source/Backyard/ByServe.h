#pragma once
#include "CoreMinimal.h"
#include "Containers/Ticker.h"
#include "Misc/OutputDeviceFile.h"
#include "Subsystems/GameInstanceSubsystem.h"
#include "ByServe.generated.h"

/** -ByServe=FOLDER -ByServeName=s1: a game that stays open and takes pictures for everybody, one request after another, so nobody waits for Unreal to start.
    A request is a file NAME.req (json: map, shots, w, h, cmds, log). The game takes it by renaming it to NAME.s1, works, writes NAME.done ("0", or "1 and why").
    The map is loaded again only when one of the files it was made of is newer. unreal/tools/serve.py starts and stops this game and speaks for shots.sh. */
UCLASS() class UByServe : public UGameInstanceSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override; virtual void Initialize(FSubsystemCollectionBase& C) override; virtual void Deinitialize() override;
private:
	enum class EDo : uint8 { Idle, Empty, Load, Shoot, Drop }; EDo Do = EDo::Idle; FTSTicker::FDelegateHandle H; FString Dir, Name, Job, Map, Shots, Loaded, Failed; TArray<FString> Cmds, Twins; int32 W = 1920, Ht = 1080, Wait = 0, Count = 0; double T0 = 0, TState = 0, LastLook = 0, Quiet = 0, Wants = 0; FDateTime LoadBegan; TMap<FName, FDateTime> Seen; TUniquePtr<FOutputDeviceFile> Log; FDelegateHandle Fail;
	bool Tick(float Dt); bool Take(); void Finish(const FString& Problem); void Rest(bool bRest); void Go(EDo S) { Do = S; Wait = 0; TState = FPlatformTime::Seconds(); } FString At() const; bool Fresh(FString* Why = nullptr) const; void Note(); void Travel(const TCHAR* To);
};
