#include "ByLife.h"
#include "ByCommon.h"
#include "ByPlayer.h"
#include "ByWalker.h"
#include "ByWorld.h"
#include "Components/StaticMeshComponent.h"
#include "Engine/StaticMesh.h"
#include "Engine/World.h"
#include "Materials/MaterialInstanceDynamic.h"
#include "Misc/PackageName.h"
static UStaticMesh* LifeMesh(const FString& P) { return !P.IsEmpty() && FPackageName::DoesPackageExist(P) ? LoadObject<UStaticMesh>(nullptr, *(P + TEXT(".") + FPackageName::GetShortName(P))) : nullptr; }
bool UByLife::ShouldCreateSubsystem(UObject* O) const { const UWorld* W = Cast<UWorld>(O); return W && W->IsGameWorld(); }
void UByLife::OnWorldBeginPlay(UWorld& W)
{
	Super::OnWorldBeginPlay(W); UByWorld* B = W.GetSubsystem<UByWorld>(); int32 Lost = 0; const TArray<TSharedPtr<FJsonValue>>* A;
	for (const auto& J : By::LoadFolder(TEXT("life")))
	{
		if (J->TryGetArrayField(TEXT("flee"), A)) for (const auto& V : *A)
		{
			const auto O = V->AsObject(); FFlee F; By::Pos(O, TEXT("at"), F.At); F.Yaw = By::Num(O, TEXT("yaw"), 90); F.Near = By::Num(O, TEXT("near"), 10) * 100; F.Speed = By::Num(O, TEXT("speed"), 6) * 100; F.Back = By::Num(O, TEXT("back"), 240); F.bHide = By::Flag(O, TEXT("hide"), true); F.Sound = By::Str(O, TEXT("sound"));
			F.Path.Add(F.At); F.S.Add(0); const TArray<TSharedPtr<FJsonValue>>* Q; if (O->TryGetArrayField(TEXT("path"), Q)) for (const auto& P : *Q) { const FVector X = By::Pos(P->AsArray()); const double L = FVector::Dist(X, F.Path.Last()); if (L < 5) continue; F.S.Add(F.S.Last() + L); F.Path.Add(X); }
			for (const FString& N : By::Strings(O, TEXT("parts"))) if (UStaticMeshComponent* C = B ? B->FindMesh(N, F.At) : nullptr) { AActor* X = C->GetOwner(); C->SetMobility(EComponentMobility::Movable); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); F.A.Add(X); F.Home.Add(X->GetActorTransform()); for (int32 i = 0; i < C->GetNumMaterials(); ++i) F.M.Add(C->CreateDynamicMaterialInstance(i)); } else ++Lost;
			if (F.A.Num() && F.Path.Num() > 1) Fleers.Add(MoveTemp(F));
		}
		if (J->TryGetArrayField(TEXT("birds"), A)) for (const auto& V : *A)
		{
			const auto O = V->AsObject(); FBird F; F.Id = By::Str(O, TEXT("id")); UStaticMesh* M = LifeMesh(By::Str(O, TEXT("mesh"))); const TArray<TSharedPtr<FJsonValue>>* Q; if (!M || !O->TryGetArrayField(TEXT("perches"), Q)) { ++Lost; continue; }
			for (const auto& P : *Q) { const auto& N = P->AsArray(); if (N.Num() < 3) continue; F.Perch.Add({By::Pos(N), N.Num() > 3 ? (float)-N[3]->AsNumber() : 0.f, N.Num() > 4 ? (float)N[4]->AsNumber() * 100 : 0.f}); } if (!F.Perch.Num()) continue;
			F.Speed = By::Num(O, TEXT("speed"), 8) * 100; F.Flee = By::Num(O, TEXT("flee"), 3.2) * 100; F.FleeRun = By::Num(O, TEXT("fleeRun"), 6) * 100; F.Sound = By::Str(O, TEXT("sound")); if (O->TryGetArrayField(TEXT("flap"), Q) && Q->Num() > 1) { F.Hz = (*Q)[0]->AsNumber(); F.Deg = (*Q)[1]->AsNumber(); } if (O->TryGetArrayField(TEXT("stay"), Q) && Q->Num() > 1) { F.Stay0 = (*Q)[0]->AsNumber(); F.Stay1 = (*Q)[1]->AsNumber(); }
			AActor* X = W.SpawnActor<AActor>(); USceneComponent* R = NewObject<USceneComponent>(X); X->SetRootComponent(R); R->RegisterComponent();
			auto Part = [&](UStaticMesh* S, USceneComponent* To, const FVector& At) { UStaticMeshComponent* C = NewObject<UStaticMeshComponent>(X); C->SetupAttachment(To); C->SetRelativeLocation(At); C->SetStaticMesh(S); C->SetCollisionEnabled(ECollisionEnabled::NoCollision); C->RegisterComponent(); return C; };
			F.Sit = Part(M, R, FVector::ZeroVector); const TSharedPtr<FJsonObject>* L;
			if (O->TryGetObjectField(TEXT("fly"), L)) if (UStaticMesh* Bd = LifeMesh(By::Str(*L, TEXT("body"))))
			{
				F.Fly = Part(Bd, R, FVector::ZeroVector); FVector Sh(2, 0, 1), Wr(5, 0, 0); By::Pos(*L, TEXT("shoulder"), Sh); By::Pos(*L, TEXT("wrist"), Wr);
				for (int32 k = 0; k < 2; ++k) { const FVector Mi(k ? 1 : -1, 1, 1); UStaticMesh* Am = LifeMesh(By::Str(*L, k ? TEXT("arm_R") : TEXT("arm_L"))); UStaticMesh* Hd = LifeMesh(By::Str(*L, k ? TEXT("hand_R") : TEXT("hand_L"))); if (!Am) continue; F.Arm[k] = Part(Am, F.Fly.Get(), Sh * Mi); if (Hd) F.Hand[k] = Part(Hd, F.Arm[k].Get(), Wr * Mi); }
				F.Fly->SetVisibility(false, true);
			}
			F.A = X; F.At = FMath::RandHelper(F.Perch.Num()); for (const FBird& Y : Birds) if (Y.Perch[Y.At].P.Equals(F.Perch[F.At].P, 20)) F.At = (F.At + 1) % F.Perch.Num(); F.P = F.P0 = F.P1 = F.Perch[F.At].P; F.Yaw = F.Yaw0 = F.Yaw1 = F.Perch[F.At].Yaw; F.Left = FMath::FRandRange(F.Stay0, F.Stay1); X->SetActorLocationAndRotation(F.P, FRotator(0, F.Yaw + 90, 0)); Birds.Add(MoveTemp(F));
		}
	}
	if (Fleers.Num() || Birds.Num() || Lost) UE_LOG(LogByGame, Display, TEXT("BYLIFE %d birds, %d animals that flee, %d objects missing"), Birds.Num(), Fleers.Num(), Lost);
}
FVector UByLife::Floor(const FVector& P) const { FHitResult H; FCollisionQueryParams Q(TEXT("ByLife"), true); if (GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 9), P - FVector(0, 0, 14), ECC_Visibility, Q)) return FVector(P.X, P.Y, H.ImpactPoint.Z + 3.6); return P; }
void UByLife::Flee(FFlee& F, const FVector& Who, float Dt)
{
	if (F.State == 0) { if (FVector::Dist(Who, F.At) < F.Near) { F.State = 1; F.D = F.V = F.Turn = 0; if (UByWorld* B = GetWorld()->GetSubsystem<UByWorld>(); B && !F.Sound.IsEmpty()) B->PlayAt(F.Sound, F.At); } return; }
	if (F.State == 2) { F.T -= Dt; if (F.T < 0 && FVector::Dist(Who, F.At) > F.Near * 2.5f) { for (int32 i = 0; i < F.A.Num(); ++i) if (AActor* A = F.A[i].Get()) { A->SetActorTransform(F.Home[i]); A->SetActorHiddenInGame(false); } for (auto& M : F.M) if (M.IsValid()) M->SetScalarParameterValue(TEXT("fly"), 0); F.State = 0; } return; }
	F.V = FMath::Min(F.Speed, F.V + F.Speed * 1.6f * Dt); F.D += F.V * Dt; F.Turn = FMath::Min(1.f, F.Turn + Dt * 3); auto At = [&](double D) { int32 i = 1; while (i < F.S.Num() - 1 && F.S[i] < D) ++i; return FMath::Lerp(F.Path[i - 1], F.Path[i], FMath::Clamp((D - F.S[i - 1]) / (F.S[i] - F.S[i - 1]), 0., 1.)); };
	const double So = FMath::Min(60., F.S.Last() * .15); const FVector P = (At(F.D - So * .5) + At(F.D) * 2 + At(F.D + So * .5)) / 4 - (F.D < So ? (1 - F.D / So) * ((At(0) + At(0) * 2 + At(So * .5)) / 4 - F.At) : FVector::ZeroVector), Dir = At(F.D + So + 5) - At(F.D - So); const float Yaw = Dir.IsNearlyZero() ? -F.Yaw : Dir.Rotation().Yaw; const FTransform T = FTransform(-F.At) * FTransform(FRotator(0, FMath::FindDeltaAngleDegrees(-F.Yaw, Yaw) * By::Ease(F.Turn), 0), P);
	for (int32 i = 0; i < F.A.Num(); ++i) if (AActor* A = F.A[i].Get()) A->SetActorTransform(F.Home[i] * T); for (auto& M : F.M) if (M.IsValid()) M->SetScalarParameterValue(TEXT("fly"), F.Turn);
	if (F.D >= F.S.Last()) { F.State = 2; F.T = F.Back; if (F.bHide) for (auto& A : F.A) if (A.IsValid()) A->SetActorHiddenInGame(true); }
}
void UByLife::TakeOff(FBird& B, const FVector& Who, bool bScared)
{
	int32 Best = -1; double D = -1; for (int32 i = 0; i < B.Perch.Num(); ++i) { if (i == B.At) continue; bool bFree = true; for (const FBird& O : Birds) if (&O != &B && O.Perch[O.At].P.Equals(B.Perch[i].P, 25)) bFree = false; if (!bFree) continue; const double X = bScared ? FVector::Dist(B.Perch[i].P, Who) * FMath::FRandRange(.8f, 1.f) : FVector::Dist(B.Perch[i].P, Who) > B.FleeRun * 1.3 ? FMath::FRand() : -2; if (X > D) { D = X; Best = i; } }
	if (Best < 0) { B.Left = 6; return; } const FVector Away = ((B.P - Who) * FVector(1, 1, 0)).GetSafeNormal(), To = B.Perch[Best].P; const double L = FVector::Dist(B.P, To); B.At = Best; B.C[0] = B.P; B.C[3] = To; B.C[1] = B.P + Away * FMath::Min(180., L * .3) * (bScared ? 1 : .3) + (To - B.P) * .12 + FVector(0, 0, FMath::Min(220., 60 + L * .16)); B.C[2] = To + (B.P - To).GetSafeNormal2D() * FMath::Min(160., L * .25) + FVector(0, 0, FMath::Min(110., 25 + L * .06));
	B.Len = FMath::Max(50., (FVector::Dist(B.C[0], B.C[1]) + FVector::Dist(B.C[1], B.C[2]) + FVector::Dist(B.C[2], B.C[3]) + L) / 2); B.U = 0; B.Beat = 0; B.bFly = true; if (B.Fly.IsValid()) { B.Fly->SetVisibility(true, true); if (B.Sit.IsValid()) B.Sit->SetVisibility(false); } if (UByWorld* W = GetWorld()->GetSubsystem<UByWorld>(); W && !B.Sound.IsEmpty() && bScared) W->PlayAt(B.Sound, B.P);
}
void UByLife::Bird(FBird& B, const FVector& Who, float Speed, float Dt)
{
	AActor* A = B.A.Get(); if (!A) return; const double Far = FVector::Dist(Who, B.P); if (Far > 7000 && !B.bFly) return;
	if (B.bFly)
	{
		const float V = B.Speed * FMath::Clamp(FMath::Min(.45f + B.U * 5, .35f + (1 - B.U) * 5), .3f, 1.f); B.U = FMath::Min(1.f, B.U + V * Dt / B.Len); const float U = B.U, W = 1 - U; auto Bz = [&](float T) { const float S = 1 - T; return B.C[0] * (S * S * S) + B.C[1] * (3 * S * S * T) + B.C[2] * (3 * S * T * T) + B.C[3] * (T * T * T); }; (void)W;
		const FVector P = Bz(U), D = Bz(FMath::Min(1.f, U + .02f)) - Bz(FMath::Max(0.f, U - .02f)); B.Beat += Dt * B.Hz; const float Cy = FMath::Fmod(B.Beat, 7.5f); const bool bGlide = Cy > 5 && U > .15f && U < .8f; const float Wing = bGlide ? -8 : B.Deg * FMath::Sin(2 * PI * B.Beat), Tip = bGlide ? 0 : B.Deg * .55f * FMath::Sin(2 * PI * B.Beat - 1.1f), Fold = bGlide ? 62 : 0;
		B.P = P + FVector(0, 0, bGlide ? -1.5f * (Cy - 5) : 0); B.Yaw = D.Rotation().Yaw; const float Pitch = FMath::Clamp((float)D.Rotation().Pitch, -35.f, 45.f) + 25 * By::SS(.88f, 1, U); A->SetActorLocationAndRotation(B.P, FRotator(0, B.Yaw + 90, 0).Quaternion() * FQuat(FVector(1, 0, 0), -FMath::DegreesToRadians(Pitch)));      // the models look along -Y
		for (int32 k = 0; k < 2; ++k) { const float S = k ? 1 : -1; if (B.Arm[k].IsValid()) B.Arm[k]->SetRelativeRotation(FQuat(FVector(0, 0, 1), FMath::DegreesToRadians(S * Fold)) * FQuat(FVector(0, 1, 0), -FMath::DegreesToRadians(S * Wing))); if (B.Hand[k].IsValid()) B.Hand[k]->SetRelativeRotation(FQuat(FVector(0, 0, 1), FMath::DegreesToRadians(S * Fold * .8f)) * FQuat(FVector(0, 1, 0), -FMath::DegreesToRadians(S * Tip))); }
		if (B.U >= 1) { B.bFly = false; B.Yaw = B.Yaw0 = B.Yaw1 = B.Perch[B.At].R > 5 ? B.Yaw : B.Perch[B.At].Yaw; B.P0 = B.P1 = B.P = B.Perch[B.At].P; B.Move = 1; B.Next = .6f; B.Left = FMath::FRandRange(B.Stay0, B.Stay1); if (B.Fly.IsValid()) { B.Fly->SetVisibility(false, true); if (B.Sit.IsValid()) B.Sit->SetVisibility(true); } A->SetActorLocationAndRotation(B.P, FRotator(0, B.Yaw + 90, 0)); }
		return;
	}
	if (Far < (Speed > 250 ? B.FleeRun : B.Flee)) { TakeOff(B, Who, true); if (B.bFly) return; } B.Left -= Dt; if (B.Left < 0) { TakeOff(B, Who, false); if (B.bFly) return; }
	const FPerch& Q = B.Perch[B.At]; if (B.Move >= 1)
	{
		B.Next -= Dt; if (B.Next > 0) return; B.Move = 0; B.P0 = B.P1 = B.P; B.Yaw0 = B.Yaw; const bool bHop = Q.R > 5 && FMath::FRand() < .6f; B.Yaw1 = B.Yaw + FMath::FRandRange(-60.f, 60.f); B.Next = FMath::FRand() < .45f ? FMath::FRandRange(.12f, .35f) : FMath::FRandRange(.7f, 3.5f);
		if (bHop) { if (FVector::Dist2D(B.P, Q.P) > Q.R * .8f) B.Yaw1 = (Q.P - B.P).Rotation().Yaw + FMath::FRandRange(-35.f, 35.f); B.P1 = Floor(B.P + FRotator(0, B.Yaw1, 0).Vector() * FMath::FRandRange(6.f, 12.f)); }
	}
	B.Move = FMath::Min(1.f, B.Move + Dt / (B.P1.Equals(B.P0, .5) ? .09f : .14f)); const float S = By::SS(0, 1, B.Move); B.P = FMath::Lerp(B.P0, B.P1, S); B.Yaw = B.Yaw0 + FMath::FindDeltaAngleDegrees(B.Yaw0, B.Yaw1) * S; A->SetActorLocationAndRotation(B.P + FVector(0, 0, B.P1.Equals(B.P0, .5) ? 0 : 3.2f * FMath::Sin(PI * B.Move)), FRotator(0, B.Yaw + 90, 0));
}
void UByLife::Tick(float Dt)
{
	Super::Tick(Dt); if (!Fleers.Num() && !Birds.Num()) return; const APlayerController* C = GetWorld()->GetFirstPlayerController(); const AByWalker* W = C ? Cast<AByWalker>(C->GetPawn()) : nullptr; FVector Who = FVector::ZeroVector; float Speed = 0; if (C && C->PlayerCameraManager) Who = C->PlayerCameraManager->GetCameraLocation(); if (W && !W->IsHidden()) Speed = W->Speed(); Dt = FMath::Min(Dt, .05f);
	for (FFlee& F : Fleers) Flee(F, Who, Dt); for (FBird& B : Birds) Bird(B, Who, Speed, Dt);
}
