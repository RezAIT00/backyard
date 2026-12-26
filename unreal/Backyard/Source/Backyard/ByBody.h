#pragma once
#include "CoreMinimal.h"
#include "GameFramework/Actor.h"
#include "ByBody.generated.h"
class UPoseableMeshComponent; class AByWalker;
/** what the walker tells the body each frame */
struct FByPose { FVector Feet = FVector::ZeroVector, Neck = FVector::ZeroVector; FVector2D Vel = FVector2D::ZeroVector; float Yaw = 0, Phase = 0, Moving = 0, Run = 0, Len = 70, Crouch = 0, Sit = 0, SitYaw = 0, Dt = 0, Pitch = 0; int32 Steps = 0; bool bAir = false; };
/** His own body, made for the film: seen when looking down, and it throws his shadow. No recorded animation: the feet are planted on the real ground with the same step rhythm as the head and the footstep sounds, the rest follows. */
UCLASS() class AByBody : public AActor
{
	GENERATED_BODY()
public:
	AByBody(); bool Load(); void Pose(const FByPose& P); void Restart() { bNew = true; }
private:
	enum EPart : uint8 { Pelvis, Spine0, Spine1, Spine2, Spine3, ThighL, ThighR, ShinL, ShinR, FootL, FootR, ToeL, ToeR, UpArmL, UpArmR, ForeL, ForeR, HandL, HandR, Parts };
	struct FFoot { FVector At = FVector::ZeroVector, From = FVector::ZeroVector; float Yaw = 0, FromYaw = 0, T = 1, Tip = 0; bool bDown = true; };
	bool Ground(FVector& P) const; void Put(UPoseableMeshComponent* M, const TArray<uint8>& W, const TArray<FTransform>& R, const FTransform* D, const TArray<FTransform>* X) const;
	struct FFinger { int32 B[4]; FVector P[3], Axis; float Loose[3], Fist[3]; FQuat QLoose = FQuat::Identity, QFist = FQuat::Identity; FTransform Bend(float LooseW, float FistW, int32 To, FTransform* Each = nullptr) const; }; TArray<FFinger> Fingers; TArray<FTransform> Curl; int32 Index(const TCHAR* N) const; FVector Rest(const TCHAR* N) const;
	UPROPERTY() TObjectPtr<UPoseableMeshComponent> Body; UPROPERTY() TObjectPtr<UPoseableMeshComponent> Skull /* only its shadow */; UPROPERTY() TObjectPtr<UPoseableMeshComponent> Face /* only in mirrors and window panes */; TArray<uint8> Part, PartH; TArray<FTransform> Ref, RefH; FFoot Foot[2]; bool bNew = true, bReady = false; float Drop = 0;
	FVector P0, S0[4], N0, Hip0[2], Knee0[2], Ank0[2], Ball0[2], Sh0[2], El0[2], Wr0[2];
};
