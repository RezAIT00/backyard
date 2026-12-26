# is the block a real rectangle: hard straight edges on the 64 raster on every inner side
import cv2,sys,numpy as np
C={}
for l in open(sys.argv[1]):
    w=l.split(); C.setdefault(w[0],[]).append((int(w[1]),int(w[4]),int(w[5]),int(w[7])))
for f,L in C.items():
    c=cv2.VideoCapture(f)
    for k,x,y,j in sorted(L):
        best=0
        for t in (k-1,k,k+1):
            c.set(1,t); ok,im=c.read(); 
            if not ok: continue
            g=im.astype(int); e=[]
            if x+66<1920: e.append(np.abs(g[y:y+64,x+60]-g[y:y+64,x+67]).max(1))
            if x>3: e.append(np.abs(g[y:y+64,x-4]-g[y:y+64,x+3]).max(1))
            if y+66<1080: e.append(np.abs(g[y+60,x:x+64]-g[y+67,x:x+64]).max(1))
            if y>3: e.append(np.abs(g[y-4,x:x+64]-g[y+3,x:x+64]).max(1))
            v=min(np.percentile(q,20) for q in e) if e else 0; best=max(best,v)
        if best>18: print(f,k,round(k/60,2),(x,y),'jump',j,'weakest edge',round(best))
