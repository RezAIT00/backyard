import sys,json,numpy as np; sys.path.insert(0,"world/src/YARD"); import fprobe as FP
F=np.array([.01,-.01,.01]); J=json.load(open(FP.E+"TREES.json")); print({k:v for k,v in J.items() if k!="meshes"}); m=[m for m in J["meshes"] if m["name"]=="TREES_maple_wood"][0]; f=open(FP.E+"TREES.bin","rb"); nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s)
P=(g((nv,3))*F).astype(float)+np.array(m.get("at",[0,0,0]))*F; T=g((nt,3),np.int32); N=g((nt,3,3))*[1,-1,1]; U=[g((nt,3,2)) for _ in range(4)]; C=g((nt,3,4)); S=g((nt,),np.int32)
l=FP.pieces(P*100,T); rad=np.zeros(nv); rad[T.ravel()]=.17*C[:,:,0].ravel()**2; b=np.bincount(l); 
for q in np.argsort(-b)[:8]: v=np.unique(T[l==q]); print("piece",q,"tris",b[q],"z",P[v,2].min().round(2),P[v,2].max().round(2),"rad",rad[v].min().round(3),rad[v].max().round(3),"xy",P[v].min(0).round(2),P[v].max(0).round(2))
q=np.argmax(b); t=l==q; v=np.unique(T[t])
for z in np.arange(-.3,4.2,.2):
    k=v[abs(P[v,2]-z)<.03]
    if len(k)<4: continue
    c=P[k,:2].mean(0); r=np.hypot(*(P[k,:2]-c).T); print("z %.1f n %d centre %s r %.3f..%.3f..%.3f rad %.3f"%(z,len(k),c.round(3),r.min(),np.median(r),r.max(),rad[k].mean()))
tz=P[T[t]][:,:,2].mean(1); k=(tz<2.4); u=U[0][t][k]; print("uv0",u.reshape(-1,2).min(0),u.reshape(-1,2).max(0)); X=P[T[t][k]]
e=np.linalg.norm(X[:,1]-X[:,0],axis=1); print("edge mm",np.percentile(e*1000,[5,50,95]).round(1),"tris below 2.4",k.sum()); w=np.concatenate([U[i][t][k].reshape(-1,2) for i in (1,2,3)],1); print("wind",w.min(0).round(4),w.max(0).round(4))
np.savez("checks/YARD/trunk.npz",P=P,T=T,U0=U[0],U1=U[1],U2=U[2],U3=U[3],C=C,N=N,l=l)
