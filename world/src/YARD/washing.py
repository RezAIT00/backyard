"""washing.py: the two towels of clothsim.py become the meshes YARD_towel and YARD_tshirt (the T-shirt of the film is gone, fault 83; the name stays so the level needs no change): two faces with real thickness, closed at the edges, own pictures (orm.R = share of light that comes through, as in all baked atlases; terry cloth and cotton jersey, Poly Haven, CC0) with border, stripes, hems and seams.
Pictures export/tex/YARD_w{towel,towel2}_{base,orm,n}.png, slots ["atlascloth",...] = M_Washing with the wind. Can be repeated.   python washing.py [towel] [towel2]"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; from mend_io import wr; import clothsim as CS; from clothsim import normals,edges; from PIL import Image; from scipy.ndimage import map_coordinates,gaussian_filter; from scipy.sparse import coo_matrix
E=FP.E; R=H+"/../../../"; PH=R+"assets/ph/"; J=json.load(open(E+"YARD.json")); f=open(E+"YARD.bin","r+b"); by={m["name"]:m for m in J["meshes"]}
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055)
def scan(a,k,mm,X,Y,rot=False):
    """the scan a laid out at real size over the pattern (metres)"""
    im=np.asarray(Image.open(f"{PH}{a}/{a}_{k}_2k.jpg").convert("RGB"),np.float32)/255; n=im.shape[0]; q=abs(X[0,1]-X[0,0])/mm*n; im=gaussian_filter(im,(max(q*.42-.3,0),)*2+(0,),mode="wrap") if q>1.1 else im; u,v=(Y,X) if rot else (X,Y); return np.stack([map_coordinates(im[...,c],[(v/mm*n)%n,(u/mm*n)%n],order=1,mode="wrap") for c in range(3)],-1)
def save(n,base,orm,nor):
    for k,a in (("base",srgb(base)),("orm",orm),("n",nor)): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f"{E}tex/{n}_{k}.png")
    print(n,"mean albedo",base.reshape(-1,3).mean(0).round(3),base.shape)
def bump(h,px):
    """height in metres -> slope, picture v downwards, DirectX green"""
    gy,gx=np.gradient(h,px); return -gx,-gy
def pack(nx,ny): z=np.sqrt(np.clip(1-nx**2-ny**2,.05,1)); return np.stack([nx*.5+.5,ny*.5+.5,z*.5+.5],-1)
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def old(n):
    """mean colour of the film's cloth (linear)"""
    m=by[n]; q=m.get("film") or None
    if q: return np.array(q)
    f.seek(m["off"]+m["nv"]*12+m["nt"]*48); U=np.fromfile(f,np.float32,m["nt"]*6).reshape(-1,2); im=np.asarray(Image.open(f"{E}tex/{m['slots'][0][1]}_base.png").convert("RGB")); h,w=im.shape[:2]; c=lin(im[np.clip((U[:,1]%1*h).astype(int),0,h-1),np.clip((U[:,0]%1*w).astype(int),0,w-1)]/255.); m["film"]=np.median(c,0).tolist(); return np.median(c,0)
