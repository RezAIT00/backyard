"""gr2.py [UEDIR]    the new grocer, same cameras, same eye, same ev: Cycles (gref.py) left, Unreal right; daylight alone and with the lamps -> checks/LIGHT/gr2/day.jpg, all.jpg"""
import sys, os, re; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0])
D=R+"checks/LIGHT/gr2/"; U=R+"checks/LIGHT/"+(A[0] if A else "gr2ue")+"/"; N=("door","aisle","counter","shelf","veg","street"); T=open(U+"report.txt",errors="replace").read() if os.path.exists(U+"report.txt") else ""
ms=dict(re.findall(r"(\w+) frame [\d.]+ ms gpu [\d.]+ ms \(quiet quarter ([\d.]+)\)",T))
def tag(im,t): im=im.copy(); cv2.putText(im,t,(8,20),0,.6,(60,60,255),1,cv2.LINE_AA); return im
def st(im): Y=im[:,:,::-1].astype(float)@[.2126,.7152,.0722]; m=im.reshape(-1,3).mean(0); return f"mean {Y.mean():4.0f} | "+" ".join(f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95)))+f" | R/G {m[2]/m[1]:.2f} B/G {m[0]/m[1]:.2f}"
def dev(x,ev): y=see(cv2.resize(x,(960,540),interpolation=cv2.INTER_AREA),ev)[0]; y=y[0] if isinstance(y,tuple) else y; return np.clip(np.rint(y[:,:,::-1]*255),0,255).astype(np.uint8)
def main():
    for part in ("day","all"):
        rows=[]
        for n in N:
            ev=-2.6 if n=="street" else .4; x=rd(D+n+"_day.exr"); x=x if part=="day" else x+rd(D+n+"_lamp.exr"); a=dev(x,ev); p=U+f"{n}_{part}.png"
            b=cv2.resize(cv2.imread(p),(960,540),interpolation=3) if os.path.exists(p) else np.zeros_like(a); rows.append(np.hstack([tag(a,f"{n} {part} Cycles"),tag(b,f"{n} {part} Unreal {ms.get(n+'_'+part,'')} ms")])); print(f"{n:8s}{part} Cycles {st(a)}\n            Unreal {st(b)}")
        cv2.imwrite(D+part+".jpg",np.vstack(rows),[1,88])
if __name__=="__main__": main()
