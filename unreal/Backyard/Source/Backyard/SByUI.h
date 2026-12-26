#pragma once
#include "CoreMinimal.h"
#include "Styling/SlateBrush.h"
#include "Widgets/SLeafWidget.h"
class AByPlayer;
/** Everything on the screen that is not the world. Drawn by hand in units of 1/1080 of the window height. */
class SByUI : public SLeafWidget
{
public:
	SLATE_BEGIN_ARGS(SByUI) {} SLATE_END_ARGS()
	void Construct(const FArguments&, AByPlayer* P); virtual FVector2D ComputeDesiredSize(float) const override { return FVector2D(1920, 1080); }
	virtual int32 OnPaint(const FPaintArgs& Args, const FGeometry& G, const FSlateRect& Cull, FSlateWindowElementList& Out, int32 Layer, const FWidgetStyle& Style, bool bEnabled) const override;
private:
	TWeakObjectPtr<AByPlayer> Player; mutable FSlateBrush Map; FSlateBrush White;
};
