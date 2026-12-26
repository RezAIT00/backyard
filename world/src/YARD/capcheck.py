"""capcheck.py AREA [WILDCARD] [x,y,z r]    lists rings still open in the solid slots, and why caps.py left them"""
import json,sys,fnmatch,numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; A=sys.argv[1]; W=sys.argv[2] if len(sys.argv)>2 else "*"; Q=np.array([float(v) for v in sys.argv[3].split(",")]) if len(sys.argv)>3 else None; RR=float(sys.argv[4]) if len(sys.argv)>4 else .1; J=json.load(open(E+A+".json")); f=open(E+A+".bin","rb"); tot=0
for m in J["meshes"]:
    if not fnmatch.fnmatch(m["name"],W): continue
    vc=[i for i,s in enumerate(m["slots"]) if s[0]=="vc"]; k=m.get("nuv") or 1; nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); P=np.fromfile(f,np.float32,nv*3).reshape(-1,3); T=np.fromfile(f,np.int32,nt*3).reshape(-1,3); f.seek(nt*(36+24*k+48),1); S=np.fromfile(f,np.int32,nt); T=T[np.isin(S,vc)]
    if not len(T): continue
    w=np.unique(np.round(P/.002).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); t=w[T]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); T,t=T[ok],t[ok]; d=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); raw=np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]); q=np.sort(d,1); q=q[:,0].astype(np.int64)*(w.max()+1)+q[:,1]; _,inv,c=np.unique(q,return_inverse=True,return_counts=True); b=c[inv.reshape(-1)]==1; D,rw=d[b],raw[b]
    if not len(D): continue
    n=w.max()+1; l=cc(coo_matrix((np.ones(len(D)),D.T),shape=(n,n)),False)[1][D[:,0]]; l=np.unique(l,return_inverse=True)[1].reshape(-1); g=l.max()+1; ne=np.bincount(l); deg=np.bincount(D.ravel(),minlength=n); bad=np.bincount(l,(deg[D]!=2).any(1),g); X=P[rw[:,0]].astype(float); ctr=np.stack([np.bincount(l,X[:,j],g) for j in range(3)],1)/ne[:,None]; r=np.sqrt(np.bincount(l,((X-ctr[l])**2).sum(1),g)/ne); W0=(ctr+m["at"])*[.01,-.01,.01]; s=r>=.12; tot+=int(s.sum())
    if Q is not None:
        for i in np.nonzero(np.linalg.norm(W0-Q,axis=1)<RR)[0]:
            if r[i]>.1: print(m["name"],W0[i].round(3),"r mm",(r[i]*10).round(1),"edges",ne[i],"bad",bad[i])
    elif s.sum()>20: print(m["name"],"open >=1.2 mm:",int(s.sum()),"of them bad",int((s&(bad>0)).sum()),"edges",np.bincount(ne[s])[:40].tolist())
print("open rings",tot)
