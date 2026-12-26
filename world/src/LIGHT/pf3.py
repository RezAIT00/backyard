"""pf3.py   writes pf3.json: combined cheap settings in the shop at the two dearest spots (ra, rb of pf2). Run: qshots.sh pf3 Test_HERO_STORE, read: python prof.py checks/LIGHT/pf3/profile.log CAMERA .25 7. LIGHT"""
import json,sys; W="C:/Backyard/world/src/LIGHT/"; sys.path.insert(0,W); from qlap import BASE,V,L,SV
FA=L+"TranslucencyReflections.FrontLayer.Allow"; B={**BASE,FA:1,L+"Reflections.RadianceCache":0,SV+"SMRT.SamplesPerRayLocal":4,L+"ScreenProbeGather.TracingOctahedronResolution":8}; B.pop(L+"TranslucencyReflections.FrontLayer.Enable"); B.pop("r.TSR.AlphaChannel"); RC=L+"Reflections.MaxRoughnessToTraceClamp"
F={**V["loc4"],**V["lod0"],**V["chk"],**V["int2"]}; M={**F,**V["gi2"]}
S=dict(base={},fast=F,m2=M,m2r3={**M,RC:.3},m2r2={**M,RC:.2},m0={**F,L+"HardwareRayTracing.LightingMode":0},m2rc={**M,L+"Reflections.RadianceCache":1},m2loc2={**M,SV+"SMRT.RayCountLocal":2},m2fl={**M,FA:0},m2oct6={**M,L+"ScreenProbeGather.TracingOctahedronResolution":6},m2r3s87={**M,RC:.3,**V["sp87"]},m2r3s77={**M,RC:.3,**V["sp77"]},base2={})
d=json.load(open(W+"pf2.json")); C={x["name"][:2]:x for x in d["shots"] if x["name"].endswith("_base")}
d["out"]=d["out"].replace("pf2","pf3"); d["shots"]=[{**C[c],"name":f"{c}_{n}","settle":300 if n=="base" else 110,"cmds":[f"{k} {v}" for k,v in {**B,**s}.items()]} for c in ("ra","rb") for n,s in S.items()]
json.dump(d,open(W+"pf3.json","w"),indent=1); print(len(d["shots"]),"shots")
