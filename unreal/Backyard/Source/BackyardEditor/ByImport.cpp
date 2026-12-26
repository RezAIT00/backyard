#include "ByImport.h"
#include "AssetRegistry/AssetRegistryModule.h"
#include "Components/InstancedStaticMeshComponent.h"
#include "Dom/JsonObject.h"
#include "Engine/StaticMesh.h"
#include "Engine/StaticMeshActor.h"
#include "Engine/World.h"
#include "HAL/FileManager.h"
#include "Materials/MaterialInterface.h"
#include "MeshDescription.h"
#include "Misc/FileHelper.h"
#include "Misc/PackageName.h"
#include "Misc/Paths.h"
#include "PhysicsEngine/BodySetup.h"
#include "Serialization/JsonReader.h"
#include "Serialization/JsonSerializer.h"
#include "StaticMeshAttributes.h"
#include "UObject/Package.h"
#include "UObject/SavePackage.h"
DEFINE_LOG_CATEGORY_STATIC(LogBy, Log, All);

int32 UByImport::BuildMeshes(const FString& Dir, const FString& Area, const FString& Package, const TMap<FString, UMaterialInterface*>& Materials, const FString& Only)
{
	FString Text; TSharedPtr<FJsonObject> J;
	if (!FFileHelper::LoadFileToString(Text, *(Dir / Area + TEXT(".json"))) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(Text), J)) { UE_LOG(LogBy, Error, TEXT("cannot read %s/%s.json"), *Dir, *Area); return 0; }
	TUniquePtr<FArchive> Bin(IFileManager::Get().CreateFileReader(*(Dir / Area + TEXT(".bin")))); if (!Bin) { UE_LOG(LogBy, Error, TEXT("no .bin")); return 0; }
	int32 Built = 0; TArray<UStaticMesh*> Batch; TArray<UPackage*> Packs; int64 BatchTris = 0;
	auto Flush = [&]()
	{
		if (!Batch.Num()) return;
		UStaticMesh::BatchBuild(Batch, true);
		for (int32 i = 0; i < Batch.Num(); ++i)
		{
			UStaticMesh* M = Batch[i]; M->PostEditChange(); FAssetRegistryModule::AssetCreated(M); Packs[i]->MarkPackageDirty();
			FSavePackageArgs A; A.TopLevelFlags = RF_Public | RF_Standalone; A.SaveFlags = SAVE_NoError;
			if (!UPackage::SavePackage(Packs[i], M, *FPackageName::LongPackageNameToFilename(Packs[i]->GetName(), FPackageName::GetAssetPackageExtension()), A)) UE_LOG(LogBy, Error, TEXT("could not save %s"), *M->GetName());
			M->ClearFlags(RF_Standalone);
		}
		Built += Batch.Num(); UE_LOG(LogBy, Display, TEXT("BY %s built %d meshes, last batch %lld tris"), *Area, Built, BatchTris); Batch.Reset(); Packs.Reset(); BatchTris = 0; CollectGarbage(GARBAGE_COLLECTION_KEEPFLAGS);
	};
	// what world/src/*/over.json takes out of ray tracing (rt 0: dense pile and fibres) needs no ray tracing structure in video memory either
	TSet<FString> NoRays; { const FString Src = FPaths::ConvertRelativePathToFull(FPaths::ProjectDir() / TEXT("../../world/src")); TArray<FString> F; IFileManager::Get().FindFilesRecursive(F, *Src, TEXT("over.json"), true, false); for (const FString& X : F) { FString T; TSharedPtr<FJsonObject> O; if (!FFileHelper::LoadFileToString(T, *X) || !FJsonSerializer::Deserialize(TJsonReaderFactory<>::Create(T), O) || !O) continue; for (const auto& K : O->Values) { const TSharedPtr<FJsonObject>* E; double Rt = 1; if (K.Value->TryGetObject(E) && (*E)->TryGetNumberField(TEXT("rt"), Rt) && Rt == 0) NoRays.Add(FString(*K.Key)); } } }
	for (const TSharedPtr<FJsonValue>& V : J->GetArrayField(TEXT("meshes")))
	{
		const TSharedPtr<FJsonObject> R = V->AsObject(); const FString Name = R->GetStringField(TEXT("name")).Replace(TEXT("."), TEXT("_")).Replace(TEXT(" "), TEXT("_"));
		if (!Only.IsEmpty() && !Name.MatchesWildcard(Only)) continue;
		const int32 NV = R->GetIntegerField(TEXT("nv")), NT = R->GetIntegerField(TEXT("nt")); if (!NV || !NT) continue;
		TArray<FVector3f> P, N; TArray<int32> I, S; TArray<FVector2f> U; TArray<FVector4f> C;
		const int32 NU = R->HasField(TEXT("nuv")) ? FMath::Clamp((int32)R->GetIntegerField(TEXT("nuv")), 1, 4) : 1;      // optional: more UV sets, one block of NT*3 after the other
		P.SetNumUninitialized(NV); I.SetNumUninitialized(NT * 3); N.SetNumUninitialized(NT * 3); U.SetNumUninitialized(NT * 3 * NU); C.SetNumUninitialized(NT * 3); S.SetNumUninitialized(NT);
		Bin->Seek((int64)R->GetNumberField(TEXT("off")));
		Bin->Serialize(P.GetData(), P.Num() * 12ll); Bin->Serialize(I.GetData(), I.Num() * 4ll); Bin->Serialize(N.GetData(), N.Num() * 12ll); Bin->Serialize(U.GetData(), U.Num() * 8ll); Bin->Serialize(C.GetData(), C.Num() * 16ll); Bin->Serialize(S.GetData(), S.Num() * 4ll);
		UPackage* Pack = CreatePackage(*(Package / Name)); Pack->FullyLoad();
		UStaticMesh* M = FindObject<UStaticMesh>(Pack, *Name); if (!M) M = NewObject<UStaticMesh>(Pack, *Name, RF_Public | RF_Standalone); M->SetFlags(RF_Public | RF_Standalone);
		M->PreEditChange(nullptr); M->bSupportRayTracing = !NoRays.Contains(Name); if (!M->bSupportRayTracing) UE_LOG(LogBy, Display, TEXT("BY %s without ray tracing"), *Name); M->GetStaticMaterials().Reset(); M->SetNumSourceModels(1);
		FMeshDescription D; FStaticMeshAttributes A(D); A.Register();
		TArray<FPolygonGroupID> G; TArray<bool> LeafSlot; bool bGlass = true, bLeaf = false;
		for (const TSharedPtr<FJsonValue>& SV : R->GetArrayField(TEXT("slots")))
		{
			const TArray<TSharedPtr<FJsonValue>>& K = SV->AsArray(); const FString Kind = K[0]->AsString(), Key = Kind + TEXT("|") + K[1]->AsString(); bGlass &= Kind == TEXT("glass"); bLeaf |= Kind == TEXT("leaf"); LeafSlot.Add(Kind == TEXT("leaf"));
			UMaterialInterface* const* Mat = Materials.Find(Key); if (!Mat) UE_LOG(LogBy, Warning, TEXT("BY no material for %s (%s)"), *Key, *Name);
			const FName SN(*FString::Printf(TEXT("%s_%d"), *K[1]->AsString(), G.Num())); M->GetStaticMaterials().Add(FStaticMaterial(Mat ? *Mat : nullptr, SN, SN));
			FPolygonGroupID Id = D.CreatePolygonGroup(); A.GetPolygonGroupMaterialSlotNames()[Id] = SN; G.Add(Id);
		}
		D.ReserveNewVertices(NV); D.ReserveNewVertexInstances(NT * 3); D.ReserveNewTriangles(NT);
		TVertexAttributesRef<FVector3f> VP = A.GetVertexPositions(); auto VN = A.GetVertexInstanceNormals(); auto VU = A.GetVertexInstanceUVs(); auto VC = A.GetVertexInstanceColors(); VU.SetNumChannels(NU);
		for (const FVector3f& X : P) VP[D.CreateVertex()] = X;
		for (int32 t = 0; t < NT; ++t)
		{
			const int32 a = I[t * 3], b = I[t * 3 + 1], c = I[t * 3 + 2]; if (a == b || b == c || a == c) continue;
			FVertexInstanceID W[3];
			for (int32 k = 0; k < 3; ++k) { const int32 q = t * 3 + k; W[k] = D.CreateVertexInstance(FVertexID(I[q])); VN[W[k]] = N[q]; for (int32 h = 0; h < NU; ++h) VU.Set(W[k], h, U[h * NT * 3 + q]); VC[W[k]] = C[q]; }
			D.CreateTriangle(G[S[t]], TArray<FVertexInstanceID>{W[0], W[1], W[2]});   // mirroring Y already turned the winding into Unreal's
		}
		FStaticMeshSourceModel& SM = M->GetSourceModel(0); SM.BuildSettings.bRecomputeNormals = false; SM.BuildSettings.bRecomputeTangents = true; SM.BuildSettings.bUseMikkTSpace = true; SM.BuildSettings.bGenerateLightmapUVs = false; SM.BuildSettings.bUseFullPrecisionUVs = true; SM.BuildSettings.bRemoveDegenerates = false; SM.BuildSettings.DistanceFieldResolutionScale = bLeaf ? 0.f : 1.f;
		double V1 = 0; if (R->TryGetNumberField(TEXT("df"), V1)) SM.BuildSettings.DistanceFieldResolutionScale = (float)V1;
		M->CreateMeshDescription(0, MoveTemp(D)); M->CommitMeshDescription(0);
		// the section list has to stand before the first build: with r.GenerateMeshDistanceFields=False Unreal makes the light cards for Lumen during it, and without sections it stores "no cards" for good, the mesh then counts as black for bounced light
		{ FMeshSectionInfoMap& SI = M->GetSectionInfoMap(); FMeshSectionInfoMap& SO = M->GetOriginalSectionInfoMap(); SI.Clear(); SO.Clear(); for (int32 i = 0; i < M->GetStaticMaterials().Num(); ++i) { SI.Set(0, i, FMeshSectionInfo(i)); SO.Set(0, i, FMeshSectionInfo(i)); } }
		FMeshNaniteSettings NS = M->GetNaniteSettings(); NS.bEnabled = !bGlass; NS.ShapePreservation = bLeaf ? ENaniteShapePreservation::PreserveArea : ENaniteShapePreservation::None; NS.FallbackPercentTriangles = NT > 20000 ? .05f : 1.f; NS.FallbackTarget = ENaniteFallbackTarget::PercentTriangles;
		if (NT > 20000 && !bLeaf)
		{	// the fallback mesh is also what feet and hands touch and what light rays hit: keep it within 4 mm of the real surface
			double Area = 0; FBox3f Bx(ForceInit); for (const FVector3f& X : P) Bx += X; for (int32 t = 0; t < NT; ++t) Area += ((P[I[t * 3 + 1]] - P[I[t * 3]]) ^ (P[I[t * 3 + 2]] - P[I[t * 3]])).Size() * .5; const FVector3f Z = Bx.GetSize(); const double Size = FMath::Sqrt(FMath::Min(2 * Area, 2. * (Z.X * Z.Y + Z.Y * Z.Z + Z.X * Z.Z)));
			NS.FallbackTarget = ENaniteFallbackTarget::RelativeError; NS.FallbackRelativeError = Size > 1 ? float(100 * .4 / Size) : .1f;
		}
		// optional wishes per mesh: shape = none|area|voxel (or 0 1 2), fallback = part of the triangles, rays = voxel rays, resid = KB that always stay in memory (-1 all: small plants whose shadow is drawn once), nocol = no collision
		FString Sh; if (R->TryGetNumberField(TEXT("shape"), V1)) NS.ShapePreservation = (ENaniteShapePreservation)FMath::Clamp((int32)V1, 0, 2); else if (R->TryGetStringField(TEXT("shape"), Sh)) NS.ShapePreservation = Sh == TEXT("voxel") ? ENaniteShapePreservation::Voxelize : Sh == TEXT("area") ? ENaniteShapePreservation::PreserveArea : ENaniteShapePreservation::None;
		if (R->TryGetNumberField(TEXT("fallback"), V1)) { NS.FallbackPercentTriangles = (float)V1; NS.FallbackTarget = ENaniteFallbackTarget::PercentTriangles; } if (R->TryGetNumberField(TEXT("rays"), V1)) NS.NumRays = (int32)V1; if (R->TryGetNumberField(TEXT("resid"), V1)) NS.TargetMinimumResidencyInKB = V1 < 0 ? MAX_uint32 : (uint32)V1; M->SetNaniteSettings(NS);
		M->SetLightMapResolution(4); M->CreateBodySetup(); UBodySetup* BS = M->GetBodySetup(); BS->CollisionTraceFlag = CTF_UseComplexAsSimple; BS->AggGeom.EmptyElements(); BS->InvalidatePhysicsData();
		int32 Col = -1; const TSharedPtr<FJsonObject>* Opt; if (R->TryGetObjectField(TEXT("opt"), Opt) && (*Opt)->TryGetNumberField(TEXT("col"), V1)) Col = (int32)V1; bool bNC = false; if (R->TryGetBoolField(TEXT("nocol"), bNC) && bNC) Col = 0;       // ue_col: 0 nothing, 1 the mesh itself, 2 one box around it
		if (Col == 0) BS->CollisionTraceFlag = CTF_UseSimpleAsComplex;
		else if (Col == 2) { FBox3f Bx(ForceInit); for (const FVector3f& X : P) Bx += X; FKBoxElem E(Bx.GetSize().X, Bx.GetSize().Y, Bx.GetSize().Z); E.Center = FVector(Bx.GetCenter()); BS->AggGeom.BoxElems.Add(E); BS->CollisionTraceFlag = CTF_UseSimpleAsComplex; }
		else if (bLeaf && Col != 1)
		{	// plants: nobody bumps into leaves, only into the trunk. Found from the wood between 0.2 and 1.7 m
			float Lo = MAX_flt; for (const FVector3f& X : P) Lo = FMath::Min(Lo, X.Z); TArray<float> Xs, Ys, Ds; for (int32 t = 0; t < NT; ++t) if (!LeafSlot[S[t]]) for (int32 k = 0; k < 3; ++k) { const FVector3f& X = P[I[t * 3 + k]]; if (X.Z > Lo + 20 && X.Z < Lo + 170) { Xs.Add(X.X); Ys.Add(X.Y); } }
			BS->CollisionTraceFlag = CTF_UseSimpleAsComplex; if (Xs.Num() > 30) { TArray<float> A1 = Xs, A2 = Ys; A1.Sort(); A2.Sort(); const float Cx = A1[A1.Num() / 2], Cy = A2[A2.Num() / 2]; for (int32 i = 0; i < Xs.Num(); ++i) Ds.Add(FMath::Sqrt(FMath::Square(Xs[i] - Cx) + FMath::Square(Ys[i] - Cy))); Ds.Sort(); const float Rd = Ds[Ds.Num() / 2]; if (Rd > 3.5f && Rd < 95) { FKSphylElem E(Rd, FMath::Max(10.f, 230 - 2 * Rd)); E.Center = FVector(Cx, Cy, Lo + 105); BS->AggGeom.SphylElems.Add(E); } }
		}
		Batch.Add(M); Packs.Add(Pack); BatchTris += NT; if (Batch.Num() >= 200 || BatchTris > 6000000) Flush();
	}
	Flush(); return Built;
}

