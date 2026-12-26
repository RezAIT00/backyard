"""fence13.py: N13, the white farmhouse: old white board fence on the places of the plain rail fence of STREET (fence_old.json). Six boards, three posts as instances; one board hangs from its last nail, one is gone, one is new wood"""
import json,numpy as np,sys; import out as O,kit as K; from out import plan
r=np.random.default_rng(13); A=np.array(json.load(open(O.H+"/fence_old.json"))["N13"])[:,:3]; Zg=lambda x,y:float(plan.surface(x,y)); PXB=2.6
run=lambda *q:[tuple(A[i,:2]) for i in q]; p=A[:,:2]
def near(x,y): return tuple(p[np.argmin(np.hypot(p[:,0]-x,p[:,1]-y))])
R=[[near(*q) for q in L] for L in ([(225.9,-17.2),(228.36,-17.76),(230.8,-18.34),(233.25,-18.9),(235.7,-19.5),(238.1,-20.1),(240.6,-20.7)],[(241.95,-21.24),(244.5,-22.55),(247.04,-23.86),(249.58,-25.18)],[(252.4,-27.26),(253.97,-28.6),(255.55,-29.9)],
  [(225.9,-17.2),(227.4,-14.9),(228.96,-12.65),(230.5,-10.4),(232.0,-8.1),(233.5,-5.9),(235.05,-3.6),(236.6,-1.4),(238.1,.9)],[(255.55,-29.9),(257.0,-27.7),(258.5,-25.6),(259.96,-23.4),(261.4,-21.2),(262.9,-19.0),(264.4,-16.8)])]
H=1.24; ZB=(.20,.555,.91); posts={}; bays=[]
for L in R:
    d=np.diff(np.array(L),axis=0); h=np.arctan2(d[:,1],d[:,0])
    for i,q in enumerate(L):
        if q not in posts: a=h[min(i,len(h)-1)]; posts[q]=dict(a=a+r.normal()*.03,tx=r.normal()*.018,ty=r.normal()*.022,k=int(r.integers(0,3)),dz=r.normal()*.012)
    bays+=[(L[i],L[i+1],i==0,i==len(L)-2) for i in range(len(L)-1)]
def frame(q): o=posts[q]; return O.M(q[0],q[1],Zg(*q)+o["dz"],o["a"],1.,o["tx"],o["ty"])
O.begin(["w13"]); 
for k in range(3):
    X=[frame(q) for q in posts if posts[q]["k"]==k]; rr=np.random.default_rng(40+k); B=.10; k2=k%2
    # sawn post 10x10 with a sloped top, its four sides on the four strips of the sheet
    s=np.array([0,.1,.2,.3,.4]); c=np.array([[-1,-1],[1,-1],[1,1],[-1,1]])*.05; ed=[]; vv=[]
    for i in range(4): a,b=c[i],c[(i+1)%4]; q=(b-a)/.1; ed+=[a+q*t for t in(.004,.05,.096)]; vv+=[1.08+i*.1+t for t in(.004,.05,.096)]
    zs=np.concatenate([[-.3],np.arange(-.06,H-.03,.05),[H-.02,H]]); J=np.stack([np.concatenate([np.array(ed)*(1. if z<H-.001 else .82),np.full((12,1),z)],1) for z in zs]); J[:,:,:2]+=(rr.normal(size=(len(zs),12,2))*.0007); J[-2:,:,2]+=J[-2:,:,0]*.12; O.inst(f"w13_post{k}",*K.skin(J,np.clip(zs+.06,0,1.44)+(k2*2048*K.PX),np.array(vv+[1.48]),(None,(1.9+.15*k,.2+.25*k,0))),["MILL_white"],X,col=1)
XB=[[] for _ in range(6)]; new=[]; n=0; hang=[(1,0,2),(4,2,0)]; gone=[(0,3,0),(3,5,1)]
for j,(a,b,f,l) in enumerate(bays):
    Fa,Fb=frame(a),frame(b); 
    for z,zb in enumerate(ZB):
        n+=1; key=None
        A0,B0=[(F@np.array([0,0,zb,1]))[:3] for F in(Fa,Fb)]; d=B0-A0; L=np.linalg.norm(d); x=d/L; up=(Fa[:3,2]+Fb[:3,2])/2; y=np.cross(up,x); y/=np.linalg.norm(y); up=np.cross(x,y); e0,e1=(.05 if f else -.001),(.05 if l else -.001)
        # the board sits on the side of the road (runs go with the house on the left: road = -y for the front; for the side fences outside)
        sd=-1. if j<13 or j>=21 else 1.; A1=A0-x*e0+y*sd*(.05+.0125)+up*r.normal()*.006; Ln=L+e0+e1; M=np.eye(4); M[:3,0]=x*Ln/PXB; M[:3,1]=y*(1 if sd<0 else -1); M[:3,2]=up; 
        if sd>0: M[:3,0]*=-1; A1=A1+x*Ln      # turned round: the nails look outwards
        M[:3,3]=A1; 
        if (j,z) in ((2,0),(17,1)): continue                 # gone for years
        if (j,z)==(5,2):                                     # hangs from the nails of its left end, the other end lies in the grass
            g=Zg(*(np.array(b)))+.03; ang=-np.arcsin(min((A1[2]-g+.0)/PXB,.9)); c_,s_=np.cos(ang),np.sin(ang); D=np.eye(4); D[:3,:3]=[[c_,0,-s_],[0,1,0],[s_,0,c_]]; M=M@D
        if (j,z)==(8,1): new.append(M); continue             # mended with raw wood
        XB[int(r.integers(0,6))].append(M)
for k in range(6):
    rr=np.random.default_rng(60+k); e=int(rr.integers(0,23)); m=K.slab(2.6,.15,.025,.36*(k%3),0.,rr,.0035,.026,1.0,ends=((2.62+.075,.043*e+.0125,np.pi/2),(2.62+.075,.043*(e+1)+.0125,np.pi/2)))
    if k>=3: P,T,N,U=m; P=P*[-1,1,1]+[2.6,0,0]; m=(P,T[:,::-1],(N*[-1,1,1])[:,::-1],U[:,::-1])      # mirror image: another board
    if XB[k]: O.inst(f"w13_board{k}",*m,["MILL_white"],XB[k],col=1)
rr=np.random.default_rng(5); O.inst("w13_new",*K.slab(2.6,.14,.025,1678*K.PX,.2,rr,.003,.026,1.),["MILL_timber"],new,col=1); print("bays",len(bays),"posts",len(posts),"boards",sum(map(len,XB))+len(new)); O.end()
