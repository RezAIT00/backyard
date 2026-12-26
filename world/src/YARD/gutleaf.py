"""gutleaf.py: faults 62 and 71. The shed gutter was raised, the fallen leaves in it and at the roof edge kept their old places: some came out under the gutter, some hung in the air below the roof plate.
Every fallen leaf near the gutter is laid into the trough: turned flat enough, moved between the walls, then lifted until no point of it is below the inside of the gutter. Leaves on the roof stay. Can be repeated.   python gutleaf.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fprobe as FP
E=FP.E; Y=json.load(open(E+"YARD.json")); m=next(m for m in Y["meshes"] if m["name"]=="YARD_shed_gutter"); G,T=FP.read(open(E+"YARD.bin","rb"),m)[:2]
# inside of the trough: highest gutter surface that faces up, per y slice and x
Y0,Y1=-1591.,-1402.; ys=np.arange(Y0,Y1,5.); xs=np.arange(489.,502.5,.5); t=G[T]; fl=np.full((len(ys),len(xs)),np.nan)
def hit(x,y):
    a,b,c=t[:,0],t[:,1],t[:,2]; d=(b[:,0]-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(b[:,1]-a[:,1]); ok=np.abs(d)>1e-9; d=np.where(ok,d,1); u=((x-a[:,0])*(c[:,1]-a[:,1])-(c[:,0]-a[:,0])*(y-a[:,1]))/d; v=((b[:,0]-a[:,0])*(y-a[:,1])-(x-a[:,0])*(b[:,1]-a[:,1]))/d; k=ok&(u>=0)&(v>=0)&(u+v<=1); z=(a[:,2]+u*(b[:,2]-a[:,2])+v*(c[:,2]-a[:,2]))[k]; z=z[(z>147)&(z<157)]; return z.max() if len(z) else np.nan
for i,y in enumerate(ys):
    for j,x in enumerate(xs): fl[i,j]=hit(x,y)
print("floor of the trough z",np.nanmin(fl,1).round(1).tolist()); prof=np.where(np.isfinite(fl),fl,np.nanmax(fl)); 
L=json.load(open(E+"LITTER.json")); f=open(E+"LITTER.bin","rb"); rng=np.random.default_rng(71); n=0; low0=[]; low1=[]
def under(V):
    i=np.clip(((V[:,1]-Y0)/5).round().astype(int),0,len(ys)-1); j=np.clip(((V[:,0]-489)/.5).round().astype(int),0,len(xs)-1); return (prof[i,j]-V[:,2]).max()
for m in L["meshes"]:
    if not m["name"].startswith("TREES_fallen") or "inst" not in m: continue
    p=E+m["name"]+".inst"; X=np.fromfile(p,np.float32).reshape(-1,4,4).copy(); c=X[:,:3,3]; k=np.nonzero((c[:,0]>488)&(c[:,0]<501.5)&(c[:,1]>Y0-6)&(c[:,1]<Y1+8)&(c[:,2]>140)&(c[:,2]<162))[0]
    if not len(k): continue
    V=FP.read(f,dict(m,at=[0,0,0]))[0].astype(float);      # local, cm; the matrices are column style: M @ v
    for i in k:
        A=X[i,:3,:3].astype(float); s=np.linalg.norm(A,axis=0).mean(); W=V@A.T+c[i]; low0.append(under(W))
        q=rng.normal(0,.30,2); z=np.array([q[0]*.5,q[1],1.]); z/=np.linalg.norm(z); a=rng.uniform(0,6.283); x=np.array([np.cos(a),np.sin(a),0]); x-=z*(x@z); x/=np.linalg.norm(x); R=np.stack([x,np.cross(z,x)*np.sign(np.linalg.det(A)),z],1)
        if s*np.ptp(V,axis=0)[:2].max()>9.4: s*=9.4/(s*np.ptp(V,axis=0)[:2].max())
        B=R*s; W=V@B.T; o=np.array([495.4-(W[:,0].max()+W[:,0].min())/2+rng.uniform(-.6,.6),np.clip(c[i,1],Y0+7,Y1-7),0.]); W=W+o; o[2]=under(W)+rng.uniform(.1,.5)+(rng.random()<.35)*rng.uniform(.5,1.8); X[i,:3,:3]=B; X[i,:3,3]=o; low1.append(under(V@B.T+o)); n+=1
    X.astype(np.float32).tofile(p)
print("leaves laid into the gutter",n,"| below its inside before: %d, worst %.1f cm | after: %d, worst %.2f cm"%((np.array(low0)>.3).sum(),max(low0),(np.array(low1)>0).sum(),max(low1)))
