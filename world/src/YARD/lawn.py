"""The whole lawn at the film's CLOSE-UP quality, not by distance to the camera path. Plain Python (scipy), no Blender:  python lawn.py [DENS=1.0]  -> unreal/export/LAWN.*
Same recipes (film/protos.py) and same maps (film/maps.py) as the film, but one instance carries four film tufts, so 25 000 instances give the film's 400 tufts per m2.
vertex colour rgb = blade colour, a = light let through. uv = (wind weight, phase/2pi). uv1.x = height above the root in metres. per instance = dryness, tone, shade, cover (how closed the sward is there: M_Blade darkens towards the ground with it)."""
import sys, os, time, math, numpy as np
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import lawnmaps as LM, bywrite as W; from lawnmaps import noise, ss, ground; import protos as PR
t0=time.time(); DENS=float(sys.argv[1]) if len(sys.argv)>1 else 1.; rng=np.random.default_rng(77)
def many(fn,k,spread,**kw):
    """k separate film tufts side by side in one mesh"""
    def f(r):
        b=PR.Bag()
        for i in range(k): p=fn(r,**kw); a=i*6.283/k+r.uniform(-.5,.5); q=spread*r.uniform(.7,1.2) if k>1 else 0; y=r.uniform(0,6.283); c,s=math.cos(y),math.sin(y); v=p["v"]; v=np.stack([v[:,0]*c-v[:,1]*s+q*math.cos(a),v[:,0]*s+v[:,1]*c+q*math.sin(a),v[:,2]],1); b.add(v,p["f"],p["col"],p["w"],p["ph"])
        return b.out(p["m"])
    return f
