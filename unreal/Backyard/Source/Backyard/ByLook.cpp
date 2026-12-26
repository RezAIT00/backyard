#include "ByLook.h"
#include "ByCommon.h"
#include "Framework/Application/SlateApplication.h"
#if PLATFORM_WINDOWS
#include "Windows/WindowsApplication.h"
#include "Windows/AllowWindowsPlatformTypes.h"
#include <windows.h>
class FByMouseWatch : public IWindowsMessageHandler
{
public:
	int32 Abs = 0, Rel = 0; bool bRemote = false;
	virtual bool ProcessMessage(HWND, uint32 Msg, WPARAM, LPARAM L, int32&) override
	{
		if (Msg != WM_INPUT) return false; RAWINPUT R; UINT N = sizeof(R); if (::GetRawInputData((HRAWINPUT)L, RID_INPUT, &R, &N, sizeof(RAWINPUTHEADER)) == (UINT)-1 || R.header.dwType != RIM_TYPEMOUSE) return false;
		if (R.data.mouse.usFlags & MOUSE_MOVE_ABSOLUTE) { ++Abs; Rel = 0; if (Abs > 6) bRemote = true; } else if (R.data.mouse.lLastX || R.data.mouse.lLastY) { ++Rel; if (Rel > 6) { Abs = 0; bRemote = false; } } return false;
	}
};
static FByMouseWatch GWatch; static bool GWatching = false;
void ByWatchMouse(bool bOn)
{
	if (bOn == GWatching || !FSlateApplication::IsInitialized()) return; TSharedPtr<GenericApplication> A = FSlateApplication::Get().GetPlatformApplication(); if (!A.IsValid() || FApp::IsUnattended() || FParse::Param(FCommandLine::Get(), TEXT("RenderOffscreen")) || !FApp::CanEverRender()) return;
	if (bOn) static_cast<FWindowsApplication*>(A.Get())->AddMessageHandler(GWatch); else static_cast<FWindowsApplication*>(A.Get())->RemoveMessageHandler(GWatch); GWatching = bOn;
}
bool ByMouseIsRemote() { return GWatch.bRemote; }
bool ByRemoteSession() { return ::GetSystemMetrics(SM_REMOTESESSION) != 0; }
#include "Windows/HideWindowsPlatformTypes.h"
#else
void ByWatchMouse(bool) {} bool ByMouseIsRemote() { return false; } bool ByRemoteSession() { return false; }
#endif
int32 ByTestLook()
{
	int32 Bad = 0; const FVector2D Size(1920, 1080); auto Check = [&](bool bOk, const FString& S) { UE_LOG(LogByGame, Display, TEXT("BYLOOK %s %s"), bOk ? TEXT("ok  ") : TEXT("FAIL"), *S); Bad += !bOk; };
	// a hand that moves the pointer to the right by Speed px a frame for N frames. Client 0 follows our SetCursorPos after Delay frames, client 1 never does (its pointer stops at the screen edge)
	auto Run = [&](int32 Client, float Speed, int32 N, int32 Delay, float& Turn, float& Worst, int32& Sets) {
		FByLook L; FVector2D P(960, 540), To(960, 540); float Hand = 960; Turn = Worst = 0; Sets = 0; int32 Wait = -1; float EdgeSum = 0;
		for (int32 i = 0; i < N; ++i)
		{
			if (Wait > 0 && --Wait == 0) { if (Client == 0) Hand = To.X; else P = To; }                       // server side pointer moves, the client's hand does not
			Hand = FMath::Clamp(Hand + Speed, 0.f, 1919.f); if (Wait != 0) P = FVector2D(Hand, 540); else Wait = -1; bool bSet; FVector2D S, E; const FVector2D D = L.Free(P, Size, 1 / 60.f, bSet, S, E); if (bSet) { ++Sets; To = S; Wait = Delay; }
			Turn += D.X; EdgeSum += E.X; Worst = FMath::Max(Worst, (float)FMath::Abs(D.X)); if (D.X < -40) Worst = 1e6;
		} Turn += EdgeSum * 12; };
	float T, W; int32 S; for (int32 Delay : {1, 2, 4, 8})
	{
		Run(0, 14, 600, Delay, T, W, S); Check(T > 14 * 600 * .80f && W < 200 && S > 2, FString::Printf(TEXT("client follows, delay %d: turned %.0f of %.0f px, largest jump %.0f, %d recentres"), Delay, T, 14.f * 600, W, S));
		Run(1, 14, 600, Delay, T, W, S); Check(T > 3000 && W < 200 && S <= 4, FString::Printf(TEXT("client ignores us, delay %d: turned %.0f px, largest jump %.0f, %d tries"), Delay, T, W, S));
	}
	{ FByLook L; bool b; FVector2D s, e; float Sum = 0; for (int32 i = 0; i < 300; ++i) Sum += FMath::Abs(L.Free(FVector2D(700, 500), Size, 1 / 60.f, b, s, e).X) + FMath::Abs(e.X); Check(Sum == 0, TEXT("a pointer at rest does not turn the head")); }
	{ FByLook L; bool b; FVector2D s, e; L.Free(FVector2D(100, 100), Size, .016f, b, s, e); const FVector2D D = L.Free(FVector2D(1800, 900), Size, .016f, b, s, e); Check(D.IsZero(), TEXT("a pointer that reappears elsewhere does not whip the view")); }
	{ FByLook L; bool b; FVector2D s, e, Sum(0, 0); FRandomStream R(3); FVector2D P(960, 540); L.Free(P, Size, .016f, b, s, e); for (int32 i = 0; i < 2000; ++i) { FVector2D Q = FVector2D(960 + 400 * FMath::Sin(i * .02), 540 + 200 * FMath::Sin(i * .031)); Sum += L.Free(Q, Size, .016f, b, s, e); P = Q; } Check((Sum - (P - FVector2D(960, 540))).Size() < 1, TEXT("small circles add up exactly")); }
	UE_LOG(LogByGame, Display, TEXT("BYLOOK done, %d failures"), Bad); return Bad;
}
