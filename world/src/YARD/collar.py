"""collar.py: where a birch branch leaves the trunk it gets a collar, and the bark around it the black patch every birch has there (vertex colour b, M_BirchBark). Fault 52: "a brown branch ends as a blunt stump, joined to nothing". Flag "collar" in TREES.json"""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP; from scipy.spatial import cKDTree
E=FP.E; F=np.array([.01,-.01,.01]); J=json.load(open(E+"TREES.json")); assert not J.get("collar"); m=[m for m in J["meshes"] if m["name"]=="TREES_birch_wood"][0]; f=open(E+"TREES.bin","r+b"); nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s); P=(g((nv,3))*F).astype(float); T=g((nt,3),np.int32); f.seek(nt*(36+4*24),1); oc=f.tell(); C=g((nt,3,4)); print("b before",C[:,:,2].min(),C[:,:,2].max(),"g",C[:,:,1].min(),C[:,:,1].max())
l=FP.pieces(P*100,T); rad=np.zeros(nv); rad[T.ravel()]=.17*C[:,:,0].ravel()**2; big=[q for q in range(l.max()+1) if np.ptp(P[T[l==q]].reshape(-1,3)[:,2])>1. and rad[T[l==q]].max()>.04]; S=np.unique(T[np.isin(l,big)]); dark=np.zeros(nv); K=cKDTree(P[S]); n=0
for q in range(l.max()+1):
    if q in big: continue
    v=np.unique(T[l==q]); V=P[v]; r=rad[v]; i=r.argmax(); r0=r[i]
    if r0<.0045: continue
    k=np.linalg.norm(V-V[i],axis=1)<r0*2.4; b=V[k&(r>r0*.97)].mean(0); d,j=K.query(b)
    if d>.09: continue
    s=np.linalg.norm(V-b,axis=1); far=V[(s>.08)&(s<.16)]
    if len(far)<4: continue
    e=far.mean(0)-b; e/=np.linalg.norm(e); h=(V-b)@e; c=b+e*h[:,None]; dt,jt=K.query(V); out=h-(d if d<.06 else .05)      # along the branch, from the skin of the trunk
    ns=np.sin(np.arctan2(*((V-c)@np.stack([np.cross(e,[0,0,1.]),np.cross(e,np.cross(e,[0,0,1.]))]).T).T)*3+q)*.12; w=np.exp(-np.clip(out,0,None)/(.9*r0+.008)); near=s<.16; P[v[near]]=c[near]+(V-c)[near]*(1+(.75+ns[near])*w[near])[:,None]; dark[v]=np.maximum(dark[v],np.clip(1.25-np.clip(out,0,None)/(2.2*r0+.018),0,1))
    ex=b+e*max(d,.03); z=P[S]-ex; up=z[:,2]; hz=np.linalg.norm(z[:,:2],axis=1); a=2.1*r0+.012; t=np.hypot(hz/(a*(1.35+np.clip(-up/a,0,1.4)*.8)),(up-a*.15)/(a*1.5)); dark[S]=np.maximum(dark[S],np.clip(1.9-1.5*t,0,1)); n+=1
C[:,:,2]=dark[T]; f.seek(m["off"]); f.write((P/F).astype(np.float32).tobytes()); f.seek(oc); f.write(C.astype(np.float32).tobytes()); f.close(); J["collar"]=n; json.dump(J,open(E+"TREES.json","w")); print("joints",n,"dark points",(dark>.3).sum())
