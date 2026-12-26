"""standgeo.py: all parts of the farm stand in its own frame (x along the road, y away from it, z up, 0 = middle of the front on the ground). parts() -> {name:(mesh,[slots],solid)}; places of crates and baskets; used by stand.py (export) and stand_sim.py (produce falls into it)"""
import numpy as np, kit as K, os; H=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); R=H+"/../../../../"; r=np.random.default_rng(41); TB=1678*K.PX; TM,WH,ST,MT="MILL_timber","MILL_white","MILL_stand","MILL_metal"
def T(x=0,y=0,z=0,rx=0,ry=0,rz=0,s=1.):
    c,q=np.cos,np.sin; A=np.array([[c(rz),-q(rz),0],[q(rz),c(rz),0],[0,0,1]])@np.array([[c(ry),0,q(ry)],[0,1,0],[-q(ry),0,c(ry)]])@np.array([[1,0,0],[0,c(rx),-q(rx)],[0,q(rx),c(rx)]]); B=np.eye(4); B[:3,:3]=A*s; B[:3,3]=(x,y,z); return B
D=np.radians
def plank(L,B=.14,C=.022,u=None,**k):
    """grey board from the timber sheet, B up to .14"""
    return K.slab(L,B,C,TB,r.uniform(.05,2.9) if u is None else u,r,min(.003,C*.3),.03,k.pop("warp",.6),**k)
def fix(m,B,back):
    """sides and back of a sign board: other rows of the sheet than what follows the front"""
    p,t,n,u=m; v=u[...,1]*K.SH; f=v.max(1)>back[0]+B+.0012; v[f]=back[1]+np.clip(v[f]-back[0]-B,0,.325); u[...,1]=v/K.SH; return p,t,n,u
def flat(m,uv):
    """whole mesh one small place of the sheet: uv = (u0,v0,du,dv) m, by angle and height"""
    p,t,n,u=m; a=np.arctan2(p[:,1],p[:,0])/(2*np.pi)+.5; z=(p[:,2]-p[:,2].min())/(np.ptp(p[:,2])+1e-9); q=np.stack([a,z],1)[t]; w=np.ptp(q[...,0],1)>.5; q[w,:,0]=np.where(q[w,:,0]<.5,q[w,:,0]+1,q[w,:,0]); U=np.stack([(uv[0]+np.clip(q[...,0],0,1)*uv[2])/K.SW,(uv[1]+q[...,1]*uv[3])/K.SH],-1); return p,t,n,U
SWT=lambda i:(.802+.05*i,1.243,.040,.088)
def crate(L=.46,B=.30,Hh=.17):
    """slatted fruit crate, open above, 0 = middle of its underside"""
    M=[]; e=.012; s=.008; q=lambda m,A:M.append(K.move(m,A))
    for sx in(-1,1):
        for j in range(2): q(plank(B,.078,e,warp=.3),T(sx*(L/2-e/2),-B/2,.008+j*(.078+.006),rz=np.pi/2))
        for sy in(-1,1): q(plank(Hh-.004,.026,.026,warp=0),T(sx*(L/2-e-.013),sy*(B/2-.014)+(.013),.004,ry=-np.pi/2,rz=np.pi/2 if 0 else 0)@T(z=-.013))
    for sy in(-1,1):
        for j in range(3): q(plank(L+.006,.044,s,warp=.35),T(-L/2-.003,sy*(B/2+s/2),.010+j*.054+r.normal()*.0015))
    for j in range(5): q(plank(L-.004,.05,s,warp=.3),T(-L/2+.002,-B/2+.004+j*(B-.055)/4,.004,rx=-np.pi/2)@T(y=0))
    return K.cat(*M)
