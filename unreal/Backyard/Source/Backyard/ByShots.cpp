#include "ByShots.h"
#include "ByCommon.h"
#include "ByDoor.h"
#include "ByEye.h"
#include "ByWorld.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "ContentStreaming.h"
#include "Dom/JsonObject.h"
#include "DynamicRHI.h"
#include "Engine/Engine.h"
#include "Engine/World.h"
#include "GameFramework/PlayerController.h"
#include "GameFramework/Pawn.h"
#include "HAL/PlatformMisc.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "RenderTimer.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "UnrealClient.h"
bool UByShots::ShouldCreateSubsystem(UObject* Outer) const { FString F; const UWorld* W = Cast<UWorld>(Outer); return W && W->IsGameWorld() && (By::Serving() || FParse::Value(FCommandLine::Get(), TEXT("ByShots="), F)); }
static FVector V3(const TSharedPtr<FJsonObject>& O, const TCHAR* K, double S) { const TArray<TSharedPtr<FJsonValue>>* L; if (!O->TryGetArrayField(K, L) || L->Num() < 3) { const FString N(K); UE_LOG(LogTemp, Warning, TEXT("BYSHOT a camera without \"%s\""), K); return N == TEXT("up") ? FVector(0, 0, 1) : N == TEXT("fwd") ? FVector(0, -1, 0) : FVector::ZeroVector; } const auto& A = *L; return FVector(A[0]->AsNumber() * S, -A[1]->AsNumber() * S, A[2]->AsNumber() * S); }
void UByShots::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W); FString F; if (!By::Serving() && FParse::Value(FCommandLine::Get(), TEXT("ByShots="), F) && !Begin(F)) FPlatformMisc::RequestExit(false);
}
bool UByShots::Begin(const FString& F)
{
	FString Text; TSharedPtr<FJsonObject> J; Shots.Reset(); Report.Reset(); Cur = -1; Frame = 0; Settle = 240; Measure = 60; Least = 1.5; bEnded = false;
	if (!FFileHelper::LoadFileToString(Text, *F) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J)) { UE_LOG(LogTemp, Error, TEXT("BYSHOT cannot read %s"), *F); return false; }
	Out = J->GetStringField(TEXT("out")); if (J->TryGetNumberField(TEXT("settle"), Settle)) Least = 0; const TArray<FString> Open = By::Strings(J, TEXT("open")); bDoors = By::Serving() || J->HasField(TEXT("open")); bProfile = By::Flag(J, TEXT("profile"), false); J->TryGetNumberField(TEXT("measure"), Measure); if (By::Serving()) { Least = .8; Measure = FMath::Min(Measure, 40); }
	for (const auto& V : J->GetArrayField(TEXT("shots"))) { const auto O = V->AsObject(); FShot S; S.Name = O->GetStringField(TEXT("name")); S.Pos = V3(O, TEXT("pos"), 100); S.Fwd = V3(O, TEXT("fwd"), 1); S.Up = V3(O, TEXT("up"), 1); double D; if (O->TryGetNumberField(TEXT("hfov"), D)) S.Fov = D; if (O->TryGetNumberField(TEXT("ev"), D)) { S.EV = D; S.bEV = true; } if (O->TryGetNumberField(TEXT("warm"), D)) S.Warm = D; S.Cmds = By::Strings(O, TEXT("cmds")); S.Settle = By::Num(O, TEXT("settle"), 0); S.Open = Open; S.Open.Append(By::Strings(O, TEXT("open"))); bDoors |= O->HasField(TEXT("open")); Shots.Add(S); }
	if (!Cam) { Cam = GetWorld()->SpawnActor<ACameraActor>(); Cam->GetCameraComponent()->bConstrainAspectRatio = false; } return Shots.Num() > 0;
}
/** frames until the picture is quiet. In the shared game fewer than the list says: 60 frames differ no more from 300 than two runs of 300 do (checks/GAME/settle). "settle" at a single shot is always kept */
int32 UByShots::Rest() const { const FShot& S = Shots[Cur]; if (S.Settle > 0) return S.Settle; const int32 N = bNear && Least > 0 ? 120 : Settle; return By::Serving() ? FMath::Min(N, Cur == 0 ? 240 : Way < 1500 ? 75 : 130) : N; }
void UByShots::Tick(float Dt)
{
	Super::Tick(Dt); UWorld* W = GetWorld(); APlayerController* PC = W ? W->GetFirstPlayerController() : nullptr; if (!PC || !Cam || !Shots.Num()) return;
	if (Cur < 0 || Frame > Rest() + Measure + (bProfile ? 16 : 3))
	{
		if (++Cur >= Shots.Num()) { FFileHelper::SaveStringArrayToFile(Report, *(Out / TEXT("report.txt"))); UE_LOG(LogTemp, Display, TEXT("BYSHOT done")); if (!By::Serving()) FPlatformMisc::RequestExit(false); Shots.Reset(); bEnded = true; return; }
		Start = FPlatformTime::Seconds(); const FShot& S = Shots[Cur];
		 Way = Cur > 0 ? FVector::Dist(S.Pos, Shots[Cur - 1].Pos) : 1e6; bNear = Way < 500; Frame = Turn0 = bFresh ? -300 : Way > 1500 ? -40 : 0; bTurn = Frame < 0; bFresh = false; for (const FString& X : S.Cmds) By::Exec(W, X); if (bDoors) if (UByWorld* B = W->GetSubsystem<UByWorld>()) { for (AByDoor* D : B->Doors) if (D) D->Set(S.Open.Contains(D->Id)); for (const FString& N : S.Open) if (!B->FindDoor(N)) UE_LOG(LogTemp, Warning, TEXT("BYSHOT no door called %s"), *N); } Cam->SetActorLocationAndRotation(S.Pos, FRotationMatrix::MakeFromXZ(S.Fwd, S.Up).ToQuat()); UCameraComponent* C = Cam->GetCameraComponent(); C->SetFieldOfView(S.Fov);
		C->PostProcessBlendWeight = 1; C->PostProcessSettings.bOverride_AutoExposureMethod = C->PostProcessSettings.bOverride_AutoExposureApplyPhysicalCameraExposure = C->PostProcessSettings.bOverride_AutoExposureBias = S.bEV;      // without "ev" the eye of the game decides, as when walking
		if (UByEye* Eye = W->GetSubsystem<UByEye>()) { Eye->Settle(); Eye->WarmShot = S.Warm; } C->PostProcessSettings.AutoExposureMethod = AEM_Manual; C->PostProcessSettings.AutoExposureApplyPhysicalCameraExposure = false; C->PostProcessSettings.AutoExposureBias = S.EV; C->PostProcessSettings.bOverride_MotionBlurAmount = true; C->PostProcessSettings.MotionBlurAmount = 0;
		PC->SetViewTarget(Cam); if (APawn* Pn = PC->GetPawn()) Pn->SetActorHiddenInGame(true); FlushRenderingCommands(); IStreamingManager::Get().StreamAllResources(5.f);
	}
	const FShot& Now = Shots[Cur]; const int32 Settled = Rest();
	if (bTurn)
	{	// looks once around at a new place: trees and hedges that no camera has seen yet are not loaded and throw no shadow into the picture
		const int32 Dirs = Turn0 < -100 ? 8 : 4, Each = -Turn0 / Dirs, k = (Frame - Turn0) / Each; if (Frame >= 0 || k >= Dirs) { bTurn = false; Cam->SetActorLocationAndRotation(Now.Pos, FRotationMatrix::MakeFromXZ(Now.Fwd, Now.Up).ToQuat()); if (UByEye* Eye = W->GetSubsystem<UByEye>()) Eye->Settle(); } else Cam->SetActorLocationAndRotation(Now.Pos, FRotator(-4, k * 360.f / Dirs, 0));
	}
	if (Frame == Settled - 1)
	{	// new materials, meshes and textures are still being prepared: wait, then settle again with the real ones
		const double Been = FPlatformTime::Seconds() - Start; if (const int32 Left = By::Pending(); Left > 0)
		{
			if (!bHeld) UE_LOG(LogTemp, Display, TEXT("BYSHOT %s waits, Unreal still prepares %d shaders and assets"), *Now.Name, Left); bHeld = true; if (Been < 600) return;
			const FString L = FString::Printf(TEXT("%s NOT READY, %d still compiling, no picture"), *Now.Name, Left); Report.Add(L); UE_LOG(LogTemp, Error, TEXT("BYSHOT %s"), *L); bHeld = false; Frame = 1 << 20; return;
		}
		if (bHeld) { bHeld = false; Frame = FMath::Min(0, Settled - 240); IStreamingManager::Get().StreamAllResources(5.f); return; } if (Been < Least) return;
	}
	++Frame;
	if (Frame == Settled) { T0 = FPlatformTime::Seconds(); Gpu.Reset(); } if (Frame > Settled && Frame <= Settled + Measure) Gpu.Add(FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()));
	if (bProfile && Frame == Settled + Measure + 4) { UE_LOG(LogTemp, Display, TEXT("BYSHOT profile of %s"), *Shots[Cur].Name); GEngine->Exec(W, TEXT("ProfileGPU")); }
	if (Frame == Settled + Measure)
	{
		const double Ms = (FPlatformTime::Seconds() - T0) * 1000. / Measure; Gpu.Sort(); const UByEye* Eye = W->GetSubsystem<UByEye>(); const FString L = FString::Printf(TEXT("%s frame %.2f ms gpu %.2f ms (quiet quarter %.2f) eye ev %.2f sees %.3f"), *Shots[Cur].Name, Ms, Gpu.Num() ? Gpu[Gpu.Num() / 2] : 0.f, Gpu.Num() ? Gpu[Gpu.Num() / 8] : 0.f, Eye ? Eye->EV : 0.f, Eye ? Eye->Seen : 0.f); const FString File = Out / Shots[Cur].Name + TEXT(".png");
		if (Eye && Eye->Seen < .0005f) { const FString Bad = FString::Printf(TEXT("%s BLACK, no picture: the camera sees nothing at all. Was the map being written just now? Ask again"), *Shots[Cur].Name); Report.Add(Bad); UE_LOG(LogTemp, Error, TEXT("BYSHOT %s"), *Bad); IFileManager::Get().Delete(*File, false, true, true); return; }
		Report.Add(L); UE_LOG(LogTemp, Display, TEXT("BYSHOT %s"), *L);
		FScreenshotRequest::RequestScreenshot(File, false, false);
	}
}
