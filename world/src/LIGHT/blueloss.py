"""blueloss.py [frames]   where the picture loses blue: mean colour of the linear light before (SceneColor) and after the smoother (PreTonemapHDRColor), in five brightness classes. LIGHT"""
import sys; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/LIGHT"); import exrall,cv2,numpy as np,json
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; L=np.float32([.2126,.7152,.0722])
for n in sys.argv[1:] or ["f0820","f1240","f1260","f1000"]:
    e=2**J[n]["ev"]; A,B=[np.minimum(np.ascontiguousarray(exrall.read(D+n+f"_{k}.exr")["RGB"]).astype(np.float32),50) for k in ("SceneColor","PreTonemapHDRColor")]
    if B.shape!=A.shape: B=cv2.resize(B,(A.shape[1],A.shape[0]),interpolation=cv2.INTER_AREA)
    y=cv2.GaussianBlur(A,(0,0),4)@L; q=np.quantile(y,(0,.2,.4,.6,.8,1)); o=[]
    for a,b in zip(q,q[1:]): m=(y>=a)&(y<=b); u,v=A[m].mean(0),B[m].mean(0); o.append("%.3f/%.3f R %+.1f%% G %+.1f%% B %+.1f%%"%(u@L,v@L,*(100*(v/u-1))))
    print(n,"scale",round(float(B.mean()/A.mean()),3)," | ".join(o))
