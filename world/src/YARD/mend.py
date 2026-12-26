"""mend.py: faults of WORLD's list that sit in the shape itself. New triangles go to the end of the .bin (flag "mend" in YARD.json and PLANTS.json)
26 bird bath: the bowl had a hole of 8 mm radius at its lowest point -> closed.  27 towel: front and back layer crossed -> at least 1.4 cm apart everywhere.
29 strap leaves (blue pot and two in the beds): began in a ring on top of the soil -> all come out of one crown, 2 cm deep.  30 grill cover: two folds ran through each other -> one new skin around the same volume, colours of the old one"""
import sys,os,json,numpy as np,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP,bywrite as W; from scipy.spatial import cKDTree; from scipy.ndimage import binary_fill_holes,gaussian_filter,binary_closing,label; from scipy.interpolate import LinearNDInterpolator,NearestNDInterpolator; from PIL import Image; import scipy.sparse as sp
Image.MAX_IMAGE_PIXELS=None; E=FP.E; F=np.array([.01,-.01,.01]); t0=time.time(); nrm=lambda v:v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-12); ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
def rd(f,m): P,T,N,U,C=FP.read(f,m); return (P*F).astype(float),T,N*np.array([1,-1,1],np.float32),U,C,np.fromfile(f,np.int32,m["nt"])
def wr(f,m,P,T,N,U,C,S):
    """corner arrays, written at the end; film metres"""
    f.seek(0,2); m["off"]=f.tell(); m["nv"],m["nt"]=len(P),len(T); lo,hi=P.min(0),P.max(0); at=(lo+hi)/2; m["at"]=(at/F).tolist(); m["size"]=(hi-lo).tolist(); w=lambda a,t=np.float32:f.write(np.ascontiguousarray(a,dtype=t).tobytes()); w((P-at)/F); w(T,np.int32); w(N*[1,-1,1]); w(U); w(C); w(S,np.int32)
def nets(V,h,o):
    """surface of V>.5 (naive surface nets): points, quads"""
    B=V>.5; X=np.array(V.shape)-1; c=np.zeros(tuple(X),np.int8)
    for i in (0,1):
        for j in (0,1):
            for k in (0,1): c+=B[i:X[0]+i,j:X[1]+j,k:X[2]+k]
    a=np.nonzero((c>0)&(c<8)); n=len(a[0]); I=np.full(tuple(X),-1,np.int32); I[a]=np.arange(n); s=np.zeros((n,3)); w=np.zeros(n)
    for p in range(3):
        for u in (0,1):
            for v in (0,1):
                d0=[0,0,0]; q=[e for e in range(3) if e!=p]; d0[q[0]],d0[q[1]]=u,v; d1=list(d0); d1[p]=1; v0=V[a[0]+d0[0],a[1]+d0[1],a[2]+d0[2]]; v1=V[a[0]+d1[0],a[1]+d1[1],a[2]+d1[2]]; k=(v0>.5)!=(v1>.5); t=np.where(k,(.5-v0)/np.where(k,v1-v0,1),0); r=np.tile(np.array(d0,float),(n,1)); r[:,p]=t; s[k]+=r[k]; w+=k
    P=(np.stack(a,1)+s/w[:,None])*h+o; Q=[]
    for p in range(3):
        q=[(p+1)%3,(p+2)%3]; sl=lambda d:tuple(slice(d if e==p else 0,(X[e]+d) if e==p else X[e]) for e in range(3)); A,Bb=B[sl(0)],B[sl(1)]; z=np.nonzero(A!=Bb); g=np.stack(z,1); g=g[(g[:,q[0]]>0)&(g[:,q[1]]>0)]; f=A[g[:,0],g[:,1],g[:,2]]; e0,e1=np.eye(3,dtype=int)[q[0]],np.eye(3,dtype=int)[q[1]]; idx=[I[tuple((g-x).T)] for x in (e0*0,e0,e0+e1,e1)]; r=np.stack(idx,1); r[~f]=r[~f][:,::-1]; Q.append(r)
    return P,np.concatenate(Q)
