"""leaf.py    how bright are leaves in the film and in ours, linear, frames f0820 and f1000 (dump.sh pictures)"""
import sys; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; L=np.float32([.2126,.7152,.0722])
for n in ("f0820","f1000"):
    ev=J[n]["ev"]; f=exrall.read(R+f"assets/light/filmref/{n}.exr"); print(n,ev,list(f)[:30]) 
    F=f["ViewLayer.Combined"]; Fc=f["ViewLayer.Diffuse Color"]; U=exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev; Uc=exrall.read(D+n+"_BaseColor.exr")["RGB"]
    print(F.shape,U.shape)
    def rep(t,X,C):
        g=(C[:,:,1]>C[:,:,0]*1.15)&(C[:,:,1]>C[:,:,2]*1.5)&(C[:,:,1]>.03); g[int(g.shape[0]*(1 if n=="f0820" else .62)):]=0
        Y=(X@L)[g]; o=np.argsort(Y); x=X[g][o]; c=C[g][o]; m=len(o); print(t,"pixels",m,"leaf colour",np.round(c.mean(0),3))
        for a,b in ((.02,.1),(.1,.25),(.25,.4),(.4,.6),(.6,.75),(.75,.9),(.9,.98)): q=x[int(a*m):int(b*m)].mean(0); print("   %2.0f-%2.0f %%"%(a*100,b*100),np.round(q,3)," light/colour",np.round(q/c[int(a*m):int(b*m)].mean(0),2))
    rep("film",F,Fc); rep("ours",U,Uc)
