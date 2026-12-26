"""rose.py: fault 77. The roses in the beds and on the two climbers had petals of 6 to 12 flat triangles and a green ball. Every flower is made new at the same place, size, direction and colour: 5 sepals, 5 + 5 + 5 cupped petals with round edges, a soft notch and a rolled rim, small ones in the middle, 46 stamens with yellow anthers. Veins, pale foot and freckles come from an own picture (export/tex/PLANTS_rpetal_col.jpg).
Takes the old petals and the ball out of PLANTS_rose*, PLANTS_climb*. The old meshes are kept in checks/YARD/rose_before.npz, so it can be repeated.   python rose.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; from mend_io import wr; from scipy.cluster.hierarchy import fcluster,linkage; from PIL import Image; from scipy.ndimage import gaussian_filter
E=FP.E; R=H+"/../../../"; J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","r+b"); B=R+"checks/YARD/rose_before.npz"; names=[m["name"] for m in J["meshes"] if m["name"].startswith(("PLANTS_rose","PLANTS_climb"))]; by={m["name"]:m for m in J["meshes"]}
def rd(m):
    nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda n,t=np.float32:np.fromfile(f,t,n); P=g(nv*3).reshape(-1,3); T=g(nt*3,np.int32).reshape(-1,3); N=g(nt*9).reshape(-1,3,3); U=g(nt*6).reshape(-1,3,2); C=g(nt*12).reshape(-1,3,4); S=g(nt,np.int32); return (P+np.array(m["at"],np.float32))*np.array([.01,-.01,.01],np.float32),T,N*np.array([1,-1,1],np.float32),U,C,S
if not os.path.exists(B): np.savez(B,**{f"{n}|{k}":a for n in names for k,a in zip("PTNUCS",rd(by[n]))}); print("old roses kept in",B)
Z=np.load(B); rng=np.random.default_rng(77)
# ---- the petal picture: u across, v from foot (0) to edge (1), linear mean near .75, times the vertex colour
n=512; u,v=np.meshgrid((np.arange(n)+.5)/n*2-1,(np.arange(n)+.5)/n); q=np.random.default_rng(5); no=lambda s:(lambda a:a/a.std())(gaussian_filter(q.normal(size=(n,n)),s)); ve=np.zeros((n,n)); w=no(26)*.035
for a in np.linspace(-1,1,27): c=a*(.10+.9*v**.75)*(1+.12*v*abs(a))+w*v; ve+=np.exp(-((u-c)/(.007+.006*(1-v)))**2)*(1-.35*v)*q.uniform(.55,1)
for a in np.linspace(-.97,.97,54): c=a*(.10+.9*v**.75)+w*v+.02*np.sin(v*14+a*40); ve+=.5*np.exp(-((u-c)/.006)**2)*np.clip((v-.35)*2,0,1)
ve=gaussian_filter(ve,.7); foot=np.clip(1-v/.30,0,1)**1.3; edge=np.clip((v-.80)/.2,0,1); sp=np.clip(no(1.6)-2.4,0,1)*.25; L=(.80+.022*no(40)+.012*no(6)-.085*np.clip(ve,0,1.2)-.05*edge-.12*sp)[...,None]; col=L*np.array([1.,1.,1.])*(1-foot[...,None])+foot[...,None]*np.array([.93,.90,.62]); col=np.clip(col,0,1); s=np.where(col<=.0031308,col*12.92,1.055*col**(1/2.4)-.055); Image.fromarray((s*255+.5).astype(np.uint8)).save(E+"tex/PLANTS_rpetal_col.jpg",quality=95); mean=col.reshape(-1,3).mean(0)
def petal(rg,ln,wd,a0,a1,cup,roll,nu=13,nv=15,tip=0):
    """one petal in the flower's frame: z = way it faces, x = outwards. a0/a1 = angle to the axis at the foot / edge"""
    s=np.linspace(0,1,nv)**.9; t=np.linspace(-1,1,nu); w=np.where(s<.62,(1-np.abs((s-.62)/.62)**1.9)**.62,(1-np.abs((s-.62)/.385)**2.5).clip(0)**.5)*wd; w=np.maximum(w,.27*wd); S,T=np.meshgrid(s,t,indexing="ij"); ww=w[:,None]*T*(1-tip*S**2.2); notch=1-(tip==0)*.075*np.exp(-(T/.24)**2)*S**7-.03*np.abs(T)**3*S**4; ang=a0+(a1-a0)*S**1.25+roll*np.clip(S-.80,0,1)**1.4*5; ds=np.gradient(s); rr=np.cumsum(np.sin(ang)*ds[:,None],0)*ln*notch; zz=np.cumsum(np.cos(ang)*ds[:,None],0)*ln*notch; p=rg.uniform(0,6.283,4); ruf=ln*.028*S**3*(np.sin(T*4.1+p[0])+.6*np.sin(T*8.3+p[1])*S); lift=cup*wd*(T**2)*np.sin(np.clip(S*1.15,0,1)*np.pi*.62)-roll*.35*wd*np.abs(T)**3*S**2
    nx,nz=np.cos(ang),-np.sin(ang); x=rr-nx*(lift+ruf); z=zz-nz*(lift+ruf); P=np.stack([x,ww,z],-1).reshape(-1,3); i=np.arange(nu*nv).reshape(nv,nu); a,b,c,d=i[:-1,:-1],i[:-1,1:],i[1:,1:],i[1:,:-1]; F=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); return P,F,np.stack([(T*.49+.5),S],-1).reshape(-1,2)
