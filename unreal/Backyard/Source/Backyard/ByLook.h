#pragma once
#include "CoreMinimal.h"
/** Turning the head with a mouse, also through remote desktop. No engine types, so -ByTestLook can feed it any mouse we like.
 *  Held:  a normal mouse on this PC. The window keeps the pointer and reads movement (counts).
 *  Free:  remote desktop and similar. The remote side only sends WHERE the pointer is, so we never grab it. We turn by how far the pointer moved.
 *         At the edge of the window we try once to put the pointer back in the middle. If the remote side ignores that (the pointer jumps straight back), we stop trying and keep turning while the pointer rests at the edge. */
struct FByLook
{
	enum class EWarp : uint8 { Unknown, Works, Ignored };
	bool bHave = false; FVector2D Last = FVector2D::ZeroVector, Before = FVector2D::ZeroVector; double WarpT = -9, Clock = 0; EWarp Warp = EWarp::Unknown; int32 Pending = 0, Tries = 0;
	void Reset() { bHave = false; Pending = 0; }
	/** P = pointer, Size = window, both in pixels, origin top left. Returns pixels of movement this frame. bSetTo: the caller must move the pointer to SetTo now. EdgeTurn: -1..1 per axis while resting at the edge */
	FVector2D Free(const FVector2D& P, const FVector2D& Size, float Dt, bool& bSetTo, FVector2D& SetTo, FVector2D& EdgeTurn)
	{
		Clock += Dt; bSetTo = false; EdgeTurn = FVector2D::ZeroVector; if (Size.X < 10 || Size.Y < 10) return FVector2D::ZeroVector; if (!bHave) { bHave = true; Last = P; Pending = 0; return FVector2D::ZeroVector; }
		FVector2D D = P - Last; if (WarpT > 0 && Clock - WarpT > .8) { Tries = 0; WarpT = -9; }
		if (Pending)
		{	// we asked for the middle. Old positions may still arrive for a moment
			const FVector2D Mid = Size / 2; const bool bAtMid = (P - Mid).Size() < (P - Before).Size();
			if (bAtMid) { D = P - Mid; Pending = 0; if (Warp == EWarp::Unknown) Warp = EWarp::Works; WarpT = Clock; Last = P; return D; }
			D = P - Before; Before = P; if (++Pending > 12) { Pending = 0; Warp = EWarp::Ignored; } Last = P; return D;             // never arrived
		}
		const double Far = D.Size(); const bool bSnap = Clock - WarpT < .6 && Far > Size.X * .28 && (P - Before).Size() < Size.X * .22;
		if (bSnap) { Last = P; if (++Tries >= 2) Warp = EWarp::Ignored; WarpT = -9; return FVector2D::ZeroVector; }                       // it jumped back to where the hand is: this remote side does not follow
		if (Far > Size.X * .45) { Last = P; return FVector2D::ZeroVector; }                                                       // window switch, touch or reconnect: not a head turn
		Last = P; const double Ex = FMath::Max(24., Size.X * .02), Ey = FMath::Max(18., Size.Y * .02); const bool bEdge = P.X < Ex || P.X > Size.X - 1 - Ex || P.Y < Ey || P.Y > Size.Y - 1 - Ey;
		if (bEdge && Warp != EWarp::Ignored) { bSetTo = true; SetTo = Size / 2; Before = P; Pending = 1; return D; }
		if (bEdge) { if (P.X < Ex) EdgeTurn.X = -(1 - FMath::Max(0., P.X) / Ex); else if (P.X > Size.X - 1 - Ex) EdgeTurn.X = 1 - FMath::Max(0., Size.X - 1 - P.X) / Ex; if (P.Y < Ey) EdgeTurn.Y = -(1 - FMath::Max(0., P.Y) / Ey); else if (P.Y > Size.Y - 1 - Ey) EdgeTurn.Y = 1 - FMath::Max(0., Size.Y - 1 - P.Y) / Ey; }
		return D;
	}
};
/** runs the look logic against simulated remote clients, returns the number of failures and writes the lines to the log */
int32 ByTestLook();
/** the raw mouse only sends absolute places: some kind of remote control. Registered by the player controller */
void ByWatchMouse(bool bOn); bool ByMouseIsRemote(); bool ByRemoteSession();
