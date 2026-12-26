"""sheet_wood.py: picture MILL_timber (4096x2048 at .73 mm = 2.99 x 1.495 m, u = along the grain, wraps in u): old grey timber for rails, posts, boards and sawn ends. From rough_wood and wood_planks_grey (Poly Haven, CC0).
v in metres: 0..75 rails (two bands of .375, lichen in the middle of each = upper side) | .75..1.22 posts, foot at u=0 and u=1.495, damp and green below | 1.225..1.365 two grey boards one after the other | 1.375..1.49 sawn ends, 24 patches of 12 cm"""
import numpy as np,os,sys; from PIL import Image; from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
H=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); R=H+"/../../../../"; E=R+"unreal/export/tex/MILL_timber_"; PX=.00073; W,Hh=4096,2048; r=np.random.default_rng(3)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:a*(1-k)+b*k
def rd(n,k): return np.asarray(Image.open(R+f"assets/ph/{n}/{n}_{k}_2k.jpg").convert("RGB"),np.float32)/255
def load(n):
    c,no,ro=lin(rd(n,"Diffuse")),rd(n,"nor_dx")*2-1,rd(n,"Rough")[...,0]; q=lambda a:np.rot90(a).copy(); no=q(no); return q(c),np.stack([no[...,1],-no[...,0]],-1),q(ro)      # grain from upright to lying: picture turned, slopes turned with it (as in shedwood.py)
def nz(sh,su,sv): a=gf(r.normal(size=sh),(sv/PX,su/PX),mode="wrap"); return (a-a.mean())/a.std()
c0,n0,r0=load("rough_wood"); g=lambda A,y0,h,x0:np.take(np.take(A,np.arange(y0,y0+h)%2048,0),np.arange(x0,x0+2048)%2048,1)
def band(y,h):
    """h points high, 4096 long: two different places of the scan, faded into one another over 12 cm"""
    y1=y+int(r.integers(500,1500)); a=[np.concatenate([g(A,y,h,0),g(A,y1,h,700)],1) for A in(c0,n0,r0)]; b=[np.concatenate([g(A,y1,h,700),g(A,y,h,0)],1) for A in(c0,n0,r0)]; f=160; x=np.arange(W); d=np.minimum(np.minimum(x,W-x),abs(x-2048)); w=np.clip(.5+d/f,0,1)[None]; w=ss(0,1,w); return [mix(q,p,w[...,None] if p.ndim==3 else w) for p,q in zip(a,b)]
B=np.zeros((Hh,W,3),np.float32); N=np.zeros((Hh,W,2),np.float32); O=np.full((Hh,W),.85,np.float32)
def put(y,h,c,n,q): B[y:y+h],N[y:y+h],O[y:y+h]=c,n,q
sh=lambda h:(h,W); v0=lambda h:np.mgrid[0:h,0:W]
# rails
for k in(0,1):
    y,h=k*512,512; c,n,q=band(300+k*900,h); a1,a2,a3=nz(sh(h),.10,.05),nz(sh(h),.012,.008),nz(sh(h),.0025,.002); up=np.exp(-((np.arange(h)-256)/95.)**2)[:,None]
    c=c*(1+.10*a1[...,None]); d=1-up; c=c*mix(np.array([1.,1,1]),np.array([.80,.74,.66]),(ss(.2,1,d)*.6)[...,None])
    li=ss(1.0,1.6,a1*.55+a2*.45+a3*.45+up*.9-.45); c=mix(c,np.array([.33,.36,.27])*(1+.18*a3[...,None]),(li*.72)[...,None]); q=mix(q,.95,li); gy,gx=np.gradient(gf(li,1.)*.0009,PX); n=n-np.stack([gx,gy],-1).clip(-.5,.5)*.8
    mo=ss(1.5,1.9,nz(sh(h),.06,.03)*.7+a2*.5+up*.9-.4); c=mix(c,np.array([.062,.082,.022])*(1+.3*a3[...,None]),(mo*.85)[...,None]); put(y,h,c,n,q)
