"""checker.py A.mp4 B.mp4 [step]   how much one-pixel checkerboard (motion blur noise, dither) sits on edges, same frames of two films of the same walk; out: numbers per 3 s and the worst places -> checks/LIGHT/checker.jpg. LIGHT"""
import cv2, numpy as np, sys; R="C:/Backyard/"; A,B=sys.argv[1:3]; st=int(sys.argv[3]) if len(sys.argv)>3 else 12
K=np.float32([[1,-2,1],[-2,4,-2],[1,-2,1]])/4      # only the finest pattern in both directions; a clean edge in any direction gives little
c=[cv2.VideoCapture(R+p) for p in (A,B)]; n=int(min(x.get(7) for x in c)); T={}; W=[]
for i in range(n):
    f=[x.read()[1] for x in c]
    if i%st: continue
    if any(q is None for q in f): break
    v=[]
    for q in f:
        g=cv2.cvtColor(q,6).astype(np.float32); d=np.abs(cv2.filter2D(g,-1,K)); e=cv2.blur(np.abs(cv2.Sobel(g,5,1,0))+np.abs(cv2.Sobel(g,5,0,1)),(5,5))/8; m=e>12; v+=[(d*m).sum()/max(m.sum(),1),(d[m]>12).mean()*100 if m.any() else 0,cv2.blur(d*m,(41,41))]
    T.setdefault(int(i/60//3)*3,[]).append((v[0],v[3],v[1],v[4])); z=v[2]-v[5]; y,x=np.unravel_index(z.argmax(),z.shape); W.append((float(z.max()),i,x,y))
print("from s   pattern on edges A -> B   share of edge pixels with it A -> B"); [print(f"{t:4d}     {a[0]:.2f} -> {a[1]:.2f}      {a[2]:.1f} % -> {a[3]:.1f} %") for t,a in ((t,np.mean(x,0)) for t,x in T.items())]
W.sort(reverse=True); pick=[]
for w in W:
    if all(abs(w[1]-p[1])>45 for p in pick): pick.append(w)
    if len(pick)==6: break
rows=[]
for s,i,x,y in pick:
    t=[]
    for q in c: q.set(1,i); f=q.read()[1]; x0,y0=min(max(0,x-80),1760),min(max(0,y-45),990); t.append(cv2.resize(f[y0:y0+90,x0:x0+160],None,fx=5,fy=5,interpolation=0))
    cv2.putText(t[0],f"{i/60:.1f} s",(8,30),0,1,(0,255,255),2); rows.append(np.hstack(t))
cv2.imwrite(R+"checks/LIGHT/checker.jpg",np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows)-1,2)]))
