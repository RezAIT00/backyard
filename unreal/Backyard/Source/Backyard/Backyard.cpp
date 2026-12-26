#include "Modules/ModuleManager.h"
#include "Containers/Ticker.h"
#include "CoreMinimal.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "UObject/LinkerLoad.h"
#include "UObject/Package.h"
#include "UObject/UObjectGlobals.h"
#include "UObject/UObjectIterator.h"
#endif
DEFINE_LOG_CATEGORY_STATIC(LogByFiles, Log, All);
/** An uncooked game keeps every asset file open for as long as it runs, so nobody could import anything next to it ("Error saving"). Once all is loaded the files are closed.
    Detach() and not ResetLoaders(): that one first reads the source data of every texture back into memory. */
class FBackyardModule : public FDefaultGameModuleImpl
{
#if WITH_EDITOR
	FTSTicker::FDelegateHandle Tick; double Since = 0;
	virtual void StartupModule() override { if (IsRunningGame()) Tick = FTSTicker::GetCoreTicker().AddTicker(FTickerDelegate::CreateRaw(this, &FBackyardModule::Close), .5f); }
	virtual void ShutdownModule() override { FTSTicker::RemoveTicker(Tick); }
	bool Close(float)
	{
		if (IsAsyncLoading() || !GEngine || !GEngine->GetWorldContexts().Num() || !GEngine->GetWorldContexts()[0].World() || !GEngine->GetWorldContexts()[0].World()->HasBegunPlay()) { Since = 0; return true; }
		const double Now = FPlatformTime::Seconds(); if (Since == 0) Since = Now; if (FAssetCompilingManager::Get().GetNumRemainingAssets() > 0 && Now - Since < 15) return true;
		TArray<FLinkerLoad*> L; for (TObjectIterator<UPackage> It; It; ++It) if (It->GetName().StartsWith(TEXT("/Game/"))) if (FLinkerLoad* X = It->GetLinker(); X && X->HasLoader()) L.Add(X);
		if (L.Num()) { for (FLinkerLoad* X : L) X->Detach(); UE_LOG(LogByFiles, Display, TEXT("BYFILES closed %d asset files in %.0f ms"), L.Num(), (FPlatformTime::Seconds() - Now) * 1000); }
		return true;
	}
#endif
};
IMPLEMENT_PRIMARY_GAME_MODULE(FBackyardModule, Backyard, "Backyard");