# posts
y,h=1024,644; c,n,q=band(1500,h); _,u=v0(h); u=(u%2048)*PX; a1,a2,a3=nz(sh(h),.07,.04),nz(sh(h),.010,.006),nz(sh(h),.0025,.002); w=ss(.42,.02,u+.07*a1+.02*a2); al=ss(.75,.12,u+.10*a1+.05*a2)*ss(-.6,1.1,a2+.6*a1)
c=c*(1+.08*a1[...,None]); c=c*mix(np.ones(3),np.array([.50,.44,.36]),w[...,None]); c=mix(c,np.array([.095,.115,.045])*(1+.2*a3[...,None]),(al*.62)[...,None]); q=np.clip(q+.05*al-.10*w,.5,.97); so=ss(.10,.0,u+.03*a2); c=mix(c,np.array([.072,.055,.038]),(so*.8)[...,None])
li=ss(1.05,1.65,a1*.6+a2*.45+a3*.45+ss(.8,1.45,u)*.5-.2); c=mix(c,np.array([.33,.36,.27])*(1+.18*a3[...,None]),(li*.68)[...,None]); put(y,h,c,n,q)
# boards: the first four planks of the grey scan, light enough for wood that dries in the sun
cp,np_,rp=load("wood_planks_grey"); G=[0,295,412,821,1231,1640]; y,h=1678,192; k=0; tgt=c0.mean((0,1))*[.95,.97,1.]; cp=cp*(tgt/cp.mean((0,1)))**.8
print("mean colour of the grey timber",c0.mean((0,1)).round(3)); m=cp.mean((1,2)); dk=gf(m,12)-m; gp=[j for j in range(20,2030) if dk[j]>.02 and dk[j]==dk[max(j-80,0):j+81].max()]; print("gaps",gp)
a=[(gp[i],gp[i+1]) for i in range(len(gp)-1) if gp[i+1]-gp[i]>300]; f=lambda A,i:np.stack([mc(A[...,z] if A.ndim==3 else A,np.meshgrid(np.linspace(a[i][0]+9,a[i][1]-9,h),np.arange(2048),indexing="ij"),order=1) for z in range(A.shape[2] if A.ndim==3 else 1)],-1)
j=[0,1%len(a)]; put(y,h,np.concatenate([f(cp,i) for i in j],1),np.concatenate([f(np_,i) for i in j],1),np.concatenate([f(rp,i)[...,0] for i in j],1))
# sawn ends: rings, cracks from the heart, grey skin
y,s=1880,164; 
for k in range(24):
    yy,xx=np.mgrid[0:s,0:s]*PX-.06; cx,cy=r.uniform(-.03,.03,2); q=np.hypot((xx-cx)*r.uniform(.85,1.15),yy-cy); t=np.arctan2(yy-cy,xx-cx); q=q+.0015*np.sin(3*t+k)+gf(r.normal(size=(s,s)),6)*.004; ring=(q/.0034)%1; c=np.array([.20,.170,.135])*(1+.55*(ring-.5))[...,None]; cr=np.zeros((s,s))
    for _ in range(int(r.integers(3,7))): t0=r.uniform(-np.pi,np.pi); d=abs(((t-t0+.10*np.sin(q*90+k)+np.pi)%(2*np.pi)-np.pi))*q; ln=r.uniform(.03,.075); cr=np.maximum(cr,ss(.0011*(1.3-q/ln).clip(.1,2),.0002,d)*(q<ln)*(q>.004))
    fi=gf(r.normal(size=(s,s)),.8); c=c*(1+.10*fi/fi.std())[...,None]*(1-.82*cr[...,None]); hh=gf(ring*.0002-cr*.0012,.7); gy,gx=np.gradient(hh,PX); x=k*(s+6)+3; B[y:y+s,x:x+s],N[y:y+s,x:x+s],O[y:y+s,x:x+s]=c,-np.stack([gx,gy],-1).clip(-.6,.6),.92
l=np.maximum(np.hypot(N[...,0],N[...,1])/.85,1); N/=l[...,None]; z=np.sqrt(np.clip(1-(N**2).sum(-1),.05,1)); sv=lambda a,k:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(E+k+".png")
sv(srgb(B),"base"); sv(np.stack([O*0,O,O*0],-1),"orm"); sv(np.stack([N[...,0]*.5+.5,N[...,1]*.5+.5,z*.5+.5],-1),"n"); Image.fromarray((srgb(B)*255).clip(0,255).astype(np.uint8)).resize((1800,900)).save(sys.argv[1],quality=90)
