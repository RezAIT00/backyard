"""settle.py: after bake.sh YARD and after trees.py (order: boots.py, settle.py). Nothing may float.
1. every dead leaf piece of compost, shed roof and patio is laid down on what is really under it, with the slope of that place   2. real fallen leaves (LITTER meshes) on the compost heap
3. a painted water pipe with clamps from the ground up to the garden tap: from 4 m the tap looked as if it hung in the air. Writes YARD.bin in place, LITTER.bin/.json/.inst/.cust (own copy of the numbers in LITTER.json 'settled')"""
import json,numpy as np,sys,os; from scipy.spatial import cKDTree; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import bywrite as W; E=W.EXP+"/"; F=np.array([.01,-.01,.01]); rng=np.random.default_rng(11)
def read(a,f,m): f.seek(m["off"]); P=np.frombuffer(f.read(m["nv"]*12),np.float32).reshape(-1,3).copy(); T=np.frombuffer(f.read(m["nt"]*12),np.int32).reshape(-1,3); return P,T
def sample(P,T,step=.012):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; n=np.clip(np.ceil(ar/step**2*1.5),1,200000).astype(int); i=np.repeat(np.arange(len(T)),n); r=rng.random((len(i),2)); k=r.sum(1)>1; r[k]=1-r[k]; return a[i]+r[:,:1]*(b-a)[i]+r[:,1:]*(c-a)[i]
def ground(box,skip=()):
    """points of everything solid inside a box (film metres)"""
    o=[]
    for a in ("YARD","EXTERIOR","LAWN_SOIL"):
        J=json.load(open(E+a+".json")); f=open(E+a+".bin","rb")
        for m in J["meshes"]:
            if "at" not in m or any(s in m["name"] for s in ("leaves","leaf","twig","tuft","weed","moss","grit","bag","LAWN_walk")+tuple(skip)): continue
            P,T=read(a,f,m); P=(P+np.array(m["at"],np.float32))*F; lo,hi=P[T].min(1),P[T].max(1); k=((hi>box[0])&(lo<box[1])).all(1)
            if k.any(): S=sample(P,T[k]); o.append(S[((S>box[0])&(S<box[1])).all(1)])
    return np.concatenate(o)
class Sup:
    def __init__(s,S): s.S=S; s.t=cKDTree(S[:,:2])
    def z(s,xy,top,r=.012):
        """highest solid point near xy that is not above top"""
        o=np.full(len(xy),np.nan)
        for i,j in enumerate(s.t.query_ball_point(xy,r)):
            if j: q=s.S[j,2]; q=q[q<=top]; o[i]=q.max() if len(q) else np.nan
        return o
def rot(a,b):
    v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
J=json.load(open(E+"YARD.json")); f=open(E+"YARD.bin","r+b"); R={m["name"]:m for m in J["meshes"]}; log=[]
for n in ("YARD_compost_leaves","YARD_shed_leaves","YARD_patio_leaves"):
    m=R[n]; P,T=read("YARD",f,m); X=(P+np.array(m["at"],np.float32))*F; key=np.round(X/.0004).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); t=iv[T]; nn=iv.max()+1; _,l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(nn,nn)),directed=False); lv=l[iv]
    S=Sup(ground((X.min(0)-[.1,.1,.35],X.max(0)+[.1,.1,.05]))); f.seek(m["off"]+m["nv"]*12+m["nt"]*12); N=np.frombuffer(f.read(m["nt"]*36),np.float32).reshape(-1,3,3).copy(); mv=[]
    for p in np.unique(lv):
        k=np.nonzero(lv==p)[0]; c=X[k].mean(0); top=c[2]+.03; z=S.z(X[k][:,:2],top,.015)
        if np.isnan(z).all(): mv.append(9); X[k]=X[k]-c+np.array([X[:,0].mean(),X[:,1].mean(),X[:,2].min()-.25]); continue      # between the boards, on nothing: into the heap, out of sight
        g=np.array([[.02,0],[-.02,0],[0,.02],[0,-.02]])+c[:2]; q=S.z(g,top,.015); sl=np.array([-(q[0]-q[1])/.04,-(q[2]-q[3])/.04,1.]) if not np.isnan(q).any() else np.array([0,0,1.]); sl[:2]=np.clip(sl[:2],-1.2,1.2); sl/=np.linalg.norm(sl)
        d=X[k]-c; w,V=np.linalg.eigh(d.T@d); a=V[:,0]*np.sign(V[2,0] or 1); M=rot(a,sl) if a@sl>.2 else np.eye(3); Y=d@M.T+c; z=S.z(Y[:,:2],top,.015); gap=Y[:,2]-z; h=np.nanmin(gap); Y[:,2]-=h-.0012; mv.append(h); X[k]=Y; tt=np.isin(T[:,0],k); N[tt]=((N[tt]*[1,-1,1])@M.T)*[1,-1,1]
    mv=np.array(mv); log.append(f"{n}: {len(mv)} pieces, moved down more than 1 cm {(mv[mv<9]>.01).sum()}, highest {mv[mv<9].max()*100:.1f} cm, nothing under it {(mv==9).sum()}")
    P2=(X/F-np.array(m["at"],np.float32)).astype(np.float32); f.seek(m["off"]); f.write(P2.tobytes()); f.seek(m["off"]+m["nv"]*12+m["nt"]*12); f.write(N.astype(np.float32).tobytes())
