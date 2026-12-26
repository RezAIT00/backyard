"""smudge2.py    HOUSE's camera g_door2 (hat, leash, curtain; the middle picture of cmp_door.jpg): where do the soft dark edges come from? -> smudge2.json, checks/LIGHT/smudge2. LIGHT"""
import json; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; from smudge import B,A,S
P="ShowFlag.PostProcessMaterial"; B={**B,A+"MaterialAO":1,A+"ExtraAmbientOcclusion":0,A+"ReferenceMode":0,P:1}
V=dict(base={},noao={S:0},matao0={A+"MaterialAO":0},ds8={A+"DownsampleFactor":8},noscreen={A+"ScreenTraces":0},ref={A+"ReferenceMode":1},refnoao={A+"ReferenceMode":1,S:0},m2={"r.Lumen.HardwareRayTracing.LightingMode":2},nopp={P:0},noppnoao={P:0,S:0},base2={})
c=[s for s in json.load(open(R+"world/src/HOUSE/r18.json"))["shots"] if s["name"]=="g_door2"][0]
json.dump(dict(out=R+"checks/LIGHT/smudge2",settle=100,measure=10,shots=[dict(c,name=k,settle=300 if k=="base" else 120,cmds=[f"{a} {b}" for a,b in {**B,**v}.items()]) for k,v in V.items()]),open(W+"smudge2.json","w"),indent=0); print(len(V))
