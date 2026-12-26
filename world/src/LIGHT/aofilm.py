"""aofilm.py make | read    short range occlusion against the FILM's own light: linear light of film frames, four settings -> aofilm.json, `dump1.sh aofilm Test_HERO_HOME 960 540`, then read = game / film in five brightness classes (blurred 4 px of 960) and in the boxes of shade2.py. LIGHT"""
import json,sys; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; sys.path.insert(0,W)
S="r.Lumen.ScreenProbeGather.ShortRangeAO"; F=S+".HorizonSearch.ForegroundSampleRejectDistanceFraction"; B={S:1,S+".HardwareRayTracing":0,F:.3}
V=dict(base={},noao={S:0},rej04={F:.04},hw={S+".HardwareRayTracing":1}); N=("f0330","f0471","f0605","f0820","f1000","f1240")
d=json.load(open(W+"film_dump.json")); J={s["name"]:s for s in d["shots"]}
if sys.argv[1]=="make":
    sh=[J["w0"],J["w1"],J["w2"]]+[{**J[n],"name":f"{n}_{k}","settle":240 if k=="base" else 100,"cmds":[c for c in J[n]["cmds"] if "BufferVis" in c]+[f"{a} {b}" for a,b in {**B,**v}.items()]} for n in N for k,v in V.items()]
    json.dump({**d,"out":R+"checks/LIGHT/aofilm","shots":sh},open(W+"aofilm.json","w"),indent=0); print(len(sh))
else:
    import exrall,cv2,numpy as np; L=np.float32([.2126,.7152,.0722]); b=lambda a:cv2.GaussianBlur(np.ascontiguousarray(np.minimum(a,1e3)).astype(np.float32),(0,0),4)
    BX=dict(f0471=dict(lawn_shade=(.05,.78,.35,.97)),f1240=dict(lawn=(0,.88,.35,1),fence=(0,.80,.17,.87)),f0605=dict(lawn=(0,.0,1,.75))); T={}
    for n in N:
        f=b(exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"][...,:3])@L
        for k in V:
            u=b(exrall.read(R+f"checks/LIGHT/aofilm/{n}_{k}_SceneColor.exr")["RGB"]/2**J[n]["ev"])@L; u=cv2.resize(u,(f.shape[1],f.shape[0]),interpolation=cv2.INTER_AREA) if u.shape!=f.shape else u
            q=np.quantile(f,(0,.1,.25,.5,.75,.95)); r=np.log2(np.maximum(u,1e-5)/np.maximum(f,1e-5)); o=[]
            for i,(a,z) in enumerate(zip(q,q[1:])): m=(f>=a)&(f<=z); o.append(float(np.median(r[m]))); T.setdefault((k,i),[]).append(o[-1])
            m=f<q[-1]; e=float(np.abs(r[m]-np.median(r[m])).mean()); bx=" ".join(f"{t} x{u[int(y0*f.shape[0]):int(y1*f.shape[0]),int(x0*f.shape[1]):int(x1*f.shape[1])].mean()/f[int(y0*f.shape[0]):int(y1*f.shape[0]),int(x0*f.shape[1]):int(x1*f.shape[1])].mean():.2f}" for t,(x0,y0,x1,y1) in BX.get(n,{}).items())
            print(f"{n} {k:6s} stops against the film, darkest 10 % .. brightest: "+" ".join(f"{x:+.2f}" for x in o)+f"   mean error {e:.3f}   {bx}")
    for k in V: print("ALL",k," ".join(f"{np.mean(T[k,i]):+.2f}" for i in range(5)))