# the timber behind the shed: a board whose lowest point is more than 5 mm above ground and other boards goes down onto them
import importlib.util; sp_=importlib.util.spec_from_file_location("ground",os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(H))),"source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core/ground.py")); G=importlib.util.module_from_spec(sp_); sp_.loader.exec_module(G); gz=next(getattr(G,k) for k in ("height","ground_z","z","ground") if hasattr(G,k))
m=R["YARD_junk_timber"]; P,T=read("YARD",f,m); X=(P+np.array(m["at"],np.float32))*F; key=np.round(X/.0004).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); t=iv[T]; nn=iv.max()+1; _,l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(nn,nn)),directed=False); lv=l[iv]; n=0
soil=[q for q in J["meshes"]]; order=sorted(np.unique(lv),key=lambda p:X[lv==p][:,2].min())
for p in order:
    k=lv==p; S=sample(X,T[k[T[:,0]]],.02); O=sample(X,T[~k[T[:,0]]],.02); g=(S[:,2]-np.array([float(gz(x,y)) for x,y in S[:,:2]])).min(); d,j=cKDTree(O[:,:2]).query(S[:,:2],distance_upper_bound=.015); q=j<len(O); u=S[q,2]-O[j[q],2]; u=u[u>-.004]; h=min(g,u.min() if len(u) else 9.)
    near=cKDTree(O).query(S)[0].min(); print("board",p,X[k].mean(0).round(2),"above ground %.1f cm, above boards %.1f cm, nearest board %.1f cm"%(g*100,(u.min()*100 if len(u) else 999),near*100))
    if h>.005 and near>.012 and h<.08: X[k,2]-=h+.004; n+=1; log.append(f"board {p} down {h*100+.4:.1f} cm")
if n: f.seek(m["off"]); f.write((X/F-np.array(m["at"],np.float32)).astype(np.float32).tobytes())
# bird bath: the film's four floating leaves are 20 flat triangles each. They vanish into the pedestal, real leaves float instead
m=R["YARD_bath_leaves"]; P,T=read("YARD",f,m); X=(P+np.array(m["at"],np.float32))*F
if np.ptp(X[:,0])>.02: X=np.array([2.276,10.583,.15])+(X-X.mean(0))*.01; f.seek(m["off"]); f.write((X/F-np.array(m["at"],np.float32)).astype(np.float32).tobytes()); log.append("bath leaves hidden")
L=json.load(open(E+"LITTER.json"))
if not L.get("bath"):
    for n,x,y,a,s in (("TREES_fallen_00",2.35,10.66,.7,.72),("TREES_fallen_birch_00",2.21,10.52,2.1,1.),("TREES_fallen_birch_02",2.24,10.545,4.4,.95),("TREES_fallen_birch_04",2.31,10.475,5.6,1.05)):
        A=np.eye(4); c_,s_=np.cos(a)*s,np.sin(a)*s; A[:3,:3]=[[c_,-s_,0],[s_,c_,0],[0,0,s]]; A[:3,3]=[x,y,.3665]; B=np.diag([1.,-1.,1.,1.]); q=(B@A@B); q[:3,3]*=100; o=np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4); q=q.T if abs(o[0,3,:3]).max()>1 else q
        np.concatenate([o,q[None].astype(np.float32)]).tofile(E+n+".inst"); np.concatenate([np.fromfile(E+n+".cust",np.float32),[.5]]).astype(np.float32).tofile(E+n+".cust"); next(k for k in L["meshes"] if k["name"]==n)["inst"]=len(o)+1
    L["bath"]=1; json.dump(L,open(E+"LITTER.json","w")); log.append("four leaves on the water")
