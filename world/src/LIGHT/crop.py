"""crop.py film.mp4 out.jpg SECOND x y [w h frames zoom]   the same place in following frames side by side, enlarged without smoothing. LIGHT"""
import cv2,sys,numpy as np
f,o,t,x,y=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); w,h,n,z=[int(a) for a in sys.argv[6:10]] if len(sys.argv)>9 else (200,150,6,3)
c=cv2.VideoCapture(f); k=int(round(t*c.get(5))); c.set(1,k); T=[]
for i in range(n):
    ok,im=c.read()
    if not ok: break
    a,b=min(max(0,x-w//2),im.shape[1]-w),min(max(0,y-h//2),im.shape[0]-h); q=cv2.resize(im[b:b+h,a:a+w],None,fx=z,fy=z,interpolation=0); cv2.putText(q,str(k+i),(6,20),0,.6,(0,255,255),2); T.append(q)
r=max(1,min(3,len(T))); T+= [np.zeros_like(T[0])]*(-len(T)%r); cv2.imwrite(o,np.vstack([np.hstack(T[i:i+r]) for i in range(0,len(T),r)]))
