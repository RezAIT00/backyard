"""paintlib.py: old painted wood for sheets at .73 mm a point: face() paints one side of a board into B,N,O; save(name).
First used for picture MILL_white (4096x2048 at .73 mm): old white farm boards, paint worn off along edges and in patches, rusty nails with streaks, green at the feet.
rows (v in m, each a board unrolled: front 15 cm, upper edge 2.5, back 15, lower edge 2.5): board k at .36*k, k=0..2, u 0..2.60 = the board (nails 5 cm from both ends) | posts at 1.08, four sides of 10 cm, u 0..1.45 and 1.495..2.945, foot at the small u | u 2.62..2.98, v 0..1.05: painted sawn ends 15 x 2.5 cm"""
import numpy as np,os,sys; from PIL import Image; from scipy.ndimage import gaussian_filter as gf,map_coordinates as mc
H=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); R=H+"/../../../../"; E=R+"unreal/export/tex/"; PX=.00073; W,Hh=4096,2048; r=np.random.default_rng(12)
lin=lambda c:np.where(c<=.04045,c/12.92,((c+.055)/1.055)**2.4); srgb=lambda c:np.where(c<=.0031308,c*12.92,1.055*np.clip(c,0,1)**(1/2.4)-.055); ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); mix=lambda a,b,k:a*(1-k)+b*k
rd=lambda p:np.asarray(Image.open(R+p).convert("RGB"),np.float32)/255; MS="assets/ms/painted_wooden_planks_%s_2k/Painted_Wooden_Planks_%s_2K_%s.jpg"; S={}
for k,i in (("good","wdskfjhs"),("peel","wdvlbdds")): S[k]=(lin(rd(MS%(i,i,"BaseColor"))),rd(MS%(i,i,"Normal"))[...,:2]*2-1,rd(MS%(i,i,"Roughness"))[...,0])
GAP=dict(good=[0,136,270,406,542,677,813,945,1083,1224,1361,1495,1642,1778],peel=[0,134,269,406,543,686,823,958,1105,1241,1378,1510,1643,1779])
T={k:np.asarray(Image.open(R+f"unreal/export/tex/MILL_timber_{k}.png"),np.float32)/255 for k in("base","orm","n")}; T["base"]=lin(T["base"]); W3=T["base"][1678:1870]; 
def nz(sh,su,sv): a=gf(r.normal(size=sh),(sv/PX,su/PX),mode="wrap"); return (a-a.mean())/a.std()
def plank(k,h,w):
    """one plank of the scan stretched over a face h points high, any length"""
    g=GAP[k]; j=int(r.integers(0,len(g)-1)); y=np.linspace(g[j]+5,g[j+1]-5,h); x=(np.arange(w)+r.integers(0,2048))%2048; Y,X=np.meshgrid(y,x,indexing="ij"); q=lambda A:mc(A,[Y,X],order=1,mode="wrap"); c,n,o=S[k]; n1=np.stack([q(n[...,z]) for z in(0,1)],-1); n1[...,1]*=(g[j+1]-g[j])/h; return np.stack([q(c[...,z]) for z in range(3)],-1),n1,q(o)
