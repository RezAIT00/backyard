"""evfit.py [set]   which EV makes the film's own light (assets/light/filmref) look like the published film frame; 'set' writes it into film_all.json and film_dump.json"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
from concurrent.futures import ThreadPoolExecutor
W=R+"world/src/LIGHT/"; J={s["name"]:s for s in json.load(open(W+"film_dump.json"))["shots"]}; q=lambda y:(y[0] if isinstance(y,tuple) else y)
def fit(n):
    F=exrall.read(R+f"assets/light/filmref/{n}.exr")["ViewLayer.Combined"]; s=adapt.state(int(n[1:])); fr=cv2.GaussianBlur(cv2.resize(cv2.imread(R+f"assets/light/film_true/{n}.png"),(960,540),interpolation=3)[:,:,::-1]/255.,(0,0),2)
    e=lambda v:float(np.sqrt(((cv2.GaussianBlur(np.float64(q(eye.finish(F,dict(s,ev=v)))),(0,0),2)-fr)**2).mean())*255); o=J[n]["ev"]; g=np.arange(o-.6,o+1.21,.2); y=[e(v) for v in g]; i=int(np.clip(np.argmin(y),1,len(g)-2)); a,b,c=y[i-1:i+2]; v=g[i]+.1*(a-c)/max(a-2*b+c,1e-6); return n,o,round(float(v),3),round(e(o),1),round(e(v),1)
r=[]
with ThreadPoolExecutor(3) as p:
    for x in p.map(fit,[n for n in J if n[0]=="f"]): r.append(x); print("%s used %.2f  fits %.2f  rms %.1f -> %.1f"%x,flush=True)
if "set" in A:
    for f in ("film_all.json","film_dump.json"):
        g=json.load(open(W+f)); m={n:v for n,_,v,_,_ in r}
        for s in g["shots"]: s["ev"]=m.get(s["name"],s.get("ev"))
        json.dump(g,open(W+f,"w"),indent=1); print("written",f)
