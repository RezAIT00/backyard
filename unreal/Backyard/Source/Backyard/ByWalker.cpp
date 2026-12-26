#include "ByWalker.h"
#include "ByBody.h"
#include "ByCommon.h"
#include "ByWorld.h"
#include "Camera/CameraComponent.h"
#include "Components/CapsuleComponent.h"
#include "Components/SkeletalMeshComponent.h"
#include "Engine/World.h"
#include "Misc/CommandLine.h"
#include "GameFramework/CharacterMovementComponent.h"
#include "Kismet/GameplayStatics.h"
#include "Sound/SoundBase.h"
static constexpr float Rad = 24, Tall = 88, Low = 56;                               // capsule radius and half heights, cm
static constexpr float NeckF = 8.5f, NeckU = 12.5f;                                 // eye in front of and above the pivot in the neck, from the film
AByWalker::AByWalker(const FObjectInitializer& O) : Super(O)
{
	PrimaryActorTick.bCanEverTick = true; bUseControllerRotationYaw = bUseControllerRotationPitch = bUseControllerRotationRoll = false;
	GetCapsuleComponent()->InitCapsuleSize(Rad, Tall); GetCapsuleComponent()->SetCollisionResponseToChannel(ECC_Camera, ECR_Ignore);
	Cam = CreateDefaultSubobject<UCameraComponent>(TEXT("Eye")); Cam->SetupAttachment(GetCapsuleComponent()); Cam->bConstrainAspectRatio = false; Cam->SetFieldOfView(78);
	UCharacterMovementComponent* M = GetCharacterMovement(); M->MaxWalkSpeed = 145; M->MaxWalkSpeedCrouched = 80; M->MaxAcceleration = 420; M->GroundFriction = 8; M->bUseSeparateBrakingFriction = true; M->BrakingFriction = 0; M->BrakingDecelerationWalking = 430; M->BrakingDecelerationFalling = 60; M->AirControl = .15f; M->GravityScale = 1;
	M->MaxStepHeight = 32; M->SetWalkableFloorAngle(47); M->bUseFlatBaseForFloorChecks = true; M->bCanWalkOffLedgesWhenCrouching = true; M->JumpZVelocity = 225; M->NavAgentProps.bCanCrouch = true; M->SetCrouchedHalfHeight(Low); M->bMaintainHorizontalGroundVelocity = true; M->bEnablePhysicsInteraction = false; M->MaxSimulationTimeStep = .034f; M->MaxSimulationIterations = 8; M->bOrientRotationToMovement = false;
	JumpMaxHoldTime = 0;
}
void AByWalker::BeginPlay() { Super::BeginPlay(); LastFeet = Feet(); SmoothZ = Zs[0] = Zs[1] = Zs[2] = LastFeet.Z;
	if (!By::Serving() && !FCString::Stristr(FCommandLine::Get(), TEXT("-ByShots")) && !FCString::Stristr(FCommandLine::Get(), TEXT("-ByNoBody"))) { FActorSpawnParameters S; S.Owner = this; S.SpawnCollisionHandlingOverride = ESpawnActorCollisionHandlingMethod::AlwaysSpawn; Body = GetWorld()->SpawnActor<AByBody>(S); if (Body && !Body->Load()) { Body->Destroy(); Body = nullptr; } }
}
FVector AByWalker::Feet() const { const UCharacterMovementComponent* M = GetCharacterMovement(); const float Gap = M->IsMovingOnGround() && M->CurrentFloor.IsWalkableFloor() ? FMath::Clamp(M->CurrentFloor.GetDistanceToFloor(), 0.f, 4.f) : 0; return GetActorLocation() - FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + Gap); }     // the engine keeps the capsule 2 cm above the floor
void AByWalker::PlaceAt(const FVector& F, float Yaw, float Pitch)
{
	if (bGravityOff) { FHitResult H; FCollisionQueryParams Q(TEXT("ByLand"), true, this); if (GetWorld()->LineTraceSingleByChannel(H, F + FVector(0, 0, 50), F - FVector(0, 0, 100), ECC_Pawn, Q)) bGravityOff = false; }      // the map had no ground at its start, but here is some: walk again. It used to float for good (YARD, 25 Dec)
	bSeated = false; Sit = 0; GetCharacterMovement()->StopMovementImmediately(); if (IsCrouched()) UnCrouch(); SetActorLocation(F + FVector(0, 0, GetCapsuleComponent()->GetScaledCapsuleHalfHeight() + 2), false, nullptr, ETeleportType::ResetPhysics);
	if (Body) Body->Restart(); if (Controller) Controller->SetControlRotation(FRotator(Pitch, Yaw, 0)); GetCharacterMovement()->SetMovementMode(bGravityOff ? MOVE_Flying : MOVE_Walking); bHeadInit = false;
}
void AByWalker::Hop() { if (!bSeated && Sit <= 0 && !IsCrouched()) Jump(); }
void AByWalker::Drive(FVector2D W, bool bRun, bool bCrouch, float Dt)
{
	UCharacterMovementComponent* M = GetCharacterMovement(); float K = W.Size(); if (K > 1) { W /= K; K = 1; }
	if (bSeated || Sit > 0) { M->StopMovementImmediately(); return; }
	if (AsideTime > 0 && bAsideGoal) { const FVector2D G(AsideGoal - GetActorLocation()); const float L = G.Size(); AsideTime -= Dt; if (L < 4 || (G | AsideBack) <= 0) { if ((W | AsideBack) < 0) { W = FVector2D::ZeroVector; K = 0; } }      // stands well: waits there for the leaf, may go anywhere but back into it
		else { AsideDir = G / L; if (K < .2f || (W | AsideDir) < 0) { K = FMath::Clamp(.3f + L / 45, .35f, 1.f); W = AsideDir * K; bRun = false; } } }
	else if (AsideTime > 0) { AsideTime -= Dt; if (K < .2f || (W | AsideDir) < 0) { W = AsideDir.GetSafeNormal() * .62f; K = .62f; bRun = false; } }
	const float Yaw = GetControlRotation().Yaw; const FVector2D F(FMath::Cos(FMath::DegreesToRadians(Yaw)), FMath::Sin(FMath::DegreesToRadians(Yaw))); const float Fwd = K > .01f ? (W | F) / K : 1;
	const float Way = Fwd > .3f ? 1 : FMath::GetMappedRangeValueClamped(FVector2D(-1, .3), FVector2D(.72, 1), Fwd);                       // people walk slower sideways and backwards
	const UByWorld* Wd = GetWorld()->GetSubsystem<UByWorld>(); const FVector Ft = Feet(); const float Deep = Wd ? (float)FMath::Clamp(Wd->WaterAt(Ft) - Ft.Z, 0., 120.) : 0;                                     // wading: slower the deeper it gets
	const bool Runs = bRun && Fwd > -.2f && !bCrouch && Deep < 45; const float Top = (Runs ? 420.f : 145.f) * Way * FMath::Max(K, .25f) * (1 - .62f * By::SS(4, 85, Deep));
	if (bCrouch != IsCrouched()) { if (bCrouch) Crouch(); else UnCrouch(); }
	M->MaxWalkSpeed = Top; M->MaxWalkSpeedCrouched = 80 * Way; const float S = Speed(); M->MaxAcceleration = FMath::GetMappedRangeValueClamped(FVector2D(0, 60), FVector2D(260, Runs ? 560 : 430), S); M->BrakingDecelerationWalking = FMath::GetMappedRangeValueClamped(FVector2D(120, 420), FVector2D(400, 620), S); M->BrakingDecelerationFlying = 600; M->MaxFlySpeed = Top * 2;
	if (K > .01f) AddMovementInput(FVector(W.X, W.Y, 0) / K, 1.f);
}
void AByWalker::Landed(const FHitResult& H) { Super::Landed(H); const float Vz = FMath::Min(FMath::Abs(GetCharacterMovement()->Velocity.Z), 700.f); if (Vz > 90) { bLanded = true; StepStrength = FMath::Clamp(Vz / 320, .5f, 1.6f); Step(false); } }
void AByWalker::SitDown(const FBySeat& S, bool bInstant)
{
	Seat = S; bSeated = true; Sit = bInstant ? 1 : FMath::Max(Sit, .001f); if (IsCrouched()) UnCrouch(); GetCharacterMovement()->StopMovementImmediately(); GetCharacterMovement()->DisableMovement(); GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryOnly);
	if (S.bStand && bInstant) { SetActorLocation(S.Stand + FVector(0, 0, Tall + 2), false, nullptr, ETeleportType::ResetPhysics); bHeadInit = false; }
	if (Controller) Controller->SetControlRotation(bInstant ? FRotator(S.Pitch, S.Yaw, 0) : Controller->GetControlRotation());
}
void AByWalker::StandUp()
{
	if (!bSeated) return; bSeated = false; Sit = FMath::Min(Sit, 1.f); FVector Stand = Seat.bStand ? Seat.Stand : Feet(); FHitResult H; FCollisionQueryParams Q; Q.AddIgnoredActor(this);
	if (GetWorld()->LineTraceSingleByChannel(H, Stand + FVector(0, 0, 90), Stand - FVector(0, 0, 90), ECC_Pawn, Q)) Stand.Z = H.ImpactPoint.Z;
	SetActorLocation(Stand + FVector(0, 0, Tall + 2), false, nullptr, ETeleportType::ResetPhysics); GetCapsuleComponent()->SetCollisionEnabled(ECollisionEnabled::QueryAndPhysics); GetCharacterMovement()->SetMovementMode(MOVE_Walking); LastFeet = Feet(); SmoothZ = Zs[0] = Zs[1] = Zs[2] = Stand.Z;
}
void AByWalker::Tick(float Dt)
{
	Super::Tick(Dt); if (bSeated) Sit = FMath::Min(1.f, Sit + Dt / 1.5f); else if (Sit > 0) Sit = FMath::Max(0.f, Sit - Dt / 1.7f);
	RunTime = Speed() > 250 ? RunTime + Dt : FMath::Max(0.f, RunTime - Dt * 2);
}
float AByWalker::Noise(int32 S, float T) const
{
	static const float F[8] = {.061f, .097f, .143f, .211f, .307f, .443f, .631f, .887f}; float Y = 0;                       // slow drift, more in the low tones, about unit rms
	for (int32 i = 0; i < 8; ++i) Y += FMath::Pow(F[i] / .06f, -.65f) * FMath::Sin(2 * PI * F[i] * (1 + .013f * S) * T + S * 1.7f + i * 2.399f * (S + 1)); return Y * .78f;
}
void AByWalker::Step(bool bLast)
{
	++Steps; const int32 Foot = Steps & 1; const bool bRun = V > 270; const FVector2D Vel(GetVelocity()); const FVector2D D = Vel.Size() > 20 ? Vel.GetSafeNormal() : FVector2D(FMath::Cos(FMath::DegreesToRadians(BodyYaw)), FMath::Sin(FMath::DegreesToRadians(BodyYaw))); const float Side = (Foot ? 1.f : -1.f) * (bRun ? 5 : 8);
	const FVector At = Feet() + FVector(D.X, D.Y, 0) * FMath::Min(V * .10f, 30.f) + FVector(-D.Y, D.X, 0) * Side; FVector Where = At; UByWorld* W = GetWorld()->GetSubsystem<UByWorld>(); if (!W) return; const FString Surf = W->SurfaceAt(At, this, Where);
	StepKick = FMath::FRandRange(.84f, 1.16f); SinceStep = 0; if (StepStrength <= 0) StepStrength = bLast ? .45f : FMath::Clamp(V / (bRun ? 420.f : 145.f), .35f, 1.15f); OnStep.Broadcast(Foot, Where, Surf, bRun);
	USoundBase* S = W->StepSound(Surf, bRun, Foot, LastSound[bRun]); const float Db = FMath::FRandRange(-2.f, 2.f) + 14 * FMath::LogX(10.f, FMath::Max(StepStrength, .1f)) - (IsCrouched() ? 7 : 0);
	if (S) UGameplayStatics::PlaySoundAtLocation(this, S, Where + FVector(0, 0, 3), FRotator::ZeroRotator, FMath::Pow(10.f, Db / 20), FMath::FRandRange(.96f, 1.04f), 0, W->NearAttenuation()); StepStrength = 0;
	if (Steps % 2 == 0) if (USoundBase* C = By::PickSound(TEXT("/Game/SOUND/Body/S_cloth_walk"), LastSound[2])) UGameplayStatics::PlaySound2D(this, C, bRun ? .5f : .25f, FMath::FRandRange(.95f, 1.05f));
	if (RunTime > 20 && Steps % 4 == 0) if (USoundBase* B = By::PickSound(TEXT("/Game/SOUND/Body/S_breath_run"), LastSound[3])) UGameplayStatics::PlaySound2D(this, B, FMath::Min(1.f, (RunTime - 20) / 15) * .5f);
}
void AByWalker::Head(float Dt)
{
	Dt = FMath::Min(Dt, .1f); const FVector F = Feet(); UCharacterMovementComponent* M = GetCharacterMovement(); const FRotator Con = GetControlRotation().GetNormalized();
	if (!bHeadInit) { bHeadInit = true; LastFeet = F; SmoothZ = Zs[0] = Zs[1] = Zs[2] = F.Z; AirMix = AirT = EyeVz = Knee = KneeV = 0; bLanded = false; V = 0; LastYaw = Con.Yaw; BodyYaw = Con.Yaw; YawRate = 0; }
	const float Gone = FVector2D(F - LastFeet).Size(); const bool Air = M->IsFalling(); if (Gone < 100) { Walked += Gone; }
	const float Now = Dt > 1e-4f && Gone < 100 ? Gone / Dt : V; if (Dt > 1e-4f) V += (Now - V) * By::Lag(Dt, .06f);
	// height: stairs and kerbs become one smooth rise, spread over the stride. Four soft filters in a row: no kink, not even in the acceleration. In a real fall the eye follows faster
	if (bLanded) { bLanded = false; Knee += SmoothZ - F.Z; KneeV += EyeVz; EyeVz = AirMix = 0; SmoothZ = Zs[0] = Zs[1] = Zs[2] = F.Z; }      // the feet stop, the head does not: the knees take over its speed and brake it within a tenth of a second
	for (int32 k = 0; k < 2; ++k) { const float X = Knee, D = Dt / 2; KneeV += (-150 * X * (X < 0 ? 1 + FMath::Square(X / 30) : 1) - FMath::Lerp(10.f, 24.f, FMath::Clamp(KneeV / 40 + .5f, 0.f, 1.f)) * KneeV) * D; Knee = FMath::Clamp(Knee + KneeV * D, -45.f, 45.f); }
	const float ZWas = SmoothZ; AirT = Air ? AirT + Dt : 0; AirMix += (By::SS(.10f, .35f, AirT) - AirMix) * By::Lag(Dt, .05f); if (Dt > 0) { const float K = By::Lag(Dt, FMath::Lerp(.045f, .012f, AirMix)); float Src = F.Z; for (float& Z : Zs) { Z = FMath::Clamp(Z + (Src - Z) * K, F.Z - 45, F.Z + 45); Src = Z; } SmoothZ = FMath::Clamp(SmoothZ + (Src - SmoothZ) * K, F.Z - 45, F.Z + 45); EyeVz = (SmoothZ - ZWas) / Dt; }
	const float WantEye = IsCrouched() ? 104 : 168; Eye1 += (WantEye - Eye1) * By::Lag(Dt, .09f); Eye2 += (Eye1 - Eye2) * By::Lag(Dt, .09f);
	// steps: cadence rises slowly with speed, the rest is step length. 1.45 m/s = 0.73 m, 4.2 m/s = 1.45 m
	const float Mps = V / 100, Hz = FMath::Max(1.15f, Mps < 2.2f ? 1.24f + .52f * Mps : 2.384f + .255f * (Mps - 2.2f)) * (IsCrouched() ? 1.15f : 1); const float Was = Phase; const bool Go = Mps > .22f && !Air && !bSeated;
	Moving += ((Go ? 1.f : 0.f) - Moving) * By::Lag(Dt, Go ? .10f : .16f); RunMix += (By::SS(1.9f, 3.1f, Mps) - RunMix) * By::Lag(Dt, .18f); SinceStep += Dt;
	if (Go) { if (Moving < .06f && SinceStep > .6f) Phase = FMath::FloorToFloat(Phase) + .55f; Phase += Hz * Dt * FMath::Clamp(Mps / .5f, .5f, 1.f); if (FMath::FloorToInt(Phase) != FMath::FloorToInt(Was)) Step(false); }
	else if (Moving > .35f && !Air && !bSeated && Mps < .2f && SinceStep > .28f && FMath::Frac(Phase) > .25f) { Phase = FMath::FloorToFloat(Phase) + 1.001f; Step(true); }                         // the closing step when stopping
	const float U = FMath::Frac(Phase), Len = Mps / Hz, Sd = (Steps & 1) ? 1.f : -1.f, A = HeadAmount;                         // U = 0 at contact, Sd = side of the standing foot
	const float WalkPP = FMath::Min(4.4f, 100 * .64f * Len * Len / 7.2f) * .70f, RunPP = 5.2f * FMath::Clamp(Mps / 4.2f, .5f, 1.1f);                                                     // rise and fall in cm, the film's formula
	const float BobW = WalkPP * (FMath::Square(FMath::Sin(PI * FMath::Frac(U - .06f + 1))) - .5f), BobR = -RunPP * .5f * FMath::Cos(2 * PI * (U - .16f));                                    // walking: high over the leg. running: low over the leg, high in the air
	const float Bob = FMath::Lerp(BobW, BobR, RunMix) * StepKick * Moving, Sway = Sd * FMath::Sin(PI * U) * FMath::Lerp(1.45f, .8f, RunMix) * Moving, Surge = .6f * FMath::Sin(2 * PI * U) * FMath::Min(1.3f, Len / .55f) * Moving;
	const float E = FMath::Max(0.f, SinceStep - .015f), Thud = -(.17f + .30f * RunMix) * StepKick * FMath::Sin(2 * PI * 6 * E) * FMath::Exp(-E / .07f) * FMath::Min(1.f, Mps / .8f + .2f);
	Clock += Dt; const float Still = 1 - FMath::Clamp(Mps / .35f, 0.f, 1.f), Nw = (.35f + .65f * Still) * (bSeated ? .4f : 1.f), Breath = FMath::Sin(2 * PI * (.24f + .12f * FMath::Min(1.f, RunTime / 25)) * Clock), Ap = .42f * Noise(1, Clock) * Nw, Ml = .34f * Noise(2, Clock) * Nw;
	const float Yr = Dt > 1e-4f ? FMath::FindDeltaAngleDegrees(LastYaw, (float)Con.Yaw) / Dt : 0; LastYaw = Con.Yaw; YawRate += (FMath::Clamp(Yr, -220.f, 220.f) - YawRate) * By::Lag(Dt, .14f);
	const float Off = FMath::FindDeltaAngleDegrees(BodyYaw, (float)Con.Yaw); if (V > 30) { BodyYaw += Off * By::Lag(Dt, .16f); } else if (FMath::Abs(Off) > 35) BodyYaw += (Off - 35 * FMath::Sign(Off)) * By::Lag(Dt, .12f);
	// the neck pivot, then the eye in front of it: looking down moves the eye 6 cm forward and 8 cm lower, as in life
	const FRotator Yw(0, Con.Yaw, 0); const FVector Fw = Yw.Vector(), Rt = FRotationMatrix(Yw).GetScaledAxis(EAxis::Y); const float Lean = 2.2f * RunMix * Moving; FVector N = FVector(F.X, F.Y, SmoothZ + Eye2 - NeckU) - Fw * NeckF * .35f;
	N += Rt * (Sway + Ml) * A + Fw * (Surge + Ap + Lean) * A; N.Z += (Bob + Thud + Breath * (.21f + .3f * FMath::Min(1.f, RunTime / 25)) - 1.6f * FMath::Min(1.f, Mps / 1.45f) * Moving) * A + Knee;
	FVector Eye = N + FRotator(Con.Pitch * .84f, Con.Yaw, 0).RotateVector(FVector(NeckF, 0, NeckU));
	FRotator R(Con.Pitch + (.20f * Noise(5, Clock) * Nw + .10f * Breath * Still - Bob * .07f) * A, Con.Yaw + (.24f * Noise(4, Clock) * Nw + Sway * .09f * Moving) * A, (FMath::Clamp(YawRate * .013f, -1.3f, 1.3f) - Sd * FMath::Sin(PI * U) * .40f * Moving * FMath::Min(1.f, Len / .5f) + .42f * Noise(6, Clock) * Nw) * A);
	if (Sit > 0)
	{	// sitting down and getting up: the head leads forward, then rises
		const float Hs = bSeated ? By::Ease(FMath::Pow(Sit, .85f)) : 1 - By::Ease(FMath::Pow(1 - Sit, .80f)), Vs = bSeated ? By::Ease(FMath::Pow(Sit, 1.15f)) : 1 - By::Ease(FMath::Pow(1 - Sit, 1.35f));
		const FVector Pivot = Seat.Eye - FRotator(0, Con.Yaw, 0).RotateVector(FVector(NeckF, 0, NeckU)), SE = Pivot + FRotator(Con.Pitch * .84f, Con.Yaw, 0).RotateVector(FVector(NeckF, 0, NeckU)) + FVector(0, 0, Breath * .2f * A) + (Rt * Ml + Fw * Ap) * .4f * A;
		Eye = FVector(FMath::Lerp(Eye.X, SE.X, Hs), FMath::Lerp(Eye.Y, SE.Y, Hs), FMath::Lerp(Eye.Z, SE.Z, Vs));
	}
	ViewPos = Eye; ViewRot = R; LastFeet = F;
	if (Body)
	{
		Body->SetActorHiddenInGame(!bShowBody || IsHidden()); CrouchAmt += ((IsCrouched() ? 1.f : 0.f) - CrouchAmt) * By::Lag(Dt, .14f); if (!bShowBody) return; FByPose P; P.Feet = FVector(F.X, F.Y, F.Z); P.Neck = Eye - FRotator(Con.Pitch * .84f, Con.Yaw, 0).RotateVector(FVector(NeckF, 0, NeckU)); P.Vel = FVector2D(GetVelocity()); P.Yaw = BodyYaw; P.Phase = Phase; P.Moving = Moving; P.Run = RunMix; P.Len = FMath::Clamp(Len * 100, 20.f, 160.f); P.Crouch = CrouchAmt; P.Sit = bSeated ? Sit : FMath::Max(0.f, Sit); P.SitYaw = Seat.Yaw; P.Dt = Dt; P.Pitch = Con.Pitch; P.Steps = Steps; P.bAir = Air; Body->Pose(P);
	}
}
void AByWalker::CalcCamera(float Dt, FMinimalViewInfo& Out)
{
	if (HeadFrame != GFrameCounter) { HeadFrame = GFrameCounter; Head(GetWorld()->IsPaused() ? 0 : GetWorld()->GetDeltaSeconds()); }
	Cam->SetFieldOfView(Fov); Cam->GetCameraView(Dt, Out); Out.Location = ViewPos; Out.Rotation = ViewRot; Out.FOV = Fov;
}