if "yardonly" in sys.argv: print("\n".join(log)); sys.exit()
# real leaves on the heap
m=R["YARD_compost_heap"]; P,T=read("YARD",f,m); X=(P+np.array(m["at"],np.float32))*F; S=sample(X,T,.02); up=np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]); f.close(); sup=Sup(sample(X,T,.008)); lo,hi=X.min(0),X.max(0)
L=json.load(open(E+"LITTER.json")); assert not L.get("settled"),"LITTER is already done, run trees.py first"
M={q["name"]:q for q in L["meshes"]}; nm=[n for n in M if "twig" not in n]; wgt=np.array([2.2 if "birch" in n else 1. if M[n]["slots"][0][1]!="yellow" else .45 for n in nm]); put={}
for _ in range(330):
    xy=lo[:2]+rng.random(2)*(hi-lo)[:2]; z=sup.z(xy[None],9,.02)[0]
    if np.isnan(z) or z<hi[2]-.32: continue
    g=np.array([[.03,0],[-.03,0],[0,.03],[0,-.03]])+xy; q=sup.z(g,9,.02)
    if np.isnan(q).any(): continue
    n=np.array([-(q[0]-q[1])/.06,-(q[2]-q[3])/.06,1])+rng.normal(0,.16,3)*[1,1,0]; n/=np.linalg.norm(n); a=rng.random()*6.283; Z=np.eye(3); Z[:2,:2]=[[np.cos(a),-np.sin(a)],[np.sin(a),np.cos(a)]]; A=np.eye(4); s=rng.uniform(.7,1.); A[:3,:3]=rot(np.array([0,0,1.]),n)@Z*s; A[:3,3]=[*xy,z+.002]; put.setdefault(rng.choice(nm,p=wgt/wgt.sum()),[]).append(A)
B=np.diag([1.,-1.,1.,1.])
for n,A in put.items():
    X=B@np.array(A)@B; X[:,:3,3]*=100; a=np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4); b=X.astype(np.float32)
    if abs(a[0,3,:3]).max()>1: b=b.transpose(0,2,1)      # translation in the last row
    np.concatenate([a,b]).tofile(E+n+".inst"); c=np.fromfile(E+n+".cust",np.float32); np.concatenate([c,rng.random(len(A)).astype(np.float32)]).tofile(E+n+".cust"); M[n]["inst"]=len(a)+len(A)
log.append(f"leaves on the heap {sum(map(len,put.values()))}")
# the pipe
x0,zt=1.25,.44; S=ground(([1.18,-.1,-.2],[1.32,.07,.5])); S=S[abs(S[:,0]-x0)<.02]
wall=max(S[(S[:,2]>.0)&(S[:,2]<.38)&(S[:,1]<.02),1].max(),0); found=S[(S[:,2]<-.03)&(S[:,2]>-.13)&(S[:,1]<.05),1]; found=found.max() if len(found) else wall; foot=S[(S[:,1]>found+.005)&(S[:,2]<-.1),2]; foot=np.median(foot) if len(foot) else -.155; y=max(wall,found)+.0135; r=.011; log.append(f"pipe wall {wall:.3f} foundation {found:.3f} foot {foot:.3f} y {y:.3f}")
def tube(path,rad,n=16):
    path=np.array(path,float); rad=np.broadcast_to(rad,len(path)); P=[];T=[]; t=np.gradient(path,axis=0); t/=np.linalg.norm(t,axis=1)[:,None]; u=np.cross(t[0],[1.,0,0]); u=u if np.linalg.norm(u)>.1 else np.cross(t[0],[0,1.,0]); a=np.arange(n)/n*2*np.pi
    for p,d,q in zip(path,t,rad): u=u-d*(u@d); u/=np.linalg.norm(u); v=np.cross(d,u); P.append(p+q*(np.cos(a)[:,None]*u+np.sin(a)[:,None]*v))
    for i in range(len(path)-1):
        for k in range(n): b=(k+1)%n; T+= [[i*n+k,i*n+b,i*n+n+b],[i*n+k,i*n+n+b,i*n+n+k]]
    P=np.concatenate(P); e=len(P); P=np.concatenate([P,path[[0,-1]]]); T+=[[e,(k+1)%n,k] for k in range(n)]+[[e+1,(len(path)-1)*n+k,(len(path)-1)*n+(k+1)%n] for k in range(n)]; return P,np.array(T)
