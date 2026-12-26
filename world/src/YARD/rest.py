"""rest.py: single things the inspector (inspect.sh HOME float) found in the air. Fallen leaves come straight down until they touch YARD's surfaces (gutter, compost, grill cover ...), never through a leaf below. Four birch shoots move onto their branch. After mulch.py (that one writes the leaves new).   python rest.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP
E=FP.E; S0=np.array([.01,-.01,.01]); L=json.load(open(E+"LITTER.json")); TJ=json.load(open(E+"TREES.json")); Y=json.load(open(E+"YARD.json"))
def geo(f,m): f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3).astype(float); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); return P,T
f=open(E+"YARD.bin","rb"); A=[]
for m in Y["meshes"]:
    if m.get("inst"): continue
    P,T=geo(f,m); A.append((P+np.array(m.get("at",[0,0,0])))[T]*S0)
A=np.concatenate(A); lo=A.min(1); hi=A.max(1); print("YARD triangles",len(A))
def down(q,D):
    """distance straight down from points q to the triangles D, inf without one"""
    a,b,c=D[:,0],D[:,1],D[:,2]; den=(b[:,1]-c[:,1])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,1]-c[:,1]); ok=abs(den)>1e-12; a,b,c,den=a[ok],b[ok],c[ok],den[ok]; out=np.full(len(q),np.inf)
    for i,p in enumerate(q):
        u=((b[:,1]-c[:,1])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[1]-c[:,1]))/den; v=((c[:,1]-a[:,1])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[1]-c[:,1]))/den; k=(u>=0)&(v>=0)&(u+v<=1); d=p[2]-(u*a[:,2]+v*b[:,2]+(1-u-v)*c[:,2])[k]; d=d[d>-.004]
        if len(d): out[i]=d.min()
    return out
f=open(E+"LITTER.bin","rb"); I={}; todo=[]
boxes=[((4.85,13.7,1.3),(5.2,16.3,1.75)),((6.4,11.6,.0),(8.0,13.0,1.2)),((2.3,-.2,-.3),(3.6,1.2,1.3))]      # gutter, compost, grill and gas bottle
for m in L["meshes"]:
    if not m["name"].startswith("TREES_fallen"): continue
    X=np.fromfile(E+m["name"]+".inst",np.float32).reshape(-1,4,4); I[m["name"]]=X; p=X[:,:3,3]*S0; V=geo(f,m)[0]; V=V[::max(1,len(V)//60)]
    for i in np.nonzero(np.any([np.all((p>np.array(a))&(p<np.array(b)),axis=1) for a,b in boxes],axis=0))[0]: todo.append((p[i,2],m["name"],i,((X[i,:3,:3]@V.T).T+X[i,:3,3])*S0))
todo.sort(key=lambda t:t[0]); top={}; far=[]; C=.008      # from the lowest up; top = height of what lies there already, cells of 8 mm
for z,name,i,w in todo:
    k=np.all((lo[:,:2]<w[:,:2].max(0)+.01)&(hi[:,:2]>w[:,:2].min(0)-.01),axis=1)&(lo[:,2]<w[:,2].max()); d=down(w,A[k]); c=[tuple(x) for x in np.floor(w[:,:2]/C).astype(int)]; e=np.array([z_-top[q] if q in top and z_-top[q]>-.004 else np.inf for z_,q in zip(w[:,2],c)]); g=np.minimum(d,e); g=np.percentile(g[np.isfinite(g)],8) if np.isfinite(g).sum()>3 else 0
    if .004<g<.06: I[name][i,2,3]-=(g-.0005)*100; w[:,2]-=g-.0005; far.append(g)
    for q,z_ in zip(c,w[:,2]): top[q]=max(top.get(q,-9),z_)
for n,X in I.items(): X.tofile(E+n+".inst")
print("leaves in the three places",len(todo),"let down",len(far),"by mm",(np.percentile(far,[10,50,90,100])*1000).round(1).tolist() if far else "")
f=open(E+"TREES.bin","rb"); w=next(m for m in TJ["meshes"] if m["name"]=="TREES_birch_wood"); P,T=geo(f,w); W=((P+np.array(w.get("at",[0,0,0])))*S0)[T]
def near(q,D):
    """closest point on the triangles D to q (dense points on them, 1 mm)"""
    b=np.array([(i,j,24-i-j) for i in range(25) for j in range(25-i)])/24; p=np.einsum("bk,nkj->nbj",b,D).reshape(-1,3); d=np.linalg.norm(p-q,axis=1); return p[d.argmin()],d.min()
for name,at in (("TREES_bshoot_12",(2.73,13.97,1.37)),("TREES_bshoot_12",(3.66,15.84,2.29)),("TREES_bshoot_05",(2.74,13.64,2.35)),("TREES_bshoot_18",(1.76,14.53,3.58))):
    m=next(m for m in TJ["meshes"] if m["name"]==name); X=np.fromfile(E+name+".inst",np.float32).reshape(-1,4,4); V=geo(f,m)[0]; c=(X[:,:3,:3]@((V.min(0)+V.max(0))/2)+X[:,:3,3])*S0; d=np.linalg.norm(c-at,axis=1); i=d.argmin(); r=np.linalg.norm(V,axis=1); base=((X[i,:3,:3]@V[r.argmin()])+X[i,:3,3])*S0; box=np.all((W.min(1)<base+.12)&(W.max(1)>base-.12),axis=1); p,g=near(base,W[box]) if box.any() else (base,9)
    print(name,"instance",i,"centre off by m",d[i].round(3),"stem end to wood mm",round(g*1000,1),"size cm",np.ptp(V,axis=0).round(1).tolist(),end=" ")
    if d[i]<.08 and .002<g<.09: X[i,:3,3]+=((p-base)/S0).astype(np.float32); X.tofile(E+name+".inst"); print("moved")
    else: print("left")
