"""evfit2.py f0471,f0372,...   the exposure and the colour memory of any film frame that has a filmref: same fit as evfit.py, but the picture is taken from film.mp4 when film_true has none, and the search starts wide. Writes doorway_ev.json. LIGHT"""
import sys; A=sys.argv[1].split(","); sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json,exrall,os
W=R+"world/src/LIGHT/"; q=lambda y:(y[0] if isinstance(y,tuple) else y); C=cv2.VideoCapture(R+"checks/film/film.mp4")
def frame(n):
    p=R+f"assets/light/film_true/{n}.png"
    if os.path.exists(p): return cv2.imread(p)
    C.set(1,int(n[1:])-1); im=C.read()[1]; cv2.imwrite(p,im); return im
out=json.load(open(W+"doorway_ev.json")) if os.path.exists(W+"doorway_ev.json") else {}
for n in A:
    F=np.ascontiguousarray(exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"]); s=adapt.state(int(n[1:])); fr=cv2.GaussianBlur(cv2.resize(frame(n),(960,540),interpolation=3)[:,:,::-1]/255.,(0,0),4)
    e=lambda v:float(np.sqrt(((cv2.GaussianBlur(np.float64(q(eye.finish(F,dict(s,ev=v)))),(0,0),4)-fr)**2).mean())*255)
    lo,hi=-3.,1.6
    for st in (.8,.25,.08): g=np.arange(lo,hi+st/2,st); y=[e(v) for v in g]; b=g[int(np.argmin(y))]; lo,hi=b-st,b+st
    out[n]=round(float(b),2); print(n,"ev",out[n],"rms",round(min(y),1),flush=True)
json.dump(out,open(W+"doorway_ev.json","w"))
