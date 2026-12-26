"""precmp.py [DIR]    film cameras with several settings (pre.json: NAME_SETTING.png) against the film's frames: mean R G B, B/G, distance after a blur of 15 px (motion blur and sway do not count). LIGHT"""
import sys,os,cv2,numpy as np; R="C:/Backyard/"; D=R+(sys.argv[1] if len(sys.argv)>1 else "checks/LIGHT/pre")+"/"; T={}
rd=lambda p:cv2.resize(cv2.imread(p),(960,540),interpolation=cv2.INTER_AREA)[...,::-1].astype(np.float32)
for f in sorted(os.listdir(D)):
    if not f.endswith(".png") or f[0]!="f": continue
    n,k=f[:-4].split("_",1) if "_" in f else (f[:-4],"x"); t=R+f"assets/light/film_true/{n}.png"
    if not os.path.exists(t): continue
    a,b=rd(t),rd(D+f); g=lambda x:cv2.GaussianBlur(x,(0,0),15); e=g(b)-g(a); ma,mb=a.mean((0,1)),b.mean((0,1)); T.setdefault(k,[]).append([np.sqrt((e**2).mean()),*(mb-ma),mb[2]/mb[1]-ma[2]/ma[1]])
    print(f"{n} {k:6s} film %5.1f %5.1f %5.1f  ours-film %+5.1f %+5.1f %+5.1f  B/G %+.3f  distance %.1f"%(*ma,*(mb-ma),mb[2]/mb[1]-ma[2]/ma[1],np.sqrt((e**2).mean())))
for k,v in T.items(): v=np.array(v); print(f"ALL {k:6s} distance {v[:,0].mean():.2f}   R G B %+.1f %+.1f %+.1f   B/G %+.3f"%tuple(v[:,1:].mean(0)))
