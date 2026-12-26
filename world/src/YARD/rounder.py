"""rounder.py: the shrub leaves still showed the film's six corner points (leaves.py drew its curve through them). Here the outline of every leaf is calmed (Taubin: corners go, length and width stay), tip and foot stay pointed, then the toothed kinds (viburnum, hydrangea, rose) get the outline split once more with fine teeth. After leaves.py ... rose.py. Flag "rounder" in PLANTS.json.   python rounder.py [test] A mesh with "raw" (made new by rose.py later) is done alone."""
import sys,os,json,time,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E=FP.E; J=json.load(open(E+"PLANTS.json")); DONE=J.get("rounder"); assert not DONE or any(m.get("raw") for m in J["meshes"]),"already done"; TEST="test" in sys.argv; f=open(E+"PLANTS.bin","rb" if TEST else "r+b"); KIND=("purp","vibu","lilac","laur","hydr","rose","dead","budd"); TEETH=dict(budd=.03,vibu=.055,hydr=.075,rose=.085,purp=.02); t0=time.time(); st=[0]*5; dump=[]
nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
for m in J["meshes"]:
    if DONE and not m.get("raw"): continue
    ids=[(i,s[1].split("_")[-1]) for i,s in enumerate(m["slots"]) if s[0]=="leaf" and s[1].split("_")[-1] in KIND]
    if not ids: continue
    nv,nt=m["nv"],m["nt"]; nuv=m.get("nuv",1); f.seek(m["off"]); g=lambda n,t=np.float32:np.fromfile(f,t,n); P=g(nv*3).reshape(-1,3); T=g(nt*3,np.int32).reshape(-1,3); N=g(nt*9).reshape(-1,3,3); U=[g(nt*6).reshape(-1,3,2) for _ in range(nuv)]; C=g(nt*12).reshape(-1,3,4); S=g(nt,np.int32); P0=P.copy(); newT=[];newI=[]; addP=[]; base=nv; rows=[]; teethof=np.zeros(nt); isl=np.zeros(nt,bool)
    for i,k in ids: isl|=S==i; teethof[S==i]=TEETH.get(k,0)
    P00,T00,S00=P0,T,S
    def border(P,T,S):
        """leaf triangles q, their corners, the directed outline edges"""
        q=np.nonzero(np.isin(S,[i for i,_ in ids]))[0]; t=T[q]; a=t[:,[0,1,2]].ravel(); b=t[:,[1,2,0]].ravel(); n=len(P); key=np.minimum(a,b).astype(np.int64)*n+np.maximum(a,b); u,inv,cnt=np.unique(key,return_inverse=True,return_counts=True); return q,t,a,b,cnt[inv]==1
    def split(P,T,N,U,C,S,q,fi,ed,M,w):
        """edge ed of leaf triangle fi (one per triangle) gets the point M at share w"""
        n=len(fi); r=np.stack([ed,(ed+1)%3,(ed+2)%3],1); tt=T[q[fi]][np.arange(n)[:,None],r]; ni=len(P)+np.arange(n); keep=np.ones(len(T),bool); keep[q[fi]]=0
        def cut(Q): z=Q[q[fi]][np.arange(n)[:,None],r]; mid=z[:,0]*(1-w)+z[:,1]*w; return np.concatenate([np.stack([z[:,0],mid,z[:,2]],1),np.stack([mid,z[:,1],z[:,2]],1)])
        return np.concatenate([P,M.astype(np.float32)]),np.concatenate([T[keep],np.stack([tt[:,0],ni,tt[:,2]],1),np.stack([ni,tt[:,1],tt[:,2]],1)]).astype(np.int32),np.concatenate([N[keep],nrm(cut(N))]).astype(np.float32),[np.concatenate([x[keep],cut(x)]).astype(np.float32) for x in U],np.concatenate([C[keep],cut(C)]).astype(np.float32),np.concatenate([S[keep],S[q[fi]],S[q[fi]]]).astype(np.int32)
    for _ in range(9):      # leaves with insect holes were never refined: long outline edges in two until about 26 to a leaf
        q,t,a,b,bd=border(P,T,S); lab=cc(sp.coo_matrix((np.ones(2*len(t)),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(len(P),len(P))))[1]; L=np.where(bd,np.linalg.norm(P[a]-P[b],axis=1),0.); per=np.bincount(lab[a],L,minlength=lab.max()+1); long=np.where(L>per[lab[a]]/19,L,0).reshape(-1,3); fi=np.nonzero(long.max(1)>0)[0]
        if not len(fi): break
        ed=long[fi].argmax(1); va,vb=t[fi,ed],t[fi,(ed+1)%3]; P,T,N,U,C,S=split(P,T,N,U,C,S,q,fi,ed,(P[va]+P[vb])/2,.5); st[2]+=len(fi)
    P0=P.copy(); nv=len(P); q,t,a,b,bd=border(P,T,S); A,B=a[bd],b[bd]
    deg=np.bincount(np.r_[A,B],minlength=nv); nx=np.full(nv,-1); pv=np.full(nv,-1); nx[A]=B; pv[B]=A; v=np.nonzero((nx>=0)&(pv>=0)&(deg==2))[0]; ca=(nrm(P[nx[v]]-P[v])*nrm(P[pv[v]]-P[v])).sum(1); mv=v[ca<.30]      # sharper than ~73 degrees = tip or foot, stays
    X=P.astype(float); L0=np.linalg.norm(X[nx[mv]]-X[mv],axis=1)
    for it in range(15):
        for lam in(.5,-.53): D=(X[nx[mv]]+X[pv[mv]])/2-X[mv]; X[mv]+=lam*D
    d=np.linalg.norm(X-P0,axis=1)[mv]; lim=np.minimum(1,.6*L0/np.maximum(d,1e-9)); X[mv]=P0[mv]+(X[mv]-P0[mv])*lim[:,None]; P=X.astype(np.float32); turn=lambda Y:np.degrees(np.arccos(np.clip((nrm(Y[nx[mv]]-Y[mv])*nrm(Y[mv]-Y[pv[mv]])).sum(1),-1,1))); t1,t2=turn(P0.astype(float)),turn(X); f0=np.cross(P0[t[:,1]]-P0[t[:,0]],P0[t[:,2]]-P0[t[:,0]]); f1=np.cross(P[t[:,1]]-P[t[:,0]],P[t[:,2]]-P[t[:,0]]); fl=((f0*f1).sum(1)<0).mean()
    # teeth: every outline edge of a toothed leaf gets a middle point that stands out a little
    tq=np.zeros(max(i for i,_ in ids)+1); 
    for i,k in ids: tq[i]=TEETH.get(k,0)
    te=np.where(bd,tq[S[q]].repeat(3),0).reshape(-1,3); fi=np.nonzero((te>0).sum(1)==1)[0]; P2,T2,N2,U2,C2,S2=P,T,N,U,C,S
    if len(fi): ed=te[fi].argmax(1); amp=te[fi,ed]; va,vb,vo=t[fi,ed],t[fi,(ed+1)%3],t[fi,(ed+2)%3]; e=X[vb]-X[va]; le=np.linalg.norm(e,axis=1,keepdims=True); out=-(X[vo]-X[va]); out-=e*(out*e).sum(1,keepdims=True)/np.maximum(le**2,1e-12); M=X[va]*.38+X[vb]*.62+nrm(out)*le*amp[:,None]*(.7+.6*((fi*7919)%101/101.)[:,None]); P2,T2,N2,U2,C2,S2=split(P,T,N,U,C,S,q,fi,ed,M,.62)
    ar=lambda P,T:np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1).sum()/2; l=np.isin(S00,[i for i,_ in ids]); l2=np.isin(S2,[i for i,_ in ids]); st[0]+=nt; st[1]+=len(T2); print(m["name"][:20],"turn deg 90 %",np.percentile(t1,90).round(0),"->",np.percentile(t2,90).round(0),"leaf area",round(float(ar(P2,T2[l2])/ar(P00,T00[l])),3),"faces turned over %",round(fl*100,2),"triangles",nt,"->",len(T2),flush=True)
    if TEST: dump.append((m["name"],P00,T00,P2,T2,S00,S2)); 
    if TEST and len(dump)>5: break
    if TEST: continue
    lo,hi=P2.min(0),P2.max(0); f.seek(0,2); m["off"]=f.tell(); m["nv"],m["nt"]=len(P2),len(T2); wr=lambda a,t=np.float32:f.write(np.ascontiguousarray(a,dtype=t).tobytes()); wr(P2); wr(T2,np.int32); wr(N2); [wr(x) for x in U2]; wr(C2); wr(S2,np.int32); m["size"]=((hi-lo)/100).tolist(); m.pop("raw",None)
f.close(); print("triangles",st[0],"->",st[1],"long edges split",st[2],"s",round(time.time()-t0))
if TEST: np.save(os.environ["TEMP"]+"/round.npy",np.array(dump,dtype=object),allow_pickle=True)
else: J["rounder"]=1; t=E+"PLANTS.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"PLANTS.json")
