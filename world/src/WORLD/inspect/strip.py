import cv2,sys,numpy as np
f,out,t0,dt,n,x,y,w,h,z=sys.argv[1],sys.argv[2],*[float(a) for a in sys.argv[3:11]]
c=cv2.VideoCapture(f); fps=c.get(5); r=[]
for i in range(int(n)):
    c.set(1,round((t0+i*dt)*fps)); ok,im=c.read()
    if not ok: break
    p=im[int(max(0,y)):int(y+h),int(max(0,x)):int(x+w)]; p=cv2.resize(p,None,fx=z,fy=z,interpolation=cv2.INTER_NEAREST); cv2.putText(p,f'{t0+i*dt:.3f}',(4,14),0,.45,(0,255,255),1); r.append(p)
k=int(max(1,1900//r[0].shape[1])); r+= [np.zeros_like(r[0])]*((-len(r))%k)
cv2.imwrite(out,np.vstack([np.hstack(r[i:i+k]) for i in range(0,len(r),k)]))
