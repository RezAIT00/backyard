"""which faces of the fences carry a smeared picture: per piece and face direction, how much the baked colour changes along the grain (smear) against across it (wood)"""
import json,numpy as np,sys; from PIL import Image; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; from scipy.ndimage import gaussian_filter
Image.MAX_IMAGE_PIXELS=None
E="C:/Backyard/unreal/export/"
def pieces(P,T):
    k=np.unique(np.round(P/.05).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); t=k[T]; n=k.max()+1; l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),directed=False)[1]; return l[t[:,0]]
def read(f,m):
    nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s); return g((nv,3))+np.array(m["at"],np.float32),g((nt,3),np.int32),g((nt,3,3)),g((nt,3,2)),g((nt,3,4))
if __name__=="__main__":
  for A,m in [(A,m) for A in ("YARD","YARDGATE") for m in json.load(open(E+A+".json"))["meshes"]]:
    if m["name"] not in ("YARD_fence_left","YARD_fence_rear","YARD_fence_right","YARD_gap_right","YARD_shed_trim","YARD_shed_boards","YARD_sidegate_gate","YARD_sidegate","YARD_fence_front"): continue
    P,T,N,U,C=read(open(E+A+".bin","rb"),m); lt=pieces(P,T); im=Image.open(E+"tex/"+m["slots"][0][1]+"_base.png").convert("L"); I=np.asarray(im,np.float32)/255; H,W=I.shape; I=gaussian_filter(I,.7); gy,gx=np.gradient(I)
    X=P[T]; n=N.mean(1); n/=np.linalg.norm(n,axis=1,keepdims=True); e1,e2=X[:,1]-X[:,0],X[:,2]-X[:,0]; u=U*[W,H]; u1,u2=u[:,1]-u[:,0],u[:,2]-u[:,0]; ar=np.linalg.norm(np.cross(e1,e2),axis=1)/2
    out={}
    bc=np.random.default_rng(1).dirichlet((1,1,1),12); g=np.zeros(3)
    axis=np.zeros((lt.max()+1,3)); 
    for q in range(lt.max()+1): V=X[lt==q].reshape(-1,3); w,e=np.linalg.eigh(np.cov(V.T)); axis[q]=e[:,2]; 
    a=axis[lt]; a=a-n*(a*n).sum(1,keepdims=True); la=np.linalg.norm(a,axis=1,keepdims=True); end=la[:,0]<.5; a/=np.maximum(la,1e-6); b=np.cross(n,a)
    def tex(d):   # texture pixels per cm in direction d
        M=np.stack([e1,e2],2); s=np.stack([np.linalg.lstsq(M[i],d[i],rcond=None)[0] for i in range(len(M))]); return s[:,:1]*u1+s[:,1:]*u2
    ta,tb=tex(a),tex(b); ga=np.zeros(len(T)); gb=np.zeros(len(T))
    for k in bc:
        uv=(u*k[None,:,None]).sum(1); x=np.clip(uv[:,0].astype(int),0,W-1); y=np.clip((H-uv[:,1]).astype(int),0,H-1); y2=np.clip(uv[:,1].astype(int),0,H-1); y=y2 if "-flip" in sys.argv else y
        for t,o in ((ta,ga),(tb,gb)): tt=t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9); o+=np.abs(gx[y,x]*tt[:,0]-(1 if "-flip" not in sys.argv else -1)*gy[y,x]*tt[:,1])
    d=np.round(n).astype(int); print("\n",m["name"],W,H,"px per cm",np.round(np.median(np.linalg.norm(ta,axis=1)),1),np.round(np.median(np.linalg.norm(tb,axis=1)),1),"end faces area %.2f"%(ar[end].sum()/ar.sum()))
    hz=np.abs(axis[lt][:,2])<.5
    for lab,sel in (("upright",~hz),("lying",hz)):
        for dd in ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)):
            k=sel&~end&((n@np.array(dd))>.8)
            if k.sum()>5: r=ga[k]/np.maximum(gb[k],1e-6); print(" ",lab,dd,"tris",k.sum(),"m2 %.2f"%(ar[k].sum()*1e-4),"along %.4f across %.4f"%(ga[k].mean()/12,gb[k].mean()/12),"smeared share %.2f"%(ar[k&(ga>gb*1.5)].sum()/ar[k].sum()))
