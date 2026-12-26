"""m0film.py make | read    the rooms of the house with full light at the hit (1), stored bounce light (2), stored light for everything (0) against the FILM's own light -> m0film.json, `dump1.sh m0film Test_HERO_HOME 960 540`, read. LIGHT"""
import json,sys; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; sys.path.insert(0,W); M="r.Lumen.HardwareRayTracing.LightingMode"; N=("f0005","f0330","f1500","f1757"); O="r.Lumen.ScreenProbeGather.TracingOctahedronResolution"; G=("f0605","f1240","f0471","f1000")
# (ray lighting, rays per light probe: 8 = 16x16 as shipped, 6 = 8x8 because the engine rounds up to a power of two). None = the game chooses
V={n:dict(ship=(None,8),g8=(None,6)) for n in G}; V.update({n:dict(ship=(1,8),g8=(1,6),m2g8=(2,6),m0g8=(0,6)) for n in N})
d=json.load(open(W+"film_dump.json")); J={s["name"]:s for s in d["shots"]}
if sys.argv[1]=="make":
    sh=[J["w0"],J["w1"]]+[{**J[n],"name":f"{n}_{k}","settle":240 if k=="ship" else 130,"cmds":[c for c in J[n]["cmds"] if "BufferVis" in c]+[f"{O} {v[1]}"]+([f"{M} {v[0]}"] if v[0] is not None else [])} for n in G+N for k,v in V[n].items()]
    json.dump({**d,"out":R+"checks/LIGHT/m0film","shots":sh},open(W+"m0film.json","w"),indent=0); print(len(sh))
else:
    import exrall,cv2,numpy as np; L=np.float32([.2126,.7152,.0722]); b=lambda a:cv2.GaussianBlur(np.ascontiguousarray(np.minimum(a,1e3)).astype(np.float32),(0,0),4)
    for n in G+N:
        F=b(exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"][...,:3]); f=F@L
        for k in V[n]:
            U=b(exrall.read(R+f"checks/LIGHT/m0film/{n}_{k}_SceneColor.exr")["RGB"]/2**J[n]["ev"]); U=cv2.resize(U,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_AREA) if U.shape!=F.shape else U; u=U@L
            r=np.log2(np.maximum(u,1e-5)/np.maximum(f,1e-5)); q=np.quantile(f,(0,.1,.25,.5,.75,.95)); m=f<q[-1]; c=lambda X:X[m].mean(0)/(X[m].mean(0)@L)
            print(f"{n} {k} stops against the film, darkest .. brightest "+" ".join(f"{np.median(r[(f>=a)&(f<=z)]):+.2f}" for a,z in zip(q,q[1:]))+f"  mean error {np.abs(r[m]-np.median(r[m])).mean():.3f}  colour film {np.round(c(F),2)} game {np.round(c(U),2)}")
