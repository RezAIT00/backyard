"""regions.py [dir]   lawn, leaves, fence, siding, sky: film frame against our picture of the same view. Classes by colour in each picture for itself, inside hand drawn boxes (share of the picture), so leaves may sit elsewhere. LIGHT"""
import cv2, numpy as np, sys
R="C:/Backyard/checks/"; D=sys.argv[1] if len(sys.argv)>1 else R+"LIGHT/a/"
B=[("f1240","lawn front",(0,.86,.9,1),"g"),("f1240","fence",(0,.80,.19,.87),"n"),("f1240","siding",(.22,.79,.37,.85),"a"),("f1240","slab",(.45,.88,.95,.97),"a"),
   ("f0330","lawn",(.57,.55,.99,.80),"g"),("f0330","maple",(.73,.1,.95,.36),"g"),("f0330","fence",(.86,.41,.93,.58),"n"),
   ("f0820","maple",(0,0,1,1),"g"),("f0605","lawn",(0,0,1,1),"g"),("f1000","green",(0,0,1,1),"g"),("f1260","lawn",(0,.8,1,1),"g"),("f1260","fence",(0,.0,1,1),"n")]
def cl(im,k):
    r,g,b=im[...,0],im[...,1],im[...,2]; Y=im@np.float32([.2126,.7152,.0722]); s=(im.max(2)-im.min(2))/np.maximum(im.max(2),1)
    return (g>r*1.02)&(g>b*1.12)&(s>.15) if k=="g" else (s<.25)&(Y>25) if k=="n" else np.ones(Y.shape,bool)
for n,t,(x0,y0,x1,y1),k in B:
    o=[]
    for p in (R+f"../assets/light/film_true/{n}.png",D+n+".png"):
        im=cv2.imread(p)
        if im is None: break
        im=cv2.resize(im,(1920,1080),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32); im=im[int(y0*1080):int(y1*1080),int(x0*1920):int(x1*1920)]; m=im[cl(im,k)]; Y=m@np.float32([.2126,.7152,.0722]); q=np.percentile(Y,[10,50,90]); c=m.mean(0); o.append((len(m)/im[...,0].size,q,c))
    if len(o)<2: print(n,t,"missing"); continue
    a,b=o; print(f"{n} {t:11s} share {a[0]:.2f}/{b[0]:.2f}  Y10/50/90 film {a[1][0]:3.0f} {a[1][1]:3.0f} {a[1][2]:3.0f}  ours {b[1][0]:3.0f} {b[1][1]:3.0f} {b[1][2]:3.0f}   R/G {a[2][0]/a[2][1]:.3f} -> {b[2][0]/b[2][1]:.3f}  B/G {a[2][2]/a[2][1]:.3f} -> {b[2][2]/b[2][1]:.3f}")