WHO=sys.argv[1:] or ["towel","towel2"]; ct=old("YARD_towel"); print("film colour of the green towel",ct.round(3))
rng=np.random.default_rng(4)
def cloud(shape,s): a=gaussian_filter(rng.normal(size=(shape[0]//8+1,shape[1]//8+1)),s/8,mode="wrap"); a/=a.std(); return np.asarray(Image.fromarray(a.astype(np.float32)).resize((shape[1],shape[0]),Image.BICUBIC))
# ---- towels: W x HT metres on 2048 x 2048, woven band from b0 to b1 off both ends with the cream lines in it
def terry(name,W,HT,col,b0,b1,lines):
    n=2048; X,Y=np.meshgrid((np.arange(n)+.5)/n*W,(np.arange(n)+.5)/n*HT); d=lin(scan("terry_cloth","Diffuse",.3671,X,Y)); l=d@np.array([.3,.6,.1],np.float32); l/=l.mean(); a=scan("terry_cloth","arm",.3671,X,Y); N=scan("terry_cloth","nor_dx",.3671,X,Y)*2-1
    e=np.minimum(Y,HT-Y); side=np.minimum(X,W-X); wob=.0002*np.sin(X*70)+.0001*np.sin(X*233); e2=e+wob; band=ss(b0,b0+.0012,e2)*(1-ss(b1-.0012,b1,e2)); hem=1-ss(.0135,.0145,e); sel=1-ss(.006,.0068,side); flat=np.clip(band+hem+sel,0,1); stripe=sum(ss(p,p+.0008,e2)*(1-ss(q-.0008,q,e2)) for p,q in lines)
    jl=lin(scan("cotton_jersey","Diffuse",.2636,X*.7,Y*.7,True))@np.array([.3,.6,.1],np.float32); jl/=jl.mean(); jn=scan("cotton_jersey","nor_dx",.2636,X*.7,Y*.7)*2-1; fade=1+.05*cloud(X.shape,120)+.03*cloud(X.shape,30); cream=np.array([.56,.52,.44])
    tone=np.clip(l,.35,1.7)[...,None]*(1-flat[...,None])+(np.clip(jl,.6,1.4)*.93)[...,None]*flat[...,None]; base=(col*(1-stripe[...,None])+cream*stripe[...,None])*tone*fade[...,None]
    st=(abs(e-.0118)<.00045)*(np.sin(X*6.283/.0032)>-.35)*1.; base=base*(1-st[...,None]*.25)+st[...,None]*.25*cream*.7
    h=-.0016*np.clip(band+sel,0,1)+.0006*hem-.0007*np.exp(-((e-.0118)/.0009)**2)+.0004*band*np.cos(X*6.283/.0021)*.12; sx=bump(gaussian_filter(h,1.),W/n); sx=(sx[0],np.gradient(-gaussian_filter(h,1.),HT/n,axis=0)); k=flat; nx=(N[...,0]*1.0*(1-k)+jn[...,0]*.7*k)+np.clip(sx[0],-.6,.6); ny=(N[...,1]*1.0*(1-k)+jn[...,1]*.7*k)+np.clip(sx[1],-.6,.6); s=np.maximum(np.hypot(nx,ny)/.85,1); save(name,base,np.stack([(.16-.05*k)*a[...,0],np.clip(a[...,1],.8,1),a[...,0]*0],-1),pack(nx/s,ny/s))
# ---- meshes
def calm(X,T,pin,it):
    """takes the last trembling out (Taubin), pegs hold"""
    n=len(X); e=edges(T)[0]; A=coo_matrix((np.ones(2*len(e)),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(n,n)).tocsr(); d=np.asarray(A.sum(1)).ravel(); open_=np.zeros(n,bool); 
    b=np.sort(np.concatenate([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),1); u,c=np.unique(b,axis=0,return_counts=True); B=u[c==1]; open_[B]=1; Ab=coo_matrix((np.ones(2*len(B)),(np.r_[B[:,0],B[:,1]],np.r_[B[:,1],B[:,0]])),shape=(n,n)).tocsr(); db=np.maximum(np.asarray(Ab.sum(1)).ravel(),1)
    for k in range(it):
        for lam in(.5,-.53): L=(A@X)/d[:,None]-X; Lb=(Ab@X)/db[:,None]-X; L=np.where(open_[:,None],Lb,L); L[pin]=0; X=X+lam*L
    return X,B
def finer(X,T,Q,N):
    """every triangle in four, the new points bent out by the normals, so folds are round"""
    e,_,_,_=edges(T); key={(a,b):i for i,(a,b) in enumerate(e.tolist())}; n=len(X); g=lambda a,b:np.array([key[(min(x,y),max(x,y))] for x,y in zip(a.tolist(),b.tolist())])+n; a,b=e.T; mid=(X[a]+X[b])/2; d=X[b]-X[a]; off=(d*(N[a]-N[b])).sum(1,keepdims=True)*.125*0+0; na,nb=N[a],N[b]; pa=mid-((mid-X[a])*na).sum(1,keepdims=True)*na; pb=mid-((mid-X[b])*nb).sum(1,keepdims=True)*nb; mid=mid*.4+(pa+pb)*.3
    ab,bc,ca=g(T[:,0],T[:,1]),g(T[:,1],T[:,2]),g(T[:,2],T[:,0]); return np.concatenate([X,mid]),np.concatenate([np.stack([T[:,0],ab,ca],1),np.stack([ab,T[:,1],bc],1),np.stack([ca,bc,T[:,2]],1),np.stack([ab,bc,ca],1)]),np.concatenate([Q,(Q[a]+Q[b])/2])
def build(name,key,slot,thick,uvof,pinrule,it):
    Z=np.load(CS.O+key+".npz"); X,T,Q,L=Z["X"].astype(float),Z["T"],Z["Q"],Z["L"]; TL=np.load(CS.O+"shirt_TL.npy") if key=="shirt" else np.zeros(len(T),int); X,B=calm(X,T,pinrule(Q),it); X,T,Q=finer(X,T,Q,normals(X,T,len(X))); TL=np.tile(TL,4); n=len(X); N=normals(X,T,n); B=calm(X,T,np.zeros(n,bool),0)[1]
    # two faces and a rounded rim of the open edges
    out,inn=X+N*thick/2,X-N*thick/2; bn=np.zeros((n,3)); own={}; 
    for t in range(3):
        a,b=T[:,t],T[:,(t+1)%3]
        for x,y in zip(a.tolist(),b.tolist()): own[(x,y)]=1
    D=[(x,y) if (x,y) in own else (y,x) for x,y in B.tolist()]; D=np.array(D); tv=X[D[:,1]]-X[D[:,0]]; o=np.cross(tv,N[D[:,0]]); o/=np.linalg.norm(o,axis=1,keepdims=True)+1e-12; np.add.at(bn,D[:,0],o); np.add.at(bn,D[:,1],o); bn/=np.linalg.norm(bn,axis=1,keepdims=True)+1e-12; rim=np.unique(D); ri=np.full(n,-1); ri[rim]=np.arange(len(rim))+2*n; P=np.concatenate([out,inn,X[rim]+bn[rim]*thick*.5]); a,b=D.T; tri=np.concatenate([T,T[:,::-1]+n,np.c_[a,ri[a],b],np.c_[b,ri[a],ri[b]],np.c_[ri[a],a+n,ri[b]],np.c_[ri[b],a+n,b+n]])
    VN=np.concatenate([N,-N,bn[rim]]); NC=VN[tri]; uvv=np.concatenate([Q,Q,Q[rim]]); lay=np.concatenate([TL,TL,TL[0]*0+np.zeros(4*len(D),int)]); 
    if key=="shirt":      # an edge of the back takes the back's picture
        et={}; 
        for t in range(3):
            for x,y,l in zip(T[:,t].tolist(),T[:,(t+1)%3].tolist(),TL.tolist()): et[(x,y)]=l
        q=np.array([et[tuple(x)] for x in D.tolist()]); lay[2*len(T):]=np.tile(q,4)
    U=uvof(uvv[tri],lay); g=np.cross(P[tri[:,1]]-P[tri[:,0]],P[tri[:,2]]-P[tri[:,0]]); s=np.sign(np.median((g*NC.mean(1)).sum(1))); m=by[name]; keep=dict(m); f.seek(m["off"]); 
    if "w0" not in m:
        p0=(np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)*[.01,-.01,.01]).astype(float); t0=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); n0=np.fromfile(f,np.float32,m["nt"]*9).reshape(-1,3,3)*[1,-1,1]; m["w0"]=float(np.sign(np.median((np.cross(p0[t0[:,1]]-p0[t0[:,0]],p0[t0[:,2]]-p0[t0[:,0]])*n0.mean(1)).sum(1))))
    if s!=m["w0"]: tri,NC,U=tri[:,::-1],NC[:,::-1],U[:,::-1]
    m["slots"]=[["atlascloth",slot]]; wr(f,m,P,tri,NC,U,np.ones((len(tri),3,4)),np.zeros(len(tri),np.int32)); m["nuv"]=1; print(name,"triangles",len(tri),"winding of the old one",m["w0"],"now",s,"at",(np.array(m["at"])*[.01,-.01,.01]).round(3),"size",np.round(m["size"],3),"lowest",P[:,2].min().round(3))
def towel(name,key,slot,W,HT,col,b0,b1,lines):
    terry(slot,W,HT,col,b0,b1,lines); build(name,key,slot,.0042,lambda q,l:np.stack([q[...,0]/W,q[...,1]/HT],-1),lambda Q:(np.minimum(abs(Q[:,0]-.018),abs(Q[:,0]-(W-.018)))<.0085)&(Q[:,1]<.034),3)
if "towel" in WHO: towel("YARD_towel","towel","YARD_wtowel",.61,1.0,ct,.060,.103,[(.066,.073),(.079,.0966)])
if "towel2" in WHO: rng=np.random.default_rng(14); towel("YARD_tshirt","towel2","YARD_wtowel2",.54,.80,np.array([0.262,0.114,0.098]),.048,.112,[(.054,.0585),(.0635,.0685),(.0915,.0965),(.1015,.106)])      # hangs where the T-shirt of the film was, mesh name kept
f.close(); t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json")
