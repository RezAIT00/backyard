"""gate.py: the field side of block 1: old green tube gate on two thick posts, posts with three wires, water trough, wheel tracks through the gate, worn earth in front of the farm stand"""
import sys,json,numpy as np,kit as K; from standgeo import T,D; import standgeo as G; import out as O; from out import plan
r=np.random.default_rng(77); GS,GO=float(sys.argv[1]) if len(sys.argv)>1 else 48.,-7.3; GW=3.6; O.begin(["g1_","gr_"]); n=0; frame=lambda s,o:(lambda x,y,h:O.M(x,y,float(plan.surface(x,y)),h))(*O.rd(s,o)); GV,RV=1.52,2.27
# --- gate, own frame: x 0..GW from the hinge, z up
def tb(P,rad,n_=10): return K.tube(np.array(P,float),rad,n_,GV+r.uniform(0,.45),.0+2*np.pi*rad,r.uniform(0,2.9))
def bend(a,b,k=9): a,b=np.array(a,float),np.array(b,float); t=np.linspace(0,1,k)[:,None]; return a+(b-a)*t
R_=.09; H1=1.16; W1=GW; c=[]; 
for x0,z0,a0 in((R_,R_,np.pi),(W1-R_,R_,1.5*np.pi),(W1-R_,H1-R_,0),(R_,H1-R_,.5*np.pi)): c+=[(x0+R_*np.cos(a0+t),0,z0+R_*np.sin(a0+t)) for t in np.linspace(0,np.pi/2,6)]
sg=lambda P:np.stack([np.asarray(P,float)[:,0],np.asarray(P,float)[:,1]+.012*np.sin(np.asarray(P,float)[:,0]*1.7),np.asarray(P,float)[:,2]-.035*(np.asarray(P,float)[:,0]/W1)**1.5],1)
loop=[]; 
for a,b in zip(c,c[1:]+c[:1]): loop+=list(bend(a,b,3)[:-1]) if np.linalg.norm(np.subtract(a,b))<.3 else list(bend(a,b,14)[:-1])
loop.append(loop[0]); g=[tb(sg(loop),.0225,12)]
for i,z in enumerate((.20,.39,.60,.84)): p=bend((.02,0,z),(W1-.02,0,z),24); p[:,2]-=[0,.0,.035,.012][i]*np.exp(-((p[:,0]-2.3)/.35)**2); p[:,1]+=[0,0,.03,.0][i]*np.exp(-((p[:,0]-2.3)/.35)**2); g.append(tb(sg(p),.0165,10))      # one bar bent: somebody climbs over there
for x in(1.18,2.40): g.append(tb(sg(bend((x,-.018,.03),(x,-.018,H1-.03),8)),.013,8))
for z in(.22,.96): g.append(tb([(-.10,0,z),(-.06,0,z),(-.02,0,z),(.03,0,z)],.018,8)); g.append(tb([(0,0,z-.05),(0,0,z),(0,0,z+.05)],.034,10))
GA=K.metal(K.cat(*g)); F0=frame(GS,GO); F1=frame(GS+GW,GO); d=F1[:3,3]-F0[:3,3]; A0=F0.copy(); hx=d/np.linalg.norm(d); A0[:3,0]=hx; yy=np.cross([0,0,1.],hx); yy/=np.linalg.norm(yy); A0[:3,1]=yy; A0[:3,2]=np.cross(hx,yy); gate=A0@T(0,0,.13); n+=O.mesh("g1_gate",*K.move(GA,gate),["MILL_metal"])
GE=next(q for q in np.arange(GS+GW,GS+GW+3,.02) if (np.array([*O.rd(q,GO)[:2]])-A0[:2,3])@hx[:2]>=GW+.16+.42)      # road metre where the wire fence goes on: inside the bend a road metre is only .8 m
print('fence goes on at',round(float(GE),2))
# --- two gate posts, thick, with a dead plank stop
PG=K.post(r,1.52,.19,.19,(),1,round_=.9,top=.12); n+=O.inst("g1_gatepost",*PG,["MILL_timber"],[A0@T(-.17,0,0,.012,-.02,.4),A0@T(GW+.16,0,0,-.01,.015,2.1)],col=1)
# chain and ring over the last post
t=np.linspace(0,1,40); ch=np.stack([GW-.03+.20*np.sin(t*np.pi)*.9,.13*np.cos(t*np.pi*2)*.95-.0,1.02-.16*np.sin(t*np.pi)**2*0-.05*t],1); LK=[]; 
s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(ch,axis=0),axis=1))]); a=np.linspace(0,2*np.pi,15); lk=np.stack([.016*np.cos(a)+.006*np.sign(np.cos(a)),.0085*np.sin(a),a*0],1); link=K.tube(lk,.0028,6,RV,.05,.4)
for i,q in enumerate(np.arange(0,s[-1],.030)): p=np.array([np.interp(q,s,ch[:,k]) for k in range(3)]); p2=np.array([np.interp(q+.01,s,ch[:,k]) for k in range(3)]); x=(p2-p)/(np.linalg.norm(p2-p)+1e-9); y=np.cross([0,0,1.],x); y/=np.linalg.norm(y)+1e-9; B=np.eye(4); B[:3,0],B[:3,1],B[:3,2],B[:3,3]=x,y,np.cross(x,y),p; LK.append(gate@T(0,0,-.10)@B@T(rx=(i%2)*np.pi/2+.2))
n+=O.inst("g1_link",*K.metal(link),["MILL_metal"],LK)
# --- posts and wire along the field
PS=[K.post(np.random.default_rng(200+k),1.22,.10,.09,(),k%2,round_=.7,top=.15) for k in range(4)]; runs=[((GE,GO),(65.5,GO)),((GS-.40,GO-.02),(GS-1.2,GO-24))]; X=[[] for _ in PS]; wires=[]; barbs=[]
for a,b in runs:
    k=max(round(np.hypot(b[0]-a[0],b[1]-a[1])/2.9),1); S=[(a[0]+(b[0]-a[0])*i/k,a[1]+(b[1]-a[1])*i/k) for i in range(k+1)]; Fs=[]
    for i,q in enumerate(S): F=frame(q[0]+r.normal()*.03,q[1]+r.normal()*.03)@T(0,0,r.normal()*.03,r.normal()*.045,r.normal()*.03,r.uniform(0,6.28)); Fs.append(F); X[int(r.integers(0,4))].append(F) if 0<i<k or 1 else None
    for z in(.42,.74,1.06):
        for F,G_ in zip(Fs,Fs[1:]):
            p,q=[(f@np.array([0,0,z,1]))[:3] for f in(F,G_)]; o=np.cross(q-p,[0,0,1.]); o/=np.linalg.norm(o); p,q=p-o*.05,q-o*.05; u=np.linspace(0,1,9); w=p+(q-p)*u[:,None]; w[:,2]-=r.uniform(.015,.05)*4*u*(1-u); wires.append(K.tube(w,.0019,5,.05,.02,r.uniform(0,2)))
            if np.hypot(*(p[:2]-F0[:2,3]))<14:
                for e in np.arange(.06,.99,.125/np.linalg.norm(q-p)): c0=np.array([np.interp(e,u,w[:,j]) for j in range(3)]); B=np.eye(4); x=(q-p)/np.linalg.norm(q-p); y=np.cross([0,0,1.],x); y/=np.linalg.norm(y); B[:3,0],B[:3,1],B[:3,2],B[:3,3]=x,y,np.cross(x,y),c0; barbs.append(B@T(rx=r.uniform(0,6)))
