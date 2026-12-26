# follows one place of the world through a film of the game: where it is seen, and how much it flickers there
# $Y track.py FILM.mp4 x y z size_m OUT.jpg [t0 t1] : prints stretches where the place is in the picture, writes 24 cut-outs one picture apart
#   from the stretch where it is biggest, and the flicker number (mean change against the mean of the picture before and after, aligned)
import cv2,sys,csv,math,numpy as np,os
f=sys.argv[1]; P=np.array([float(a) for a in sys.argv[2:5]]); S=float(sys.argv[5]); out=sys.argv[6]
t0,t1=(float(sys.argv[7]),float(sys.argv[8])) if len(sys.argv)>8 else (0,1e9)
E=list(csv.DictReader(open(os.path.join(f[:-4],'eye.csv')))); T=np.cumsum([float(e['dt']) for e in E])
def proj(e):
    d=P-np.array([float(e[k]) for k in 'xyz']); y,p,r=[math.radians(float(e[k])) for k in ('yaw','pitch','roll')]
    F=np.array([math.cos(y)*math.cos(p),math.sin(y)*math.cos(p),math.sin(p)]); R=np.array([math.sin(y),-math.cos(y),0.]); U=np.cross(R,F)
    z=d@F
    if z<.1: return None
    return 960+960*(d@R)/z,540-960*(d@U)/z,960*S/z
Q=[proj(e) for e in E]; ok=[q is not None and 40<q[0]<1880 and 40<q[1]<1040 and t0<=t<=t1 for q,t in zip(Q,T)]
runs=[];s=None
for i,o in enumerate(ok+[False]):
    if o and s is None: s=i
    if not o and s is not None:
        if i-s>20: runs.append((s,i))
        s=None
c=cv2.VideoCapture(f); rows=[]
for a,b in runs:
    m=(a+b)//2; print(f'{T[a]:.2f}..{T[b-1]:.2f} s  size {Q[a][2]:.0f}..{Q[b-1][2]:.0f} px, at {Q[m][0]:.0f},{Q[m][1]:.0f}',end='  ')
    n=min(24,b-a); g=[]; c.set(1,m-n//2); h=max(24,Q[m][2]*.7)
    for i in range(m-n//2,m-n//2+n):
        k,im=c.read()
        if not k: break
        x,y,_=Q[i]; g.append(cv2.getRectSubPix(im,(int(2*h),int(2*h)),(x,y)))
    A=np.stack(g).astype(np.float32); w=[]
    for i in range(1,len(A)-1):   # align neighbours by phase correlation, then compare
        G=[cv2.cvtColor(A[j].astype(np.uint8),cv2.COLOR_BGR2GRAY).astype(np.float32) for j in (i-1,i,i+1)]
        al=[]
        for j in (0,2):
            (dx,dy),_=cv2.phaseCorrelate(G[1],G[j]); al.append(cv2.warpAffine(G[j],np.float32([[1,0,-dx],[0,1,-dy]]),G[j].shape[::-1],borderMode=1))
        q=int(h*.3); D=np.abs(G[1]-(al[0]+al[1])/2)[q:-q,q:-q]; w.append((D.mean(),np.percentile(D,99)))
    w=np.array(w); print(f'flicker mean {w[:,0].mean():.2f}, 99 % {w[:,1].mean():.1f}')
    z=max(1,150/(2*h)); r=[cv2.resize(p,(150,150),interpolation=cv2.INTER_NEAREST) for p in g[:12]]; r+=[np.zeros((150,150,3),np.uint8)]*(12-len(r)); r=np.hstack(r); cv2.putText(r,f'{T[m]:.1f}s',(4,16),0,.5,(0,255,255),1); rows.append(r)
if rows: cv2.imwrite(out,np.vstack(rows))
