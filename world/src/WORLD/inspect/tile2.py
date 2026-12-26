# single 64 x 64 blocks that differ for one or two pictures while all blocks round them stay calm
import cv2,sys,numpy as np
f=sys.argv[1]; k,n=int(sys.argv[2]),int(sys.argv[3]); c=cv2.VideoCapture(f); N=int(c.get(7)); a,b=N*k//n,N*(k+1)//n+3; c.set(1,a); P=[]
for i in range(a,min(b,N)):
    ok,im=c.read()
    if not ok: break
    P.append(cv2.resize(cv2.copyMakeBorder(im,0,8,0,0,1),(30,17),interpolation=cv2.INTER_AREA).astype(int)); P=P[-4:]
    if len(P)<4: continue
    for q,r in ((P[1],P[2]),(P[2],P[3])):
        d=np.minimum(np.abs(q-P[0]).max(2),np.abs(q-P[3]).max(2)); s=np.abs(P[0]-P[3]).max(2)
        if q is P[2]: d=np.minimum(d,np.abs(P[1]-P[0]).max(2))
        else: d=np.minimum(d,np.abs(q-P[2]).max(2))
        m=cv2.dilate(np.where(np.arange(9).reshape(3,3)==4,0,1).astype(np.uint8),None) if 0 else None
        e=np.pad(d,1); 
        for y,x in zip(*np.nonzero((d>18)&(s<14))):
            w=e[y:y+3,x:x+3].copy(); w[1,1]=0
            if w.max()<d[y,x]*.25: print(f,i-2,round((i-2)/60,2),'tile',x*64,y*64,'jump',d[y,x],flush=True)
