"""shopcmp.py DIR [names]    photograph | ours | photograph for the five shop views (photos: checks/SHOPS/photos), one jpg per view -> checks/LIGHT/shopcmp/NAME.jpg, and brightness by height of picture (five bands), dark and bright ends, colour of the light parts. LIGHT"""
import sys,os,cv2,numpy as np
R="C:/Backyard/"; D=R+sys.argv[1].rstrip("/")+"/"; O=R+"checks/LIGHT/shopcmp/"; os.makedirs(O,exist_ok=True); P=R+"checks/SHOPS/photos/"
V=dict(aisle=("boston","tangier"),shelf=("shelf7","sauces"),counter=("store1880","ramatgan"),veg=("coop","farmshop"),door=("boston","store1880")); H=720
def st(p):
    g=cv2.cvtColor(p,cv2.COLOR_BGR2GRAY).astype(float); n=len(g); b=[g[i*n//5:(i+1)*n//5].mean() for i in range(5)]; q=np.percentile(g,(2,10,50,90,98)); m=g>q[3]; c=p[m].mean(0); return "bands "+" ".join(f"{x:4.0f}" for x in b)+"   2/10/50/90/98% "+" ".join(f"{x:4.0f}" for x in q)+f"   light parts R/G {c[2]/c[1]:.2f} B/G {c[0]/c[1]:.2f}"
for v in sys.argv[2:] or V:
    o=[]
    for f in (P+V[v][0]+".jpg",D+v+".png",P+V[v][1]+".jpg"):
        p=cv2.imread(f)
        if p is None: print("missing",f); continue
        h,w=p.shape[:2]; p=cv2.resize(p,(round(w*H/h),H),interpolation=cv2.INTER_AREA); w=p.shape[1]
        if w>1280: p=p[:,(w-1280)//2:][:,:1280]
        print(f"{v:8s}{os.path.basename(f):16s}"+st(p)); o.append(p)
    cv2.imwrite(O+v+".jpg",np.hstack(o),[1,92])