def rot(a): c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1.]])
def tube(pts,rad,k=5):
    pts=np.array(pts,float); P=[]; 
    for i,p in enumerate(pts):
        d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d)+1e-12; e=np.cross(d,[.31,.52,.8]); e/=np.linalg.norm(e); g=np.cross(d,e); a=np.arange(k)/k*6.283; P.append(p+rad[i]*(np.cos(a)[:,None]*e+np.sin(a)[:,None]*g))
    P=np.concatenate(P); F=[]
    for i in range(len(pts)-1):
        for j in range(k): a,b=i*k+j,i*k+(j+1)%k; F+=[[a,b,b+k],[a,b+k,a+k]]
    m=len(pts)-1; F+=[[m*k,m*k+j,m*k+j+1] for j in range(1,k-1)]; return P,np.array(F)
def flower(rg,r,tint,openness):
    """r = radius in metres, tint = albedo of the petals. returns parts (P,F,uv,colour per vertex,slot)"""
    out=[]; base=.0; tw=rg.uniform(0,6.283)
    for ring,(k,ln,a0,a1,cup,roll) in enumerate((((5,1.02,.75,1.42,.16,.55),(5,.90,.55,1.12,.26,.35),(5,.72,.42,1.00,.30,.22),(3,.50,.24,.62,.20,.05))[:4 if rg.random()<.35 else 3])):
        for i in range(k):
            l=ln*r*rg.uniform(.93,1.05); o=openness; P,F,U=petal(rg,l,l*rg.uniform(.50,.57),a0*o,a1*o+rg.normal(0,.05),cup*rg.uniform(.8,1.2),roll*rg.uniform(.4,1.5)); P=P@rot(tw+i/k*6.283+rg.normal(0,.09)).T; P[:,2]+=ring*.012*r; c=tint*(1+.10*ring/3)*rg.uniform(.93,1.06); g=c.mean(); deep=np.clip(ring/3,0,1)*.10; cc=np.tile(c*(1-deep)+deep*c*np.array([1.05,.85,.9]),(len(P),1)); out.append((P,F,U,cc,3))
        tw+=.628+rg.normal(0,.08)
    for i in range(46):
        a=rg.uniform(0,6.283); t=np.sqrt(rg.uniform(.03,1)); h=r*rg.uniform(.24,.38); q=r*(.02+.14*t); p0=np.array([np.cos(a)*r*.05*t,np.sin(a)*r*.05*t,.03*r]); p2=np.array([np.cos(a)*q,np.sin(a)*q,h*(1-.25*t)]); p1=(p0+p2)/2+[0,0,h*.12]; P,F=tube([p0,p1,p2],[.0032*r/.036*.09]*3,3); out.append((P,F,np.zeros((len(P),2)),np.tile([.62,.50,.16],(len(P),1)),0)); d=np.array([np.cos(a+1.4),np.sin(a+1.4),.4]); d/=np.linalg.norm(d); z=.00095*r/.036; P,F=tube([p2-d*z*1.1,p2-d*z*.6,p2+d*z*.6,p2+d*z*1.1],[z*.35,z*.75,z*.75,z*.35],5); out.append((P,F,np.zeros((len(P),2)),np.tile(np.array([.70,.42,.05])*rg.uniform(.6,1.1),(len(P),1)),0))
    P,F=tube([[0,0,-.30*r],[0,0,-.25*r],[0,0,-.14*r],[0,0,-.03*r],[0,0,.05*r]],[.030*r,.085*r,.115*r,.085*r,.07*r],12); out.append((P,F,np.zeros((len(P),2)),np.tile([.12,.19,.055],(len(P),1)),0))
    for i in range(5):      # sepals: an open rose folds them down against the hip; now and then one still stands out. Light comes through (petal slot)
        l=r*rg.uniform(.40,.54); a=rg.uniform(1.75,2.05); P,F,U=petal(rg,l,l*.19,a,a+rg.uniform(.75,1.15) if rg.random()<.8 else a+.25,.35,.1,5,11,tip=.93); P[:,0]+=.055*r; P=P@rot(i/5*6.283+tw+rg.normal(0,.12)).T; P[:,2]-=.045*r; out.append((P,F,U,np.tile(np.array([.20,.30,.095])*rg.uniform(.85,1.15),(len(P),1)),3))
    return out
