#pragma once
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
#include "GameFramework/Actor.h"
#include "ByDoor.generated.h"
class AByWalker; class UByWorld;
/** A door, gate, drawer or cupboard from world/doors. The leaf is moved by us, never by physics, and it waits for people: it can touch the player but not push. */
UCLASS() class AByDoor : public AActor
{
	GENERATED_BODY()
public:
	AByDoor(); virtual void Tick(float Dt) override;
	bool Setup(const TSharedPtr<FJsonObject>& J, UByWorld* W);
	void Use(AByWalker* Who, bool bFromPair = false);
	/** stands open or shut at once, without sound */
	void Set(bool bOpen) { Angle = Target = bOpen ? OpenTo : 0; Vel = 0; Bounce = 0; HandleT = -1; HandleAmt = 0; OpenFor = -1e6; Place(); }
	FVector Middle() const;
	bool IsOpen() const { return FMath::Abs(Target) > 1; } float Openness() const { return FMath::Clamp(FMath::Abs(Angle) / FMath::Max(1.f, FMath::Abs(OpenTo)), 0.f, 1.f); }
	FString PromptNow() const { return bLocked ? TEXT("Locked") : !Prompt.IsEmpty() ? Prompt : IsOpen() ? TEXT("Close") : TEXT("Open"); }
	/** the closest point of the leaf (as it stands now) to a view ray, for aiming */
	FVector AimPoint(const FVector& Eye, const FVector& Dir) const; bool Owns(const AActor* A) const { return A && (A == this || A->GetAttachParentActor() == this); }
	/** the way from A to B leads through the closed leaf */
	bool Crosses(const FVector& A, const FVector& B) const;
	FString Id, Kind = TEXT("wood"), Pair, Prompt; float Reach = 170; bool bLocked = false, bWalkThrough = true, bNeeds = false /* opens into a room that may be missing */; bool Floor() const; FBox Leaf = FBox(ForceInit) /* closed, relative to the hinge */; float Angle = 0, Target = 0, Start = 0, OpenTo = 95; FVector Slide = FVector::ZeroVector;
private:
	struct FHandle { TObjectPtr<USceneComponent> Pivot; FVector Axis; float Turn; };
	bool Touches(float A, const FVector& P, float R, float Half, float* Dist = nullptr) const; void Place(); void Sound(const TCHAR* Event, float Volume = 1); FVector2D OutOfWay(float Sign) const; bool Clear(const AByWalker* Who, FVector& Goal) const; void Sill();
	UPROPERTY() TObjectPtr<USceneComponent> Hinge; UPROPERTY() TObjectPtr<USceneComponent> Swing; TArray<FHandle> Handles; UPROPERTY() TArray<TObjectPtr<USceneComponent>> Keep;
	float Vel = 0, Weight = 1, AutoClose = 0, OpenFor = 0, HandleT = -1, HandleAmt = 0, Blocked = 0, Rattle = 0, Bounce = 0, AskT = 0; bool bAsked = false, bBoth = false, bRang = false, bSill = false; FString Bell; TWeakObjectPtr<AByWalker> User; TWeakObjectPtr<UByWorld> World;
};
