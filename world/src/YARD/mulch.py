"""mulch.py: the beds were bare soil with 995 single chips per m2, a real bed is covered. Eight small heaps (radius 10 cm) of scanned bark (Poly Haven bark_debris_01, CC0): every chip is dropped onto a height field, tilts with what lies under it and rests there, so chips lie across each other. About 38 heaps per m2 follow the bumps of the ground.
Single chips stay only where no heap covers them (edges of the beds); dead leaves and twigs come up onto the mulch. LITTER_mulch_0..7 in LITTER.bin, slot ["mulch","bark"] = M_Mulch. vertex colour: r grey..red-brown, g tone / 2, b light that gets down to it.
Can run again: the state before is kept in mulch_before.npz.   python mulch.py"""
import sys,os,json,time,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; from mend_io import wr; from scipy.spatial import cKDTree; from scipy.ndimage import maximum_filter,gaussian_filter,distance_transform_edt
from concurrent.futures import ProcessPoolExecutor
E=FP.E; HR=.10; CS=.002; NV=8; S0=np.array([.01,-.01,.01])
def cluster(P,T,U,N,c):
    """vertices in one cell of size c become one; corner uv and normals stay with their triangle"""
    k=np.floor(P/c).astype(np.int64); _,i=np.unique(k,axis=0,return_inverse=True); i=i.ravel(); n=i.max()+1; w=np.bincount(i,minlength=n); Q=np.stack([np.bincount(i,P[:,j],n)/w for j in range(3)],1); t=i[T]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); s=np.sort(t,1); _,first=np.unique(s,axis=0,return_index=True); m=np.zeros(len(t),bool); m[first]=1; ok&=m; return Q,t[ok],U[ok],N[ok]
def chips():
    Z=np.load(H+"/../../../assets/YARD_debris.npz"); out=[]
    for h in "abcd":
        P,T,U,N=[Z[f"bark_debris_01_{h}_LOD3|{q}"] for q in "PTUN"]; P=P.astype(float); c=P.mean(0); e=np.linalg.eigh(np.cov((P-c).T))[1][:,::-1].copy(); e[:,1]=np.cross(e[:,2],e[:,0]); q=(P-c)@e; lo,hi=q.min(0),q.max(0); s=(hi-lo).max(); q=(q-(lo+hi)/2)/s; w=(N.reshape(-1,3)@e).reshape(-1,3,3); U=U.reshape(-1,3,2)
        out.append([cluster(q,T,U,w,c) for c in (.040,.062,.11)]+[(hi-lo)/s])
    return out
