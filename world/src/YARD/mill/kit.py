"""kit.py: boards, posts, split rails, tubes and lathe shapes as closed skins with uv in real size on my sheets (MILL_timber, MILL_white ...). Everything returns P,T,N,U (metres, z up)"""
import numpy as np; from scipy.ndimage import gaussian_filter1d as g1
PX=.00073; SW,SH=4096*PX,2048*PX
def cat(*L):
    P,T,N,U=[],[],[],[]; k=0
    for p,t,n,u in L: P.append(p); T.append(t+k); N.append(n); U.append(u); k+=len(p)
    return np.concatenate(P),np.concatenate(T),np.concatenate(N),np.concatenate(U)
def move(m,A): p,t,n,u=m; B=np.linalg.inv(A[:3,:3]).T; q=n@B.T; return p@A[:3,:3].T+A[:3,3],t,q/(np.linalg.norm(q,axis=-1,keepdims=True)+1e-12),u
def smooth(P,T,cosmax=.45):
    """corner normals: mean over the point, but a corner keeps its own flat normal where the mean leans too far away"""
    g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); _,w=np.unique(np.round(P,6),axis=0,return_inverse=True); w=w.ravel(); n=np.zeros((w.max()+1,3)); [np.add.at(n,w[T[:,k]],g) for k in range(3)]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; f=g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-12); c=n[w[T]]; bad=(c*f[:,None]).sum(-1)<cosmax; c[bad]=np.broadcast_to(f[:,None],c.shape)[bad]; return c
def skin(X,uu,vv,end=(None,None),keep=None):
    """X (k,n,3) rings along the length, closed round. uu(k) uv along (m), vv(n+1) uv round (m). end = (centre u, centre v, turn) on the sheet for the two caps, None open. keep (k-1,n) False = hole"""
    k,n=X.shape[:2]; i,j=np.meshgrid(np.arange(k-1),np.arange(n),indexing="ij"); 
    if keep is not None: i,j=i[keep],j[keep]
    i,j=i.ravel(),j.ravel(); q=(j+1)%n; a,b,c,d=i*n+j,i*n+q,(i+1)*n+q,(i+1)*n+j; T=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]); uv=lambda ii,jj:np.stack([uu[ii]/SW,vv[jj]/SH],-1); U=np.concatenate([np.stack([uv(i,j),uv(i,j+1),uv(i+1,j+1)],1),np.stack([uv(i,j),uv(i+1,j+1),uv(i+1,j)],1)]); P=X.reshape(-1,3); vol=(P[T[:,0]]*np.cross(P[T[:,1]],P[T[:,2]])).sum(); fl=vol<0
    if fl: T,U=T[:,::-1],U[:,::-1]
    M=[(P,T,smooth(P,T),U)]
    for e,o,s in zip(end,(0,k-1),(-1,1)):
        if e is None: continue
        p=X[o]; m=p.mean(0); ax=X[min(o+1,k-1)].mean(0)-X[max(o-1,0)].mean(0); ax/=np.linalg.norm(ax); b=p[0]-m; b-=ax*(b@ax); b/=np.linalg.norm(b); c=np.cross(ax,b); R=[1.,.55]; Q=np.concatenate([m+(p-m)*r for r in R]+[m[None]]); jj=np.arange(n); jq=(jj+1)%n; t=np.concatenate([np.stack([jj,jq,n+jq],1),np.stack([jj,n+jq,n+jj],1),np.stack([n+jj,n+jq,np.full(n,2*n)],1)]); f=np.cross(Q[t[:,1]]-Q[t[:,0]],Q[t[:,2]]-Q[t[:,0]]).sum(0)@ax*s
        if f<0: t=t[:,::-1]
        l=Q-m; h,w=l@b,l@c; ca,sa=np.cos(e[2]),np.sin(e[2]); U2=np.stack([(e[0]+h*ca-w*sa)/SW,(e[1]+h*sa+w*ca)/SH],-1)[t]; M.append((Q,t,smooth(Q,t),U2))
    return cat(*M)
def heart(r):
    """a sawn end on MILL_timber"""
    k=int(r.integers(0,24)); return ((k*170+3+82)*PX,(1880+82)*PX,r.uniform(0,6.28))
def rough(r,k,n,du,dv,lu,lv):
    """noise over a skin: lu m along, lv m round, spread 1"""
    from scipy.ndimage import gaussian_filter as gf; a=gf(r.normal(size=(k,n)),(lu/du,lv/dv),mode=("nearest","wrap")); return a/a.std()
