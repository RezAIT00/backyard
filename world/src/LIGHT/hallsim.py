"""hallsim.py [folder] [name=value ...]     HOME 102: walks through hallm's light at walking speed with ByEye's rule (byeye.py), old and with a hall-only change, both directions: exposure and how bright the middle of the picture gets on screen (film's own eye, 0..255). Needs `hallm.py read`. LIGHT"""
import sys,json,os; A=sys.argv[1:]; R="C:/Backyard/"; W=R+"world/src/LIGHT/"; sys.path.insert(0,W)
D=R+"checks/LIGHT/"+next((a for a in A if "=" not in a),"hallm")+"/"; opt={k:(tuple(map(float,v.split(","))) if "," in v else float(v)) for k,v in (a.split("=") for a in A if "=" in a)}
sys.argv=["x"]; exec(open(W+"mix.py").read().split("if __name__")[0]); import exrall,byeye,numpy as np,cv2
S=json.load(open(D+"seen.json")); SP=opt.pop("speed",1.45); START=opt.pop("start",0);      # start = brightness his eye was used to before (street .75)
SILL=-9.24
def walk(n,**o):
    K=[(k,v) for k,v in S.items() if k.startswith(n)]; q=np.array([v["q"] for k,v in K]); y=np.array([v["y"] for k,v in K]); X=np.log2([v["sees"] for k,v in K]); r0=float(y[0]>SILL); e=byeye.ByEye(2**X[0],r0,**o); t=0; H=float(SILL<y[0]<-5.66); out=[]; nxt=0; dt=1/60
    for _ in range(600): e.step(START if START and n=='in' else 2**X[0],r0,dt)      # he has been there for a while
    while t*SP<=q[-1]:
        s=t*SP; yy=np.interp(s,q,y); ev=e.step(2**np.interp(s,q,X),float(yy>SILL),dt)
        if "floor" in o: inn=float(SILL<yy<-5.66); H+=(inn-H)*(1-np.exp(-dt/(o.get("up",.2) if inn else o.get("down",.6)))); ev+=H*max(0,min(o["floor"],byeye.sett(e.u))-ev)      # never brighter than what he sees asks for: with the front door in view nothing changes
        if t>=nxt-1e-6:
            k=K[int(np.abs(q-s).argmin())][0]; b=np.minimum(np.ascontiguousarray(exrall.read(D+k+"_SceneColor.exr")["RGB"][...,:3]).astype(np.float32),200); im=see(b*1.0,ev)[0]; im=np.asarray(im[0] if isinstance(im,tuple) else im)*255; g=cv2.cvtColor(np.clip(im,0,255).astype(np.uint8)[...,:3],cv2.COLOR_RGB2GRAY); out.append((t,yy,2**np.interp(s,q,X),ev,np.median(g),g.mean(),(g<16).mean()*100,k)); nxt+=.25 if SP<2 else .125
        t+=dt
    return out
if __name__=="__main__":
    for n in ("in","out"):
        a=walk(n); b=walk(n,**opt) if opt else a; print(n,"  s     y      sees  |  now: ev  middle mean black% |  new: ev  middle mean black%")
        for p,r in zip(a,b): print("%5.2f %6.2f %7.3f  | %6.2f %5.0f %5.0f %4.0f  | %6.2f %5.0f %5.0f %4.0f"%(p[0],p[1],p[2],p[3],p[4],p[5],p[6],r[3],r[4],r[5],r[6]))
