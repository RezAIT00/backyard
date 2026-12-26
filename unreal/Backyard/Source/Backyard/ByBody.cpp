#include "ByBody.h"
#include "ByCommon.h"
#include "Components/PoseableMeshComponent.h"
#include "Engine/SkeletalMesh.h"
#include "Engine/World.h"
#include "Misc/PackageName.h"
// inside the body: X = his right, -Y = forward, Z = up, centimetres, zero on the ground between the feet (the film's rig, facing +Y there)
static FVector Fru(double F, double R, double U) { return FVector(R, -F, U); }
static FQuat Aim(const FVector& D0, const FVector& H0, const FVector& D1, const FVector& H1) { return FRotationMatrix::MakeFromXY(D1, H1).ToQuat() * FRotationMatrix::MakeFromXY(D0, H0).ToQuat().Inverse(); }
static FTransform About(const FQuat& Q, const FVector& From, const FVector& To) { return FTransform(Q, To - Q.RotateVector(From)); }     // turns by Q and carries the point From to To
static FQuat Tilt(float Deg) { return FQuat(FVector(1, 0, 0), FMath::DegreesToRadians(Deg)); }                                       // forward (what is up goes to the front)
AByBody::AByBody()
{
	PrimaryActorTick.bCanEverTick = false; Body = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Body")); SetRootComponent(Body); Skull = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Skull")); Skull->SetupAttachment(Body); Face = CreateDefaultSubobject<UPoseableMeshComponent>(TEXT("Face")); Face->SetupAttachment(Body);
	for (UPoseableMeshComponent* M : {Body.Get(), Skull.Get(), Face.Get()}) { M->SetCollisionEnabled(ECollisionEnabled::NoCollision); M->SetGenerateOverlapEvents(false); M->SetReceivesDecals(false); M->SetCanEverAffectNavigation(false); M->BoundsScale = 2; } Skull->SetHiddenInGame(true); Skull->bCastHiddenShadow = true;
	Face->SetFirstPersonPrimitiveType(EFirstPersonPrimitiveType::WorldSpaceRepresentation); Face->SetCastShadow(false); Face->BoundsScale = 9;      // the own eyes do not see it, light rays do: without it everybody was headless in every shop window
	Skull->BoundsScale = 9;      // its box is that of the standing pose: seated or crouched the head would lie outside and lose its shadow
}
int32 AByBody::Index(const TCHAR* N) const { return Body->GetSkinnedAsset()->GetRefSkeleton().FindBoneIndex(N); }
FVector AByBody::Rest(const TCHAR* N) const { const int32 i = Index(N); if (i < 0) UE_LOG(LogByGame, Warning, TEXT("BYBODY no bone %s"), N); return i < 0 ? FVector::ZeroVector : Ref[i].GetLocation(); }
bool AByBody::Load()
{
	auto Get = [](const TCHAR* P) { return FPackageName::DoesPackageExist(P) ? LoadObject<USkeletalMesh>(nullptr, *(FString(P) + TEXT(".") + FPackageName::GetShortName(P))) : nullptr; };
	USkeletalMesh* A = Get(TEXT("/Game/GAME/Body/SK_Body")); USkeletalMesh* B = Get(TEXT("/Game/GAME/Body/SK_Head")); if (!A) return false; Body->SetSkinnedAssetAndUpdate(A); if (B) { Skull->SetSkinnedAssetAndUpdate(B); Face->SetSkinnedAssetAndUpdate(B); }
	auto Fill = [](USkeletalMesh* M, TArray<FTransform>& R, TArray<uint8>& W)
	{
		const FReferenceSkeleton& K = M->GetRefSkeleton(); R.SetNum(K.GetNum()); W.SetNum(K.GetNum());
		for (int32 i = 0; i < K.GetNum(); ++i)
		{
			const int32 Pa = K.GetParentIndex(i); R[i] = Pa < 0 ? K.GetRefBonePose()[i] : K.GetRefBonePose()[i] * R[Pa]; const FString N = K.GetBoneName(i).ToString().ToLower(); const bool Rt = N.StartsWith(TEXT("r_")); uint8 P = Pelvis;
			if (N.Contains(TEXT("spine0"))) P = Spine0; else if (N.Contains(TEXT("spine1"))) P = Spine1; else if (N.Contains(TEXT("spine2"))) P = Spine2; else if (N.StartsWith(TEXT("c_")) || N.Contains(TEXT("clavicle"))) P = Spine3;
			else if (N.Contains(TEXT("upleg"))) P = Rt ? ThighR : ThighL; else if (N.Contains(TEXT("lowleg"))) P = Rt ? ShinR : ShinL; else if (N.Contains(TEXT("ball"))) P = Rt ? ToeR : ToeL; else if (N.Contains(TEXT("foot")) || N.Contains(TEXT("tal")) || N.Contains(TEXT("tarsal"))) P = Rt ? FootR : FootL;
			else if (N.Contains(TEXT("uparm"))) P = Rt ? UpArmR : UpArmL; else if (N.Contains(TEXT("lowarm"))) P = Rt ? ForeR : ForeL; else if (N.StartsWith(TEXT("r_")) || N.StartsWith(TEXT("l_"))) P = Rt ? HandR : HandL; W[i] = P;
		}
	};
	Fill(A, Ref, Part); if (B) Fill(B, RefH, PartH); if (Index(TEXT("l_foot")) < 0) { UE_LOG(LogByGame, Warning, TEXT("BYBODY wrong skeleton")); return false; }
	P0 = Rest(TEXT("root")); S0[0] = Rest(TEXT("c_spine0")); S0[1] = Rest(TEXT("c_spine1")); S0[2] = Rest(TEXT("c_spine2")); S0[3] = Rest(TEXT("c_spine3")); N0 = Fru(4.2, 0, 157.5);
	for (int32 k = 0; k < 2; ++k)
	{
		const FString S = k ? TEXT("r_") : TEXT("l_"); const FVector A1 = Rest(*(S + TEXT("upleg_twist1_proc"))); Knee0[k] = Rest(*(S + TEXT("lowleg"))); Hip0[k] = A1 + (A1 - Rest(*(S + TEXT("upleg_twist2_proc")))); Ank0[k] = Rest(*(S + TEXT("foot"))); Ball0[k] = Rest(*(S + TEXT("ball"))); Sh0[k] = Rest(*(S + TEXT("uparm_twist0_proc"))); El0[k] = Rest(*(S + TEXT("uparm_twist4_proc"))); Wr0[k] = Rest(*(S + TEXT("wrist")));
	}
	Curl.Init(FTransform::Identity, Ref.Num()); Fingers.Reset();          // the film's hands lie flat: here they hang loose, and close when he runs
	for (const TCHAR* S : {TEXT("l_"), TEXT("r_")})
	{
		auto Nm = [&](const TCHAR* F, const TCHAR* J) { return FString(S) + F + J; }; const FVector Wr = Rest(*Nm(TEXT("wrist"), TEXT(""))); FVector N = ((Rest(*Nm(TEXT("index"), TEXT("1"))) - Wr) ^ (Rest(*Nm(TEXT("pinky"), TEXT("1"))) - Wr)).GetSafeNormal(); if (((Rest(*Nm(TEXT("thumb"), TEXT("3"))) - Wr) | N) < 0) N = -N; float Add = 0;
		for (const TCHAR* F : {TEXT("thumb"), TEXT("index"), TEXT("middle"), TEXT("ring"), TEXT("pinky")})
		{
			FFinger G; const bool bTh = F[0] == 't'; const TCHAR* J[] = {TEXT("1"), TEXT("2"), TEXT("3"), TEXT("_null")}; bool bOk = true; for (int32 j = 0; j < 4; ++j) { G.B[j] = Index(*Nm(F, J[j])); if (j < 3) { bOk &= G.B[j] >= 0; if (bOk) G.P[j] = Ref[G.B[j]].GetLocation(); } } if (!bOk) continue;
			G.Axis = ((G.P[2] - G.P[0]) ^ N).GetSafeNormal(); const float L0[] = {bTh ? 4.f : 13 + Add, bTh ? 8.f : 22 + Add, bTh ? 10.f : 14 + Add}, F0[] = {bTh ? 14.f : 58.f, bTh ? 24.f : 78.f, bTh ? 34.f : 46.f}; for (int32 j = 0; j < 3; ++j) { G.Loose[j] = L0[j]; G.Fist[j] = F0[j]; } Fingers.Add(G); if (!bTh) Add += 3.5f;
		}
		if (Fingers.Num() % 5 == 0 && Fingers.Num())
		{	// the model's thumb stands off sideways. Hanging it lies along the index finger, in the fist it lies on it
			FFinger& Th = Fingers[Fingers.Num() - 5]; const FFinger& In = Fingers[Fingers.Num() - 4]; const FVector Side = (In.P[0] - Fingers.Last().P[0]).GetSafeNormal(), Tip = Th.P[2] + (Th.P[2] - Th.P[1]) * .9f;
			auto Swing = [&](float L, float F, const FVector& To) { return FQuat::FindBetweenVectors(Th.Bend(L, F, 2).TransformPosition(Tip) - Th.P[0], To - Th.P[0]); };
			Th.QLoose = Swing(1, 0, In.P[0] + (In.P[0] - Wr).GetSafeNormal() * 1.5f + N * 2.2f + Side * 1.2f); Th.QFist = Swing(0, 1, (In.Bend(0, 1, 0).TransformPosition(In.P[1]) + In.Bend(0, 1, 1).TransformPosition(In.P[2])) / 2 + N * 1.5f + Side * .6f);
		}
	}
	UE_LOG(LogByGame, Display, TEXT("BYBODY ready: %d bones, ankle %s, knee %s, shoulder %s"), Ref.Num(), *Ank0[1].ToCompactString(), *Knee0[1].ToCompactString(), *Sh0[1].ToCompactString()); return bReady = true;
}
FTransform AByBody::FFinger::Bend(float LooseW, float FistW, int32 To, FTransform* Each) const
{
	FTransform T = About(FQuat::Slerp(FQuat::Slerp(FQuat::Identity, QLoose, LooseW), QFist, FistW), P[0], P[0]); for (int32 j = 0; j <= To; ++j) { T = About(FQuat(Axis, FMath::DegreesToRadians(Loose[j] * LooseW + Fist[j] * FistW)), P[j], P[j]) * T; if (Each) Each[j] = T; } return T;
}
bool AByBody::Ground(FVector& P) const { FHitResult H; FCollisionQueryParams Q(TEXT("ByFoot"), true, this); if (GetOwner()) Q.AddIgnoredActor(GetOwner()); if (!GetWorld()->LineTraceSingleByChannel(H, P + FVector(0, 0, 42), P - FVector(0, 0, 55), ECC_Pawn, Q) || H.bStartPenetrating) return false; P.Z = H.ImpactPoint.Z; return true; }
void AByBody::Put(UPoseableMeshComponent* M, const TArray<uint8>& W, const TArray<FTransform>& R, const FTransform* D, const TArray<FTransform>* X) const
{
	if (!M->GetSkinnedAsset() || M->BoneSpaceTransforms.Num() != R.Num()) return; const FReferenceSkeleton& K = M->GetSkinnedAsset()->GetRefSkeleton(); TArray<FTransform, TInlineAllocator<160>> C; C.SetNum(R.Num()); C[0] = R[0]; M->BoneSpaceTransforms[0] = R[0];
	for (int32 i = 1; i < R.Num(); ++i) { C[i] = X ? R[i] * (*X)[i] * D[W[i]] : R[i] * D[W[i]]; M->BoneSpaceTransforms[i] = C[i].GetRelativeTransform(C[K.GetParentIndex(i)]); } M->RefreshBoneTransforms(); M->MarkRenderTransformDirty(); M->MarkRenderDynamicDataDirty();
}
void AByBody::Pose(const FByPose& P)
{
	if (!bReady) return; const float Yaw = FMath::Lerp(P.Yaw, P.Yaw + FMath::FindDeltaAngleDegrees(P.Yaw, P.SitYaw), FMath::Min(1.f, P.Sit * 2)); const FTransform W(FRotator(0, Yaw + 90, 0), P.Feet); const float Dt = P.Dt, Speed = P.Vel.Size(); SetActorTransform(W);
	const FVector Fw = FRotator(0, Yaw, 0).Vector(), Rt(-Fw.Y, Fw.X, 0), Go = Speed > 15 ? FVector(P.Vel / Speed, 0) : Fw; const float U = FMath::Frac(P.Phase), Fo = Speed > 15 ? FVector::DotProduct(Go, Fw) : 1; const bool bWalk = P.Moving > .12f && !P.bAir && P.Sit <= 0; const int32 Next = (P.Steps + 1) & 1; const float Stance = FMath::Lerp(1.22f, .70f, P.Run), Ahead = P.Len * FMath::Lerp(.46f, .28f, P.Run);
	const FVector Base(P.Neck.X - Fw.X * 10.6, P.Neck.Y - Fw.Y * 10.6, P.Feet.Z);                      // between the ankles: the eye is well in front of them
	// ---- the feet, in the world
	for (int32 k = 0; k < 2; ++k)
	{
		FFoot& F = Foot[k]; const float Sd = k ? 1 : -1; auto Home = [&] { FVector H = Base + Rt * Sd * 10.5f + Fw * (k ? 1.5f : -2.5f); if (P.Sit > 0) H = FMath::Lerp(H, FVector(P.Neck.X, P.Neck.Y, P.Feet.Z) + Rt * Sd * 12 + Fw * (k ? 31 : 38), P.Sit); if (!P.bAir) Ground(H); else H.Z = P.Feet.Z + (k ? 4 : 10); return H; };
		if (bNew) { F.At = Home(); F.Yaw = Yaw; F.T = 1; F.bDown = true; F.Tip = 0; continue; }
		if (P.bAir) { const FVector H = Home(); F.At = FMath::Lerp(F.At, H, By::Lag(Dt, .07f)); F.Tip += (-22 - F.Tip) * By::Lag(Dt, .08f); F.Yaw = Yaw; F.bDown = false; F.T = 1; continue; }
		if (bWalk)
		{
			const float Ph = k == Next ? U + 1 : U; if (Ph < Stance)
			{	// on the ground: heel first, flat, then the heel comes up
				if (!F.bDown) { F.bDown = true; F.Yaw = Yaw; Ground(F.At); } F.T = 1; const float Lift = By::SS(Stance * .52f, Stance, Ph); F.Tip = (1 - By::SS(0, .16f, Ph)) * FMath::Lerp(15.f, 2.f, P.Run) * Fo - Lift * FMath::Lerp(38.f, 48.f, P.Run) * FMath::Max(0.f, Fo);
				const float Far = FVector::Dist2D(F.At, Base); if (Far > P.Len * 1.15f + 18) { F.At = FMath::Lerp(F.At, FVector(Base.X, Base.Y, F.At.Z), 1 - (P.Len * 1.15f + 18) / Far); }
			}
			else
			{	// in the air: from where it stood to where it will land
				if (F.bDown || F.T < 1) { F.bDown = false; F.From = F.At; F.FromYaw = F.Yaw; F.T = 1; } const float X = FMath::Clamp((Ph - Stance) / (2 - Stance), 0.f, 1.f); FVector L = Base + Go * ((2 - Ph) * P.Len + Ahead) + Rt * Sd * FMath::Lerp(7.5f, 4.5f, P.Run); if (!Ground(L)) L.Z = P.Feet.Z;
				const float S = By::Ease(FMath::Pow(X, .9f)); F.At = FMath::Lerp(F.From, L, S); F.At.Z += FMath::Sin(PI * FMath::Pow(X, .8f)) * FMath::Lerp(4.5f, 24.f, P.Run) * FMath::Clamp(P.Len / 60, .4f, 1.f); F.Yaw = F.FromYaw + FMath::FindDeltaAngleDegrees(F.FromYaw, Yaw) * S;
				F.Tip = FMath::Lerp(-FMath::Lerp(38.f, 62.f, P.Run) * FMath::Max(0.f, Fo), FMath::Lerp(15.f, 2.f, P.Run) * Fo, By::SS(.05f, .85f, X));
			}
		}
		else
		{	// standing: a foot that is left behind or twisted takes a small step, one after the other
			const FVector H = Home(); if (F.T >= 1) { if (!F.bDown) { F.From = F.At; F.FromYaw = F.Yaw; F.T = 0; F.bDown = true; } else if ((FVector::Dist2D(F.At, H) > (P.Sit > 0 ? 3 : 9) || FMath::Abs(FMath::FindDeltaAngleDegrees(F.Yaw, Yaw)) > 28 || FMath::Abs(F.At.Z - H.Z) > 4) && Foot[1 - k].T >= 1) { F.From = F.At; F.FromYaw = F.Yaw; F.T = 0; } }
			if (F.T < 1) { F.T = FMath::Min(1.f, F.T + Dt / .34f); const float S = By::Ease(F.T); F.At = FMath::Lerp(F.From, H, S); F.At.Z += FMath::Sin(PI * F.T) * 3.5f; F.Yaw = F.FromYaw + FMath::FindDeltaAngleDegrees(F.FromYaw, Yaw) * S; F.Tip = -14 * FMath::Sin(PI * F.T); } else F.Tip = FMath::Lerp(F.Tip, 0.f, By::Lag(Dt, .06f));
		}
	}
	bNew = false;
	// ---- the trunk hangs from the neck, so it never gets between the eye and the world
	const float Tw = P.Moving * (1 - P.Sit) * FMath::Cos(PI * U) * ((P.Steps & 1) ? -1.f : 1.f);                                         // Tw: +1 when the left foot has just landed in front
	const float Down = By::SS(28.f, 72.f, -P.Pitch);                                                                                    // looking down: the head goes forward over the feet, the belly goes back
	const float LeanC = FMath::Lerp(FMath::Lerp(1.f, 9.f, P.Run * P.Moving), 38.f, P.Crouch) * (1 - P.Sit) + FMath::Lerp(-9.f, 5.f, Down) * P.Sit, LeanP = LeanC * .45f - 12 * P.Sit; FTransform D[Parts]; FQuat Q[5]; Q[0] = FQuat(FVector(0, 0, 1), FMath::DegreesToRadians(Tw * 5 * Fo)) * Tilt(LeanP);
	const FQuat Chest = FQuat(FVector(0, 0, 1), FMath::DegreesToRadians(-Tw * 5 * Fo)) * Tilt(LeanC); for (int32 i = 1; i < 5; ++i) Q[i] = FQuat::Slerp(Q[0], Chest, i / 4.f);
	FVector C[5]; C[0] = FVector::ZeroVector; C[1] = Q[0].RotateVector(S0[0] - P0); C[2] = C[1] + Q[1].RotateVector(S0[1] - S0[0]); C[3] = C[2] + Q[2].RotateVector(S0[2] - S0[1]); C[4] = C[3] + Q[3].RotateVector(S0[3] - S0[2]); const FVector Top = C[4] + Q[4].RotateVector(N0 - S0[3]); FVector Pe = W.InverseTransformPosition(P.Neck) - Top - Fru(FMath::Lerp(8.5f, 11.f, P.Sit) * Down, 0, FMath::Lerp(1.f, 3.f, P.Sit) * Down);
	// ---- the legs reach the ground: if not, the hips sink a little
	FVector An[2]; FQuat Fq[2]; FVector Hp[2]; float Need = 0; const float L1 = FVector::Dist(Hip0[1], Knee0[1]), L2 = FVector::Dist(Knee0[1], Ank0[1]), Lg = L1 + L2 - .25f;
	for (int32 k = 0; k < 2; ++k)
	{
		const FFoot& F = Foot[k]; const FVector S = W.InverseTransformPosition(F.At); const FQuat Yq(FVector(0, 0, 1), FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Yaw, F.Yaw))); Fq[k] = Yq * Tilt(-F.Tip); const FVector Under(Ank0[k].X, Ank0[k].Y, 0), Pv = F.Tip < 0 ? FVector(Ball0[k].X, Ball0[k].Y, 0) : Under - Fru(5.5, 0, 0);      // turns over the ball when the heel lifts, over the heel when it lands
		An[k] = S + Yq.RotateVector(Pv - Under) + Fq[k].RotateVector(Ank0[k] - Pv); Hp[k] = Pe + Q[0].RotateVector(Hip0[k] - P0); const FVector V = An[k] - Hp[k]; const double Hz2 = V.X * V.X + V.Y * V.Y; if (Hz2 < Lg * Lg) Need = FMath::Max(Need, (float)(-V.Z - FMath::Sqrt(Lg * Lg - Hz2)));
	}
	Need = FMath::Clamp(Need, 0.f, 9.f); Drop += (Need - Drop) * (Need > Drop ? By::Lag(Dt, .02f) : By::Lag(Dt, .08f)); Pe.Z -= Drop; for (int32 k = 0; k < 2; ++k) Hp[k].Z -= Drop;
	D[Pelvis] = About(Q[0], P0, Pe); for (int32 i = 0; i < 4; ++i) D[Spine0 + i] = About(Q[i + 1], S0[i], Pe + FVector(0, 0, Drop * (i + 1) / 4.f) + C[i + 1]);
	const FVector X(1, 0, 0); for (int32 k = 0; k < 2; ++k)
	{
		FVector V = An[k] - Hp[k]; const double L = FMath::Clamp(V.Size(), 20., (double)Lg); const FVector Di = V.GetSafeNormal(); An[k] = Hp[k] + Di * FMath::Min(V.Size(), (double)L1 + L2 - .05); const double A = (L * L + L1 * L1 - L2 * L2) / (2 * L), H = FMath::Sqrt(FMath::Max(0., L1 * L1 - A * A)); FVector Kf = Fru(1, (k ? 1 : -1) * (.10 + .16 * P.Sit), .02); Kf = (Kf - Di * (Kf | Di)).GetSafeNormal(); const FVector Kn = Hp[k] + Di * A + Kf * H;
		D[ThighL + k] = About(Aim(Knee0[k] - Hip0[k], X, Kn - Hp[k], X), Hip0[k], Hp[k]); D[ShinL + k] = About(Aim(Ank0[k] - Knee0[k], X, An[k] - Kn, X), Knee0[k], Kn); D[FootL + k] = About(Fq[k], Ank0[k], An[k]); const FFoot& F = Foot[k]; const FVector Bl = D[FootL + k].TransformPosition(Ball0[k]); D[ToeL + k] = F.Tip < 0 ? About(FQuat::Slerp(Fq[k], FQuat(FVector(0, 0, 1), FMath::DegreesToRadians(FMath::FindDeltaAngleDegrees(Yaw, F.Yaw))), F.bDown ? .85f : .35f), Ball0[k], Bl) : D[FootL + k];
		// ---- the arms swing against the legs
		const float Sd = k ? 1 : -1, Am = FMath::Lerp(15.f, 32.f, P.Run) * P.Moving * FMath::Clamp(P.Len / 60, .3f, 1.2f), Al = FMath::DegreesToRadians(FMath::Lerp(Tw * Sd * Am * Fo + FMath::Lerp(1.f, -10.f, P.Run) + LeanC * .2f, 18.f, P.Sit)), Be = FMath::DegreesToRadians(FMath::Lerp(FMath::Lerp(14.f + 7 * Tw * Sd * P.Moving, 82.f, P.Run * P.Moving), 58.f, P.Sit)), Ot = FMath::Lerp(.15f, .22f, P.Sit);
		const FVector Ud = Fru(FMath::Sin(Al), Sd * Ot, -FMath::Cos(Al)).GetSafeNormal(), Fd = Fru(FMath::Sin(Al + Be), Sd * Ot * -.35f, -FMath::Cos(Al + Be)).GetSafeNormal(), U0 = (El0[k] - Sh0[k]).GetSafeNormal(), F0 = (Wr0[k] - El0[k]).GetSafeNormal(); const FVector H0 = (U0 ^ F0).GetSafeNormal(), H1 = (Ud ^ Fd).GetSafeNormal(); const FVector Sh = D[Spine3].TransformPosition(Sh0[k]), El = Sh + Ud * FVector::Dist(El0[k], Sh0[k]);
		D[UpArmL + k] = About(Aim(U0, H0, Ud, H1), Sh0[k], Sh); D[ForeL + k] = About(Aim(F0, H0, Fd, H1), El0[k], El); D[HandL + k] = D[ForeL + k];
	}
	const float Fist = P.Run * P.Moving, Loose = 1 - .45f * P.Sit;
	for (const FFinger& F : Fingers) { FTransform E[3]; const FTransform T = F.Bend(Loose * (1 - Fist), Fist, 2, E); for (int32 j = 0; j < 3; ++j) Curl[F.B[j]] = E[j]; if (F.B[3] >= 0) Curl[F.B[3]] = T; }
	Put(Body, Part, Ref, D, &Curl); if (RefH.Num()) { Put(Skull, PartH, RefH, D, nullptr); Put(Face, PartH, RefH, D, nullptr); }
}
