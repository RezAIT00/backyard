"""shade.py [frames]   film light against ours by region, linear, exposure taken out. checks/LIGHT/dump (dump.sh) and assets/light/filmref. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT")
import exrall, numpy as np, json, os
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; L=np.float32([.2126,.7152,.0722]); A=sys.argv[1:]
B=dict(f0471=dict(maple=(.08,.08,.45,.45),tree_far=(.79,.2,.87,.42),bushes=(.33,.52,.45,.6),fence_far=(.36,.48,.5,.52),lawn_sun=(.45,.64,.7,.7),lawn_mid=(.5,.78,.8,.95),lawn_shade=(.05,.78,.35,.97),shed=(.86,.5,.97,.63),sky=(.7,.02,.92,.1)),
 f0540=dict(maple=(.2,.2,.8,.75),fence=(.56,.85,.72,.95),sky=(.75,.05,.98,.25)), f0605=dict(lawn=(0,.0,1,.75)), f1240=dict(lawn=(0,.88,.35,1),slab=(.62,.86,.97,.95),siding=(.22,.79,.37,.85),fence=(0,.80,.17,.87)), f1000=dict(all=(0,0,1,1)))
for n,bx in B.items():
    p=R+f"assets/light/filmref/{n}.exr"
    if A and n not in A or not os.path.exists(p): continue
    f=exrall.read(p); F=f["ViewLayer.Combined"]; D=R+"checks/LIGHT/dump/"+n; U=exrall.read(D+"_SceneColor.exr")["RGB"]/2**J[n]["ev"]; G=(f["ViewLayer.Glossy Direct"]+f["ViewLayer.Glossy Indirect"])*f["ViewLayer.Glossy Color"] if "ViewLayer.Glossy Color" in f else None
    for t,(x0,y0,x1,y1) in bx.items():
        s=(slice(int(y0*540),int(y1*540)),slice(int(x0*960),int(x1*960))); a,b=F[s].reshape(-1,3),U[s].reshape(-1,3); ya,yb=a@L,b@L; o=[]
        for lo,hi in ((0,.25),(.25,.75),(.75,1)):
            p=a[(ya>=np.quantile(ya,lo))&(ya<=np.quantile(ya,hi))].mean(0); q=b[(yb>=np.quantile(yb,lo))&(yb<=np.quantile(yb,hi))].mean(0); o.append("%.3f/%.3f x%.2f BG %.2f/%.2f RG %.2f/%.2f"%(p@L,q@L,(q@L)/(p@L),p[2]/p[1],q[2]/q[1],p[0]/p[1],q[0]/q[1]))
        print(f"{n} {t:10s} dark {o[0]} | mid {o[1]} | bright {o[2]}"+("" if G is None else "  gloss share %.2f BG %.2f"%((G[s]@L).mean()/ya.mean(),G[s][...,2].mean()/G[s][...,1].mean())))