def box(c,s,b=.0015):
    c,s=np.array(c),np.array(s)/2; V=[];
    for z in (-1,1):
        for i in ((-1,-1),(1,-1),(1,1),(-1,1)): V.append([i[0]*s[0],i[1]*s[1],z*s[2]])
    V=np.array(V)+c; return V,np.array([[0,2,1],[0,3,2],[4,5,6],[4,6,7],[0,1,5],[0,5,4],[1,2,6],[1,6,5],[2,3,7],[2,7,6],[3,0,4],[3,4,7]])
paint=np.array([.44,.50,.55]); cop=np.array([.30,.155,.085]); steel=np.array([.34,.34,.33]); G=[]
zz=np.r_[np.linspace(foot-.02,zt-.03,26)]; G.append((*tube([[x0+.0012*np.sin(z*9),y+.0006*np.sin(z*23),z] for z in zz],r),lambda P:np.where((P[:,2]<foot+.045+.012*np.sin(P[:,0]*900))[:,None],cop*.7,paint*(1-.16*np.exp(-(P[:,2:3]-foot)/.12)))))      # painted with the wall, bare and dirty at the foot
G.append((*tube([[x0,y,zt-.062],[x0,y,zt-.058],[x0,y,zt-.018],[x0,y,zt-.012]],[r+.001,r+.004,r+.004,r+.001]),lambda P:np.tile(cop,(len(P),1))))      # soldered fitting
G.append((*tube([[x0,.004,zt],[x0,y+.012,zt],[x0,y+.016,zt]],[.0185,.0185,.016],20),lambda P:np.tile(cop*1.05,(len(P),1))))      # wall elbow around the tap's stem
for z in (foot+.13,zt-.15):
    G.append((*tube([[x0,y,z-.0065],[x0,y,z+.0065]],r+.0016,18),lambda P:np.tile(steel,(len(P),1)))); G.append((*box([x0,y-.0075,z],[.052,.006,.013]),lambda P:np.tile(steel,(len(P),1)))); [G.append((*tube([[x0+s,y-.005,z],[x0+s,y-.0015,z]],.0034,8),lambda P:np.tile(steel*.7,(len(P),1)))) for s in (-.0195,.0195)]
P=[];T=[];C=[];k=0
for p,t,c in G: q=p[t].reshape(-1,3); fl=np.repeat(np.arange(len(t)),3); P.append(p); T.append(t+k); C.append(c(p)); k+=len(p)
P,T,C=np.concatenate(P),np.concatenate(T),np.concatenate(C); C=C*(1+rng.normal(0,.05,(len(C),1))); C=np.concatenate([np.clip(C,0,1),np.ones((len(C),1))],1); srgb=C.copy()
# append to LITTER
tmp=W.Area("TAPPIPE"); c0=np.array([x0,y,.15]); vol=np.einsum("ij,ij->i",P[T[:,0]]-c0,np.cross(P[T[:,1]]-c0,P[T[:,2]]-c0)).sum(); T=T if vol>0 else T[:,::-1]; tmp.mesh("YARD_tap_pipe",P-c0,T,col=srgb,slots=[("soilbit","pipe")],at=c0); tmp.done(); b=open(E+"TAPPIPE.bin","rb").read(); g=open(E+"LITTER.bin","ab"); q=tmp.J["meshes"][0]; q["off"]=g.tell(); g.write(b); g.close(); L["meshes"].append(q); L["settled"]=1; json.dump(L,open(E+"LITTER.json","w")); os.remove(E+"TAPPIPE.bin"); os.remove(E+"TAPPIPE.json")
print("\n".join(log))
