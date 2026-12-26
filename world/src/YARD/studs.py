"""studs.py: the frame of the garden shed seen from inside (fault 31, "bare box, no boards"): upright studs 70 x 45 mm on the inner walls (YARD_shed_studs) and top plate + middle rail between them (YARD_shed_rails). Sawn edges, a little uneven, 8 mm clear of the crate. Pictures come from world/src/YARD/over.json. Can be repeated.   python studs.py"""
import json,os,sys,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); sys.argv=["x"]; from mend_io import wr; import floats
E="C:/Backyard/unreal/export/"; J=json.load(open(E+"YARD.json")); R=np.random.default_rng(31); by={m["name"]:m for m in J["meshes"]}; L=by["YARD_shed_liner"]
f=open(E+"YARD.bin","r+b"); f.seek(L["off"]); P0=(np.fromfile(f,np.float32,L["nv"]*3).reshape(-1,3)+np.array(L["at"]))*[.01,-.01,.01]; T0=np.fromfile(f,np.int32,L["nt"]*3).reshape(-1,3); N0=np.fromfile(f,np.float32,L["nt"]*9).reshape(-1,3,3)*[1,-1,1]
W=np.sign(np.median((np.cross(P0[T0[:,1]]-P0[T0[:,0]],P0[T0[:,2]]-P0[T0[:,0]])*N0.mean(1)).sum(1)))
def bar(a,b,u,w,d,c=.0035):
    """bar from a to b, width w along u, depth d away from the wall (the third direction, towards the room); a, b lie on the wall"""
    a,b,u=[np.array(x,float) for x in (a,b,u)]; t=(b-a)/np.linalg.norm(b-a); v=np.cross(t,u); v*=np.sign((ROOM-a)@v) or 1; n=max(3,int(np.linalg.norm(b-a)/.12)); q=np.array([(-w/2,0),(-w/2,d-c),(-w/2+c,d),(w/2-c,d),(w/2,d-c),(w/2,0)]); k=len(q)
    s=np.linspace(0,1,n); C=a+(b-a)*s[:,None]; bow=np.cumsum(R.normal(0,.0006,n)); bow-=np.linspace(bow[0],bow[-1],n); P=np.stack([C+u*(x+bow[:,None])+v*max(y,0) for x,y in q],1)+(R.normal(0,.0004,(n,k,1))*u); tr=[];nr=[]
    for i in range(n-1):
        for j in range(k-1):
            A,B,D,F=i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j; e=q[j+1]-q[j]; m=u*(-e[1])+v*e[0]; m/=np.linalg.norm(m); tr+=[(A,B,D),(A,D,F)]; nr+=[m,m]
    for r,m in ((0,-t),(n-1,t)):
        for j in range(1,k-1): tr.append((r*k,r*k+j,r*k+j+1)); nr.append(m)
    return P.reshape(-1,3),np.array(tr),np.array(nr)
def put(name,B):
    P=[];T=[];N=[];o=0
    for p,t,n in B: P.append(p); T.append(t+o); N.append(n); o+=len(p)
    P,T,N=map(np.concatenate,(P,T,N)); g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); s=np.sign((g*N).sum(1)); T=np.where((s!=W)[:,None],T[:,::-1],T); nt=len(T); m=by.get(name) or dict(name=name)
    m.update(slots=[["atlas","YARD_4"]],cscale=1); wr(f,m,P,T,np.repeat(N[:,None],3,1),np.zeros((nt,3,2)),np.ones((nt,3,4)),np.zeros(nt,np.int32))
    if name not in by: J["meshes"].append(m); by[name]=m
    print(name,nt,P.min(0).round(3),P.max(0).round(3)); return P
