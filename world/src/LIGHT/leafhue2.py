"""leafhue2.py [names]     where does the leaf colour go wrong: light or eye? The maple's leaf pixels (as leafhue.py) in: film frame, film light through the film's Python eye, our light through the same eye, Unreal's picture. Below: linear light of the same classes, R/G and B/G, and the surface colour. LIGHT"""
import sys; A=sys.argv[1:] or ["f0471","f0540","f0820","f1000"]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json,exrall,leafhue as H
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; L=np.float32([.2126,.7152,.0722]); q=lambda y:(y[0] if isinstance(y,tuple) else y)
for n in A:
    ev=J[n]["ev"]; f=exrall.read(R+f"assets/light/filmref/{n}.exr"); F,Fc=f["ViewLayer.Combined"][...,:3],f["ViewLayer.Diffuse Color"][...,:3]; U=np.ascontiguousarray(exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev); Uc=exrall.read(D+n+"_BaseColor.exr")["RGB"]
    E2=json.load(open(R+"world/src/LIGHT/doorway_ev.json")).get(n,ev); st=dict(adapt.state(int(n[1:])),ev=E2); b=H.BOX.get(n,(0,0,1,.6)); g=lambda x:np.uint8(np.clip(np.float32(x)[:,:,::-1],0,1)*255)
    print(" "*26+"glowing: hue sat val   middle   dark"); H.show(n+" film frame",H.cls(cv2.imread(R+f"assets/light/film_true/{n}.png"),b)); H.show(n+" film light, py eye",H.cls(g(q(eye.finish(np.ascontiguousarray(F),st))),b)); H.show(n+" our light, py eye",H.cls(g(q(eye.finish(U,st))),b)); H.show(n+" Unreal",H.cls(cv2.imread(D+n+".png"),b))
    for t,v,c in (("film",F,Fc),("ours",U,Uc)):
        v=cv2.GaussianBlur(np.ascontiguousarray(np.minimum(v,1e3)).astype(np.float32),(0,0),1); h,w=v.shape[:2]; s=(slice(int(b[1]*h),int(b[3]*h)),slice(int(b[0]*w),int(b[2]*w))); v=v[s]; c=cv2.resize(np.ascontiguousarray(c).astype(np.float32),(w,h),interpolation=cv2.INTER_AREA)[s]
        m=(v[...,1]>v[...,0]*1.02)&(v[...,1]>v[...,2]*1.35); y=v@L; o=[]; e=np.percentile(y[m],[0,25,75,95])
        for lo,hi in zip(e,list(e[1:])+[1e9]): k=m&(y>=lo)&(y<hi); x=v[k].mean(0); z=c[k].mean(0); o.append(f"{x@L:6.2f} {x[0]/x[1]:.2f} {x[2]/x[1]:.2f} (surface {z[1]:.3f} {z[0]/z[1]:.2f} {z[2]/z[1]:.2f})")
        print(f"  linear {t}: "+" | ".join(o))
