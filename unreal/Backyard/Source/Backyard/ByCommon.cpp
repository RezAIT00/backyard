#include "ByCommon.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "ShowFlags.h"
#include "GameFramework/Actor.h"
#include "Components/PrimitiveComponent.h"
#include "ContentStreaming.h"
#include "Engine/Level.h"
#include "Engine/Texture2D.h"
#include "Materials/MaterialInstance.h"
#include "Materials/Material.h"
#include "UObject/UObjectIterator.h"
#include "RHI.h"
#include "RHIStats.h"
#include "RHICommandList.h"
#include "RenderResource.h"
#include "RenderingThread.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "HAL/IConsoleManager.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "PipelineStateCache.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "Sound/SoundBase.h"
#include "UObject/StrongObjectPtr.h"
#if WITH_EDITOR
#include "AssetCompilingManager.h"
#include "ShaderCompiler.h"
#endif
#if PLATFORM_WINDOWS
#include "Windows/AllowWindowsPlatformTypes.h"
#include <dxgi1_4.h>
#include "Windows/HideWindowsPlatformTypes.h"
#endif
DEFINE_LOG_CATEGORY(LogByGame);
namespace By
{
const FString& DataDir()
{
	static FString D;
	if (D.IsEmpty())
	{
#if WITH_EDITOR
		D = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../world"));
		if (!IFileManager::Get().DirectoryExists(*(D / TEXT("doors"))))
#endif
			D = FPaths::ConvertRelativePathToFull(FPaths::ProjectContentDir() / TEXT("By"));
	}
	return D;
}
TSharedPtr<FJsonObject> LoadJson(const FString& File)
{
	FString T; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(T, *File)) return nullptr;
	if (!FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), J)) { UE_LOG(LogByGame, Error, TEXT("BYDATA broken json: %s"), *File); return nullptr; }
	return J;
}
TArray<TSharedPtr<FJsonObject>> LoadFolder(const TCHAR* Folder)
{
	TArray<TSharedPtr<FJsonObject>> R; TArray<FString> Roots = { DataDir() }; FString X; if (FParse::Value(FCommandLine::Get(), TEXT("-ByData="), X)) Roots.Add(X);     // -ByData=folder: more doors and things, for test maps
	for (const FString& Root : Roots)
	{
		TArray<FString> F; const FString D = Root / Folder; IFileManager::Get().FindFiles(F, *(D / TEXT("*.json")), true, false); F.Sort();
		for (const FString& N : F) if (TSharedPtr<FJsonObject> J = LoadJson(D / N)) R.Add(J);
	}
	return R;
}
FVector Pos(const TArray<TSharedPtr<FJsonValue>>& A) { return A.Num() < 2 ? FVector::ZeroVector : Pos(A[0]->AsNumber(), A[1]->AsNumber(), A.Num() > 2 ? A[2]->AsNumber() : 0); }
bool Pos(const TSharedPtr<FJsonObject>& O, const TCHAR* K, FVector& Out) { const TArray<TSharedPtr<FJsonValue>>* A; if (!O->TryGetArrayField(K, A) || A->Num() < 2) return false; Out = Pos(*A); return true; }
bool Dir(const TSharedPtr<FJsonObject>& O, const TCHAR* K, FVector& Out) { if (!Pos(O, K, Out)) return false; Out /= 100; return true; }
double Num(const TSharedPtr<FJsonObject>& O, const TCHAR* K, double D) { O->TryGetNumberField(K, D); return D; }
bool Flag(const TSharedPtr<FJsonObject>& O, const TCHAR* K, bool D) { double N; if (O->TryGetBoolField(K, D)) return D; if (O->TryGetNumberField(K, N)) return N != 0; return D; }
FString Str(const TSharedPtr<FJsonObject>& O, const TCHAR* K, const FString& D) { FString S; return O->TryGetStringField(K, S) ? S : D; }
TArray<FString> Strings(const TSharedPtr<FJsonObject>& O, const TCHAR* K)
{
	TArray<FString> R; const TArray<TSharedPtr<FJsonValue>>* A; FString S;
	if (O->TryGetArrayField(K, A)) { for (const auto& V : *A) R.Add(V->AsString()); } else if (O->TryGetStringField(K, S)) R.Add(S);
	return R;
}
FString Say(const FVector& P) { return FString::Printf(TEXT("(%.2f, %.2f, %.2f)"), P.X / 100, -P.Y / 100, P.Z / 100); }
FString Clean(const FString& N) { return N.Replace(TEXT("."), TEXT("_")).Replace(TEXT(" "), TEXT("_")); }
bool Serving() { static const bool B = FCString::Stristr(FCommandLine::Get(), TEXT("-ByServe=")) != nullptr; return B; }
int32 Pending()
{
	int32 N = (int32)PipelineStateCache::NumActivePrecacheRequests();
#if WITH_EDITOR
	N += FAssetCompilingManager::Get().GetNumRemainingAssets(); if (GShaderCompilingManager) N += GShaderCompilingManager->GetNumRemainingJobs();
#endif
	return N;
}
static TSet<FString> Touched;
static double CardMB = 0;      // what the biggest card has
double Vram(double* Budget)
{
#if PLATFORM_WINDOWS
	static IDXGIAdapter3* A = [] { IDXGIFactory1* F = nullptr; IDXGIAdapter3* Best = nullptr; SIZE_T Most = 0; if (FAILED(CreateDXGIFactory1(__uuidof(IDXGIFactory1), reinterpret_cast<void**>(&F)))) return Best; IDXGIAdapter1* X = nullptr; for (UINT i = 0; F->EnumAdapters1(i, &X) != DXGI_ERROR_NOT_FOUND; ++i) { DXGI_ADAPTER_DESC1 D; X->GetDesc1(&D); if (D.DedicatedVideoMemory > Most) { IDXGIAdapter3* Y = nullptr; if (SUCCEEDED(X->QueryInterface(__uuidof(IDXGIAdapter3), reinterpret_cast<void**>(&Y)))) { if (Best) Best->Release(); Best = Y; Most = D.DedicatedVideoMemory; CardMB = Most / 1048576.; } } X->Release(); } F->Release(); return Best; }();
	DXGI_QUERY_VIDEO_MEMORY_INFO I = {}; if (A && SUCCEEDED(A->QueryVideoMemoryInfo(0, DXGI_MEMORY_SEGMENT_GROUP_LOCAL, &I))) { if (Budget) *Budget = I.Budget / 1048576.; return I.CurrentUsage / 1048576.; }
#endif
	return 0;
}
/** is there room for the walk on the graphics card? With other games beside it the card was full and hung in the first picture, the whole machine stood still for minutes (25 Dec, 5 of 33 starts; 0 of 40 with the card to itself). Free: what Windows allows us now, Need: what we want, both in MB. -ByFree=N: the first two answers are N, for tests */
bool Room(double& Free, double& Need)
{
	Vram(&Free); static int32 N = 0; int32 F = 0; if (FParse::Value(FCommandLine::Get(), TEXT("ByFree="), F) && ++N <= 2) Free = F; else if (FApp::IsUnattended()) Free = 0;
	Need = CardMB > 0 ? FMath::Min(15500., CardMB * .72) : 0; return Free <= 0 || Free >= Need;
}
// Unreal lets only 50 MB of textures be on their way at once (r.Streaming.MaxTempMemoryAllowed), one of our 8K atlases is 85 MB: they came in one after the other and walls, notes and bark stayed soft for 20 seconds and more. More at once costs nothing but a little memory for a moment
static TAutoConsoleVariable<int32> CVideo(TEXT("by.VideoMemory"), 0, TEXT("MB of video memory the whole game may use. Textures get what the rest leaves. 0: 16000 on a card with 24 GB or more, 12000 on a smaller one, in real play never more than Windows allows"));
static TAutoConsoleVariable<int32> CSpeed(TEXT("by.TextureSpeed"), 400, TEXT("MB of textures that may be on their way at once while walking"));
static TAutoConsoleVariable<float> CSharp(TEXT("by.Sharpness"), 1.5f, TEXT("how much finer than one texture dot per picture dot textures are kept. 1.5 is about one to two"));
static TAutoConsoleVariable<int32> CKnow(TEXT("by.KnowTextures"), 1, TEXT("1: tell Unreal which object shows which texture, so far things need less and near things get everything. 0: as before"));
int32 Blurry() { int32 N = 0; for (TObjectIterator<UTexture2D> It; It; ++It) N += It->bHasStreamingUpdatePending && It->IsStreamable(); return N; }
/** How many times a texture repeats per UV unit, so that Unreal knows how sharp it must be from where the player stands. Atlases 1, tiled ones by their "tile" number. What takes its place from the world and not from the mesh (ground, road, bark, water) can not be known: always full */
static void Repeats(UMaterialInterface* M)
{
	static const FName Tile(TEXT("tile")); static const TSet<FName> Once = { TEXT("M_Atlas"), TEXT("M_AtlasCloth"), TEXT("M_Leaf"), TEXT("M_Glass"), TEXT("M_HouseGlass"), TEXT("M_HouseDirt"), TEXT("M_HousePlant"), TEXT("M_PlantLeaf"), TEXT("M_PlantLeafCut"), TEXT("M_PlantStem"), TEXT("M_Fallen"), TEXT("M_Washing") };
	const UMaterial* Base = M->GetMaterial(); float S = .02f, V; if (M->GetScalarParameterValue(Tile, V)) S = FMath::Max(.02f, FMath::Abs(V)); else if (Base && Once.Contains(Base->GetFName())) S = 1;
	TArray<UTexture*> T; M->GetUsedTextures(T); TArray<FMaterialTextureInfo> D; for (const UTexture* X : T) if (X) { FMaterialTextureInfo& I = D.AddDefaulted_GetRef(); I.SamplingScale = S; I.UVChannelIndex = 0; I.TextureName = X->GetFName();
#if WITH_EDITORONLY_DATA
		I.TextureReference = FSoftObjectPath(X);
#endif
	}
	M->SetTextureStreamingData(D);
}
/** Unreal notes only once, while a level loads, which object shows which texture. Started from the project the textures are not ready then, and it knew none: everything wanted full size, and when that was too much, any texture lost a level, also the ones in front of the eyes. So: tell it again */
static void Introduce(UWorld* W, bool bAll)
{
	static TSet<FObjectKey> Known; if (bAll) Known.Reset(); int32 N = 0, Mats = 0; const double T0 = FPlatformTime::Seconds(); TArray<UMaterialInterface*> Ms;
	for (const ULevel* L : W->GetLevels()) if (L && L->bIsVisible) for (const AActor* A : L->Actors) if (A) A->ForEachComponent<UPrimitiveComponent>(false, [&](UPrimitiveComponent* C)
	{
		if (!C->IsRegistered() || !C->GetSceneProxy() || (!bAll && Known.Contains(C))) return; Ms.Reset(); C->GetUsedMaterials(Ms); if (!Ms.Num()) return; Known.Add(C);
		for (UMaterialInterface* M : Ms) if (M && !Known.Contains(M)) { Known.Add(M); Repeats(M); ++Mats; } IStreamingManager::Get().NotifyPrimitiveUpdated_Concurrent(C); ++N;
	});
	UE_LOG(LogByGame, Display, TEXT("BYROOM told Unreal which textures %d objects with %d materials use, %.0f ms"), N, Mats, (FPlatformTime::Seconds() - T0) * 1000);
}
/** The card hung in the very first picture of about one start in five (25 Dec, all shadow pages and all Lumen at once on two queues). So it gets the first pictures of a place in small portions, by LIGHT. -ByNoSoft: as before.
 There was also a brake here that wrote a fence to the card in every picture. It never helped against hitches and split the work of every picture in two: gone */
