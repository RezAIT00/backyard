#include "ByWorld.h"
#include "ByCommon.h"
#include "ByDoor.h"
#include "ByWalker.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Components/PointLightComponent.h"
#include "Components/SpotLightComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "GameFramework/PlayerController.h"
#include "Kismet/GameplayStatics.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
#include "Kismet/KismetMaterialLibrary.h"
#include "Materials/MaterialParameterCollection.h"
#include "Components/AudioComponent.h"
#include "Sound/AmbientSound.h"
#include "Sound/ReverbEffect.h"
#include "Sound/SoundAttenuation.h"
#include "Sound/SoundClass.h"
#include "Sound/SoundMix.h"
static const TCHAR* Areas[] = {TEXT("world_"), TEXT("street_"), TEXT("flora_"), TEXT("creek_"), TEXT("town_"), TEXT("shops_"), TEXT("house_"), TEXT("light_")};
template<class T> static T* Maybe(const FString& P) { return FPackageName::DoesPackageExist(P) ? LoadObject<T>(nullptr, *(P + TEXT(".") + FPackageName::GetShortName(P))) : nullptr; }
bool UByWorld::ShouldCreateSubsystem(UObject* O) const { const UWorld* W = Cast<UWorld>(O); return W && W->IsGameWorld(); }
void UByWorld::OnWorldBeginPlay(UWorld& W)
{
	for (TActorIterator<AStaticMeshActor> It(&W); It; ++It) if (UStaticMeshComponent* C = It->GetStaticMeshComponent(); C && C->Bounds.SphereRadius > 1e6 && C->GetStaticMesh() && C->GetStaticMesh()->GetPathName().StartsWith(TEXT("/Engine/"))) C->SetCollisionProfileName(TEXT("NoCollision"));     // the sky dome: a solid ball of 60 km would push everybody out of the world
	Super::OnWorldBeginPlay(W);
	for (const auto& J : By::LoadFolder(TEXT("surfaces"))) { const TSharedPtr<FJsonObject>* M; if (J->TryGetObjectField(TEXT("map"), M)) for (const auto& P : (*M)->Values) Surfaces.Emplace(FString(*P.Key).ToLower(), P.Value->AsString().ToLower()); }
	Surfaces.StableSort([](const TPair<FString, FString>& A, const TPair<FString, FString>& B) { return A.Key.Len() > B.Key.Len(); });
	if (!W.bIsTearingDown && !FParse::Param(FCommandLine::Get(), TEXT("ByNoDoors")))
	{
		for (const auto& J : By::LoadFolder(TEXT("doors"))) { const TArray<TSharedPtr<FJsonValue>>* A; if (J->TryGetArrayField(TEXT("doors"), A)) for (const auto& V : *A) { AByDoor* D = W.SpawnActor<AByDoor>(); if (D->Setup(V->AsObject(), this)) Doors.Add(D); else D->Destroy(); } }
		MakeThings();
	}
	for (const auto& J : By::LoadFolder(TEXT("sound"))) { const TArray<TSharedPtr<FJsonValue>>* A; if (J->TryGetArrayField(TEXT("zones"), A)) for (const auto& V : *A)
	{
		const auto O = V->AsObject(); const TArray<TSharedPtr<FJsonValue>>* B; if (!O->TryGetArrayField(TEXT("box"), B) || B->Num() < 2) continue; FByZone Z; Z.Id = By::Str(O, TEXT("id")); Z.Reverb = By::Str(O, TEXT("reverb")); Z.Wet = By::Num(O, TEXT("wet"), .3); Z.Outdoor = By::Num(O, TEXT("outdoor"), .3); Z.Doors = By::Strings(O, TEXT("doors")); Z.Box += By::Pos((*B)[0]->AsArray()); Z.Box += By::Pos((*B)[1]->AsArray()); Zones.Add(Z);
	} }
	Zones.Sort([](const FByZone& A, const FByZone& B) { return A.Box.GetVolume() < B.Box.GetVolume(); });
	LoadWater(); Wind = Maybe<UMaterialParameterCollection>(TEXT("/Game/Core/MPC_Wind"));
	for (TActorIterator<AAmbientSound> It(&W); It; ++It) for (const FName& N : It->Tags) { FString S = N.ToString(), V; if (S.Split(TEXT("event="), nullptr, &V)) { FEventSound E; E.A = *It; E.Every = FMath::Max(1.f, FCString::Atof(*V)); E.Next = FMath::FRand() * .55f * E.Every; Events.Add(E); } }
	int32 L = -1; for (const TCHAR* S : {TEXT("wood"), TEXT("rug"), TEXT("tile"), TEXT("concrete"), TEXT("asphalt"), TEXT("grass"), TEXT("gravel"), TEXT("dirt"), TEXT("stone"), TEXT("leaves"), TEXT("metal"), TEXT("planks"), TEXT("water")}) { StepSound(S, false, 0, L); StepSound(S, true, 0, L); }      // loaded now, so the first step does not hitch
	Meshes.Empty(); UE_LOG(LogByGame, Display, TEXT("BYWORLD doors %d things %d zones %d surface words %d missing objects %d"), Doors.Num(), Things.Num(), Zones.Num(), Surfaces.Num(), Missing);
}
void UByWorld::IndexMeshes()
{
	bIndexed = true; for (TActorIterator<AActor> It(GetWorld()); It; ++It) { TInlineComponentArray<UStaticMeshComponent*> C(*It); for (UStaticMeshComponent* X : C) if (X->GetStaticMesh()) Meshes.Add(X->GetStaticMesh()->GetName().ToLower(), X); }
}
UStaticMeshComponent* UByWorld::FindMesh(const FString& Name, const FVector& Near)
{
	if (!bIndexed) IndexMeshes(); TArray<TWeakObjectPtr<UStaticMeshComponent>> F; Meshes.MultiFind(By::Clean(Name).ToLower(), F); UStaticMeshComponent* Best = nullptr; int32 Inst = -1; double D = 1e18;
	for (const auto& W : F) if (UStaticMeshComponent* C = W.Get())
	{
		if (UInstancedStaticMeshComponent* I = Cast<UInstancedStaticMeshComponent>(C)) { for (int32 i = 0; i < I->GetInstanceCount(); ++i) { FTransform T; I->GetInstanceTransform(i, T, true); const double X = FVector::DistSquared(T.TransformPosition(I->GetStaticMesh()->GetBounds().Origin), Near); if (X < D) { D = X; Best = C; Inst = i; } } }
		else { const double X = FVector::DistSquared(C->Bounds.Origin, Near); if (X < D) { D = X; Best = C; Inst = -1; } }
	}
	if (!Best || Inst < 0) return Best;
	UInstancedStaticMeshComponent* I = CastChecked<UInstancedStaticMeshComponent>(Best); FTransform T; I->GetInstanceTransform(Inst, T, true); I->RemoveInstance(Inst);                          // one copy out of many becomes its own object
	AStaticMeshActor* A = GetWorld()->SpawnActorDeferred<AStaticMeshActor>(AStaticMeshActor::StaticClass(), T); A->SetMobility(EComponentMobility::Movable); A->GetStaticMeshComponent()->SetStaticMesh(I->GetStaticMesh()); for (int32 m = 0; m < I->GetNumMaterials(); ++m) A->GetStaticMeshComponent()->SetMaterial(m, I->GetMaterial(m)); A->FinishSpawning(T); return A->GetStaticMeshComponent();
}
void UByWorld::MakeThings()
{
	for (const auto& J : By::LoadFolder(TEXT("interact"))) { const TArray<TSharedPtr<FJsonValue>>* A; if (!J->TryGetArrayField(TEXT("things"), A)) continue; for (const auto& V : *A)
	{
		const auto O = V->AsObject(); FByThing T; T.Id = By::Str(O, TEXT("id")); T.Type = By::Str(O, TEXT("type")); T.Prompt = By::Str(O, TEXT("prompt")); T.Text = By::Str(O, TEXT("text")); T.Sound = By::Str(O, TEXT("sound")); T.Reach = By::Num(O, TEXT("reach"), 1.8) * 100; T.Hold = By::Num(O, TEXT("hold"), .4) * 100; T.bOn = By::Flag(O, TEXT("on"), false); bool bAt = By::Pos(O, TEXT("at"), T.At);
		if (T.Type == TEXT("sit")) { if (!By::Pos(O, TEXT("eye"), T.Seat.Eye)) continue; T.Seat.Yaw = -By::Num(O, TEXT("yaw"), 90); T.Seat.Pitch = By::Num(O, TEXT("pitch"), -4); T.Seat.bStand = By::Pos(O, TEXT("stand"), T.Seat.Stand); if (T.Seat.bStand && O->GetArrayField(TEXT("stand")).Num() < 3) T.Seat.Stand.Z = T.Seat.Eye.Z - 117; if (!bAt) T.At = T.Seat.Eye - FVector(0, 0, 60); bAt = true; }
		bool bAll = true; for (const FString& N : By::Strings(O, TEXT("parts"))) if (UStaticMeshComponent* C = FindMesh(N, bAt ? T.At : FVector::ZeroVector)) { T.Parts.Add(C); T.Home.Add(C->GetComponentTransform()); } else { bAll = false; ++Missing; UE_LOG(LogByGame, Warning, TEXT("BYTHING %s: no object '%s' in the level"), *T.Id, *N); }
		if (!bAt && T.Parts.Num()) { T.At = T.Parts[0]->Bounds.Origin; bAt = true; } if (!bAt || (T.Type == TEXT("look") && !T.Parts.Num())) continue;
		if (T.Type == TEXT("look")) for (UStaticMeshComponent* C : T.Parts) { C->SetMobility(EComponentMobility::Movable); C->SetCollisionResponseToChannel(ECC_Pawn, ECR_Ignore); }
		if (T.Type == TEXT("lamp"))
		{
			const TArray<TSharedPtr<FJsonValue>>* Ls; AActor* H = GetWorld()->SpawnActor<AActor>(); USceneComponent* R = NewObject<USceneComponent>(H); H->SetRootComponent(R); R->RegisterComponent();
			if (O->TryGetArrayField(TEXT("lights"), Ls)) for (const auto& X : *Ls)
			{
				const auto L = X->AsObject(); FVector P = T.At, Dn(0, 0, -1); By::Pos(L, TEXT("pos"), P); By::Dir(L, TEXT("dir"), Dn); const float Cone = By::Num(L, TEXT("cone"), 0); ULocalLightComponent* C = nullptr;
				if (Cone > 0) { USpotLightComponent* S = NewObject<USpotLightComponent>(H); S->SetOuterConeAngle(Cone / 2); S->SetInnerConeAngle(Cone / 3); C = S; } else C = NewObject<UPointLightComponent>(H);
				C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(R); C->RegisterComponent(); C->SetWorldLocationAndRotation(P, Dn.Rotation()); { const double Lm = By::Num(L, TEXT("lumens"), 450) * 6e-4 * By::Num(L, TEXT("boost"), 1); C->SetIntensityUnits(ELightUnits::Candelas); C->SetIntensity(Cone > 0 ? Lm / (2 * PI * (1 - FMath::Cos(FMath::DegreesToRadians(Cone / 2)))) : Lm / (4 * PI)); } C->SetUseTemperature(true); C->SetTemperature(By::Num(L, TEXT("kelvin"), 2700)); C->SetAttenuationRadius(By::Num(L, TEXT("range"), 7) * 100); C->SetCastShadows(By::Flag(L, TEXT("shadow"), false));      // real lumens in the film's light, as lamps() in ue_area.py
				if (UPointLightComponent* Q = Cast<UPointLightComponent>(C)) Q->SetSourceRadius(By::Num(L, TEXT("radius"), .03) * 100); C->SetVisibility(T.bOn); T.Lights.Add(C);
			}
			for (UStaticMeshComponent* C : T.Parts) for (int32 m = 0; m < C->GetNumMaterials(); ++m) if (UMaterialInstanceDynamic* D = C->CreateDynamicMaterialInstance(m)) { D->SetScalarParameterValue(TEXT("glow"), T.bOn ? 1 : 0); T.Glow.Add(D); }
		}
		Things.Add(MoveTemp(T));
	} }
}
FString UByWorld::Lookup(const FString& Name) const
{
	FString N = Name.ToLower(); N.RemoveFromStart(TEXT("mi_")); for (const TCHAR* A : Areas) if (N.RemoveFromStart(A)) break; for (const auto& P : Surfaces) if (N.Contains(P.Key, ESearchCase::CaseSensitive)) return P.Value; return FString();
}
FString UByWorld::SurfaceAt(const FVector& Foot, const AActor* Ignore, FVector& Where)
{
	FHitResult H; FCollisionQueryParams Q(TEXT("ByStep"), true, Ignore); Q.bReturnFaceIndex = true; Where = Foot; const bool bIn = IsIndoor(Foot + FVector(0, 0, 100)); if (WaterAt(Foot) > Foot.Z + 1.5) return TEXT("water"); const FString Default = bIn ? TEXT("wood") : TEXT("concrete");
	if (!GetWorld()->LineTraceSingleByChannel(H, Foot + FVector(0, 0, 45), Foot - FVector(0, 0, 70), ECC_Visibility, Q) || !H.GetComponent()) return Default; Where = H.ImpactPoint; UPrimitiveComponent* C = H.GetComponent(); UMaterialInterface* M = nullptr; int32 Sec;
	if (H.FaceIndex >= 0) M = C->GetMaterialFromCollisionFaceIndex(H.FaceIndex, Sec); if (!M && C->GetNumMaterials()) M = C->GetMaterial(0);
	const UStaticMeshComponent* S = Cast<UStaticMeshComponent>(C); const UObject* Mesh = S ? (const UObject*)S->GetStaticMesh() : C; const bool bTold = M && Mesh; FString R;
	if (M) { if (const FString* F = SurfCache.Find(M)) R = *F; else { R = Lookup(M->GetName()); SurfCache.Add(M, R); } }
	if (R.IsEmpty() && Mesh) { if (const FString* F = SurfCache.Find(Mesh)) R = *F; else { R = Lookup(Mesh->GetName()); SurfCache.Add(Mesh, R); } }
	if (R.IsEmpty()) { R = Default; const FString K = (M ? M->GetName() : FString()) + TEXT(" on ") + GetNameSafe(Mesh); if (bTold && !Told.Contains(K)) { Told.Add(K); UE_LOG(LogByGame, Log, TEXT("BYSTEP unknown material %s at %s"), *K, *By::Say(Where)); } } return R;
}
USoundBase* UByWorld::StepSound(const FString& Surf, bool bRun, int32 Foot, int32& Last)
{
	// numbers are odd for the left foot and even for the right one
	auto One = [&](const FString& P) -> USoundBase* { const auto& A = By::Sounds(P); if (A.Num() < 4) return By::PickSound(P, Last); const int32 N = (A.Num() + 1 - Foot) / 2; int32 i = FMath::RandHelper(N) * 2 + Foot; if (i == Last) i = (i + 2) % (N * 2); Last = i; return A[FMath::Min(i, A.Num() - 1)]; };
	static const TMap<FString, FString> Alias = {{TEXT("mud"), TEXT("dirt")}, {TEXT("carpet"), TEXT("rug")}, {TEXT("brick"), TEXT("stone")}, {TEXT("water"), TEXT("dirt")}, {TEXT("sand"), TEXT("dirt")}, {TEXT("bark"), TEXT("leaves")}, {TEXT("lino"), TEXT("tile")}, {TEXT("planks"), TEXT("wood")}, {TEXT("leaves"), TEXT("grass")}, {TEXT("asphalt"), TEXT("concrete")}, {TEXT("stone"), TEXT("concrete")}, {TEXT("tile"), TEXT("concrete")}, {TEXT("metal"), TEXT("concrete")}, {TEXT("gravel"), TEXT("dirt")}, {TEXT("rug"), TEXT("wood")}};
	FString S = Surf; for (int32 i = 0; i < 4; ++i) { for (const TCHAR* K : {bRun ? TEXT("run") : TEXT("walk"), TEXT("walk")}) if (USoundBase* R = One(FString::Printf(TEXT("/Game/SOUND/Steps/S_step_%s_%s"), *S, K))) return R; if (const FString* A = Alias.Find(S)) S = *A; else break; } return nullptr;
}
USoundAttenuation* UByWorld::NearAttenuation()
{
	if (!Atten) { Atten = Maybe<USoundAttenuation>(TEXT("/Game/SOUND/Mix/ATT_near")); if (!Atten) { Atten = NewObject<USoundAttenuation>(this); FSoundAttenuationSettings& A = Atten->Attenuation; A.bAttenuate = A.bSpatialize = true; A.AttenuationShape = EAttenuationShape::Sphere; A.AttenuationShapeExtents = FVector(200); A.FalloffDistance = 2200; A.DistanceAlgorithm = EAttenuationDistanceModel::NaturalSound; A.dBAttenuationAtMax = -48; A.bEnableReverbSend = true; } } return Atten;
}
void UByWorld::PlayAt(const FString& P, const FVector& At, float V) { if (P.IsEmpty()) return; if (USoundBase* S = By::PickSound(P, LastAny)) UGameplayStatics::PlaySoundAtLocation(this, S, At, FRotator::ZeroRotator, V, FMath::FRandRange(.97f, 1.03f), 0, NearAttenuation()); }
AByDoor* UByWorld::FindDoor(const FString& Id) const { for (AByDoor* D : Doors) if (D && D->Id == Id) return D; return nullptr; }
FByPick UByWorld::Pick(const FVector& Eye, const FVector& Dir, const AActor* Ignore) const
{
	FByPick B; double Score = 1e9; auto Clear = [&](const FVector& P, auto&& Own) { FHitResult H; FCollisionQueryParams Q(TEXT("ByPick"), true, Ignore); if (!GetWorld()->LineTraceSingleByChannel(H, Eye, P, ECC_Visibility, Q)) return true; return Own(H) || FVector::Dist(H.ImpactPoint, P) < 14; };
	for (AByDoor* D : Doors) if (D)
	{
		if (FVector::DistSquared(D->GetActorLocation(), Eye) > FMath::Square(D->Reach + 260)) continue; const FVector P = D->AimPoint(Eye, Dir); const double L = FVector::Dist(P, Eye); if (L > D->Reach + 25) continue; const double A = L < 5 ? 0 : FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((P - Eye).GetSafeNormal() | Dir, -1., 1.))); if (A > 7) continue;
		const double S = A + L * .02; if (S < Score && Clear(P, [&](const FHitResult& H) { return D->Owns(H.GetActor()); })) { Score = S; B = FByPick(); B.Door = D; B.At = P; B.Prompt = D->PromptNow(); }
	}
	for (int32 i = 0; i < Things.Num(); ++i)
	{
		const FByThing& T = Things[i]; const FVector P = T.At; const double L = FVector::Dist(P, Eye); if (L > T.Reach) continue; const double A = FMath::RadiansToDegrees(FMath::Acos(FMath::Clamp((P - Eye).GetSafeNormal() | Dir, -1., 1.))), Max = T.Type == TEXT("sit") ? 20 : T.Type == TEXT("look") && T.Parts.Num() && T.Parts[0] ? FMath::Clamp(FMath::RadiansToDegrees(FMath::Atan2(T.Parts[0]->Bounds.SphereRadius, L)) * 1.1, 6., 14.) : 8; if (A > Max) continue;
		const double S = A * .8 + L * .02 - .5; if (S < Score && Clear(P, [&](const FHitResult& H) { return T.Type == TEXT("sit") || T.Parts.Contains(Cast<UStaticMeshComponent>(H.GetComponent())); })) { Score = S; B = FByPick(); B.Thing = i; B.At = P; B.Prompt = !T.Prompt.IsEmpty() ? T.Prompt : T.Type == TEXT("sit") ? TEXT("Sit down") : T.Type == TEXT("lamp") ? (T.bOn ? TEXT("Switch off") : TEXT("Switch on")) : T.Type == TEXT("look") ? TEXT("Look at it") : TEXT("Read"); }
	}
	return B;
}
void UByWorld::Use(const FByPick& P, AByWalker* Who)
{
	if (P.Door) { P.Door->Use(Who); return; } if (!Things.IsValidIndex(P.Thing)) return; FByThing& T = Things[P.Thing];
	if (T.Type == TEXT("sit")) { PlayAt(T.Sound.IsEmpty() ? TEXT("/Game/SOUND/Things/S_sit") : T.Sound, T.At); Who->SitDown(T.Seat, false); }
	else if (T.Type == TEXT("lamp")) { T.bOn = !T.bOn; for (ULocalLightComponent* L : T.Lights) if (L) L->SetVisibility(T.bOn); for (UMaterialInstanceDynamic* D : T.Glow) if (D) D->SetScalarParameterValue(TEXT("glow"), T.bOn ? 1 : 0); PlayAt(!T.Sound.IsEmpty() ? T.Sound : T.bOn ? TEXT("/Game/SOUND/Things/S_lamp_on") : TEXT("/Game/SOUND/Things/S_lamp_off"), T.At); }
	else if (T.Type == TEXT("look")) { Held = P.Thing; HeldT = 0; bBack = false; HeldTurn = FQuat::Identity; HeldBase = FRotator(0, Who->EyeRot().Yaw, 0).Quaternion().Inverse(); for (UStaticMeshComponent* C : T.Parts) if (C) C->SetCollisionEnabled(ECollisionEnabled::NoCollision); PlayAt(T.Sound.IsEmpty() ? TEXT("/Game/SOUND/Things/S_pickup") : T.Sound, T.At); Line = T.Text; LineTime = T.Text.IsEmpty() ? 0 : 1e6; }
	else { Line = T.Text; LineTime = 3 + T.Text.Len() * .06f; if (!T.Sound.IsEmpty()) PlayAt(T.Sound, T.At); }
}
void UByWorld::TurnHeld(float Dx, float Dy) { if (Held >= 0 && !bBack) HeldTurn = (FQuat(FVector::UpVector, -FMath::DegreesToRadians(Dx)) * FQuat(FVector::RightVector, FMath::DegreesToRadians(Dy)) * HeldTurn).GetNormalized(); }
void UByWorld::PutBack() { if (Held >= 0 && !bBack) { bBack = true; LineTime = 0; PlayAt(TEXT("/Game/SOUND/Things/S_putdown"), Things[Held].At); } }
const FByZone* UByWorld::ZoneAt(const FVector& P) const { for (const FByZone& Z : Zones) if (Z.Box.IsInsideOrOn(P)) return &Z; return nullptr; }
void UByWorld::Tick(float Dt)
{
	Super::Tick(Dt); if (LineTime > 0) LineTime -= Dt; APlayerController* PC = GetWorld()->GetFirstPlayerController(); if (!PC || !PC->PlayerCameraManager) return; const FVector Eye = PC->PlayerCameraManager->GetCameraLocation(); const FRotator Rot = PC->PlayerCameraManager->GetCameraRotation();
	if (Held >= 0)
	{
		FByThing& T = Things[Held]; HeldT = FMath::Clamp(HeldT + (bBack ? -Dt : Dt) / .45f, 0.f, 1.f); const float K = By::Ease(HeldT); const FVector Mid = T.At, Aim = Eye + Rot.RotateVector(FVector(T.Hold, 0, -4)); const FQuat View = FRotator(Rot.Pitch, Rot.Yaw, 0).Quaternion();
		for (int32 i = 0; i < T.Parts.Num(); ++i) if (UStaticMeshComponent* C = T.Parts[i]) { const FTransform& H = T.Home[i]; const FQuat Turn = View * HeldTurn * HeldBase; const FVector P = Aim + Turn.RotateVector(H.GetLocation() - Mid); C->SetWorldLocationAndRotation(FMath::Lerp(H.GetLocation(), P, K), FQuat::Slerp(H.GetRotation(), Turn * H.GetRotation(), K)); if (bBack && HeldT <= 0) C->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); }
		if (bBack && HeldT <= 0) Held = -1;
	}
	if (Wind) { const APawn* Pw = PC->GetPawn(); if (const AByWalker* Wk = Cast<AByWalker>(Pw)) { const FVector F = Wk->Feet(); UKismetMaterialLibrary::SetVectorParameterValue(this, Wind, TEXT("Foot"), FLinearColor(F.X, F.Y, F.Z, Wk->IsSeated() ? 0 : 28)); } }
	if (FApp::CanEverRenderAudio())
	{
		Ambient(Dt, Eye); const FByZone* Z = ZoneAt(Eye); float Want = 1; if (Z) { float Open = 0; for (const FString& N : Z->Doors) if (const AByDoor* D = FindDoor(N)) Open = FMath::Max(Open, D->Openness()); Want = FMath::Lerp(Z->Outdoor, FMath::Max(Z->Outdoor, .75f), Open); }
		if (const bool bShut = Z && Z->Outdoor < .99f && Want < Z->Outdoor + .12f; bShut != bMuffled) { bMuffled = bShut; static TWeakObjectPtr<USoundMix> In; if (!In.IsValid()) { In = Maybe<USoundMix>(TEXT("/Game/SOUND/Mix/Mix_Indoors")); if (In.IsValid()) In->AddToRoot(); } if (In.IsValid()) { if (bShut) UGameplayStatics::PushSoundMixModifier(this, In.Get()); else UGameplayStatics::PopSoundMixModifier(this, In.Get()); } }
		const FString Rv = Z && !Z->Reverb.IsEmpty() ? Z->Reverb : FString(TEXT("/Game/SOUND/Mix/RE_outdoor")); if (Rv != NowReverb) { static const FName Tag(TEXT("ByRoom")); UGameplayStatics::DeactivateReverbEffect(this, Tag); if (UReverbEffect* E = Maybe<UReverbEffect>(Rv)) UGameplayStatics::ActivateReverbEffect(this, E, Tag, 1, Z ? Z->Wet : .2f, .6f); NowReverb = Rv; }
		if (FMath::Abs(Want - OutVol) > .02f) { OutVol = Want; static TWeakObjectPtr<USoundMix> Mix; static TWeakObjectPtr<USoundClass> Cl; static bool bTried = false; if (!bTried) { bTried = true; Mix = Maybe<USoundMix>(TEXT("/Game/SOUND/Mix/Mix_Settings")); Cl = Maybe<USoundClass>(TEXT("/Game/SOUND/Mix/SC_Outdoor")); if (Mix.IsValid()) Mix->AddToRoot(); if (Cl.IsValid()) Cl->AddToRoot(); } if (Mix.IsValid() && Cl.IsValid()) UGameplayStatics::SetSoundMixClassOverride(this, Mix.Get(), Cl.Get(), OutVol, 1, .5f, true); }
	}
}
/** {"streams":[{"pts":[[x,y,z],..],"half":1.6 or [..]}], "ponds":[{"c":[x,y,z],"r":[rx,ry]}]}   film metres, z = water surface */
void UByWorld::LoadWater()
{
	const TSharedPtr<FJsonObject> J = By::LoadJson(By::DataDir() / TEXT("game/water.json")); if (!J) return; const TArray<TSharedPtr<FJsonValue>>* A;
	if (J->TryGetArrayField(TEXT("streams"), A)) for (const auto& V : *A) { const auto O = V->AsObject(); FWater W; const TArray<TSharedPtr<FJsonValue>>* H; for (const auto& Q : O->GetArrayField(TEXT("pts"))) W.P.Add(By::Pos(Q->AsArray())); if (O->TryGetArrayField(TEXT("half"), H)) for (const auto& Q : *H) W.Half.Add(Q->AsNumber() * 100); else W.Half.Init(By::Num(O, TEXT("half"), 1.5) * 100, W.P.Num()); W.Half.SetNumZeroed(W.P.Num()); float M = 0; for (float X : W.Half) M = FMath::Max(M, X); for (const FVector& Q : W.P) W.Box += FVector2D(Q); W.Box = W.Box.ExpandBy(M); if (W.P.Num() > 1) Waters.Add(W); }
	if (J->TryGetArrayField(TEXT("ponds"), A)) for (const auto& V : *A) { const auto O = V->AsObject(); FWater W; W.bEllipse = true; W.P.Add(By::Pos(O->GetArrayField(TEXT("c")))); const auto& R = O->GetArrayField(TEXT("r")); W.Half = {(float)R[0]->AsNumber() * 100, (float)R.Last()->AsNumber() * 100}; W.Box += FVector2D(W.P[0]); W.Box = W.Box.ExpandBy(FMath::Max(W.Half[0], W.Half[1])); Waters.Add(W); }
	UE_LOG(LogByGame, Display, TEXT("BYWORLD waters %d"), Waters.Num());
}
double UByWorld::WaterAt(const FVector& F) const
{
	double Z = -1e9; const FVector2D Q(F); for (const FWater& W : Waters) if (W.Box.IsInside(Q))
	{
		if (W.bEllipse) { if (FMath::Square((Q.X - W.P[0].X) / W.Half[0]) + FMath::Square((Q.Y - W.P[0].Y) / W.Half[1]) < 1) Z = FMath::Max(Z, W.P[0].Z); continue; }
		for (int32 i = 0; i + 1 < W.P.Num(); ++i) { const FVector2D A(W.P[i]), B(W.P[i + 1]), D = B - A; const double K = FMath::Clamp(((Q - A) | D) / FMath::Max(1., D.SizeSquared()), 0., 1.); if ((A + D * K - Q).Size() < FMath::Lerp(W.Half[i], W.Half[i + 1], (float)K)) Z = FMath::Max(Z, FMath::Lerp(W.P[i].Z, W.P[i + 1].Z, K)); }
	} return Z;
}
/** AmbientSound actors with the tag event=18 play now and then, about every 18 s, only when somebody is near enough to hear them */
void UByWorld::Ambient(float Dt, const FVector& Eye)
{
	for (FEventSound& E : Events) { E.Next -= Dt; if (E.Next > 0) continue; E.Next = E.Every * FMath::FRandRange(.55f, 1.45f); AAmbientSound* A = E.A.Get(); UAudioComponent* C = A ? A->GetAudioComponent() : nullptr; if (!C || !C->Sound || C->IsPlaying()) continue; if (FVector::Dist(A->GetActorLocation(), Eye) < FMath::Max(1500.f, C->bOverrideAttenuation ? C->AttenuationOverrides.GetMaxDimension() : C->Sound->GetMaxDistance())) { C->SetPitchMultiplier(FMath::FRandRange(.96f, 1.04f)); C->Play(); } }
}
