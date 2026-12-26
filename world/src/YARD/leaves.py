"""leaves.py [test]: rounder leaves for the shrubs, tomatoes, roses. The film never came close: its shrub leaves are ~10 flat triangles with a cornered outline. Run after every bake.sh PLANTS (python world/src/YARD/leaves.py).
Each small leaf: every triangle into four, the outline as a smooth curve through the film's own points (tip and foot stay pointed), then the outline once more with fine teeth. Colours and picture coordinates are the film's, in between."""
import json, numpy as np, os, sys, time
import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; TEST="test" in sys.argv; t0=time.time()
TEETH=dict(vibu=.10,hydr=.13,rose=.12,lilac=.02,laur=.03,purp=.03,gera=.12,tom=.28)      # share of the edge length; hosta stays smooth
SLOT=("purp","vibu","lilac","laur","hydr","rose","gera")
J=json.load(open(E+"PLANTS.json")); assert not J.get("rounded"),"already done: bake PLANTS first"
f=open(E+"PLANTS.bin","rb"); g=open(E+"PLANTS.new","wb"); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-9)
def edges(T):
    a=T[:,[0,1,2]].ravel(); b=T[:,[1,2,0]].ravel(); lo,hi=np.minimum(a,b),np.maximum(a,b); key=lo.astype(np.int64)*(T.max()+1)+hi; u,first,inv,cnt=np.unique(key,return_index=True,return_inverse=True,return_counts=True); return a,b,first,inv.reshape(-1),cnt
def fnormal(P,T): return np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
def vnormal(P,T): n=fnormal(P,T); N=np.zeros_like(P); [np.add.at(N,T[:,k],n) for k in range(3)]; return nrm(N)
def outline(P,T,teeth,sharp):
    """positions of the edge middles; on the outline a curve through the points (4 point rule), inside bent by the normals"""
    a,b,first,inv,cnt=edges(T); A,B=a[first],b[first]; bd=cnt==1; N=vnormal(P,T); M=(P[A]+P[B])/2; k=~bd
    pa=M-((M-P[A])*N[A]).sum(1)[:,None]*N[A]; pb=M-((M-P[B])*N[B]).sum(1)[:,None]*N[B]; M[k]=(M*.35+(pa+pb)/2*.65)[k]
    nx=np.full(len(P),-1); pv=np.full(len(P),-1); nx[A[bd]]=B[bd]; pv[B[bd]]=A[bd]; i=np.nonzero(bd)[0]; va,vb=A[i],B[i]; p,n=pv[va],nx[vb]
    pp=np.where(((p>=0)&~sharp[va])[:,None],P[p],2*P[va]-P[vb]); pn=np.where(((n>=0)&~sharp[vb])[:,None],P[n],2*P[vb]-P[va]); M[i]=(P[va]+P[vb])*.5625-(pp+pn)*.0625
    if teeth is not None:      # the middles go out, the old points a little in: teeth
        o=nrm(np.cross(P[vb]-P[va],N[va]+N[vb])); c=P[va]-0; L=np.linalg.norm(P[vb]-P[va],axis=1)[:,None]; t=np.zeros(len(P)); s=teeth[va][:,None]; mid=np.zeros((len(P),3)); np.add.at(mid,T.ravel(),np.repeat(P[T].mean(1),3,0)); w=np.bincount(T.ravel(),minlength=len(P))[:,None]; o*=np.sign((o*(M[i]-(mid/np.maximum(w,1))[va])).sum(1))[:,None]
        M[i]+=o*L*s*(.6+.8*((i*7919)%101/101.)[:,None])
    return M,A,B,inv.reshape(-1,3),bd
