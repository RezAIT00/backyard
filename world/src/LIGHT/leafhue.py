"""leafhue.py DIR [names]     the maple's leaves in the film frame and in ours from the same camera: hue (degrees, 60 = yellow, 120 = green), saturation, brightness for three classes: glowing (brightest quarter), middle, dark quarter; share of the leaf pixels that are neon (saturation > .6 and value > .7). Mask = green or yellow pixels in the crown's box of that frame. LIGHT"""
import cv2,sys,os,numpy as np
R="C:/Backyard/"
BOX=dict(f0471=(0,0,.62,.42),f0540=(.15,.02,.88,.8),f0820=(0,0,1,1),f1000=(0,0,.85,.45),f1240=(0,0,1,.45),f1260=(0,0,1,.45),f0605=(0,0,1,.75))
def cls(im,b):
    a=cv2.GaussianBlur(cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA),(0,0),1).astype(np.float32)/255; h,w=a.shape[:2]; a=a[int(b[1]*h):int(b[3]*h),int(b[0]*w):int(b[2]*w)]
    H,S,V=cv2.split(cv2.cvtColor(a,cv2.COLOR_BGR2HSV)); m=(H>48)&(H<150)&(S>.18)&(V>.08); q=np.percentile(V[m],[25,75]); o=[]
    for k in (m&(V>=q[1]),m&(V>q[0])&(V<q[1]),m&(V<=q[0])): o.append((np.median(H[k]),np.median(S[k]),np.median(V[k])*255))
    return o,100*((S>.6)&(V>.7)&m).sum()/m.sum(),m.mean()*100
def show(t,r): print(f"{t:26s}"+"   ".join(f"{h:4.0f} {s:.2f} {v:4.0f}" for h,s,v in r[0])+f"   neon {r[1]:4.1f} %  leaf area {r[2]:.0f} %")
if __name__=="__main__":
    print(" "*26+"glowing: hue sat val   middle   dark"); N=sys.argv[2:] or ["f0471","f0540","f0820","f1000","f1260"]
    for n in N:
        for t,p in (("film",R+f"assets/light/film_true/{n}.png"),("ours",f"{sys.argv[1]}/{n}.png")):
            if os.path.exists(p): show(f"{n} {t}",cls(cv2.imread(p),BOX.get(n,(0,0,1,.6))))
