"""shedwood.py: all white trim of the shed (YARD_shed_trim) as painted wood with grain along every board, bare worn edges, dirt in the corners; frame, sill and middle bar of the window are new boards with rounded, uneven edges; new board inside for the things on the sill.
Pictures YARD_shedwin_* (0.52 mm a point) and YARD_shedtrim_* (1 mm) from two scans of painted planks (Megascans) and grey planks (Poly Haven). Always starts from checks/YARD/trim_before.npz. MANAGER 25 Dec 16:53: smooth grey clay.   python shedwood.py"""
import json,sys,os,time,numpy as np; from PIL import Image; from scipy.ndimage import map_coordinates,gaussian_filter as gf; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from mend_io import wr; R=H+"/../../../"; E=R+"unreal/export/"; OLD=R+"checks/YARD/trim_before.npz"; t0=time.time(); F=np.array([.01,-.01,.01]); rng=np.random.default_rng(31)
J=json.load(open(E+"YARD.json")); by={m["name"]:m for m in J["meshes"]}; m=by["YARD_shed_trim"]
if not os.path.exists(OLD):
    f=open(E+"YARD.bin","rb"); f.seek(m["off"]); P=(np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+m["at"])*F; T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); N=np.fromfile(f,np.float32,m["nt"]*9).reshape(-1,3,3)*[1,-1,1]; np.savez(OLD,P=P,T=T,N=N); f.close()
Z=np.load(OLD); P,T,N=Z["P"].astype(float),Z["T"],Z["N"]; _,w=np.unique(np.round(P,4),axis=0,return_inverse=True); w=w.ravel(); e=w[np.concatenate([T[:,:2],T[:,1:]])]; lab=cc(coo_matrix((np.ones(len(e)),e.T),shape=(w.max()+1,)*2),False)[1][w]
g0=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); SG=np.sign(np.median((g0*N.mean(1)).sum(1)))
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
rd=lambda p:np.asarray(Image.open(R+p).convert("RGB"),np.float32)/255; MS="assets/ms/painted_wooden_planks_%s_2k/Painted_Wooden_Planks_%s_2K_%s.jpg"
SRC={}
for k,i in (("good","wdskfjhs"),("peel","wdvlbdds")): SRC[k]=dict(c=lin(rd(MS%(i,i,"BaseColor"))),n=rd(MS%(i,i,"Normal"))*2-1,r=rd(MS%(i,i,"Roughness"))[...,0])
r90=lambda a:np.rot90(a).copy(); G="assets/ph/wood_planks_grey/wood_planks_grey_%s_2k.jpg"; nn=r90(rd(G%"nor_dx")*2-1); SRC["bare"]=dict(c=r90(lin(rd(G%"Diffuse"))),n=np.stack([nn[...,1],-nn[...,0],nn[...,2]],-1),r=r90(rd(G%"Rough"))[...,0]); SRC["bare"]["c"]*=np.array([.235,.200,.160])/SRC["bare"]["c"].mean((0,1))
GAP=dict(good=[0,136,270,406,542,677,813,945,1083,1224,1361,1495,1642,1778],peel=[0,134,269,406,543,686,823,958,1105,1241,1378,1510,1643,1779],bare=None); MM=.000733      # one picture point of the scans = .73 mm, a plank = 10 cm
gq=SRC["bare"]["c"].mean((1,2)); dq=gf(gq,14)-gq; bq=sorted(j for j in range(10,2038) if dq[j]>.025 and dq[j]==dq[max(j-60,0):j+61].max()); GAP["bare"]=[0]+[j for j in bq]; print("gaps in the grey planks",GAP["bare"])
def look(k,u,v,wide):
    """scan k along a plank: u along, v across (m), inside one plank if it is wide enough"""
    g=GAP[k]; j=rng.integers(0,len(g)-1); a,b=g[j]+5,g[j+1]-5; sc=min(1.,(b-a)*MM/max(wide,1e-6)) if k!="bare" else min(1.,(b-a)*MM/wide); o=a+rng.random()*max((b-a)-wide/MM*sc,0); x=(u/MM+rng.integers(0,2048))%2048; y=np.clip(o+v/MM*sc,a,b); s=SRC[k]; q=lambda A:map_coordinates(A,[y,x],order=1,mode="wrap"); return np.stack([q(s["c"][...,c]) for c in range(3)],-1),np.stack([q(s["n"][...,c]) for c in range(2)],-1),q(s["r"])
