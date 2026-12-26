"""unroll.py AREA MESH TEX OUT [old=file.npz]: the four long sides of one board or post laid flat, 1 mm per pixel (old = texels of a backup put back first)"""
import sys,os,json,re,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP; from PIL import Image
src=open(os.path.dirname(os.path.abspath(__file__))+"/narrow.py").read(); import cv2; ns=dict(np=np,cv2=cv2); exec(src[src.index("def raster"):src.index("for A in WOOD")],ns); globals().update({k:ns[k] for k in("raster","bary","frame","smp")})
def sides(P,T,N,U,tr,I):
    S=I.shape[0]; X=P[T[tr]].astype(float); n=N[tr].mean(1); n/=np.linalg.norm(n,axis=1,keepdims=True); ar=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2; c,a,h,g=frame(X,n,ar); D=np.stack([a,-a,h,-h,g,-g]); k=np.argmax(n@D.T,1); L=(X-c)@np.stack([a,h,g],1); out=[]
    for d in range(2,6):
        z=np.flatnonzero(k==d); o=1 if d>3 else 2
        if not len(z): out.append(None); continue
        r=L[z][:,:,[0,o]]; lo=r.min((0,1)); sh=np.ceil((r.max((0,1))-lo)*10).astype(int)+2; q=(r-lo)*10; M=raster(q,(sh[1],sh[0]),range(len(z))); y,x=np.nonzero(M>=0); i=M[y,x]; b=np.clip(bary(np.stack([x+.5,y+.5],1),q[i]),0,1); p=(b[:,:,None]*(U[tr][z][i]*S)).sum(1); im=np.zeros(M.shape+(3,),np.uint8); im[y,x]=smp(I,p); out.append(im)
    return out,(a,h,g),(L.min((0,1)),L.max((0,1)))
if __name__=="__main__":
    A,nm,tex,o=sys.argv[1:5]; J=json.load(open(FP.E+A+".json")); m=[m for m in J["meshes"] if m["name"]==nm][0]; P,T,N,U,C=FP.read(open(FP.E+A+".bin","rb"),m); I=np.asarray(Image.open(FP.E+"tex/"+tex+"_base.png").convert("RGB")).copy()
    for x in sys.argv[5:]:
        if x.startswith("old="): z=np.load(x[4:]); I.reshape(-1,3)[z["i"]]=z["v"]
    s,ax,bb=sides(P,T,N,U,np.arange(len(T)),I); print("axes",np.round(ax,2).tolist(),"box",np.round(bb,1).tolist()); w=max(i.shape[1] for i in s if i is not None); R=[]
    for i in s:
        if i is None: continue
        q=np.zeros((i.shape[0]+8,w,3),np.uint8); q[:i.shape[0],:i.shape[1]]=i; R.append(q); print(i.shape,"mean",i[i.any(2)].mean(0).round())
    Image.fromarray(np.concatenate(R)).save(o,quality=92)
