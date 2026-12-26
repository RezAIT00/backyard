"""lin.py [names]    Unreal's linear light (dump.sh) against the film's own (filmref.py). Per frame: ratios by brightness, and checks/LIGHT/dump/lin_NAME.jpg:
   row 1 film frame | film light + python eye | our light + python eye | Unreal's picture     row 2 log2(ours/film) light | log2 surface colour | film light/colour | ours (blue = ours darker, red = brighter, +-2 stops)"""
import sys; A=sys.argv[1:]; sys.argv=["x"]; exec(open("C:/Backyard/world/src/LIGHT/mix.py").read().split('if __name__')[0]); import json, exrall
J={s["name"]:s for s in json.load(open(R+"world/src/LIGHT/film_dump.json"))["shots"]}; D=R+"checks/LIGHT/dump/"; L=np.float32([.2126,.7152,.0722]); q=lambda y:(y[0] if isinstance(y,tuple) else y)
S=lambda a:cv2.resize(a,(640,360),interpolation=cv2.INTER_AREA); bl=lambda a:cv2.GaussianBlur(a,(0,0),3)
def heat(r): r=np.clip(r/2,-1,1)[:,:,None]; w=np.float32([1,1,1]); return np.where(r>0,w*(1-r)+np.float32([.15,.15,.95])*r,w*(1+r)-np.float32([.95,.35,.1])*r)
from concurrent.futures import ThreadPoolExecutor
def one(n):
    ev=J[n]["ev"]; f=exrall.read(R+f"assets/light/filmref/{n}.exr"); F,Fc=f["ViewLayer.Combined"],f["ViewLayer.Diffuse Color"]; U=exrall.read(D+n+"_SceneColor.exr")["RGB"]/2**ev; Uc=exrall.read(D+n+"_BaseColor.exr")["RGB"]
    st=dict(adapt.state(int(n[1:])),ev=ev); a=q(eye.finish(F,st)); b=q(eye.finish(np.ascontiguousarray(U),st)); fr=cv2.resize(cv2.imread(R+f"assets/light/film_true/{n}.png"),(960,540),interpolation=3)[:,:,::-1]/255.; un=cv2.imread(D+n+".png")[:,:,::-1]/255.
    fl,ul=bl(F)@L,bl(U)@L; fc,uc=bl(Fc)@L,bl(Uc)@L; t=[f"--- {n} ev {ev:.2f}"]
    for k,x in (("film frame",fr),("film light, py eye",a),("our light, py eye",b),("Unreal picture",un)): x=np.float32(x); Y=x@L*255; m=x.reshape(-1,3).mean(0); t.append(f"{k:20s} mean {Y.mean():4.0f}  "+" ".join(f"{v:4.0f}" for v in np.percentile(Y,(5,25,50,75,95)))+f"  R/G {m[0]/m[1]:.3f} B/G {m[2]/m[1]:.3f}")
    ed=np.percentile(fl,(0,10,30,50,70,90,100)); ok=(np.abs(np.log2((uc+.01)/(fc+.01)))<.4)
    for i in range(6): m=(fl>=ed[i])&(fl<=ed[i+1])&ok; x=F[m].mean(0); y=U[m].mean(0); t.append(f"  film light {ed[i]:8.3f}..{ed[i+1]:8.3f}  ours/film middle x{np.exp(np.median(np.log((ul[m]+1e-4)/(fl[m]+1e-4)))):.2f}   film rgb {x[0]/x[1]:.2f} 1 {x[2]/x[1]:.2f}  ours {y[0]/y[1]:.2f} 1 {y[2]/y[1]:.2f}   surface film {Fc[m].mean(0).round(3).tolist()} ours {Uc[m].mean(0).round(3).tolist()}")
    v=lambda x:np.clip(np.float32(x)[:,:,::-1],0,1); g=lambda x:np.clip((x*2**ev/1.5),0,1)[:,:,::-1]**(1/2.2)
    r1=np.hstack([S(v(x)) for x in (fr,a,b,un)]); r2=np.hstack([S(np.float32(x)) for x in (heat(np.log2((ul+1e-3)/(fl+1e-3))),heat(np.log2((uc+.005)/(fc+.005))),g(F/np.maximum(Fc,.03)*.3),g(U/np.maximum(Uc,.03)*.3))]); cv2.imwrite(D+f"lin_{n}.jpg",np.uint8(np.vstack([r1,r2])*255),[1,90]); return "\n".join(t)
with ThreadPoolExecutor(3) as p: [print(x,flush=True) for x in p.map(one,A or ["f0005","f1500","f1757","f0330","f1240","f1000","f0605","f0820"])]
