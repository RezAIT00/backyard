"""floats.py [min_cm]: finds things in the garden that touch nothing. Every connected piece of every baked mesh (YARD, PLANTS without leaves, YARDGATE), distance from its nearest point to anything else (other pieces, house, ground)"""
import json,numpy as np,sys; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; LIM=float(sys.argv[1]) if len(sys.argv)>1 else 1.5; import os
sys.path.insert(0,"C:/Backyard/world")
def load(a):
    J=json.load(open(E+a+".json")); f=open(E+a+".bin","rb")
    for m in J["meshes"]:
        if "at" not in m or m.get("inst",1)>1: continue
        f.seek(m["off"]); P=np.frombuffer(f.read(m["nv"]*12),np.float32).reshape(-1,3)+np.array(m["at"],np.float32); T=np.frombuffer(f.read(m["nt"]*12),np.int32).reshape(-1,3); yield m,P*[.01,-.01,.01],T
def sample(P,T,step=.02):
    """points on the surface, dense enough for a 1.5 cm test"""
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; L=np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1))); n=np.clip(np.ceil(ar/step**2*1.5+L/step),1,4000).astype(int); i=np.repeat(np.arange(len(T)),n); r=np.random.default_rng(1).random((len(i),2)); k=r.sum(1)>1; r[k]=1-r[k]; return np.concatenate([P[np.unique(T)],a[i]+r[:,:1]*(b-a)[i]+r[:,1:]*(c-a)[i]])
def area(a):
    """all pieces of one area as points; one process per area"""
    Q=[];names=[]
    if not os.path.exists(E+a+".json"): print("no",a); return Q,names
    for m,P,T in load(a):
        n=m["name"]
        if a=="PLANTS" and any(s in n for s in ("_leaf","_chips","_tuft","_ph_")): continue
        if a in ("FRONT","TREES") and "wood" not in n and P[:,1].max()<-1.5: continue
        # welded pieces
        key=np.round(P/.0005).astype(np.int64); _,inv=np.unique(key,axis=0,return_inverse=True); inv=inv.reshape(-1); t=inv[T]; nn=inv.max()+1; _,l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(nn,nn)),directed=False); lt=l[t[:,0]]
        if a=="PLANTS" and any(s[0]=="leaf" for s in m["slots"]): lt[:]=0
        o=np.argsort(lt,kind="stable"); u,s=np.unique(lt[o],return_index=True); 
        for i,(b,e) in enumerate(zip(s,np.r_[s[1:],len(o)])):
            S=sample(P,T[o[b:e]]); Q.append(S); names.append((n,i,a))
    return Q,names
def main():
    from concurrent.futures import ProcessPoolExecutor as PP
    with PP(6) as ex: R=list(ex.map(area,("YARD","YARDGATE","PLANTS","EXTERIOR","FRONT","TREES")))
    Q=[q for r in R for q in r[0]]; names=[n for r in R for n in r[1]]
    A=np.concatenate(Q); own=np.repeat(np.arange(len(Q)),[len(q) for q in Q]); tree=cKDTree(A); print("pieces",len(Q),"points",len(A)); cx=[(-20,20),(-8,25)]
    import importlib.util
    sp_=importlib.util.spec_from_file_location("ground","C:/Backyard/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/ground.py"); gz=None
    try: G=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(G); gz=next(getattr(G,k) for k in ("height","ground_z","z","ground") if hasattr(G,k))
    except Exception as x: print("ground:",x)
    bad=[]
    for i,S in enumerate(Q):
        if names[i][2] in ("FRONT","TREES"): continue
        s=S[np.random.default_rng(i).permutation(len(S))[:3000]]; best=9.
        for r in (LIM/100,.05,.15,.5):
            h=tree.query_ball_point(s,r,return_length=False) if len(s)<400 else None
            if h is None: d,j=tree.query(s,k=min(40,len(A)),distance_upper_bound=r,workers=6); k=(j<len(A)); ok=np.zeros_like(k); ok[k]=own[j[k]]!=i; best=d[ok].min() if ok.any() else 9.
            else: best=min([np.linalg.norm(A[x]-s[n],axis=1)[own[x]!=i].min() for n,x in enumerate(h) if (own[x]!=i).any()] or [9.])
            if best<9: break
        if gz is not None:
            low=s[s[:,2].argsort()[:200]]
            try: z=np.array([float(gz(x,y)) for x,y in low[:,:2]]); best=min(best,max(0,(low[:,2]-z).min()))
            except Exception as x: gz=None; print("ground fails",x)
        if best>LIM/100: bad.append((best,names[i],S.mean(0).round(2),(S.max(0)-S.min(0)).round(3)))
    for b in [q for q in sorted(bad,key=lambda x:-x[0]) if q[1][2] in ("YARD","YARDGATE","PLANTS")][:80]: print(f"{b[0]*100:6.1f} cm  {b[1][0]} #{b[1][1]}  at {b[2]}  size {b[3]}")
    print(len(bad),"pieces touch nothing within",LIM,"cm")
if __name__=="__main__": main()
