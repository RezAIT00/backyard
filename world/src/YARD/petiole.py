"""petiole.py [test]: run after leaves.py. Leaves of the shrubs that end up to 4 cm before their twig get the missing leaf stalk: a thin bent tube from the twig to the leaf base, in the colour between twig and leaf.
Writes PLANTS.bin/json in place (flag "petiole")"""
import json,numpy as np,sys,os,time; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; TEST="test" in sys.argv; t0=time.time(); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9); rng=np.random.default_rng(5)
J=json.load(open(E+"PLANTS.json")); assert J.get("rounded"),"leaves.py first"; assert not J.get("petiole"),"already done"
f=open(E+"PLANTS.bin","rb"); g=None if TEST else open(E+"PLANTS.new","wb"); tot=0
def tubes(A,B,CA):
    """A twig points, B leaf bases (n,3) cm; 3 sides, 3 lengths -> P (n*12,3), T, N per corner, colour per corner"""
    n=len(A); L=np.linalg.norm(B-A,axis=1,keepdims=True); M=(A+B)/2+np.c_[np.zeros((n,2)),.16*L]+rng.normal(0,.05,(n,3))*L; t=np.array([0,.33,.67,1.]); Q=((1-t)**2)[None,:,None]*A[:,None]+(2*t*(1-t))[None,:,None]*M[:,None]+(t*t)[None,:,None]*B[:,None]
    D=nrm(np.gradient(Q,axis=1)); u=nrm(np.cross(D,np.where(abs(D[...,2:])<.9,[[[0,0,1.]]],[[[1.,0,0]]]))); v=np.cross(D,u); a=np.arange(3)*2*np.pi/3; r=np.array([.105,.075,.07,.085])[None,:,None,None]*np.clip(L/2.2,.75,1.25)[:,None,None]
    nn=np.cos(a)[None,None,:,None]*u[:,:,None]+np.sin(a)[None,None,:,None]*v[:,:,None]; P=(Q[:,:,None]+r*nn); T=[]
    for i in range(3):
        for k in range(3): b=(k+1)%3; T+=[[i*3+k,i*3+b,i*3+3+b],[i*3+k,i*3+3+b,i*3+3+k]]
    T=np.array(T); TT=(T[None]+12*np.arange(n)[:,None,None]).reshape(-1,3); c=CA[:,None]*(1-t[None,:,None]*.75)+np.array([.44,.50,.27,.62])*(t[None,:,None]*.75); c=np.repeat(c,3,axis=1).reshape(-1,4); return P.reshape(-1,3),TT,nn.reshape(-1,3),c
