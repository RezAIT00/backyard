"""meter.py     the film's light meter (blurred to 192x108, then log average, centre weighted) and one that takes the logarithm of finer pixels, on the film's own light and on ours; against what the game read (sees.out). LIGHT"""
import sys,re; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json,exrall,glob,os
import eye_live as E
S={m[1]:float(m[2]) for m in re.finditer(r"BYSHOT (f\d+) .*?sees ([\d.]+)",open(R+"unreal/tools/shots_sees.log",errors="replace").read())}
EV={s["name"]:s.get("ev") for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}
def m(a,w,h):
    a=eye.lum(np.minimum(np.ascontiguousarray(a[...,:3]),200).astype(np.float32)); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); W=np.exp(-.5*(eye.angle(w,h,78,(0,0,1.))/22)**2); return float(np.exp((np.log(a+1e-4)*W).sum()/W.sum()))
print("frame    table | film light: 192  480  960 | our light: 192  480  960 | game read")
for f in sorted(S):
    p=R+f"assets/light/filmref/{f}.exr"; a=exrall.read(p); k="RGB" if "RGB" in a else [q for q in a][0]; 
    A=[m(a[k],*q) for q in ((192,108),(480,270),(960,540))]; o=R+f"checks/LIGHT/dump/{f}_SceneColor.exr"; B=[float("nan")]*3
    if os.path.exists(o) and EV.get(f) is not None: b=exrall.read(o)["RGB"]/2**EV[f]; B=[m(b,*q) for q in ((192,108),(480,270),(960,540))]
    print(f"{f} {E.la[int(f[1:])-1]:7.3f} | {A[0]:7.3f} {A[1]:6.3f} {A[2]:6.3f} | {B[0]:7.3f} {B[1]:6.3f} {B[2]:6.3f} | {S[f]:.3f}")
