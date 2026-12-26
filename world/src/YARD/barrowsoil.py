"""barrowsoil.py [test]: the soil in the wheelbarrow was 502 flat triangles, stood over the tray like folded cardboard (seen 25 Dec 18:50 at 1.5 m). New: a slumped heap on a 6 mm grid from the scanned earth of Mill Road (brown_mud_03, CC0), it ends where it meets the tray. Same mesh name, own picture YARD_earth. test: draws only. picture: makes only the colour sheet again"""
import sys,json,os,shutil,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); from mend_io import wr,F; from scipy.ndimage import map_coordinates as mc,gaussian_filter as gf
E=os.path.abspath(H+"/../../../unreal/export").replace("\\","/")+"/"; TEST="test" in sys.argv; J=json.load(open(E+"YARD.json")); by={m["name"]:m for m in J["meshes"]}; f=open(E+"YARD.bin","rb" if TEST else "r+b")
def rd(n): m=by[n]; f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+np.array(m["at"]); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); N=np.fromfile(f,np.float32,m["nt"]*9).reshape(-1,3,3); return P*F,T,N*[1,-1,1]
def picture():
    """the earth sheet in the brown of the vegetable bed next to it (mean .086 .053 .032 linear, measured in PLANTS_0): the dusty Mill Road earth looked like sandstone in the sun. Relief a third softer"""
    from PIL import Image; I=lambda e_:np.asarray(Image.open(E+f"tex/MILL_earth_{e_}.png").convert("RGB"),np.float32)/255; lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055)
    c=lin(I("base")); g=np.maximum(c.mean(-1,keepdims=True),2e-3); c=np.maximum(c,1e-3); k=(g/g.mean())**.5; k/=k.mean(); hue=(c/g)/(c/g).mean((0,1)); c=np.array([.086,.053,.032])*k*(1+.4*(hue-1)); n=I("n")*2-1; n[...,:2]*=.65; n/=np.linalg.norm(n,axis=-1,keepdims=True)
    Image.fromarray((srgb(c)*255+.5).astype(np.uint8)).save(E+"tex/YARD_earth_base.png",compress_level=1); Image.fromarray(((n*.5+.5)*255+.5).astype(np.uint8)).save(E+"tex/YARD_earth_n.png",compress_level=1); shutil.copyfile(E+"tex/MILL_earth_orm.png",E+"tex/YARD_earth_orm.png"); assert np.isfinite(c).all() and np.isfinite(n).all(); print("picture mean",c.mean((0,1)).round(3),np.percentile(c.mean(-1),[5,50,95]).round(3))
if "picture" in sys.argv: picture(); sys.exit()
Ps,Ts,Ns=rd("YARD_barrow_soil"); P,T,_=rd("YARD_barrow_tray"); g=np.cross(Ps[Ts[:,1]]-Ps[Ts[:,0]],Ps[Ts[:,2]]-Ps[Ts[:,0]]); turn=np.sign((g*Ns.mean(1)).sum(1).mean())
c=Ps.mean(0); ax=np.array([-.45,-.89]); ax/=np.linalg.norm(ax); ay=np.array([-ax[1],ax[0]]); st=.006; u=np.arange(-.50,.50,st); v=np.arange(-.36,.36,st); A,B=np.meshgrid(u,v,indexing="ij"); X=c[0]+A*ax[0]+B*ay[0]; Y=c[1]+A*ax[1]+B*ay[1]
top=np.full(X.shape,-9.)                                                   # inside of the tray, seen from above
for t in T:
    a,b,d=P[t]; q=np.array([[b[0]-a[0],d[0]-a[0]],[b[1]-a[1],d[1]-a[1]]]); de=np.linalg.det(q)
    if abs(de)<1e-9: continue
    box=(X>=min(a[0],b[0],d[0]))&(X<=max(a[0],b[0],d[0]))&(Y>=min(a[1],b[1],d[1]))&(Y<=max(a[1],b[1],d[1]))
    if not box.any(): continue
    s=((X[box]-a[0])*q[1,1]-(Y[box]-a[1])*q[0,1])/de; w=((Y[box]-a[1])*q[0,0]-(X[box]-a[0])*q[1,0])/de; ok=(s>=-1e-6)&(w>=-1e-6)&(s+w<=1+1e-6); z=np.where(ok,a[2]+s*(b[2]-a[2])+w*(d[2]-a[2]),-9); top[box]=np.maximum(top[box],z)