AActor* UByImport::PlaceMesh(UWorld* World, UStaticMesh* Mesh, FVector Pos, FRotator Rot, FVector Scale, const FString& Label, bool bMovable)
{
	if (!World || !Mesh) return nullptr; AStaticMeshActor* A = World->SpawnActor<AStaticMeshActor>(Pos, Rot); if (!A) return nullptr;
	A->SetActorLabel(Label); A->SetActorScale3D(Scale); UStaticMeshComponent* C = A->GetStaticMeshComponent(); C->SetMobility(bMovable ? EComponentMobility::Movable : EComponentMobility::Static); C->SetStaticMesh(Mesh); C->MarkRenderStateDirty(); A->MarkPackageDirty(); return A;
}

AActor* UByImport::PlaceInstances(UWorld* World, UStaticMesh* Mesh, const FString& Dir, const FString& Name, int32 NumCustom, bool bCollision, float CullEndCm)
{
	TArray<uint8> B; if (!World || !Mesh || !FFileHelper::LoadFileToArray(B, *(Dir / Name + TEXT(".inst")))) { UE_LOG(LogBy, Error, TEXT("BY cannot place %s"), *Name); return nullptr; }
	const float* F = reinterpret_cast<const float*>(B.GetData()); const int32 Num = B.Num() / 64; TArray<FTransform> T; T.Reserve(Num);
	for (int32 i = 0; i < Num; ++i, F += 16) { FMatrix X; for (int32 r = 0; r < 4; ++r) for (int32 c = 0; c < 4; ++c) X.M[c][r] = F[r * 4 + c]; T.Add(FTransform(X)); }
	AActor* A = World->SpawnActor<AActor>(); A->SetActorLabel(Name); UInstancedStaticMeshComponent* C = NewObject<UInstancedStaticMeshComponent>(A, TEXT("Instances"), RF_Transactional);
	A->SetRootComponent(C); A->AddInstanceComponent(C); C->SetMobility(EComponentMobility::Static); C->SetStaticMesh(Mesh); 
	// copies collide by themselves when a person would notice: trunks, and solid things from knee height up. ue_col=0 or 1 in Blender decides otherwise
	const UBodySetup* BS = Mesh->GetBodySetup(); const FVector Z = Mesh->GetBounds().BoxExtent * 2 * (Num ? T[0].GetScale3D().GetAbsMax() : 1); const bool bSimple = BS && BS->CollisionTraceFlag == CTF_UseSimpleAsComplex; const bool bSolid = bSimple ? BS->AggGeom.GetElementCount() > 0 : Z.Z > 35 && Z.GetMax() > 60 && Num <= 4000; if (bSolid && !bCollision) { bCollision = true; UE_LOG(LogBy, Display, TEXT("BY %s: %d copies collide"), *Name, Num); }
	C->SetCollisionEnabled(bCollision ? ECollisionEnabled::QueryAndPhysics : ECollisionEnabled::NoCollision); C->SetCullDistances(0, (int32)CullEndCm); C->SetNumCustomDataFloats(NumCustom); C->RegisterComponent(); C->AddInstances(T, false, true);
	TArray<uint8> K; if (NumCustom > 0 && FFileHelper::LoadFileToArray(K, *(Dir / Name + TEXT(".cust")))) { const float* Q = reinterpret_cast<const float*>(K.GetData()); for (int32 i = 0; i < Num; ++i) C->SetCustomData(i, TArrayView<const float>(Q + i * NumCustom, NumCustom), false); }
	C->MarkRenderStateDirty(); A->MarkPackageDirty(); return A;
}