def heap(v):
    rng=np.random.default_rng(700+v); src=chips(); n=int(2*HR*1.35/CS); hm=np.zeros((n,n)); own=np.zeros((n,n),bool); o=n*CS/2; L=np.concatenate([rng.uniform(.007,.013,70),np.clip(rng.lognormal(np.log(.026),.42,150),.013,.062)]); L=np.concatenate([L[:70],rng.permutation(L[70:])]); ph=rng.uniform(0,6.283,3); out=[]
    for l in L:
        k=rng.integers(4); lod=2 if l<.013 else 1 if l<.028 else 0; Q,T,U,N=src[k][lod]; d=src[k][3]; wd=l*rng.uniform(.20,.58); th=np.clip(l*rng.uniform(.07,.17),.0014,.0062); sc=np.array([l,wd,th])/d; X=Q*sc; nn=N/sc; bend=rng.normal(0,.10)/l; X[:,2]+=bend*(X[:,0]**2-(l/2)**2/3); a=rng.uniform(0,6.283); r=HR*np.sqrt(rng.random())*(1+.13*np.sin(2*a+ph[0])+.10*np.sin(3*a+ph[1])); r=max(0,min(r,HR*1.2-l*.35)); c=np.array([r*np.cos(a),r*np.sin(a)]); y=rng.uniform(0,6.283); flip=rng.random()<.5
        R=np.array([[np.cos(y),-np.sin(y),0],[np.sin(y),np.cos(y),0],[0,0,1]])
        if flip: R=R@np.diag([1.,-1,-1])
        def cells(X): i=np.floor((X[:,:2]+c+o)/CS).astype(int).clip(0,n-1); return i[:,0],i[:,1]
        def dense(X): t=X[T]; return np.concatenate([X,t.mean(1),(t[:,0]+t[:,1])/2,(t[:,1]+t[:,2])/2,(t[:,2]+t[:,0])/2])
        W=dense(X@R.T); i,j=cells(W); hh=hm[i,j]; A=np.c_[W[:,:2],np.ones(len(W))]; g=np.linalg.lstsq(A,np.maximum(hh,np.percentile(hh,45)),rcond=None)[0][:2]; g=g+rng.normal(0,.10,2); m=np.hypot(*g); g*=min(1,.62/max(m,1e-6)); nz=np.array([-g[0],-g[1],1]); nz/=np.linalg.norm(nz); ax=np.cross([0,0,1],nz); s=np.linalg.norm(ax); co=nz[2]
        if s>1e-6: K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); R=(np.eye(3)+K+K@K/(1+co))@R
        W=dense(X@R.T); i,j=cells(W); gap=W[:,2]-hm[i,j]; z=-np.percentile(gap,3)-.0006; X=X@R.T+np.r_[c,z]; nn=nn@R.T; nn/=np.linalg.norm(nn,axis=2,keepdims=True); np.maximum.at(hm,(i,j),W[:,2]+z); own[i,j]=1
        out.append((X,T,U,nn,rng.beta(1.6,1.6),np.clip(rng.lognormal(0,.28),.5,1.6)))
    top=gaussian_filter(maximum_filter(hm,5),3.); P=[];TT=[];UU=[];NN=[];CC=[];b=0
    for X,T,U,nn,r,t in out:
        i=np.floor((X[:,:2]+o)/CS).astype(int).clip(0,n-1); dep=top[i[:,0],i[:,1]]-X[:,2]; oc=np.clip(1-dep/.016,0,1); P.append(X);TT.append(T+b);b+=len(X);UU.append(U);NN.append(nn);CC.append(np.c_[np.full(len(X),r),np.full(len(X),t/2),oc,np.ones(len(X))])
    P=np.concatenate(P);TT=np.concatenate(TT); q=hm[own]; print("heap",v,"chips",len(L),"triangles",len(TT),"cover inside 9 cm",round(float(own[np.hypot(*(np.indices((n,n))*CS-o+CS/2))<.09].mean()),2),"height mm",np.percentile(q*1000,[10,50,90,99]).round(1).tolist(),flush=True); return P,TT,np.concatenate(UU),np.concatenate(NN),np.concatenate(CC),np.where(own,hm,np.nan)
