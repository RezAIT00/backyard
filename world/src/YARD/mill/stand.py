"""stand.py: the farm stand of the white farmhouse at metre S0 of Mill Road.   python stand.py static = the solid parts for stand_sim.py ; python stand.py = export"""
import sys,numpy as np,standgeo as G,kit as K; from standgeo import T,D,flat,SWT; import out as O; from out import plan
S0,OFF=42.6,6.95; PT=G.parts(); PL=dict(G.CR); A_=O.R+"assets/mill/"
if "static" in sys.argv:
    o={}; nm=[]
    for k,(m,sl,_) in PT.items():
        if k in("roof","sign"): continue
        X=PL.get(k,np.eye(4)); nm.append(k); o["P_"+k]=m[0]@X[:3,:3].T+X[:3,3]; o["T_"+k]=m[1]
    for k,X in G.BK: P,t,_,_=O.scan(k); nm.append(k); o["P_"+k]=P@X[:3,:3].T+X[:3,3]; o["T_"+k]=t
    drop=[("apple",54,"crate0",.92,1.08),("zucchini",15,"crate1",.9,1.12),("cucumber",11,"crate1",.9,1.1),("pepper",10,"basketB",.72,.88),("onion",19,"basketA",.9,1.15),("potato",75,"crate2",1.15,1.55)]      # kind, how many, where, size from, to
    for k,X in list(PL.items())+G.BK: o["X_"+k]=X; o["in_"+k]=np.array(dict(crate0=(.205,.130,.165),crate1=(.205,.130,.165),crate2=(.225,.150,.195),basketA=(.095,.095,.105),basketB=(.155,.115,.110))[k])
    np.savez(A_+"stand_static.npz",names=np.array(nm),drop=np.array(drop,dtype=object),**o); print("static",nm); sys.exit()
x,y,h=O.rd(S0,OFF); z=float(plan.surface(x,y)); W=O.M(x,y,z,h); O.begin(["st_"]); n=0; mv=lambda m,X=np.eye(4):K.move(m,W@X)
def low(q):
    """things that stand on the ground follow the ground there"""
    p=W@q[:,3]; Q=q.copy(); Q[2,3]+=float(plan.surface(p[0],p[1]))-z; return Q
for k,(m,sl,c) in PT.items(): n+=O.mesh("st_"+k,*mv(m,low(PL[k]) if k=="crate2" else PL.get(k,np.eye(4))),sl,col=1 if k in("frame","front","side","back","counter") else 0)
for k,X in G.BK: n+=O.mesh("st_"+k,*mv(O.scan(k),X),["MILL_"+k],col=0)
Z=[np.load(A_+f"stand_X_{p}.npz") for p in("crate0","crate1","crate2","basketA","basketB")]; KX=[(str(k),q) for z_ in Z for k,q in zip(z_["kind"],z_["X"])]
DZ=low(PL["crate2"])[2,3]-PL["crate2"][2,3]; up=np.eye(4); up[2,3]=DZ; X2=[("apple",T(.02,.10,G.CT+.036,.4,.3,1.)),("onion",T(.52,.13,G.CT+.03,1.5,.2,.6))]
for k in sorted({k for k,_ in KX}): X=[W@(up@q if k=="potato" else q@np.eye(4)) for j,q in KX+X2 if j==k]; n+=O.inst("st_"+k,*O.scan(k),["MILL_"+k],X)
# honey: jars with label and gold lid
r=np.random.default_rng(9); pr=[(0,.0),(.031,.0),(.036,.004),(.0365,.012),(.0365,.080),(.034,.090),(.029,.097),(.029,.104)]; body=flat(K.lathe(pr,28),SWT(6)); lid=flat(K.lathe([(.0315,.0955),(.0325,.097),(.0325,.110),(.0312,.1125),(0,.1128)],28),SWT(3)); a=np.linspace(-.85,.85,15); q=[]
def label(i):
    t=np.linspace(-.85,.85,15); X=np.stack([np.stack([.0369*np.sin(t),-.0369*np.cos(t),np.full(15,zz)],-1) for zz in(.028,.068)]); P=X.reshape(-1,3); j=np.arange(14); t_=np.concatenate([np.stack([j,j+1,j+16],1),np.stack([j,j+16,j+15],1)]); uv=np.stack([np.tile((.40+.07*i+.062*(t+.85)/1.7)/K.SW,2),np.repeat([1.24/K.SH,1.28/K.SH],15)],-1)[t_]; return P,t_,O.nrm(P,t_),uv
