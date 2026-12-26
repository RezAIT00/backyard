#include "SByUI.h"
#include "Brushes/SlateRoundedBoxBrush.h"
#include "ByCommon.h"
#include "ByPlayer.h"
#include "ByWalker.h"
#include "ByWorld.h"
#include "Engine/Texture2D.h"
#include "Fonts/FontMeasure.h"
#include "Framework/Application/SlateApplication.h"
#include "Rendering/DrawElements.h"
#include "Styling/CoreStyle.h"
void SByUI::Construct(const FArguments&, AByPlayer* P) { Player = P; SetCanTick(false); SetVisibility(EVisibility::HitTestInvisible); White = *FCoreStyle::Get().GetBrush("GenericWhiteBox"); }
int32 SByUI::OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const
{
	AByPlayer* P = Player.Get(); if (!P) return Layer; const FVector2D Sz = G.GetLocalSize(); const float U = Sz.Y / 1080; const float W = Sz.X / U, H = 1080; const TSharedRef<FSlateFontMeasure> FM = FSlateApplication::Get().GetRenderer()->GetFontMeasureService(); int32 L = Layer;
	auto Font = [&](float Px, const TCHAR* Face = TEXT("Regular"), int32 Space = 0) { FSlateFontInfo F = FCoreStyle::GetDefaultFontStyle(Face, FMath::Max(1, FMath::RoundToInt(Px * U * .75f))); F.LetterSpacing = Space; return F; };
	auto Width = [&](const FString& S, const FSlateFontInfo& F) { return (float)FM->Measure(S, F).X / U; };
	static const FSlateRoundedBoxBrush Soft(FLinearColor::White, 14.f);      // behind words that may stand before a bright window
	auto Box = [&](float X, float Y, float Bw, float Bh, const FLinearColor& C, const FSlateBrush* B = nullptr) { FSlateDrawElement::MakeBox(Out, L, G.ToPaintGeometry(FVector2f(Bw * U, Bh * U), FSlateLayoutTransform(FVector2f(X * U, Y * U))), B ? B : &White, ESlateDrawEffect::None, C); };
	auto Text = [&](float X, float Y, const FString& S, const FSlateFontInfo& F, FLinearColor C, float Align = 0, bool bShade = true) { const float Tw = Width(S, F), X0 = X - Tw * Align; if (bShade) FSlateDrawElement::MakeText(Out, L, G.ToPaintGeometry(FVector2f((Tw + 40) * U, 200 * U), FSlateLayoutTransform(FVector2f(X0 * U + 1, Y * U + FMath::Max(1.f, 1.5f * U)))), S, F, ESlateDrawEffect::None, FLinearColor(0, 0, 0, .55f * C.A)); FSlateDrawElement::MakeText(Out, L + 1, G.ToPaintGeometry(FVector2f((Tw + 40) * U, 200 * U), FSlateLayoutTransform(FVector2f(X0 * U, Y * U))), S, F, ESlateDrawEffect::None, C); return Tw; };
	auto Line = [&](const TArray<FVector2f>& Q, const FLinearColor& C, float Th) { TArray<FVector2f> R; R.Reserve(Q.Num()); for (const FVector2f& V : Q) R.Add(V * U); FSlateDrawElement::MakeLines(Out, L, G.ToPaintGeometry(), MoveTemp(R), ESlateDrawEffect::None, C, true, FMath::Max(1.f, Th * U)); };
	auto Ring = [&](float X, float Y, float R, const FLinearColor& C, float Th) { TArray<FVector2f> Q; for (int32 i = 0; i <= 28; ++i) Q.Add(FVector2f(X + R * FMath::Cos(i * PI / 14), Y + R * FMath::Sin(i * PI / 14))); Line(Q, C, Th); };
	const FLinearColor Wh(.93f, .92f, .88f), Dim(.62f, .61f, .57f), Warm(1, .74f, .36f); auto A = [](FLinearColor C, float K) { C.A *= K; return C; };
	const UByWorld* Wd = P->World(); const AByWalker* Me = P->Me(); const bool bMenu = P->Page != EByPage::None; const float T = By::Ease(FMath::Min(1.f, P->PageT / .35f));
	if (!bMenu && P->Fade < 1)
	{
		// a quiet dot, and the prompt under it, only when there is something to do
		if (P->PromptT > .01f && !P->PromptText.IsEmpty()) { const float K = P->PromptT; Ring(W / 2, H / 2, 5, A(Wh, .8f * K), 1.6f); const FString Key = P->KeyName(TEXT("use")); const FSlateFontInfo F = Font(25), Fk = Font(20, TEXT("Bold")); const float Tw = Width(P->PromptText, F), Kw = FMath::Max(34.f, Width(Key, Fk) + 20), X = W / 2 - (Tw + Kw + 14) / 2, Y = H * .60f; Box(X - 12, Y - 9, Tw + Kw + 14 + 30, 52, FLinearColor(0, 0, 0, .42f * K), &Soft); L += 1; Box(X, Y, Kw, 34, FLinearColor(0, 0, 0, .38f * K)); L += 1; Line({{X, Y}, {X + Kw, Y}, {X + Kw, Y + 34}, {X, Y + 34}, {X, Y}}, A(Wh, .55f * K), 1.2f); Text(X + Kw / 2, Y + 4, Key, Fk, A(Wh, K), .5f, false); Text(X + Kw + 14, Y + 1, P->PromptText, F, A(Wh, K)); L += 2; }
		if (Wd && Wd->LineTime > 0 && !Wd->Line.IsEmpty()) { const FSlateFontInfo F = Font(28, TEXT("Italic")); Text(W / 2, H * .80f, Wd->Line, F, A(Wh, FMath::Min(1.f, Wd->LineTime * 2)), .5f); L += 2; }
		if (Wd && Wd->Holding()) { Text(W / 2, H * .92f, P->KeyName(TEXT("use")) + TEXT("   Put it back"), Font(21), A(Dim, 1), .5f); L += 2; }
		if (Me && Me->IsSeated() && !(Wd && Wd->Holding())) { Text(W / 2, H * .92f, P->KeyName(TEXT("use")) + TEXT("   Get up"), Font(21), A(Dim, FMath::Clamp(P->CountT > 0 ? 1.f : .75f, 0.f, 1.f)), .5f); L += 2; }
		if (P->HintT > 0) { const float K = FMath::Min(1.f, P->HintT) * FMath::Clamp(10.5f - P->HintT, 0.f, 1.f); const FString S = P->KeyName(TEXT("hint")); const float Tw = Width(S, Font(23)); Box(W / 2 - Tw / 2 - 24, H * .885f - 9, Tw + 48, 50, FLinearColor(0, 0, 0, .42f * K), &Soft); L += 1; Text(W / 2, H * .885f, S, Font(23), A(Wh, K), .5f); L += 2; }
		if (P->CountT > 0 && P->Set.bCounter) { const float K = FMath::Min(1.f, P->CountT) * .92f; const FString M = FString::Printf(TEXT("%.1f"), P->Mile()); const FSlateFontInfo F = Font(38, TEXT("Light")); const float Tw = Text(72, H - 116, M, F, A(Wh, K)); Text(72 + Tw + 10, H - 99, P->Mile() >= .95 && P->Mile() < 1.05 ? TEXT("mile") : TEXT("miles"), Font(21), A(Wh, K * .85f)); if (!P->PlaceName.IsEmpty()) Text(72, H - 64, P->PlaceName, Font(20), A(Dim, K)); L += 2; }
	}
	if (P->Page == EByPage::Full) { Box(0, 0, W, H, FLinearColor(0, 0, 0, 1)); ++L; }
	if (bMenu && P->Page != EByPage::Loading)
	{
		const bool bMap = P->Page == EByPage::Map && P->MapTex; const float PanelW = bMap ? W : 760; TArray<FSlateGradientStop> S; if (bMap) S = {FSlateGradientStop(FVector2D(0, 0), FLinearColor(.006f, .007f, .008f, .86f * T)), FSlateGradientStop(FVector2D(W * U, 0), FLinearColor(.006f, .007f, .008f, .86f * T))}; else S = {FSlateGradientStop(FVector2D(0, 0), FLinearColor(.004f, .005f, .006f, .80f * T)), FSlateGradientStop(FVector2D(380 * U, 0), FLinearColor(.004f, .005f, .006f, .66f * T)), FSlateGradientStop(FVector2D(640 * U, 0), FLinearColor(.004f, .005f, .006f, .42f * T)), FSlateGradientStop(FVector2D(880 * U, 0), FLinearColor(.004f, .005f, .006f, .19f * T)), FSlateGradientStop(FVector2D(1100 * U, 0), FLinearColor(.004f, .005f, .006f, .06f * T)), FSlateGradientStop(FVector2D(1350 * U, 0), FLinearColor(.004f, .005f, .006f, 0))};
		FSlateDrawElement::MakeGradient(Out, L, G.ToPaintGeometry(FVector2f((bMap ? W : 1350) * U, H * U), FSlateLayoutTransform()), S, Orient_Vertical); ++L; const float X = 120; float Y = 150;
		if (P->Page == EByPage::Start || P->Page == EByPage::Pause) { Text(X - 4, 190, P->Page == EByPage::Start ? *P->Loop.Title : TEXT("Paused"), Font(92, TEXT("Light")), A(Wh, T)); Text(X, 318, P->Page == EByPage::Start ? P->Loop.About : FString::Printf(TEXT("%.2f miles walked%s"), P->Mile(), P->PlaceName.IsEmpty() ? TEXT("") : *(TEXT("   ") + P->PlaceName)), Font(24), A(Dim, T)); Y = 440; }
		else { Text(X - 2, 110, P->Page == EByPage::Settings ? TEXT("Settings") : P->Page == EByPage::Keys ? TEXT("How to move") : P->Page == EByPage::Full ? TEXT("The graphics card is nearly full") : P->MapTex ? TEXT("The walk") : TEXT("Places"), Font(56, TEXT("Light")), A(Wh, T)); Y = 226; } L += 2;
		if (P->Page == EByPage::Full)
		{
			Text(X, 226, FString::Printf(TEXT("%.0f GB are free, the walk needs about %.0f."), FMath::FloorToDouble(P->CardFree / 1024), P->CardNeed / 1024), Font(25), A(Wh, T)); Text(X, 266, TEXT("Close other games and 3D programs, then try again."), Font(25), A(Wh, T));
			Text(X, 306, TEXT("Without that the screen can freeze for a few minutes or the game can stop."), Font(25), A(Dim, T)); Y = 380; L += 2;
		}
		const bool bSet = P->Page == EByPage::Settings, bBig = P->Page == EByPage::Start || P->Page == EByPage::Pause; const float Rh = bBig ? 62 : bSet ? 41 : bMap ? 50 : 40; P->RowBoxes.Reset();
		if (P->Page == EByPage::Keys)
		{
			static const TCHAR* K[][3] = {{TEXT("Walk"), TEXT("W A S D"), TEXT("Left stick")}, {TEXT("Look around"), TEXT("Mouse or arrow keys"), TEXT("Right stick")}, {TEXT("Run"), TEXT("Shift"), TEXT("Right trigger")}, {TEXT("Open, sit, pick up"), TEXT("E or left click"), TEXT("A")}, {TEXT("Crouch"), TEXT("C or Ctrl"), TEXT("B")}, {TEXT("Hop"), TEXT("Space"), TEXT("Y")}, {TEXT("Map"), TEXT("M"), TEXT("Back button")}, {TEXT("Pause"), TEXT("Esc or P"), TEXT("Start button")}, {TEXT("Back to the path if stuck"), TEXT("Hold R"), TEXT("Hold left bumper")}};
			Text(X + 330, Y, TEXT("Keyboard"), Font(19), A(Dim, T)); Text(X + 640, Y, TEXT("Gamepad"), Font(19), A(Dim, T)); Y += 40; for (const auto& R : K) { Text(X, Y, R[0], Font(25), A(Wh, T)); Text(X + 330, Y, R[1], Font(25), A(Wh, T)); Text(X + 640, Y, R[2], Font(25), A(Wh, T)); Y += 46; } Y += 30; L += 2;
		}
		for (int32 i = 0; i < P->Rows.Num(); ++i)
		{
			const FByRow& R = P->Rows[i]; const bool bOn = i == P->Row; const float Yr = Y + i * Rh; P->RowBoxes.Add(FBox2D(FVector2D((X - 30) * U, Yr * U), FVector2D((X + (bSet ? 720 : bMap ? 300 : 460)) * U, (Yr + Rh) * U))); const FLinearColor C = bOn ? Wh : Dim;
			if (bOn) Box(X - 30, Yr + 4, 3, Rh - 12, A(Warm, T)); Text(X, Yr + (bBig ? 8 : 4), R.Label, Font(bBig ? 36 : 25), A(C, T)); if (!bSet) continue;
			if (R.bSlide) { const float Bx = X + 390, Bw = 200, By = Yr + 19; Box(Bx, By, Bw, 3, A(Dim, .45f * T)); Box(Bx, By, Bw * R.Fill, 3, A(bOn ? Warm : Wh, T)); Box(Bx + Bw * R.Fill - 4, By - 7, 8, 17, A(bOn ? Warm : Wh, T)); Text(Bx + Bw + 24, Yr + 4, R.Value, Font(25), A(C, T)); }
			else if (!R.Value.IsEmpty()) { if (bOn) { Text(X + 364, Yr + 4, TEXT("<"), Font(23), A(Warm, T)); } const float Tw = Text(X + 390, Yr + 4, R.Value, Font(25), A(C, T)); if (bOn) Text(X + 390 + Tw + 12, Yr + 4, TEXT(">"), Font(23), A(Warm, T)); }
		} L += 3;
		if (bMap && P->MapTex)
		{
			const float Mh = 880, Mw = Mh * P->MapTex->GetSizeX() / P->MapTex->GetSizeY(), Mx = FMath::Max(470.f, W - Mw - 110), My = 100; Map.SetResourceObject(P->MapTex); Map.DrawAs = ESlateBrushDrawType::Image; Map.ImageSize = FVector2f(P->MapTex->GetSizeX(), P->MapTex->GetSizeY()); Box(Mx, My, Mw, Mh, A(FLinearColor::White, T), &Map); L += 1;
			auto Q = [&](const FVector2D& F) { return FVector2f(Mx + Mw * (F.X - P->Loop.MapMin.X) / (P->Loop.MapMax.X - P->Loop.MapMin.X), My + Mh * (P->Loop.MapMax.Y - F.Y) / (P->Loop.MapMax.Y - P->Loop.MapMin.Y)); };
			if (P->Trail.Num() > 1) { const FLinearColor Red(.75f, .16f, .05f, .75f * T); TArray<FVector2f> Tr; for (int32 i = 0; i < P->Trail.Num(); ++i) { if (i && FVector2D::Distance(P->Trail[i], P->Trail[i - 1]) > 12) { if (Tr.Num() > 1) Line(Tr, Red, 3); Tr.Reset(); } Tr.Add(Q(P->Trail[i])); } if (Tr.Num() > 1) Line(Tr, Red, 3); } L += 1;
			if (P->Loop.Places.IsValidIndex(P->Row) && P->Row < P->Rows.Num() - 1) { const FVector F = By::ToFilm(P->Loop.Places[P->Row].Pos); const FVector2f C = Q(FVector2D(F.X, F.Y)); Ring(C.X, C.Y, 13, FLinearColor(.02f, .02f, .02f, T), 2.4f); }
			if (Me) { const FVector F = By::ToFilm(Me->GetActorLocation()); const FVector2f C = Q(FVector2D(F.X, F.Y)); const float Yw = FMath::DegreesToRadians(P->GetControlRotation().Yaw); const FVector2f D(FMath::Cos(Yw), FMath::Sin(Yw)), N(-D.Y, D.X); Line({C + D * 17, C - D * 10 + N * 10, C - D * 5, C - D * 10 - N * 10, C + D * 17}, FLinearColor(.85f, .05f, .02f, T), 4); Text(C.X + 20, C.Y - 14, TEXT("You are here"), Font(20, TEXT("Bold")), FLinearColor(.70f, .04f, .02f, T), 0, false); } L += 2;
		}
		Text(X, H - 74, P->bPad ? TEXT("A  choose     B  back") : TEXT("Enter  choose     Esc  back     Arrow keys or mouse"), Font(19), A(Dim, .8f * T)); L += 2;
	}
	if (P->Page == EByPage::Loading) { Box(0, 0, W, H, FLinearColor(0, 0, 0, 1)); ++L; Text(W / 2, H * .44f, P->Loop.Title.IsEmpty() ? FString(TEXT("Backyard")) : P->Loop.Title, Font(64, TEXT("Light")), A(Wh, FMath::Min(1.f, P->PageT)), .5f, false); L += 2; Box(W / 2 - 130, H * .56f, 260, 2, A(Dim, .3f)); Box(W / 2 - 130, H * .56f, 260 * P->Load, 2, A(Wh, .9f)); ++L; if (P->PageT > 6) { Text(W / 2, H * .59f, TEXT("Getting the light ready. The first start takes longest."), Font(20), A(Dim, FMath::Min(1.f, P->PageT - 6)), .5f, false); L += 2; } }
	else if (P->Fade > 0) { Box(0, 0, W, H, FLinearColor(0, 0, 0, FMath::Min(1.f, P->Fade))); ++L; }
	return L;
}
