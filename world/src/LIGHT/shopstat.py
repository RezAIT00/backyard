"""shopstat.py [picture ...]    brightness spread of our shop views against real shop photos: p1 p5 p50 p95 p99 of the brightness (0..255) and contrast by scale = rms of log2 brightness between two blurs (stops), fine 1/300 .. 1/100 of the width, goods 1/100 .. 1/30, shelves 1/30 .. 1/8. LIGHT"""
import cv2, numpy as np, sys, glob, os
R="C:/Backyard/checks/"; P=R+"SHOPS/photos/"
G=[("aisle",["boston","shelf7","coop","bags"]),("shelf",["cans","sauces"]),("counter",["store1880","counter7","till7","tangier"]),("veg",["veg","peppers","apples","melons"])]
def st(p):
    im=cv2.imread(p) if isinstance(p,str) else p
    h,w=im.shape[:2]; k=1200/w; im=cv2.resize(im,(1200,int(h*k)),interpolation=cv2.INTER_AREA).astype(np.float32); Y=im@np.float32([.0722,.7152,.2126]); q=np.percentile(Y,[1,5,50,95,99]); lin=(Y/255)**2.2; l=np.log2(lin+.003)
    b=[cv2.GaussianBlur(l,(0,0),1200/s) if s else l for s in (300,100,30,8)]; c=[(a-d).std() for a,d in zip(b,b[1:])]; return np.r_[q,c]
f=lambda t,v:print(f"{t:34s} "+" ".join(f"{x:4.0f}" for x in v[:5])+"   "+" ".join(f"{x:.2f}" for x in v[5:]))
if __name__=="__main__":
    print(" "*34+"  p1   p5  p50  p95  p99   fine goods shelves")
    A=sys.argv[1:]
    for v,ph in G:
        S=np.array([st(P+n+".jpg") for n in ph]); [f(f"photo {n}",s) for n,s in zip(ph,S)]; f(f"= {v} photos mean",S.mean(0))
        for a in A:
            if os.path.basename(a).startswith(v): f("ours "+a[-28:],st(a))
