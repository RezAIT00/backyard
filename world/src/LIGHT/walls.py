"""walls.py [names]    where does a colour cast come in? Neutral surfaces that are equally bright in film and game (linear light within 15 %), by brightness: film frame | film light + film's Python eye | our light + Python eye | our smoothed light + Python eye | Unreal's picture. sRGB mean and B/G. LIGHT"""
import sys; A=sys.argv[1:] or ["f0330","f1757","f0605","f1240","f0820"]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json,exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; import os; D=R+os.environ.get("DD","checks/LIGHT/dump")+"/"; X_=os.environ.get("SUF",""); L=np.float32([.2126,.7152,.0722]); q=lambda y:np.float32(y[0] if isinstance(y,tuple) else y)*255; c_=lambda x:np.ascontiguousarray(x).astype(np.float32); bl=lambda a:cv2.GaussianBlur(a,(0,0),3)
for n in A:
    ev=J[n]["ev"]; f=exrall.read(R+f"assets/light/filmref/{n}.exr"); F,Fc=c_(f["ViewLayer.Combined"]),c_(f["ViewLayer.Diffuse Color"]); U=c_(exrall.read(D+n+X_+"_SceneColor.exr")["RGB"])/2**ev; P=c_(exrall.read(D+n+X_+"_PreTonemapHDRColor.exr")["RGB"])/2**ev; P=cv2.resize(P,(960,540),interpolation=cv2.INTER_AREA); B=c_(exrall.read(D+n+X_+"_BaseColor.exr")["RGB"])
    st=dict(adapt.state(int(n[1:])),ev=ev); X={"film frame":np.float32(cv2.resize(cv2.imread(R+f"assets/light/film_true/{n}.png"),(960,540),interpolation=cv2.INTER_AREA)[:,:,::-1]),"film+py":q(eye.finish(F,st)),"ours+py":q(eye.finish(U,st)),"smooth+py":q(eye.finish(P,st)),"Unreal":np.float32(cv2.resize(cv2.imread(D+n+X_+".png"),(960,540),interpolation=cv2.INTER_AREA)[:,:,::-1])}
    g=lambda c:(c.max(2)-c.min(2))/np.maximum(c.max(2),1e-4); r=bl(U)@L/np.maximum(bl(F)@L,1e-4); m0=(g(Fc)<.3)&(g(B)<.35)&(Fc.min(2)>.2)&(B.min(2)>.2)&(np.abs(np.log(r))<.15); y=np.log2(np.maximum(bl(F)@L*2**ev,1e-4)); print(n,"share %.2f"%m0.mean())
    for a,b in ((-9,-5),(-5,-4),(-4,-3),(-3,-2),(-2,-1),(-1,0),(0,2)):
        m=m0&(y>=a)&(y<b)
        if m.sum()<400: continue
        print(f"  2^{a}..{b} {m.sum():6d} "+" | ".join("%s %3.0f %3.0f %3.0f  %.3f"%((k,)+tuple(v[m].mean(0))+(v[m].mean(0)[2]/v[m].mean(0)[1],)) for k,v in X.items()))
