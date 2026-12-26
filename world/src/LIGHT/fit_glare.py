"""fits Unreal's six bloom gaussians to the film's glare kernel (post/eye.py cie()). prints sizes and tints for ue_light.py"""
import numpy as np, math
from itertools import product
W=1920; f=W/2/math.tan(math.radians(39))
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1)); cie=lambda t:10/t**3+5/t**2+.05/t
w4=W/4; f4=f/4      # film kernel built on a 480 px wide picture
r=np.arange(0,900,.25)+.125; deg=np.degrees(np.arctan(r/f4)); px=math.degrees(1/f4); K=cie(np.maximum(deg,px*.8))/f4**2*(.15+.85*ss(.5,3.2,deg)); K[r<.5]=0; K*=1-ss(38,60,deg)
A=2*np.pi*r*.25; E=K*A; print("tot",E.sum(),"x.55",E.sum()*.55); cum=np.cumsum(E)
for d in (.5,1,2,4,8,16,32): print("within",d,"deg",round(float(np.interp(d,deg,cum)/E.sum()),3))
# fit in log rings
edges=np.geomspace(.6,700,40); ring=np.digitize(r,edges); T=np.array([E[ring==i].sum() for i in range(1,40)])
def G(s): g=np.exp(-r*r/2/s/s)/(2*np.pi*s*s)*A; return np.array([g[ring==i].sum() for i in range(1,40)])
def nnls(M,y):
    x=np.full(M.shape[1],y.sum()/M.shape[1])
    MtM=M.T@M; Mty=M.T@y
    for _ in range(20000): x*=np.maximum(Mty,1e-12)/np.maximum(MtM@x,1e-12)
    return x
best=None
for s0,q in product(np.geomspace(.6,4,8),np.geomspace(1.8,3.6,12)):
    S=[s0*q**i for i in range(6)]; M=np.stack([G(s) for s in S],1); x=nnls(M,T); e=((M@x-T)**2).sum()
    if best is None or e<best[0]: best=(e,S,x)
e,S,x=best; print("err",e**.5/np.linalg.norm(T)); 
size=[s/w4/(5e-3/math.sqrt(2*16.7)) for s in S]
print("sigma deg",[round(math.degrees(math.atan(s/f4)),2) for s in S]); print("size%",[round(v,3) for v in size]); print("weight",[round(float(v),5) for v in x],"sum",x.sum()); print("tint (x6, x.55)",[round(float(v)*6*.55,5) for v in x])
