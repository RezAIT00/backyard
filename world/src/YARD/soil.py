"""The ground under the lawn: 2.5 cm grid with the film's wear, moss, dryness and grass density as vertex colour, and LAWN_walk, the coarse invisible copy that feet stand on (core/ground.py exactly).  python soil.py -> unreal/export/LAWN_SOIL.*"""
import sys, os, time, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import lawnmaps as LM, bywrite as W; from lawnmaps import noise, ground
def par(X,Y):
    """the maps in 5 processes, they only depend on x and y"""
    from concurrent.futures import ProcessPoolExecutor as E
    n=np.array_split(np.arange(len(X)),20)
    with E(5) as e: r=list(e.map(LM.maps,[X[i] for i in n],[Y[i] for i in n]))
    return {k:np.concatenate([np.broadcast_to(q[k],len(i)) for q,i in zip(r,n)]) for k in ("wear","moss","dry","den","free")}
t0=time.time(); A=W.Area("LAWN_SOIL") if __name__=="__main__" else None
def micro(x,y,wear): return .0045*noise(x,y,.16,81)+.0028*noise(x,y,.045,82,2)*(.5+wear)
def edge(X,Y):
    """outside the fence boards the slab dives under the neighbours' ground instead of ending in a cut 5 cm above it (WORLD's fault 18)"""
    t=np.clip(np.maximum(np.maximum(-8.12-X,X-8.04),Y-17.14)/.12,0,1); return .16*t*t*(3-2*t)
def grid(sp,x0,x1,y0,y1):
    gx,gy=np.linspace(x0,x1,round((x1-x0)/sp)+1),np.linspace(y0,y1,round((y1-y0)/sp)+1); X,Y=np.meshgrid(gx,gy); nx=len(gx); i,j=np.meshgrid(np.arange(nx-1),np.arange(len(gy)-1)); v=(j*nx+i).ravel(); return X.ravel(),Y.ravel(),np.stack([v,v+1,v+1+nx,v+nx],1)
def soil(name,sp,fine):
    X,Y,F=grid(sp,-8.35,8.35,LM.YEND-.1,17.35); cx,cy=X[F].mean(1),Y[F].mean(1); F=F[~((np.abs(cx)<3.9)&(cy>.1)&(cy<3.5)|(cx>-5.5)&(cy<-.1)&(cx<7.3)|(cy<-9.45)|(cx>7.2)&(cy<-.3))]; u,inv=np.unique(F,return_inverse=True); F=inv.reshape(-1,4); X,Y=X[u],Y[u]; m=par(X,Y) if fine else None
    Z=ground.z(X,Y)+(micro(X,Y,m["wear"]) if fine else 0)-edge(X,Y); T=np.concatenate([F[:,:3],F[:,[0,2,3]]]); c=np.stack([m["wear"],m["moss"],m["dry"],m["den"]*(m["free"]>0)],1) if fine else None; A.mesh(name,np.stack([X,Y,Z],1),T,uv=[np.stack([X,Y],1)],col=c,slots=[("soil",name)],at=(0,0,0),texuv=0,**(dict(nocol=True) if fine else {})); print(name,len(T))
if __name__=="__main__": soil("LAWN_soil",.025,True); soil("LAWN_walk",.10,False); A.done(); print(f"{time.time()-t0:.0f}s")