def noise(shape,px,m1,m2):
    a=gf(rng.normal(size=shape),(m2/px,m1/px),mode="wrap"); return (a-a.mean())/(a.std()+1e-9)
def paint(BUF,x0,y0,L,W,px,kind,ends=True):
    """one side of a board, L long, W wide, into the picture at x0,y0 (points)"""
    pad=int(.0035/px); n,k=int(round(W/px))+2*pad,int(round(L/px))+2*pad; v,u=np.mgrid[0:n,0:k]; u=(u-pad+.5)*px; v=(v-pad+.5)*px; uc,vc=np.clip(u,0,L),np.clip(v,0,W); A,B,C=[look(q,uc,vc,W) for q in("good","peel","bare")]; sh=u.shape
    n1,n2,n3=noise(sh,px,.05,.012),noise(sh,px,.012,.0016),noise(sh,px,.0025,.0007); en=np.minimum(uc,L-uc) if ends else np.full(sh,9.); e=np.minimum(vc,W-vc)
    pe=ss(-.25,.75,n1*.8+n2*.35+(.75 if kind=="sill" else .05)); r=.0002+.0024*np.clip(n1+.1,0,2)+.0011*n2; ba=1-ss(-.0005,.0005,e+.0007*n3-r); r2=.0008+.0028*np.clip(n1+.2,0,2); ba=np.maximum(ba,1-ss(-.0006,.0006,en+.0009*n3-r2))
    if kind=="sill": ba=np.maximum(ba,ss(.7,1.0,n1*.5+n2*.6+.15*n3))
    if kind=="board": ba=ss(-1.1,-.6,n1*.5+n2*.6+.2*n3)
    mix=lambda a,b,k:a*(1-k)+b*k; c=mix(mix(A[0]*[.93,.92,.88],B[0],pe[...,None]),C[0],ba[...,None]); nr=mix(mix(A[1],B[1],pe[...,None]),C[1]*1.1,ba[...,None]); ro=mix(mix(A[2],B[2],pe),np.maximum(C[2],.75),ba)
    h=gf((1-ba)*.00028,.6); gy,gx=np.gradient(h,px); nr=np.stack([nr[...,0]-np.clip(gx,-.5,.5),nr[...,1]-np.clip(gy,-.5,.5)],-1)
    d=np.exp(-en/.014)*(.55+.3*n1+.2*n2)+(.30*ss(.2,1.6,n1+.5*n2))+.45*np.exp(-e/.0022)*ss(-.6,.8,n2)      # dirt: board ends (= the corners of the frame), blotches, a line along the edges
    if kind=="sill": d+=.35*ss(-.5,1.,n1)+.8*np.exp(-np.abs(vc-W)/.010)*ss(-1.,.5,n2+n1)
    if kind=="board": d+=.45+.2*n1
    d=np.clip(d,0,.85)[...,None]; dc=np.array([.105,.092,.066]) if kind!="board" else np.array([.30,.27,.22]); c=c*(1-d*.62)+dc*d*.62; 
    if kind=="sill": al=np.clip(ss(.5,1.7,n1*.7+n2*.5)*np.exp(-np.abs(vc-W)/.018),0,.27)[...,None]; c=c*(1-al)+np.array([.075,.095,.035])*al
    ro=np.clip(ro+.12*d[...,0],.45,.95); s=np.maximum(np.hypot(nr[...,0],nr[...,1])/.85,1); nr/=s[...,None]; ys,xs=slice(y0-pad,y0-pad+n),slice(x0-pad,x0-pad+k); BUF["base"][ys,xs]=srgb(np.clip(c,0,1)); BUF["orm"][ys,xs]=np.stack([ro*0,ro,ro*0],-1); BUF["n"][ys,xs]=np.concatenate([nr*.5+.5,(np.sqrt(np.clip(1-(nr**2).sum(-1,keepdims=True),.05,1))*.5+.5)],-1)
