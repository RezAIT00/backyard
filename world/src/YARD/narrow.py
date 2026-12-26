"""narrow.py [test]: the baked pictures of the fences are smeared across every narrow side (WORLD's fault 17, "bar code"): the film projects the wood straight through the board.
Here the wood of the broad side runs on around the edge: a point of a narrow side takes the texel of the neighbouring broad side that lies as far behind the edge as itself. Colour, roughness, relief.
Cut ends (fault 13, white dots along the fence top) get weathered end grain, .45 of the board's own brightness, and the last 2 cm under them are darker. Works in unreal/export/tex in place, old texels in %TEMP%/narrow_old_*.npz. Flag "narrow" in the json"""
import sys,os,json,time,numpy as np,cv2; from PIL import Image; from scipy.ndimage import distance_transform_edt as edt
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP; Image.MAX_IMAGE_PIXELS=None; E=FP.E; X_=E+"tex/"; TEST="test" in sys.argv; t0=time.time(); rng=np.random.default_rng(5)
WOOD=dict(YARD=["YARD_fence_left","YARD_fence_rear","YARD_fence_right","YARD_gap_right","YARD_shed_trim","YARD_shed_boards"],YARDGATE=["YARD_sidegate_gate","YARD_sidegate","YARD_fence_front"])
ONLY=[x[5:].split(",") for x in sys.argv if x.startswith("only=")]
if ONLY: WOOD=dict(YARD=ONLY[0])      # only=YARD_wash_post,... : single things later
def raster(uv,shape,ids):
    """triangle number per texel, uv (n,3,2) in pixels"""
    M=np.full(shape,-1,np.int32); q=np.round((uv-.5)*256).astype(np.int32)
    for i in ids: cv2.fillConvexPoly(M,q[i],int(i),8,8)
    return M
def bary(p,t):
    a,b,c=t[:,0],t[:,1],t[:,2]; d=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); d=np.where(abs(d)<1e-9,1e-9,d); u=((b[:,1]-c[:,1])*(p[:,0]-c[:,0])+(c[:,0]-b[:,0])*(p[:,1]-c[:,1]))/d; v=((c[:,1]-a[:,1])*(p[:,0]-c[:,0])+(a[:,0]-c[:,0])*(p[:,1]-c[:,1]))/d; return np.stack([u,v,1-u-v],1)
def frame(V,n,ar):
    """grain axis and the two side directions of one piece"""
    c=V.reshape(-1,3).mean(0); a=np.linalg.eigh(np.cov((V.reshape(-1,3)-c).T))[1][:,2]; m=n-a*(n@a)[:,None]; k=np.linalg.norm(m,axis=1)>.7; h=np.cross(a,[0,0,1.]) if abs(a[2])<.8 else np.cross(a,[1.,0,0]); h/=np.linalg.norm(h); g=np.cross(a,h); th=np.arctan2(m[k]@g,m[k]@h); z=np.exp(4j*th)@ar[k]; w=np.angle(z)/4; return c,a,h*np.cos(w)+g*np.sin(w),-h*np.sin(w)+g*np.cos(w)
def smp(I,p):
    """bilinear, p in pixels"""
    q=p.astype(np.float32); o=np.empty((len(q),I.shape[2]),np.float32)
    for s in range(0,len(q),30000): b=q[s:s+30000]-.5; o[s:s+30000]=cv2.remap(I,b[:,0].reshape(-1,1),b[:,1].reshape(-1,1),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE).reshape(-1,I.shape[2])
    return o
