"""bands.py   finished pictures: film (assets/light/film_true) against ours (checks/LIGHT/garden) per region: mean colour and contrast by size of detail (display levels / mean). LIGHT"""
import cv2, numpy as np, sys, os, glob; R="C:/Backyard/"; D=sys.argv[1] if len(sys.argv)>1 else "garden"
B=dict(f0471=dict(maple=(.08,.08,.45,.45),bushes=(.33,.52,.45,.6),lawn_sun=(.45,.64,.7,.7),lawn_mid=(.5,.78,.8,.95),lawn_shade=(.05,.78,.35,.97),shed=(.86,.5,.97,.63),sky=(.7,.02,.92,.1)),
 f0540=dict(maple=(.2,.2,.8,.75),fence=(.56,.85,.72,.95),sky=(.75,.05,.98,.25)), f0605=dict(lawn=(0,.0,1,.75)), f0820=dict(all=(0,0,1,1)), f1240=dict(lawn=(0,.88,.35,1),slab=(.62,.86,.97,.95),siding=(.22,.79,.37,.85),fence=(0,.80,.17,.87)))
def bands(g):
    g=g.astype(np.float32); o=[]; a=g
    for s in (1,2,4,8,16): b=cv2.GaussianBlur(g,(0,0),s); o.append((a-b).std()/g.mean()); a=b
    return o
for n,bx in B.items():
    c=[p for p in glob.glob(R+f"checks/LIGHT/{D}/{n}*") if p.endswith((".png",".jpg"))]
    if not c or not os.path.exists(R+f"assets/light/film_true/{n}.png"): print(n,"missing",c); continue
    P=[cv2.resize(cv2.imread(p),(1920,1080),interpolation=cv2.INTER_AREA) for p in (R+f"assets/light/film_true/{n}.png",c[0])]
    for t,(x0,y0,x1,y1) in bx.items():
        q=[p[int(y0*1080):int(y1*1080),int(x0*1920):int(x1*1920)] for p in P]; m=[v.reshape(-1,3).mean(0)[::-1] for v in q]
        print(f"{n} {t:10s} film %3d %3d %3d ours %3d %3d %3d |"%(*m[0],*m[1])," ".join("%.3f/%.3f"%z for z in zip(*[bands(v[...,1]) for v in q])))