for k,m in enumerate(PS):
    if X[k]: n+=O.inst(f"g1_post{k}",*m,["MILL_timber"],X[k],col=1)
n+=O.mesh("g1_wire",*K.metal(K.cat(*wires)),["MILL_metal"],col=0); hx_=np.linspace(0,4*np.pi,22); bb=K.cat(K.tube(np.stack([np.linspace(-.006,.006,22),.0032*np.cos(hx_),.0032*np.sin(hx_)],1),.0009,4,RV,.02),K.tube(np.array([[-.005,-.013,.004],[-.004,0,.003],[-.003,.013,-.004]]),[.0002,.001,.0002],4,RV,.02),K.tube(np.array([[.005,.004,-.013],[.004,.003,0],[.003,-.004,.013]]),[.0002,.001,.0002],4,RV,.02)); n+=O.inst("g1_barb",*K.metal(bb),["MILL_metal"],barbs) if barbs else 0
# --- trough: round-ended tank of ribbed iron, half full
def ring(L,B,k=64): a=np.linspace(0,2*np.pi,k,endpoint=False); q=(L-B)/2; return np.stack([np.sign(np.cos(a))*q*np.minimum(abs(np.cos(a))*3,1)+B/2*np.cos(a),B/2*np.sin(a)],1)
zz=[]; 
for z in np.linspace(.02,.55,40): zz.append((z,.0045*np.cos((z-.02)/.53*2*np.pi*5)))
ou=[(0.,-.006)]+zz+[(.565,.004),(.575,.012),(.585,.012),(.592,.004),(.588,-.006)]+[(z,q-.012) for z,q in zz[::-1]][:-1]; X_=np.stack([np.concatenate([ring(1.72+2*q,.60+2*q),np.full((64,1),z)],1) for z,q in ou]); per=2*1.12+np.pi*.6; s=np.concatenate([[0],np.cumsum(np.hypot(np.diff([o[0] for o in ou]),np.diff([o[1] for o in ou])))]); m=K.skin(X_,np.linspace(0,1,len(ou)),np.arange(65)/64.); p,t_,nn,u=m; uv=np.stack([u[...,1]*K.SH*per/2.99,(.06+u[...,0]*K.SW*s[-1])/2.99],-1); TK=frame(GE+1.9,GO-1.35)@T(0,0,.03,.012,.006,.10); n+=O.mesh("g1_trough",*K.move((p,t_,nn,uv),TK),["MILL_metal"],col=1)
rg=ring(1.70,.578); P=np.concatenate([np.concatenate([rg,np.full((64,1),.455)],1),[[0,0,.455]]]); j=np.arange(64); t2=np.stack([j,(j+1)%64,np.full(64,64)],1); u0,v0,du,dv=.802+.05*9,1.243,.040,.088; uv=np.stack([(u0+du*(P[:,0]/1.8+.5))/K.SW,(v0+dv*(P[:,1]/.7+.5))/K.SH],-1)[t2]; n+=O.mesh("g1_water",*K.move((P,t2,O.nrm(P,t2),uv),TK),["MILL_stand"],col=0)
# --- worn earth
import ground as GR; Z=[]
for nm,ln,hw,kw in [("track0",[(GS+.85,-6.2),(GS+.85,-9.),(GS+.6,-12.),(GS-.6,-16.),(GS-2.6,-21.)],[.36,.50,.38,.28,.20],dict(lift=.034,sink=.028,seed=4)),("track1",[(GS+3.0,-6.2),(GS+3.05,-9.),(GS+2.95,-12.),(GS+2.0,-16.2),(GS+.2,-21.6)],[.38,.52,.38,.28,.20],dict(lift=.034,sink=.028,seed=5)),("trough",[(GE+.2,GO-1.95),(GE+3.6,GO-2.15)],[.45,.55],dict(sink=.02,seed=6)),("stand",[(41.0,6.62),(42.6,6.66),(44.2,6.62)],[.34,.52,.34],dict(sink=.012,seed=7))]: k,poly=GR.patch(nm,ln,hw,**kw); n+=k; Z.append(poly)
h=lambda a,b,c_,d_:[list(map(float,(M:=frame(0,0),)[0][:2,3]))] if 0 else None
json.dump(Z,open(O.H+"/zone_ground.json","w")); print("triangles placed",n,"wires",len(wires),"barbs",len(barbs)); O.end()