floor=top[top>-5].min(); r=np.random.default_rng(11); nz=lambda s:(lambda a:a/a.std())(gf(r.normal(size=X.shape),s)); h=mc(np.load(H+"/../../../assets/mill/earth_h.npy"),[(Y/1.1*512)%512,(X/1.1*512)%512],order=1,mode="wrap")
lev=c[2]-.010; hp=lambda x,y,sx,sy:np.exp(-(x/sx)**2-(y/sy)**2); Z=lev+.050*hp(A+.07,B-.02,.17,.13)+.018*hp(A-.16,B+.05,.10,.09)-.022*hp(A-.02,B+.13,.09,.07)-.030*np.clip((abs(A)-.22)/.2,0,1)+.0045*nz(7)+.0022*nz(2.6)+(h-.5)*.022      # heap, a dent of the spade, crumbs
from scipy.ndimage import binary_dilation; clod=np.zeros_like(Z)
for _ in range(46): i,j=r.integers(8,X.shape[0]-8),r.integers(8,X.shape[1]-8); R=r.uniform(.007,.019); d=np.hypot(A-A[i,j],(B-B[i,j])*r.uniform(.8,1.25)); clod=np.maximum(clod,np.sqrt(np.clip(R*R-d*d,0,None))*.75)
Z+=clod*(1+.0*Z); vis=(Z>top-.001)&(top>-5); Z=np.where(Z<top,np.maximum(Z,top-.0025),Z); n,k=X.shape; i,j=np.meshgrid(np.arange(n-1),np.arange(k-1),indexing="ij"); i,j=i.ravel(),j.ravel(); a,b,d,e=i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1; V=np.stack([X,Y,Z],-1).reshape(-1,3); T2=np.concatenate([np.stack([a,b,d],1),np.stack([a,d,e],1)]); T2=T2[vis.reshape(-1)[T2].any(1)&(top.reshape(-1)[T2]>-5).all(1)]
fn=np.cross(V[T2[:,1]]-V[T2[:,0]],V[T2[:,2]]-V[T2[:,0]]); 
if fn[:,2].mean()<0: T2=T2[:,::-1]; fn=-fn
vn=np.zeros_like(V); [np.add.at(vn,T2[:,q],fn) for q in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)+1e-12; uv=V[:,:2]/1.1; print("tray floor",round(floor,3),"heap",V[T2.ravel(),2].min().round(3),V[T2.ravel(),2].max().round(3),"old",Ps[:,2].min().round(3),Ps[:,2].max().round(3),"triangles",len(T2),"winding of the export",turn,"area m2",round(np.linalg.norm(fn,axis=1).sum()/2,3))
if TEST:
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt; from matplotlib.colors import LightSource; fig,ax_=plt.subplots(1,2,figsize=(15,6)); Q=np.where(vis,Z,top); Q[top<-5]=np.nan; ax_[0].imshow(LightSource(315,35).hillshade(np.nan_to_num(Q,nan=floor),dx=st,dy=st)); ax_[0].contour(vis,[.5],colors="r",linewidths=.6); o=n//2; ax_[1].plot(u,top[:,k//2],"g",u,np.where(vis,Z,np.nan)[:,k//2],"brown"); ax_[1].plot(v,top[o],"g--",v,np.where(vis,Z,np.nan)[o],"r--"); ax_[1].set_ylim(.1,.5); plt.savefig(H+"/../../../checks/YARD/barrowsoil.png",dpi=70); sys.exit()
w,x=np.unique(T2,return_inverse=True); T2=x.reshape(-1,3); V,vn,uv=V[w],vn[w],uv[w]; T2=T2 if turn>0 else T2[:,::-1]; m=by["YARD_barrow_soil"]; m["slots"]=[["atlas","YARD_earth"]]; m["nuv"]=1; wr(f,m,V,T2,vn[T2],uv[T2],np.ones((len(T2),3,4)),np.zeros(len(T2),np.int32)); f.close()
picture()
t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json"); print("written")