B=np.zeros((Hh,W,3),np.float32)+.3; N=np.zeros((Hh,W,2),np.float32); O=np.full((Hh,W),.85,np.float32); I=lambda m:int(round(m/PX))
def face(y,x,h,w,wear=0.,foot=0,edge=1.,top=0.,nails=(),ends=True,ink=None):
    """one side of a board into the sheet. wear more = more bare wood. foot 1 = small u stands in the earth. top: water stands along the upper edge (v large)"""
    sh=(h,w); G,P=plank("good",h,w),plank("peel",h,w); u=np.arange(w)[None]*PX; v=np.arange(h)[:,None]*PX; L=w*PX; Vv=h*PX; n1,n2,n3=nz(sh,.09,.02),nz(sh,.014,.002),nz(sh,.003,.0008); y0=int(r.integers(0,512)); yy=(y0+np.arange(h))%1000; xx=(np.arange(w)+int(r.integers(0,4096)))%4096
    b=(T["base"][yy][:,xx],T["n"][yy][:,xx,:2]*2-1,T["orm"][yy][:,xx,1]); b=(b[0]*[1.12,1.12,1.14],b[1],b[2]); pe=ss(-.5,.7,n1+.3*n2+wear); e=np.minimum(v,Vv-v); en=np.minimum(u,L-u) if ends else np.full((1,w),9.)
    rr=.0006+.0032*np.clip(n1+.3+wear,0,2.2)+.0014*n2; ba=(1-ss(-.0006,.0006,e+.0008*n3-rr))*edge; ba=np.maximum(ba,1-ss(-.001,.001,en+.0015*n3-(.003+.012*np.clip(n1+.5+wear,0,2)))); q=n1*.62+n2*.62+.22*n3+wear*.8-.9; ba=np.maximum(ba,ss(.25,.45,q))
    if foot: ba=np.maximum(ba,ss(.0,.5,ss(.55,.05,u+.05*n1)*1.3+.45*n2+.2*n3-.55))
    c=mix(mix(G[0]*[.93,.92,.88],P[0],pe[...,None]),b[0],ba[...,None]); nr=mix(mix(G[1],P[1],pe[...,None]),b[1],ba[...,None]); ro=mix(mix(G[2],P[2],pe),b[2],ba); hh=gf((1-ba)*.0003,.6); gy,gx=np.gradient(hh,PX); nr=nr-np.stack([gx,gy],-1).clip(-.5,.5)
    if ink is not None:      # letters: (h,w,4) colour and cover, painted on the white, worn off with it and a little more
        cv=ink[...,3]*(1-ba)*(1-.85*ss(.55,.95,n1*.55+n2*.65+.35*n3+wear*.4))*(1-.16*ss(-.5,1.5,n3+n2)); c=mix(c,ink[...,:3]*(1+.10*n2[...,None]),cv[...,None]); ro=mix(ro,.55,cv*.7)
    d=.22*ss(.0,1.7,n1+.4*n2)+.5*np.exp(-en/.03)*(.5+.3*n1)+top*ss(-.3,1.2,n2+n1*.6)*np.exp(-(Vv-v)/.02)+.12*ss(-.5,1.5,n2)
    if foot: d=d+.75*ss(.30,.02,u+.05*n1+.015*n2)
    d=np.clip(d,0,.9)[...,None]; c=mix(c,np.array([.115,.10,.072]),d*.6); al=ss(.6,1.9,n1*.6+n2*.6+(1.5*ss(.6,.1,u) if foot else 0)+top*.5)*(.5 if foot else .2); c=mix(c,np.array([.10,.125,.05]),al[...,None])
    for nu,nv in nails:
        du,dv=u-nu,v-nv; q=np.hypot(du,dv); st=np.exp(-(du/.0032)**2)*ss(.0,-.004,dv)*np.exp(dv/.045)*(.7+.25*n2)+np.exp(-(q/.0065)**2)*.8; c=mix(c,np.array([.155,.062,.022]),np.clip(st,0,.85)[...,None]); k=ss(.0043,.0036,q+.0003*n3); c=mix(c,np.array([.085,.045,.026])*(1+.25*n3[...,None]),k[...,None]); ro=mix(ro,.8,k); gy,gx=np.gradient(gf(k*.0008-ss(.007,.0045,q)*.0006,.7),PX); nr=nr-np.stack([gx,gy],-1).clip(-.7,.7)
    B[y:y+h,x:x+w],N[y:y+h,x:x+w],O[y:y+h,x:x+w]=c,nr,np.clip(ro+.1*d[...,0],.42,.96)
def save(name,out=None):
    l=np.maximum(np.hypot(N[...,0],N[...,1])/.85,1); n=N/l[...,None]; z=np.sqrt(np.clip(1-(n**2).sum(-1),.05,1)); sv=lambda a,k:Image.fromarray((np.clip(a,0,1)*255+.5).astype(np.uint8)).save(E+name+"_"+k+".png",compress_level=1)
    sv(srgb(B),"base"); sv(np.stack([R_,O,M_],-1),"orm"); sv(np.stack([n[...,0]*.5+.5,n[...,1]*.5+.5,z*.5+.5],-1),"n")
    if out: Image.fromarray((srgb(B)*255).clip(0,255).astype(np.uint8)).resize((1800,900)).save(out,quality=90)
M_=np.zeros((Hh,W),np.float32); R_=np.zeros((Hh,W),np.float32)
