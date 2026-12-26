#pragma once
#include "CoreMinimal.h"
#include "Dom/JsonObject.h"
DECLARE_LOG_CATEGORY_EXTERN(LogByGame, Log, All);
class USoundBase;
/** Shared small things. Film units (metres, Y out into the yard) become Unreal's (centimetres, Y mirrored) here and nowhere else. */
namespace By
{
	/** The team's world folder: ROOT/world when run from the project, Content/By in a packaged game. */
	const FString& DataDir();
	TSharedPtr<FJsonObject> LoadJson(const FString& File);
	/** every *.json of DataDir/Folder */
	TArray<TSharedPtr<FJsonObject>> LoadFolder(const TCHAR* Folder);
	inline FVector Pos(double X, double Y, double Z) { return FVector(X * 100, -Y * 100, Z * 100); }
	FVector Pos(const TArray<TSharedPtr<FJsonValue>>& A);
	bool Pos(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, FVector& Out);        // a place in metres
	bool Dir(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, FVector& Out);        // a direction, unit length not enforced
	double Num(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, double Default);
	bool Flag(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, bool Default);
	FString Str(const TSharedPtr<FJsonObject>& O, const TCHAR* Key, const FString& Default = FString());
	TArray<FString> Strings(const TSharedPtr<FJsonObject>& O, const TCHAR* Key);
	inline FVector ToFilm(const FVector& P) { return FVector(P.X / 100, -P.Y / 100, P.Z / 100); }
	FString Say(const FVector& UnrealPos);                                              // "(12.3, -4.5, 0.1)" in film metres, for logs
	/** Blender name -> asset name, as ue_area.py and ByImport do it */
	FString Clean(const FString& Name);
	/** a robot or the screenshot tool is running: no menus, no waiting */
	bool Automated();
	/** the game that stays open and takes pictures for everybody (ByServe) */
	bool Serving();
	/** shaders, meshes and textures Unreal is still preparing. A picture before this is 0 shows black or grey stand-ins */
	int32 Pending();
	/** MB of video memory this program uses now. Budget = what Windows lets it use */
	double Vram(double* Budget = nullptr);
	bool Room(double& Free, double& Need);
	/** textures that still wait for a sharper level */
	int32 Blurry();
	/** call every frame while playing. Sharp textures come in quickly, and the whole program stays inside by.VideoMemory MB. bHurry = nobody is looking (loading, black picture), hitches do not matter */
	void Textures(bool bHurry); bool FullTextures();
	/** Soft start: the card gets the first pictures of a place in small portions, behind the black loading page. SoftBegin in BeginPlay (LoadMap draws the very first picture directly after it), SoftStep once per picture while loading, SoftEnd before anybody sees anything: everything as always */
	void SoftBegin(); void SoftStep(); void SoftEnd();
	/** a console command whose variable goes back to its old value with Restore() */
	void Exec(class UWorld* W, const FString& Cmd); void Restore();
	/** Name_01, Name_02 ... or Name itself. Empty when there is none. Loaded once and kept. */
	const TArray<TObjectPtr<USoundBase>>& Sounds(const FString& Path);
	USoundBase* PickSound(const FString& Path, int32& Last);
	inline float Ease(float U) { U = FMath::Clamp(U, 0.f, 1.f); return U * U * U * (10 - 15 * U + 6 * U * U); }
	inline float SS(float A, float B, float X) { const float T = FMath::Clamp((X - A) / (B - A), 0.f, 1.f); return T * T * (3 - 2 * T); }
	inline float Lag(float Dt, float Tau) { return 1 - FMath::Exp(-Dt / FMath::Max(Tau, 1e-4f)); }
}