J=[[] for _ in range(5)]; jars=[(x_+r.normal()*.004,.875+r.normal()*.008+dy,1.201) for x_,dy in [(-.82+.088*i,0) for i in range(6)]+[(.10+.09*i,0) for i in range(4)]]+[(.80,.13,G.CT),(.885,.16,G.CT)]
for i,(a_,b_,c_) in enumerate(jars): J[i%5].append(W@T(a_,b_,c_,rz=r.normal()*.35))
AJ=[x_ for q_ in J for x_ in q_]; n+=O.inst("st_honey",*body,[["atlascloth","MILL_stand"]],AJ); n+=O.inst("st_lid",*lid,["MILL_stand"],AJ)
for i in range(5): n+=O.inst(f"st_label{i}",*label(i),["MILL_stand"],J[i])
# eggs in boxes of grey pulp: height field of 2 x 6 cups; one box open, four shut
def carton(open_):
    L,B=.295,.105; nx,ny=90,34; u,v=np.linspace(-L/2,L/2,nx),np.linspace(-B/2,B/2,ny); X,Y=np.meshgrid(u,v); e=np.minimum(L/2-abs(X),B/2-abs(Y)); cx=np.cos(X/(L/6)*2*np.pi+np.pi*0); cx=-np.cos((X/(L/6)+.5*0)*2*np.pi)*0+np.cos(((X+L/2)/(L/6)-.5)*2*np.pi); cy=np.cos(((Y+B/2)/(B/2)-.5)*2*np.pi); cup=np.clip((cx+1)/2*(cy+1)/2,0,1)
    if open_: Zt=.040-.030*cup**.6; Zt=np.where(e<.004,.036,Zt)
    else: Zt=.040+.026*np.clip(e/.012,0,1)**.5-.004*np.clip((cx+1)/2,0,1)*(abs(Y)>.02)
    P=np.concatenate([np.stack([X,Y,Zt],-1).reshape(-1,3),np.stack([X*.95,Y*.90,X*0+.003*(1-cup)],-1).reshape(-1,3)]); i,j=np.meshgrid(np.arange(ny-1),np.arange(nx-1),indexing="ij"); i,j=i.ravel(),j.ravel(); q=lambda a,b,c,d:np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]); a,b,c,d=i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j; m=nx*ny; g=np.arange(m).reshape(ny,nx); rim=np.concatenate([g[0],g[1:,-1],g[-1][-2::-1],g[-2:0:-1,0]]); k=np.roll(rim,-1); t=np.concatenate([q(a,b,c,d),q(d+m,c+m,b+m,a+m),q(rim+m,k+m,k,rim)]); uv=np.stack([(.902+.036*((P[:,0]/L+.5)))/K.SW,(1.245+.085*(P[:,1]/B+.5))/K.SH],-1); return P,t,K.smooth(P,t,.2),uv[t]