JY=json.load(open(E+"YARD.json")); R={m["name"]:m for m in JY["meshes"]}
if not JY.get("mend"):
    f=open(E+"YARD.bin","r+b")
    # 26 bird bath
    m=R["YARD_birdbath"]; P,T,N,U,C,S=rd(f,m); c=np.array([2.276,10.583]); e=np.concatenate([np.stack([T[:,i],T[:,(i+1)%3]],1) for i in range(3)]); w=np.concatenate([np.stack([np.arange(len(T)),np.full(len(T),i)],1) for i in range(3)]); k=np.unique(np.round(P/1e-5).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); q=np.sort(k[e],1); _,i,n=np.unique(q,axis=0,return_index=True,return_counts=True); b=i[n==1]; b=b[(np.hypot(*(P[e[b,0],:2]-c).T)<.02)&(P[e[b,0],2]>.25)]; rim=e[b]; ctr=np.array([*P[rim.ravel(),:2].mean(0),P[rim.ravel(),2].min()-.0004]); nv=len(P); uv=np.stack([U[w[b,0],w[b,1]],U[w[b,0],(w[b,1]+1)%3]],1); T2=np.stack([rim[:,1],rim[:,0],np.full(len(b),nv)],1); U2=np.stack([uv[:,1],uv[:,0],np.broadcast_to(uv.mean((0,1)),(len(b),2))],1)
    wr(f,m,np.r_[P,ctr[None]],np.r_[T,T2],np.r_[N,np.broadcast_to(np.array([0,0,1],np.float32),(len(b),3,3))],np.r_[U,U2],np.r_[C,np.ones((len(b),3,4),np.float32)],np.r_[S,np.zeros(len(b),np.int32)]); print("26 bowl closed with",len(b),"triangles, hole radius mm",round(np.hypot(*(P[rim.ravel(),:2]-c).T).mean()*1000,1))
    # 27 towel
    m=R["YARD_towel"]; P,T,N,U,C,S=rd(f,m); k,kv=np.unique(np.round(P/2e-5).astype(np.int64),axis=0,return_inverse=True); kv=kv.reshape(-1); Q=np.zeros((len(k),3)); Q[kv]=P; t=kv[T]; c=Q.mean(0); ax=np.array([-.86605518,.49994842]); d=np.array([-.49994842,-.86605518]); a,b,z=(Q[:,:2]-c[:2])@ax,(Q[:,:2]-c[:2])@d,Q[:,2].copy()
    # the line over which it hangs: per column the highest point; the two halves of the cloth are what is left when the ridge is cut
    top=np.array([z[abs(a-x)<.02].max() if (abs(a-x)<.02).any() else 0 for x in a]); low=(z<top-.012); g=low[t].all(1); G=sp.coo_matrix((np.ones(g.sum()*2),(np.r_[t[g][:,0],t[g][:,1]],np.r_[t[g][:,1],t[g][:,2]])),shape=(len(k),)*2); from scipy.sparse.csgraph import connected_components as cc; lb=cc(G,directed=False)[1]; u,cn=np.unique(lb[low],return_counts=True); o=u[np.argsort(-cn)][:2]; h0,h1=[low&(lb==x) for x in o]; print("27 towel halves",h0.sum(),h1.sum(),"rest",(~(h0|h1)).sum())
    if b[h0].mean()<b[h1].mean(): h0,h1=h1,h0      # h0 lies further out along d
    adj=sp.coo_matrix((np.ones(len(t)*6),(np.r_[t[:,0],t[:,1],t[:,2],t[:,1],t[:,2],t[:,0]],np.r_[t[:,1],t[:,2],t[:,0],t[:,0],t[:,1],t[:,2]])),shape=(len(k),)*2).tocsr(); adj.data[:]=1; deg=np.asarray(adj.sum(1)).ravel()
    def gap():
        r=[]
        for x,y in ((h0,h1),(h1,h0)): v=np.c_[a,z]; o_=LinearNDInterpolator(v[y],b[y])(v[x]); o_=np.where(np.isnan(o_),NearestNDInterpolator(v[y],b[y])(v[x]),o_); r.append((b[x]-o_)*(1 if y is h1 else -1))
        return r
    print("   distance of the layers cm, before: smallest %.1f, share closer than 1 cm %.2f"%(min(x.min() for x in gap())*100,np.mean(np.concatenate(gap())<.01)))
    for it in range(14):
        g0,g1=gap(); s=np.zeros(len(k)); s[h0]=np.clip(.016-g0,0,None)/2; s[h1]=-np.clip(.016-g1,0,None)/2; w_=s.copy()
        for _ in range(6): w_=.5*w_+.5*(adj@w_)/deg
        s=np.where(h0,np.maximum(w_,0),np.where(h1,np.minimum(w_,0),0)); b=b+s*1.6
    print("   after: smallest %.1f, closer than 1 cm %.2f, moved at most cm %.1f"%(min(x.min() for x in gap())*100,np.mean(np.concatenate(gap())<.01),abs(b-(Q[:,:2]-c[:2])@d).max()*100)); Q2=Q.copy(); Q2[:,:2]=c[:2]+a[:,None]*ax+b[:,None]*d; NN=W.normals(Q2,t)[t]; sg=np.sign((NN*N).sum(2,keepdims=True).mean(1,keepdims=True)); wr(f,m,Q2[kv],T,NN*np.where(sg==0,1,sg),U,C,S)
    # 30 grill cover
    m=R["YARD_grill_cover"]; P,T,N,U,C,S=rd(f,m); X=P[T]; h=.004; ar=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2; rng=np.random.default_rng(3); n=np.maximum((ar/(h*h)*6).astype(int),2); i=np.repeat(np.arange(len(T)),n); r=rng.random((len(i),2)); r=np.where((r.sum(1)>1)[:,None],1-r,r); B=np.c_[1-r.sum(1),r]; D=(X[i]*B[:,:,None]).sum(1); u=(U[i]*B[:,:,None]).sum(1); im=np.asarray(Image.open(E+"tex/YARD_5_base.png").convert("RGB")); s_=im.shape[0]; col=(im[np.clip((u[:,1]*s_).astype(int),0,s_-1),np.clip((u[:,0]*s_).astype(int),0,s_-1)]/255.)**2.2
    o=P.min(0)-h*9; nn=np.ceil((P.max(0)-P.min(0))/h).astype(int)+19; V=np.zeros(tuple(nn),bool); V[tuple(((D-o)/h).astype(int).T)]=1; ball=np.hypot(*np.mgrid[-3:4,-3:4])<3.3
    for z_ in range(nn[2]): V[:,:,z_]=binary_fill_holes(binary_closing(V[:,:,z_],ball))
    for x_ in range(nn[0]): V[x_]=binary_closing(V[x_],ball) if V[x_].any() else V[x_]
    lb,n_=label(V); 
    if n_>1: V=lb==np.argmax(np.bincount(lb.ravel())[1:])+1
    PP,QQ=nets(gaussian_filter(V.astype(np.float32),1.15),h,o+h*.5); t=np.concatenate([QQ[:,[0,1,2]],QQ[:,[0,2,3]]])
    A_=sp.coo_matrix((np.ones(len(QQ)*4),(np.r_[QQ[:,0],QQ[:,1],QQ[:,2],QQ[:,3]],np.r_[QQ[:,1],QQ[:,2],QQ[:,3],QQ[:,0]])),shape=(len(PP),)*2).tocsr(); A_=((A_+A_.T)>0).astype(float); dg=np.asarray(A_.sum(1)).ravel()[:,None]
    for l_ in (.5,-.52)*4: PP=PP+l_*(A_@PP/dg-PP)
    d_,j=cKDTree(D[::3]).query(PP,k=6,workers=4); c3=col[::3][j].mean(1); NN=W.normals(PP,t); out=((PP-PP.mean(0))*NN).sum(1).mean(); 
    if out<0: t=t[:,::-1]; NN=-NN
    m["slots"]=[["vc","YARD"]]; wr(f,m,PP,t,NN[t],np.zeros((len(t),3,2),np.float32),np.c_[c3,np.full(len(c3),.8)][t],np.zeros(len(t),np.int32)); print("30 cover",len(T),"->",len(t),"triangles, off the old skin mm median %.1f p99 %.1f"%(np.median(d_[:,0])*1000,np.percentile(d_[:,0],99)*1000),"mean colour",c3.mean(0).round(3))
    f.close(); JY["mend"]=1; json.dump(JY,open(E+"YARD.json","w"))
