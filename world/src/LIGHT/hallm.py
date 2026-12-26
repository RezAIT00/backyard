"""hallm.py make | read     HOME 102: linear light along the walk street -> hall -> living room and back -> hallm.json, `dump1.sh hallm Test_HERO_HOME 640 360`, read = what the eye's meter sees (film's own measure) and how bright walls are; writes hallm_seen.json for hallsim.py. LIGHT"""
import json,sys,math; R="C:/Backyard/"; W=R+"world/src/LIGHT/"
import numpy as np
L=json.load(open(R+"world/game/Test_HERO_HOME.json"))["loop"][90:115]; P=np.array(L)
def way(p,step=.5):      # points every half metre with the direction of the walk (looks 1.2 m ahead)
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(p[:,:2],axis=0).T))]; at=lambda q:np.array([np.interp(q,s,p[:,i]) for i in range(3)]); o=[]
    for q in np.arange(0,s[-1]-1.2,step): a,b=at(q),at(q+1.2); f=(b-a)*[1,1,0]; f/=np.linalg.norm(f); f[2]=-.06; o.append((q,a+[0,0,1.62],f/np.linalg.norm(f)))
    return o
C={"in":way(P[::-1]),"out":way(P)}
if __name__=="__main__" and sys.argv[1]=="make":
    d=json.load(open(W+"film_dump.json")); cm=[c for c in d["shots"][0]["cmds"]]; D=sys.argv[2:]; sh=[]
    for n,o in C.items():
        for i,(q,p,f) in enumerate(o): sh.append(dict(name=f"{n}{i:02d}",pos=[round(float(x),3) for x in p],fwd=[round(float(x),4) for x in f],up=[0,0,1],hfov=78,ev=0,open=D,settle=240 if i==0 else 70,cmds=cm))
    json.dump(dict(out=R+"checks/LIGHT/hallm",settle=70,measure=5,shots=sh),open(W+"hallm.json","w"),indent=0); print(len(sh),"shots")
if __name__=="__main__" and sys.argv[1]=="read":      # read [folder]: what the meter sees and how bright the middle of the picture is without any eye
    D=R+"checks/LIGHT/"+(sys.argv[2] if len(sys.argv)>2 else "hallm")+"/"; a=sys.argv; sys.argv=["x"]; import cv2; exec(open(W+"mix.py").read().split("if __name__")[0]); import exrall,os
    def m(a,w=192,h=108): a=eye.lum(np.minimum(np.ascontiguousarray(a[...,:3]),200).astype(np.float32)); a=cv2.resize(a,(w,h),interpolation=cv2.INTER_AREA); G=np.exp(-.5*(eye.angle(w,h,78,(0,0,1.))/22)**2); return float(np.exp((np.log(a+1e-4)*G).sum()/G.sum()))
    O={}
    for n,o in C.items():
        for i,(q,p,f) in enumerate(o):
            F=D+f"{n}{i:02d}_SceneColor.exr"
            if not os.path.exists(F): continue
            b=exrall.read(F)["RGB"]; l=eye.lum(np.ascontiguousarray(b[...,:3]).astype(np.float32)); r=dict(q=float(q),x=float(p[0]),y=float(p[1]),sees=m(b),mid=float(np.median(l)),dark=float(np.percentile(l,20))); O[f"{n}{i:02d}"]=r; print(f"{n}{i:02d} x {r['x']:5.2f} y {r['y']:6.2f} sees {r['sees']:.4f} middle {r['mid']:.4f} darkest fifth under {r['dark']:.4f}")
    json.dump(O,open(D+"seen.json","w"),indent=0)