cl,op=carton(0),carton(1); n+=O.inst("st_carton",*cl,["MILL_stand"],[W@T(.80,.42,G.CT,rz=.10),W@T(.802,.425,G.CT+.066,rz=.06),W@T(.795,.43,G.CT+.132,rz=.17),W@T(.80,.56,G.CT,rz=-.05)]); XO=T(.83,.27,G.CT,rz=-.12); n+=O.inst("st_tray",*op,["MILL_stand"],[W@XO])
lidm=K.move(cl,T(0,0,-.040)); n+=O.mesh("st_traylid",*mv(lidm,XO@T(0,.056,.040,rx=D(-105))@T(0,.052,0,rx=np.pi)),["MILL_stand"],col=0)
t=np.linspace(0,np.pi,15); ez=-np.cos(t); er=np.sin(t)*(1-.13*ez); egg=lambda i:flat(K.lathe(np.stack([er*.0215,ez*.0285],1),20),SWT(i)); cup=[(-.1229+.04917*i,s*.02625) for i in range(6) for s in(-1,1)]; out_=(3,10); EB=[(i,W@XO@T(a_,b_,.0385,rx=r.normal()*.12,ry=r.normal()*.12,rz=r.uniform(0,6))) for i,(a_,b_) in enumerate(cup) if i not in out_]
n+=O.inst("st_eggbrown",*egg(0),["MILL_stand"],[X for i,X in EB if i%5]); n+=O.inst("st_eggwhite",*egg(1),["MILL_stand"],[X for i,X in EB if i%5==0])
# cash tin with a slot and the board behind it
def box(L,B,Hh,i,rad=.008): c=np.array([[-1,-1],[1,-1],[1,1],[-1,1]]); a=np.concatenate([np.arange(4)*22.5+180+90*k for k in range(4)])*np.pi/180; k=np.repeat(np.arange(4),4); q=np.stack([c[k,0]*(L/2-rad)+rad*np.cos(a),c[k,1]*(B/2-rad)+rad*np.sin(a)],1); Xr=np.stack([np.concatenate([q*s,np.full((16,1),z)],1) for z,s in((0,.985),(.003,1),(Hh-.012,1),(Hh-.0121,1.012),(Hh-.002,1.012),(Hh,.985))]); u0,v0,du,dv=SWT(i); m=K.skin(Xr,np.linspace(u0,u0+du,6),np.linspace(v0,v0+dv,17),((u0+.02,v0+.04,0),(u0+.02,v0+.04,0))); p,t,nn,u=m; u[...,0]=np.clip(u[...,0],u0/K.SW,(u0+du)/K.SW); u[...,1]=np.clip(u[...,1],v0/K.SH,(v0+dv)/K.SH); return m
n+=O.mesh("st_tin",*K.cat(mv(box(.20,.13,.095,5),T(1.10,.16,G.CT,rz=-.1)),mv(box(.055,.006,.0012,7,.0025),T(1.10,.16,G.CT+.0945,rz=-.1))),["MILL_stand"],col=0)
n+=O.mesh("st_pay",*mv(K.slab(.36,.095,.012,1.24,0.,r,.0015,.03,.2,ends=((.3,1.0,0),(.6,1.0,0))),T(.90,.285,G.CT+.0,rx=D(-8),rz=-.06)),["MILL_stand"],col=0)
# sack beside the stand, price board on the verge (chalk on both sides)
P,t_,N,U=O.scan("sackA"); n+=O.mesh("st_sack",*mv((P,t_,N,U),low(T(1.72,.45,-.01,rz=2.2))),["MILL_sackA"],col=0)
d=np.load(A_+"slate.npz",allow_pickle=True); P,t_,N,U,Mi=d["P"].astype(float),d["T"],d["N"].astype(float),d["U"].astype(float).copy(),d["M"]; k=Mi==1; q=P[t_[k]]; u=(q[...,0]+.385)/.77; u=np.where(q[...,1].mean(1)[:,None]<0,u,1-u); U[k]=np.stack([u,1-(q[...,2]-.319)/1.117],-1); sx,sy,sh=O.rd(44.5,4.05); n+=O.mesh("st_slate",*K.move((P,t_,N,U),O.M(sx,sy,float(plan.surface(sx,sy))-.004,sh+np.pi/2+.12,.68,0,0)),["MILL_slate","MILL_chalk"],S=k.astype(np.int32),col=0)
print("triangles placed",n); O.end()
