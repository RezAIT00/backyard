#include "ByPlayer.h"
#include "AudioDevice.h"
#include "ByCommon.h"
#include "ByEye.h"
#include "ByWalker.h"
#include "ByDoor.h"
#include "Camera/CameraActor.h"
#include "Camera/CameraComponent.h"
#include "Camera/PlayerCameraManager.h"
#include "ContentStreaming.h"
#include "Engine/Engine.h"
#include "Engine/GameViewportClient.h"
#include "Engine/Texture2D.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Framework/Application/SlateApplication.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "GameFramework/GameUserSettings.h"
#include "GameFramework/PlayerInput.h"
#include "GameFramework/PlayerStart.h"
#include "HAL/IConsoleManager.h"
#include "HAL/PlatformApplicationMisc.h"
#include "ImageUtils.h"
#include "Kismet/GameplayStatics.h"
#include "Misc/CommandLine.h"
#include "Misc/FileHelper.h"
#include "Misc/Paths.h"
#include "PipelineStateCache.h"
#include "SByUI.h"
#include "Scalability.h"
#include "Serialization/JsonSerializer.h"
#include "Serialization/JsonWriter.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundMix.h"
#include "Misc/PackageName.h"
#if WITH_EDITOR
#include "ShaderCompiler.h"
#endif
template<class T> static T* Maybe2(const FString& P) { return FPackageName::DoesPackageExist(P) ? LoadObject<T>(nullptr, *(P + TEXT(".") + FPackageName::GetShortName(P))) : nullptr; }
static void CVar(const TCHAR* N, float V) { if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(N)) C->Set(V, ECVF_SetByGameOverride); }
// ---------- settings
FString FBySettings::File() { return FPaths::ProjectSavedDir() / TEXT("settings.json"); }
bool FBySettings::Exists() { return FPaths::FileExists(File()); }
void FBySettings::Load()
{
	TSharedPtr<FJsonObject> J = Exists() ? By::LoadJson(File()) : nullptr; if (!J) return; auto I = [&](const TCHAR* K, int32& V, int32 Lo, int32 Hi) { V = FMath::Clamp((int32)By::Num(J, K, V), Lo, Hi); }; auto F = [&](const TCHAR* K, float& V, float Lo, float Hi) { V = FMath::Clamp((float)By::Num(J, K, V), Lo, Hi); };
	I(TEXT("quality"), Quality, 0, 3); I(TEXT("render"), Render, 0, 100); I(TEXT("screen"), Screen, 0, 1); I(TEXT("fps"), Fps, 0, 3); I(TEXT("mouse"), Mouse, 0, 2); F(TEXT("view"), View, 60, 100); F(TEXT("look"), Look, .2f, 3); F(TEXT("head"), Head, 0, 1.5f); F(TEXT("volume"), Volume, 0, 1); F(TEXT("ambience"), Ambience, 0, 1); F(TEXT("steps"), Steps, 0, 1); F(TEXT("things"), Things, 0, 1);
	bInvert = By::Flag(J, TEXT("invert"), bInvert); bRunToggle = By::Flag(J, TEXT("runtoggle"), bRunToggle); bCounter = By::Flag(J, TEXT("counter"), bCounter); bBody = By::Flag(J, TEXT("body"), bBody); bSync = By::Flag(J, TEXT("vsync"), bSync);
}
void FBySettings::Save() const
{
	const TSharedRef<FJsonObject> J = MakeShared<FJsonObject>(); auto N = [&](const TCHAR* K, double V) { J->SetNumberField(K, V); }; N(TEXT("quality"), Quality); N(TEXT("render"), Render); N(TEXT("screen"), Screen); N(TEXT("fps"), Fps); N(TEXT("mouse"), Mouse); N(TEXT("view"), View); N(TEXT("look"), Look); N(TEXT("head"), Head); N(TEXT("volume"), Volume); N(TEXT("ambience"), Ambience); N(TEXT("steps"), Steps); N(TEXT("things"), Things);
	J->SetBoolField(TEXT("invert"), bInvert); J->SetBoolField(TEXT("runtoggle"), bRunToggle); J->SetBoolField(TEXT("counter"), bCounter); J->SetBoolField(TEXT("body"), bBody); J->SetBoolField(TEXT("vsync"), bSync); FString S; FJsonSerializer::Serialize(J, TJsonWriterFactory<>::Create(&S)); FFileHelper::SaveStringToFile(S, *File());
}
// ---------- the walk
bool FByLoop::Load(const UWorld* W)
{
	const FString D = By::DataDir() / TEXT("game/"), Own = W ? D / UWorld::RemovePIEPrefix(W->GetMapName()) + TEXT(".json") : FString(); bPiece = !Own.IsEmpty() && FPaths::FileExists(Own); TSharedPtr<FJsonObject> J = By::LoadJson(bPiece ? Own : D / TEXT("loop.json")); if (!J) return false; P.Reset(); S.Reset(); Way.Reset(); Places.Reset(); double L = 0;
	for (const auto& V : J->GetArrayField(TEXT("loop"))) { const FVector Q = By::Pos(V->AsArray()); if (P.Num()) L += FVector::Dist2D(P.Last(), Q) / 100; P.Add(Q); S.Add(L); } Length = L; for (const auto& V : J->GetArrayField(TEXT("way"))) Way.Add(V->AsString());
	for (const auto& V : J->GetArrayField(TEXT("places"))) { const auto O = V->AsObject(); FByPlace X; X.Name = By::Str(O, TEXT("name")); By::Pos(O, TEXT("pos"), X.Pos); X.Yaw = -By::Num(O, TEXT("yaw"), 0); Places.Add(X); }
	const auto& M = J->GetArrayField(TEXT("map")); MapMin = FVector2D(M[0]->AsNumber(), M[1]->AsNumber()); MapMax = FVector2D(M[2]->AsNumber(), M[3]->AsNumber());
	Title = TEXT("Backyard"); About = TEXT("A mile through the garden, the street, the town and the creek"); EdgeLine = TEXT("Nothing more out here. The path is behind you."); J->TryGetStringField(TEXT("title"), Title); J->TryGetStringField(TEXT("about"), About); J->TryGetStringField(TEXT("edgeline"), EdgeLine); Soft = FMath::Max(.5, By::Num(J, TEXT("soft"), 10));
	Worlds.Reset(); const TArray<TSharedPtr<FJsonValue>>* Ws; if (J->TryGetArrayField(TEXT("worlds"), Ws)) for (const auto& V : *Ws) { const auto O = V->AsObject(); FByOther X; X.Name = By::Str(O, TEXT("name")); X.Map = TEXT("/Game/Maps/") + By::Str(O, TEXT("map")); X.bHere = W && FPackageName::GetShortName(X.Map) == UWorld::RemovePIEPrefix(W->GetMapName()); if (X.bHere || FPackageName::DoesPackageExist(X.Map)) Worlds.Add(X); } if (Worlds.Num() < 2) Worlds.Reset();      // a package with only one of them has no choice to offer
	Ons.Reset(); const TArray<TSharedPtr<FJsonValue>>* Os; if (J->TryGetArrayField(TEXT("on"), Os)) for (const auto& V : *Os) { const auto O = V->AsObject(); FByOn X; X.Name = By::Str(O, TEXT("name")); X.Map = TEXT("/Game/Maps/") + By::Str(O, TEXT("map")); FVector A; By::Pos(O, TEXT("at"), A); A = By::ToFilm(A); X.At = FVector2D(A.X, A.Y); X.R = By::Num(O, TEXT("r"), 8); By::Pos(O, TEXT("to"), X.To); X.Yaw = -By::Num(O, TEXT("yaw"), 0); if (FPackageName::DoesPackageExist(X.Map)) Ons.Add(X); }
	Edge.Reset(); const TArray<TSharedPtr<FJsonValue>>* E; if (J->TryGetArrayField(TEXT("edge"), E)) for (const auto& V : *E) { const auto& A = V->AsArray(); Edge.Emplace(A[0]->AsNumber(), A[1]->AsNumber()); } if (Edge.Num() < 3) Edge = {FVector2D(MapMin.X + 6, MapMin.Y + 6), FVector2D(MapMax.X - 6, MapMin.Y + 6), FVector2D(MapMax.X - 6, MapMax.Y - 6), FVector2D(MapMin.X + 6, MapMax.Y - 6)};
	return P.Num() > 1;
}
/** the land goes on for a kilometre, the walk does not: before the edge the way out gets slower until it stops. True = the player pushes against it */
bool FByLoop::Hold(const FVector& Feet, FVector& V) const
{
	const FVector F = By::ToFilm(Feet); const FVector2D Q(F.X, F.Y); bool bAt = false;
	for (int32 i = 0; i < Edge.Num(); ++i)
	{
		const FVector2D A = Edge[i], B = Edge[(i + 1) % Edge.Num()], T = (B - A).GetSafeNormal(), N(T.Y, -T.X); const double L = FVector2D::DotProduct(Q - A, T), Out = FVector2D::DotProduct(Q - A, N); if (Out < -Soft || L < -.5 || L > (B - A).Size() + .5 || Out > 4) continue;
		const FVector Nw(N.X, -N.Y, 0); const double Go = FVector::DotProduct(V, Nw); if (Go > 0) { V -= Nw * Go * FMath::Clamp(1 + Out / Soft, 0., 1.); bAt |= Out > -.2 * Soft; }
	}
	// outside a corner none of the lines above holds: people jumped out there (HOUSE, 25 Dec, 6 of 6 tries). Who is outside gets no further away from the nearest point of the line, back in goes always
	bool bIn = false; for (int32 i = 0, j = Edge.Num() - 1; i < Edge.Num(); j = i++) if ((Edge[i].Y > Q.Y) != (Edge[j].Y > Q.Y) && Q.X < (Edge[j].X - Edge[i].X) * (Q.Y - Edge[i].Y) / (Edge[j].Y - Edge[i].Y) + Edge[i].X) bIn = !bIn;
	if (!bIn && Edge.Num() > 2)
	{
		FVector2D H = Edge[0]; double Bd = 1e18; for (int32 i = 0; i < Edge.Num(); ++i) { const FVector2D A = Edge[i], D = Edge[(i + 1) % Edge.Num()] - A, X = A + D * FMath::Clamp(FVector2D::DotProduct(Q - A, D) / FMath::Max(1e-9, D.SizeSquared()), 0., 1.); const double E2 = FVector2D::DistSquared(X, Q); if (E2 < Bd) { Bd = E2; H = X; } }
		const FVector2D N = (Q - H).GetSafeNormal(); const FVector Nw(N.X, -N.Y, 0); const double Go = FVector::DotProduct(V, Nw); if (Go > 0) { V -= Nw * Go; bAt = true; }
	}
	return bAt;
}
int32 FByLoop::Near(const FVector& At, int32 From, int32 To) const { int32 B = -1; double D = 1e18; for (int32 i = FMath::Max(0, From); i < (To < 0 ? P.Num() : FMath::Min(To, P.Num())); ++i) { const double X = FVector::DistSquared2D(P[i], At); if (X < D) { D = X; B = i; } } return B; }
FVector FByLoop::At(double Dist, int32* Index) const { int32 i = Algo::LowerBound(S, Dist); i = FMath::Clamp(i, 1, P.Num() - 1); if (Index) *Index = i; const double K = FMath::Clamp((Dist - S[i - 1]) / FMath::Max(1e-6, S[i] - S[i - 1]), 0., 1.); return FMath::Lerp(P[i - 1], P[i], K); }
AByGameMode::AByGameMode() { DefaultPawnClass = AByWalker::StaticClass(); PlayerControllerClass = AByPlayer::StaticClass(); HUDClass = nullptr; bStartPlayersAsSpectators = false; }
// ---------- the player
static bool GArrive = false; static double GWalked = 0; static TOptional<FByPlace> GTo;      // how one arrives on the next map
AByPlayer::AByPlayer() { bShowMouseCursor = false; PrimaryActorTick.bTickEvenWhenPaused = true; bShouldPerformFullTickWhenPaused = true; }
AByWalker* AByPlayer::Me() const { return Cast<AByWalker>(GetPawn()); }
UByWorld* AByPlayer::World() const { return GetWorld()->GetSubsystem<UByWorld>(); }
double AByPlayer::Mile() const { const AByWalker* M = Me(); return M ? (M->Walked - CountBase) / 160934.4 : 0; }
void AByPlayer::UiSound(const TCHAR* N) { int32 L = -1; if (USoundBase* S = By::PickSound(FString(TEXT("/Game/SOUND/UI/")) + N, L)) UGameplayStatics::PlaySound2D(this, S, .5f); }
bool AByPlayer::Ground(const FVector& N, FVector& Out, float Up, float Down) const
{
	FHitResult H; FCollisionQueryParams Q(TEXT("ByGround"), true, GetPawn()); if (!GetWorld()->LineTraceSingleByChannel(H, N + FVector(0, 0, Up), N - FVector(0, 0, Down), ECC_Pawn, Q) || H.ImpactNormal.Z < .6f) return false; Out = H.ImpactPoint; return true;
}
bool AByPlayer::FindStart(FVector& F, float& Yaw) const
{
	FString S; if (FParse::Value(FCommandLine::Get(), TEXT("ByStart="), S, false)) { TArray<FString> A; S.ParseIntoArray(A, TEXT(",")); if (A.Num() >= 2) { FVector P = By::Pos(FCString::Atod(*A[0]), FCString::Atod(*A[1]), A.Num() > 3 ? FCString::Atod(*A[3]) : 0); Yaw = A.Num() > 2 ? -FCString::Atof(*A[2]) : -90; if (A.Num() > 3 ? Ground(P, F, 120, 300) : Ground(P, F, 250, 3000)) return true; } }
	for (TActorIterator<APlayerStart> It(GetWorld()); It; ++It) { Yaw = It->GetActorRotation().Yaw; if (Ground(It->GetActorLocation(), F, 50, 400)) return true; }
	for (int32 i = 0; i < Loop.P.Num(); i += 10) { const FVector D = Loop.P[FMath::Min(i + 2, Loop.P.Num() - 1)] - Loop.P[i]; Yaw = D.Rotation().Yaw; if (Ground(Loop.P[i], F, 200, 300)) return true; }      // a test map without the house: the first bit of the walk that has ground
	return false;
}
/** a place near this one where a person really fits: floor at about this height, room for the body, no wall in between, not in the way of a door. "Back to the path" used to put one half into the closed back door, 26 cm above the floor */
bool AByPlayer::Stand(const FVector& N, FVector& Out) const
{
	const AByWalker* M = Me(); if (!M) return false; FCollisionQueryParams Q(TEXT("ByStand"), false, M), Q2(TEXT("ByStand2"), true, M); const UByWorld* B = World();
	for (const float R : {0.f, 25.f, 50.f, 80.f, 115.f, 150.f}) for (int32 a = 0; a < (R > 0 ? 12 : 1); ++a)
	{
		const FVector X = N + FRotator(0, a * 30, 0).Vector() * R; FVector G; FHitResult H; if (!Ground(X, G, 60, 80) || FMath::Abs(G.Z - N.Z) > 50) continue; if (R > 0 && GetWorld()->LineTraceSingleByChannel(H, N + FVector(0, 0, 110), G + FVector(0, 0, 110), ECC_Pawn, Q2)) continue;
		if (GetWorld()->OverlapBlockingTestByChannel(G + FVector(0, 0, 96), FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(32, 86), Q)) continue; bool bDoor = false; if (B) for (const AByDoor* D : B->Doors) bDoor |= D && D->bWalkThrough && FMath::Abs(D->Middle().Z - G.Z - 100) < 120 && FVector::Dist2D(D->Middle(), G) < 95; if (bDoor) continue;
		Out = G; return true;
	}
	return false;
}
/** back to the nearest point of the walk where one can stand */
void AByPlayer::ToPath()
{
	const AByWalker* M = Me(); if (!M || !Loop.P.Num()) return; const int32 C = Loop.Near(M->Feet()); int32 i = C; FVector G; bool bOk = false;
	for (int32 k = 0; k < 40 && !bOk; ++k) for (const int32 j : {C + k, C - k}) if (Loop.P.IsValidIndex(j) && Stand(Loop.P[j], G)) { i = j; bOk = true; break; }
	FByPlace P; P.Name = TEXT("the path"); P.Pos = bOk ? G : Loop.P[i]; P.Yaw = (Loop.P[FMath::Min(i + 4, Loop.P.Num() - 1)] - Loop.P[i]).Rotation().Yaw; GoTo(P);
}
void AByPlayer::BeginPlay()
{
	Super::BeginPlay(); if (!Loop.Load(GetWorld())) UE_LOG(LogByGame, Warning, TEXT("BYPLAY no world/game/loop.json")); if (PlayerCameraManager) { PlayerCameraManager->ViewPitchMin = -84; PlayerCameraManager->ViewPitchMax = 84; }
	if (IConsoleVariable* C = IConsoleManager::Get().FindConsoleVariable(TEXT("r.SetNearClipPlane"))) C->Set(4.f, ECVF_SetByCode);
	AByWalker* M = Me(); FVector F; float Yaw = 0; if (M) { if (FindStart(F, Yaw)) M->PlaceAt(F, Yaw); else { UE_LOG(LogByGame, Warning, TEXT("BYPLAY no ground anywhere on this map: floating")); M->bGravityOff = true; M->PlaceAt(FVector(0, 200, 0), -90); } SafeAt = M->Feet(); SafeYaw = Yaw; }
	GAreScreenMessagesEnabled = false;      // the engine's red notes to developers
	Quiet = By::Automated(); if (Quiet)
	{	// the robot of a finished game always walks at Best, whatever the last player chose there (25 Dec: it measured at Light after a test of the settings page). In the editor it keeps what is set, unless no picture size is set at all
		Scalability::FQualityLevels Q = Scalability::GetQualityLevels(); if (!WITH_EDITOR || Q.ResolutionQuality <= 0) { Q.SetFromSingleQualityLevel(Set.Quality); Scalability::SetQualityLevels(Q, true); } bBot = true; bStarted = true; return;
	}
	Set.Load(); if (FString Png = By::DataDir() / TEXT("game/map.png"); !Loop.bPiece && FPaths::FileExists(Png)) MapTex = FImageUtils::ImportFileAsTexture2D(Png); Apply(true);
	Ui = SNew(SByUI, this); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->AddViewportWidgetContent(Ui.ToSharedRef(), 10);
	if (FVector G; M && GArrive && GTo.IsSet() && (Stand(GTo->Pos, G) || Ground(GTo->Pos, G, 200, 400))) { M->PlaceAt(G, GTo->Yaw); SafeAt = M->Feet(); SafeYaw = GTo->Yaw; }      // came on foot from the other place
	else if (M && World())
	{	// the first place of the list is where one begins. The house: in the armchair. The seats of the whole world are in the list, also of what is not in this map (25 Dec: in the store one stood where the armchair would be)
		const FVector First = Loop.Places.Num() ? Loop.Places[0].Pos : M->Feet(); bool bSat = false;
		for (const FByThing& T : World()->Things) if (T.Type == TEXT("sit") && T.Id.EndsWith(TEXT("_armchair")) && (!Loop.bPiece || FVector::Dist2D(T.Seat.Eye, First) < 300)) { M->SitDown(T.Seat, true); bSat = true; break; }
		if (FVector Gr = First; !bSat && Loop.bPiece && Loop.Places.Num() && (Stand(First, Gr) || Ground(First, Gr, 200, 400))) { M->PlaceAt(Gr, Loop.Places[0].Yaw); SafeAt = M->Feet(); SafeYaw = Loop.Places[0].Yaw; }
	}
	LoadStart = FPlatformTime::Seconds(); Page = EByPage::Loading; PageT = 0; MouseMode(false); SetIgnoreMoveInput(false); Limits(true); By::SoftBegin(); static bool bAsked = false; if (!bAsked) { bAsked = true; Full(); }
}
/** no room on the graphics card: a calm black page instead of the first picture, nothing of the world is drawn until there is room or somebody starts anyway */
bool AByPlayer::Full()
{
	const bool bFull = !By::Room(CardFree, CardNeed); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = bFull; if (!bFull) return false;
	UE_LOG(LogByGame, Display, TEXT("BYLOAD only %.0f MB free on the graphics card, wants %.0f"), CardFree, CardNeed); Limits(false); Open(EByPage::Full); return true;
}
void AByPlayer::EndPlay(const EEndPlayReason::Type R) { By::SoftEnd(); ByWatchMouse(false); if (Ui && GEngine && GEngine->GameViewport) GEngine->GameViewport->RemoveViewportWidgetContent(Ui.ToSharedRef()); Ui.Reset(); Super::EndPlay(R); }
/** pictures a second as chosen in the settings. Behind the black loading page as many as the card can: at 60 a second the 88 looks along the walk alone took 9 s */
void AByPlayer::Limits(bool bLoading)
{
	static const float Lim[] = {60, 120, 30, 0}; CVar(TEXT("t.MaxFPS"), bLoading ? 0 : Lim[Set.Fps]); CVar(TEXT("r.VSync"), Set.bSync && !bLoading ? 1 : 0);
}
/** 'Automatic' sharpness: a screen with more dots than 2560 x 1440 gets as many drawn as that one has (4K 67 %, 5120 x 1440 71 %) and the rest calculated. The card needs 11 ms for these, 16.6 for all of 4K. Up to 1440p everything as it is */
float AByPlayer::Share() const
{
	FVector2D V(0, 0); if (GEngine && GEngine->GameViewport) GEngine->GameViewport->GetViewportSize(V); const double Px = V.X * V.Y, Full = 2560. * 1440; return Px < 1 ? ShareNow : Px > Full * 1.02 ? (float)FMath::Sqrt(Full / Px) : 1.f;
}
/** no sound while the curtain is closed for loading: the ears are where the camera is, and that one looks along the whole walk in 5 s (26 Dec, SOUND: cars rushing by, cut-off wings at nearly full volume). Opens with the curtain within a second. HushTill is a time and not a switch, so a journey that never begins can not leave the game silent */
void AByPlayer::Hear(float Dt)
{
	const float Goal = Page == EByPage::Loading || FPlatformTime::Seconds() < HushTill ? 0 : 1; if (Ears == Goal) return; Ears = FMath::FInterpConstantTo(Ears, Goal, Dt, Goal > 0 ? 1.f : 3.2f);
	if (FAudioDevice* A = GetWorld()->GetAudioDeviceRaw()) A->SetTransientPrimaryVolume(Set.Volume * Ears * Ears);
}
void AByPlayer::Apply(bool bScreen)
{
	if (AByWalker* M = Me()) { M->HeadAmount = Set.Head; M->bShowBody = Set.bBody; }
	Scalability::FQualityLevels Q = Scalability::GetQualityLevels(); Q.SetFromSingleQualityLevel(Set.Quality); ShareNow = Set.Render > 0 ? 1 : Share(); if (Set.Render > 0) Q.ResolutionQuality = Set.Render; else Q.ResolutionQuality *= ShareNow; Scalability::SetQualityLevels(Q, true); UE_LOG(LogByGame, Display, TEXT("BYSET quality %d, %.0f %% of the screen"), Set.Quality, Scalability::GetQualityLevels().ResolutionQuality);
	Limits(false);
	if (bScreen && !FApp::IsUnattended()) if (UGameUserSettings* U = GEngine->GetGameUserSettings()) { FDisplayMetrics D; FDisplayMetrics::RebuildDisplayMetrics(D); const FIntPoint R(D.PrimaryDisplayWidth, D.PrimaryDisplayHeight); U->SetFullscreenMode(Set.Screen ? EWindowMode::Windowed : EWindowMode::WindowedFullscreen); U->SetScreenResolution(Set.Screen ? FIntPoint(R.X * 3 / 4, R.Y * 3 / 4) : R); U->ApplyResolutionSettings(false); }
	if (FAudioDevice* A = GetWorld()->GetAudioDeviceRaw())
	{
		A->SetTransientPrimaryVolume(Set.Volume * Ears * Ears); static TWeakObjectPtr<USoundMix> Mix; if (!Mix.IsValid()) { Mix = Maybe2<USoundMix>(TEXT("/Game/SOUND/Mix/Mix_Settings")); if (Mix.IsValid()) { Mix->AddToRoot(); UGameplayStatics::PushSoundMixModifier(this, Mix.Get()); } }
		if (Mix.IsValid()) { const TPair<const TCHAR*, float> C[] = {{TEXT("SC_Ambience"), Set.Ambience}, {TEXT("SC_Steps"), Set.Steps}, {TEXT("SC_Things"), Set.Things}}; for (const auto& X : C) if (USoundClass* K = Maybe2<USoundClass>(FString(TEXT("/Game/SOUND/Mix/")) + X.Key)) UGameplayStatics::SetSoundMixClassOverride(this, Mix.Get(), K, X.Value, 1, .2f, true); }
	}
}
// ---------- pointer
void AByPlayer::MouseMode(bool bGame)
{
	if (Quiet || !GEngine->GameViewport) return; bMouseGame = bGame; if (bGame && Set.Mouse == 0) bFree = ByRemoteSession() || ByMouseIsRemote(); else if (bGame) bFree = Set.Mouse == 2; Free.Reset(); SmoothLook = FVector2D::ZeroVector;
	if (!bGame) { FInputModeGameAndUI M; M.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); M.SetHideCursorDuringCapture(false); GEngine->GameViewport->SetMouseCaptureMode(EMouseCaptureMode::NoCapture); SetInputMode(M); GEngine->GameViewport->SetMouseCaptureMode(EMouseCaptureMode::NoCapture); bShowMouseCursor = true; ByWatchMouse(false); }
	else if (bFree) { FInputModeGameAndUI M; M.SetLockMouseToViewportBehavior(EMouseLockMode::DoNotLock); M.SetHideCursorDuringCapture(false); SetInputMode(M); GEngine->GameViewport->SetMouseCaptureMode(EMouseCaptureMode::NoCapture); GEngine->GameViewport->SetHideCursorDuringCapture(false); bShowMouseCursor = false; }
	else { SetInputMode(FInputModeGameOnly()); GEngine->GameViewport->SetMouseCaptureMode(EMouseCaptureMode::CapturePermanently_IncludingInitialMouseDown); bShowMouseCursor = false; ByWatchMouse(true); }
	if (FSlateApplication::IsInitialized()) FSlateApplication::Get().SetAllUserFocusToGameViewport();
	UE_LOG(LogByGame, Display, TEXT("BYMOUSE %s%s"), !bGame ? TEXT("menu") : bFree ? TEXT("free pointer") : TEXT("held"), ByRemoteSession() ? TEXT(", remote desktop session") : TEXT(""));
}
float AByPlayer::Pad(const FKey& K) const { return PlayerInput ? PlayerInput->GetRawKeyValue(K) : 0; }
FString AByPlayer::KeyName(const TCHAR* W) const
{
	const FString K(W); if (K == TEXT("use")) return bPad ? TEXT("A") : TEXT("E"); return bPad ? TEXT("Left stick walks, right stick looks, right trigger runs, A opens doors") : bFree ? TEXT("W A S D walk     mouse or arrow keys look     Shift runs     E opens doors     Esc menu") : TEXT("W A S D walk     mouse looks     Shift runs     E opens doors     Esc menu");
}
void AByPlayer::LookAround(float Dt)
{
	AByWalker* M = Me(); if (!M || !PlayerInput) return; FVector2D Deg(0, 0);
	if (bFree && FSlateApplication::IsInitialized() && Ui)
	{
		if (FSlateApplication::Get().IsActive()) { const FGeometry& G = Ui->GetCachedGeometry(); const FVector2D P = FVector2D(FSlateApplication::Get().GetCursorPos()) - FVector2D(G.GetAbsolutePosition()), Sz = FVector2D(G.GetAbsoluteSize()); bool bSetTo; FVector2D To, Edge; const FVector2D D = Free.Free(P, Sz, Dt, bSetTo, To, Edge); Deg += FVector2D(D.X, -D.Y) * .085 * (1920 / FMath::Max(800., Sz.X)); Deg += FVector2D(Edge.X * 95, -Edge.Y * 55) * Dt; if (bSetTo) FSlateApplication::Get().SetCursorPos(To + FVector2D(G.GetAbsolutePosition())); } else Free.Reset();
	}
	else if (!bFree) Deg += FVector2D(PlayerInput->GetRawKeyValue(EKeys::MouseX), PlayerInput->GetRawKeyValue(EKeys::MouseY)) * .055;
	const FVector2D Arrow((IsInputKeyDown(EKeys::Right) ? 1 : 0) - (IsInputKeyDown(EKeys::Left) ? 1 : 0), (IsInputKeyDown(EKeys::Up) ? 1 : 0) - (IsInputKeyDown(EKeys::Down) ? 1 : 0)); ArrowT = Arrow.IsZero() ? 0 : FMath::Min(1.f, ArrowT + Dt / .3f); Deg += Arrow * FVector2D(105, 62) * (.25f + .75f * By::Ease(ArrowT)) * Dt;
	FVector2D St(Pad(EKeys::Gamepad_RightX), Pad(EKeys::Gamepad_RightY)); const float Sl = St.Size(); if (Sl > .14f) { bPad = true; St *= FMath::Pow((FMath::Min(Sl, 1.f) - .14f) / .86f, 1.7f) / Sl; StickT = FMath::Min(1.f, StickT + Dt / .45f); Deg += St * FVector2D(150, 95) * (.6f + .4f * StickT) * Dt; } else StickT = 0;
	Deg *= Set.Look; if (Set.bInvert) Deg.Y = -Deg.Y; SmoothLook += Deg; const FVector2D Now2 = SmoothLook * By::Lag(Dt, .020f); SmoothLook -= Now2;
	if (World() && World()->Holding()) { World()->TurnHeld(Now2.X * 3, Now2.Y * 3); return; }
	FRotator R = GetControlRotation().GetNormalized(); R.Yaw += Now2.X; R.Pitch = FMath::Clamp(R.Pitch + Now2.Y, -82., 82.); if (M->IsSeated()) { const float Off = FMath::Clamp(FMath::FindDeltaAngleDegrees((double)M->Seat.Yaw, R.Yaw), -115., 115.); R.Yaw = M->Seat.Yaw + Off; } R.Roll = 0; SetControlRotation(R);
}
// ---------- one frame
void AByPlayer::PlayerTick(float Dt)
{
	Super::PlayerTick(Dt); const float Real = FMath::Min(.1f, (float)FApp::GetDeltaTime()); PageT += Real;
	if (const float S = Share(); Set.Render == 0 && (!Quiet || !WITH_EDITOR) && !FMath::IsNearlyEqual(S, ShareNow, .004f)) { Scalability::FQualityLevels Q = Scalability::GetQualityLevels(); Q.ResolutionQuality *= S / ShareNow; ShareNow = S; Scalability::SetQualityLevels(Q); UE_LOG(LogByGame, Display, TEXT("BYSET the screen has another size, %.0f %% of it"), Q.ResolutionQuality); }      // the window gets its size after the first Apply
	if (Quiet) return; Hear(Real); By::Textures(Page == EByPage::Loading || Fade >= 1);
	if (AByWalker* M = Me()) { const FVector2D V = GEngine->GameViewport ? [&] { FVector2D S; GEngine->GameViewport->GetViewportSize(S); return S; }() : FVector2D(16, 9); const float As = V.Y > 1 ? V.X / V.Y : 1.778f, Tv = FMath::Tan(FMath::DegreesToRadians(Set.View / 2)) * 9 / 16; M->Fov = As > 1.78f ? 2 * FMath::RadiansToDegrees(FMath::Atan(Tv * As)) : Set.View; }
	for (const FKey& K : {EKeys::W, EKeys::A, EKeys::S, EKeys::D, EKeys::E, EKeys::Up, EKeys::Down, EKeys::Enter, EKeys::Escape, EKeys::LeftMouseButton}) if (WasInputKeyJustPressed(K)) bPad = false; for (const FKey& K : {EKeys::Gamepad_FaceButton_Bottom, EKeys::Gamepad_FaceButton_Right, EKeys::Gamepad_DPad_Up, EKeys::Gamepad_DPad_Down, EKeys::Gamepad_Special_Right}) if (WasInputKeyJustPressed(K)) bPad = true;
	if (Fade != FadeGoal || AtBlack) { Fade = FMath::FInterpConstantTo(Fade, FadeGoal, Real, FadeGoal > Fade ? 3.2f : 1.4f); if (Fade >= 1 && AtBlack) { TFunction<void()> F = MoveTemp(AtBlack); AtBlack = nullptr; F(); FadeGoal = Hold > 0 ? 1 : 0; } }
	if (Hold > 0 && !AtBlack) { Hold -= Real; if (Hold <= 0 || (Hold < 4.5f && By::Blurry() < 3)) { Hold = 0; FadeGoal = 0; } }      // the new place is sharp before the curtain opens
	if (Page == EByPage::Loading) { Loading(Real); return; } if (Page != EByPage::None) { Menu(Real); return; }
	if (WasInputKeyJustPressed(EKeys::Escape) || WasInputKeyJustPressed(EKeys::P) || WasInputKeyJustPressed(EKeys::Gamepad_Special_Right)) { if (World() && World()->Holding()) World()->PutBack(); else Open(EByPage::Pause); return; }
	if (WasInputKeyJustPressed(EKeys::M) || WasInputKeyJustPressed(EKeys::Tab) || WasInputKeyJustPressed(EKeys::Gamepad_Special_Left)) { Back = EByPage::None; Open(EByPage::Map); return; }
	if (FPlatformTime::Seconds() > NextMouseCheck) { NextMouseCheck = FPlatformTime::Seconds() + 1; if (Set.Mouse == 0 && (ByRemoteSession() || ByMouseIsRemote()) != bFree && !(bFree && !ByRemoteSession())) MouseMode(true); }                  // someone connected from afar, or came back to the desk
	LookAround(Dt); Walk(Dt); Watch(Dt);
}
void AByPlayer::Walk(float Dt)
{
	AByWalker* M = Me(); UByWorld* W = World(); if (!M || !W) return; auto D = [&](const FKey& K) { return IsInputKeyDown(K) ? 1.f : 0.f; };
	FVector2D In(D(EKeys::D) - D(EKeys::A), D(EKeys::W) - D(EKeys::S)); const FVector2D L(Pad(EKeys::Gamepad_LeftX), Pad(EKeys::Gamepad_LeftY)); if (In.Size() > 1) In.Normalize(); if (L.Size() > .18f) { bPad = true; In = L.GetSafeNormal() * FMath::Min(1., (L.Size() - .18) / .74); }
	const bool bRunKey = IsInputKeyDown(EKeys::LeftShift) || IsInputKeyDown(EKeys::RightShift) || Pad(EKeys::Gamepad_RightTriggerAxis) > .3f; if (Set.bRunToggle) { if (WasInputKeyJustPressed(EKeys::LeftShift) || WasInputKeyJustPressed(EKeys::RightShift)) bRunOn = !bRunOn; } else bRunOn = false; if (WasInputKeyJustPressed(EKeys::Gamepad_LeftThumbstick)) bRunOn = !bRunOn; if (In.IsNearlyZero()) bRunOn = false;
	if (WasInputKeyJustPressed(EKeys::C) || WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Right)) bCrouchOn = !bCrouchOn; const bool bCrouch = bCrouchOn || IsInputKeyDown(EKeys::LeftControl); if (WasInputKeyJustPressed(EKeys::SpaceBar) || WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Top)) { if (bCrouchOn) bCrouchOn = false; else M->Hop(); }
	const bool bUse = WasInputKeyJustPressed(EKeys::E) || WasInputKeyJustPressed(EKeys::F) || WasInputKeyJustPressed(EKeys::LeftMouseButton) || WasInputKeyJustPressed(EKeys::Gamepad_FaceButton_Bottom);
	if (W->Holding()) { In = FVector2D::ZeroVector; if (bUse) W->PutBack(); Now = FByPick(); }
	else if (M->IsSeated()) { Now = FByPick(); if ((bUse || In.Size() > .5f || WasInputKeyJustPressed(EKeys::SpaceBar)) && !M->SeatBusy()) { M->StandUp(); W->PlayAt(TEXT("/Game/SOUND/Things/S_standup"), M->EyePos() - FVector(0, 0, 60)); } In = FVector2D::ZeroVector; }
	else { Now = M->SeatBusy() ? FByPick() : W->Pick(M->EyePos(), M->EyeRot().Vector(), M); if (bUse && Now) W->Use(Now, M); }
	if (Now) PromptText = Now.Prompt; PromptT = FMath::FInterpConstantTo(PromptT, Now ? 1.f : 0.f, Dt, 7);
	const FRotationMatrix R(FRotator(0, GetControlRotation().Yaw, 0)); FVector V = R.GetScaledAxis(EAxis::X) * In.Y + R.GetScaledAxis(EAxis::Y) * In.X;
	const bool bAt = Loop.Hold(M->Feet(), V); static float AtEdge = 0; static const UWorld* AtIn = nullptr; if (AtIn != GetWorld()) { AtIn = GetWorld(); AtEdge = 0; } AtEdge = bAt ? 1.5f : FMath::Max(0.f, AtEdge - Dt); const FByOn* On = nullptr; if (AtEdge > 0 && !Now && !W->Holding() && !AtBlack) { const FVector A = By::ToFilm(M->Feet()); for (const FByOn& X : Loop.Ons) if (FVector2D::Distance(FVector2D(A.X, A.Y), X.At) < X.R) On = &X; }
	if (On) { PromptText = On->Name; PromptT = FMath::FInterpConstantTo(PromptT, 1.f, Dt, 14); if (bUse) { FByOther T; T.Name = On->Name; T.Map = On->Map; AtEdge = 0; Travel(T, On); return; } }
	else if (bAt && W->LineTime <= 0) { W->Line = Loop.EdgeLine; W->LineTime = 4; }
	M->Drive(FVector2D(V.X, V.Y), bRunKey || bRunOn, bCrouch, Dt);
}
void AByPlayer::Respawn(const TCHAR* Why)
{
	AByWalker* M = Me(); if (!M || AtBlack) return; UE_LOG(LogByGame, Display, TEXT("BYPLAY back to the path (%s) from %s"), Why, *By::Say(M->GetActorLocation())); FadeGoal = 1;
	AtBlack = [this] { AByWalker* W = Me(); if (!W) return; FVector F = SafeAt; float Y = SafeYaw; for (int32 i = Safe.Num() - 1; i >= 0; --i) if (FVector::Dist2D(Safe[i].Key, W->GetActorLocation()) > 150) { F = Safe[i].Key; Y = Safe[i].Value; break; } FVector G; if (Ground(F, G, 120, 300)) F = G; W->PlaceAt(F, Y); FallT = 0; if (UByEye* E = GetWorld()->GetSubsystem<UByEye>()) E->Settle(); };
}
void AByPlayer::Watch(float Dt)
{
	AByWalker* M = Me(); if (!M) return; const FVector F = M->Feet(); const bool bGround = M->GetCharacterMovement()->IsMovingOnGround(); FallT = M->GetCharacterMovement()->IsFalling() ? FallT + Dt : 0; HintT = FMath::Max(0.f, HintT - Dt); CountT = FMath::Max(0.f, CountT - Dt);
	if (FallT > 2.2f || F.Z < -2600) Respawn(TEXT("fell")); static float HoldR = 0; HoldR = IsInputKeyDown(EKeys::R) || IsInputKeyDown(EKeys::Gamepad_LeftShoulder) ? HoldR + Dt : 0;
	if (HoldR > .8f && !AtBlack && Loop.P.Num()) { HoldR = -2; ToPath(); }
	SafeT += Dt; if (SafeT > 1 && bGround && !M->IsSeated()) { SafeT = 0; FHitResult H; FCollisionQueryParams Q(TEXT("BySafe"), true, M); bool bFlat = true; for (int32 k = 0; k < 4 && bFlat; ++k) { const FVector O(FMath::Cos(k * PI / 2) * 45, FMath::Sin(k * PI / 2) * 45, 0); bFlat = GetWorld()->LineTraceSingleByChannel(H, F + O + FVector(0, 0, 40), F + O - FVector(0, 0, 45), ECC_Pawn, Q); } if (bFlat && (!Safe.Num() || FVector::Dist2D(Safe.Last().Key, F) > 120)) { Safe.Emplace(F, GetControlRotation().Yaw); if (Safe.Num() > 24) Safe.RemoveAt(0); } }
	const FVector Fm = By::ToFilm(F); if (!Trail.Num() || FVector2D::Distance(Trail.Last(), FVector2D(Fm.X, Fm.Y)) > 3) { Trail.Add(FVector2D(Fm.X, Fm.Y)); if (Trail.Num() > 4000) Trail.RemoveAt(0, 1000); if (Loop.P.Num()) { // the name comes from the nearest place of the walk on the same side of the walls: beside the house it is not "Living room"
		const UByWorld* B = World(); if (B && WayIn.Num() != Loop.P.Num()) { WayIn.Reset(); for (const FVector& X : Loop.P) WayIn.Add(B->IsIndoor(X + FVector(0, 0, 100))); } const bool bIn = B && B->IsIndoor(F + FVector(0, 0, 100)); int32 i = -1; double Nr = 1e18; for (int32 k = 0; k < Loop.P.Num(); ++k) { const double D = FVector::DistSquared2D(Loop.P[k], F); if (D < Nr && (!WayIn.IsValidIndex(k) || WayIn[k] == bIn)) { Nr = D; i = k; } }
		const FString N = Nr < FMath::Square(3000.) && Loop.Way.IsValidIndex(i) ? Loop.Way[i] : FString(); if (N != PlaceName && !N.IsEmpty() && bStarted) CountT = FMath::Max(CountT, 5.f); PlaceName = N; } }
	const int32 T = FMath::FloorToInt(Mile() * 10 + 1e-4); if (T != LastTenth) { LastTenth = T; if (T > 0) CountT = T == 10 ? 10 : 6; }
}
void AByPlayer::GoTo(const FByPlace& P)
{
	FadeGoal = 1; AtBlack = [this, P] { AByWalker* W = Me(); if (!W) return; if (W->IsSeated()) W->StandUp(); FVector G = P.Pos; if (!Stand(P.Pos, G) && !Ground(P.Pos, G, 200, 400)) UE_LOG(LogByGame, Warning, TEXT("BYPLAY no ground at %s"), *P.Name); W->PlaceAt(G, P.Yaw); if (UByEye* E = GetWorld()->GetSubsystem<UByEye>()) E->Settle(); Hold = 5; CountT = 5; };
}
// ---------- from one place of the game to another: another map, the same loading as at the start, and no menu at the end of it
void AByPlayer::Travel(const FByOther& To, const FByOn* On)
{
	if (AtBlack) return; if (const AByWalker* M = Me(); M && bStarted) GWalked += M->Walked - CountBase; UE_LOG(LogByGame, Display, TEXT("BYPLAY goes to %s"), *To.Map); if (Page != EByPage::None) Open(EByPage::None);
	GTo = On ? TOptional<FByPlace>(FByPlace{On->Name, On->To, On->Yaw}) : TOptional<FByPlace>();
	HushTill = FPlatformTime::Seconds() + 3; FadeGoal = 1; AtBlack = [this, Map = To.Map] { Set.Save(); GArrive = true; UGameplayStatics::OpenLevel(this, FName(*Map)); };
}
// ---------- loading: shaders and textures are made ready behind a black picture
/** look around the whole walk once before it starts, so nothing is seen for the very first time while walking and every texture of the way is there. At the end once around the player: what no camera has seen throws no shadow. The robot does the same, so it measures what a person gets. True = done */
bool AByPlayer::Fly(const FByLoop& L, double A, double B)
{
	// 40 looks on 201 m left gaps: 96 and 160 MB of textures came in within one picture at 13 and 22 m, 40 and 69 ms (CSV profile of 25 Dec, 19:15). With all textures in full 40 are enough (25 Dec 22:28: same walks, HOME 1 and STORE 0 pictures over 50 ms, 6 s less to wait at every start and change). -ByWarm=N for tests
	static const int32 Asked = [] { int32 N = 0; FParse::Value(FCommandLine::Get(), TEXT("ByWarm="), N); return N; }(), Frames = 5; const int32 Way = FMath::Clamp(Asked ? Asked : By::FullTextures() ? 40 : 80, 8, 400), Views = Way + 8; const double Clock = FPlatformTime::Seconds();
	if (L.P.Num() < 2 || WarmI >= Views) { if (WarmCam) { SetViewTarget(GetPawn()); if (UByEye* E = GetWorld()->GetSubsystem<UByEye>()) E->Settle(); WarmCam->Destroy(); WarmCam = nullptr; UE_LOG(LogByGame, Display, TEXT("BYLOAD looked along the walk, %.1f s"), Clock - WarmStart); } WarmPart = 1; return true; }
	if (!WarmCam) { WarmStart = Clock; WarmI = WarmN = 0; WarmCam = GetWorld()->SpawnActor<ACameraActor>(); WarmCam->GetCameraComponent()->bConstrainAspectRatio = false; WarmCam->GetCameraComponent()->SetFieldOfView(78); SetViewTarget(WarmCam); }
	if (WarmN == 0)
	{
		WarmAt = Clock; const int32 k = WarmI; const double S = A + (B - A) * k / Way; const FVector P = L.At(S), Q = L.At(FMath::Min(S + 8, L.Length));
		if (k < Way) WarmCam->SetActorLocationAndRotation(P + FVector(0, 0, 168), (Q - P).Rotation() + FRotator(0, k % 3 == 1 ? 70 : k % 3 == 2 ? -70 : 0, 0)); else if (const AByWalker* M = Me()) WarmCam->SetActorLocationAndRotation(M->EyePos(), FRotator(-4, (k - Way) * 45, 0));
	}
	if (++WarmN >= Frames && (Clock - WarmAt > (By::FullTextures() ? 0 : .7) || Clock - WarmStart > 30 || By::Blurry() <= 2)) { WarmN = 0; ++WarmI; }      // stays until the textures of this view are there, at most .7 s. With all textures in full there is one long wait at the end instead
	WarmPart = (float)WarmI / Views; return false;
}
void AByPlayer::Loading(float Dt)
{
	By::SoftStep(); const double T = FPlatformTime::Seconds() - LoadStart; int32 Busy = PipelineStateCache::NumActivePrecacheRequests();
#if WITH_EDITOR
	if (GShaderCompilingManager) Busy += GShaderCompilingManager->GetNumRemainingJobs();
#endif
	static double Sharp = 0; if (bWarmed) { if (Sharp == 0) Sharp = T; if (T - Sharp < 40) { const int32 B = By::Blurry(); Busy += B > 2 ? B : 0; } }      // and every texture around the player as sharp as it should be
	static int32 Most = 1; Most = FMath::Max(Most, Busy); static int32 Calm = 0;
	if (!bWarmed) { Sharp = 0; Most = 1; bWarmed = Fly(Loop, 0, Loop.Length); Load = .7f * WarmPart; Calm = 0; return; }
	By::SoftEnd();      // all seen once: second queue on again, and then 90 quiet pictures behind the black page
	Calm = Busy <= 0 ? Calm + 1 : 0; Load = FMath::Max(Load, .7f + .3f * (1 - (float)Busy / Most)); if ((Calm < 90 || T < 1.5) && T < 240) return;      // 90 quiet frames at the place where the player will stand, so the shadows around are there when the picture opens
	if (const int32 Gone = Loop.Places.RemoveAll([this](const FByPlace& X) { FVector G; return !Ground(X.Pos, G, 200, 400); })) UE_LOG(LogByGame, Display, TEXT("BYLOAD %d places of the map menu are not in this level"), Gone);
	UE_LOG(LogByGame, Display, TEXT("BYLOAD ready after %.1f s, %d textures still soft"), T, By::Blurry()); Limits(false); Fade = 1; FadeGoal = 0; if (GArrive) { GArrive = false; Begin(); } else Open(EByPage::Start);
}
// ---------- menus
void AByPlayer::Begin()
{
	bStarted = true; Open(EByPage::None); AByWalker* M = Me(); if (M && M->IsSeated()) { M->StandUp(); if (World()) World()->PlayAt(TEXT("/Game/SOUND/Things/S_standup"), M->EyePos() - FVector(0, 0, 60)); } if (M) { CountBase = M->Walked - GWalked; GWalked = 0; Trail.Reset(); } LastTenth = 0; HintT = 10.5f;
}
void AByPlayer::Open(EByPage P)
{
	Page = P; PageT = 0; Row = 0; PromptT = 0; BuildRows(); const bool bGame = P == EByPage::None; UGameplayStatics::SetGamePaused(this, !bGame && bStarted); MouseMode(bGame); RowBoxes.Reset(); FlushPressedKeys(); MenuMouse = FVector2D(-1, -1);
}
void AByPlayer::BuildRows()
{
	Rows.Reset(); auto R = [&](int32 Id, const TCHAR* L, FString V = FString(), bool bSl = false, float F = 0) { FByRow X; X.Label = L; X.Value = V; X.Id = Id; X.bSlide = bSl; X.Fill = F; Rows.Add(X); }; auto Yes = [](bool b) { return FString(b ? TEXT("Yes") : TEXT("No")); }; auto Pct = [](float V) { return FString::Printf(TEXT("%d %%"), FMath::RoundToInt(V * 100)); };
	switch (Page)
	{
	case EByPage::Start: if (Loop.Worlds.Num()) for (int32 i = 0; i < Loop.Worlds.Num(); ++i) R(300 + i, *Loop.Worlds[i].Name); else R(1, TEXT("Walk")); R(2, MapTex ? TEXT("Map") : TEXT("Places")); R(3, TEXT("Settings")); R(4, TEXT("How to move")); R(5, TEXT("Quit")); break;
	case EByPage::Pause: R(6, TEXT("Go on")); R(2, MapTex ? TEXT("Map") : TEXT("Places")); R(3, TEXT("Settings")); R(4, TEXT("How to move")); R(8, TEXT("Back to the path")); R(5, TEXT("Quit")); break;
	case EByPage::Full: R(11, TEXT("Try again")); R(12, TEXT("Start anyway")); R(5, TEXT("Quit")); break;
	case EByPage::Keys: R(7, TEXT("Back")); break;
	case EByPage::Map: for (int32 i = 0; i < Loop.Places.Num(); ++i) R(100 + i, *Loop.Places[i].Name); for (int32 i = 0; i < Loop.Worlds.Num(); ++i) if (!Loop.Worlds[i].bHere) R(300 + i, *Loop.Worlds[i].Name); R(7, TEXT("Back")); break;
	case EByPage::Settings:
	{
		static const TCHAR* Ql[] = {TEXT("Light"), TEXT("Medium"), TEXT("High"), TEXT("Best")}; static const TCHAR* Fl[] = {TEXT("60 a second"), TEXT("120 a second"), TEXT("30 a second"), TEXT("No limit")}; static const TCHAR* Ml[] = {TEXT("Automatic"), TEXT("Normal mouse"), TEXT("Remote desktop")};
		R(20, TEXT("Picture quality"), Ql[Set.Quality]); R(21, TEXT("Sharpness"), Set.Render ? FString::Printf(TEXT("%d %% of the screen"), Set.Render) : FString(TEXT("Automatic"))); R(22, TEXT("Screen"), Set.Screen ? TEXT("Window") : TEXT("Full screen")); R(23, TEXT("Frames"), Fl[Set.Fps]); R(24, TEXT("Picture in step with the screen"), Yes(Set.bSync));
		R(25, TEXT("View angle"), FString::Printf(TEXT("%d degrees"), FMath::RoundToInt(Set.View)), true, (Set.View - 60) / 40); R(26, TEXT("Mouse"), Set.Mouse == 0 && bFree ? FString(TEXT("Automatic (remote)")) : FString(Ml[Set.Mouse])); R(27, TEXT("Look speed"), Pct(Set.Look), true, (Set.Look - .2f) / 2.8f); R(28, TEXT("Look up and down reversed"), Yes(Set.bInvert)); R(29, TEXT("Shift switches running on and off"), Yes(Set.bRunToggle)); R(30, TEXT("Head movement"), Pct(Set.Head), true, Set.Head / 1.5f);
		R(36, TEXT("See your own body"), Yes(Set.bBody)); R(31, TEXT("Sound"), Pct(Set.Volume), true, Set.Volume); R(32, TEXT("Birds, wind, town"), Pct(Set.Ambience), true, Set.Ambience); R(33, TEXT("Footsteps"), Pct(Set.Steps), true, Set.Steps); R(34, TEXT("Doors and things"), Pct(Set.Things), true, Set.Things); R(35, TEXT("Show the distance"), Yes(Set.bCounter)); R(7, TEXT("Back")); break;
	}
	default: break;
	}
}
void AByPlayer::Press(int32 Id, int32 Dir)
{
	auto Cyc = [&](int32& V, int32 N) { V = (V + (Dir < 0 ? N - 1 : 1)) % N; }; auto Sl = [&](float& V, float Lo, float Hi, float St) { V = FMath::Clamp(FMath::RoundToFloat(V / St) * St + (Dir < 0 ? -St : St), Lo, Hi); }; bool bSet = true, bScreen = false; if (Id < 20 || Id >= 100) { if (Dir) return; bSet = false; UiSound(Id == 7 ? TEXT("S_ui_back") : TEXT("S_ui_ok")); }
	switch (Id)
	{
	case 1: Begin(); return; case 6: Open(EByPage::None); return; case 2: Back = Page; Open(EByPage::Map); return; case 3: Back = Page; Open(EByPage::Settings); return; case 4: Back = Page; Open(EByPage::Keys); return; case 5: Set.Save(); FPlatformMisc::RequestExit(false); return;
	case 7: { const EByPage B = Back; Back = bStarted ? EByPage::Pause : EByPage::Start; Open(B == EByPage::Loading || B == EByPage::Settings || B == EByPage::Map ? (bStarted ? EByPage::Pause : EByPage::Start) : B); return; }
	case 8: { Open(EByPage::None); ToPath(); return; }
	case 11: if (Full()) return; [[fallthrough]]; case 12: if (GEngine && GEngine->GameViewport) GEngine->GameViewport->bDisableWorldRendering = false; Rows.Reset(); RowBoxes.Reset(); LoadStart = FPlatformTime::Seconds(); Page = EByPage::Loading; PageT = 0; Limits(true); return;
	case 20: Cyc(Set.Quality, 4); break; case 21: { static const int32 V[] = {0, 50, 58, 67, 77, 88, 100}; int32 i = 0; for (int32 k = 0; k < 7; ++k) if (V[k] == Set.Render) i = k; Cyc(i, 7); Set.Render = V[i]; break; } case 22: Cyc(Set.Screen, 2); bScreen = true; break; case 23: Cyc(Set.Fps, 4); break; case 24: Set.bSync = !Set.bSync; break;
	case 25: Sl(Set.View, 60, 100, 2); break; case 26: Cyc(Set.Mouse, 3); break; case 27: Sl(Set.Look, .2f, 3, .1f); break; case 28: Set.bInvert = !Set.bInvert; break; case 29: Set.bRunToggle = !Set.bRunToggle; break; case 30: Sl(Set.Head, 0, 1.5f, .1f); break; case 31: Sl(Set.Volume, 0, 1, .05f); break; case 32: Sl(Set.Ambience, 0, 1, .05f); break; case 33: Sl(Set.Steps, 0, 1, .05f); break; case 34: Sl(Set.Things, 0, 1, .05f); break; case 35: Set.bCounter = !Set.bCounter; break; case 36: Set.bBody = !Set.bBody; break;
	default: if (Id >= 300) { if (Loop.Worlds.IsValidIndex(Id - 300)) { if (!Loop.Worlds[Id - 300].bHere) Travel(FByOther(Loop.Worlds[Id - 300])); else if (!bStarted) Begin(); else Open(EByPage::None); } return; } if (Id >= 100 && Loop.Places.IsValidIndex(Id - 100)) { const FByPlace P = Loop.Places[Id - 100]; if (!bStarted) { Begin(); } else Open(EByPage::None); GoTo(P); } return;
	}
	if (bSet) { const int32 R = Row; Apply(bScreen); Set.Save(); BuildRows(); Row = R; UiSound(TEXT("S_ui_move")); }
}
void AByPlayer::Menu(float Dt)
{
	if (AByWalker* M = Me(); M && !bStarted) M->Drive(FVector2D::ZeroVector, false, false, Dt); if (!Rows.Num()) return;
	auto Hit = [&](const FKey& K) { return WasInputKeyJustPressed(K); }; const float Sy = Pad(EKeys::Gamepad_LeftY), Sx = Pad(EKeys::Gamepad_LeftX); PadRepeat = FMath::Max(0.f, PadRepeat - Dt); int32 Dy = 0, Dx = 0;
	if (Hit(EKeys::Down) || Hit(EKeys::S) || Hit(EKeys::Gamepad_DPad_Down)) Dy = 1; if (Hit(EKeys::Up) || Hit(EKeys::W) || Hit(EKeys::Gamepad_DPad_Up)) Dy = -1; if (Hit(EKeys::Right) || Hit(EKeys::D) || Hit(EKeys::Gamepad_DPad_Right)) Dx = 1; if (Hit(EKeys::Left) || Hit(EKeys::A) || Hit(EKeys::Gamepad_DPad_Left)) Dx = -1;
	static float KeyT = 0; const bool bHeld = IsInputKeyDown(EKeys::Right) || IsInputKeyDown(EKeys::Left); KeyT = bHeld ? KeyT + Dt : 0; if (KeyT > .4f && Rows[Row].bSlide) { KeyT -= .06f; Dx = IsInputKeyDown(EKeys::Right) ? 1 : -1; }
	if (PadRepeat <= 0 && (FMath::Abs(Sy) > .55f || FMath::Abs(Sx) > .55f)) { bPad = true; PadRepeat = .19f; if (FMath::Abs(Sy) > FMath::Abs(Sx)) Dy = Sy > 0 ? -1 : 1; else Dx = Sx > 0 ? 1 : -1; } else if (FMath::Abs(Sy) < .3f && FMath::Abs(Sx) < .3f) PadRepeat = 0;
	if (Dy) { Row = (Row + Dy + Rows.Num()) % Rows.Num(); UiSound(TEXT("S_ui_move")); } bool bClick = false;
	if (Ui && FSlateApplication::IsInitialized()) { const FVector2D P = FVector2D(Ui->GetCachedGeometry().AbsoluteToLocal(FSlateApplication::Get().GetCursorPos())); const bool bMoved = MenuMouse.X >= 0 && !P.Equals(MenuMouse, 1.5); if (MenuMouse.X < 0 || bMoved) MenuMouse = P; for (int32 i = 0; i < RowBoxes.Num() && i < Rows.Num(); ++i) if (RowBoxes[i].IsInside(P)) { if (bMoved) Row = i; if (Hit(EKeys::LeftMouseButton)) { Row = i; bClick = true; if (Rows[i].Id >= 20 && Rows[i].Id < 100) Dx = P.X < RowBoxes[i].Min.X + (RowBoxes[i].Max.X - RowBoxes[i].Min.X) * .56 ? -1 : 1; } } }
	if (Dx && Rows[Row].Id >= 20 && Rows[Row].Id < 100) { Press(Rows[Row].Id, Dx); return; }
	if (PageT > .15f && (bClick || Hit(EKeys::Enter) || Hit(EKeys::SpaceBar) || Hit(EKeys::E) || Hit(EKeys::Gamepad_FaceButton_Bottom))) { const int32 Id = Rows[Row].Id; Press(Id, Id >= 20 && Id < 100 ? 1 : 0); return; }
	if (PageT > .15f && (Hit(EKeys::Escape) || Hit(EKeys::BackSpace) || Hit(EKeys::Gamepad_FaceButton_Right) || (Page == EByPage::Map && (Hit(EKeys::M) || Hit(EKeys::Tab) || Hit(EKeys::Gamepad_Special_Left))) || (Page == EByPage::Pause && (Hit(EKeys::P) || Hit(EKeys::Gamepad_Special_Right))))) { if (Page == EByPage::Pause) Press(6, 0); else if (Page != EByPage::Start && Page != EByPage::Full) { if (Page == EByPage::Map && Back == EByPage::None) Open(EByPage::None); else Press(7, 0); } }
}
