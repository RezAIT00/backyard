"""eyediff.py DIR NAME...    Unreal's eye against the film's Python eye on the SAME picture (PreTonemapHDRColor of a dump): mean difference by brightness, by distance from the middle, and a map -> checks/LIGHT/_eyediff.jpg. NAME = f1240_base (film number before the _). LIGHT"""
import sys; D_,A=sys.argv[1],sys.argv[2:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json,exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+D_.rstrip("/")+"/"; O=[]
for n in A:
    f=n.split("_")[0]; ev=J[f]["ev"]; P=np.ascontiguousarray(exrall.read(D+n+"_PreTonemapHDRColor.exr")["RGB"]).astype(np.float32)/2**ev; P=cv2.resize(P,(960,540),interpolation=cv2.INTER_AREA) if P.shape[1]!=960 else P
    st=dict(adapt.state(int(f[1:])),ev=ev); st.update({k:J[f]["warm"] for k in ("warm",) if k in J[f]}); y=eye.finish(P,st); y=np.float32(y[0] if isinstance(y,tuple) else y)*255; u=np.float32(cv2.resize(cv2.imread(D+n+".png"),(960,540),interpolation=cv2.INTER_AREA)[...,::-1]); d=u-y; Y=y.mean(2)
    print(n,"state",{k:round(float(v),2) for k,v in st.items() if np.isscalar(v)},"mean %+.1f %+.1f %+.1f"%tuple(d.mean((0,1)))); print("   by brightness "+" | ".join("%d: %+.1f %+.1f %+.1f"%((a,)+tuple(np.median(d[(Y>=a)&(Y<a+32)],0))) for a in range(0,256,32) if ((Y>=a)&(Y<a+32)).sum()>500))
    yy,xx=np.mgrid[0:540,0:960]; r=np.hypot((xx-480)/480,(yy-270)/480); print("   by distance from the middle "+" | ".join("%.1f: %+.1f %+.1f %+.1f"%((a,)+tuple(np.median(d[(r>=a)&(r<a+.2)],0))) for a in np.arange(0,1.1,.2)))
    g=cv2.GaussianBlur(d,(0,0),5); O.append(np.hstack([np.uint8(np.clip(x,0,255)) for x in (y,u,g*8+128)])[...,::-1])
cv2.imwrite(R+"checks/LIGHT/_eyediff.jpg",cv2.resize(np.vstack(O),None,fx=.75,fy=.75,interpolation=cv2.INTER_AREA),[1,90])
