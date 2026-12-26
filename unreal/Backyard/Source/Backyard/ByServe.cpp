#include "ByServe.h"
#include "ByCommon.h"
#include "ByShots.h"
#include "Engine/Engine.h"
#include "Engine/GameInstance.h"
#include "Engine/GameViewportClient.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/PlatformMemory.h"
#include "HAL/PlatformMisc.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/OutputDeviceFile.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "UObject/Package.h"
#include "UObject/UObjectIterator.h"
#include "UnrealClient.h"
#include "UnrealEngine.h"
static const TCHAR* Nowhere = TEXT("/Engine/Maps/Entry");
bool UByServe::ShouldCreateSubsystem(UObject* O) const { return By::Serving(); }
void UByServe::Initialize(FSubsystemCollectionBase& C)
{
	Super::Initialize(C); LoadBegan = FDateTime::UtcNow(); const TCHAR* L = FCommandLine::Get(); FParse::Value(L, TEXT("ByServe="), Dir); if (!FParse::Value(L, TEXT("ByServeName="), Name)) Name = TEXT("s1"); H = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateUObject(this, &UByServe::Tick), 0);
	if (GEngine) Fail = GEngine->OnTravelFailure().AddLambda([this](UWorld*, ETravelFailure::Type, const FString& S) { Failed = TEXT("the map could not be opened: ") + S; });
}
void UByServe::Deinitialize() { FTSTicker::RemoveTicker(H); if (GEngine) GEngine->OnTravelFailure().Remove(Fail); Super::Deinitialize(); }
FString UByServe::At() const { const UWorld* X = GetGameInstance()->GetWorld(); return X && X->HasBegunPlay() ? X->GetOutermost()->GetName() : FString(); }
void UByServe::Travel(const TCHAR* To) { if (UWorld* X = GetGameInstance()->GetWorld()) UGameplayStatics::OpenLevel(X, To); }
/** GB that Windows can still promise */
static double Room() { return FPlatformMemory::GetStats().AvailableVirtual / 1073741824.; }
/** remembers since when each loaded asset is in memory */
void UByServe::Note()
{
	TSet<FName> Now; for (TObjectIterator<UPackage> It; It; ++It) if (const FName N = It->GetFName(); N.ToString().StartsWith(TEXT("/Game/"))) { Now.Add(N); if (!Seen.Contains(N) && FPackageName::DoesPackageExist(N.ToString())) Seen.Add(N, LoadBegan); } for (auto It = Seen.CreateIterator(); It; ++It) if (!Now.Contains(It.Key())) It.RemoveCurrent();
}
/** nothing in memory is older than its file */
bool UByServe::Fresh(FString* Why) const
{
	for (const auto& P : Seen) { FString F; if (!FPackageName::DoesPackageExist(P.Key.ToString(), &F)) { if (Why) *Why = P.Key.ToString() + TEXT(" is gone"); return false; } if (IFileManager::Get().GetTimeStamp(*F) > P.Value) { if (Why) *Why = P.Key.ToString() + TEXT(" is new"); return false; } } return true;
}
void UByServe::Rest(bool bRest)
{	// idle: draws nothing and hardly turns, the card belongs to the others
	if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = bRest; if (bRest) GEngine->SetMaxFPS(12);
}
bool UByServe::Take()
{
	TArray<FString> F; IFileManager::Get().FindFiles(F, *(Dir / TEXT("*.req")), true, false); if (!F.Num()) return false; F.Sort(); FString Best; TSharedPtr<FJsonObject> J;
	// focus.txt lets some go first. So that the others are not left out for good, every third turn goes to whoever has waited longest, if that is more than ten minutes
	static int32 Since = 0; double Age = 600; if (Since >= 2) for (const FString& X : F) if (const double A = (FDateTime::UtcNow() - IFileManager::Get().GetTimeStamp(*(Dir / X))).GetTotalSeconds(); X[0] != F[0][0] && A > Age) if (const TSharedPtr<FJsonObject> K = By::LoadJson(Dir / X)) { Age = A; Best = X; J = K; }
	if (Best.IsEmpty()) for (const FString& X : F)
	{	// the oldest goes first, but whoever needs the map that is open now may go before (not for longer than two minutes)
		const TSharedPtr<FJsonObject> K = By::LoadJson(Dir / X); if (!K) continue; if (Best.IsEmpty()) { Best = X; J = K; if (Loaded.IsEmpty() || (FDateTime::UtcNow() - IFileManager::Get().GetTimeStamp(*(Dir / X))).GetTotalSeconds() > 120) break; } if (X[0] != Best[0]) break; if (By::Str(K, TEXT("map")) == Loaded) { Best = X; J = K; break; }
	}
	if (Best.IsEmpty()) return false; const double Now = FPlatformTime::Seconds();
	if (Loaded.IsEmpty() && Count > 0 && Room() < 15)
	{	// the memory was given to others meanwhile: q.py starts nothing new while this file is young, so there is room soon. Not longer than two minutes
		if (Wants == 0) { Wants = Now; UE_LOG(LogByGame, Display, TEXT("BYSERVE waits for memory, %.1f GB free"), Room()); } if (Now - Wants < 120) { FFileHelper::SaveStringToFile(TEXT("1"), *(Dir / TEXT("../.slots/pic_wants"))); return false; }
	}
	Wants = 0; Job = FPaths::GetBaseFilename(Best); if (!IFileManager::Get().Move(*(Dir / Job + TEXT(".") + Name), *(Dir / Best), false, false, false, true)) { Job.Empty(); return false; } Since = Best[0] == F[0][0] ? Since + 1 : 0;
	FString Mine; Twins.Reset(); FFileHelper::LoadFileToString(Mine, *(Dir / Job + TEXT(".") + Name)); for (const FString& X : F) if (FString T; X != Best && FFileHelper::LoadFileToString(T, *(Dir / X)) && T == Mine) Twins.Add(FPaths::GetBaseFilename(X));      // two agents asked for the same pictures: one run answers both
	Map = By::Str(J, TEXT("map")); Shots = By::Str(J, TEXT("shots")); W = By::Num(J, TEXT("w"), 1920); Ht = By::Num(J, TEXT("h"), 1080); Cmds.Reset(); By::Str(J, TEXT("cmds")).ParseIntoArray(Cmds, TEXT(",")); T0 = FPlatformTime::Seconds(); Failed.Empty();
	if (const FString L = By::Str(J, TEXT("log")); !L.IsEmpty()) { Log = MakeUnique<FOutputDeviceFile>(*L, true); GLog->AddOutputDevice(Log.Get()); } FString Why; const bool bSame = Map == Loaded && At() == Map && Fresh(&Why); UE_LOG(LogByGame, Display, TEXT("BYSERVE %s takes %s: %s, %s"), *Name, *Job, *Map, bSame ? TEXT("still open") : Why.IsEmpty() ? TEXT("opens it") : *(TEXT("opens it again, ") + Why)); Rest(false);
	if (bSame) { Go(EDo::Shoot); return true; } if (!FPackageName::DoesPackageExist(Map)) { Finish(TEXT("there is no map ") + Map); return true; } Loaded.Empty(); if (At() != Nowhere) Travel(Nowhere); Go(EDo::Empty); return true;
}
void UByServe::Finish(const FString& Problem)
{
	By::Restore(); ++Count; const FPlatformMemoryStats M = FPlatformMemory::GetStats(); UE_LOG(LogByGame, Display, TEXT("BYSERVE %s %s in %.1f s, %.1f GB in use%s%s"), *Job, Problem.IsEmpty() ? TEXT("done") : TEXT("FAILED"), FPlatformTime::Seconds() - T0, M.UsedVirtual / 1073741824., Problem.IsEmpty() ? TEXT("") : TEXT(": "), *Problem);
	if (Log) { GLog->FlushThreadedLogs(); GLog->RemoveOutputDevice(Log.Get()); Log->Flush(); Log->TearDown(); Log.Reset(); }
	const auto Say = [&](const FString& Id) { FFileHelper::SaveStringToFile(Problem.IsEmpty() ? FString(TEXT("0")) : TEXT("1 ") + Problem, *(Dir / Id + TEXT(".tmp"))); IFileManager::Get().Move(*(Dir / Id + TEXT(".done")), *(Dir / Id + TEXT(".tmp"))); };
	if (Problem.IsEmpty()) for (const FString& T : Twins) if (IFileManager::Get().Delete(*(Dir / T + TEXT(".req")), true, false, true)) { UE_LOG(LogByGame, Display, TEXT("BYSERVE answers %s as well, the same pictures"), *T); Say(T); }
	Say(Job); IFileManager::Get().Delete(*(Dir / Job + TEXT(".") + Name)); Job.Empty(); Go(EDo::Idle); Rest(true);
	if (M.UsedVirtual > 26ull << 30) { UE_LOG(LogByGame, Display, TEXT("BYSERVE has grown too big, starts again")); FPlatformMisc::RequestExit(false); }
}
bool UByServe::Tick(float Dt)
{
	const double Now = FPlatformTime::Seconds(); ++Wait; UWorld* X = GetGameInstance()->GetWorld(); if (!X || IsEngineExitRequested()) return true;
	if (Do == EDo::Idle)
	{
		if (Now - LastLook < .2) return true; LastLook = Now; if (IFileManager::Get().FileExists(*(Dir / Name + TEXT(".quit")))) { IFileManager::Get().Delete(*(Dir / Name + TEXT(".quit"))); UE_LOG(LogByGame, Display, TEXT("BYSERVE asked to stop")); FPlatformMisc::RequestExit(false); return true; } if (At().IsEmpty()) return true; if (Take()) { Quiet = 0; return true; } if (Count == 0) Rest(true); if (Quiet == 0) Quiet = Now;
		if (!Loaded.IsEmpty() && Now - Quiet > 40 && Room() < 26) { UE_LOG(LogByGame, Display, TEXT("BYSERVE nobody asks and memory is short (%.1f GB free): closes the map"), Room()); Loaded.Empty(); Travel(Nowhere); Go(EDo::Drop); } return true;
	}
	if (Do == EDo::Drop)
	{
		if (At() != Nowhere || Wait < 3) return true; FlushRenderingCommands(); CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS, true); CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS, true); FlushRenderingCommands(); FMemory::Trim(); Note(); UE_LOG(LogByGame, Display, TEXT("BYSERVE map closed, %.1f GB in use, %.1f GB free"), FPlatformMemory::GetStats().UsedVirtual / 1073741824., Room()); Quiet = 0; Go(EDo::Idle); Rest(true); return true;
	}
	if (!Failed.IsEmpty()) { Loaded.Empty(); Finish(Failed); return true; } if (Now - TState > (Do == EDo::Shoot ? 1500 : 420)) { Loaded.Empty(); Finish(TEXT("took too long")); FPlatformMisc::RequestExit(false); return true; }
	if (Do == EDo::Empty)
	{
		if (At() != Nowhere || Wait < 3) return true; FlushRenderingCommands(); CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS, true); CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS, true); FlushRenderingCommands(); Note(); FString Why;
		if (!Fresh(&Why)) { UE_LOG(LogByGame, Display, TEXT("BYSERVE cannot let go of old assets (%s): starts again"), *Why); if (Log) { GLog->RemoveOutputDevice(Log.Get()); Log->TearDown(); Log.Reset(); } IFileManager::Get().Move(*(Dir / Job + TEXT(".req")), *(Dir / Job + TEXT(".") + Name)); Job.Empty(); Go(EDo::Idle); LastLook = Now + 1e6; FPlatformMisc::RequestExit(false); return true; }
		UE_LOG(LogByGame, Display, TEXT("BYSERVE %d assets kept"), Seen.Num()); LoadBegan = FDateTime::UtcNow(); Travel(*Map); Go(EDo::Load); return true;
	}
	if (Do == EDo::Load)
	{
		if (At() != Map || IsAsyncLoading() || Wait < 4) return true; Note(); Loaded = Map; UE_LOG(LogByGame, Display, TEXT("BYSERVE map open after %.1f s, %d assets"), Now - TState, Seen.Num()); Go(EDo::Shoot); return true;
	}
	UByShots* S = X->GetSubsystem<UByShots>(); if (!S) { Finish(TEXT("no camera in this world")); return true; }
	FViewport* V = GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr; const FIntPoint Is = V ? V->GetSizeXY() : FIntPoint(W, Ht);
	if (!S->Busy() && !S->Ended())
	{
		if (Wait == 1) { for (const FString& C : Cmds) By::Exec(X, C); if (Is != FIntPoint(W, Ht)) FSystemResolution::RequestResolutionChange(W, Ht, EWindowMode::Windowed); return true; }
		if (Is != FIntPoint(W, Ht) && Wait < 90) return true; if (Is != FIntPoint(W, Ht)) UE_LOG(LogByGame, Warning, TEXT("BYSERVE picture size stays %d x %d"), Is.X, Is.Y); if (!S->Begin(Shots)) Finish(TEXT("cannot read ") + Shots); return true;
	}
	if (S->Ended()) { S->Reset(); Finish(FString()); } return true;
}