def smooth(P,T,U,C,teeth):
    """P points, T triangles, U and C per triangle corner -> the same, finer"""
    a,b,first,inv,cnt=edges(T); bd=cnt==1; nx=np.full(len(P),-1); pv=np.full(len(P),-1); A,B=a[first][bd],b[first][bd]; nx[A]=B; pv[B]=A; v=np.nonzero((nx>=0)&(pv>=0))[0]; ca=(nrm(P[nx[v]]-P[v])*nrm(P[pv[v]]-P[v])).sum(1); sharp=np.zeros(len(P),bool); sharp[v]=ca>-.10      # corner under ~96 degrees = tip or foot
    M,A,B,E3,bd=outline(P,T,None,sharp); n=len(P); m=n+E3; P1=np.concatenate([P,M]); mid=lambda X:(X+np.roll(X,-1,1))/2
    T1=np.stack([np.stack([T[:,0],m[:,0],m[:,2]],1),np.stack([m[:,0],T[:,1],m[:,1]],1),np.stack([m[:,2],m[:,1],T[:,2]],1),m],1).reshape(-1,3)
    def split(X): q=mid(X); return np.stack([np.stack([X[:,0],q[:,0],q[:,2]],1),np.stack([q[:,0],X[:,1],q[:,1]],1),np.stack([q[:,2],q[:,1],X[:,2]],1),q],1).reshape(-1,3,X.shape[-1])
    U1,C1=split(U),split(C); te=np.concatenate([teeth,teeth[A]]); sh=np.concatenate([sharp,np.zeros(len(M),bool)]); par=np.repeat(np.arange(len(T)),4)
    M,A,B,E3,bd=outline(P1,T1,te,sh); keep=np.full(len(M),-1); keep[bd]=len(P1)+np.arange(bd.sum()); P2=np.concatenate([P1,M[bd]]); m=keep[E3]; k=(m>=0).sum(1); out=[(T1[k==0],U1[k==0],C1[k==0],par[k==0])]
    for e in range(3):
        q=(k==1)&(m[:,e]>=0); r=np.array([e,(e+1)%3,(e+2)%3]); t,u,c,x=T1[q][:,r],U1[q][:,r],C1[q][:,r],m[q,e]; um,cm=(u[:,0]+u[:,1])/2,(c[:,0]+c[:,1])/2
        out+=[(np.stack([t[:,0],x,t[:,2]],1),np.stack([u[:,0],um,u[:,2]],1),np.stack([c[:,0],cm,c[:,2]],1),par[q]),(np.stack([x,t[:,1],t[:,2]],1),np.stack([um,u[:,1],u[:,2]],1),np.stack([cm,c[:,1],c[:,2]],1),par[q])]
        q=(k==2)&(m[:,e]<0); r=np.array([(e+1)%3,(e+2)%3,e]); t,u,c=T1[q][:,r],U1[q][:,r],C1[q][:,r]; x,y=m[q,r[0]],m[q,r[1]]; ux,uy,cx,cy=(u[:,0]+u[:,1])/2,(u[:,1]+u[:,2])/2,(c[:,0]+c[:,1])/2,(c[:,1]+c[:,2])/2      # outline edges 0-1 and 1-2
        out+=[(np.stack([x,t[:,1],y],1),np.stack([ux,u[:,1],uy],1),np.stack([cx,c[:,1],cy],1),par[q]),(np.stack([t[:,0],x,y],1),np.stack([u[:,0],ux,uy],1),np.stack([c[:,0],cx,cy],1),par[q]),(np.stack([t[:,0],y,t[:,2]],1),np.stack([u[:,0],uy,u[:,2]],1),np.stack([c[:,0],cy,c[:,2]],1),par[q])]
    q=k==3; out+=[(T1[q],U1[q],C1[q],par[q])]; return (P2,)+tuple(np.concatenate(z) for z in zip(*out))
tot=[0,0,0]; dump={}
for m in J["meshes"]:
    nv,nt,nuv=m["nv"],m["nt"],m.get("nuv",1); f.seek(m["off"]); rd=lambda n,t=np.float32:np.frombuffer(f.read(n*4),t); P=rd(nv*3).reshape(-1,3); T=rd(nt*3,np.int32).reshape(-1,3); N=rd(nt*9).reshape(-1,3,3); U=[rd(nt*6).reshape(-1,3,2) for _ in range(nuv)]; C=rd(nt*12).reshape(-1,3,4); S=rd(nt,np.int32)
    want=[i for i,s in enumerate(m["slots"]) if s[0]=="leaf" and s[1].replace("PLANTS_","") in SLOT]; m["off"]=g.tell(); k=np.zeros(nt,bool)
    if want and nt>300:
        n,l=cc(sp.coo_matrix((np.ones(nt*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(nv,nv)),directed=False); ct=np.bincount(l[T[:,0]],minlength=n)[l[T[:,0]]]; k=np.isin(S,want)&(ct>=4)&(ct<=30)
    if k.any():
        slot=np.array([s[1].replace("PLANTS_","") for s in m["slots"]]); tv=np.zeros(nv); tom="_tom" in m["name"]
        for i in want: tv[T[k&(S==i)].ravel()]=TEETH["tom"] if tom else TEETH.get(slot[i],0) if "basil" not in m["name"] else .02
        used,ix=np.unique(T[k],return_inverse=True); Tq=ix.reshape(-1,3); UU=np.concatenate(U+[C],2)
        P2,T2,X2,_,par=smooth(P[used].astype(np.float64),Tq,UU[k][:,:,:2*nuv],UU[k][:,:,2*nuv:],tv[used]); C2=_; fl=np.sign((nrm(fnormal(P[used],Tq))*N[k].mean(1)).sum(1).mean()); N2=vnormal(P2,T2)*fl
        if TEST: dump[m["name"]]=(P[used],Tq,P2,T2)
        T=np.concatenate([T[~k],T2+nv]).astype(np.int32); P=np.concatenate([P,P2.astype(np.float32)]); N=np.concatenate([N[~k],N2[T2]]); U=[np.concatenate([u[~k],X2[:,:,2*i:2*i+2]]) for i,u in enumerate(U)]; C=np.concatenate([C[~k],C2]); S=np.concatenate([S[~k],S[k][par]])
        u,i=np.unique(T,return_inverse=True); P=P[u]; T=i.reshape(-1,3); tot[0]+=k.sum(); tot[1]+=len(T2); tot[2]+=1; m["nv"],m["nt"]=len(P),len(T)
    [g.write(np.ascontiguousarray(a,dtype=t).tobytes()) for a,t in [(P,np.float32),(T,np.int32),(N,np.float32)]+[(u,np.float32) for u in U]+[(C,np.float32),(S,np.int32)]]
f.close(); g.close(); print("BY leaves: meshes",tot[2],"leaf triangles",tot[0],"->",tot[1],"MB",os.path.getsize(E+"PLANTS.new")>>20,"s",round(time.time()-t0,1))
if TEST: import pickle; pickle.dump(dump,open("C:/Backyard/checks/YARD/leaves.pkl","wb")); os.remove(E+"PLANTS.new")
else: J["rounded"]=1; json.dump(J,open(E+"PLANTS.json","w")); os.replace(E+"PLANTS.new",E+"PLANTS.bin")
