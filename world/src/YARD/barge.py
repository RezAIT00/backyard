"""barge.py: the four gable boards of the shed (YARD_shed_trim) came 13 to 28 mm up through the roofing. Every point of them that stands above the roof goes to 4 mm below its upper face, or lower where a sheet ends nearby. Only heights change (in place, same size). Can be repeated.   python barge.py [test]"""
import json,sys,os,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); E=H+"/../../../unreal/export/"; J=json.load(open(E+"YARD.json")); by={m["name"]:m for m in J["meshes"]}; f=open(E+"YARD.bin","r+b")
def g(n):
    m=by[n]; f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); return P,T,np.array(m["at"])
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
P,T,at=g("YARD_shed_trim"); OLD=H+"/../../../checks/YARD/barge_before.npz"
if os.path.exists(OLD): z=np.load(OLD); assert len(z["P"])==len(P) and np.allclose(z["at"],at),"the trim is another mesh now: delete barge_before.npz first"; P=z["P"].copy()      # always from the original
# the four gable boards: parts that are long along the slope and thin across it
_,w=np.unique(np.round(P,2),axis=0,return_inverse=True); w=w.ravel(); e=w[np.concatenate([T[:,:2],T[:,1:]])]; lab=cc(coo_matrix((np.ones(len(e)),e.T),shape=(w.max()+1,)*2),False)[1][w]; BO=np.zeros(len(P),bool)
for k in range(lab.max()+1):
    q=np.ptp(P[lab==k],0); BO[lab==k]=q[0]>100 and q[1]<6 and q[2]>40
print("gable boards:",len(set(lab[BO])),"parts",int(BO.sum()),"points")
R,RT,ar=g("YARD_shed_roof"); R=R+ar; Q=P+at; A,B,C=(R[RT[:,k]] for k in range(3)); a,b=(B-A)[:,:2],(C-A)[:,:2]; d=a[:,0]*b[:,1]-a[:,1]*b[:,0]; d=np.where(abs(d)<1e-9,np.nan,d)
def top(x,y):
    q=np.array([x,y])-A[:,:2]; u=(q[:,0]*b[:,1]-q[:,1]*b[:,0])/d; w=(a[:,0]*q[:,1]-a[:,1]*q[:,0])/d; ok=(u>=-1e-6)&(w>=-1e-6)&(u+w<=1+1e-6); z=A[:,2]+u*(B-A)[:,2]+w*(C-A)[:,2]; return z[ok].max() if ok.any() else np.nan
def low(x,y,r=11.):
    """height of the roof here, or lower if a sheet ends within r cm along the slope (the edge between two points is straight and would cut the corner of the step)"""
    t0=top(x,y)
    if not np.isfinite(t0): return t0
    k=.0 if abs(x-X0)<1 else np.sign(X0-x)*SL; return min([t0]+[v for v in (top(x+dx,y)-k*dx for dx in np.linspace(-r,r,23) if (x+dx-X0)*(x-X0)>0) if np.isfinite(v)])
X0=R[R[:,2]>R[:,2].max()-1][:,0].mean(); q=R[abs(R[:,0]-X0)>15]; SL=-np.polyfit(abs(q[:,0]-X0),q[:,2],1)[0]; print("ridge at",X0.round(1),"slope",SL.round(3))
t0=np.array([top(x,y) for x,y in Q[:,:2]]); near=BO&np.isfinite(t0)&(Q[:,2]-t0>-4.); t=np.array([low(*q[:2]) if n else np.nan for q,n in zip(Q,near)]); over=Q[:,2]-t; hit=np.isfinite(t)&(over>-.4); new=np.where(hit,np.minimum(t-.4,Q[:,2]),Q[:,2]); print("points moved",int((new<Q[:,2]-1e-3).sum()),"of",len(Q),"by at most mm",((Q[:,2]-new).max()*10).round(1))
def faces(Z):
    """every face of the boards sampled: how many samples lie above the roof"""
    V=np.c_[Q[:,:2],Z]; g=np.random.default_rng(1); s=T[(near[T]).any(1)]; w=g.dirichlet([.6]*3,(len(s),12)); S=np.einsum("nkc,ncd->nkd",w,V[s]).reshape(-1,3); o=S[:,2]-np.array([top(x,y) for x,y in S[:,:2]]); o=o[np.isfinite(o)]; return len(o),int((o>.05).sum()),(o.max()*10).round(1)
print("faces: samples, above the roof, highest mm: before",faces(Q[:,2]),"after",faces(new))
if "test" not in sys.argv: os.path.exists(OLD) or np.savez(OLD,P=P,at=at); P[:,2]=(new-at[2]).astype(np.float32); f.seek(by["YARD_shed_trim"]["off"]); f.write(P.astype(np.float32).tobytes()); print("written")