static int32 GSoft = 3, GSoftN = 0;      // 0 shapes only, 1 + shadows, 2 + Lumen, 3 + second queue = everything
static void SoftSet(int32 To)
{
	UGameViewportClient* V = GEngine ? GEngine->GameViewport : nullptr; if (!V || To == GSoft) return; GSoft = To; GSoftN = 0; FlushRenderingCommands();
	V->EngineShowFlags.SetDynamicShadows(To >= 1); V->EngineShowFlags.SetLumenGlobalIllumination(To >= 2); V->EngineShowFlags.SetLumenReflections(To >= 2);
	if (IConsoleVariable* Q = IConsoleManager::Get().FindConsoleVariable(TEXT("r.RDG.AsyncCompute"))) { if (To < 3) Q->Set(0, ECVF_SetByCode); else Q->Unset(ECVF_SetByCode); IConsoleManager::Get().CallAllConsoleVariableSinks(); }      // the renderer reads its own copy, which only a sink refreshes: without this line the first picture would still use both queues
	UE_LOG(LogByGame, Display, TEXT("BYLOAD soft start, step %d"), To);
}
void SoftBegin() { static const bool bNo = FCString::Stristr(FCommandLine::Get(), TEXT("-ByNoSoft")) != nullptr; if (!bNo && !GUsingNullRHI) SoftSet(0); }
void SoftStep() { if (GSoft < 2 && ++GSoftN >= 10) SoftSet(GSoft + 1); }
void SoftEnd() { SoftSet(3); }
/** On a big card with room every texture of the place is loaded in full behind the loading page and stays: HOME needs 7.7 GB for all of them. Before, 96 and 160 MB came in within one picture while walking, 4 to 5 jerks of 50 to 79 ms on 201 m; with everything there 1, and none from the card (25 Dec, 21:25). Too little room, or the picture server: as sharp as needed, like before */
static TAutoConsoleVariable<int32> CFull(TEXT("by.FullTextures"), 1, TEXT("1: all textures of the place in full when the card has 24 GB or more and 21 GB of them are free for us. 0: only what is needed"));
static bool bFullTex = false; bool FullTextures() { return bFullTex; }
static void Whole(double Used, double Budget)
{
	static IConsoleVariable* const V = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.FullyLoadUsedTextures")); static bool bAsked = false, bNever = false; if (!V || ((uint32)V->GetFlags() & ECVF_SetByMask) > (uint32)ECVF_SetByCode) return;
	if (!bAsked && Budget > 0) { bAsked = true; bNever = Serving() || CardMB < 23000 || Budget < 21000; }
	if (bFullTex && (Used > 20500 || (Budget > 0 && Used > Budget * .95))) { bNever = true; UE_LOG(LogByGame, Display, TEXT("BYROOM %.0f MB in use of %.0f allowed: textures only as sharp as needed from now on"), Used, Budget); }
	const bool b = bAsked && !bNever && CFull.GetValueOnGameThread() != 0; if (b == bFullTex) return; bFullTex = b; V->Set(b ? 1 : 0, ECVF_SetByCode); UE_LOG(LogByGame, Display, TEXT("BYROOM all textures in full: %s (%.0f MB allowed)"), b ? TEXT("yes") : TEXT("no"), Budget);
}
void Textures(bool bHurry)
{
	static IConsoleVariable* const Speed = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.MaxTempMemoryAllowed")); static IConsoleVariable* const Pool = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.PoolSize"));
	auto Mine = [](const IConsoleVariable* V) { return V && ((uint32)V->GetFlags() & ECVF_SetByMask) <= (uint32)ECVF_SetByCode; };      // somebody's console command stays
	// at most one texture per picture goes to the card while walking: several big ones at once stop every step of drawing
	static IConsoleVariable* const Share = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.AmortizeCPUToGPUCopy")); static IConsoleVariable* const Each = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.MaxNumTexturesToStreamPerFrame"));
	if (const int32 S = bHurry ? 0 : 1; Mine(Share) && Share->GetInt() != S) Share->Set(S, ECVF_SetByCode); if (Mine(Each) && Each->GetInt() != 1) Each->Set(1, ECVF_SetByCode);
	if (const int32 S = bHurry ? 1500 : FMath::Max(50, CSpeed.GetValueOnGameThread()); Mine(Speed) && Speed->GetInt() != S) Speed->Set(S, ECVF_SetByCode);
	static IConsoleVariable* const Boost = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.Boost")); static IConsoleVariable* const Hidden = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Streaming.HiddenPrimitiveScale"));
	if (const float B = CSharp.GetValueOnGameThread(); Mine(Boost) && Boost->GetFloat() != B) Boost->Set(B, ECVF_SetByCode); if (Mine(Hidden) && Hidden->GetFloat() != 1) Hidden->Set(1.f, ECVF_SetByCode);      // what is behind the player is as sharp as what is in front, but goes first when room is short
	static double Next = 0; const double Now = FPlatformTime::Seconds(); if (Now < Next) return; Next = Now + 1;
	if (UWorld* W = GEngine && GEngine->GameViewport ? GEngine->GameViewport->GetWorld() : nullptr; W && W->HasBegunPlay() && CKnow.GetValueOnGameThread())
	{
		static TWeakObjectPtr<UWorld> Of; static int32 Seen = 0; static bool bReady = false; int32 Up = 0; for (const ULevel* L : W->GetLevels()) Up += L && L->bIsVisible; if (Of.Get() != W) { Of = W; Seen = 0; bReady = false; }
		const bool bNow = !bReady && Pending() == 0; if (bNow || Up != Seen) { Introduce(W, bNow); Seen = Up; bReady |= bNow; }
	}
	{ double B = 0; const double U = Vram(&B); Whole(U, B); }
	if (!Mine(Pool)) return;
	static int32 Cap = 0, Last = -1; const int32 Is = Pool->GetInt(); if (Is != Last) Cap = Is;      // the quality in the menu sets the most textures may have
	double Budget = 0; const double Used = Vram(&Budget); if (Used <= 0 || Cap <= 0) return; FTextureMemoryStats St; RHIGetTextureMemoryStats(St); const double Tex = St.StreamingMemorySize / 1048576.;
	const int32 Asked = CVideo.GetValueOnGameThread(); const double All = FMath::Min(Asked > 0 ? (double)Asked : CardMB > 23000 ? 16000. : 12000., Budget > 0 && !Automated() ? Budget * .92 : 1e9); const int32 Want = FMath::Clamp((int32)((All - (Used - Tex) - (bHurry ? 1000 : 300)) / 100) * 100, FMath::Min(1500, Cap), Cap); Last = Is;
	if (Want < Is - 150 || Want > Is + 600 || (Want == Cap && Is != Cap)) { Pool->Set(Want, (EConsoleVariableFlags)((uint32)Pool->GetFlags() & ECVF_SetByMask)); Last = Pool->GetInt(); UE_LOG(LogByGame, Display, TEXT("BYROOM video memory %.0f of %.0f MB (Windows allows %.0f), textures hold %.0f and may take %d MB"), Used, All, Budget, Tex, Last); }
}
void Exec(UWorld* W, const FString& Cmd)
{
	const FString C = Cmd.TrimStartAndEnd(); FString N, V;
	if (Serving() && C.StartsWith(TEXT("r.PostProcessing.UserSceneTextureDebug"))) { UE_LOG(LogByGame, Error, TEXT("BYSERVE leaves out '%s': it crashes Unreal in a running game. Use OWN=1"), *C); return; }
	if (Serving() && C.Split(TEXT(" "), &N, &V)) if (IConsoleVariable* X = IConsoleManager::Get().FindConsoleVariable(*N)) { X->Set(*V.TrimStartAndEnd(), ECVF_SetByConsole); Touched.Add(N); return; } if (!C.IsEmpty()) GEngine->Exec(W, *C);
}
void Restore() { for (const FString& N : Touched) if (IConsoleVariable* X = IConsoleManager::Get().FindConsoleVariable(*N)) X->Unset(ECVF_SetByConsole); Touched.Reset(); }
bool Automated()
{
	static int32 A = -1;
	if (A < 0) { const TCHAR* C = FCommandLine::Get(); A = FCString::Stristr(C, TEXT("-ByShots")) || Serving() || FCString::Stristr(C, TEXT("-ByWalk")) || FCString::Stristr(C, TEXT("-ByDoors")); }
	return A == 1;
}
const TArray<TObjectPtr<USoundBase>>& Sounds(const FString& Path)
{
	static TMap<FString, TArray<TObjectPtr<USoundBase>>> Cache; static TArray<TStrongObjectPtr<USoundBase>> Keep;
	if (TArray<TObjectPtr<USoundBase>>* C = Cache.Find(Path)) return *C;
	TArray<TObjectPtr<USoundBase>> R;
	auto Try = [&](const FString& P) { if (!FPackageName::DoesPackageExist(P)) return false; if (USoundBase* S = LoadObject<USoundBase>(nullptr, *(P + TEXT(".") + FPackageName::GetShortName(P)))) { R.Add(S); Keep.Emplace(S); } return true; };
	if (FApp::CanEverRenderAudio()) { Try(Path); for (int32 i = 1; i < 40; ++i) if (!Try(FString::Printf(TEXT("%s_%02d"), *Path, i))) break; if (!R.Num()) UE_LOG(LogByGame, Log, TEXT("BYSOUND missing %s"), *Path); }
	return Cache.Add(Path, MoveTemp(R));
}
USoundBase* PickSound(const FString& Path, int32& Last)
{
	const auto& S = Sounds(Path); if (!S.Num()) return nullptr; int32 i = FMath::RandHelper(S.Num()); if (i == Last && S.Num() > 1) i = (i + 1 + FMath::RandHelper(S.Num() - 1)) % S.Num(); Last = i; return S[i];
}
}
