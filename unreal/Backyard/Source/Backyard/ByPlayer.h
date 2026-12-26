#pragma once
#include "CoreMinimal.h"
#include "ByLook.h"
#include "ByWorld.h"
#include "GameFramework/GameModeBase.h"
#include "GameFramework/PlayerController.h"
#include "ByPlayer.generated.h"
class AByWalker; class SByUI; class UTexture2D;
/** what the settings page changes. Saved as Saved/settings.json */
struct FBySettings
{
	int32 Quality = 3, Render = 0 /* 0 = automatic for the quality */, Screen = 0 /* 0 full screen, 1 window */, Fps = 0 /* 0 = 60, 1 = 120, 2 = 30, 3 = no limit */, Mouse = 0 /* 0 automatic, 1 normal mouse, 2 remote desktop */; float View = 78, Look = 1, Head = 1, Volume = 1, Ambience = 1, Steps = 1, Things = 1; bool bInvert = false, bRunToggle = false, bCounter = true, bBody = true, bSync = true;
	void Load(); void Save() const; static FString File(); static bool Exists();
};
struct FByPlace { FString Name; FVector Pos = FVector::ZeroVector; float Yaw = 0; };
/** the walk, from world/game/loop.json (made by world/game/make_game.py out of plan.py). A map that is only a piece of the world has its own file, world/game/MAPNAME.json (make_patch.py): walk, places, texts, and the edge = a line around the piece that nobody crosses */
/** one of the places the game consists of, each is a map of its own */
struct FByOther { FString Name, Map; bool bHere = false; };
/** an end of the area where it goes on to another place: at the edge within R metres of At the prompt Name comes, E goes to that map and arrives at To */
struct FByOn { FString Name, Map; FVector2D At = FVector2D::ZeroVector; double R = 8; FVector To = FVector::ZeroVector; float Yaw = 0; };
struct FByLoop { TArray<FByOther> Worlds; TArray<FByOn> Ons; TArray<FVector> P; TArray<double> S; TArray<FString> Way; double Length = 0; TArray<FByPlace> Places; FVector2D MapMin, MapMax; TArray<FVector2D> Edge /* film metres, counterclockwise */; double Soft = 10 /* m before the edge where the way out gets slower */; bool bPiece = false; FString Title, About, EdgeLine; bool Load(const UWorld* W = nullptr); bool Hold(const FVector& Feet, FVector& V) const; int32 Near(const FVector& At, int32 From = 0, int32 To = -1) const; FVector At(double Dist, int32* Index = nullptr) const; };
enum class EByPage : uint8 { None, Loading, Start, Pause, Settings, Keys, Map, Full };
struct FByRow { FString Label, Value; int32 Id = 0; bool bSlide = false; float Fill = 0; };
UCLASS() class AByGameMode : public AGameModeBase { GENERATED_BODY() public: AByGameMode(); };
UCLASS() class AByPlayer : public APlayerController
{
	GENERATED_BODY()
public:
	AByPlayer(); virtual void BeginPlay() override; virtual void EndPlay(const EEndPlayReason::Type R) override; virtual void PlayerTick(float Dt) override; virtual void SetupInputComponent() override { Super::SetupInputComponent(); }
	AByWalker* Me() const; UByWorld* World() const; bool bBot = false;
	/** ui state, read by SByUI */
	EByPage Page = EByPage::None, Back = EByPage::None; int32 Row = 0, MapPick = 0; float PageT = 0, Fade = 0, Load = 0, HintT = 0, CountT = 0, PromptT = 0; FString PromptText, PlaceName; bool bPad = false; TArray<FByRow> Rows; TArray<FBox2D> RowBoxes; FByLoop Loop; FBySettings Set; TArray<FVector2D> Trail; double Mile() const; FString KeyName(const TCHAR* What) const; bool FreeMouse() const { return bFree; } UPROPERTY() TObjectPtr<UTexture2D> MapTex; UPROPERTY() TArray<TObjectPtr<UTexture2D>> Keep; FVector2D PointerAt = FVector2D::ZeroVector;
	void Open(EByPage P); void Apply(bool bScreen); void Limits(bool bLoading); bool Full(); double CardFree = 0, CardNeed = 0; float ShareNow = 1, Ears = 0; double HushTill = 0; float Share() const; void Hear(float Dt); void Respawn(const TCHAR* Why); void GoTo(const FByPlace& P); void Travel(const FByOther& W, const FByOn* On = nullptr); void Press(int32 Id, int32 Dir); void BuildRows();
	/** loading: look along the walk from A to B, one step per picture. True = done */
	bool Fly(const FByLoop& L, double A, double B);
	bool FindStart(FVector& Feet, float& Yaw) const; bool Ground(const FVector& Near, FVector& Out, float Up = 150, float Down = 400) const; bool Stand(const FVector& Near, FVector& Out) const; void ToPath();
private:
	void Walk(float Dt); void Menu(float Dt); void LookAround(float Dt); void Watch(float Dt); void Begin(); void MouseMode(bool bGame); void Loading(float Dt); void UiSound(const TCHAR* N); float Pad(const FKey& K) const;
	TSharedPtr<SByUI> Ui; FByLook Free; bool bFree = false, bRunOn = false, bCrouchOn = false, bMouseGame = false, bStarted = false, bWarmed = false; double NextMouseCheck = 0, CountBase = 0, LoadStart = 0; float ArrowT = 0, StickT = 0, SafeT = 0, PadRepeat = 0, FallT = 0, FadeGoal = 0, Hold = 0; FVector2D SmoothLook = FVector2D::ZeroVector; TFunction<void()> AtBlack; FVector SafeAt = FVector::ZeroVector; float SafeYaw = 0; TArray<TPair<FVector, float>> Safe; int32 LastTenth = 0, WarmI = 0, WarmN = 0, Quiet = 0; double WarmAt = 0, WarmStart = 0; float WarmPart = 0; TArray<bool> WayIn /* which points of the walk are inside a house */; UPROPERTY() TObjectPtr<class ACameraActor> WarmCam; FByPick Now; FVector2D MenuMouse = FVector2D(-1, -1);
};
