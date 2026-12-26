"""panedirt.py: new dust sheet for the shed window (fault 31): assets/YARD_panedirt.png, true to scale (pane .80 x .54 m). The first one had rings of 3 cm and was so thick that it looked like a brown wall behind the glass.
R dust: hardly anything in the middle (WORLD: "a fifth, thicker only along the lower edge"), a soft band along the lower edge and in its corners, round marks of dried drops 2 to 6 mm, one place wiped by hand. G fine wipe marks along that arc. B dried runs from the top (ambientCG Leaking004, CC0). Runs after pane.py.   python panedirt.py"""
import numpy as np,os; from PIL import Image; from scipy.ndimage import gaussian_filter as gf
R="C:/Backyard/"; n=2048; W,H=.80,.54; sx,sy=n/W,n/H; r=np.random.default_rng(31); y,x=np.mgrid[0:n,0:n]; X,Y=(x+.5)/sx,(y+.5)/sy
no=lambda m:(lambda a:(a-a.mean())/a.std())(gf(r.normal(size=(n,n)),(m*sy,m*sx),mode="wrap"))
e=np.minimum(np.minimum(X,W-X),np.minimum(Y,H-Y))*(1+.18*no(.02)); up=(H-Y)*(1+.30*no(.03)+.10*no(.006)); cx=np.minimum(X,W-X)
d=.050+.010*no(.07)+.007*no(.012)+.005*no(.0011)+.16*np.exp(-e/.005)+.50*np.exp(-np.clip(up,0,9)/.007)+.26*np.exp(-(np.clip(up,0,9)/.040)**1.3)+.24*np.exp(-(np.hypot(cx,(H-Y)*1.2)/.060)**1.4)
# dried drops: a thin bright rim, almost nothing inside
D=np.zeros((n,n))
for i in range(3400):
    q=np.clip(r.lognormal(np.log(.0012),.40),.0006,.0030); px,py=r.uniform(0,W),H*(1-r.uniform(0,1)**1.25); s=1+r.uniform(0,.35); a=r.uniform(.03,.14)*(1 if r.random()<.90 else 1.8); f1,f2=r.uniform(0,6.28,2); k=int((q*s+.0012)*sx)+2; ky=int((q*s+.0012)*sy)+2; i0,j0=int(py*sy),int(px*sx); ys,ye,xs,xe=max(i0-ky,0),min(i0+ky,n),max(j0-k,0),min(j0+k,n)
    if ys>=ye or xs>=xe: continue
    u,v=X[ys:ye,xs:xe]-px,(Y[ys:ye,xs:xe]-py)/s; t=np.arctan2(v,u); z=np.hypot(u,v)*(1+.025*np.sin(t*2+f1)+.012*np.sin(t*3+f2)); g=np.exp(-((z-q)/.00030)**2)*(.62+.38*np.sin(t+f1))+.42*np.clip((q-z)/.0003,0,1)*(.4+.6*(z/q)**2); D[ys:ye,xs:xe]=np.maximum(D[ys:ye,xs:xe],a*g)
# wiped by hand: an arc, 9 cm broad, streaks along it
ox,oy=.56,.62; rad=np.hypot(X-ox,Y-oy); an=np.degrees(np.arctan2(oy-Y,X-ox)); st=np.interp(rad,np.linspace(0,1,1600),gf(r.normal(size=1600),1.1)*1.6); w=np.clip((.055-abs(rad-.37-.012*np.sin(an*.07)))/.016,0,1)*np.clip((an-62)/10,0,1)*np.clip((128-an)/14,0,1); wipe=w*np.clip(.62+.30*st,0,1)
L=np.asarray(Image.open(R+"assets/acg/Leaking004/Leaking004_2K-JPG_Opacity.jpg").convert("L").resize((n,n),Image.LANCZOS),float)/255; L=np.clip(L-.10,0,1)*np.clip(1.15-Y/H,0,1)
edge=np.clip(gf(w,(.003*sy,.003*sx))-w,0,1)*.12      # dust pushed to the side of the wipe
o=np.stack([np.clip(d*(1-.55*wipe)+D*(1-.8*w)+edge,0,1),np.clip(w*(.30+.35*st),0,1)*.6+np.clip(no(.004)*.03,0,.1),L*.8],2); Image.fromarray((o*255+.5).astype(np.uint8)).save(R+"assets/YARD_panedirt.png"); print("mean",o.mean((0,1)).round(3),"middle",o[700:1300,500:1500].mean((0,1)).round(3))
op=np.clip(o[...,0]*.21+o[...,1]*.03+o[...,2]*.05+.001,0,.65); print("cover: middle",op[700:1300,500:1500].mean().round(4),"lower 3 cm",op[-114:].mean().round(3),"all",op.mean().round(4)); s=(op[...,None]*np.array([.30,.28,.24])*1.6+(1-op[...,None])*np.array([.02,.017,.013]))[::1]; Image.fromarray((np.clip(s*1.6,0,1)**(1/2.2)*255).astype(np.uint8)).resize((1400,945),Image.LANCZOS).save(R+"checks/YARD/prev/dirt.jpg",quality=92)