for m in J["meshes"]:
    nv,nt,nuv=m["nv"],m["nt"],m.get("nuv",1); f.seek(m["off"]); rd=lambda n,t=np.float32:np.frombuffer(f.read(n*4),t); P=rd(nv*3).reshape(-1,3); T=rd(nt*3,np.int32).reshape(-1,3); N=rd(nt*9).reshape(-1,3,3); U=[rd(nt*6).reshape(-1,3,2) for _ in range(nuv)]; C=rd(nt*12).reshape(-1,3,4); S=rd(nt,np.int32)
    if g: m["off"]=g.tell()
    leaf=[i for i,s in enumerate(m["slots"]) if s[0]=="leaf"]; stem=[i for i,s in enumerate(m["slots"]) if s[0]=="vc"]
    if leaf and stem and nt>300 and not any(s in m["name"] for s in ("_chips","_tuft","_ph_","_leaf_","_misc","_strap")):
        ls=np.isin(S,leaf); ss=np.isin(S,stem); key=np.round(P/.04).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); t=iv[T]; q=iv.max()+1; _,l=cc(sp.coo_matrix((np.ones(nt*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(q,q)),directed=False); lt=l[t[:,0]]
        lp=np.unique(lt[ls]); mixed=np.unique(lt[ss]); lp=lp[~np.isin(lp,mixed)]
        # twig pieces: only what is long enough to be a twig, not a sepal or a stamen
        a,b,c=P[T[ss,0]],P[T[ss,1]],P[T[ss,2]]; si=np.nonzero(ss)[0]; ps=[];ow=[]
        for A_,B_ in ((a,b),(b,c),(c,a)): d=np.linalg.norm(B_-A_,axis=1); n=np.clip(np.ceil(d/.25),1,400).astype(int); i=np.repeat(np.arange(len(d)),n); o=np.arange(len(i))-np.repeat(np.cumsum(n)-n,n); w=(o/n[i])[:,None]; ps.append(A_[i]*(1-w)+B_[i]*w); ow.append(si[i])
        ps=np.concatenate(ps); ow=np.concatenate(ow); pl=lt[ow]; lo=np.full((q,3),1e9); hi=-lo; [ (np.minimum.at(lo[:,k],pl,ps[:,k]),np.maximum.at(hi[:,k],pl,ps[:,k])) for k in range(3)]; big=np.linalg.norm(hi-lo,axis=1)[pl]>4; ps,ow=ps[big],ow[big]
        if len(ps) and len(lp):
            tv=T[ls].ravel(); lv=np.repeat(lt[ls],3); u,i=np.unique(tv,return_index=True); pv=lv[i]; k=np.isin(pv,lp); u,pv=u[k],pv[k]; d,j=cKDTree(ps).query(P[u],workers=6); o=np.lexsort((d,pv)); u,pv,d,j=u[o],pv[o],d[o],j[o]; _,fi,ct=np.unique(pv,return_index=True,return_counts=True)
            lo=np.minimum.reduceat(P[u],fi); hi=np.maximum.reduceat(P[u],fi); ce=np.add.reduceat(P[u],fi)/ct[:,None]; sz=np.linalg.norm(hi-lo,axis=1); gap=d[fi]; ok=(gap>.35)&(gap<6)&(sz>2.2); far=((gap>=6)&(sz>2.2)).sum()
            if ok.any():
                A=ps[j[fi]][ok]; B=P[u[fi]][ok]; B=B+nrm(ce[ok]-B)*.3; CA=C[ow[j[fi]][ok]].mean(1); P2,T2,N2,C2=tubes(A.astype(float),B.astype(float),CA); fl=np.sign((nrm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]))*N.mean(1)).sum(1).mean()); w=np.sign((np.cross(P2[T2[:,1]]-P2[T2[:,0]],P2[T2[:,2]]-P2[T2[:,0]])*N2[T2].mean(1)).sum(1).mean()); T2=T2 if w==fl else T2[:,::-1]
                n2=len(T2); T=np.concatenate([T,T2+nv]).astype(np.int32); P=np.concatenate([P,P2.astype(np.float32)]); N=np.concatenate([N,N2[T2]]); U=[np.concatenate([x,np.zeros((n2,3,2),np.float32)]) for x in U]; C=np.concatenate([C,C2[T2]]); S=np.concatenate([S,np.full(n2,stem[0],np.int32)]); m["nv"],m["nt"]=len(P),len(T); tot+=ok.sum()
                print(f"{m['name']:28s} leaves {len(lp):6d}  stalks {ok.sum():5d}  gap median {np.median(gap[ok]):.1f} max {gap[ok].max():.1f} cm, further than 6 cm {far}, twig colour {CA.mean(0).round(2)}")
    if g: [g.write(np.ascontiguousarray(a,dtype=t).tobytes()) for a,t in [(P,np.float32),(T,np.int32),(N,np.float32)]+[(x,np.float32) for x in U]+[(C,np.float32),(S,np.int32)]]
f.close(); print("stalks",tot,"triangles",tot*18,"s",round(time.time()-t0))
if g: g.close(); J["petiole"]=1; json.dump(J,open(E+"PLANTS.json","w")); os.replace(E+"PLANTS.new",E+"PLANTS.bin")
