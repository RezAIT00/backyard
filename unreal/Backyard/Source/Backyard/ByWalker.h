#pragma once
#include "CoreMinimal.h"
#include "Engine/World.h"
#include "GameFramework/Character.h"
#include "ByWalker.generated.h"
class AByBody; class UCameraComponent; class USoundBase; class UMaterialInterface;
/** foot: 0 left, 1 right. Where = sole on the ground. */
DECLARE_MULTICAST_DELEGATE_FourParams(FByOnStep, int32 /*Foot*/, const FVector& /*Where*/, const FString& /*Surface*/, bool /*bRun*/);
struct FBySeat { FVector Eye = FVector::ZeroVector; float Yaw = 0, Pitch = 0; FVector Stand = FVector::ZeroVector; bool bStand = false; };
/** The person. Capsule 0.48 m wide, 1.76 m tall, eyes at 1.68 m. Movement is the engine's character movement, the head is the film's: neck pivot, two rises per stride, one sway per stride, breath, drift. */
UCLASS() class AByWalker : public ACharacter
{
	GENERATED_BODY()
public:
	AByWalker(const FObjectInitializer& O);
	virtual void BeginPlay() override;
	virtual void Tick(float Dt) override;
	virtual void CalcCamera(float Dt, FMinimalViewInfo& Out) override;
	virtual void MoveBlockedBy(const FHitResult& Impact) override { LastBlock = Impact; LastBlockTime = GetWorld()->GetTimeSeconds(); }
	virtual void Landed(const FHitResult& Hit) override;
	/** Call once per frame before movement. World = wanted direction on the ground, length 0..1 */
	void Drive(FVector2D World, bool bRun, bool bCrouch, float Dt);
	void Hop();
	void PlaceAt(const FVector& Feet, float Yaw, float Pitch = 0);
	void SitDown(const FBySeat& S, bool bInstant); void StandUp();
	bool IsSeated() const { return bSeated; } bool SeatBusy() const { return bSeated ? Sit < 1 : Sit > 0; }
	FVector Feet() const; float Speed() const { return GetVelocity().Size2D(); }
	/** a door swings towards us: walk back a little by ourselves */
	void StepAside(const FVector2D& Dir, float Seconds) { AsideDir = Dir; AsideTime = Seconds; bAsideGoal = false; }
	/** the same, but to this very spot */
	void StepTo(const FVector& Goal, float Seconds) { AsideGoal = Goal; AsideTime = Seconds; bAsideGoal = true; AsideBack = FVector2D(Goal - GetActorLocation()).GetSafeNormal(); }
	bool Stepping() const { return AsideTime > 0; } void StepDone() { AsideTime = 0; }
	void ResetHead() { bHeadInit = false; }
	FVector EyePos() const { return ViewPos; } FRotator EyeRot() const { return ViewRot; }
	/** settings */
	float HeadAmount = 1, Fov = 78; bool bGravityOff = false, bShowBody = true;
	/** state others read */
	double Walked = 0; FHitResult LastBlock; double LastBlockTime = -9; FByOnStep OnStep; float Phase = 0; int32 Steps = 0; FBySeat Seat; float RunTime = 0, BodyYaw = 0, SmoothZ = 0;
private:
	void Head(float Dt); void Step(bool bLast); float Noise(int32 Seed, float T) const;
	UPROPERTY() TObjectPtr<UCameraComponent> Cam; UPROPERTY() TObjectPtr<AByBody> Body; float CrouchAmt = 0;
	bool bHeadInit = false, bSeated = false, bWasFalling = false; uint64 HeadFrame = 0; FVector LastFeet = FVector::ZeroVector, ViewPos = FVector::ZeroVector; FRotator ViewRot = FRotator::ZeroRotator;
	bool bLanded = false; float Zs[3] = {0, 0, 0}, AirMix = 0, AirT = 0, EyeVz = 0, Knee = 0, KneeV = 0, Eye1 = 168, Eye2 = 168, V = 0, Moving = 0, RunMix = 0, YawRate = 0, LastYaw = 0, StepKick = 1, Sit = 0, Clock = 0, SinceStep = 9, StepStrength = 0; FVector2D AsideDir = FVector2D::ZeroVector, AsideBack = FVector2D::ZeroVector; float AsideTime = 0; FVector AsideGoal = FVector::ZeroVector; bool bAsideGoal = false; int32 LastSound[4] = {-1, -1, -1, -1};
};
