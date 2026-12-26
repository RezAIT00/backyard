"""oldposts.py: reads where the plain rail fences of STREET stand (lots N13, E1) -> fence_old.json {lot: [[x,y,z ground,heading],...]}"""
import json,numpy as np,sys; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
R="C:/Backyard/"; sys.path.insert(0,R+"world"); import plan; J=json.load(open(R+"unreal/export/STREET.json")); f=open(R+"unreal/export/STREET.bin","rb"); out={}
for m in J["meshes"]:
    if not any(k in m["name"] for k in ("N13","E1")) or not m["name"].endswith("_fence"): continue
    sl=[s[1] if isinstance(s,list) else s for s in m["slots"]]; f.seek(m["off"]); P=(np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+m.get("at",[0,0,0]))*[.01,-.01,.01]; T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); print(m["name"],m["nt"],sl[:12])
    pass
    _,w=np.unique(np.round(P,4),axis=0,return_inverse=True); w=w.ravel(); t=w[T]; e=np.concatenate([t[:,:2],t[:,1:]]); l=cc(coo_matrix((np.ones(len(e)),e.T),shape=(w.max()+1,)*2),False)[1][w]; o=np.argsort(l); A=[]
    for q in np.split(o,np.nonzero(np.diff(l[o]))[0]+1):
        p=P[q]; d=np.ptp(p,0)
        if 1.30<d[2]<1.46 and max(d[:2])<.19 and min(d[:2])>.09:
            c=p.mean(0); b=p[p[:,2]>p[:,2].max()-.5]-c; a=np.arctan2(*np.linalg.svd(b[:,:2],full_matrices=False)[2][0][::-1]); A.append([round(float(v),3) for v in (c[0],c[1],p[:,2].min()+.3,a)])
    k=m["name"].split("_")[1]; out[k]=out.get(k,[])+A; print(k,len(A))
json.dump(out,open(R+"world/src/YARD/mill/fence_old.json","w"))
L=plan.ROADS["mill_road"]["line"]
for k,A in out.items():
    print(k); [print("  ",a, "off",round(float(plan.dist(L,np.array([a[0]]),np.array([a[1]]))[0][0]),2),"z",round(float(plan.surface(a[0],a[1])),3)) for a in A]