def frame(q):
    """local frame of a board: long axis, then the two others"""
    c=(q.max(0)+q.min(0))/2; a=np.linalg.svd(q-q.mean(0),full_matrices=False)[2][0]; a=a*np.sign(a[np.argmax(abs(a))]); k=[i for i in range(3) if i!=np.argmax(abs(a)) and (abs(a[i])<.05)]; k=min(k,key=lambda i:np.ptp(q[:,i])); b=np.eye(3)[k]-a*a[k]; b/=np.linalg.norm(b); return np.stack([a,b,np.cross(a,b)])
def board(L,B,C,step=.008,r0=.0032):
    """rounded board around 0: points in its own frame, triangles"""
    k=max(int(L/step),4); u=np.linspace(-L/2,L/2,k+1); cor=[]; na=4
    for sx,sy,a0 in ((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)): cor+=[(sx,sy,np.radians(a0+j*90/(na-1))) for j in range(na)]
    n=len(cor); nz=[gf(rng.normal(size=k+1),s,mode="nearest")*np.sqrt(s)*1.9 for s in (1.2,5,1.2,5,1.2,5,1.2,5)]; X=np.zeros((k+1,n,3))
    for i,(sx,sy,t) in enumerate(cor): q=i//na; r=np.clip(r0*(1+.22*nz[2*q]+.15*nz[2*q+1]),.0012,.0036); X[:,i,0]=u; X[:,i,1]=sx*(B/2-r)+r*np.cos(t); X[:,i,2]=sy*(C/2-r)+r*np.sin(t)
    en=np.minimum(u+L/2,L/2-u); 
    X[0,:,1:]*=.955; X[-1,:,1:]*=.955; X[1,:,0]=-L/2+.0022; X[-2,:,0]=L/2-.0022; i,j=np.meshgrid(np.arange(k),np.arange(n),indexing="ij"); a,b,c,d=i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j; t=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); p=X.reshape(-1,3); m0,m1=len(p),len(p)+1; p=np.concatenate([p,[[-L/2,0,0],[L/2,0,0]]]); jj=np.arange(n); t=np.concatenate([t,np.stack([np.full(n,m0),(jj+1)%n,jj],1),np.stack([np.full(n,m1),k*n+jj,k*n+(jj+1)%n],1)]); return p,t
# ---- all boards: frame, size, picture block
OUT=[]; parts=[(lab==k) for k in range(lab.max()+1)]
for q in parts:
    x=P[q]; Q=frame(x); l=x@Q.T; lo,hi=l.min(0),l.max(0); c=(x.max(0)+x.min(0))/2; win=c[0]<5.12 and .7<c[2]<1.4 and np.ptp(x[:,2])<.7 and abs(c[1]-15.12)<.5; OUT.append(dict(q=q,Q=Q,lo=lo,hi=hi,D=hi-lo,win=win,kind="sill" if win and c[2]<.8 else "trim"))
