"""second test of the dark patch on glass, and the price of the smooth shadow edge -> win2.json"""
import json; R="C:/Backyard/"; S0=json.load(open(R+"world/src/LIGHT/win.json"))["shots"]; W={s["name"][5:]:s for s in S0 if s["name"].startswith("base_")}; N={s["name"]:s for s in S0}; S=[]
B=["ShowFlag.InstancedFoliage 1","ShowFlag.InstancedStaticMeshes 1","r.Shadow.Virtual.PageDilationBorderSizeDirectional 0.05","r.Shadow.Virtual.PageMarkingPixelStrideX 2","r.Shadow.Virtual.PageMarkingPixelStrideY 2","r.Shadow.Virtual.Clipmap.FirstCoarseLevel 15","r.Shadow.Virtual.CoarsePagePixelThresholdDynamic 16","r.Shadow.Virtual.CoarsePagePixelThresholdStatic 1","r.Shadow.Virtual.CoarsePagePixelThresholdDynamicNanite 4","r.Shadow.Virtual.SMRT.AdaptiveRayCount 1"]
V=dict(base=[],nofol=["ShowFlag.InstancedFoliage 0","ShowFlag.InstancedStaticMeshes 0"],dil=["r.Shadow.Virtual.PageDilationBorderSizeDirectional 1"],stride=["r.Shadow.Virtual.PageMarkingPixelStrideX 1","r.Shadow.Virtual.PageMarkingPixelStrideY 1"],coarse=["r.Shadow.Virtual.CoarsePagePixelThresholdDynamic 0","r.Shadow.Virtual.CoarsePagePixelThresholdStatic 0","r.Shadow.Virtual.CoarsePagePixelThresholdDynamicNanite 0"],first=["r.Shadow.Virtual.Clipmap.FirstCoarseLevel 12"])
for v,c in V.items():
    S.append(dict(W["w"],name=v+"_w",cmds=B+c,settle=60,measure=1)); S+=[dict(W[str(i)],name=f"{v}_{i}",cmds=B+c,settle=1,measure=1) for i in range(30,40)]
for k in range(3):
    for n in ("f1240","f0471","tap"):
        for v,c in dict(ad1=[],ad0=["r.Shadow.Virtual.SMRT.AdaptiveRayCount 0"],ad0l4=["r.Shadow.Virtual.SMRT.AdaptiveRayCount 0","r.Shadow.Virtual.SMRT.RayLengthScaleDirectional 4"]).items(): S.append(dict(N[n+"_base"],name=f"{n}_{v}_{k}",cmds=B+["r.Shadow.Virtual.SMRT.RayLengthScaleDirectional 8"]+c,settle=60,measure=60))
json.dump(dict(out=R+"checks/LIGHT/win2",settle=60,measure=1,profile=False,shots=[dict(S[0],name="w0",settle=400)]+S),open(R+"world/src/LIGHT/win2.json","w"),indent=0); print(len(S))