Y0,Y1,X0,X1,Z0,Z1=13.99,15.81,5.112,7.46,-.103,1.617; ROOM=np.array([6.28,14.9,.75]); X=[5.15,5.77,6.39,7.0,7.42]; D=.045; S=[];H=[]
for y in (Y0,Y1): S+=[bar((x,y,Z0),(x,y,Z1-.05),(1,0,0),.07,D) for x in X]; H+=[bar((X0,y,Z1-.025),(X1,y,Z1-.025),(0,0,1),.05,D+.002)]+[bar((a+.035,y,.80),(b-.035,y,.80),(0,0,1),.07,D-.004) for a,b in zip(X,X[1:])]
S+=[bar((X1,y,Z0),(X1,y,Z1-.05),(0,1,0),.07,D) for y in (14.32,15.66)]+[bar((X0,y,Z0),(X0,y,Z1-.05),(0,1,0),.07,D) for y in (14.33,14.675,15.565)]
H+=[bar((X1,Y0+.05,Z1-.025),(X1,Y1-.05,Z1-.025),(0,0,1),.05,D),bar((X0,Y0+.05,Z1-.025),(X0,Y1-.05,Z1-.025),(0,0,1),.05,D),bar((X0,14.71,1.352),(X0,15.53,1.352),(0,0,1),.07,D),bar((X0,14.71,.742),(X0,15.53,.742),(0,0,1),.07,D)]
# rafters, ridge board; shell: ceiling under the roof and the gables, and the same walls once more facing outwards. A wall that only faces inwards throws no shadow (the engine leaves out faces that look away from the sun): sun came through the gaps between the outer boards and drew bright patches on the studs
XR=6.285; top_=lambda x:Z1+.412*(XR-X0-abs(x-XR)); up=np.array([0,0,1.])
for y in (14.25,14.78,15.31): S+=[bar((X0+.02,y,top_(X0+.02)-.002),(XR-.02,y,top_(XR-.02)-.002),(0,1,0),.045,.075),bar((X1-.02,y,top_(X1-.02)-.002),(XR+.02,y,top_(XR+.02)-.002),(0,1,0),.045,.075)]
H+=[bar((XR,Y0,top_(XR)-.004),(XR,Y1,top_(XR)-.004),(1,0,0),.03,.12)]
def face(pts,n): pts=np.array(pts,float); n=np.array(n,float); n/=np.linalg.norm(n); return pts,np.array([(0,i,i+1) for i in range(1,len(pts)-1)]),np.array([n]*(len(pts)-2))
V=[]
for x in (X0,X1):
    q=[(x,Y0-.004,top_(x)),(x,Y1+.004,top_(x)),(XR,Y1+.004,top_(XR)),(XR,Y0-.004,top_(XR))]; n=np.cross(np.subtract(q[1],q[0]),np.subtract(q[3],q[0])); n*=-np.sign(n[2]); n/=np.linalg.norm(n); V+=[face(q,n),face(np.array(q)+up*.008,-n)]
for y,o in ((Y0,-1),(Y1,1)): q=[(X0,y,Z1-.01),(X1,y,Z1-.01),(X1,y,top_(X1)),(XR,y,top_(XR)),(X0,y,top_(X0))]; V+=[face(q,(0,-o,0)),face(np.array(q)+[0,o*.003,0],(0,o,0))]
nw=N0.mean(1); 
for t,n in zip(T0,nw):
    if abs(n[2])<.5: V.append(face(P0[t]-n*.003,-n))
for n,B in (("YARD_shed_studs",S),("YARD_shed_rails",H),("YARD_shed_shell",V)): put(n,B)
f.close(); t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json")
# does any bar go through one of the things in the shed?
I=[(m["name"],P,T) for m,P,T in floats.load("YARD") if m["name"].startswith("YARD_in_")]
for i,B in enumerate(S+H):
    lo,hi=B[0].min(0)+.001,B[0].max(0)-.001
    for n,P,T in I:
        c=P[T].mean(1); k=((c>lo)&(c<hi)).all(1).sum()
        if k: print("bar",i,lo.round(3),hi.round(3),"holds",k,"triangles of",n)
