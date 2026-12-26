"""mend3.py: the two hinge straps of the shed door lay flat like shelves, 9 cm into the boards (same fault as at the gates, 51) -> turned a quarter, flat on the door boards. Flag "shedstrap" in YARD.json"""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP
E=FP.E; F=np.array([.01,-.01,.01]); J=json.load(open(E+"YARD.json"))
if not J.get("shedstrap"):
    m=[m for m in J["meshes"] if m["name"]=="YARD_shed_iron"][0]; f=open(E+"YARD.bin","r+b"); P,T,N,U,C=FP.read(f,m); P=(P*F).astype(float); N=N*np.array([1,-1,1],np.float32); l=FP.pieces(P*100,T); k=0
    for q in range(l.max()+1):
        t=l==q; v=np.unique(T[t]); V=P[v]; c=(V.min(0)+V.max(0))/2; s=np.ptp(V,axis=0)
        if s[2]>.03 or s.max()<.25: continue
        x=V-c; y=x.copy(); y[:,1],y[:,2]=x[:,2],-x[:,1]; P[v]=np.array([c[0],13.9215,c[2]])+y; M=N[t].copy(); M[...,1],M[...,2]=N[t][...,2],-N[t][...,1]; N[t]=M; k+=1; print(q,"now",P[v].min(0).round(3),P[v].max(0).round(3))
    f.seek(m["off"]); f.write((P/F-np.array(m["at"])).astype(np.float32).tobytes()); f.seek(m["nt"]*12,1); f.write((N*np.array([1,-1,1])).astype(np.float32).tobytes()); f.close(); J["shedstrap"]=k; json.dump(J,open(E+"YARD.json","w"))
# 62: the gutter hung 1 cm under the board (a slit of sky) with open ends -> 4 cm up, ends closed (last ring pulled up to the rim). Flag "gutter"
J=json.load(open(E+"YARD.json"))
if not J.get("gutter"):
    m=[m for m in J["meshes"] if m["name"]=="YARD_shed_gutter"][0]; f=open(E+"YARD.bin","r+b"); P,T,N,U,C=FP.read(f,m); P=(P*F).astype(float); l=FP.pieces(P*100,T); lv=np.zeros(len(P),int); lv[T.ravel()]=np.repeat(l,3); up=.04
    for q in range(l.max()+1):
        v=np.flatnonzero(lv==q); V=P[v]; s=np.ptp(V,0)
        if s[1]>1:      # the gutter itself
            V[:,2]+=up; y=V[:,1]; lo,hi=y.min(),y.max(); r=np.round((y-lo)/(hi-lo)*200).astype(int); u=np.unique(r); print("rings",len(u),u[:4],u[-4:]); rim=V[:,2].max()-.006
            for end,nx,d in ((u[0],u[1],1),(u[-1],u[-2],-1)):
                ye=lo if d>0 else hi; a=r==end; b=r==nx; V[b,1]=ye+d*.004; V[a,2]=np.maximum(V[a,2],rim)
            P[v]=V
        elif s[2]>.4: t=np.clip((V[:,2]-1.25)/.15,0,1); V[:,2]+=up*t; P[v]=V      # down pipe: only its top
        else: V[:,2]+=up; P[v]=V
    f.seek(m["off"]); f.write((P/F-np.array(m["at"])).astype(np.float32).tobytes()); f.close(); J["gutter"]=1; json.dump(J,open(E+"YARD.json","w")); print("gutter up")
# roots of the maple: six cones with bark stripes round the foot -> 4.5 cm into the soil. Flag "rootsink"
J=json.load(open(E+"TREES.json"))
if not J.get("rootsink"):
    m=[m for m in J["meshes"] if m["name"]=="TREES_maple_wood"][0]; f=open(E+"TREES.bin","r+b"); nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); P=np.fromfile(f,np.float32,nv*3).reshape(-1,3); T=np.fromfile(f,np.int32,nt*3).reshape(-1,3); l=FP.pieces(P.astype(float),T); k=0
    for q in range(l.max()+1):
        v=np.unique(T[l==q]); V=P[v]
        if (V[:,2]+m["at"][2]).max()<0 and len(v)>200: P[v,2]-=4.5; k+=1
    f.seek(m["off"]); f.write(P.astype(np.float32).tobytes()); f.close(); J["rootsink"]=k; json.dump(J,open(E+"TREES.json","w")); print("roots",k)
