"""chain.py   where does the colour of lawn and leaves go: film frame | film light + film eye | our light + film eye | Unreal's picture, display values per region (whole region mean, R/G, B/G)"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; q=lambda y:(y[0] if isinstance(y,tuple) else y); L=np.float32([.2126,.7152,.0722])
B=dict(f1240=dict(lawn=(0,.88,.35,1),slab=(.62,.86,.97,.95),siding=(.22,.79,.37,.85)),f0605=dict(lawn=(0,0,1,.75)),f1000=dict(leaves=(0,.0,1,.6)),f0820=dict(leaves=(.6,.05,1,.6)))
for n,bx in B.items():
    ev=J[n]["ev"]; F=exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"]; U=np.ascontiguousarray(exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev); st=dict(adapt.state(int(n[1:])),ev=ev); st2={k:v for k,v in st.items()}
    im=dict(frame=cv2.resize(cv2.imread(R+f"assets/light/film_true/{n}.png"),(960,540),interpolation=3)[:,:,::-1]/255.,film_eye=q(eye.finish(F,st)),ours_eye=q(eye.finish(U,st)),unreal=cv2.imread(D+n+".png")[:,:,::-1]/255.)
    print(n,"ev",ev,"tint",np.round(st.get("tint",0),3))
    for t,(x0,y0,x1,y1) in bx.items():
        s=(slice(int(y0*540),int(y1*540)),slice(int(x0*960),int(x1*960))); o=[]
        for k,x in im.items(): x=np.float32(x)[s].reshape(-1,3)*255; m=x.mean(0); o.append(f"{k} Y {(x@L).mean():.0f} RG {m[0]/m[1]:.3f} BG {m[2]/m[1]:.3f}")
        print("  ",t," | ".join(o))
