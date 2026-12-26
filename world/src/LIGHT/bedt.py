"""bedt.py    deep shade: YARD's bed under the fence (bedc_eye) and two more, with the engine's reference light, finer probes, without occlusion -> bedt.json, checks/LIGHT/bedt. The exposure is the game's own eye in "base", fixed to the same value for the others so that only light differs. LIGHT"""
import json; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; from smudge import B,A,S
B={**B,A+"MaterialAO":1,A+"ReferenceMode":0,"r.Lumen.HardwareRayTracing.MaxIterations":8192}
V=dict(base={},noao={S:0},ref={A+"ReferenceMode":1},refnoao={A+"ReferenceMode":1,S:0},m2={"r.Lumen.HardwareRayTracing.LightingMode":2},base2={})
c={s["name"]:s for s in json.load(open(R+"world/src/YARD/s_t6.json"))["shots"]}; sh=[]
for n,ev in (("bedc_eye",-1.01),("bed1_eye",None),("bed2_eye",None)):
    sh.append(dict(c[n],name=n[:-4]+"_eye",settle=300,cmds=[f"{a} {b}" for a,b in B.items()]))
    for k,v in V.items(): sh.append(dict(c[n],name=f"{n[:-4]}_{k}",ev=ev if ev else -2,settle=120,cmds=[f"{a} {b}" for a,b in {**B,**v}.items()]))
json.dump(dict(out=R+"checks/LIGHT/bedt",settle=100,measure=10,shots=sh),open(W+"bedt.json","w"),indent=0); print(len(sh))