def rail(r,L=2.9,band=0,w=.058,taper=True):
    """split rail along x, centre 0, upper side = middle of the band (lichen). w = half thickness"""
    k,n=int(L/.035)+1,30; x=np.linspace(-L/2,L/2,k); t=np.arange(n)/n*2*np.pi; m=int(r.integers(4,6)); a=np.sort(np.arange(m)/m*2*np.pi+r.uniform(-.35,.35,m)); R=np.min([np.where(np.cos(t-q)>.15,r.uniform(.75,1.05)/np.maximum(np.cos(t-q),.15),9) for q in a],0); R=np.minimum(R,1.35); R=g1(R,.7,mode="wrap"); R*=w/R.mean()
    d=np.minimum(x+L/2,L/2-x); f=1-(.42*np.clip(1-d/.32,0,1)**1.3 if taper else 0); g=rough(r,k,n,.035,.012,.35,.010)*.0022+rough(r,k,n,.035,.012,.10,.03)*.0016; z0=g1(r.normal(size=k),14)*.05+.012*np.sin(x*r.uniform(.8,1.5)+r.uniform(0,6)); y0=g1(r.normal(size=k),14)*.06; tw=r.uniform(-.25,.25)*x/L
    q=R[None]*np.broadcast_to(np.asarray(f),(k,))[:,None]+g; th=t[None]+tw[:,None]; X=np.stack([np.broadcast_to(x[:,None],q.shape)+0,y0[:,None]+q*np.cos(th),z0[:,None]+q*np.sin(th)*1.08],-1); 
    if taper: X[...,0]+=np.where(d[:,None]<.01,rough(r,k,n,.035,.012,.03,.03)*.004,0)
    s=np.concatenate([[0],np.cumsum(R.mean()*2*np.pi/n*np.ones(n))]); s-=s[n//4]; vc=(.187 if band==0 else .5606); s=np.where(s>s[-1]/2+0,s,s); return skin(X,x+L/2+r.uniform(0,3),vc+s,(heart(r),heart(r)))
def slab(L,B,C,v0,u0=0.,r=None,rad=.004,step=.03,warp=1.,ends=None,back=None,flip=False):
    """board: x 0..L long, z 0..B wide, y thick (front = -C/2, towards you). Sheet rows: front v0..v0+B, upper edge C, back B, lower edge C. back = its own first row, else follows on"""
    r=r or np.random.default_rng(1); k=max(int(L/step),2)+1; x=np.linspace(0,L,k); na=3; c=[]; vv=[]; 
    for sy,sz,a0 in((-1,-1,270),(-1,1,180),(1,1,90),(1,-1,0)): c+=[(sy,sz,np.radians(a0-j*90/(na-1))) for j in range(na)]
    # round: front lower -> front upper -> back upper -> back lower ; each corner 3 points; one point more in the middle of the wide sides
    nz=[1+.35*g1(r.normal(size=k),2,mode="nearest")*1.9 for _ in range(4)]; X=[]
    for i,(sy,sz,t) in enumerate(c): q=np.clip(rad*nz[i//na],rad*.4,min(rad*1.8,C*.45)); X.append(np.stack([x,sy*(C/2-q)+q*np.cos(t),B/2+sz*(B/2-q)+q*np.sin(t)],-1))
    X=np.stack(X,1); a=[0.,rad*.6,rad*1.2]; p=[]
    for i in range(4): D=[B,C,B,C][i-1] if i else C; p.append(D)
    # length round at every point: front (B), upper edge (C), back (B), lower edge (C)
    y=X[0]; seg=np.linalg.norm(np.roll(y,-1,0)[:,1:]-y[:,1:],axis=1); s=np.concatenate([[0],np.cumsum(seg)]); s*=(2*B+2*C)/s[-1]; vv=v0+s-s[1]
    if warp: bow=warp*.004*np.sin(np.pi*x/L)*r.normal(); tw=warp*.010*r.normal()*(x/L-.5); dz=warp*.004*np.sin(np.pi*x/L*r.uniform(.8,1.6)+r.uniform(0,1))*r.normal(); z=X[...,2]-B/2; X[...,1]+=bow[:,None]+tw[:,None]*z/B*2; X[...,2]+=dz[:,None]; X[...,1]+=(warp*.0022*r.normal())*(np.abs(z)/B*2)**2
    return skin(X,x+u0,vv,ends or (heart(r),heart(r)))
def post(r,L,B,C,slots=(),half=0,sh=.022,round_=.35,top=.0,u0=0.,v0=.752):
    """standing post, z from -.3 to L (foot of the picture = ground - .06). B along the fence (x), C across (y). slots = [(z,height,width)] cut through along x. half 0/1 = which of the two post pictures"""
    n=48; dz=.02; zs=np.arange(-.30,L+dz/2,dz); k=len(zs); t=np.arange(n)/n*2*np.pi; e=2/(round_+.0001) if round_<.9 else 2.; e=min(max(e,2),8); R=(np.abs(np.cos(t)/(B/2))**e+np.abs(np.sin(t)/(C/2))**e)**(-1/e); g=rough(r,k,n,dz,.01,.30,.012)*.0020+rough(r,k,n,dz,.01,.12,.04)*.0022; b=g1(r.normal(size=(k,2)),18,axis=0)*.03; q=(R[None]*(1+.06*np.clip(.2-zs,0,.4)/.2)[:,None]+g); X=np.stack([q*np.cos(t)[None]+b[:,:1],q*np.sin(t)[None]+b[:,1:],np.broadcast_to(zs[:,None],q.shape)+0],-1)
    X[-1,:,2]+=X[-1,:,0]*top; keep=np.ones((k-1,n),bool); inner=[]; vv=v0+np.arange(n+1)/n*.462; uu=np.clip(zs+.06,0,9)*min(1,1.44/(L+.06))+half*2048*PX+u0
    for z,h,w in slots:
        i0,i1=int(round((z-h/2+.30)/dz)),int(round((z+h/2+.30)/dz)); F=[]
        for sd in(0,1):      # the two sides that look along the fence: angle 0 and pi
            js=[j for j in range(n) if abs(np.sin(t[j])*R[j])<=w/2+.004 and (np.cos(t[j])>0)==(sd==0)]; js=sorted(js,key=lambda j:((j+n//4)%n)); a,b_=js[0],js[-1]; m=(b_-a)%n; ring=[(i0,(a+q_)%n) for q_ in range(m)]+[(i,b_) for i in range(i0,i1)]+[(i1,(b_-q_)%n) for q_ in range(m)]+[(i,a) for i in range(i1,i0,-1)]; 
            for i in range(i0,i1):
                for q_ in range(m): keep[i,(a+q_)%n]=False
            X[i0,[(a+q_)%n for q_ in range(m+1)],2]=z-h/2; X[i1,[(a+q_)%n for q_ in range(m+1)],2]=z+h/2; F.append(np.array([X[i,j] for i,j in ring]))
        A,Bk=F; o=(np.array([[-1,1]])*0); Bk=Bk[[np.argmin(np.linalg.norm(Bk[:,1:]-p_[1:],axis=1)) for p_ in A]]; Y=np.stack([A,A*.5+Bk*.5,Bk],0); inner.append(Y)
    M=[skin(X,uu,vv,(None,heart(r)),keep)]
    for Y in inner:
        s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.roll(Y[0],-1,0)-Y[0],axis=1))]); p_,t_,_,u_=skin(Y,np.array([0,.06,.12])+1.0,.2+s); t_,u_=t_[:,::-1],u_[:,::-1]; M.append((p_,t_,smooth(p_,t_),u_))      # inner walls look inwards
    return cat(*M)
def tube(L,rad,n=8,v0=0.,vh=.1,u0=0.,caps=None):
    """tube through the points L (k,3)"""
    L=np.asarray(L,float); k=len(L); d=np.gradient(L,axis=0); d/=np.linalg.norm(d,axis=1,keepdims=True); up=np.array([0,0,1.]) if abs(d[0]@[0,0,1])<.9 else np.array([1.,0,0]); a=np.cross(d,up); 
    for i in range(1,k):
        q=a[i-1]-d[i]*(a[i-1]@d[i]); a[i]=q
    a/=np.linalg.norm(a,axis=1,keepdims=True); b=np.cross(d,a); t=np.arange(n)/n*2*np.pi; rr=np.broadcast_to(rad,(k,))[:,None,None]; X=L[:,None]+rr*(a[:,None]*np.cos(t)[None,:,None]+b[:,None]*np.sin(t)[None,:,None]); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(L,axis=0),axis=1))]); return skin(X,s+u0,v0+np.arange(n+1)/n*vh,caps or (None,None))
def lathe(prof,n=24,v0=0.,vh=.3,u0=0.,wob=0.,r=None):
    """turned round z: prof [(radius,z)] ; uv: along the profile = v?, round = u"""
    pr=np.asarray(prof,float); t=np.arange(n)/n*2*np.pi; X=np.stack([pr[:,:1]*np.cos(t)[None],pr[:,:1]*np.sin(t)[None],np.broadcast_to(pr[:,1:],(len(pr),n))],-1); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pr,axis=0),axis=1))]); return skin(X,s+u0,v0+np.arange(n+1)/n*vh)
def metal(m):
    """uv of a tube for the MILL_metal sheet: that one is 2.99 m high, not 1.495"""
    p,t,n,u=m; u=u.copy(); u[...,1]*=.5; return p,t,n,u