bx=dict(q=None,Q=np.array([[0,1.,0],[1.,0,0],[0,0,-1.]]),lo=np.array([14.62,5.108,-.799]),hi=np.array([15.62,5.300,-.779]),win=True,kind="board"); bx["D"]=bx["hi"]-bx["lo"]; OUT.append(bx); print("boards",len(OUT),"of the window",sum(o["win"] for o in OUT)); assert sum(o["win"] for o in OUT)==6
VP,VT,VU,VS,VN=[],[],[],[],[]; nv=0
for win,name,px in((True,"YARD_shedwin",.00052),(False,"YARD_shedtrim",.0010)):
    BUF={k:np.full((2048,4096,3),v,np.float32) for k,v in (("base",.6),("orm",.7),("n",.5))}; BUF["n"][...,2]=1; BUF["orm"][...,[0,2]]=0; X,Y,hr=12,12,0; pd=8
    for o in sorted([o for o in OUT if o["win"]==win],key=lambda o:-o["D"][0]):
        L,B,C=o["D"]; I=lambda s:int(round(s/px)); bw=I(L)+2*I(B)+6*pd; one=o['kind']=='board'; bh=(1 if one else 2)*I(B)+2*I(C)+8*pd+8
        if X+bw>4090: X=12; Y+=hr; hr=0
        assert Y+bh<2046 and bw<4090,(name,X,Y,bw,bh); hr=max(hr,bh); o["pos"]=[]; y=Y+pd
        for s,wd in enumerate((C,B,C,B)):
            if one and s==3: o["pos"].append(o["pos"][1]); continue
            paint(BUF,X+pd,y,L,wd,px,o["kind"] if s in(1,3) or o["kind"]!="board" else "trim"); o["pos"].append((X+pd,y)); y+=I(wd)+2*pd
        for s in(0,1): xx=X+I(L)+3*pd+s*(I(B)+2*pd); paint(BUF,xx,Y+pd,B,C,px,"trim",False); o["pos"].append((xx,Y+pd))
        X+=bw
        if win: p,t=board(L,B,C); g=p+o["D"]/2; x=(p+(o["lo"]+o["hi"])/2)@o["Q"]
        else: idx=np.nonzero(o["q"])[0]; re=np.full(len(P),-1); re[idx]=np.arange(len(idx)); t=re[T[o["q"][T[:,0]]]]; x=P[idx]; g=x@o["Q"].T-o["lo"]
        fn=np.cross(x[t[:,1]]-x[t[:,0]],x[t[:,2]]-x[t[:,0]]); 
        if win:
            if ((x[t].mean(1)-x.mean(0))*fn).sum()<0: t=t[:,::-1]; fn=-fn
            n_=np.zeros_like(x); [np.add.at(n_,t[:,k],fn) for k in range(3)]; n_/=np.linalg.norm(n_,axis=1,keepdims=True)+1e-12; nc=n_[t]
            if SG<0: t=t[:,::-1]; nc=nc[:,::-1]
            out=fn
        else: nc=N[o["q"][T[:,0]]]; out=nc.mean(1)
        ln=out@o["Q"].T; ax=np.argmax(abs(ln)*[1,1.0001,1],1); up=ln[np.arange(len(ln)),ax]>0; uv=np.zeros((len(t),3,2)); G3=g[t]
        for s in range(6):
            k=(ax==1)&(up==(s==0)) if s in(0,2) else (ax==2)&(up==(s==1)) if s in(1,3) else (ax==0)&(up==(s==5))
            if not k.any(): continue
            a,b=(G3[k][...,0],G3[k][...,2]) if s in(0,2) else (G3[k][...,0],G3[k][...,1]) if s in(1,3) else (G3[k][...,1],G3[k][...,2]); X0,Y0=o["pos"][s]; uv[k]=np.stack([(X0+a/px)/4096,(Y0+b/px)/2048],-1)
        VP.append(x); VT.append(t+nv); VU.append(uv); VN.append(nc); VS.append(np.full(len(t),0 if win else 1)); nv+=len(x)
    for k,a in BUF.items(): Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(f"{E}tex/{name}_{k}.png")
    print(name,"rows used",Y+hr,"mean",BUF["base"].mean((0,1)).round(2),"s",round(time.time()-t0,1))
f=open(E+"YARD.bin","r+b"); TT=np.concatenate(VT); wr(f,m,np.concatenate(VP),TT,np.concatenate(VN),np.concatenate(VU),np.ones((len(TT),3,4)),np.concatenate(VS).astype(np.int32)); m["nuv"]=1; m["slots"]=[["atlas","YARD_shedwin"],["atlas","YARD_shedtrim"]]; f.close(); t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json"); print("triangles",len(TT),"s",round(time.time()-t0,1))
