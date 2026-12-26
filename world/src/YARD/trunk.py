"""trunk.py [look]: the maple's trunk (0 to 2.75 m) again from a photo scan (Poly Haven bark_brown_02, CC0, 1 m x 1 m = just once round the trunk). Fault 53 "grey clay".
The film's trunk gives the smooth shape (axis, girth, lean). On it: root flare, knot hole with a callus ring and the bark flowing round it, the scan's own height as real geometry (2.2 mm), the rest of it as normal picture.
Four pieces of the scan above each other, each turned and every second mirrored, joined along the cheapest cut (Dijkstra), so nothing repeats and no seam shows.
Source is checks/YARD/trunk.npz (the wood mesh as trees.py + mend3.py made it, trunk_probe.py saves it). Writes TREES_maple_bark, TREES_maple_wood without the old trunk and root cones; look = only checks/YARD/trunk_new.npz for trunk_look.py"""
import sys,os,json,time,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from PIL import Image; from scipy.ndimage import gaussian_filter,gaussian_filter1d,map_coordinates,label; import scipy.sparse as sp; from scipy.sparse.csgraph import dijkstra
Image.MAX_IMAGE_PIXELS=None; R="C:/Backyard/"; S=R+"assets/ph/bark_brown_02/bark_brown_02_"; EX=R+"unreal/export/"; rng=np.random.default_rng(5); t0=time.time(); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
Z=np.load(R+"checks/YARD/trunk.npz"); P,T,l=Z["P"],Z["T"],Z["l"]; q=np.argmax(np.bincount(l)); V=P[np.unique(T[l==q])]
NU,Z0,Z1=456,-.20,2.76; HOLE=np.array([-4.167,10.345,1.42]); A=.0155      # A: height of the scan from furrow to ridge
# --- smooth shape of the old trunk
zz=np.arange(Z0,Z1+.02,.02); cx=[]; 
for z in zz: k=abs(V[:,2]-z)<.05; a=np.arctan2(*(V[k,1::-1]-V[k,:2].mean(0)).T); w=1/np.maximum(np.histogram(a,24,(-np.pi,np.pi))[0],1)[np.clip(((a+np.pi)/2/np.pi*24).astype(int),0,23)]; cx.append((V[k,:2]*w[:,None]).sum(0)/w.sum())
cx=gaussian_filter1d(np.array(cx),4,axis=0,mode="nearest"); cen=lambda z:np.stack([np.interp(z,zz,cx[:,i]) for i in (0,1)],-1)
d=V[:,:2]-cen(V[:,2]); th=np.arctan2(d[:,1],d[:,0]); r=np.hypot(*d.T); ok=np.linalg.norm(V-HOLE,axis=1)>.14; nt_,nz_=96,len(zz); W=np.zeros((nz_,nt_)); Rr=W.copy(); i=np.clip(np.round((V[:,2]-Z0)/.02).astype(int),0,nz_-1); j=((th+np.pi)/2/np.pi*nt_).astype(int)%nt_; np.add.at(W,(i[ok],j[ok]),1); np.add.at(Rr,(i[ok],j[ok]),r[ok])
f=lambda x:gaussian_filter1d(gaussian_filter1d(x,5.,axis=1,mode="wrap"),3.,axis=0,mode="nearest"); env=f(Rr)/np.maximum(f(W),1e-6)
def radius(t,z): return map_coordinates(np.c_[env,env[:,:1]],[np.clip((z-Z0)/.02,0,nz_-1),((t+np.pi)/2/np.pi*nt_-.5)%nt_],order=1,mode="nearest")
# --- grid
z=np.arange(Z0,Z1,.0024); NZ=len(z); t=np.arange(NU+1)/NU*2*np.pi-np.pi; TT,ZZ=np.meshgrid(t,z); r0=radius(TT,ZZ)
LOB=[(-2.78,.19,.165,.44),(-1.70,.15,.115,.26),(-.93,.21,.175,.52),(.22,.14,.10,.24),(1.18,.20,.17,.40),(2.12,.16,.13,.33)]      # roots: direction, half width, how far out at the ground, how high up they begin
u0=ss(.46,-.06,ZZ)**1.7; k_=lambda h:np.clip((h-ZZ)/(h+.03),0,1.35)**2.3; lob=sum(a*k_(h)*np.exp(-(np.angle(np.exp(1j*(TT-c-.35*(ZZ-.1)*np.sin(c*7)))))**2/(2*(w*(1+.25*u0))**2)) for c,w,a,h in LOB); r0=r0*(1-.26*ss(.42,-.02,ZZ))+lob+.010*u0*np.sin(TT*13+ZZ*9)
r0+=.0035*(np.sin(TT*3+ZZ*2.1)+np.sin(TT*5-ZZ*3.3+1.7)*.7)*ss(2.7,2.2,ZZ)
# --- knot hole
hc=HOLE[:2]-cen(np.array([HOLE[2]]))[0]; ht=np.arctan2(hc[1],hc[0]); rh=.148; X=np.angle(np.exp(1j*(TT-ht)))*rh; Y=ZZ-HOLE[2]; an=np.arctan2(Y,X); a_=.040*(1+.10*np.sin(2*an+.6)+.07*np.sin(3*an+2.)+.035*np.sin(7*an)); ry=Y/1.28; rho=np.hypot(X,ry); q_=np.maximum(rho,a_*1.0); fa=np.exp(-(rho/.17)**2)+0; X2=X-X*(a_/q_)**2*np.where(rho<.30,1-ss(.16,.30,rho),0); Y2=Y+Y*(a_/q_)**2*.5*np.where(rho<.30,1-ss(.16,.30,rho),0)      # the grain opens round the hole like water round a stone
inside=ss(1.02,.86,rho/a_); callus=np.exp(-((rho/a_-1.32)/.36)**2)*(1-inside); depth=.085*ss(1.,.35,rho/a_)*(1+.25*np.sin(an*2+1))
sU=TT/2/np.pi+(X2-X)/(2*np.pi*rh); arc=np.r_[0,np.cumsum(np.hypot(np.diff(r0,axis=0).mean(1),np.diff(z)))]; sV=arc[:,None]+(Y2-Y)
# --- the scan, 2 mm
g=lambda n,m="L":Image.open(S+n); D=np.asarray(g("Displacement_4k.png").convert("RGBA"),np.float32)[...,0]/255
fb_=EX+"tex/YARD_trunk_base.png"; B=np.asarray((Image.open(fb_) if os.path.exists(fb_) else g("Diffuse_4k.jpg")).convert("L"),np.float32)/255; sm=lambda im,s:gaussian_filter(im,s,mode="wrap"); px=4096
D=sm(D,1.5); D=D-sm(D[::4,::4],256*.09).repeat(4,0).repeat(4,1); p1,p9=np.percentile(D,[1,99]); D=np.clip((D-p1)/(p9-p1),-.05,1.08); Dg=sm(D,4.6); print("scan height std",D.std().round(3),"kept in the geometry",round(1-((D-Dg)**2).mean()/D.var(),3)); Bs=sm(B,6)
smp=lambda im,u,v:map_coordinates(im,[((1-v)%1)*px-.5,(u%1)*px-.5],order=1,mode="grid-wrap")
SEC=[(0.00,.10,1),(.66,.62,-1),(1.40,.95,1),(2.13,.55,-1)]; OV=.17; TOP=arc[-1]; shU=[.0,.41,.23,.77]
tc=lambda k:(SEC[k][2]*(sU+shU[k]),SEC[k][1]+sV-SEC[k][0]+OV); lab=np.zeros((NZ-1,NU),np.int8)      # one number per quad
C=[tc(k) for k in range(4)]; Hk=[smp(Dg,*c) for c in C]; Bk=[smp(Bs,*c) for c in C]
for k in range(1,4):
    a,b=np.searchsorted(arc,[SEC[k][0]-OV/2,SEC[k][0]+OV/2]); co=(abs(Hk[k]-Hk[k-1])*1.0+abs(Bk[k]-Bk[k-1])*1.6)[a:b,:NU]; co=gaussian_filter(co,1,mode=("nearest","wrap"))**1.5+.004; co[[0,1,-2,-1]]+=1; h,w=co.shape; c3=np.concatenate([co]*3,1); n=c3.size; I=np.arange(n).reshape(c3.shape); e=[]
    for A_,B_,m in ((I[:,:-1],I[:,1:],1.),(I[:-1],I[1:],1.),(I[:-1,:-1],I[1:,1:],1.41),(I[1:,:-1],I[:-1,1:],1.41)): e.append((A_.ravel(),B_.ravel(),(c3.ravel()[A_]+c3.ravel()[B_]).ravel()*m))
    x,y,v=[np.concatenate(o) for o in zip(*e)]; G=sp.coo_matrix((np.r_[v,v],(np.r_[x,y],np.r_[y,x])),shape=(n+1,n+1)).tolil() if 0 else sp.csr_matrix((np.r_[v,v],(np.r_[x,y],np.r_[y,x])),shape=(n,n)); ds,pr=dijkstra(G,indices=int(I[h//2,0]),return_predecessors=True); p=int(I[h//2,-1]); wall=np.zeros(c3.shape,bool)
    while p>=0: wall.ravel()[p]=1; p=pr[p]
    mid=wall[:,w:2*w]; wp=np.r_[np.zeros((1,3*w),bool),wall,np.zeros((1,3*w),bool)]; L_,_=label(~wp); up=(L_==L_[-1,w])[1:-1,w:2*w]; lab[b:]=k; lab[a:b]=np.where(up,k,lab[a:b]); print("cut",k,"rows",np.nonzero(mid.any(1))[0][[0,-1]]*2.4,"mm, share of new",up.mean().round(2),"cost",round(float(ds[int(I[h//2,-1])]/w/3),4))
# height at the points = mean of the quads around it
w4=np.zeros((4,NZ,NU+1)); 
for k in range(4): m=(lab==k).astype(float); m=np.c_[m[:,-1:],m,m[:,:1]]; m=np.r_[m[:1],m,m[-1:]]; w4[k]=(m[:-1,:-1]+m[1:,:-1]+m[:-1,1:]+m[1:,1:])/4
Hm=sum(w4[k]*Hk[k] for k in range(4)); amp=A*(1-.50*np.exp(-((rho/a_-1.1)/.30)**2))*(1-.6*inside)*(1+.25*u0)*(1-.35*ss(2.2,2.75,ZZ))
wood=inside*(np.sin(X*900+Y*40)*.0012+np.sin(X*2300+7*Y)*.0006); rr=r0+(Hm-.55)*amp+.013*callus-depth*1.+wood; rr[:,-1]=rr[:,0]
c=cen(z); Q=np.stack([c[:,None,0]+rr*np.cos(TT),c[:,None,1]+rr*np.sin(TT),ZZ],-1)
# --- triangles; the last column is the first (uv per corner)
vid=(np.arange(NZ)[:,None]*NU+np.arange(NU+1)%NU); a,b,c_,d_=vid[:-1,:-1],vid[:-1,1:],vid[1:,1:],vid[1:,:-1]; T2=np.concatenate([np.stack([a,b,c_],-1).reshape(-1,3),np.stack([a,c_,d_],-1).reshape(-1,3)]); PP=Q[:,:-1].reshape(-1,3)
uk=np.stack([np.stack(c,-1) for c in C]); ii,jj=np.meshgrid(np.arange(NZ-1),np.arange(NU),indexing="ij"); co=lambda di,dj:uk[lab,ii+di,jj+dj]; ua,ub,uc,ud=co(0,0),co(0,1),co(1,1),co(1,0); UV=np.concatenate([np.stack([ua,ub,uc],-2).reshape(-1,3,2),np.stack([ua,uc,ud],-2).reshape(-1,3,2)]).astype(np.float32)
import bywrite as WB; N=WB.normals(PP,T2)
# colour: r soil splash and damp at the foot, g how green moss may be, b bare old wood in the hole, a hollow (light from the sides)
fb=lambda s,e:gaussian_filter(np.random.default_rng(e).normal(size=(NZ,NU)),(s/.0024,s/.0022),mode=("nearest","wrap")); nz=lambda s,e:(lambda x:x/x.std())(fb(s,e)); n1,n2=nz(.09,1),nz(.03,2); sun=np.array([-.434,.695]); sh=-(np.cos(TT)*sun[0]+np.sin(TT)*sun[1])/np.hypot(*sun)
moss=np.clip(.10+.50*ss(-.2,.9,sh[:,:-1]+.25*n1)+.45*ss(.7,.0,ZZ[:,:-1]+.12*n1),0,1)*np.clip(1+.25*n2,0,1.3); foot=np.clip(ss(.20,-.06,ZZ[:,:-1]+.03*n1+.012*n2),0,1); hol=np.clip(1-(gaussian_filter(rr[:,:-1],(6,6),mode=("nearest","wrap"))-rr[:,:-1])/.012,0.25,1)*(1-.75*ss(1.05,.6,(rho/a_)[:,:-1]))
CO=np.stack([foot,np.clip(moss,0,1),inside[:,:-1],np.clip(hol,0,1)],-1).reshape(-1,4); print("points",len(PP),"triangles",len(T2),"r at .0/.1/1.0 m",[round(float(rr[np.argmin(abs(z-v))].mean()),3) for v in (0,.1,1.)],"s",round(time.time()-t0))
np.savez(R+"checks/YARD/trunk_new.npz",P=PP,T=T2,N=N,UV=UV,C=CO)
# --- pictures: what the geometry does not carry. slopes of the scan minus its own soft part
fo=EX+"tex/YARD_trunk_n.png"
if not os.path.exists(fo) or "pics" in sys.argv:
    n=np.asarray(g("nor_dx_4k.jpg").convert("RGB"),np.float32)/127.5-1; s=n[...,:2]/np.maximum(n[...,2:],.15); s-=np.stack([sm(s[...,i],7.) for i in (0,1)],-1); o=np.dstack([s,np.ones(s.shape[:2])]); o/=np.linalg.norm(o,axis=2,keepdims=True); Image.fromarray(np.uint8(np.clip(o*127.5+127.5,0,255))).save(fo)
    li=lambda x:np.where(x<=.04045,x/12.92,((x+.055)/1.055)**2.4); e=lambda x:np.where(x<=.0031308,x*12.92,1.055*np.maximum(x,1e-6)**(1/2.4)-.055); c=li(np.asarray(g("Diffuse_4k.jpg").convert("RGB"),np.float32)/255); lo=np.stack([sm(sm(c[::8,::8,i],1),512*.045) for i in range(3)],-1); k=(lo.mean((0,1))/lo)**.88; k=np.stack([np.asarray(Image.fromarray(np.pad(k[...,i],1,mode="wrap").astype(np.float32)).resize((4112,4112),2))[8:-8,8:-8] for i in range(3)],-1); Image.fromarray(np.uint8(np.clip(e(c*k),0,1)*255+.5)).save(EX+"tex/YARD_trunk_base.png")
    arm=np.asarray(g("arm_4k.jpg").convert("RGB").resize((2048,2048),3)); Image.fromarray(np.dstack([arm[...,0],arm[...,1],np.uint8(np.clip(D,0,1)[::2,::2]*255)])).save(EX+"tex/YARD_trunk_orm.png"); print("pictures")
if "look" in sys.argv: sys.exit()
# --- into the export
sys.path.insert(0,H); J=json.load(open(EX+"TREES.json")); f=open(EX+"TREES.bin","rb"); g2=open(EX+"TREES.new","wb"); F=np.array([.01,-.01,.01]); L=[]
for m in J["meshes"]:
    if m["name"]=="TREES_maple_bark": continue
    nv,nt,nuv=m["nv"],m["nt"],m.get("nuv",1); f.seek(m["off"]); m["off"]=g2.tell(); L.append(m)
    if m["name"]!="TREES_maple_wood" or J.get("trunk"): g2.write(f.read(nv*12+nt*(12+36+nuv*24+48+4))); continue
    rd=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s); p=rd((nv,3)); t_=rd((nt,3),np.int32); ar=[rd((nt,3,3))]+[rd((nt,3,2)) for _ in range(nuv)]+[rd((nt,3,4))]; s_=rd((nt,),np.int32); zf=(p[:,2]+m["at"][2])*.01; bad=[k for k in range(l.max()+1) if k==q or (zf[T[l==k]].max()<0 and (l==k).sum()>200)]; k=~np.isin(l,bad); print("old trunk and roots out:",(~k).sum(),"triangles, pieces",len(bad)); uq,i=np.unique(t_[k],return_inverse=True); p=p[uq]; m["nv"],m["nt"]=len(p),int(k.sum())
    for a in [p,i.reshape(-1,3).astype(np.int32)]+[x[k] for x in ar]+[s_[k]]: g2.write(np.ascontiguousarray(a).tobytes())
m=dict(name="TREES_maple_bark",nv=len(PP),nt=len(T2),off=g2.tell(),slots=[["bark","trunk"]],cscale=1,size=np.ptp(PP,axis=0).tolist(),nocol=True,opt=dict(col=0)); at=(PP.min(0)+PP.max(0))/2; m["at"]=(at/F).tolist(); w=lambda a,t=np.float32:g2.write(np.ascontiguousarray(a,dtype=t).tobytes()); w((PP-at)/F); w(T2,np.int32); w(N[T2]*[1,-1,1]); w(UV*[1,-1]+[0,1]); w(CO[T2]); w(np.zeros(len(T2)),np.int32); L.append(m); f.close(); g2.close(); os.replace(EX+"TREES.new",EX+"TREES.bin"); J["meshes"]=L; J["trunk"]=1; json.dump(J,open(EX+"TREES.json","w")); print("written, s",round(time.time()-t0))
