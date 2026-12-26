"""aot.py    short range occlusion that does not take a leash for a wall: every setting against the engine's reference light (smuerr.py DIR NAME_ref), in the room, the shop and the garden -> aot_home.json, aot_store.json, checks/LIGHT/aot. LIGHT"""
import json; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; from smudge import A,S
H=S+".HorizonSearch."; B={S:1,S+".HardwareRayTracing":0,S+".DownsampleFactor":1,H+"VisibilityBitmask":0,H+"ForegroundSampleRejectDistanceFraction":.3,H+"ForegroundSampleRejectPower":1,A+"ReferenceMode":0,A+"DownsampleFactor":16,"r.Lumen.HardwareRayTracing.LightingMode":1}
F=H+"ForegroundSampleRejectDistanceFraction"
V=dict(base={},noao={S:0},rej10={F:.1},rej04={F:.04},rej015={F:.015},hw={S+".HardwareRayTracing":1},hw2={S+".HardwareRayTracing":1,S+".DownsampleFactor":2},rej04h={F:.04,S+".DownsampleFactor":2},ref={A+"ReferenceMode":1})
load=lambda f: {s["name"]:s for s in json.load(open(R+f))["shots"]}
h=load("world/src/HOUSE/r18.json"); y=load("world/src/YARD/s_t6.json"); p=load("world/src/LIGHT/pf2.json")
for m,L in dict(home=[(h["g_door2"],"door",.13),(h["g_kitchen"],"kit",None),(h["g_sofa"],"sofa",None),(y["bedc_eye"],"bedc",-1.0),(y["bed1_eye"],"bed1",-2.)],store=[(p["ra_base"],"ra",.9),(p["rb_base"],"rb",1.)]).items():
    sh=[]
    for c,n,ev in L:
        for k,v in V.items(): sh.append({**c,"name":f"{n}_{k}","settle":260 if k=="base" else 90,"cmds":[f"{a} {b}" for a,b in {**B,**v}.items()],**({"ev":ev if ev is not None else .5})})
    json.dump(dict(out=R+"checks/LIGHT/aot",settle=90,measure=10,shots=sh),open(W+f"aot_{m}.json","w"),indent=0); print(m,len(sh))
