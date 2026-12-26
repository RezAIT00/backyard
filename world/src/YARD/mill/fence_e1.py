"""fence_e1.py: lot E1: old grey split-rail fence, two-slot-high posts cut through, rails pushed in from both sides; one rail has dropped out at one end and is tied up with twine, one lies in the grass"""
import json,numpy as np; import out as O,kit as K; from standgeo import T; from out import plan
r=np.random.default_rng(21); A=np.array(json.load(open(O.H+"/fence_old.json"))["E1"])[:,:2]; Zg=lambda x,y:float(plan.surface(x,y)); near=lambda x,y:tuple(A[np.argmin(np.hypot(A[:,0]-x,A[:,1]-y))])
R=[[near(*q) for q in L] for L in ([(266.6,-45.9),(267.7,-48.7),(268.8,-51.6),(269.85,-54.4)],[(270.3,-55.8),(271.06,-58.3),(271.8,-60.9)],[(272.7,-64.1),(273.0,-65.55)],[(266.6,-45.9),(269.0,-45.1),(271.4,-44.3),(273.8,-43.6),(276.1,-42.8)],[(273.0,-65.55),(275.4,-64.8),(277.7,-64.0),(280.1,-63.3),(282.5,-62.5)])]
ZS=(.32,.66,.98); H=1.17; post={}; bays=[]
for L in R:
    d=np.diff(np.array(L),axis=0); h=np.arctan2(d[:,1],d[:,0])
    for i,q in enumerate(L):
        if q not in post: post[q]=dict(a=h[min(i,len(h)-1)]+r.normal()*.05,tx=r.normal()*.030,ty=r.normal()*.030,dz=r.normal()*.02,k=int(r.integers(0,4)))
    bays+=[(L[i],L[i+1],i==0,i==len(L)-2) for i in range(len(L)-1)]
fr=lambda q:O.M(q[0],q[1],Zg(*q)+post[q]["dz"],post[q]["a"],1.,post[q]["tx"],post[q]["ty"]); O.begin(["e1_"]); n=0
for k in range(4): X=[fr(q) for q in post if post[q]["k"]==k]; n+=O.inst(f"e1_post{k}",*K.post(np.random.default_rng(300+k),H,.115,.155,[(z,.135,.058) for z in ZS],k%2,round_=.45,top=.2),["MILL_timber"],X,col=1) if X else 0
RX=[[] for _ in range(6)]; tie=None; LN=2.9
for j,(a,b,f,l) in enumerate(bays):
    Fa,Fb=fr(a),fr(b)
    for i,z in enumerate(ZS):
        A0,B0=[(F@np.array([0,sy,z+dz_,1]))[:3] for F,sy,dz_ in((Fa,(.012 if (j+i)%2 else -.012),-.020+r.normal()*.006),(Fb,(-.012 if (j+i)%2 else .012),-.020+r.normal()*.006))]; 
        if (j,i)==(1,2): B0=B0-[0,0,0]; B0=np.array([*(np.array(b)+(np.array(a)-np.array(b))*.05),Zg(*b)+.36]); nr=np.array([-(b[1]-a[1]),b[0]-a[0]]); nr/=np.linalg.norm(nr); B0[:2]-=nr*.115; A0[:2]-=nr*.01; tie=(A0,B0)      # came out of its slot, hangs in a loop of twine
        if (j,i)==(9,1): c=(np.array(a)+np.array(b))/2; nr=np.array([-(b[1]-a[1]),b[0]-a[0]]); nr/=np.linalg.norm(nr); A0=np.array([*(np.array(a)*.9+np.array(b)*.1+nr*.35),Zg(*a)+.05]); B0=np.array([*(np.array(b)+nr*.7),Zg(*b)+.05])
        x=B0-A0; L=np.linalg.norm(x); x/=L; ex=.075; y=np.cross([0,0,1.],x); y/=np.linalg.norm(y); M=np.eye(4); flip=1 if r.random()<.5 else -1; M[:3,0]=x*(L+2*ex)/LN*flip; M[:3,1]=y*flip; M[:3,2]=np.cross(x,y); M[:3,3]=(A0+B0)/2; RX[int(r.integers(0,6))].append(M@T(rx=r.normal()*.10))
for k in range(6): n+=O.inst(f"e1_rail{k}",*K.rail(np.random.default_rng(400+k),LN,k%2,.052+.004*(k%3)),["MILL_timber"],RX[k],col=1) if RX[k] else 0
# twine round post and rail
A0,B0=tie; q=B0+(A0-B0)/np.linalg.norm(A0-B0)*.10; pp=fr(bays[1][1])[:3,3]; t=np.linspace(0,2*np.pi*3.2,90); c=np.array([(q[0]+pp[0])/2,(q[1]+pp[1])/2,q[2]+.01]); u=np.array([pp[0]-q[0],pp[1]-q[1],0.]); du=np.linalg.norm(u); u/=du; w=np.array([-u[1],u[0],0]); W=np.array([c+u*np.cos(v)*(du/2+.085)+w*np.sin(v)*.088+np.array([0,0,.012*(v/6.28-1.6)+.03*np.cos(v)]) for v in t]); 
from standgeo import SWT; u0,v0,du_,dv=SWT(5-0 if 0 else 4); m=K.tube(W,.0032,7,v0,.02,0); p_,t_,nn,U=m; U[...,0]=(u0+np.mod(U[...,0]*K.SW,du_))/K.SW; n+=O.mesh("e1_twine",p_,t_,nn,U,["MILL_stand"],col=0)
print("posts",len(post),"rails",sum(map(len,RX)),"triangles placed",n); O.end()