CT=.872                                                                      # height of the counter
CR=[("crate0",T(-.78,.36,CT+.044,rx=D(12))),("crate1",T(-.22,.37,CT+.044,rx=D(12)))]      # tilted towards the buyer, a batten under the back
CR.append(("crate2",T(-1.70,.42,.035,rz=.12)))      # potatoes on the ground beside it
BK=[("basketA",T(.26,.27,CT+.003,rz=.4)),("basketB",T(.30,.575,CT+.003,rz=.08))]
def parts():
    P={}; q=lambda n,m,sl,solid=1:P.setdefault(n,([],sl,solid))[0].append(m)
    for x,y,L in((-1.25,.05,2.13),(1.25,.05,2.13),(-1.25,.98,1.86),(1.25,.98,1.86)): q("frame",K.move(K.post(r,L,.088,.088,(),int(r.integers(0,2))),T(x,y,0,r.normal()*.008,r.normal()*.008)),[TM])
    big=lambda L,B,C,A:q("frame",K.move(K.slab(L,B,C,[.03,.40][int(r.integers(0,2))]+.02,r.uniform(0,2.9),r,.004,.03,.5),A),[TM])
    big(2.72,.09,.045,T(-1.36,-.018,2.035)); big(2.72,.09,.045,T(-1.36,1.05,1.765)); sl=np.arctan2(.27,1.068); zr=lambda y:2.125-(y+.018)*np.tan(sl)
    for x in(-1.30,-.43,.43,1.30): big(1.66,.07,.045,T(x,-.33,zr(-.33),rz=np.pi/2,ry=0)@T(ry=sl))
    for y in(-.22,.42,1.16): big(2.9,.055,.028,T(-1.45,y,zr(y)+.071,rx=-np.pi/2-sl)@T(z=-.027))
    # tin roof: three sheets, wave 76 mm wide, 18 mm deep, one over the next, edges a little bent
    for k,x0 in enumerate((-1.50,-.52,.46)):
        w=1.045; nx=int(w/.0095)+1; ny=34; u=np.linspace(0,w,nx); v=np.linspace(0,1.66,ny); X,Y=np.meshgrid(u,v); Z=.009*np.sin(X/.076*2*np.pi+k*.0)+.0025*k%.004+.004*np.sin(Y*2.1+k)*np.sin(X*3+k)+.010*np.clip(1-Y/.10,0,1)**2*r.uniform(-.6,1)*np.sin(X*5+k*2)+.014*np.clip((X-.95)/.09,0,1)**2*np.sin(Y*3.3+k); y3=Y-.40; A=T(x0,0,0,rz=r.normal()*.004); G=np.stack([X,y3*np.cos(sl),zr(y3*np.cos(sl))+.112+Z+(k%2)*.002],-1); low=G-[0,0,.0011]; Pk=np.concatenate([G.reshape(-1,3),low.reshape(-1,3)]); i,j=np.meshgrid(np.arange(ny-1),np.arange(nx-1),indexing="ij"); i,j=i.ravel(),j.ravel(); a,b,c,d=i*nx+j,i*nx+j+1,(i+1)*nx+j+1,(i+1)*nx+j; t=np.concatenate([np.stack([a,b,c],1),np.stack([a,c,d],1)]); m=nx*ny; t2=np.concatenate([t,t[:,::-1]+m]); rim=lambda e:np.concatenate([np.stack([e[:-1],e[1:],e[1:]+m],1),np.stack([e[:-1],e[1:]+m,e[:-1]+m],1)]); g=np.arange(m).reshape(ny,nx); t2=np.concatenate([t2,rim(g[0][::-1]),rim(g[-1]),rim(g[:,0]),rim(g[:,-1][::-1])]); uv=np.stack([np.tile((X+x0+1.6+.3*k)/2.99,1).ravel(),((Y*.86+.02+.03*k)/2.99).ravel()],-1); uv=np.concatenate([uv,uv])[t2]; q("roof",K.move((Pk,t2,K.smooth(Pk,t2),uv),A),[MT])
    # counter
    [big(2.50,.085,.035,T(-1.25,y,CT-.022-.086)) for y in(.10,.70)]; [big(.70,.085,.035,T(x,.05,CT-.022-.086,rz=np.pi/2)) for x in(-1.19,0,1.19)]
    for j in range(5): q("counter",K.move(plank(2.60,.140,.024),T(-1.30,.0+j*.1475,CT-.012,rx=-np.pi/2)@T(z=-.140)),[TM])
    [q("counter",K.move(plank(.44,.03,.034,warp=0),T(x-.22,.50,CT)),[TM]) for x in(-.78,-.22)]
    # shelf behind, with two brackets
    q("counter",K.move(plank(2.52,.14,.022),T(-1.26,.80,1.19,rx=-np.pi/2)@T(z=-.14)),[TM]); [big(.40,.05,.03,T(x,.955,.90,ry=-np.pi/2)) for x in(-1.0,-.05,.95)]; [q("counter",K.move(plank(.17,.045,.022,warp=0),T(x,.80,1.13,rz=np.pi/2)),[TM]) for x in(-1.0,-.05,.95)]
    # painted boards: four in front, the board under the roof, sides and back
    for i in range(4): q("front",K.move(fix(K.slab(2.60,.15,.022,.29+.15*i,0,r,.0025,.026,.6,ends=((.3,1.03,0),(.6,1.03,0))),.15,(.29+.15*i,.90)),T(-1.30,-.010,.225+.1545*i+r.normal()*.0015,ry=r.normal()*.0012)),[ST])
    q("sign",K.move(fix(K.slab(2.60,.28,.022,0.,0,r,.0025,.026,.5,ends=((.9,1.03,0),(1.2,1.03,0))),.28,(0.,.90)),T(-1.30,-.372,1.965,rx=D(-3),ry=.004)),[ST])
    for sx in(-1,1):
        for i in range(4): m=K.slab(.99,.15,.022,.36*(i%3),r.uniform(.2,1.4),r,.0025,.03,.5,ends=((2.7,.3,0),(2.7,.6,0))); q("side",K.move(m,T(sx*1.303,.99 if sx<0 else .0,.225+.1545*i,rz=-np.pi/2 if sx<0 else np.pi/2)),[WH])
    for i in range(3): m=K.slab(2.59,.15,.022,.36*i,0.,r,.0025,.026,.8,ends=((2.7,.3,0),(2.7,.6,0))); q("back",K.move(m,T(-1.295,1.036,.90+.165*i,ry=r.normal()*.002)),[WH])
    for i in range(4): m=K.slab(2.59,.15,.022,.36*(2-i%3),0.,r,.0025,.03,.8,ends=((2.7,.3,0),(2.7,.6,0))); q("back",K.move(m,T(-1.295,1.036,.225+.165*i)),[WH])
    q("crate0",crate(),[TM]); q("crate1",crate(),[TM]); q("crate2",crate(.50,.34,.20),[TM]); return {k:(K.cat(*v[0]),v[1],v[2]) for k,v in P.items()}