JP=json.load(open(E+"PLANTS.json"))
if not JP.get("mend"):
    f=open(E+"PLANTS.bin","r+b"); soil=0.
    for m in JP["meshes"]:
        if not m["name"].startswith("PLANTS_strap"): continue
        P,T,N,U,C,S=rd(f,m); l=FP.pieces(P*100,T); big=[]; 
        for q in range(l.max()+1):
            v=np.unique(T[l==q]); V=P[v]
            if np.linalg.norm(np.ptp(V,axis=0))<.17: continue
            big.append((v,V))
        c=np.median([V[np.argsort(V[:,2])[:4],:2].mean(0) for _,V in big],axis=0); z0=np.median([V[:,2].min() for _,V in big]); r=[]; r2=[]
        for v,V in big:
            e=np.linalg.eigh(np.cov((V-V.mean(0)).T))[1][:,2]; s=(V-V.mean(0))@e; a0,a1=V[s<s.min()+.02].mean(0),V[s>s.max()-.02].mean(0); b=a0 if np.hypot(*(a0[:2]-c))<np.hypot(*(a1[:2]-c)) else a1; L=np.linalg.norm(V-b,axis=1); t=L/L.max(); g=np.r_[c+(b[:2]-c)*.16,min(b[2],z0)-.02]; k=(1-ss(0,.42,t))[:,None]; P[v]=V+(g-b)*k; w_=(1-.35*k); q=b+(g-b); mid=P[v]; P[v]=mid+(b*0); r.append(np.hypot(*(b[:2]-c))); r2.append(np.hypot(*(g[:2]-c)))
        at=np.array(m["at"]); f.seek(m["off"]); f.write((P/F-at).astype(np.float32).tobytes()); print("29",m["name"],"leaves",len(big),"start from the middle cm",np.round(np.mean(r)*100,1),"->",np.round(np.mean(r2)*100,1),"base z",round(z0,3))
    f.close(); JP["mend"]=1; json.dump(JP,open(E+"PLANTS.json","w"))
print("s",round(time.time()-t0))