# grill cover: ripples of the voxel grid smoothed away (Taubin, keeps folds and size); gas bottle stood 7 cm in the cover -> 8 cm to the left, hose end with it. Flag "cover2"
J=json.load(open(E+"YARD.json"))
if not J.get("cover2"):
    import scipy.sparse as sp; f=open(E+"YARD.bin","r+b"); g=lambda n:[m for m in J["meshes"] if m["name"]==n][0]
    m=g("YARD_grill_cover"); P,T,N,U,C=FP.read(f,m); P=P.astype(float); nv=len(P); key=np.unique(np.round(P/.002).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); k=key.max()+1; t=key[T]; Q=np.zeros((k,3)); Q[key]=P
    i=np.r_[t[:,0],t[:,1],t[:,2],t[:,1],t[:,2],t[:,0]]; j=np.r_[t[:,1],t[:,2],t[:,0],t[:,0],t[:,1],t[:,2]]; A_=sp.coo_matrix((np.ones(len(i)),(i,j)),shape=(k,k)).tocsr(); A_.data[:]=1; D=sp.diags(1/np.maximum(np.asarray(A_.sum(1)).ravel(),1)); W=D@A_; Q0=Q.copy()
    e=np.sort(np.c_[np.r_[t[:,0],t[:,1],t[:,2]],np.r_[t[:,1],t[:,2],t[:,0]]],1); u,c=np.unique(e,axis=0,return_counts=True); rim=np.zeros(k,bool); rim[u[c==1].ravel()]=1; ln=np.linalg.norm(Q[u[:,0]]-Q[u[:,1]],axis=1).mean()
    for it in range(90):
        for lam in (.6,-.62): d=W@Q-Q; d[rim]*=.0; Q+=lam*d
    n=np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]]); V=np.stack([np.bincount(t.ravel(),np.repeat(n[:,x],3),k) for x in range(3)],1); V/=np.linalg.norm(V,axis=1,keepdims=True)+1e-12
    for it in range(4): V=V+W@V; V/=np.linalg.norm(V,axis=1,keepdims=True)+1e-12
    N2=V[t]; s=np.sign((N2*N).sum()); N2*=s; print("cover: edge cm %.2f"%ln,"moved cm mean %.2f max %.2f"%(np.linalg.norm(Q-Q0,axis=1).mean(),np.linalg.norm(Q-Q0,axis=1).max()),"rim points",rim.sum(),"normal turned deg mean %.1f"%np.degrees(np.arccos(np.clip((N2*N).sum(2),-1,1))).mean())
    f.seek(m["off"]); f.write((Q[key]-m["at"]).astype(np.float32).tobytes()); f.seek(m["nt"]*12,1); f.write(N2.astype(np.float32).tobytes())
    G=Q[key]; dx=-8.0; m=g("YARD_gas_bottle"); P,T,N,U,C=FP.read(f,m); c=P.mean(0); f.seek(m["off"]); f.write((P+[dx,0,0]-m["at"]).astype(np.float32).tobytes())
    m=g("YARD_gas_hose"); P,T,N,U,C=FP.read(f,m); d=np.linalg.norm(P-[c[0],c[1],P[np.abs(P[:,:2]-c[:2]).sum(1).argmin(),2]],axis=1); w=np.clip(1.3-d/45,0,1); f.seek(m["off"]); f.write((P+w[:,None]*[dx,0,0]-m["at"]).astype(np.float32).tobytes()); print("hose x",P[:,0].min().round(1),P[:,0].max().round(1),"moved",(w>0).sum(),"of",len(P)); f.close(); J["cover2"]=1; json.dump(J,open(E+"YARD.json","w"))
# trowel in the raised bed: stood on its handle, blade in the air -> turned over, blade 10 cm in the soil. Flag "trowel" in PLANTS
J=json.load(open(E+"PLANTS.json"))
if not J.get("trowel"):
    m=[m for m in J["meshes"] if m["name"]=="PLANTS_trowel"][0]; f=open(E+"PLANTS.bin","r+b"); P,T,N,U,C=FP.read(f,m); P=P.astype(float); l=FP.pieces(P,T); a=P[np.unique(T[l==1])].mean(0)-P[np.unique(T[l==0])].mean(0); a/=np.linalg.norm(a); u=np.cross(a,[0,0,1.]); u/=np.linalg.norm(u); R=2*np.outer(u,u)-np.eye(3); c=(P.min(0)+P.max(0))/2; Q=c+(P-c)@R; f.seek(m["off"]); f.write((Q-m["at"]).astype(np.float32).tobytes()); f.seek(m["nt"]*12,1); f.write((N@R).astype(np.float32).tobytes()); f.close(); J["trowel"]=1; json.dump(J,open(E+"PLANTS.json","w")); print("trowel: blade z",Q[np.unique(T[l==1])][:,2].min().round(1),Q[np.unique(T[l==1])][:,2].max().round(1),"handle",Q[np.unique(T[l==0])][:,2].min().round(1),Q[np.unique(T[l==0])][:,2].max().round(1))