if __name__=="__main__":
    t0=time.time(); ex=ProcessPoolExecutor(6); jobs=[ex.submit(heap,v) for v in range(NV)]; rng=np.random.default_rng(9); L=json.load(open(E+"LITTER.json")); names=[m["name"] for m in L["meshes"]]; CH=[f"LITTER_chip_{a}" for a in "abcd"]; LF=[n for n in names if n.startswith(("TREES_fallen","LITTER_ms_leaf")) and os.path.exists(E+n+".inst")]; B=H+"/mulch_before.npz"
    rd=lambda n:np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4)
    if not os.path.exists(B): np.savez(B,**{n:rd(n) for n in CH+LF},**{n+"_cust":np.fromfile(E+n+".cust",np.float32) for n in CH}); print("state before kept in",B)
    Z=np.load(B); assert all(n in Z.files for n in CH+LF),"other leaves than in mulch_before.npz"
    # ground of the beds
    J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","rb"); G=[]
    for n in("PLANTS_bed_main","PLANTS_bed_house"):
        m=next(m for m in J["meshes"] if m["name"]==n); f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3).astype(float); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); P=(P+np.array(m.get("at",[0,0,0])))*S0; a=P[T]; nz=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]); nz/=np.linalg.norm(nz,axis=1,keepdims=True)+1e-20; up=abs(nz[:,2])>.3; G.append(np.concatenate([P[np.unique(T[up])],a[up].mean(1)]))
    G=np.concatenate(G); gt=cKDTree(G[:,:2]); C=np.concatenate([Z[n][:,3,:3]*S0 if abs(Z[n][0,3,:3]).max()>1e-3 else Z[n][:,:3,3]*S0 for n in CH]); ct=cKDTree(C[:,:2])
    # places: thrown at random, not closer than 10.8 cm, only where the film has chips on all sides, a hand from the fences
    ed=lambda p:np.minimum(np.minimum(abs(p[:,0]+8.05),abs(p[:,0]-8.05)),abs(p[:,1]-17.05)); c=C[rng.permutation(len(C)),:2]+rng.normal(0,.03,(len(C),2)); near=np.array([len(x) for x in ct.query_ball_point(c,.09)]); quad=np.array([len({(int(C[i,0]>p[0]),int(C[i,1]>p[1])) for i in x}) for p,x in zip(c,ct.query_ball_point(c,.10))]); dg=gt.query(c)[0]; c=c[(near>=7)&(quad==4)&(ed(c)>.085)&(dg<.12)]; take=[]; grid={}
    for p in c:
        k=(int(p[0]//.108),int(p[1]//.108)); 
        if all(np.hypot(*(p-q))>.108 for a in(-1,0,1) for b in(-1,0,1) for q in grid.get((k[0]+a,k[1]+b),())): grid.setdefault(k,[]).append(p); take.append(p)
    c=np.array(take); n=len(c); z=np.zeros(n); nor=np.zeros((n,3)); res=np.zeros(n)
    for i,x in enumerate(gt.query_ball_point(c,.14)):
        x=x if len(x)>=4 else gt.query(c[i],6)[1]; q=G[x]; A=np.c_[q[:,:2]-c[i],np.ones(len(q))]; g=np.linalg.lstsq(A,q[:,2],rcond=None)[0]; g[:2]*=min(1,.6/max(np.hypot(*g[:2]),1e-6)); z[i]=g[2]; nor[i]=[-g[0],-g[1],1]; res[i]=np.std(q[:,2]-A@g)
    nor/=np.linalg.norm(nor,axis=1,keepdims=True); print("heaps placed",n,"per m2",round(n/44.6,1),"ground off the plane mm, half and worst tenth",(np.percentile(res,[50,90])*1000).round(1))
    y=rng.uniform(0,6.283,n); s=rng.uniform(.88,1.12,n); X=np.stack([np.cos(y),np.sin(y),0*y],1); X-=nor*(X*nor).sum(1)[:,None]; X/=np.linalg.norm(X,axis=1,keepdims=True); Y=np.cross(nor,X); R=np.stack([X,Y,nor],2); M=np.zeros((n,4,4)); M[:,:3,:3]=R*s[:,None,None]; M[:,:3,3]=np.c_[c,z-rng.uniform(.001,.005,n)]; M[:,3,3]=1; kind=rng.permutation(np.arange(n)%NV)
    H_=[j.result() for j in jobs]; f=open(E+"LITTER.bin","r+b"); L["meshes"]=[m for m in L["meshes"] if not m["name"].startswith("LITTER_mulch_")]; F=np.diag([1.,-1,1,1]); lo=np.array([-8.6,-.5]); D=.004; tm=np.full((3500,4600),-9.,np.float32)
    for v in range(NV):
        P,T,U,N,col,hm=H_[v]; u=U.copy(); a=P[T]; w=np.einsum("ij,ij->i",np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),N.mean(1)); 
        if np.median(w)<0: T=T[:,::-1]; N=N[:,::-1]; u=u[:,::-1]
        q=dict(name=f"LITTER_mulch_{v}",slots=[["mulch","bark"]],cscale=1,opt=dict(col=0),nocol=True); wr(f,q,P,T,N,u,col[T],np.zeros(len(T),np.int32)); at=np.array(q.pop("at")); Q=M[kind==v]; x=F@Q@F; x[:,:3,3]*=100; x[:,:3,3]+=np.einsum("nij,j->ni",x[:,:3,:3],at); x.astype(np.float32).tofile(E+q["name"]+".inst"); q["inst"]=len(x); L["meshes"].append(q)
        i=np.argwhere(np.isfinite(hm)); p=np.c_[i*CS-hm.shape[0]*CS/2+CS/2,hm[i[:,0],i[:,1]]]
        for r in Q: k=((r[:3,:3]@p.T).T+r[:3,3]); g=((k[:,:2]-lo)/D).astype(int); np.maximum.at(tm,(g[:,0],g[:,1]),k[:,2])
    np.savez_compressed(H+"/mulch_top.npz",top=tm,lo=lo,step=D)
    cov=tm>-8; at=lambda p:tuple(((p[:,:2]-lo)/D).astype(int).T); bed=np.zeros_like(cov); g=at(C); bed[g]=1; bed=distance_transform_edt(~bed)<9; print("covered share of the beds",round(float(cov[bed].mean()),3))
    left=0; drop=[]
    for n_ in CH:
        X=Z[n_].copy(); p=X[:,:3,3]*S0; k=tm[at(p)]; keep=~(k>p[:,2]+.002)&(p[:,0]>-8.03)&(p[:,1]<17.02)
        # none in the air: every chip comes down until its lowest tenth touches ground or mulch
        m=next(m for m in L["meshes"] if m["name"]==n_); f.seek(m["off"]); V=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)[::23].astype(float); W=np.einsum("nij,kj->nki",X[:,:3,:3].astype(float),V)+X[:,None,:3,3]; W=W*S0; g=W.reshape(-1,3); gd,gi=gt.query(g[:,:2],3); wt=1/(gd+.004); under=(G[gi,2]*wt).sum(1)/wt.sum(1); mt=tm[at(g)]; gap=(g[:,2]-np.maximum(under,mt)).reshape(len(X),-1); gap=np.percentile(gap,8,axis=1); fall=np.where((gap>.0005)&(gap<.12),gap+.0005,0); X[:,2,3]-=fall*100; drop.append(fall[keep]); X[keep].tofile(E+n_+".inst"); Z[n_+"_cust"].reshape(-1,2)[keep].tofile(E+n_+".cust"); next(m for m in L["meshes"] if m["name"]==n_)["inst"]=int(keep.sum()); left+=keep.sum()
    up=[]
    for n_ in LF:
        X=Z[n_].copy(); p=X[:,:3,3]*S0; g=at(p.clip([-8.5,-.4,-9],[5.2,17.7,9])); ins=(p[:,0]>-8.5)&(p[:,0]<5.2)&(p[:,1]>-.4)&(p[:,1]<17.7)
        for i in np.nonzero(ins)[0]:
            w=tm[g[0][i]-6:g[0][i]+7,g[1][i]-6:g[1][i]+7]; w=w[w>-8]
            if len(w)<60: continue
            t=np.percentile(w,85)-.001; d=t-p[i,2]
            if 0<d<.09: X[i,2,3]+=d*100; up.append(d)
        X.tofile(E+n_+".inst")
    json.dump(L,open(E+"LITTER.json.new","w")); f.close(); os.replace(E+"LITTER.json.new",E+"LITTER.json"); drop=np.concatenate(drop); print("chips let down",int((drop>0).sum()),"by mm",(np.percentile(drop[drop>0],[50,90,100])*1000).round(1)); print("single chips left",left,"of",len(C),"; leaves and twigs lifted",len(up),"by mm",(np.percentile(up,[10,50,90])*1000).round(1),"; placed triangles M",round(sum(len(H_[v][1])*(kind==v).sum() for v in range(NV))/1e6,1),"; s",round(time.time()-t0))
