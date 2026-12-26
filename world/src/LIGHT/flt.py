"""WORLD's faults 9 to 12 (HOME) and 35 (STORE) with candidate settings -> flt_home.json, flt_store.json"""
import json, numpy as np; R="C:/Backyard/"; g=lambda f:{s["name"]:s for s in json.load(open(R+f"checks/WORLD/inspect/shots_{f}.json"))["shots"]}
def look(p,q,**k): f=np.array(q,float)-p; f/=np.linalg.norm(f); return dict(pos=list(p),fwd=list(f),up=[0,0,1],hfov=78.,**k)
B=["r.RayTracing.Nanite.Mode 0","r.Nanite.Streaming.StreamingPoolSize 512","r.Lumen.Reflections.SpatialReconstruction 1" if 0 else "r.Shadow.Virtual.SMRT.AdaptiveRayCount 1","r.Lumen.Reflections.DownsampleFactor 1","r.Lumen.Reflections.ScreenTraces 1"]
V=dict(base=[],rtn=["r.RayTracing.Nanite.Mode 1"],pool=["r.Nanite.Streaming.StreamingPoolSize 2048"],scr=["r.Lumen.Reflections.ScreenTraces 0"])
def out(name,P,V):
    S=[]
    for v,c in V.items():
        for n,p in P.items(): S.append({**{k:p[k] for k in ("pos","fwd","up","hfov") if k in p},"name":f"{n}_{v}","cmds":B+c,"settle":150 if n==list(P)[0] else 90,"measure":30,**({"ev":p["ev"]} if "ev" in p else {})})
    json.dump(dict(out=R+"checks/LIGHT/"+name,settle=90,measure=30,profile=False,shots=[dict(S[0],name="w0",settle=400)]+S),open(R+f"world/src/LIGHT/{name}.json","w"),indent=0); print(name,len(S))
h=g("home_in"); s=g("store_out")
out("flt_home",dict(p16=h["m16"],p27=h["m27"],p17=h["m17"],p03=h["m03"],mirA=look((-.1,-7.7,1.65),(-.9,-8.95,1.6),ev=.6),mirB=look((-1.6,-7.4,1.65),(-.9,-8.95,1.5),ev=.6)),V)
out("flt_store",dict(p11=s["m11"],front=look((113.5,-287.8,-3.55),(113.5,-292.4,-3.7))),{k:V[k] for k in ("base","rtn","pool")})
