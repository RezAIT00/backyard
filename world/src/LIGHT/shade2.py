"""shade2.py SIGMA [frames]   as shade.py but both pictures blurred by SIGMA pixels (of 960) first: regional brightness without the contrast between single blades. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT")
import exrall, numpy as np, json, os, cv2
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; L=np.float32([.2126,.7152,.0722]); S=float(sys.argv[1]); A=sys.argv[2:]
B=dict(f0471=dict(maple=(.08,.08,.45,.45),tree_far=(.79,.2,.87,.42),bushes=(.33,.52,.45,.6),lawn_sun=(.45,.64,.7,.7),lawn_mid=(.5,.78,.8,.95),lawn_shade=(.05,.78,.35,.97),shed=(.86,.5,.97,.63)),
 f0540=dict(maple=(.2,.2,.8,.75),fence=(.56,.85,.72,.95)), f0605=dict(lawn=(0,.0,1,.75)), f1240=dict(lawn=(0,.88,.35,1),fence=(0,.80,.17,.87)))
b=lambda a:cv2.GaussianBlur(np.ascontiguousarray(np.minimum(a,1e3)).astype(np.float32),(0,0),S) if S else a
for n,bx in B.items():
    p=R+f"assets/light/filmref/{n}.exr"
    if A and n not in A or not os.path.exists(p): continue
    F=b(exrall.read(p)["ViewLayer.Combined"][...,:3]); U=exrall.read(R+"checks/LIGHT/dump/"+n+"_SceneColor.exr")["RGB"]/2**J[n]["ev"]; U=b(U)
    for t,(x0,y0,x1,y1) in bx.items():
        s=(slice(int(y0*540),int(y1*540)),slice(int(x0*960),int(x1*960))); q,w=F[s].reshape(-1,3),U[s].reshape(-1,3); o=[]
        for lo,hi in ((0,.25),(.25,.75),(.75,1)):
            c=[]
            for v in (q,w): y=v@L; c.append(v[(y>=np.quantile(y,lo))&(y<=np.quantile(y,hi))].mean(0))
            o.append("x%.2f BG %.2f/%.2f RG %.2f/%.2f"%(c[1]@L/(c[0]@L),c[0][2]/c[0][1],c[1][2]/c[1][1],c[0][0]/c[0][1],c[1][0]/c[1][1]))
        m,k=q.mean(0),w.mean(0); print(f"{n} {t:10s} all x{k@L/(m@L):.2f} | dark {o[0]} | mid {o[1]} | bright {o[2]}")
