#include "ByDoor.h"
#include "ByCommon.h"
#include "ByWalker.h"
#include "ByWorld.h"
#include "Components/BoxComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/World.h"
#include "EngineUtils.h"
#include "Engine/Level.h"
#include "Misc/PackageName.h"
AByDoor::AByDoor()
{
	PrimaryActorTick.bCanEverTick = true; PrimaryActorTick.TickGroup = TG_PrePhysics;
	Hinge = CreateDefaultSubobject<USceneComponent>(TEXT("Hinge")); SetRootComponent(Hinge); Hinge->SetMobility(EComponentMobility::Movable); Swing = CreateDefaultSubobject<USceneComponent>(TEXT("Swing")); Swing->SetupAttachment(Hinge); Swing->SetMobility(EComponentMobility::Movable);
}
bool AByDoor::Setup(const TSharedPtr<FJsonObject>& J, UByWorld* W)
{
	World = W; Id = By::Str(J, TEXT("id"), TEXT("door")); FVector H; if (!By::Pos(J, TEXT("hinge"), H)) { UE_LOG(LogByGame, Warning, TEXT("BYDOOR %s has no hinge"), *Id); return false; }
	SetActorLocation(H); OpenTo = -By::Num(J, TEXT("open"), 95); Start = -By::Num(J, TEXT("start"), 0); Kind = By::Str(J, TEXT("kind"), TEXT("wood")); Weight = FMath::Clamp((float)By::Num(J, TEXT("weight"), 1), .2f, 4.f); AutoClose = By::Num(J, TEXT("autoclose"), 0); bBoth = By::Flag(J, TEXT("both"), false); bLocked = By::Flag(J, TEXT("locked"), false); { const FString Needs = By::Str(J, TEXT("needs")); bool bThere = Needs.IsEmpty(); bNeeds = !bThere; for (const ULevel* L : GetWorld()->GetLevels()) bThere |= L && L->bIsVisible && FPackageName::GetShortName(L->GetOutermost()->GetName()) == Needs; if (!bThere) { bLocked = true; UE_LOG(LogByGame, Display, TEXT("BYDOOR %s stays locked, level %s is not here"), *Id, *Needs); } } Pair = By::Str(J, TEXT("pair")); Prompt = By::Str(J, TEXT("prompt")); Bell = By::Str(J, TEXT("bell")); Reach = By::Num(J, TEXT("reach"), 1.7) * 100;
	if (By::Pos(J, TEXT("slide"), Slide)) OpenTo = 100;                                                     // sliding things count 0..100
	int32 Found = 0; auto Take = [&](const FString& N, USceneComponent* To) { UStaticMeshComponent* C = W->FindMesh(N, H); if (!C) { UE_LOG(LogByGame, Warning, TEXT("BYDOOR %s: no object '%s' in the level"), *Id, *N); ++W->Missing; return; }
		AActor* A = C->GetOwner(); if (A->GetRootComponent()) A->GetRootComponent()->SetMobility(EComponentMobility::Movable); C->SetMobility(EComponentMobility::Movable); C->SetCollisionObjectType(ECC_WorldDynamic); Leaf += C->Bounds.GetBox().ShiftBy(-H); A->AttachToComponent(To, FAttachmentTransformRules::KeepWorldTransform); ++Found; };
	for (const FString& N : By::Strings(J, TEXT("parts"))) Take(N, Swing);
	for (const FString& N : By::Strings(J, bLocked ? TEXT("ifopen") : TEXT("iflocked"))) if (UStaticMeshComponent* C = W->FindMesh(N, H)) { C->SetHiddenInGame(true); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); }      // a CLOSED sign hangs only on a door that stays shut, OPEN only on one that opens
	const FBox Main = Leaf; const TArray<TSharedPtr<FJsonValue>>* Hs;
	if (J->TryGetArrayField(TEXT("handles"), Hs)) for (const auto& V : *Hs)
	{
		const auto O = V->AsObject(); FVector P, Ax(0, 1, 0); if (!By::Pos(O, TEXT("pivot"), P)) continue; By::Dir(O, TEXT("axis"), Ax);
		USceneComponent* C = NewObject<USceneComponent>(this); C->SetMobility(EComponentMobility::Movable); C->SetupAttachment(Swing); C->RegisterComponent(); C->SetWorldLocation(P); Keep.Add(C); Handles.Add({C, Ax.GetSafeNormal(), (float)-By::Num(O, TEXT("turn"), 40)}); for (const FString& N : By::Strings(O, TEXT("parts"))) Take(N, C);
	}
	if (Main.IsValid) Leaf = Main; if (!Found) return false; const FVector S = Leaf.GetSize(); bWalkThrough = By::Flag(J, TEXT("walk"), S.Z > 80 && FMath::Max(S.X, S.Y) > 55); Angle = Target = Start; Place(); return true;
}
FVector AByDoor::Middle() const { return Swing->GetComponentTransform().TransformPosition(Leaf.GetCenter()); }
void AByDoor::Place()
{
	const float Show = Angle + Bounce; if (Slide.IsZero()) Swing->SetRelativeRotation(FRotator(0, Show, 0)); else Swing->SetRelativeLocation(Slide * Show / 100);
	for (FHandle& H : Handles) H.Pivot->SetRelativeRotation(FQuat(H.Axis, FMath::DegreesToRadians(H.Turn * HandleAmt)));
}
bool AByDoor::Touches(float A, const FVector& P, float R, float Half, float* Dist) const
{
	FVector L = P - GetActorLocation(); L = Slide.IsZero() ? FRotator(0, -A, 0).RotateVector(L) : L - Slide * A / 100; if (L.Z + Half < Leaf.Min.Z + 2 || L.Z - Half > Leaf.Max.Z - 2) { if (Dist) *Dist = 1e6; return false; }
	const float Dx = FMath::Max3(Leaf.Min.X - L.X, 0., L.X - Leaf.Max.X), Dy = FMath::Max3(Leaf.Min.Y - L.Y, 0., L.Y - Leaf.Max.Y), D = FMath::Sqrt(Dx * Dx + Dy * Dy); if (Dist) *Dist = D; return D < R;
}
void AByDoor::Sound(const TCHAR* Event, float Volume)
{
	UByWorld* W = World.Get(); if (!W) return; FString P = FString::Printf(TEXT("/Game/SOUND/Doors/S_door_%s_%s"), *Kind, Event); if (!By::Sounds(P).Num()) P = FString::Printf(TEXT("/Game/SOUND/Doors/S_door_wood_%s"), Event); W->PlayAt(P, Handles.Num() ? Handles[0].Pivot->GetComponentLocation() : Middle(), Volume);
}
/** where someone steps when the leaf comes towards them: back, and a little to the handle side, so that nobody ends up behind it */
FVector2D AByDoor::OutOfWay(float Sign) const { const FVector R = FRotator(0, Angle, 0).RotateVector((Leaf.GetCenter() * FVector(1, 1, 0)).GetSafeNormal()), N = FRotator(0, 90 * Sign, 0).RotateVector(R); return FVector2D(N + R * .4).GetSafeNormal(); }
/** the nearest free spot on this side where the swinging leaf stays half a metre from the body all the way, not behind the leaf. False = he already stands well, or there is none */
bool AByDoor::Clear(const AByWalker* Who, FVector& Goal) const
{
	static constexpr float Need = 50; const FVector P = Who->GetActorLocation(), H = GetActorLocation(), Al = (Leaf.GetCenter() * FVector(1, 1, 0)).GetSafeNormal(), Nn(-Al.Y, Al.X, 0); const float Off = Leaf.GetCenter() | Nn;
	auto Near = [&](const FVector& Q) { float M = 1e6; for (float K = 0; K < 1.01f; K += .08f) { float D; Touches(FMath::Lerp(Angle, Target, K), Q, 0, 88, &D); M = FMath::Min(M, D); } return M; };
	if (Near(P) >= Need) return false; const float Side = ((P - H) | Nn) - Off; FCollisionQueryParams Q(TEXT("ByClear"), false, Who); TArray<AActor*> Own; GetAttachedActors(Own); Q.AddIgnoredActors(Own); Q.AddIgnoredActor(this); double Best = 1e9;
	for (int32 a = 0; a < 24; ++a) for (float R = 12; R < 150; R += 12)
	{
		const FVector V = FRotator(0, a * 15, 0).Vector() * R, X = P + V; const float U = (X - H) | Al, D = ((X - H) | Nn) - Off; if (D * Side < 0 || U < -5) continue; const double Cost = R - .3 * (V | Al); if (Cost >= Best || Near(X) < Need) continue;
		if (GetWorld()->SweepTestByChannel(P, X, FQuat::Identity, ECC_Pawn, FCollisionShape::MakeCapsule(21, 62), Q)) continue; Best = Cost; Goal = X;
	}
	return Best < 1e8;
}
bool AByDoor::Crosses(const FVector& A, const FVector& B) const
{
	if (!Slide.IsZero()) return false; const FVector H = GetActorLocation(), C = Leaf.GetCenter(), Al = (C * FVector(1, 1, 0)).GetSafeNormal(), Nn(-Al.Y, Al.X, 0); const double a = ((A - H) | Nn) - (C | Nn), b = ((B - H) | Nn) - (C | Nn); if (a * b >= 0 || FMath::Abs(A.Z - H.Z - Leaf.Min.Z) > 110) return false;
	const double U = (FMath::Lerp(A, B, a / (a - b)) - H) | Al, Len = 2 * (C | Al); return U > -12 && U < Len + 12;
}
/** many door frames stand in a slot of the floor, a hand's breadth of nothing between two rooms. Closes it for feet, unseen, as high as the floor beside it */
void AByDoor::Sill()
{
	if (!bWalkThrough || !Slide.IsZero()) return; const FVector H = GetActorLocation(), C = Leaf.GetCenter(), Al = (C * FVector(1, 1, 0)).GetSafeNormal(), Nn(-Al.Y, Al.X, 0); const double Off = C | Nn, Len = 2 * (C | Al), Low = H.Z + Leaf.Min.Z; if (Len < 40) return;
	FCollisionQueryParams Q(TEXT("BySill"), true, this); TArray<AActor*> Own; GetAttachedActors(Own); Q.AddIgnoredActors(Own); static constexpr int32 N = 14; static constexpr double D = 4, None = -1e6; double Z[2 * N + 1];
	for (int32 i = 0; i <= 2 * N; ++i) { Z[i] = 1e6; for (const double U : {.2, .5, .8}) { FVector P = H + Al * (U * Len) + Nn * (Off + (i - N) * D); P.Z = Low; FHitResult R; Z[i] = FMath::Min(Z[i], GetWorld()->LineTraceSingleByChannel(R, P + FVector(0, 0, 40), P - FVector(0, 0, 70), ECC_Pawn, Q) ? R.ImpactPoint.Z : None); } }
	for (int32 i = 0; i < 2 * N; ++i) if (Z[i] > None && Z[i + 1] < Z[i] - 12) for (int32 k = i + 2; k <= FMath::Min(2 * N, i + 12); ++k)
	{
		if (Z[k] < Z[i] - 32) continue; bool bHole = true; for (int32 j = i + 1; j < k; ++j) bHole &= Z[j] < FMath::Min(Z[i], Z[k]) - 12; if (!bHole) break;
		const double Top = FMath::Max(Z[i], FMath::Min(Z[k], Z[i] + 20)); UBoxComponent* B = NewObject<UBoxComponent>(this); B->SetupAttachment(Hinge); B->SetBoxExtent(FVector(Len / 2 + 4, (k - i) * D / 2 + 1, 6)); B->SetCollisionObjectType(ECC_WorldStatic); B->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); B->SetCollisionResponseToAllChannels(ECR_Block); B->RegisterComponent();
		FVector P = H + Al * (Len / 2) + Nn * (Off + ((i + k) * .5 - N) * D); P.Z = Top - 6; B->SetWorldLocationAndRotation(P, Al.Rotation()); Keep.Add(B); UE_LOG(LogByGame, Display, TEXT("BYDOOR %s: closed a gap of %.0f cm in the floor at %s"), *Id, (k - i - 1) * D, *By::Say(P)); i = k - 1; break;
	}
}
/** is there a floor on both sides of the doorway, about as high as the threshold? */
bool AByDoor::Floor() const
{
	const FVector C = GetActorTransform().TransformPosition(Leaf.GetCenter()), S = Leaf.GetSize(), N = S.X < S.Y ? FVector(1, 0, 0) : FVector(0, 1, 0); const double Z = GetActorLocation().Z + Leaf.Min.Z; FCollisionQueryParams Q(TEXT("ByFloor"), true, this); TArray<AActor*> A; GetAttachedActors(A); Q.AddIgnoredActors(A); if (User.IsValid()) Q.AddIgnoredActor(User.Get());
	for (const double K : {-90., 90.}) { FHitResult H; const FVector P(C.X + N.X * K, C.Y + N.Y * K, Z + 45); if (!GetWorld()->LineTraceSingleByChannel(H, P, P - FVector(0, 0, 85), ECC_Pawn, Q)) { UE_LOG(LogByGame, Warning, TEXT("BYDOOR %s: no floor at %s, stays shut"), *Id, *By::Say(P)); return false; } }
	return true;
}
void AByDoor::Use(AByWalker* Who, bool bFromPair)
{
	User = Who; if (bNeeds && !bLocked && !IsOpen() && bWalkThrough && !Floor()) bLocked = true; if (bLocked) { Rattle = .45f; Sound(TEXT("locked")); return; }
	const bool bOpen = !IsOpen(); if (bOpen)
	{
		if (bBoth && Who && Slide.IsZero()) { const FVector C = Leaf.GetCenter(), P = Who->GetActorLocation() - GetActorLocation(); OpenTo = FMath::Abs(OpenTo) * ((C.X * P.Y - C.Y * P.X) > 0 ? -1.f : 1.f); }       // away from whoever opens it
		Target = OpenTo; OpenFor = 0; bRang = false; if (FMath::Abs(Angle) < 2 && Handles.Num()) { HandleT = 0; Sound(TEXT("handle")); } else HandleT = 1;
		if (FVector G; Who && bWalkThrough && Slide.IsZero() && Clear(Who, G)) { Who->StepTo(G, 1.9f); bAsked = true; }
		else if (Who && bWalkThrough && Slide.IsZero()) for (float K = .08f; K < 1; K += .06f) if (Touches(FMath::Lerp(Angle, Target, K), Who->GetActorLocation(), 27, 88))
		{	// it opens towards us: step back out of its way, as anyone would. Through normal walking, so never into a wall
			Who->StepAside(OutOfWay(FMath::Sign(Target - Angle)), .85f); break;
		}
	}
	else { Target = 0; HandleT = 1; }
	if (!bFromPair && !Pair.IsEmpty() && World.IsValid()) if (AByDoor* O = World->FindDoor(Pair)) if (O != this && O->IsOpen() != IsOpen()) O->Use(Who, true);
}
void AByDoor::Tick(float Dt)
{
	Super::Tick(Dt); if (!bSill) { bSill = true; Sill(); } Dt = FMath::Min(Dt, .05f); const bool bMoving = FMath::Abs(Target - Angle) > .02f; bool bShow = bMoving;
	if (HandleT >= 0 && HandleT < 1) { HandleT += Dt / .75f; HandleAmt = HandleT < .28f ? By::Ease(HandleT / .28f) : 1 - By::Ease((HandleT - .62f) / .38f); bShow = true; } else if (HandleAmt > 0) { HandleAmt = FMath::Max(0.f, HandleAmt - Dt * 5); bShow = true; }
	if (Rattle > 0) { Rattle -= Dt; HandleAmt = .35f * FMath::Abs(FMath::Sin(Rattle * 22)); bShow = true; if (Rattle <= 0) HandleAmt = 0; }
	if (FMath::Abs(Bounce) > .01f) { static constexpr float K = 9; Bounce *= FMath::Exp(-K * Dt); bShow = true; } else Bounce = 0;
	if (bMoving && !(HandleT >= 0 && HandleT < .30f))
	{
		const float Was = Angle, D = Target - Angle, Sg = FMath::Sign(D), Left = FMath::Abs(D), W = FMath::Sqrt(Weight); const bool bClosing = FMath::Abs(Target) < 1; const float Full = FMath::Max(20.f, FMath::Abs(OpenTo));
		// whoever came running stands closer now than when he reached for the handle (HOUSE, 25 Dec: squeezed for 6 s): asked again on the way, as long as nobody can be going through yet
		if ((AskT -= Dt) <= 0 && !bClosing && bWalkThrough && Slide.IsZero() && Openness() < .55f) for (TActorIterator<AByWalker> It(GetWorld()); It; ++It)
		{
			if (It->IsSeated() || It->Stepping()) continue; bool bHit = false; for (float K = 0; K < 1.01f && !bHit; K += .06f) bHit = Touches(FMath::Lerp(Angle, Target, K), It->GetActorLocation(), 30, 88);
			if (FVector G; bHit && Clear(*It, G)) { It->StepTo(G, 1.9f); bAsked = true; } AskT = .1f;
		}
		float Shy = 1; if (!bClosing && bWalkThrough) for (TActorIterator<AByWalker> It(GetWorld()); It; ++It) { float D0, D1; Touches(Angle, It->GetActorLocation(), 0, 88, &D0); Touches(Angle + Sg * 4, It->GetActorLocation(), 0, 88, &D1); if (D1 < D0) Shy = FMath::Min(Shy, FMath::Clamp((D1 - 24) / 30, .1f, 1.f)); }      // slowly when it comes near somebody
		const float VMax = Shy * (Slide.IsZero() ? 84.f : 130.f) / W * FMath::Clamp(Full / 90, .5f, 1.2f), Acc = 190 / Weight, Dec = 95 / W; float Want = FMath::Min(VMax, FMath::Sqrt(2 * Dec * Left)); Want = FMath::Max(Want, bClosing ? 26.f / W : 5.f);                             // the last bit falls into the latch
		if (Vel * Sg < 0) Vel = 0; if (FMath::Abs(Vel) < .5f && Left > Full * .5f && FMath::Abs(Was) < 3) Sound(TEXT("open")); Vel = Sg * FMath::Min(Want, FMath::Abs(Vel) + Acc * Dt); float Next = Angle + Vel * Dt; if ((Target - Next) * Sg < 0) Next = Target;
		bool bStop = false; for (TActorIterator<AByWalker> It(GetWorld()); It; ++It) { float D0, D1; const float Hh = It->GetCapsuleComponent()->GetScaledCapsuleHalfHeight(); Touches(Angle, It->GetActorLocation(), 0, Hh, &D0); if (Touches(Next, It->GetActorLocation(), 26.f, Hh, &D1) && D1 < D0 + .001f) { bStop = true; if (!It->IsSeated() && Blocked > .25f && Blocked < 2.5f && !bClosing) It->StepAside(OutOfWay(Sg), .2f); } }
		if (bStop) { Vel = 0; Blocked += Dt; if (bClosing && Blocked > 1.2f) { Target = OpenTo; OpenFor = 0; Blocked = 0; } }              // someone stands in it: open again, never shut on them
		else
		{
			Blocked = 0; Angle = Next; if (!bRang && !Bell.IsEmpty() && FMath::Abs(Angle) > 14 && !bClosing) { bRang = true; if (World.IsValid()) World->PlayAt(Bell, Middle() + FVector(0, 0, 90)); }
			if (FMath::Abs(Target - Angle) <= .02f) { Angle = Target; if (bClosing) { Sound(TEXT("close")); } else { Sound(TEXT("stop"), .6f); if (Slide.IsZero() && FMath::Abs(Vel) > 4) Bounce = -Sg * .7f; } Vel = 0; }
		}
	}
	if (bAsked && (Openness() > .75f || FMath::Abs(Target) < 1)) { bAsked = false; for (TActorIterator<AByWalker> It(GetWorld()); It; ++It) It->StepDone(); }      // open enough: go
	if (bShow) Place();
	if (AutoClose > 0 && IsOpen() && !bMoving) { bool bNear = false; for (TActorIterator<AByWalker> It(GetWorld()); It; ++It) bNear |= FVector::Dist2D(It->GetActorLocation(), Middle()) < 130 || FVector::Dist2D(It->GetActorLocation(), GetActorLocation()) < 120; OpenFor = bNear ? 0 : OpenFor + Dt; if (OpenFor > AutoClose) { Target = 0; HandleT = 1; } }
}
FVector AByDoor::AimPoint(const FVector& Eye, const FVector& Dir) const
{
	const FTransform T = Swing->GetComponentTransform(); const FVector E = T.InverseTransformPosition(Eye), D = T.InverseTransformVector(Dir); float Best = 1e9; FVector R = Leaf.GetCenter();
	for (float S = 20; S < 260; S += 8) { const FVector P = E + D * S, Q = Leaf.GetClosestPointTo(P); const float X = FVector::Dist(P, Q) + S * .02f; if (X < Best) { Best = X; R = Q; } } return T.TransformPosition(R);
}
