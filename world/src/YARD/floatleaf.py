"""floatleaf.py [min_cm]: leaves, flowers and stems of PLANTS (single plants and placed copies) that touch nothing. Per mesh, because a plant holds itself; the ground counts for the lowest parts"""
import json,numpy as np,sys; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; LIM=float(sys.argv[1])/100 if len(sys.argv)>1 else .015; A=sys.argv[2] if len(sys.argv)>2 else "PLANTS"
J=json.load(open(E+A+".json")); f=open(E+A+".bin","rb"); G={}
for m in J["meshes"]:      # parts of one plant share the name up to the last word
    G.setdefault("_".join(m["name"].split("_")[:-1]) if "at" in m else m["name"],[]).append(m)
F=np.array([.01,-.01,.01]); out=[]; tot=0
V=[];own=[];nm=[];zz=[];c0=0
for m in J["meshes"]:
    if '_chips' in m['name']: continue      # bark chips lie on the soil, which is not in this file
    f.seek(m["off"]); P=(np.frombuffer(f.read(m["nv"]*12),np.float32).reshape(-1,3)+np.array(m.get("at",(0,0,0)),np.float32))*F; T=np.frombuffer(f.read(m["nt"]*12),np.int32).reshape(-1,3)
    if "at" not in m or m.get("inst",1)>1: P=P+[1000.+50*len(nm),0,0]
    key=np.round(P/.0004).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); t=iv[T]; nn=iv.max()+1; _,l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(nn,nn)),directed=False); lt=l[t[:,0]]
    u,lt=np.unique(lt,return_inverse=True); a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; L=np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1))); q=np.nonzero(L>.006)[0]; pts=[a];ow=[lt]
    for A_,B_ in ((a,b),(b,c),(c,a)):      # points every 4 mm along the edges: a twig is long thin triangles
        d=np.linalg.norm(B_[q]-A_[q],axis=1); n=np.clip(np.ceil(d/.004),1,900).astype(int); i=np.repeat(np.arange(len(q)),n); o=np.arange(len(i))-np.repeat(np.cumsum(n)-n,n); w=(o/n[i])[:,None]; pts.append(A_[q][i]*(1-w)+B_[q][i]*w); ow.append(lt[q][i])
    V.append(np.concatenate(pts).astype(np.float32)); own.append(np.concatenate(ow)+c0); nm+=[m["name"]]*len(u); c0+=len(u)
V=np.concatenate(V); own=np.concatenate(own); print("pieces",c0,"points",len(V)); t=cKDTree(V); best=np.full(c0,9.); rng=np.random.default_rng(0)
todo=np.arange(c0)
for K in (8,32,128,600):
    s=np.isin(own,todo); q=np.nonzero(s)[0]; q=q if len(q)<4e6 else rng.choice(q,4000000,replace=False)
    for b in range(0,len(q),max(20000,40000000//K)):
        e=q[b:b+max(20000,40000000//K)]; d,j=t.query(V[e],k=K,distance_upper_bound=.06,workers=6); ok=(j<len(V)); jj=np.where(ok,j,0); ok&=own[jj]!=own[e][:,None]; d=np.where(ok,d,9.).min(1); np.minimum.at(best,own[e],d)
    todo=np.nonzero(best>LIM)[0]; print("k",K,"left",len(todo),flush=True)
    if not len(todo): break
lo=np.full((c0,3),1e9); hi=-lo
for a in range(3): np.minimum.at(lo[:,a],own,V[:,a]); np.maximum.at(hi[:,a],own,V[:,a])
import collections; C=collections.Counter(nm[i] for i in todo); N=collections.Counter(nm)
for n,k in C.most_common(60):
    i=[q for q in todo if nm[q]==n]; b=best[i]; w=i[int(np.argmax(np.where(b<9,b,.3)))]; print(f"{n:42s} {k:5d} of {N[n]:6d}  widest gap {min(best[w],.3)*100:5.1f} cm  at {np.round((lo[w]+hi[w])/2,2)} size {np.round(hi[w]-lo[w],3)}")