# 45: the lamp cable under the eaves went in a zigzag, a corner every 7 cm -> smooth sag from socket to socket. Flag "cable"
J=json.load(open(E+"YARD.json"))
if not J.get("cable"):
    from scipy.interpolate import PchipInterpolator as PC; m=[m for m in J["meshes"] if m["name"]=="YARD_string_cable"][0]; f=open(E+"YARD.bin","r+b"); P,T,N,U,C=FP.read(f,m); P=(P*F).astype(float); l=FP.pieces(P*100,T); big=np.bincount(l).argmax(); v=np.unique(T[l==big]); V=P[v]; so=np.array([P[np.unique(T[l==q])].mean(0)*[1,1,0]+[0,0,P[np.unique(T[l==q])][:,2].max()] for q in range(l.max()+1) if q!=big]); so=so[np.argsort(so[:,0])]
    x=V[:,0]; b=np.unique(np.round(x,2)); o=np.argsort(x); 
    # rings: points of one cross-section share a place along the cable: cluster by the mesh (edges longer than 2 cm join rings)
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc; t=T[l==big]; e=np.r_[t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]; ln=np.linalg.norm(P[e[:,0]]-P[e[:,1]],axis=1); k=ln<.012; r=cc(sp.coo_matrix((np.ones(k.sum()),(e[k,0],e[k,1])),shape=(len(P),len(P))),directed=False)[1][v]; w=np.unique(np.round(V/2e-5).astype(np.int64),axis=0,return_inverse=True)[1]
    ids=np.unique(r); c=np.array([V[r==i].mean(0) for i in ids]); print("rings",len(ids),"points a ring",np.bincount(np.searchsorted(ids,r)).min(),np.bincount(np.searchsorted(ids,r)).max(),"length",round(np.linalg.norm(np.diff(c[np.argsort(c[:,0])],axis=0),axis=1).sum(),2))
    X0=np.r_[c[:,0].min(),so[:,0],c[:,0].max()]; i0,i1=c[:,0].argmin(),c[:,0].argmax(); Y0=np.r_[c[i0,1],so[:,1],c[i1,1]]; Z0=np.r_[c[i0,2],so[:,2]-.004,c[i1,2]]; k=np.r_[True,np.diff(X0)>.02]; X0,Y0,Z0=X0[k],Y0[k],Z0[k]; xc=c[:,0]; j=np.clip(np.searchsorted(X0,xc)-1,0,len(X0)-2); u=(xc-X0[j])/(X0[j+1]-X0[j]); L=X0[j+1]-X0[j]; new=np.c_[xc,PC(X0,Y0)(xc),Z0[j]*(1-u)+Z0[j+1]*u-4*u*(1-u)*np.minimum(.055*L,.05)]
    oo=np.argsort(xc); d0=np.gradient(c[oo],axis=0); d1=np.gradient(new[oo],axis=0); un=lambda a:a/np.linalg.norm(a,axis=1,keepdims=True); d0,d1=un(d0),un(d1); W=V.copy()
    for n_,i in enumerate(oo):
        s=r==ids[i]; q=V[s]-c[i]; rad=.0032; h=np.cross(d1[n_],[0,0,1.]); h/=np.linalg.norm(h); g_=np.cross(h,d1[n_]); a0=np.cross(d0[n_],[0,0,1.]); a0/=np.linalg.norm(a0)+1e-9; b0=np.cross(a0,d0[n_]); th=np.arctan2(q@b0,q@a0); W[s]=new[i]+rad*(np.cos(th)[:,None]*h+np.sin(th)[:,None]*g_)
    P[v]=W; X=P[T]; n=np.cross(X[:,2]-X[:,0],X[:,1]-X[:,0]); f.seek(m["off"]); f.write((P/F-np.array(m["at"])).astype(np.float32).tobytes()); cen=np.zeros((len(P),3)); 
    for n_,i in enumerate(oo): s=v[r==ids[i]]; cen[s]=new[i]
    NN=P-cen; NN/=np.linalg.norm(NN,axis=1,keepdims=True)+1e-9; N2=N*np.array([1,-1,1],np.float32); sg=np.sign((N2[l==big]*0+NN[T[l==big]]*N2[l==big]).sum()) or 1; N2[l==big]=NN[T[l==big]]*sg; f.seek(m["off"]+m["nv"]*12+m["nt"]*12); f.write((N2*np.array([1,-1,1])).astype(np.float32).tobytes()); f.close(); J["cable"]=1; json.dump(J,open(E+"YARD.json","w")); print("cable z",W[:,2].min().round(3),W[:,2].max().round(3),"was",V[:,2].min().round(3),V[:,2].max().round(3))
# stepping stone 1 lay in one plane with the soil -> .9 cm up. Flag "paver"
J=json.load(open(E+"YARD.json"))
if not J.get("paver"):
    f=open(E+"YARD.bin","r+b")
    for m in J["meshes"]:
        if m["name"].startswith("YARD_pavers"):
            P,T,N,U,C=FP.read(f,m); l=FP.pieces(P.astype(float),T); print(m["name"],[(np.round(P[np.unique(T[l==q])].min(0)*F,2).tolist(),np.round(P[np.unique(T[l==q])].max(0)*F,2).tolist()) for q in range(l.max()+1)][:12])
            if m["name"]=="YARD_pavers_1": P=P.copy(); P[:,2]+=.9; f.seek(m["off"]); f.write((P-np.array(m["at"],np.float32)).astype(np.float32).tobytes())
    f.close(); J["paver"]=1; json.dump(J,open(E+"YARD.json","w"))
