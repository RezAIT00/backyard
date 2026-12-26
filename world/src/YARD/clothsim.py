"""clothsim.py: towel and T-shirt on the washing line, hung up for real: threads as distances (XPBD, small steps), pinched by the pegs of the film, pulled by gravity, pushed a little by wind, front and back of the shirt cannot pass through each other.
Writes checks/YARD/cloth_{towel,towel2}.npz (shirt() = the T-shirt of before, no longer used): X world place (film metres), T triangles, Q place in the flat pattern (m), L layer 0 front 1 back.   python clothsim.py [towel|towel2]"""
import sys,os,time,numpy as np; from scipy.spatial import Delaunay,cKDTree; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import dijkstra
O="C:/Backyard/checks/YARD/cloth_"; NR=np.array([.4995,.866,0])      # across the line, away from the house wall
def colours(C,n):
    """no two constraints of one colour share a point, so each colour is one array step"""
    used=[0]*n; col=np.empty(len(C),int)
    for k,(a,b) in enumerate(C.tolist()):
        m=used[a]|used[b]; c=0
        while m>>c&1: c+=1
        col[k]=c; used[a]|=1<<c; used[b]|=1<<c
    return [np.nonzero(col==c)[0] for c in range(col.max()+1)]
def edges(T):
    e=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); o=np.concatenate([T[:,2],T[:,0],T[:,1]]); u,i=np.unique(e,axis=0,return_inverse=True); i=i.ravel(); s=np.argsort(i,kind="stable"); j=i[s]; pair=np.nonzero(j[1:]==j[:-1])[0]; return u,np.stack([o[s[pair]],o[s[pair+1]]],1),u[j[pair]],np.stack([s[pair]%len(T),s[pair+1]%len(T)],1)
def normals(X,T,n):
    f=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); N=np.zeros((n,3)); [np.add.at(N,T[:,k],f) for k in range(3)] if n<0 else None
    for k in range(3):
        for j in range(3): N[:,j]+=np.bincount(T[:,k],f[:,j],n)
    return N/(np.linalg.norm(N,axis=1,keepdims=True)+1e-12)
def noise(p,s,rng,o=3):
    """smooth noise over the flat pattern, size s"""
    r=0
    for k in range(o):
        a=rng.uniform(0,6.283,24); w=rng.normal(0,1,(24,2)); w*=(6.283/(s/2**k)*rng.uniform(.5,1.1,24)/np.linalg.norm(w,axis=1))[:,None]; r=r+np.sin(p@w.T+a).sum(1)/np.sqrt(12)/1.7**k
    return r
