"""sets.py    writes sets.json: five typical places, each with the render settings below, one after another in one run (every setting names all switches, so none leaks into the next). Needs "cmds" in ByShots"""
import json; R="C:/Backyard"
f={s["name"]:s for s in json.load(open(R+"/world/src/LIGHT/film_all.json"))["shots"]}; a={s["name"]:s for s in json.load(open(R+"/world/src/LIGHT/loop_a.json"))["shots"]}
SP,DS,LM="r.ScreenPercentage","r.Lumen.ScreenProbeGather.DownsampleFactor","r.Lumen.HardwareRayTracing.LightingMode"
NB,LB="r.Shadow.Virtual.NormalBias","r.Shadow.Virtual.ResolutionLodBiasDirectional"
B={SP:67,DS:8,LM:1,NB:.5,LB:-1.5}
S=dict(a_now=B, b_sp100={**B,SP:100}, c_ds16={**B,SP:100,DS:16}, d_cache={**B,SP:100,DS:16,LM:0}, e_refl={**B,SP:100,DS:16,LM:2}, f_shadow={**B,SP:100,DS:16,NB:.12,LB:-2.5})
P=dict(room=f["f1757"], lawn=f["f0605"], street=a["a01_0082m"], main=a["a10_0672m"], creek=a["a14_0935m"])
sh=[]
for i,(p,c) in enumerate(P.items()):
    c={**c,"ev":c.get("ev",-2.6)}
    for w in range(2): sh.append({**c,"name":f"w_{p}{w}","cmds":[f"{k} {v}" for k,v in B.items()]})      # warm-up: streaming
    for n,s in S.items(): sh.append({**c,"name":f"{p}_{n}","cmds":[f"{k} {v}" for k,v in s.items()]})
json.dump(dict(out=R+"/checks/LIGHT/sets",settle=100,measure=20,profile=True,shots=sh),open("sets.json","w"),indent=0); print(len(sh))