tot=0; allf=0; turn=np.random.default_rng(12); TURN=dict(PLANTS_climbH_88=.62,PLANTS_climb0_90=.35,PLANTS_climb1_92=.35)
for name in names:
    m=by[name]; P,T,N,U,C,S=[Z[f"{name}|{k}"] for k in "PTNUCS"]; l=FP.pieces(P*100,T); u=np.unique(l[S==2]); cen=np.array([P[np.unique(T[(l==i)&(S==2)])].mean(0) for i in u]); g=fcluster(linkage(cen,"single"),.03,"distance"); drop=np.zeros(len(T),bool); parts=[]; un=np.unique(l[S==0],return_index=True); st=l[S==0]; Ts=T[S==0]; Cs=C[S==0]; hips=[]; oldst=[]
    for i in un[0]:
        k=st==i
        cm=Cs[k].reshape(-1,4).mean(0); 
        if cm[0]>.15 and .085<cm[2]<.2 and cm[1]>cm[0] and np.ptp(P[np.unique(Ts[k])],axis=0).max()<.055: oldst.append((i,P[np.unique(Ts[k])].mean(0)))      # the film's stamens, green sticks, mostly grown together with the old hip
        if k.sum() in(6,12,24,36,48,72): 
            w=P[np.unique(Ts[k])]; e=np.ptp(w,axis=0); c=Cs[k].reshape(-1,4).mean(0)
            if e.max()<.0125 and e.min()>.006 and c[0]<.115 and c[1]/max(c[2],1e-6)>2.6: hips.append((i,w.mean(0)))
    hc=np.array([h[1] for h in hips]) if hips else np.zeros((0,3)); mid=np.median(P,0); nf=0; no_hip=0; left=0
    for k in range(1,g.max()+1):
        q=u[g==k]
        if len(q)<8: left+=len(q); continue
        t=np.isin(l,q)&(S==2); pts=P[np.unique(T[t])]; c=pts.mean(0); r=np.percentile(np.linalg.norm(pts-c,axis=1),96); cc=C[t].reshape(-1,4)[:,:3]*4; lum=cc@[.3,.6,.1]; tint=np.median(cc[lum>np.percentile(lum,55)],0); drop|=t; drop|=np.isin(l,[i for i,w in oldst if np.linalg.norm(w-c)<.05])&(S==0); d=np.linalg.norm(hc-c,axis=1) if len(hc) else np.array([9.]); j=d.argmin()
        if d[j]<.045: h=hc[j]; ax=c-h; drop|=(l==hips[j][0])&(S==0); p0=h+ax*.15
        else: no_hip+=1; ax=np.linalg.eigh(np.cov((pts-c).T))[1][:,0]; ax*=np.sign(ax@(c-mid)) or 1; p0=c-ax*r*.4
        ax=ax/np.linalg.norm(ax)
        if "climb" in name and turn.random()<TURN[name]:      # on the climbers not every flower looks the same way: some turn to the side, a few back to the wall (from the room one saw only backs). Turned around the foot, so it stays on its stalk
            w=turn.choice([-1,1])*np.radians(turn.uniform(65,150)); c_,s_=np.cos(w),np.sin(w); ax=np.array([ax[0]*c_-ax[1]*s_,ax[0]*s_+ax[1]*c_,ax[2]*.6+turn.uniform(-.05,.35)]); ax/=np.linalg.norm(ax)
        r=np.clip(r*1.08,.026,.044); e1=np.cross(ax,[.2,.3,.93]); e1/=np.linalg.norm(e1); M=np.stack([e1,np.cross(ax,e1),ax],1); tint=np.clip(tint,.02,.72); tint[2]=max(tint[2],.80*tint[1]); nf+=1
        for p,F,uv,co,sl in flower(rng,r,tint,rng.uniform(.80,1.10)): parts.append((p@M.T+p0,F,uv,co,sl))
    keep=~drop; PP=[P.astype(float)]; TT=[T[keep]]; NN=[N[keep]]; UU=[U[keep]]; CC=[C[keep]]; SS=[S[keep]]; b=len(P); s0=np.sign(np.median((np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])*N.mean(1)).sum(1)[S==1]))
    from bywrite import normals
    for p,F,uv,co,sl in parts:
        vn=normals(p,F).astype(float); 
        if s0<0: F=F[:,::-1]
        PP.append(p); TT.append(F+b); b+=len(p); NN.append(vn[F].astype(np.float32)); UU.append(uv[F].astype(np.float32)); CC.append(np.concatenate([co[F]/4 if sl==3 else co[F]/4*C4,np.full(F.shape+(1,),.55)],-1).astype(np.float32)) if 0 else CC.append(np.concatenate([co[F]/(4 if sl==3 else 1),np.full(F.shape+(1,),.55)],-1).astype(np.float32)); SS.append(np.full(len(F),sl,np.int32))
    T2=np.concatenate(TT); PP=np.concatenate(PP); us,inv=np.unique(T2,return_inverse=True); m["slots"]=[["vc","PLANTS"],["leaf","PLANTS_rose"],["leaf","PLANTS_petal"],["leaf","PLANTS_rpetal"]]; wr(f,m,PP[us],inv.reshape(-1,3).astype(np.int32),np.concatenate(NN),np.concatenate(UU),np.concatenate(CC),np.concatenate(SS)); m["raw"]=1; tot+=len(T2); allf+=nf; print(name,"flowers",nf,"without hip",no_hip,"other petal pieces kept",left,"triangles",len(T),"->",len(T2),"winding",s0,"tint last",tint.round(2))
nn=1e6; J["leaf"]["PLANTS_rpetal"]=dict(tex=dict(col=os.path.abspath(E+"tex/PLANTS_rpetal_col.jpg")),mean_col=mean.tolist(),n=nn,sb=(mean*.5*nn).tolist(),st=[.20*nn,.14*nn,.14*nn],sr=.60*nn)
f.close(); t=E+"PLANTS.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"PLANTS.json"); print("flowers",allf,"triangles",tot,"picture mean",mean.round(3))
