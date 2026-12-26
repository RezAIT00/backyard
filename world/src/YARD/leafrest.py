"""leafrest.py: every dead leaf and twig on the beds really lies on something (inspector: 92 hung 10 to 39 mm in the air). Height under it = bed, mulch heaps, single chips and the leaves below; the leaf is tilted to that ground (at most 18 degrees), then let down until its lowest twentieth touches. Also takes loose bits out of the scanned grass clumps that hang more than 8 mm from the rest.
After mulch.py and rest.py, can be repeated.   python leafrest.py [test]"""
import json,os,sys,time,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; from mend_io import wr; from scipy.spatial import cKDTree; from scipy.ndimage import maximum_filter
E=FP.E; S0=np.array([.01,-.01,.01]); TEST="test" in sys.argv; t0=time.time(); L=json.load(open(E+"LITTER.json")); by={m["name"]:m for m in L["meshes"]}; f=open(E+"LITTER.bin","rb" if TEST else "r+b"); rd=lambda n:np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4)
def geo(f,m): f.seek(m["off"]); return np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3).astype(float),np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3)
J=json.load(open(E+"PLANTS.json")); g_=open(E+"PLANTS.bin","rb"); D=.004; z=np.load(H+"/mulch_top.npz"); lo=z["lo"]; mul=z["top"]; nx,ny=mul.shape; top=np.full((nx,ny),-9.,np.float32)
def dense(P,T,step=.0025):
    a=P[T]; e=np.linalg.norm(np.stack([a[:,1]-a[:,0],a[:,2]-a[:,1],a[:,0]-a[:,2]]),axis=2).max(0); out=[P]
    for n in(2,4,8,16,32,64):
        k=(e/n<=step)&(e/(n/2)>step) if n>2 else e/n<=step; k=k if n<64 else e/(n/2)>step
        if k.any(): b=np.array([(i,j,n-i-j) for i in range(n+1) for j in range(n+1-i)])/n; out.append(np.einsum("bk,nkj->nbj",b,a[k]).reshape(-1,3))
    return np.concatenate(out)
def put(W):
    i=((W[:,:2]-lo)/D).astype(int); k=(i[:,0]>=0)&(i[:,1]>=0)&(i[:,0]<nx)&(i[:,1]<ny); np.maximum.at(top,(i[k,0],i[k,1]),W[k,2])
