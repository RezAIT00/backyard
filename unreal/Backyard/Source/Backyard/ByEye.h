#pragma once
#include "CoreMinimal.h"
#include "Subsystems/WorldSubsystem.h"
#include "ByEye.generated.h"
/** His eyes: how bright the picture is while he walks from room to sun and back. Same rules as the film (post/adapt.py), checked against the film's own exposure track with world/src/LIGHT/eye_live.py: 0.13 stops off on average.
 *  The renderer measures what he looks at (centre-weighted log average, meter mask 22 degrees), this decides the exposure and writes it into the post process volume with the tag "eye". A camera with its own manual exposure (ByShots with "ev") is not touched by this. Owner: LIGHT */
UCLASS() class UByEye : public UTickableWorldSubsystem
{
	GENERATED_BODY()
public:
	virtual bool ShouldCreateSubsystem(UObject* Outer) const override; virtual void OnWorldBeginPlay(UWorld& W) override; virtual void Deinitialize() override; virtual void Tick(float Dt) override; virtual TStatId GetStatId() const override { RETURN_QUICK_DECLARE_CYCLE_STAT(UByEye, STATGROUP_Tickables); }
	/** used to this place at once: after a teleport, at the start, for a shot without "ev". Takes a few frames, the measurement comes back from the graphics card late */
	void Settle() { Wait = 8; }
	/** exposure now, and how many stops he is still behind (below 0: dazzled by the dark after the sun) */
	float Hall = 0; float EV = -2.5f, Lag = 0, Seen = 0;
	/** ByShots "warm": how far his eyes are used to lamp light (0 daylight .. 1 room), instead of the rule. Below 0: the rule */
	float WarmShot = -1;
	/** what the material parameter "warm" is now */
	float WarmNow = 0;
private:
	/** reflections with full light in rooms and at their doors, the cheaper way further out, where nobody sees a difference: -2.4 ms (LIGHT, 25 Dec) */
	void Rays(const FVector& Eye, float Dt); float OutT = 0; bool bOut = false;
	/** colour of the lamps as he sees it: material parameter "warm", rises slowly in a room, falls quickly outside */
	float WarmA = 0, WarmB = 0; bool bWarmAsked = false; UPROPERTY() TObjectPtr<class UMaterialParameterCollection> Warm;
	TSharedPtr<class FByEyeView, ESPMode::ThreadSafe> View;
	TWeakObjectPtr<class APostProcessVolume> Vol; int32 Wait = 8, Look = 0; float In = 1, In0 = 1, PlaceIn = 0, PlaceOut = 0, Age = 9, Fast = 0, Slow = 0, Mem = 0, Since = 99, Haze = 0, FogK = 1; TWeakObjectPtr<class UExponentialHeightFogComponent> Fog; FLinearColor Fog0, Fog1;
};
