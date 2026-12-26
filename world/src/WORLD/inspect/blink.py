# things that stand in a film for 1 to 4 pictures only (a mesh in its coarsest stage, a wrong thing), while the picture before and the one after agree
# $Y blink.py FILM.mp4 [part of] | $Y blink.py FILM.mp4 sheet   -> NAME_blink_K.txt, then NAME_blink.txt + NAME_blink.jpg (24 strongest)
# every 64 x 64 tile of picture j is looked for in the next pictures (it may move by 40 pixels); far off in the next one, back again later = blink
import cv2,sys,numpy as np,glob,os
f=sys.argv[1]; base=f[:-4]+'_blink'
if sys.argv[2]=='sheet':
    L=[]
    for g in glob.glob(base+'_*.txt'): L+=[l.split() for l in open(g) if l.strip()]
    L=sorted([(int(a),int(b),int(c),int(d),float(e),float(h)) for a,b,c,d,e,h in L],key=lambda q:-q[4]); L=[q for q in L if q[5]<min(4.,.28*q[4]) and 88<q[2]<1832 and 88<q[3]<992]   # back exactly as before, and not at the edge, where things only leave the picture
    L=sorted(L,key=lambda q:-q[4]); G=[]
    for q in L:     # neighbours in time and place are one thing
        for g in G:
            if abs(g[0]-q[0])<=4 and abs(g[2]-q[2])<200 and abs(g[3]-q[3])<200: g[6]+=1; break
        else: G.append(list(q)+[1])
    c=cv2.VideoCapture(f); fps=c.get(5); rows=[]
    with open(base+'.txt','w') as o:
        for g in G: print(f'{g[0]/fps:.2f}s picture {g[0]} for {g[1]}, at {g[2]},{g[3]} strength {g[4]:.1f} back to {g[5]:.1f}, {g[6]} tiles',file=o)
    for g in G[:24]:
        r=[]
        for k in (-1,0,g[1]-1,g[1]):
            c.set(1,g[0]+k); ok,im=c.read(); x=min(max(g[2]-120,0),1680); y=min(max(g[3]-90,0),900); p=im[y:y+180,x:x+240].copy(); r.append(p)
        r=np.hstack(r); cv2.putText(r,f'{g[0]/fps:.2f}s {g[2]},{g[3]} n{g[1]} {g[4]:.0f}/{g[5]:.0f}',(4,14),0,.5,(0,255,255),1); rows.append(r)
    if rows:
        rows+= [np.zeros_like(rows[0])]*(len(rows)%2); cv2.imwrite(base+'.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]),[1,85])
    print(len(L),'tiles',len(G),'things'); sys.exit()
k,n=int(sys.argv[2]),int(sys.argv[3]); c=cv2.VideoCapture(f); N=int(c.get(7)); a,b=N*k//n,min(N,N*(k+1)//n+6)
if len(sys.argv)>5: a,b=int(sys.argv[4]),int(sys.argv[5])
c.set(1,a); B=[]; out=open(f'{base}_{k}.txt','w'); T,R=32,20
def rms(p,im,x,y):
    x0,y0=max(0,x-R),max(0,y-R); w=im[y0:y+T+R,x0:x+T+R]; return (max(0.,cv2.minMaxLoc(cv2.matchTemplate(w,p,cv2.TM_SQDIFF))[0])/(T*T))**.5
for j in range(a,b):
    ok,im=c.read()
    if not ok: break
    B.append(cv2.GaussianBlur(cv2.cvtColor(cv2.resize(im,(960,540),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY).astype(np.float32),(0,0),2.))   # blurred: a hard edge that moves by half a pixel is no change
    if len(B)<6: continue
    F=B[0]; i=j-5
    for y in range(4,540-T-3,24):
        for x in range(4,960-T-3,24):
            p=F[y:y+T,x:x+T]; s1=rms(p,B[1],x,y)
            if s1<5: continue
            for m in range(2,6):
                s=rms(p,B[m],x,y)
                if s<max(1.8,.3*s1) and s<.45*s1: print(i+1,m-1,2*x+T,2*y+T,round(s1,1),round(s,1),file=out); break
    B.pop(0)
out.close()
