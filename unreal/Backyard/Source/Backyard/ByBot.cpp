#include "ByBot.h"
#include "AudioDeviceManager.h"
#include "AudioMixerDevice.h"
#include "AudioMixerPlatformNonRealtime.h"
#include "ByCommon.h"
#include "ByEye.h"
#include "ByDoor.h"
#include "ByLook.h"
#include "ByWalker.h"
#include "ByWorld.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "ContentStreaming.h"
#include "DynamicRHI.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/StaticMesh.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "HAL/PlatformMisc.h"
#include "InputKeyEventArgs.h"
#include "Misc/App.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PipelineStateCache.h"
#include "RenderTimer.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "UnrealClient.h"
#include "UObject/UObjectIterator.h"
extern RENDERCORE_API uint32 GGameThreadTime; extern RENDERCORE_API uint32 GRenderThreadTime;
AByPlayer* UByBot::PC() const { return Cast<AByPlayer>(GetWorld()->GetFirstPlayerController()); }
AByWalker* UByBot::Me() const { const AByPlayer* P = PC(); return P ? P->Me() : nullptr; }
bool UByBot::ShouldCreateSubsystem(UObject* O) const { const UWorld* W = Cast<UWorld>(O); const TCHAR* C = FCommandLine::Get(); return W && W->IsGameWorld() && (FCString::Stristr(C, TEXT("-ByWalk")) || FCString::Stristr(C, TEXT("-ByDoors")) || FCString::Stristr(C, TEXT("-ByPlay=")) || FCString::Stristr(C, TEXT("-ByTestLook"))); }
void UByBot::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W); const TCHAR* C = FCommandLine::Get(); FString X; if (FCString::Stristr(C, TEXT("-ByTestLook"))) { ByTestLook(); FPlatformMisc::RequestExit(false); return; }
	if (FParse::Value(C, TEXT("ByAt="), X, false)) { TArray<FString> A; X.ParseIntoArray(A, TEXT("#")); for (const FString& Q : A) { FString N, V; if (Q.Split(TEXT("|"), &N, &V)) At.Emplace(FCString::Atod(*N), V); } } bTex = FCString::Stristr(C, TEXT("-ByTex")) != nullptr;
	if (!FParse::Value(C, TEXT("ByOut="), Out)) Out = FPaths::ProjectSavedDir() / TEXT("ByWalk"); FParse::Value(C, TEXT("ByVideo="), Video); if (FParse::Value(C, TEXT("ByWav="), Wav)) FApp::SetUnfocusedVolumeMultiplier(1); if (FParse::Value(C, TEXT("BySpeed="), X)) bRun = X != TEXT("walk"); bFast = FCString::Stristr(C, TEXT("-ByFast")) != nullptr;
	if (FCString::Stristr(C, TEXT("-ByPlay=")))
	{
		Mode = EMode::Play; FParse::Value(C, TEXT("ByPlay="), X); static FString After; if (!After.IsEmpty()) X = After; TSharedPtr<FJsonObject> J = By::LoadJson(X); if (J) After = By::Str(J, TEXT("after"));      // "after" = the cues for the next map, when these here lead to the other place
		 if (!J) { UE_LOG(LogByGame, Error, TEXT("BYPLAY cannot read %s"), *X); FPlatformMisc::RequestExit(false); return; } J->TryGetStringField(TEXT("out"), Out);
		for (const auto& V : J->GetArrayField(TEXT("cues"))) { const auto O = V->AsObject(); FCue Q; Q.T = By::Num(O, TEXT("t"), 0); Q.Key = By::Str(O, TEXT("key")); Q.Shot = By::Str(O, TEXT("shot")); Q.Say = By::Str(O, TEXT("say")); Q.Hold = By::Num(O, TEXT("hold"), .05); Q.Value = By::Num(O, TEXT("value"), 0); Q.bUp = false; Q.Look = FVector2D(-999, 0); const TArray<TSharedPtr<FJsonValue>>* A; if (O->TryGetArrayField(TEXT("look"), A)) Q.Look = FVector2D((*A)[0]->AsNumber(), (*A)[1]->AsNumber()); if (O->TryGetArrayField(TEXT("place"), A)) for (const auto& N : *A) Q.Place.Add(N->AsNumber()); Cues.Add(Q); }
		FApp::SetFixedDeltaTime(1 / 60.); FApp::SetUseFixedTimeStep(true); return;
	}
	if (FCString::Stristr(C, TEXT("-ByDoors"))) { Mode = EMode::Doors; FApp::SetFixedDeltaTime(1 / 60.); FApp::SetUseFixedTimeStep(true); return; }
	Mode = EMode::Walk; const bool bOwn = FParse::Value(C, TEXT("ByPath="), X) && X == TEXT("map"); Loop.Load(bOwn ? GetWorld() : nullptr) /* -ByPath=map: the walk of this piece, world/game/MAPNAME.json */; if (!bOwn && FParse::Value(C, TEXT("ByPath="), X)) if (TSharedPtr<FJsonObject> J = By::LoadJson(X)) { TArray<FVector> Q; for (const auto& V : J->GetArrayField(TEXT("path"))) Q.Add(By::Pos(V->AsArray())); Loop.P.Reset(); Loop.S.Reset(); Loop.Way.Reset(); double L = 0; for (int32 i = 0; i + 1 < Q.Num(); ++i) { const int32 N = FMath::Max(1, (int32)(FVector::Dist2D(Q[i], Q[i + 1]) / 50)); for (int32 k = 0; k < N; ++k) { const FVector P = FMath::Lerp(Q[i], Q[i + 1], (double)k / N); if (Loop.P.Num()) L += FVector::Dist2D(P, Loop.P.Last()) / 100; Loop.P.Add(P); Loop.S.Add(L); } } if (Q.Num()) { L += FVector::Dist2D(Q.Last(), Loop.P.Last()) / 100; Loop.P.Add(Q.Last()); Loop.S.Add(L); } Loop.Length = L; }
	if (Loop.P.Num() < 2) { UE_LOG(LogByGame, Error, TEXT("BYWALK no path: run world/game/make_game.py")); FPlatformMisc::RequestExit(false); return; }
	To = Loop.Length; FParse::Value(C, TEXT("ByFrom="), From); FParse::Value(C, TEXT("ByTo="), To); To = FMath::Min(To, Loop.Length); From = FMath::Clamp(From, 0., To); S = BestS = From; if (bFast || !Video.IsEmpty() || !Wav.IsEmpty()) { FApp::SetFixedDeltaTime(1 / 60.); FApp::SetUseFixedTimeStep(true); } Frames.Reserve(80000);
}
void UByBot::Deinitialize() { if (PipeWrite) { FPlatformProcess::ClosePipe(nullptr, PipeWrite); PipeWrite = nullptr; } Super::Deinitialize(); }
FString UByBot::What(const FHitResult& H) const { const UPrimitiveComponent* C = H.GetComponent(); if (!C) return TEXT("nothing"); const UStaticMeshComponent* M = Cast<UStaticMeshComponent>(C); return FString::Printf(TEXT("%s (%s)"), M && M->GetStaticMesh() ? *M->GetStaticMesh()->GetPathName().LeftChop(M->GetStaticMesh()->GetName().Len() + 1) : *C->GetName(), *By::Say(H.ImpactPoint)); }
void UByBot::Say(const TCHAR* K, const FString& T0) { const AByWalker* M = Me(); FEvent E{K, T0, S, M ? M->Feet() : FVector::ZeroVector}; Events.Add(E); UE_LOG(LogByGame, Display, TEXT("BYWALK %-7s at %6.1f m %s  %s"), K, S, *By::Say(E.At), *T0); }
bool UByBot::Free(const FVector& F) const { FCollisionQueryParams Q(TEXT("ByFree"), false, Me()); return !GetWorld()->OverlapBlockingTestByChannel(F + FVector(0, 0, 88 + 6), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(23, 86), Q); }
bool UByBot::Settle(const FVector& N, FVector& O, float Up, float Down) const { FHitResult H; FCollisionQueryParams Q(TEXT("BySettle"), true, Me()); if (!GetWorld()->LineTraceSingleByChannel(H, N + FVector(0, 0, Up), N - FVector(0, 0, Down), ECC_Pawn, Q)) return false; O = H.ImpactPoint; return true; }
/** Unreal's computing sound device has 2 channels but says it has 8 loudspeakers: every sound that has a place in the world (steps, doors, birds) was then lost, only the ones without a place were heard. Puts the list right. It is a private member, a template argument may name it (standard C++) */
struct FByAzimuth { using Type = TArray<Audio::FChannelPositionInfo> Audio::FMixerDevice::*; friend Type ByMember(FByAzimuth); };
template <typename T, typename T::Type M> struct TByOpen { friend typename T::Type ByMember(T) { return M; } };
template struct TByOpen<FByAzimuth, &Audio::FMixerDevice::DeviceChannelAzimuthPositions>;
static void TwoSpeakers(Audio::FMixerDevice* A)
{
	const Audio::FAudioPlatformDeviceInfo& I = A->GetPlatformDeviceInfo(); if (I.NumChannels != 2 || I.OutputChannelArray.Num() <= 2) return;
	const_cast<Audio::FAudioPlatformDeviceInfo&>(I).OutputChannelArray.SetNum(2); (A->*ByMember(FByAzimuth())).RemoveAll([](const Audio::FChannelPositionInfo& P) { return P.Channel != EAudioMixerChannel::FrontLeft && P.Channel != EAudioMixerChannel::FrontRight; });
	UE_LOG(LogByGame, Display, TEXT("BYWALK sound device: 2 speakers, %d directions"), (A->*ByMember(FByAzimuth())).Num());
}
/** with -DeterministicAudio the engine has a sound device that computes instead of plays: we ask it for exactly one frame of sound per frame of the game, so a slow machine can neither drop nor shift anything */
static Audio::FMixerPlatformNonRealtime* ExactSound(UWorld* W)
{
	Audio::FMixerDevice* A = FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(W); if (!A || !A->GetAudioMixerPlatform() || !A->GetAudioMixerPlatform()->IsNonRealtime()) return nullptr;
	static IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("au.nrt.RenderEveryTick")); if (V && V->GetInt()) V->Set(0, ECVF_SetByConsole); TwoSpeakers(A); return static_cast<Audio::FMixerPlatformNonRealtime*>(A->GetAudioMixerPlatform());
}
void UByBot::Tick(float Dt)
{
	Super::Tick(Dt); if (bDone || !Me()) return; T += Dt; if (bBegun) Extras(); if (Mode != EMode::Play) By::Textures(!bBegun);
	Audio::FMixerPlatformNonRealtime* Exact = Wav.IsEmpty() ? nullptr : ExactSound(GetWorld()); 
	if (!Wav.IsEmpty() && GUsingNullRHI) if (FAudioDevice* A = GetWorld()->GetAudioDeviceRaw()) if (const APlayerCameraManager* C = PC() ? PC()->PlayerCameraManager.Get() : nullptr) A->SetListener(GetWorld(), 0, FTransform(C->GetCameraRotation(), C->GetCameraLocation()), Dt);      // Unreal moves the ears only while it draws a picture: without one they stayed at 0,0,0 and everything that has a place was out of hearing
	if (Exact) Exact->RenderAudio(1 / 60.);
	if (Pace > 0 && !Exact) { const double Due = Pace + ++PaceN / 60., Early = Due - FPlatformTime::Seconds(); if (Early > 0) FPlatformProcess::Sleep(Early); else if (Early < -.25) { UE_LOG(LogByGame, Warning, TEXT("BYWALK the sound run is %.2f s late, picture and sound will drift"), -Early); Pace -= Early; } } switch (Mode) { case EMode::Walk: Walk(Dt); break; case EMode::Doors: Doors(Dt); break; case EMode::Play: Play(Dt); break; default: break; }
}
void UByBot::Extras()
{
	const double Now = T - StartT; for (int32 i = 0; i < At.Num(); ++i) if (Now >= At[i].Key) { TArray<FString> L; At[i].Value.ParseIntoArray(L, TEXT(";")); for (const FString& X : L) { UE_LOG(LogByGame, Display, TEXT("BYAT %.2f s %s"), Now, *X); GEngine->Exec(GetWorld(), *X); } At.RemoveAt(i--); }
	if (Now < TexT) return; TexT = Now + 1; const double V = By::Vram(); VramMax = FMath::Max(VramMax, V); if (!bTex) return;
	int64 In = 0, All = 0; int32 N = 0, Low = 0, Two = 0; for (TObjectIterator<UTexture2D> It; It; ++It) if (It->IsStreamable()) { const FStreamableRenderResourceState R = It->GetStreamableResourceState(); if (!R.IsValid()) continue; ++N; Low += R.NumResidentLODs < R.MaxNumLODs; Two += R.NumResidentLODs + 2 < R.MaxNumLODs; In += It->CalcTextureMemorySizeEnum(TMC_ResidentMips); All += It->CalcTextureMemorySizeEnum(TMC_AllMips); }
	const IRenderAssetStreamingManager& M = IStreamingManager::Get().GetRenderAssetStreamingManager(); UE_LOG(LogByGame, Display, TEXT("BYTEX %5.1f s video memory %.0f MB, textures %lld of %lld MB, %d of %d smaller than full, %d by 3 steps or more. pool %lld, required %lld, over %lld MB"), Now, V, In >> 20, All >> 20, Low, N, Two, M.GetPoolSize() >> 20, M.GetRequiredPoolSize() >> 20, M.GetMemoryOverBudget() >> 20);
}
/** what is under the feet and just beside them, every 10 cm of way */
void UByBot::Probe()
{
	AByWalker* M = Me(); const FVector F = M->Feet(); FHitResult H; FCollisionQueryParams Q(TEXT("ByProbe"), true, M); const bool bHit = GetWorld()->LineTraceSingleByChannel(H, F + FVector(0, 0, 45), F - FVector(0, 0, 150), ECC_Pawn, Q);
	if (!bHit) { Say(TEXT("HOLE"), TEXT("no ground under the feet")); bPrevZ = false; return; } const double Z = H.ImpactPoint.Z; if (bPrevZ && FMath::Abs(Z - PrevZ) > 19 && !M->GetCharacterMovement()->IsFalling()) Say(Z > PrevZ ? TEXT("STEPUP") : TEXT("STEPDN"), FString::Printf(TEXT("%.0f cm, onto %s"), FMath::Abs(Z - PrevZ), *What(H)));
	// a crack in the ground: thin lines a little left and right that fall more than 20 cm below it
	const FVector D = FRotator(0, LookYaw, 0).Vector(), R(-D.Y, D.X, 0); for (const float K : {-14.f, 14.f}) { FHitResult G; if (!GetWorld()->LineTraceSingleByChannel(G, F + R * K + FVector(0, 0, 45), F + R * K - FVector(0, 0, 150), ECC_Pawn, Q)) Say(TEXT("GAP"), FString::Printf(TEXT("no ground %.0f cm %s of the feet"), FMath::Abs(K), K < 0 ? TEXT("left") : TEXT("right"))); }
	if (Loop.Way.Num()) { const double Off = (Z - Loop.P[FMath::Clamp(Idx, 0, Loop.P.Num() - 1)].Z) / 100; if (FMath::Abs(Off) > .22) OffPlan.Emplace(S, Off); } PrevZ = Z; bPrevZ = true;
}
void UByBot::Frame()
{
	FFrame F; F.Ms = FApp::GetDeltaTime() * 1000; if (!FApp::UseFixedTimeStep()) F.Ms = (FApp::GetCurrentTime() - FApp::GetLastTime()) * 1000; F.Gpu = FPlatformTime::ToMilliseconds(RHIGetGPUFrameCycles()); F.Game = FPlatformTime::ToMilliseconds(GGameThreadTime); F.Render = FPlatformTime::ToMilliseconds(GRenderThreadTime); F.S = S; F.At = Me()->Feet(); if (const UByEye* E = GetWorld()->GetSubsystem<UByEye>()) { F.Ev = E->EV; F.Warm = E->WarmNow; } static const IConsoleVariable* const Lm = IConsoleManager::Get().FindConsoleVariable(TEXT("r.Lumen.HardwareRayTracing.LightingMode")); F.Rays = Lm ? Lm->GetInt() : 0; Frames.Add(F);
}
void UByBot::Walk(float Dt)
{
	AByWalker* M = Me(); AByPlayer* P = PC(); UCharacterMovementComponent* C = M->GetCharacterMovement();
	if (!bBegun)
	{
		if (!bFast && !bFlown) { static const bool bNo = FCString::Stristr(FCommandLine::Get(), TEXT("-ByNoFly")) != nullptr; bFlown = bNo || P->Fly(Loop, From, To); if (!bFlown) return; }
		if (Wait == 0) { FVector F = Loop.At(From, &Idx), G; while (!Settle(F, G) && From < To - 2) { From += 1; F = Loop.At(From, &Idx); } if (!Settle(F, G)) { Say(TEXT("NOWAY"), TEXT("no ground anywhere on this part of the walk")); Finish(); return; } S = BestS = From; const FVector Q = Loop.At(From + 3); LookYaw = (Q - F).Rotation().Yaw; M->PlaceAt(G, LookYaw); WaitFrom = FPlatformTime::Seconds(); StepHandle = M->OnStep.AddLambda([this](int32, const FVector&, const FString& Sf, bool) { ++Surf.FindOrAdd(Sf); }); }
		const bool bBusy = !bFast && ((By::Pending() > 0 && T < 400) || (By::Blurry() > 2 && FPlatformTime::Seconds() - WaitFrom < 90)); if (++Wait < (bFast ? 20 : 150) || bBusy) return; bBegun = true; StartT = T; LastWall = FPlatformTime::Seconds(); if (!Video.IsEmpty()) OpenVideo(); if (!Wav.IsEmpty()) WavStart(); UE_LOG(LogByGame, Display, TEXT("BYWALK start at %.0f m, to %.0f m, %s. %d textures still soft after %.0f s"), From, To, bRun ? TEXT("running") : TEXT("walking"), By::Blurry(), FPlatformTime::Seconds() - WaitFrom); return;
	}
	if (!bFast) Frame(); const FVector F = M->Feet(); { const FVector E = By::ToFilm(M->EyePos()); const FRotator R = M->EyeRot(); Eyes.Add(FString::Printf(TEXT("%.4f,%.5f,%.5f,%.5f,%.4f,%.4f,%.4f,%.3f,%.3f,%d"), Dt, E.X, E.Y, E.Z, R.Pitch, -R.Yaw, R.Roll, F.Z / 100, M->Phase, C->IsFalling())); } const double Ahead = bRun ? 2.6 : 1.5;
	// where are we on the line. Only forward, only near, so the way back past the same corner does not confuse it
	int32 J = Loop.Near(F, Idx - 4, Idx + 14); if (J >= 0) { Idx = FMath::Max(Idx - 1, J); S = Loop.S[Idx]; } if (S > BestS + .12) { BestS = S; StuckT = 0; Tries = SideT > 0 ? Tries : 0; } else StuckT += Dt;
	if (S >= To - .6 || (Idx >= Loop.P.Num() - 2)) { Finish(); return; } if (FVector::Dist2D(F, ProbeAt) > 10) { ProbeAt = F; if (!C->IsFalling()) Probe(); }
	if (C->IsFalling() != bFalling) { bFalling = C->IsFalling(); if (bFalling) { FallAt = F; FallFrom = T; } else { const double Dz = (FallAt.Z - F.Z) / 100; if (Dz > .35) Say(TEXT("FALL"), FString::Printf(TEXT("fell %.2f m, from %s"), Dz, *By::Say(FallAt))); bPrevZ = false; } }
	if (bFalling && T - FallFrom > 1.6) { Say(TEXT("VOID"), FString::Printf(TEXT("fell out of the world from %s"), *By::Say(FallAt))); double N = BestS + 2; FVector G; while (N < To && !Settle(Loop.At(N, &Idx), G, 150, 250)) N += 1; if (N >= To) { Finish(); return; } Teleported += N - BestS; BestS = S = N; M->PlaceAt(G, LookYaw); bFalling = false; bPrevZ = false; return; }
	const FVector Goal = Loop.At(S + Ahead); FVector2D W = FVector2D(Goal - F).GetSafeNormal(); if (SideT > 0) { SideT -= Dt; W = (W * .35 + FVector2D(-W.Y, W.X) * Side).GetSafeNormal(); }
	if (!Through.IsValid()) for (AByDoor* X : P->World()->Doors) if (X && X->bWalkThrough && !X->bLocked && !X->IsOpen() && X->Crosses(F, Loop.At(S + 1.35))) { X->Use(M); Say(TEXT("DOOR"), X->Id); Through = X; ThroughT = 0; break; }      // a hand reaches for it before the nose does
	if (AByDoor* D = Through.Get()) { ThroughT += Dt; if (D->IsOpen() && ThroughT < 6 && (ThroughT < .5 || FMath::Abs(D->Angle - D->Target) > 18)) { W = FVector2D::ZeroVector; SideT = 0; StuckT = -.6; } else Through = nullptr; }      // waits until the door stands open, as anyone would
	if (StuckT > .7 && SideT <= 0)
	{
		if (Tries == 0) { AByDoor* D = nullptr; double Nr = 190; for (AByDoor* X : P->World()->Doors) if (X && X->bWalkThrough && !X->IsOpen() && !X->bLocked) { const double Q = FVector::Dist2D(X->GetActorTransform().TransformPosition(X->Leaf.GetCenter()), F); if (Q < Nr) { Nr = Q; D = X; } } if (D) { D->Use(M); Say(TEXT("DOOR"), D->Id); StuckT = -.6; Tries = 1; Through = D; ThroughT = 0; } }
		if (StuckT > .7) { if (Tries <= 1) Say(TEXT("STUCK"), TEXT("by ") + What(M->LastBlock)); ++Tries; if (Tries < 6) { Side = -Side; SideT = .35 + .22 * Tries; StuckT = -SideT - .35; } else { double N = BestS + 1; FVector G = F; while (N < To && (!Settle(Loop.At(N, &Idx), G, 60, 150) || !Free(G))) N += .5; Say(TEXT("BLOCKED"), FString::Printf(TEXT("no way past %s, jumped %.1f m"), *What(M->LastBlock), N - BestS)); Teleported += N - BestS; if (N >= To) { Finish(); return; } M->PlaceAt(G, LookYaw); BestS = S = N; Tries = 0; StuckT = 0; bPrevZ = false; } }
	}
	// the head: looks well ahead along the way, turns softly, glances around when filming
	const FVector See = Loop.At(FMath::Min(S + (bRun ? 7 : 5), Loop.Length)); const float Want = (See - F).Rotation().Yaw, Off = FMath::FindDeltaAngleDegrees(LookYaw, Want), Rate = FMath::Clamp(Off * 2.6f, -95.f, 95.f); Yaws.X += (Rate - Yaws.X) * By::Lag(Dt, .18f); LookYaw += Yaws.X * Dt; Glance += (FMath::Clamp(1 - FMath::Abs(Off) / 30, 0.f, 1.f) - Glance) * By::Lag(Dt, .5f); const float Gl = Video.IsEmpty() ? 0 : 1; const float Gy = Gl * (16 * FMath::Sin(T * .43) + 9 * FMath::Sin(T * .71 + 1)) * Glance, Gp = -3 + Gl * (3 * FMath::Sin(T * .37 + 2) - 2);
	P->SetControlRotation(FRotator(Gp, LookYaw + Gy, 0)); M->Drive(W, bRun, false, Dt);
}
void UByBot::Finish()
{
	if (bDone) return; bDone = true; WavStop(); FString R; auto Add = [&](const FString& L) { R += L + LINE_TERMINATOR; UE_LOG(LogByGame, Display, TEXT("BYWALK %s"), *L); }; TMap<FString, int32> N; for (const FEvent& E : Events) ++N.FindOrAdd(E.Kind); FString Sum; for (const auto& X : N) Sum += FString::Printf(TEXT("%s %d  "), *X.Key, X.Value);
	Add(FString::Printf(TEXT("SUMMARY %s: %.0f to %.0f m of %.0f, %.0f s, jumped over %.1f m. %s"), *GetWorld()->GetMapName(), From, S, Loop.Length, T - StartT, Teleported, Sum.IsEmpty() ? TEXT("no problems") : *Sum)); FString Sf; for (const auto& X : Surf) Sf += FString::Printf(TEXT("%s %d  "), *X.Key, X.Value); Add(TEXT("steps on: ") + Sf);
	if (OffPlan.Num()) { double A = OffPlan[0].Key, B = A, Mx = 0; for (int32 i = 0; i <= OffPlan.Num(); ++i) { if (i < OffPlan.Num() && OffPlan[i].Key - B < 2) { B = OffPlan[i].Key; if (FMath::Abs(OffPlan[i].Value) > FMath::Abs(Mx)) Mx = OffPlan[i].Value; continue; } Add(FString::Printf(TEXT("ground is not at plan.z from %.0f to %.0f m, up to %+.2f m"), A, B, Mx)); if (i < OffPlan.Num()) { A = B = OffPlan[i].Key; Mx = OffPlan[i].Value; } } }
	if (Frames.Num() > 30)
	{
		auto Pc = [&](auto Get, double Q) { TArray<float> V; for (const FFrame& F : Frames) V.Add(Get(F)); V.Sort(); return V[FMath::Clamp((int32)(Q * V.Num()), 0, V.Num() - 1)]; }; auto Ms = [](const FFrame& F) { return F.Ms; }; auto Gp = [](const FFrame& F) { return F.Gpu; }; auto Gm = [](const FFrame& F) { return F.Game; }; auto Rt = [](const FFrame& F) { return F.Render; };
		FVector2D Vs(0, 0); if (GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(Vs); int32 Late = 0, Bad = 0; for (const FFrame& F : Frames) { Late += F.Ms > 16.8f; Bad += F.Ms > 33.4f; }
		Add(FString::Printf(TEXT("frame ms at %dx%d: middle %.1f, 95%% %.1f, 99%% %.1f, worst %.1f. over 16.7 ms: %.1f%%, over 33 ms: %d of %d frames"), (int32)Vs.X, (int32)Vs.Y, Pc(Ms, .5), Pc(Ms, .95), Pc(Ms, .99), Pc(Ms, 1), 100. * Late / Frames.Num(), Bad, Frames.Num())); Add(FString::Printf(TEXT("gpu ms: quiet quarter %.1f, middle %.1f, 95%% %.1f, worst %.1f.  game thread %.1f / %.1f, render thread %.1f / %.1f (middle / 99%%)"), Pc(Gp, .125), Pc(Gp, .5), Pc(Gp, .95), Pc(Gp, 1), Pc(Gm, .5), Pc(Gm, .99), Pc(Rt, .5), Pc(Rt, .99)));
		Add(FString::Printf(TEXT("video memory: at most %.0f MB"), VramMax));
		TArray<int32> I; for (int32 i = 0; i < Frames.Num(); ++i) I.Add(i); I.Sort([&](int32 A, int32 B) { return Frames[A].Ms > Frames[B].Ms; }); for (int32 k = 0, d = 0; k < I.Num() && d < 12; ++k) { const FFrame& F = Frames[I[k]]; if (F.Ms < 18) break; Add(FString::Printf(TEXT("spike %.1f ms (gpu %.1f game %.1f render %.1f) at %.1f m %s"), F.Ms, F.Gpu, F.Game, F.Render, F.S, *By::Say(F.At))); ++d; }
		// slowest stretches, 25 m each
		TMap<int32, TPair<double, int32>> B; for (const FFrame& F : Frames) { auto& X = B.FindOrAdd((int32)(F.S / 25)); X.Key += F.Gpu; ++X.Value; } B.ValueSort([](const TPair<double, int32>& A, const TPair<double, int32>& C) { return A.Key / A.Value > C.Key / C.Value; }); int32 k = 0; for (const auto& X : B) { if (++k > 5) break; Add(FString::Printf(TEXT("heaviest: %d to %d m, gpu %.1f ms, around %s"), X.Key * 25, X.Key * 25 + 25, X.Value.Key / X.Value.Value, *By::Say(Loop.At(X.Key * 25 + 12)))); }
		TArray<FString> Csv; Csv.Add(TEXT("m,ms,gpu,game,render,x,y,z,ev,warm,rays")); for (const FFrame& F : Frames) { const FVector Q = By::ToFilm(F.At); Csv.Add(FString::Printf(TEXT("%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.2f,%.3f,%.3f,%d"), F.S, F.Ms, F.Gpu, F.Game, F.Render, Q.X, Q.Y, Q.Z, F.Ev, F.Warm, F.Rays)); } FFileHelper::SaveStringArrayToFile(Csv, *(Out / TEXT("frames.csv")));
	}
	Eyes.Insert(TEXT("dt,x,y,z,pitch,yaw,roll,ground,step,air"), 0); FFileHelper::SaveStringArrayToFile(Eyes, *(Out / TEXT("eye.csv")));
	FString L; for (const FEvent& E : Events) L += FString::Printf(TEXT("%-8s %7.1f m  %s  %s"), *E.Kind, E.S, *By::Say(E.At), *E.Text) + LINE_TERMINATOR; FFileHelper::SaveStringToFile(R + LINE_TERMINATOR + L, *(Out / TEXT("walk.txt"))); if (PipeWrite) { FPlatformProcess::ClosePipe(PipeRead, PipeWrite); PipeRead = PipeWrite = nullptr; FPlatformProcess::WaitForProc(Ff); UE_LOG(LogByGame, Display, TEXT("BYWALK video %s, %d frames"), *Video, VideoFrames); }
	UE_LOG(LogByGame, Display, TEXT("BYWALK report %s"), *(Out / TEXT("walk.txt"))); FPlatformMisc::RequestExit(false);
}
/** Unreal switches a silent mix off and a recording then leaves the silence out: 22 s of walk became 7 s of sound, and everything after a pause came too early. So it stays on while we record */
/** the finished mix of the game, from the first step to the last, as 16 bit wav. The run keeps to the clock with the same frame length as the film run, so both fit together */
void UByBot::WavStart()
{
	Audio::FMixerDevice* A = FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(GetWorld()); if (!A) { UE_LOG(LogByGame, Error, TEXT("BYWALK no sound device, no recording (do not use -nosound)")); Wav.Reset(); return; } if (IConsoleVariable* V = IConsoleManager::Get().FindConsoleVariable(TEXT("au.NeverDisableSubmixes"))) V->Set(1, ECVF_SetByConsole); A->StartRecording(nullptr, 600); Pace = FPlatformTime::Seconds(); PaceN = 0;
}
void UByBot::WavStop()
{
	if (Wav.IsEmpty() || Pace <= 0) return; Audio::FMixerDevice* A = FAudioDeviceManager::GetAudioMixerDeviceFromWorldContext(GetWorld()); if (!A) return; float Ch = 0, Sr = 0; Audio::FAlignedFloatBuffer& B = A->StopRecording(nullptr, Ch, Sr); const int32 N = B.Num(), C = (int32)Ch, Rate = (int32)Sr; TArray<uint8> F; if (N < 1 || C < 1) { UE_LOG(LogByGame, Error, TEXT("BYWALK the recording is empty")); return; }
	auto P4 = [&](uint32 X) { F.Append(reinterpret_cast<const uint8*>(&X), 4); }; auto P2 = [&](uint16 X) { F.Append(reinterpret_cast<const uint8*>(&X), 2); }; auto Tag = [&](const char* X) { F.Append(reinterpret_cast<const uint8*>(X), 4); }; const int32 Out2 = FMath::Min(C, 2), Fr = N / C; Tag("RIFF"); P4(36 + Fr * Out2 * 2); Tag("WAVE"); Tag("fmt "); P4(16); P2(1); P2(Out2); P4(Rate); P4(Rate * Out2 * 2); P2(Out2 * 2); P2(16); Tag("data"); P4(Fr * Out2 * 2);
	float Pk = 0; double Sq = 0; for (int32 i = 0; i < Fr; ++i) for (int32 k = 0; k < Out2; ++k) { const float X = B[i * C + k]; Pk = FMath::Max(Pk, FMath::Abs(X)); Sq += X * X; const int16 I = (int16)FMath::RoundToInt(FMath::Clamp(X, -1.f, 1.f) * 32767); P2((uint16)I); }
	FFileHelper::SaveArrayToFile(F, *Wav); UE_LOG(LogByGame, Display, TEXT("BYWALK sound %s: %.1f s, %d Hz, peak %.1f dB, average %.1f dB"), *Wav, (double)Fr / Rate, Rate, 20 * FMath::LogX(10.f, FMath::Max(Pk, 1e-6f)), 10 * FMath::LogX(10.0, FMath::Max(Sq / (Fr * Out2), 1e-12)));
}
/** every finished game frame goes straight into ffmpeg */
void UByBot::OpenVideo()
{
	if (!GEngine->GameViewport || !GEngine->GameViewport->Viewport) return; const FIntPoint Z = GEngine->GameViewport->Viewport->GetSizeXY(); VideoW = Z.X; VideoH = Z.Y; FString Exe = TEXT("ffmpeg.exe"); FParse::Value(FCommandLine::Get(), TEXT("ByFfmpeg="), Exe); if (!FPlatformProcess::CreatePipe(PipeRead, PipeWrite, true)) return;
	const FString A = FString::Printf(TEXT("-y -loglevel error -f rawvideo -pix_fmt bgra -s %dx%d -r 60 -i - -c:v hevc_nvenc -preset p7 -tune hq -rc vbr -cq 18 -b:v 0 -maxrate 200M -bufsize 400M -spatial-aq 1 -tag:v hvc1 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -movflags +faststart \"%s\""), VideoW, VideoH, *Video);
	Ff = FPlatformProcess::CreateProc(*Exe, *A, false, true, true, nullptr, 0, nullptr, nullptr, PipeRead); if (!Ff.IsValid()) { UE_LOG(LogByGame, Error, TEXT("BYWALK cannot start %s"), *Exe); FPlatformProcess::ClosePipe(PipeRead, PipeWrite); PipeRead = PipeWrite = nullptr; return; }
	DrawHandle = GEngine->GameViewport->OnEndDraw().AddLambda([this] { if (!PipeWrite || bDone) return; FViewport* V = GEngine->GameViewport->Viewport; TArray<FColor> Px; if (!V || !V->ReadPixels(Px) || Px.Num() != VideoW * VideoH) return; for (FColor& Q : Px) Q.A = 255; const uint8* B = reinterpret_cast<const uint8*>(Px.GetData()); int64 Left = (int64)Px.Num() * 4; while (Left > 0) { int32 W = 0; if (!FPlatformProcess::WritePipe(PipeWrite, B, (int32)FMath::Min<int64>(Left, 1 << 20), &W) || W <= 0) { UE_LOG(LogByGame, Error, TEXT("BYWALK ffmpeg stopped reading")); FPlatformProcess::ClosePipe(PipeRead, PipeWrite); PipeRead = PipeWrite = nullptr; return; } B += W; Left -= W; } ++VideoFrames; });
}
/** through every door, from both sides */
void UByBot::Doors(float Dt)
{
	AByWalker* M = Me(); AByPlayer* P = PC(); UByWorld* W = P->World(); auto& D = W->Doors; StageT += Dt; if (T < 1) return; if (!Wav.IsEmpty() && Pace <= 0) { WavStart(); if (Wav.IsEmpty()) Wav = TEXT(""); }
	if (DoorI >= D.Num()) { UE_LOG(LogByGame, Display, TEXT("BYDOORS done: %d doors, %d of the passages worked, %d objects missing"), D.Num(), DoorOk, W->Missing); WavStop(); bDone = true; FPlatformMisc::RequestExit(false); return; }
	AByDoor* X = D[DoorI]; const FVector H = X->GetActorLocation(); auto Next = [&](bool bOk, const FString& Why) { UE_LOG(LogByGame, Display, TEXT("BYDOORS %s %s side %d: %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), *X->Id, DoorSide, *Why); DoorOk += bOk; DoorStage = 0; StageT = 0; if (++DoorSide > 1) { DoorSide = 0; ++DoorI; } };
	if (X->bLocked) { DoorSide = 1; Next(true, TEXT("locked on purpose")); return; }
	if (DoorStage == 0)
	{
		const FVector C = X->Leaf.GetCenter(), Al = (C * FVector(1, 1, 0)).GetSafeNormal(), Nn(-Al.Y, Al.X, 0); const float Sg = DoorSide ? -1 : 1; const float Dist = X->bWalkThrough ? 105 : 75; DoorA = H + FVector(C.X, C.Y, 0) + Nn * Dist * Sg; DoorB = H + FVector(C.X, C.Y, 0) - Nn * 130 * Sg; FVector G; X->Set(false);
		if (!Settle(DoorA + FVector(0, 0, FMath::Min(0.f, (float)(60 - (H.Z - DoorA.Z)))), G, 100, 260) || !Free(G)) { if (X->bWalkThrough || DoorSide) Next(!X->bWalkThrough, FString::Printf(TEXT("cannot stand in front of it at %s"), *By::Say(DoorA))); else Next(true, TEXT("this side is closed off")); return; }
		M->PlaceAt(G, (H + C - G).Rotation().Yaw, 0); DoorStage = 1; StageT = 0; return;
	}
	const FVector Aim = X->GetActorTransform().TransformPosition(X->Leaf.GetCenter()); P->SetControlRotation(DoorStage < 3 ? (Aim - M->EyePos()).Rotation() : (DoorB - M->Feet()).Rotation());
	if (DoorStage == 1) { M->Drive(FVector2D::ZeroVector, false, false, Dt); if (StageT > .5) { const FByPick K = W->Pick(M->EyePos(), (Aim - M->EyePos()).GetSafeNormal(), M); if (K.Door != X) { Next(false, FString::Printf(TEXT("no prompt from %s"), *By::Say(M->EyePos()))); return; } W->Use(K, M); DoorStage = 2; StageT = 0; } }
	else if (DoorStage == 2) { M->Drive(FVector2D::ZeroVector, false, false, Dt); if (X->Openness() > .97f || StageT > 7) { if (X->Openness() < .8f) { Next(false, FString::Printf(TEXT("opens only %.0f %%, player at %s"), X->Openness() * 100, *By::Say(M->Feet()))); return; } if (!X->bWalkThrough) { Next(true, TEXT("opens")); return; } DoorStage = 3; StageT = 0; } }
	else if (DoorStage == 3)
	{	// aim for the middle of the opening first, then beyond
		const FVector C = X->Leaf.GetCenter(), Mid = H + FVector(C.X, C.Y, 0), Nn = (DoorB - DoorA).GetSafeNormal2D(); const double Along = FVector::DotProduct(M->Feet() - Mid, Nn); const FVector To2 = Along < -20 ? Mid - Nn * 10 : DoorB; M->Drive(FVector2D(To2 - M->Feet()).GetSafeNormal(), false, false, Dt); if (Along > 65) Next(true, FString::Printf(TEXT("through in %.1f s"), StageT)); else if (StageT > 6) Next(false, FString::Printf(TEXT("cannot get through, stopped at %s by %s"), *By::Say(M->Feet()), *What(M->LastBlock)));
	}
}
/** keys and pictures on a timetable */
void UByBot::Play(float Dt)
{
	AByPlayer* P = PC(); if (!bBegun) { if (P->Page == EByPage::Loading) return; bBegun = true; StartT = T; UE_LOG(LogByGame, Display, TEXT("BYPLAY menu is up")); } const double Now = T - StartT;
	auto Axis = [&](const FKey& K, float V) { P->InputKey(FInputKeyEventArgs(GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr, FInputDeviceId::CreateFromInternalId(0), K, V, Dt, 1, FPlatformTime::Cycles64())); };
	auto Key = [&](const FKey& K, bool bDown) { if (K.IsAxis1D()) { if (!bDown) Axis(K, 0); return; } P->InputKey(FInputKeyEventArgs(GEngine->GameViewport ? GEngine->GameViewport->Viewport : nullptr, FInputDeviceId::CreateFromInternalId(0), K, bDown ? IE_Pressed : IE_Released, FPlatformTime::Cycles64())); }; for (int32 i = Ups.Num() - 1; i >= 0; --i) if (Now >= Ups[i].Key) { Key(Ups[i].Value, false); Ups.RemoveAt(i); }
	while (Cue < Cues.Num() && Now >= Cues[Cue].T)
	{
		const FCue& Q = Cues[Cue++]; if (!Q.Key.IsEmpty()) { const FKey K(*Q.Key); if (!K.IsValid()) UE_LOG(LogByGame, Error, TEXT("BYPLAY unknown key %s"), *Q.Key); if (K.IsAxis1D()) Axis(K, Q.Value); else Key(K, true); Ups.Emplace(Now + Q.Hold, K); } if (Q.Look.X > -900) P->SetControlRotation(FRotator(Q.Look.Y, -Q.Look.X, 0)); if (Q.Place.Num() >= 3) { FVector G = By::Pos(Q.Place[0], Q.Place[1], Q.Place[2]); Settle(G, G, 100, 200); Me()->PlaceAt(G, Q.Place.Num() > 3 ? -Q.Place[3] : 0); }
		if (!Q.Shot.IsEmpty()) FScreenshotRequest::RequestScreenshot(Out / Q.Shot, true, false); const AByWalker* M = Me(); UE_LOG(LogByGame, Display, TEXT("BYPLAY %5.2f s key '%s' shot '%s' %s | page %d prompt '%s' at %s eye %s speed %.2f seated %d walked %.1f m"), Now, *Q.Key, *Q.Shot, *Q.Say, (int32)P->Page, P->PromptT > .5f ? *P->PromptText : TEXT(""), *By::Say(M->Feet()), *By::Say(M->EyePos()), M->Speed() / 100, M->IsSeated(), M->Walked / 100);
	}
	if (Cue >= Cues.Num() && Now > (Cues.Num() ? Cues.Last().T : 0) + 1) { bDone = true; UE_LOG(LogByGame, Display, TEXT("BYPLAY done")); FPlatformMisc::RequestExit(false); }
}