for A in WOOD:
    J=json.load(open(E+A+".json")); f=open(E+A+".bin","rb"); R={}
    if J.get("narrow") and not TEST and not ONLY: print(A,"done before"); continue
    for m in J["meshes"]:
        if m["name"] in WOOD[A]: R.setdefault(m["slots"][0][1],[]).append(m)
    for tex,ms in R.items():
        if TEST and not ONLY and tex!="YARD_1": continue
        im={k:np.asarray(Image.open(f"{X_}{tex}_{k}.png").convert("RGB")) for k in ("base","n","orm")}; S=im["base"].shape[0]; sc={k:v.shape[0]/S for k,v in im.items()}; new={k:v.copy() for k,v in im.items()}; done=np.zeros((S,S),bool); cov=np.zeros((S,S),bool); st=np.zeros(4)
        for m in ms:
            P,T,N,U,C=FP.read(f,m); lt=FP.pieces(P,T); X=P[T].astype(float); n=N.mean(1); n/=np.linalg.norm(n,axis=1,keepdims=True); ar=np.linalg.norm(np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]),axis=1)/2; uv=(U*S).astype(float); ID=raster(uv,(S,S),range(len(T))); cov|=ID>=0; yy,xx=np.nonzero(ID>=0); ids=ID[yy,xx]; o=np.argsort(ids,kind="stable"); yy,xx,ids=yy[o],xx[o],ids[o]; start=np.searchsorted(ids,np.arange(len(T)+1)); del ID
            G=im["base"].astype(np.float32).mean(2)/255
            for q in range(lt.max()+1):
                tr=np.nonzero(lt==q)[0]; V=X[tr]
                if ar[tr].sum()<150 or np.ptp(V.reshape(-1,3),axis=0).max()<25: continue
                c,a,h,g=frame(V,n[tr],ar[tr]); D=np.stack([a,-a,h,-h,g,-g]); k=np.argmax(n[tr]@D.T+[-.15,-.15,0,0,0,0],1); L=(V-c)@np.stack([a,h,g],1); px=[]; 
                for t_ in tr: px.append(np.arange(start[t_],start[t_+1]))
                ln=np.array([len(z) for z in px]); px=np.concatenate(px); w_=np.repeat(np.arange(len(tr)),ln); pp=np.stack([xx[px]+.5,yy[px]+.5],1); B=np.clip(bary(pp,uv[tr][w_]),-.3,1.3); loc=(B[:,:,None]*L[w_]).sum(1); face=k[w_]      # grain, h, g coordinate (cm) of every texel of this piece
                # smeared? the picture changes more along the grain than across it
                sm=[False]*6
                for d in range(2,6):
                    z=np.nonzero(face==d)[0]
                    if len(z)<200: continue
                    z=z[rng.integers(0,len(z),1500)]; e1,e2=L[w_[z],1]-L[w_[z],0],L[w_[z],2]-L[w_[z],0]; u1,u2=uv[tr][w_[z],1]-uv[tr][w_[z],0],uv[tr][w_[z],2]-uv[tr][w_[z],0]; o_=1 if d>3 else 2; M=np.stack([e1[:,[0,o_]],e2[:,[0,o_]]],2); Mi=np.linalg.pinv(M); ta=Mi[:,0,0:1]*u1+Mi[:,1,0:1]*u2; tb=Mi[:,0,1:2]*u1+Mi[:,1,1:2]*u2      # texels per cm along, across
                    f0=pp[z]; v=lambda p:smp(G[...,None],p)[:,0]; s_=.22; da=abs(v(f0+ta*s_)-v(f0-ta*s_)).mean(); db=abs(v(f0+tb*s_)-v(f0-tb*s_)).mean(); sm[d]=bool(da>db*1.05)
                wd={d:np.ptp(np.percentile(L[:,:,2 if d<4 else 1],[2,98])) for d in range(2,6)}      # how wide each side is
                for d in range(2,6): sm[d]=True if wd[d]<.6*wd[4 if d<4 else 2] else (False if wd[d]>1.66*wd[4 if d<4 else 2] else sm[d])      # a narrow side is always smeared, a broad one never, a square post is asked
                good=[d for d in range(2,6) if not sm[d] and (face==d).sum()>200]
                if not good: st[2]+=1; continue
                # a picture-to-texel map of every good side: 1 mm raster in (grain, across)
                mp={}
                for d in good:
                    z=tr[k==d]; l=L[k==d]; o_=1 if d>3 else 2; r=l[:,:,[0,o_]]; lo=r.min((0,1))-.1; sh=np.ceil((r.max((0,1))-lo)*10).astype(int)+2; I=raster((r-lo)*10,(sh[1],sh[0]),range(len(z))); ix=edt(I<0,return_distances=False,return_indices=True); mp[d]=(lo,I[ix[0],ix[1]],(r-lo)*10,uv[z],o_)
                def source(d,s,y):      # never outside the wood: beyond its island the picture is black
                    """texel position on side d for grain s and across y, with the texel directions along and across there"""
                    lo,I,r,u,_=mp[d]; p=np.stack([(s-lo[0])*10,(y-lo[1])*10],1); p=np.clip(p,.5,np.array(I.shape[::-1])-1.5); i=I[p[:,1].astype(int),p[:,0].astype(int)]; b0=bary(p,r[i]); source.out=((b0<-.25)|(b0>1.25)).any(1).mean(); b=np.clip(b0,.02,1); b/=b.sum(1,keepdims=True);  e=np.stack([r[i,1]-r[i,0],r[i,2]-r[i,0]],2)/10; Mi=np.linalg.pinv(e); u1,u2=u[i,1]-u[i,0],u[i,2]-u[i,0]; return (b[:,:,None]*u[i]).sum(1),Mi[:,0,0:1]*u1+Mi[:,1,0:1]*u2,Mi[:,0,1:2]*u1+Mi[:,1,1:2]*u2
                un=lambda t:t/np.maximum(np.linalg.norm(t,axis=1,keepdims=True),1e-9)
                for d in range(2,6):
                    if not sm[d]: continue
                    z=np.nonzero(face==d)[0]
                    if not len(z): continue
                    o_=1 if d>3 else 2; other=3-o_; sg=1 if d%2==0 else -1; nb=[e for e in good if (e>3)!=(d>3)]      # broad sides next to this one, one of them: from both sides the wood looks like a butterfly
                    if not nb: st[2]+=1; continue
                    pick=(q+d)%len(nb)
                    y=loc[z,o_]; yl,yh=np.percentile(y,[.5,99.5]); xe=loc[z,other]*sg; col={k_:0. for k_ in im}; ws=0.; e1,e2=L[w_[z],1]-L[w_[z],0],L[w_[z],2]-L[w_[z],0]; u1,u2=uv[tr][w_[z],1]-uv[tr][w_[z],0],uv[tr][w_[z],2]-uv[tr][w_[z],0]; Mi=np.linalg.pinv(np.stack([e1[:,[0,o_]],e2[:,[0,o_]]],2)); ta=un(Mi[:,0,0:1]*u1+Mi[:,1,0:1]*u2); tb=un(Mi[:,0,1:2]*u1+Mi[:,1,1:2]*u2)
                    def miss(e):
                        es=1 if e%2==0 else -1; dist=np.clip((yh-y) if es>0 else (y-yl),0,None); source(e,loc[z,0],sg*(xe-dist-.05)); return source.out
                    if len(nb)>1 and miss(nb[pick])>.04: pick=int(np.argmin([miss(e) for e in nb]))      # the side that reaches far enough
                    nb=[nb[pick]]
                    for e in nb:
                        es=1 if e%2==0 else -1; dist=np.clip((yh-y) if es>0 else (y-yl),0,None); wt=np.ones(len(z)) if len(nb)==1 else np.clip(.5+(((yh-yl)/2-dist)/max(yh-yl,.1))*3,0,1); ps,sa,sb=source(e,loc[z,0],sg*(xe-dist-.05) if m["name"]!="YARD_wash_post" else 4.5-(4.6-abs(dist%9.2-4.6))); sa,sb=un(sa),un(sb)
                        for k_ in im:
                            v=smp(im[k_] if im[k_].dtype==np.float32 else im[k_],ps*sc[k_])
                            if k_=="n": w=v/127.5-1; w[:,1]*=-1; al,ac=(w[:,:2]*sa).sum(1),(w[:,:2]*sb).sum(1)*(-sg*es); xy=al[:,None]*ta+ac[:,None]*tb; v=np.c_[xy[:,0],-xy[:,1],np.sqrt(np.clip(1-(xy**2).sum(1),.05,1))]      # OpenGL picture: green points against v
                            col[k_]=col[k_]+v*wt[:,None]
                        ws=ws+wt
                    yi,xi=yy[px[z]],xx[px[z]]; done[yi,xi]=1; st[0]+=len(z)
                    for k_ in im:
                        v=col[k_]/ws[:,None]
                        if k_=="n": v=(v/np.linalg.norm(v,axis=1,keepdims=True)+1)*127.5
                        new[k_][(yi*sc[k_]).astype(int),(xi*sc[k_]).astype(int)]=np.clip(v+.5,0,255).astype(np.uint8)
                # cut ends
                z=np.nonzero(face<2)[0]; mean=np.concatenate([im["base"][yy[px[face==d]][::97],xx[px[face==d]][::97]] for d in good]).astype(float).mean(0); lin=(mean/255)**2.2
                if len(z):
                    cx,cy=rng.uniform(-9,9,2); r=np.hypot(loc[z,1]-cx,loc[z,2]-cy)+.12*np.sin(loc[z,1]*1.7+q)+.12*np.sin(loc[z,2]*2.3+2*q); th=np.arctan2(loc[z,1]-cx,loc[z,2]-cy); gr=.86+.09*np.sin(r*6.283/.62+.9*np.sin(r*1.9))+.08*np.sin(loc[z,1]*.9+q)*np.sin(loc[z,2]*1.1+3*q)-.22*(np.abs(np.sin(th*7+q))<.035)*(r>1.5)+rng.normal(0,.03,len(z)); v=(np.clip(lin*.45*gr[:,None]*[1,.97,.92],0,1))**(1/2.2)*255; yi,xi=yy[px[z]],xx[px[z]]; done[yi,xi]=1; new["base"][yi,xi]=v.astype(np.uint8); new["orm"][(yi*sc["orm"]).astype(int),(xi*sc["orm"]).astype(int),1]=250; st[1]+=len(z)
                if abs(a[2])>.8:
                    top=(L[:,:,0]*np.sign(a[2])).max(); z=np.nonzero((face>1))[0]; dd=top-loc[z,0]*np.sign(a[2]); z=z[dd<9]; dd=dd[dd<9]; yi,xi=yy[px[z]],xx[px[z]]; wv=1+.45*np.sin(loc[z,1]*1.9+loc[z,2]*1.3+q); v=new["base"][yi,xi].astype(float)*(1-.30*np.exp(-np.clip(dd,0,None)/(1.6*wv)))[:,None]; new["base"][yi,xi]=v.astype(np.uint8); done[yi,xi]=1
                st[3]+=1
        # the seam around every repaired island: neighbours take the new colour
        far=~done&~cov; dist,ix=edt(~done,return_indices=True); z=far&(dist<6); yi,xi=np.nonzero(z); 
        for k_ in im: sy,sx=(yi*sc[k_]).astype(int),(xi*sc[k_]).astype(int); new[k_][sy,sx]=new[k_][(ix[0][yi,xi]*sc[k_]).astype(int),(ix[1][yi,xi]*sc[k_]).astype(int)]
        print(tex,S,{k:v.shape[0] for k,v in im.items()},"narrow texels M %.2f, end texels M %.2f, sides without a good neighbour %d, pieces %d"%(st[0]/1e6,st[1]/1e6,st[2],st[3]),"s",round(time.time()-t0),flush=True)
        for k_ in im:
            if TEST: Image.fromarray(new[k_]).save(os.environ["TEMP"]+f"/narrow_{tex}_{k_}.png",compress_level=1); continue
            z=np.nonzero((new[k_]!=im[k_]).any(2).ravel())[0]; np.savez_compressed(os.environ["TEMP"]+f"/narrow_old_{tex}_{k_}{len(ONLY)}.npz",i=z.astype(np.int32),v=im[k_].reshape(-1,3)[z]); Image.fromarray(new[k_]).save(f"{X_}{tex}_{k_}.tmp.png",compress_level=4); os.replace(f"{X_}{tex}_{k_}.tmp.png",f"{X_}{tex}_{k_}.png")
        del im,new
    if not TEST and not ONLY: J=json.load(open(E+A+".json")); J["narrow"]=1; json.dump(J,open(E+A+".json","w"))
