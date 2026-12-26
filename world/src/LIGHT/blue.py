"""blue.py    sheet and numbers for blue.json: light after the smoother against the light before it (mean per brightness class, R G B in %) for every setting. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT"); import exrall,cv2,numpy as np,json
D=R+"checks/LIGHT/blue/"; L=np.float32([.2126,.7152,.0722]); S=json.load(open(R+"world/src/LIGHT/blue.json"))["shots"]
def rd(n,k): return np.minimum(np.ascontiguousarray(exrall.read(D+n+f"_{k}.exr")["RGB"]).astype(np.float32),200)
for n in dict.fromkeys(s["name"].split("_")[0] for s in S):
    ks=[s["name"].split("_",1)[1] for s in S if s["name"].startswith(n+"_")]; A0=None
    for k in ks:
        A,B=rd(f"{n}_{k}","SceneColor"),rd(f"{n}_{k}","PreTonemapHDRColor"); B=cv2.resize(B,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_AREA) if B.shape!=A.shape else B
        if A0 is None: A0=A; y=cv2.GaussianBlur(A,(0,0),4)@L; q=np.quantile(y,(0,.2,.4,.6,.8,1)); m0=A.mean()
        s,t=m0/A.mean(),1.; o=[]
        for a,b in zip(q,q[1:]): m=(y>=a)&(y<=b); u,v=A[m].mean(0),B[m].mean(0); o.append("%+4.0f%+4.0f%+4.0f"%tuple(100*(v/u-1)))
        p=cv2.imread(D+f"{n}_{k}.png"); g=p[...,::-1].reshape(-1,3).mean(0) if p is not None else (0,0,0)
        print(f"{n} {k:6s} before x{A.mean()/m0:.3f} after/before %: "+" | ".join(o)+"   picture %.1f %.1f %.1f"%tuple(g))