def run(name,X,T,Q,L,pin,grip,sew,mass,bend,wrinkle,wind,secs=3.2,h=1/1100.,seed=1):
    """pin: point numbers held by pegs; grip: where they end up"""
    t0=time.time(); rng=np.random.default_rng(seed); n=len(X); X=X.astype(np.float32); V=np.zeros_like(X); w=np.ones(n,np.float32); w[pin]=0; E,B,BE,BT=edges(T); R=lambda e:np.linalg.norm(Q[e[:,0]]-Q[e[:,1]],axis=1)
    LE=R(E); wr=noise(Q,.10,rng,4); cre=np.exp(-(wr/.16)**2)*(.6+.4*np.sign(noise(Q,.25,rng,2))); LB=np.linalg.norm(Q[B[:,0]]-Q[B[:,1]],axis=1); tl=L[T].max(1); seam=tl[BT[:,0]]!=tl[BT[:,1]]; LB=np.where(seam,.0035,LB*(1-wrinkle*np.clip(cre[BE].mean(1),0,1))); 
    ce=[(E[c,0],E[c,1],LE[c].astype(np.float32)) for c in colours(E,n)]; cb=[(B[c,0],B[c,1],LB[c].astype(np.float32)) for c in colours(B,n)]
    # no point gets further from a peg than the cloth between them is long
    G=coo_matrix((np.r_[LE,LE],(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr(); groups=[pin[grip[1]==g] for g in np.unique(grip[1])]; tether=[(g[len(g)//2],np.maximum(dijkstra(G,indices=g).min(0)*.965+.004,np.linalg.norm(Q-Q[g[len(g)//2]],axis=1)*1.006).astype(np.float32)) for g in groups]
    XP0=X[pin].copy(); XP1=grip[0].astype(np.float32); gz=np.array([0,0,-9.81*h],np.float32); al=np.float32(bend/h**2); steps=int(secs/h); fr=np.nonzero(L==0)[0]; bk=np.nonzero(L==1)[0]; near=None; gust=noise(Q,.55,rng,2).astype(np.float32)
    for s in range(steps):
        if s%25==0:
            N=normals(X,T,n).astype(np.float32); ti=s*h; u=wind*(1+.5*np.sin(ti*3.1)+.35*np.sin(ti*7.3+1)); u=(NR*(u if ti<secs*.75 else wind))[None,:]*(1+.45*gust[:,None]); push=(((u-V)*N).sum(1,keepdims=True)*N*(1.1*h/mass)).astype(np.float32)
            if len(bk) and s%50==0:
                nf=normals(X[:],T[L[T].max(1)==0],n)  if 0 else None; K=cKDTree(X[bk]); d,j=K.query(X[fr]); k=(d<.03)&(sew[fr]>.003)&(sew[bk[j]]>.003); near=(fr[k],bk[j[k]]); gapw=np.minimum(.0024,.0004+.28*np.minimum(sew[near[0]],sew[near[1]])).astype(np.float32)
        V*=np.float32(1-1.6*h if s*h<secs*.6 else 1-14*h); V+=(gz+push)*w[:,None]; P=X+V*np.float32(h); a=min(s*h/.5,1); P[pin]=XP0*(1-a)+XP1*a
        for i,j,l in ce:
            d=P[i]-P[j]; r=np.sqrt((d*d).sum(1))+1e-9; wi,wj=w[i],w[j]; c=(r-l); c=np.where(c>0,c,c*.25)/(r*(wi+wj+1e-9)); c=np.where(wi+wj>0,c,0)[:,None]*d; P[i]-=wi[:,None]*c; P[j]+=wj[:,None]*c
        for i,j,l in cb:
            d=P[i]-P[j]; r=np.sqrt((d*d).sum(1))+1e-9; wi,wj=w[i],w[j]; c=((r-l)/(r*(wi+wj+al)))[:,None]*d; P[i]-=wi[:,None]*c; P[j]+=wj[:,None]*c
        for p,l in tether: d=P-P[p]; r=np.sqrt((d*d).sum(1))+1e-9; k=(r>l)&(w>0); P[k]-=d[k]*((r[k]-l[k])/r[k])[:,None]
        if near is not None:
            i,j=near; m=N[j]*np.float32(-1); g=((P[i]-P[j])*m).sum(1); q=(np.clip(gapw-g,0,.00025)*(g>-.012))[:,None]*m*.5; D=np.zeros_like(P); np.add.at(D,i,q); np.add.at(D,j,-q); D*=np.minimum(1,.0003/(np.linalg.norm(D,axis=1)+1e-9))[:,None]*w[:,None]; P+=D; X=X+D      # a place, no speed
        V=(P-X)/np.float32(h); X=P
    st=np.linalg.norm(X[E[:,0]]-X[E[:,1]],axis=1)/LE; g=((X[near[0]]-X[near[1]])*(-normals(X,T,n)[near[1]])).sum(1) if near is not None else np.array([1.]); print(name,"points",n,"steps",steps,"s",round(time.time()-t0),"stretch 1 50 99 %",np.percentile(st,[1,50,99]).round(3),"speed at the end cm/s",round(float(np.percentile(np.linalg.norm(V,axis=1),95)*100),1),"layers crossed %",round(float((g<0).mean()*100),2),"box",X.min(0).round(3),X.max(0).round(3),flush=True); np.savez(O+name+".npz",X=X,T=T,Q=Q,L=L,sew=sew); return X
def towel(name="towel",a=(4.7805,6.038),b=(5.2655,5.7495),za=1.598,zb=1.525,W=.61,H=1.00,wind=.55,seed=5,r0=3):
    a,b=np.array(a),np.array(b); g=.0088; nx,ny=int(W/g)+1,int(H/g)+1; u,v=np.meshgrid(np.linspace(0,W,nx),np.linspace(0,H,ny)); Q=np.c_[u.ravel(),v.ravel()]; i=np.arange(nx*ny).reshape(ny,nx); q=np.stack([i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]],-1); odd=(np.indices(q.shape[:2]).sum(0)%2==1); A,B,C,D=[q[...,k] for k in range(4)]; T=np.concatenate([np.stack([A,B,C],-1)[odd],np.stack([A,C,D],-1)[odd],np.stack([A,B,D],-1)[~odd],np.stack([B,C,D],-1)[~odd]])
    t=(b-a)/np.linalg.norm(b-a); mid=(a+b)/2; zm=(za+zb)/2; s=u.ravel()-W/2; X=np.c_[mid+s[:,None]*t,zm+(zb-za)/np.linalg.norm(b-a)*s-(v.ravel()-.012)]; rng=np.random.default_rng(r0); X+=NR*(.004+.006*noise(Q,.3,rng))[:,None]
    pu=[.018,W-.018]; pin=[];tgt=[];gr=[]
    for k,(p,z,c) in enumerate(((a,za,pu[0]),(b,zb,pu[1]))):
        m=np.nonzero((abs(Q[:,0]-c)<.0085)&(Q[:,1]<.034))[0]; pin.append(m); tgt.append(np.c_[p+(Q[m,0]-c)[:,None]*t,z+.012-Q[m,1]]+NR*.0004); gr.append(np.full(len(m),k))
    return run(name,X,T,Q,np.zeros(len(Q),int),np.concatenate(pin),(np.concatenate(tgt),np.concatenate(gr)),np.ones(len(Q)),.52,3.0e-5,.035,wind,seed=seed)
def towel2():
    """second towel on the two pegs of the film's T-shirt (fault 83: the shirt never looked like cloth, WORLD and MANAGER: away with it)"""
    return towel("towel2",(5.5885,5.5515),(6.017,5.2995),1.484,1.444,.54,.80,.35,17,18)      # best of six: straight hem, corners not rolled in
def outline():
    """half of a T-shirt laid flat, hem at y 0, neck up. side = sewn, the rest are open edges"""
    bez=lambda a,b,c,n:np.array([(1-t)**2*np.array(a)+2*t*(1-t)*np.array(b)+t*t*np.array(c) for t in np.linspace(0,1,n)])
    side=np.concatenate([np.array([[.270,0],[.266,.20],[.268,.44]]),bez((.270,.455),(.274,.480),(.297,.468),6),np.array([[.360,.418]])]); cuff=np.array([[.360,.418],[.423,.535]]); top=np.concatenate([np.array([[.423,.535]]),bez((.27,.632),(.235,.655),(.205,.668),5),np.array([[.092,.700]])]); return side,cuff,top,bez((.092,.700),(.082,.602),(0,.598),18),bez((.092,.700),(.070,.678),(0,.676),18)
def step(P,g):
    d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; n=max(2,int(round(d[-1]/g))+1); s=np.linspace(0,d[-1],n); return np.stack([np.interp(s,d,P[:,k]) for k in range(2)],1)
def shirt():
    g=.0072; side,cuff,top,nf,nb=outline(); side,cuff,top=[step(p,g) for p in(side,cuff,top)]; hem=step(np.array([[0,0],[.270,0]]),g); rng=np.random.default_rng(8); mir=lambda P:P*[-1,1]; from matplotlib.path import Path
    sewn=np.concatenate([side,top]); sewn=np.concatenate([sewn,mir(sewn)]); S=[]
    for neck in(nf,nb):
        nk=step(neck,g); half=np.concatenate([hem,side[1:],cuff[1:],top[1:],nk[1:]]); ring=np.concatenate([half,mir(half[1:-1])[::-1]]); path=Path(np.r_[ring,ring[:1]]); x=np.arange(-.43,.43,g); y=np.arange(0,.71,g*.866); gx,gy=np.meshgrid(x,y); gx=gx+(np.arange(len(y))%2)[:,None]*g/2; I=np.c_[gx.ravel(),gy.ravel()]+rng.normal(0,g*.06,(gx.size,2)); I=I[path.contains_points(I)]; I=I[cKDTree(step(np.r_[ring,ring[:1]],g/3)).query(I)[0]>g*.62]; P=np.concatenate([ring,I]); T=Delaunay(P).simplices; T=T[path.contains_points(P[T].mean(1))]; a=P[T]; x1,x2=a[:,1]-a[:,0],a[:,2]-a[:,0]; ar=x1[:,0]*x2[:,1]-x1[:,1]*x2[:,0]; T=np.where((ar<0)[:,None],T[:,::-1],T)[abs(ar)>1e-7]; S.append((P,T))
    (P0,T0),(P1,T1)=S; K=cKDTree(sewn); n0=len(P0); idx=np.arange(len(P1))+n0; d=K.query(P1)[0]; k=np.nonzero(d<1e-6)[0]; e,j=cKDTree(P0).query(P1[k]); assert e.max()<1e-6; idx[k]=j; keep=np.setdiff1d(np.arange(len(P1)),k); new=np.zeros(len(P1),int); new[k]=j; new[keep]=n0+np.arange(len(keep)); Q=np.concatenate([P0,P1[keep]]); L=np.r_[np.zeros(n0,int),np.ones(len(keep),int)]; T=np.concatenate([T0,new[T1][:,::-1]]); sew=K.query(Q)[0]; TL=np.r_[np.zeros(len(T0),int),np.ones(len(T1),int)]
    a,b=np.array([5.5885,5.5515]),np.array([6.017,5.2995]); za,zb=1.484,1.444; t=(b-a)/np.linalg.norm(b-a); mid=(a+b)/2; zm=(za+zb)/2; X=np.c_[mid+Q[:,:1]*t,zm+(zb-za)/np.linalg.norm(b-a)*Q[:,0]-(Q[:,1]-.012)]; X+=NR*(np.where(L==0,1,-1)*np.clip(sew*.12,0,.0045)+.004*noise(Q,.3,rng))[:,None]; pin=[];tgt=[];gr=[]
    for k,(p,z,c) in enumerate(((a,za,-.257),(b,zb,.257))):
        m=np.nonzero((abs(Q[:,0]-c)<.0085)&(Q[:,1]<.034))[0]; pin.append(m); tgt.append(np.c_[p+(Q[m,0]-c)[:,None]*t,z+.012-Q[m,1]]+NR*(np.where(L[m]==0,.0011,-.0011))[:,None]); gr.append(np.full(len(m),k))
    np.save(O+"shirt_TL.npy",TL); return run("shirt",X,T,Q,L,np.concatenate(pin),(np.concatenate(tgt),np.concatenate(gr)),sew,.19,6e-6,.10,.40,seed=11)
if __name__=="__main__":
    if len(sys.argv)>1: globals()[sys.argv[1]]()
    else:
        import subprocess; [p.wait() for p in [subprocess.Popen([sys.executable,__file__,k]) for k in("towel","towel2")]]
