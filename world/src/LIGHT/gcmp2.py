"""gcmp.py    grocer inside: Unreal's daylight (cov_g_new/*_day) against the Cycles reference through the same eye, then the variants (lamps, MegaLights, no GI, finer GI) with their milliseconds
-> checks/LIGHT/cov_g_new/day.jpg (left Cycles, right Unreal) and var.jpg"""
import sys, os, re; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
D=R+"checks/LIGHT/ref_grocer/"; U=R+"checks/LIGHT/cov_g_new/"; EV=.4; T=open(R+"unreal/tools/shots_cov_g_new.log",errors="replace").read(); ms={m[0]:(float(m[1]),float(m[2])) for m in re.findall(r"BYSHOT (\w+) frame [\d.]+ ms gpu ([\d.]+) ms \(quiet quarter ([\d.]+)\)",T)}
def tag(im,t): im=im.copy(); cv2.putText(im,t,(8,20),0,.6,(60,60,255),1,cv2.LINE_AA); return im
def st(im): Y=im[:,:,::-1].astype(float)@[.2126,.7152,.0722]; m=im.reshape(-1,3).mean(0); return f"mean {Y.mean():4.0f} | "+" ".join(f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95)))+f" | R/G {m[2]/m[1]:.2f} B/G {m[0]/m[1]:.2f}"
def cyc(n): y=see(rd(D+n+"_day.exr"),EV)[0]; y=y[0] if isinstance(y,tuple) else y; return np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8)
def ue(n): p=U+n+".png"; return cv2.resize(cv2.imread(p),(960,540),interpolation=3) if os.path.exists(p) else np.zeros((540,960,3),np.uint8)
rows=[]
for n in ("win","door","back","veg","right","low"):
    a,b=cyc(n),ue(n+"_day"); rows.append(np.hstack([tag(a,n+" Cycles day"),tag(b,n+" Unreal day")])); print(f"{n:6s} Cycles {st(a)}\n       Unreal {st(b)}")
cv2.imwrite(U+"day.jpg",np.vstack(rows),[1,88]); rows=[]
for n in ("back","low"):
    v=[k for k in ("day","all","mega","nogi","fine")]; base=ue(n+"_day").astype(float); q=[]
    for k in v:
        im=ue(f"{n}_{k}"); g=ms.get(f"{n}_{k}",(0,0)); ref=ue(n+("_day" if k=="fine" else "_all")).astype(float); print(f"{n}_{k:5s} gpu {g[0]:.2f} quiet {g[1]:.2f} ms  difference to {'day' if k=='fine' else 'all'} {np.abs(im-ref).mean():.2f}   {st(im)}"); q.append(cv2.resize(tag(im,f"{n} {k} {g[1]:.1f} ms"),(768,432)))
    rows.append(np.hstack(q))
cv2.imwrite(U+"var.jpg",np.vstack(rows),[1,88]); print({k:v for k,v in ms.items()})