P={}      # class -> [prototype]
def lib(c,n,f): P[c]=[f(np.random.default_rng(5000+len(P)*100+i),i) for i in range(n)]
def four(fn,k,**kw):
    """k of the four film tufts that share one 10 cm square: a thin sward is a piece with tufts missing, as in the film, not a missing piece"""
    def f(r):
        b=PR.Bag()
        for q in r.permutation(4)[:k]: p=fn(r,**kw); ox,oy=((q%2)-.5)*.05+r.uniform(-.022,.022),((q//2)-.5)*.05+r.uniform(-.022,.022); y=r.uniform(0,6.283); c,s=math.cos(y),math.sin(y); v=p["v"]; b.add(np.stack([v[:,0]*c-v[:,1]*s+ox,v[:,0]*s+v[:,1]*c+oy,v[:,2]],1),p["f"],p["col"],p["w"],p["ph"])
        return b.out(p["m"])
    return f
for k,nt,no in ((4,14,4),(3,10,3),(2,8,3),(1,6,2)):
    lib(f"turf{k}",nt,lambda r,i:four(PR.turf,k,mix=(.2,.5,.85,.65)[i%4],yellow=(0,.06,0,.16)[i%4],cutp=(.6,.75,.45)[i%3])(r)); lib(f"fine{k}",no,lambda r,i:four(PR.fescue,k)(r)); lib(f"dead{k}",no,lambda r,i:four(PR.dead,k)(r)); lib(f"annua{k}",no,lambda r,i:four(PR.annua,k)(r))
lib("crab",8,lambda r,i:PR.crab(r)); lib("tallf",6,lambda r,i:PR.tallf(r)); lib("edge",8,lambda r,i:PR.tall_edge(r))
lib("thatch",10,lambda r,i:PR.thatch(r,n=420,R=.165,wk=1.35)); lib("clover",10,lambda r,i:PR.clover(r,n=130,R=.135)); lib("clovh",8,lambda r,i:PR.clover(r,n=2,R=.012,heads=1)); lib("dand",4,lambda r,i:PR.dandelion(r)); lib("dandf",3,lambda r,i:PR.dandelion(r,flower=1+i%2)); lib("dandc",2,lambda r,i:PR.dandelion(r,clock=1)); lib("plan",5,lambda r,i:PR.plantain(r,spikes=(0,2,1,3,0)[i]))
lib("moss",5,lambda r,i:PR.moss(r)); lib("crumb",6,lambda r,i:many(PR.crumbs,3,.07)(r)); lib("pebble",3,lambda r,i:PR.crumbs(r,n=7,R=.06,big=.011)); lib("twig",6,lambda r,i:PR.twig(r))
print("library",f"{time.time()-t0:.0f}s",{c:int(np.mean([2*len(p['f']) for p in v])) for c,v in P.items()})
LIT=dict(mleaf=[f"TREES_fallen_{i:02d}" for i in range(14)],bleaf=[f"TREES_fallen_birch_{i:02d}" for i in range(6)],ttwig=[f"TREES_fallen_twig_{i:02d}" for i in range(6)])       # leaves come out of Blender, see litter.py
def micro(x,y,wear): return .0045*noise(x,y,.16,81)+.0028*noise(x,y,.045,82,2)*(.5+wear)
BOX=(-8.02,8.02,LM.YEND,17.03); PTS=[]
def spots(per_m2,box=BOX):
    s=(per_m2*DENS)**-.5; nx,ny=int((box[1]-box[0])/s),int((box[3]-box[2])/s); i,j=np.meshgrid(np.arange(nx),np.arange(ny)); x=box[0]+(i.ravel()+.5+(j.ravel()%2)*.5+rng.uniform(-.48,.48,i.size))*s; y=box[2]+(j.ravel()+.5+rng.uniform(-.48,.48,i.size))*s
    k=~((x>-5.6)&(y<0)|(np.abs(x)<3.98)&(y>0)&(y<3.58)); x,y=x[k],y[k]; q=rng.permutation(len(x)); return x[q],y[q]
def cut(m,k): return {a:(v[k] if isinstance(v,np.ndarray) else v) for a,v in m.items()}
def put(cls,x,y,m,sc=1.,sz=1.,lean=None,leandir=None,dz=0.,tone=1.,dry=None,jit=4.):
    n=len(x)
    if not n: return
    yaw=rng.uniform(0,6.283,n); ld=rng.uniform(0,6.283,n) if leandir is None else leandir; la=np.abs(rng.normal(0,math.radians(jit),n)) if lean is None else lean; lx,ly=np.cos(ld)*la+rng.normal(0,math.radians(jit),n),np.sin(ld)*la+rng.normal(0,math.radians(jit),n); an=np.hypot(lx,ly)+1e-9
    c,s=np.cos(yaw),np.sin(yaw); Rz=np.zeros((n,3,3)); Rz[:,0,0]=c; Rz[:,0,1]=-s; Rz[:,1,0]=s; Rz[:,1,1]=c; Rz[:,2,2]=1; ax=np.stack([-ly/an,lx/an,0*an],1); K=np.zeros((n,3,3)); K[:,0,1]=-ax[:,2]; K[:,0,2]=ax[:,1]; K[:,1,0]=ax[:,2]; K[:,1,2]=-ax[:,0]; K[:,2,0]=-ax[:,1]; K[:,2,1]=ax[:,0]; Rt=np.eye(3)+np.sin(an)[:,None,None]*K+(1-np.cos(an))[:,None,None]*(K@K)
    s=np.broadcast_to(sc,n)*rng.uniform(.88,1.13,n); S=np.stack([s,s,s*np.broadcast_to(sz,n)],1); z=ground.z(x,y)+micro(x,y,m["wear"])-.0015+dz; M=np.zeros((n,4,4)); M[:,:3,:3]=(Rt@Rz)*S[:,None,:]; M[:,:3,3]=np.stack([x,y,z],1); M[:,3,3]=1
    d=m["dry"] if dry is None else dry; cov=(np.clip(m["den"]*(m["free"]>0),0,1)**1.6)*np.ones(n); T=np.stack([np.clip(d+rng.normal(0,.07,n),0,1),tone*np.exp(rng.normal(0,.07,n)+.10*noise(x,y,.5,91)+.07*noise(x,y,.1,92,2)),m["shade"]*np.ones(n),cov],1); PTS.append((cls,rng.integers(0,1<<20,n),M,T))
WEED=[]
def weeds(cls,n,hand,sc=(.75,1.15),like=lambda m:.3+m["wear"],**kw):
    x,y=rng.uniform(-7.9,7.9,40*n),rng.uniform(-9,16.9,40*n); k=~((x>-5.6)&(y<0)); x,y=x[k],y[k]; m=LM.maps(x,y); k=np.flatnonzero((m["free"]>.03)&(rng.random(len(x))<like(m)*.5))[:n]; x,y=np.append(x[k],[h[0] for h in hand]),np.append(y[k],[h[1] for h in hand]); WEED.extend(zip(x,y)); put(cls,x,y,LM.maps(x,y),sc=rng.uniform(*sc,len(x)),jit=4,**kw)
weeds("dand",52,[(.10,4.92),(-1.42,5.22),(-.62,7.05),(-1.95,6.35),(-1.12,4.52)]); weeds("dandf",20,[(-.02,6.02),(.95,6.9)]); weeds("dandc",9,[(-2.05,7.75),(.9,7.2)]); weeds("plan",70,[(-.72,3.92),(.22,3.95),(-.31,5.22),(-1.16,5.98),(-1.75,7.0),(-1.62,4.78),(-.98,5.42)],like=lambda m:.1+1.2*m["wear"]+.4*(m["patio"]<.4)); WEED=np.array(WEED)
def shoulder(x,y,r0=.022,r1=.085):
    d=np.full(len(x),9.)
    for wx,wy in WEED: q=np.flatnonzero((np.abs(x-wx)<.16)&(np.abs(y-wy)<.16)); d[q]=np.minimum(d[q],np.hypot(x[q]-wx,y[q]-wy))
    return .10+.90*ss(r0,r1,d)
tc=np.stack([rng.uniform(-7.5,7.7,75),rng.uniform(.5,16.5,75),rng.uniform(.04,.15,75)],1); tc=np.concatenate([tc,[(-.02,5.55,.10),(-1.78,5.85,.11),(-1.18,5.12,.06),(.55,6.4,.13),(-2.4,7.3,.12),(1.25,4.6,.10)]])
tuftd=lambda x,y:(np.hypot(x[:,None]-tc[:,0],y[:,None]-tc[:,1])<tc[:,2]*(1+.5*noise(x,y,.1,94))[:,None]).any(1)
# the sward. 100 big pieces per m2 = the film's 400 small ones
x,y=spots(100); m=LM.maps(x,y); pr=np.clip(shoulder(x,y,.03,.11)*m["den"]*(1-.42*m["clover"])*(.93+.12*noise(x,y,.09,93,2)),0,1)*(m["free"]>.012); kn=rng.binomial(4,pr); k=kn>0; x,y,m,kn=x[k],y[k],cut(m,k),kn[k]; n=len(x)
lean=math.radians(16)*np.abs(m["stripe"]); ld=np.where(m["stripe"]>0,m["mow_yaw"],m["mow_yaw"]+math.pi)*np.ones(n); hg=m["hgt"]-m["fringe"]; used=tuftd(x,y)&(rng.random(n)<.55); shrink=np.clip(.62+.38*m["free"]/.10,.62,1)      # small pieces along edges, so nothing roots in the concrete
def take(cls,k,**kw): 
    k=k&~used; used[k]=True
    for q in (1,2,3,4): j=k&(kn==q); put(f"{cls}{q}",x[j],y[j],cut(m,j),**{**dict(sc=(hg**.4*shrink)[j],sz=(hg**.6/shrink)[j],lean=lean[j],leandir=ld[j]),**kw})
    return int(k.sum())
# holes in the sward: pale dead stems lie where a tuft is missing (thin stems are lost at a distance in the game, in the film they cover the earth)
hx,hy=spots(100); hm=LM.maps(hx,hy); hk=(hm["free"]>.03)&(rng.random(len(hx))<np.clip(1.05-hm["den"],0,1)*.55*(1-ss(.62,.9,hm["wear"]))); [put(f"dead{q}",hx[j],hy[j],cut(hm,j),sc=rng.uniform(.8,1.15,j.sum()),sz=rng.uniform(.45,.9,j.sum()),jit=9,tone=1.12) for q in (1,2) for j in [hk&(rng.random(len(hx))<.5)]]; print("dead in holes",int(hk.sum()))
c=dict(dead=take("dead",rng.random(n)<.035+.55*np.clip(m["dry"]-.42,0,1)+.22*m["wear"]),fine=take("fine",rng.random(n)<.62*m["fine"]),annua=take("annua",rng.random(n)<.42*m["annua"]),turf=take("turf",np.ones(n,bool))); print("sward",c)
x,y=spots(400); m=LM.maps(x,y); k=(m["free"]>0)&(rng.random(len(x))<.45*m["crab"]*m["den"]); put("crab",x[k],y[k],cut(m,k))
x,y=spots(340); m=LM.maps(x,y); k=(m["free"]>-.012)&(m["fringe"]>rng.uniform(.16,.95,len(x)))&(rng.random(len(x))<.9-.3*ss(-1,-3,y)); x,y,m=x[k],y[k],cut(m,k); pat=m["patio"]<.075; pdir=np.where(np.abs(x)>4,np.where(x>0,math.pi,0.),-math.pi/2)+rng.normal(0,.5,len(x)); put("edge",x,y,m,sc=.55+.40*np.clip(m["fringe"],0,1.7),sz=rng.uniform(.7,1.15,len(x)),jit=11,tone=.95,lean=np.where(pat,rng.uniform(.05,.62,len(x)),.1),leandir=np.where(pat,pdir,rng.uniform(0,6.283,len(x))))
x,y=spots(300); k=tuftd(x,y); x,y=x[k],y[k]; m=LM.maps(x,y); k=m["free"]>0; put("tallf",x[k],y[k],cut(m,k),sz=rng.uniform(.8,1.1,k.sum()),jit=8,tone=.88,dry=m["dry"][k]*.5)
x,y=spots(46); m=LM.maps(x,y); k=(m["free"]>.01)&(rng.random(len(x))<.55+.45*m["dry"]+.25*ss(0,.4,m["wear"])-.75*ss(.6,1.,m["wear"])); put("thatch",x[k],y[k],cut(m,k),sz=.6+.7*rng.random(k.sum()),jit=2.5)
x,y=spots(44); m=LM.maps(x,y); k=(m["free"]>.02)&(rng.random(len(x))<shoulder(x,y)*m["clover"]**1.3); put("clover",x[k],y[k],cut(m,k),sz=(.75+.35*m["hgt"])[k],jit=5,dry=m["dry"][k]*.4)
x,y=spots(26); m=LM.maps(x,y); k=(m["free"]>.02)&(rng.random(len(x))<.62*m["clover"]**1.5*ss(-.25,.35,noise(x,y,.45,95))+.006); put("clovh",x[k],y[k],cut(m,k),sc=rng.uniform(.8,1.15,k.sum()),jit=7,dry=0*x[k])
x,y=spots(210); m=LM.maps(x,y); k=(m["free"]>-.02)&(rng.random(len(x))<1.1*m["moss"]+.10*(m["patio"]<.05)); put("moss",x[k],y[k],cut(m,k),sc=rng.uniform(.5,1.25,k.sum()),sz=rng.uniform(.6,1.2,k.sum()),jit=3)
x,y=spots(110); m=LM.maps(x,y); k=(m["free"]>.0)&(rng.random(len(x))<ss(.30,.85,m["wear"])); put("crumb",x[k],y[k],cut(m,k),jit=1)
x,y=spots(3.2); m=LM.maps(x,y); k=(m["free"]>0)&(rng.random(len(x))<.18+.8*m["wear"]+.5*(m["patio"]<.3)); put("pebble",x[k],y[k],cut(m,k),jit=2)
def litter(cls,n,sc,dz,jit,cx=-3.,cy=9.6):
    x=np.append(rng.normal(cx,2.1,n*5),rng.uniform(-7.8,7.8,n*2)); y=np.append(rng.normal(cy,2.2,n*5),rng.uniform(-9,16.8,n*2)); q=(np.abs(x)<7.9)&(y<16.9)&~((x>-5.6)&(y<.2)); far=(np.arange(len(x))>=n*5)[q]; x,y=x[q],y[q]; m=LM.maps(x,y); w=np.where(far,.22,.55)+.7*np.exp(-np.maximum(np.minimum(m["fence"],m["patio"]),0)/.2)*far
    k=np.flatnonzero((m["free"]>.02)&(rng.random(len(x))<w)); k=rng.permutation(k)[:n]; q=cut(m,k); put(cls,x[k],y[k],q,sc=rng.uniform(*sc,len(k)),dz=dz(q,len(k)),jit=jit,dry=0*x[k])
up=lambda q,n:rng.uniform(.010,.040,n)*np.clip(q["hgt"],.3,1)*(q["den"]>.4)+.002; litter("mleaf",175,(.82,1.05),up,13); litter("bleaf",130,(.85,1.15),up,14,2.9,14.); litter("ttwig",26,(.8,1.1),up,5); litter("twig",75,(.7,1.5),lambda q,n:rng.uniform(.004,.03,n)*(q["den"]>.4),7)
# ---- write
A=W.Area("LAWN"); cnt={}; lit={}
for cls in dict.fromkeys(c for c,*_ in PTS):
    I=np.concatenate([a for c,a,_,_ in PTS if c==cls]); Mx=np.concatenate([a for c,_,a,_ in PTS if c==cls]); T=np.concatenate([a for c,_,_,a in PTS if c==cls]); cnt[cls]=len(I)
    if cls in LIT:
        for j,nm in enumerate(LIT[cls]): k=I%len(LIT[cls])==j; lit[nm]=Mx[k]
        continue
    for j,p in enumerate(P[cls]):
        k=I%len(P[cls])==j
        if not k.any(): continue
        nm=f"LAWN_{cls}_{j:02d}"; soil=p["m"]=="soilbit"; F=W.quads(p["f"]); F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,0]!=F[:,2])]; A.mesh(nm,p["v"],F,uv=[np.stack([p["w"],p["ph"]/6.2832],1),np.stack([p["v"][:,2],0*p["w"]],1)],col=p["col"],slots=[("soilbit" if soil else "blade",cls)],texuv=0,shape=1); A.place(nm,Mx[k],T[k])
np.savez(H+"/litter_places.npz",**lit); A.done(); print("instances",sum(cnt.values()),cnt,f"{time.time()-t0:.0f}s")