for n in("PLANTS_bed_main","PLANTS_bed_house"):
    m=next(m for m in J["meshes"] if m["name"]==n); P,T=geo(g_,m); P=(P+np.array(m.get("at",[0,0,0])))*S0; a=P[T]; nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); nn/=np.linalg.norm(nn,axis=1,keepdims=True)+1e-20; T=T[abs(nn[:,2])>.25]
    for q in np.array_split(T,max(1,len(T)//40000)): put(dense(P,q,.0035))
bed=maximum_filter(top,3); bed_ok=bed>-8; top=np.maximum(bed,mul); print("bed",round(bed_ok.mean()*nx*ny*D*D,1),"m2",round(time.time()-t0),"s")
for n in[f"LITTER_chip_{a}" for a in "abcd"]:
    P,T=geo(f,by[n]); V=P[::3]
    for X in np.array_split(rd(n),12): put(((np.einsum("nij,kj->nki",X[:,:3,:3].astype(float),V)+X[:,None,:3,3])*S0).reshape(-1,3))
print("with chips",round(time.time()-t0),"s"); todo=[]; I={}
for n in[n for n in by if n.startswith(("TREES_fallen","LITTER_ms_leaf")) and os.path.exists(E+n+".inst")]:
    P,T=geo(f,by[n]); V=dense(P*.01,T)*100; V=V[np.random.default_rng(1).permutation(len(V))[:2500]]; X=rd(n); I[n]=X; p=X[:,:3,3]*S0; i=((p[:,:2]-lo)/D).astype(int); k=(i>8).all(1)&(i[:,0]<nx-8)&(i[:,1]<ny-8); k[k]=bed_ok[i[k,0],i[k,1]]; todo+=[(p[j,2],n,j,V) for j in np.nonzero(k)[0]]
todo.sort(key=lambda t:t[0]); b0=[];b1=[];tl=[];hi=0
def gap(W):
    i=((W[:,:2]-lo)/D).astype(int).clip(0,[nx-1,ny-1]); u=top[i[:,0],i[:,1]]; k=u>-8; return W[:,2]-u,k
for _,n,j,V in todo:
    X=I[n][j].astype(float); W=((X[:3,:3]@V.T).T+X[:3,3])*S0; g,k=gap(W); lim=.05 if n.startswith("TREES") else .13
    if k.mean()<.7: continue
    c=np.percentile(g[k],5)
    if c>lim: hi+=1; continue      # caught in a shrub, stays there
    b0.append(c); mid=W.mean(0); M=X.copy()
    for it in range(2):      # turn the leaf to the ground: plane through what lies between leaf and ground
        A=np.c_[W[k][:,:2]-mid[:2],np.ones(k.sum())]; s=np.linalg.lstsq(A,g[k],rcond=None)[0][:2]; an=np.arctan(np.hypot(*s))
        if an<.03 or np.ptp(W,axis=0)[:2].max()<.02: break
        an=min(an,.20)*.8; ax=np.array([-s[1],s[0],0.]); ax/=np.linalg.norm(ax); K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); Q=np.eye(3)+np.sin(an)*K+(1-np.cos(an))*K@K; W2=(W-mid)@Q.T+mid; g2,k2=gap(W2)
        if k2.mean()<.7 or np.subtract(*np.percentile(g2[k2],[60,5]))>=np.subtract(*np.percentile(g[k],[60,5]))-.0005: Q2=(W-mid)@Q+mid; g2,k2=gap(Q2); W2=Q2; Q=Q.T
        if k2.mean()<.7 or np.subtract(*np.percentile(g2[k2],[60,5]))>=np.subtract(*np.percentile(g[k],[60,5]))-.0005: break
        F=np.diag(1/S0)@Q@np.diag(S0); m0=mid/S0; M[:3,:3]=F@M[:3,:3]; M[:3,3]=F@(M[:3,3]-m0)+m0; W,g,k=W2,g2,k2; tl.append(np.degrees(an))
    c=np.percentile(g[k],5); d=-(c-.0004); M[2,3]+=d*100; W[:,2]+=d; g,k=gap(W); b1.append(np.percentile(g[k],[5,50])); I[n][j]=M; put(W)
b0=np.array(b0)*1000; b1=np.array(b1)*1000; print("leaves and twigs on the beds",len(todo),"set",len(b0),"left high up",hi,"\n  lowest 5 % above ground before mm",np.percentile(b0,[1,10,50,90,99]).round(1),"over 5 mm",int((b0>5).sum()),"\n  after",np.percentile(b1[:,0],[1,50,99]).round(1),"middle of the leaf",np.percentile(b1[:,1],[10,50,90]).round(1),"tilted",len(tl),"deg",np.percentile(tl,[50,95]).round(1) if tl else "",round(time.time()-t0),"s")
if not TEST:
    for n,X in I.items(): X.astype(np.float32).tofile(E+n+".inst")
tot=0
for m in[m for m in L["meshes"] if m["name"].startswith("LITTER_ms_gc") and not m.get("loose")]:
    f.seek(m["off"]); nv,nt=m["nv"],m["nt"]; rr=lambda k,t=np.float32:np.fromfile(f,t,k); P=rr(nv*3).reshape(-1,3); T=rr(nt*3,np.int32).reshape(-1,3); N=rr(nt*9).reshape(-1,3,3); U=rr(nt*6*m.get("nuv",1)); C=rr(nt*12).reshape(-1,3,4); S=rr(nt,np.int32)
    if m.get("nuv",1)!=1: print("two uv sets, left",m["name"]); continue
    l=FP.pieces(P.astype(float),T); _,l=np.unique(l,return_inverse=True); vz=np.array([P[T[l==i]].reshape(-1,3)[:,2].min() for i in range(l.max()+1)]); base=P[:,2].min(); ok=vz<base+4.; pts=[P[np.unique(T[l==i])] for i in range(l.max()+1)]
    while True:
        t=cKDTree(np.concatenate([p for p,o in zip(pts,ok) if o])); new=[i for i in range(len(ok)) if not ok[i] and t.query(pts[i])[0].min()<.8]
        if not new: break
        ok[new]=True
    keep=ok[l]; tot+=(~ok).sum()
    if keep.all() or TEST: print(m["name"],"pieces",len(ok),"loose",(~ok).sum()); continue
    us,inv=np.unique(T[keep],return_inverse=True); at=np.array(m.get("at",[0,0,0])); q=dict(m); wr(f,m,(P[us]+at)*S0,inv.reshape(-1,3).astype(np.int32),N[keep]*[1,-1,1],U.reshape(-1,3,2)[keep],C[keep],S[keep]); d=np.array(m["at"])-at
    if "at" not in q: m.pop("at"); f.seek(m["off"]); (P[us]).astype(np.float32).tofile(f); f.seek(0,2)
    m["loose"]=1; print(m["name"],"pieces",len(ok),"loose ones out",(~ok).sum())
f.close()
if not TEST: json.dump(L,open(E+"LITTER.json.new","w")); os.replace(E+"LITTER.json.new",E+"LITTER.json")
print("loose grass pieces",tot,round(time.time()-t0),"s")
