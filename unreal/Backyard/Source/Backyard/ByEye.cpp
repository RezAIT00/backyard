#include "ByEye.h"
#include "ByWorld.h"
#include "Camera/PlayerCameraManager.h"
#include "Components/ExponentialHeightFogComponent.h"
#include "Engine/ExponentialHeightFog.h"
#include "Engine/PostProcessVolume.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Materials/MaterialParameterCollection.h"
#include "Materials/MaterialParameterCollectionInstance.h"
#include "SceneManagement.h"
#include "SceneView.h"
#include "SceneViewExtension.h"
/** picks up what the renderer measured */
class FByEyeView : public FWorldSceneViewExtension
{
public:
	FByEyeView(const FAutoRegister& A, UWorld* W) : FWorldSceneViewExtension(A, W) {}
	virtual void SetupViewFamily(FSceneViewFamily&) override {} virtual void BeginRenderViewFamily(FSceneViewFamily&) override {}
	virtual void SetupView(FSceneViewFamily&, FSceneView& V) override { if (V.State && !V.bIsSceneCapture) { const float A = V.State->GetLastAverageSceneLuminance(); if (A > 0 && FMath::IsFinite(A)) Avg = A; } }
	float Avg = 0;
};
static float SettledEV(float X) { return FMath::Log2(.20f / 1.5f) - .9f * (X - FMath::Log2(1.5f)); }
static float AfterReturn(float T)
{	// a real eye needs minutes after the sun. In the film he sees the room again within a second, so do we
	static const float P[][2] = { {0,0},{.27f,.065f},{.47f,.19f},{.8f,.43f},{1.13f,.59f},{1.63f,.60f},{2.13f,.58f},{2.63f,.52f},{3.13f,.45f},{3.63f,.39f},{4.13f,.32f},{5.13f,.23f},{6.13f,.16f},{7.13f,.12f},{9,.09f},{12,0} };
	for (int32 i = 1; i < UE_ARRAY_COUNT(P); ++i) if (T < P[i][0]) return FMath::Lerp(P[i - 1][1], P[i][1], (T - P[i - 1][0]) / (P[i][0] - P[i - 1][0]));
	return 0;
}
bool UByEye::ShouldCreateSubsystem(UObject* Outer) const { const UWorld* W = Cast<UWorld>(Outer); return W && W->IsGameWorld(); }
void UByEye::OnWorldBeginPlay(UWorld& W) { Super::OnWorldBeginPlay(W); View = FSceneViewExtensions::NewExtension<FByEyeView>(&W); }
void UByEye::Deinitialize() { View.Reset(); Super::Deinitialize(); }
static TAutoConsoleVariable<int32> CFar(TEXT("by.OutdoorRays"), 1, TEXT("1: reflections are lit the cheaper way when the camera is outside and more than 2.5 m from any room. 0: always the full way"));
void UByEye::Rays(const FVector& Eye, float Dt)
{
	static IConsoleVariable* const Mode = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Lumen.HardwareRayTracing.LightingMode")); static IConsoleVariable* const Level = IConsoleManager::Get().FindConsoleVariable(TEXT("sg.GlobalIlluminationQuality")); const UByWorld* B = GetWorld()->GetSubsystem<UByWorld>(); if (!Mode || !B) return;
	bool bFar = CFar.GetValueOnGameThread() != 0 && (!Level || Level->GetInt() >= 2) && !B->IsIndoor(Eye); for (int32 i = 0; bFar && i < 8; ++i) bFar = !B->IsIndoor(Eye + FRotator(0, i * 45, 0).Vector() * 250);
	OutT = bFar == bOut ? 0 : OutT + Dt; if (bFar != bOut && (OutT > 1 || Wait > 0)) { bOut = bFar; OutT = 0; }
	const uint32 By = (uint32)Mode->GetFlags() & ECVF_SetByMask; if (By > (uint32)ECVF_SetByCode) return;      // somebody's console command stays
	if (bOut && By != (uint32)ECVF_SetByCode && Mode->GetInt() == 1) Mode->Set(2, ECVF_SetByCode); else if (!bOut && By == (uint32)ECVF_SetByCode) Mode->Unset(ECVF_SetByCode);
}
void UByEye::Tick(float Dt)
{
	Super::Tick(Dt); UWorld* W = GetWorld(); APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr; if (!PC || !PC->PlayerCameraManager || !View) return;
	Rays(PC->PlayerCameraManager->GetCameraLocation(), Dt);
	if (!Vol.IsValid()) { if (Look++ % 20) return; for (TActorIterator<APostProcessVolume> I(W); I; ++I) if (I->ActorHasTag(TEXT("eye"))) { Vol = *I; break; } if (!Vol.IsValid()) return; for (TActorIterator<AExponentialHeightFog> I(W); I; ++I) { Fog = I->GetComponent(); if (Fog.IsValid()) { Fog0 = Fog->FogInscatteringLuminance; Fog1 = Fog->DirectionalInscatteringLuminance; } break; } }
	const float Avg = View->Avg; if (!(Avg > 0)) return;
	Seen = Avg; Dt = FMath::Clamp(Dt, 0.f, .1f); const float X = FMath::Log2(FMath::Clamp(Avg, 1e-4f, 200.f)), Floor = FMath::Log2(.09f); const UByWorld* B = W->GetSubsystem<UByWorld>(); const float Room = B && B->IsIndoor(PC->PlayerCameraManager->GetCameraLocation()) ? 1 : 0;
	if (Wait > 0) WarmA = WarmB = Room; WarmA += (Room - WarmA) * (1 - FMath::Exp(-Dt / 3.5f)); WarmB += (Room - WarmB) * (1 - FMath::Exp(-Dt / .5f)); if (!bWarmAsked) { bWarmAsked = true; Warm = LoadObject<UMaterialParameterCollection>(nullptr, TEXT("/Game/LIGHT/MPC_eye.MPC_eye"), nullptr, LOAD_NoWarn | LOAD_Quiet); }
	if (Warm) if (UMaterialParameterCollectionInstance* I = W->GetParameterCollectionInstance(Warm)) I->SetScalarParameterValue(TEXT("warm"), WarmNow = WarmShot >= 0 ? WarmShot : FMath::Max(WarmA, WarmB));
	if (Wait > 0)
	{
		--Wait; In = In0 = Room; const float O = FMath::Log2(1.1f); PlaceIn = Room > .5f ? FMath::Max(X, Floor) : FMath::Log2(.10f); PlaceOut = Room > .5f ? O : FMath::Lerp(O, X, .35f); Age = 9; Mem = 0; Since = 99; Haze = Room < .5f && X < FMath::Log2(.35f) ? X : PlaceOut;
	}
	In += (Room - In) * (1 - FMath::Exp(-Dt / .35f)); Age += Dt;
	if (In > .85f) PlaceIn += (X - PlaceIn) * (1 - FMath::Exp(-Dt / FMath::Min(12.f, 1.5f + Age))); else if (In < .15f) { PlaceOut += (X - PlaceOut) * (1 - FMath::Exp(-Dt / 12.f)); Haze += (X - Haze) * (1 - FMath::Exp(-Dt / 12.f)); if (In < .02f) Age = 0; }      // a new room is learned quickly, then slowly
	const float P = FMath::Max(PlaceIn, Floor) * In + FMath::Max(PlaceOut, Floor) * (1 - In); float D = X - P; D = D < 0 ? .46f * D : D - .5f * FMath::Tanh(D / .9f);      // a glance at something dark counts half, a door full of daylight almost fully
	Mem += (D - Mem) * (1 - FMath::Exp(-Dt / 6)); const float U = P + D - .7f * FMath::Tanh(.5f * (D - Mem) / .7f);
	auto Follow = [&](float& C, float Up, float Dn) { const float E = U - C; C += E * (1 - FMath::Exp(-Dt * (.3f + .7f * FMath::SmoothStep(.6f, 2.f, FMath::Abs(E))) / (E > 0 ? Up : Dn))); };
	Follow(Fast, .22f, .45f); Follow(Slow, .8f, 1.7f); if (Wait > 0) Fast = Slow = U;
	const float Want = SettledEV(U); Lag = SettledEV(.45f * Fast + .55f * Slow) - Want; if (Lag < 0) Lag = -1.15f * FMath::Tanh(-Lag / 1.15f);
	if (In > .5f && In0 <= .5f && Lag < -.2f) Since = 0; In0 = In; Since += Dt; if (Lag < 0) Lag = FMath::Min(Lag + AfterReturn(Since), FMath::Max(Lag, Since < 12 ? .16f * FMath::Min(1.f, -Lag / .15f) : 0.f)); EV = Want + Lag;
	{	// hall, entry and study of the house: coming in from the sun the walls have to be readable at once. The film never goes there, its camera stays north of the living room's back wall. Never brighter than what he sees asks for
		const FVector C = PC->PlayerCameraManager->GetCameraLocation(); const float On = Room > .5f && C.X > -360 && C.X < 310 && C.Y > 566 && C.Y < 924 ? 1 : 0;
		Hall = Wait > 0 ? On : Hall + (On - Hall) * (1 - FMath::Exp(-Dt / (On > 0 ? .15f : .6f))); EV += Hall * FMath::Max(0.f, FMath::Min(.9f, Want) - EV);
	}
	FPostProcessSettings& Z = Vol->Settings; Z.bOverride_AutoExposureMethod = Z.bOverride_AutoExposureBias = Z.bOverride_AutoExposureMinBrightness = Z.bOverride_AutoExposureMaxBrightness = true; Z.AutoExposureMethod = AEM_Basic; Z.AutoExposureMinBrightness = Z.AutoExposureMaxBrightness = 0; Z.AutoExposureBias = EV;      // equal limits: exposure is exactly 2^EV, and the renderer still measures
	// the haze has its own light, also where neither sun nor sky gets in: under trees it glowed blue. It follows how bright it is out here, streets and gardens stay at 1
	const float K = FMath::Clamp(1.3f * FMath::Pow(2.f, Haze) / 1.1f, .03f, 1.f); if (Fog.IsValid() && FMath::Abs(K - FogK) > .02f * FogK) { FogK = K; Fog->SetFogInscatteringColor(Fog0 * K); Fog->SetDirectionalInscatteringColor(Fog1 * K); }
}
