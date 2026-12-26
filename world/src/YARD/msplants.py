"""msplants.py: scanned plants (Megascans, Fab licence: only inside the game, files never public) in the garden, cut along their outline by FLORA's ms.py, so no picture with holes.
 dandelions = the three scanned rosettes in the places of LAWN_dand*, dandf*, dandc* (those modelled ones go out of LAWN.json); dead leaves of the beds = single leaves out of three scans, lying on the chips; grass clumps at the foot of fence, shed and posts where no mower gets.
Meshes LITTER_ms_* in LITTER.bin (old ones are taken out first, so it can run again). vertex colour: r wind weight, g phase, b height above the root /.25 m, a light let through. per instance: tone.   python msplants.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H,H+"/../FLORA"]; import ms,fprobe as FP; from mend_io import wr; from PIL import Image; from scipy.spatial import cKDTree
E=FP.E; rng=np.random.default_rng(61); L=json.load(open(E+"LITTER.json")); f=open(E+"LITTER.bin","r+b"); L["meshes"]=[m for m in L["meshes"] if not m["name"].startswith("LITTER_ms_")]
ms.KEYS.update(msgc1="grass_clumps_qmbr2_mid",msgc2="grass_clumps_rbojr_mid",msgc3="grass_clumps_rbptq_mid"); ms.GAIN.update(msgc1=1.0,msgc2=1.0,msgc3=1.0)
def arr(key,v,px):
    m=ms.get(key,v,px=px); V,T,N,U,C,S=m.get(); return V.astype(float),T,N,U.astype(np.float32)
def add(name,slot,V,T,N,U,wind,tr,ph=None):
    z=np.clip(V[:,2]/.25,0,1); c=np.stack([np.clip(z*wind,0,1),np.full(len(V),.5) if ph is None else ph,z,np.full(len(V),tr)],1); q=dict(name=name,slots=[["ms",slot]],cscale=1,opt=dict(col=0),nocol=True); u=U.copy(); u[:,1]=1-u[:,1]; wr(f,q,V,T,N[T],u[T],c[T],np.zeros(len(T),np.int32)); L["meshes"].append(q); return q
def mats(p,yaw,s,sz=None,tilt=None,td=None):
    """film matrices -> the engine's (.inst)"""
    n=len(p); c,s_=np.cos(yaw),np.sin(yaw); R=np.zeros((n,3,3)); R[:,0,0]=c; R[:,0,1]=-s_; R[:,1,0]=s_; R[:,1,1]=c; R[:,2,2]=1
    if tilt is not None: ax=np.stack([-np.sin(td),np.cos(td),0*td],1); K=np.zeros((n,3,3)); K[:,0,2]=ax[:,1]; K[:,1,2]=-ax[:,0]; K[:,2,0]=-ax[:,1]; K[:,2,1]=ax[:,0]; R=(np.eye(3)+np.sin(tilt)[:,None,None]*K+(1-np.cos(tilt))[:,None,None]*(K@K))@R
    M=np.zeros((n,4,4)); M[:,:3,:3]=R*np.stack([s,s,s if sz is None else sz],1)[:,None,:]; M[:,:3,3]=p; M[:,3,3]=1; F=np.diag([1.,-1,1,1]); X=F@M@F; X[:,:3,3]*=100; return X
def place(q,X,tone):
    n=q["name"]; q.pop("at"+"",None) if 0 else None; at=np.array(q["at"]); X=X.copy(); X[:,:3,3]+=np.einsum("nij,j->ni",X[:,:3,:3],at); q.pop("at"); X.astype(np.float32).tofile(E+n+".inst"); np.asarray(tone,np.float32).reshape(-1,1).tofile(E+n+".cust"); q["inst"]=len(X); q["ncust"]=1
film=lambda n:(lambda a:a[:,:3,3]*np.array([.01,-.01,.01]))(np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4).astype(float))
# ---- dandelions
LJ=json.load(open(E+"LAWN.json")); names=sorted({os.path.basename(x)[:-5] for x in __import__("glob").glob(E+"LAWN_dan*.inst")}); pts={"dand":[],"dandf":[],"dandc":[]}; [pts[n.split("_")[1]].append(film(n)) for n in names]; pts={k:np.concatenate(v) for k,v in pts.items()}; print("dandelions",{k:len(v) for k,v in pts.items()})
D={v:arr("msdan",v,9.) for v in "ABC"}; big=np.concatenate([pts["dandf"],pts["dandc"]]); small=pts["dand"]; i=rng.permutation(len(big)); j=rng.permutation(len(small)); G=dict(A=np.concatenate([big[i[::2]],small[j[::5]]]),C=np.concatenate([big[i[1::2]],small[j[1::5]]]),B=np.concatenate([small[j[2::5]],small[j[3::5]],small[j[4::5]]]))
for v,p in G.items():
    n=len(p); q=add(f"LITTER_ms_dan{v}","dan",*D[v],.0,.30); s=rng.uniform(.50,.78,n) if v!="B" else rng.uniform(.62,.95,n); place(q,mats(p+[0,0,.004],rng.uniform(0,6.283,n),s,s*rng.uniform(.62,.92,n),np.abs(rng.normal(0,.05,n)),rng.uniform(0,6.283,n)),rng.uniform(.82,1.15,n))
LJ["meshes"]=[m for m in LJ["meshes"] if not m["name"].startswith("LAWN_dan")]; LJ["msdan"]=1; json.dump(LJ,open(E+"LAWN.json","w"))
# ---- single dead leaves
leaves=[]
for key,v,want in (("msdl3","B",9),("msdl2","B",4),("msdl1","B",3)):
    V,T,N,U=arr(key,v,14.); im=np.asarray(Image.open(f"{ms.R}/flora/tex/FL_{key}_col.jpg").convert("RGB").resize((512,512)),float)/255; im=np.where(im<.04045,im/12.92,((im+.055)/1.055)**2.4); l=FP.pieces(V*100,T); b=np.bincount(l); c=[]
    for k in np.nonzero(b>250)[0]:
        t=l==k; w=np.unique(T[t]); u=U[w]; col=im[np.clip(((1-u[:,1]%1)*512).astype(int),0,511),np.clip((u[:,0]%1*512).astype(int),0,511)].mean(0); size=np.sort(np.ptp(V[w],axis=0))[::-1]
        if col[0]>col[1]*1.08 and .025<size[0]<.14: c.append((col,k,size[0]))
    c=[c[i] for i in rng.permutation(len(c))[:want]]; print(key,"leaves",(b>250).sum(),"taken",[(x[0].round(3).tolist(),round(x[2],3)) for x in c])
    for col,k,size in c: w,i=np.unique(T[l==k],return_inverse=True); X=V[w]; o=X.mean(0); o[2]=np.percentile(X[:,2],8); leaves.append((key[2:],X-o,i.reshape(-1,3),N[w],U[w],size))
P=np.concatenate([film(f"LITTER_chip_{a}") for a in "abcd"]); K=cKDTree(P[:,:2]); den=np.array([len(x) for x in K.query_ball_point(P[:,:2],.10)]); ok=np.nonzero(den>6)[0]; edge=np.minimum(np.minimum(abs(P[:,0]+8.05),abs(P[:,0]-8.05)),abs(P[:,1]-17.05)); w=(.35+1.5*np.exp(-edge[ok]/.35)); pick=rng.choice(ok,1500,False,w/w.sum()); xy=P[pick,:2]+rng.normal(0,.02,(1500,2)); keep=(edge[pick]>.10); xy=xy[keep]; keep=np.ones(len(xy),bool)
top=np.array([P[x,2].max() if x else np.nan for x in K.query_ball_point(xy,.035)]); k=np.isfinite(top); xy,top=xy[k],top[k]; pile=cKDTree(xy); lift=np.zeros(len(xy))
for a in range(len(xy)):      # a leaf that comes later lies on the ones before
    n_=[x for x in pile.query_ball_point(xy[a],.03) if x<a]
    if n_: lift[a]=max(lift[n_].max()+.005,0)
which=rng.integers(0,len(leaves),len(xy))
for i,(key,X,T,N,U,size) in enumerate(leaves):
    k=np.nonzero(which==i)[0]; n=len(k); q=add(f"LITTER_ms_leaf{i:02d}",key,X,T,N,U,0.,.18); flip=rng.random(n)<.45; t=np.abs(rng.normal(0,.22,n))+np.where(flip,np.pi,0); s=rng.uniform(.8,1.15,n)*np.clip(.075/size,.8,1.35); place(q,mats(np.c_[xy[k],top[k]+.009+lift[k]],rng.uniform(0,6.283,n),s,None,t,rng.uniform(0,6.283,n)),rng.uniform(.62,1.15,n))
print("dead leaves",len(xy))
# ---- grass clumps: fence feet, shed wall, posts
import lawnmaps as LM; from lawnmaps import ground
C=[]
for a,b,nx in (((-7.78,3.0),(-7.78,16.6),(1,0)),((7.78,4.5),(7.78,13.4),(-1,0)),((-7.4,16.78),(4.4,16.78),(0,-1)),((5.0,14.2),(5.0,15.8),(-1,0))):
    a,b=np.array(a),np.array(b); L_=np.linalg.norm(b-a); n=int(L_*1.25); t=rng.random(n); C.append(np.c_[a+(b-a)*t[:,None]+np.array(nx)*rng.uniform(0,.35,n)[:,None]])
C=np.concatenate(C+[np.array([[4.42,6.30],[4.20,6.50],[2.05,10.35],[2.45,10.80],[-3.75,10.62],[-4.45,10.05],[-4.62,10.8]])]); print("clump places",len(C)); z=ground.z(C[:,0],C[:,1]); S=[]
for key,v in (("msgc1","B"),("msgc1","C"),("msgc2","B"),("msgc3","B"),("msgc3","C")):
    V,T,N,U=arr(key,v,8.); l=FP.pieces(V*100,T); pc=np.zeros(len(V)); pc[T.ravel()]=np.repeat(l,3); S.append((key,v,V,T,N,U,(pc*.618)%1)); print(key,v,"triangles",len(T),"size",np.ptp(V,axis=0).round(2))
which=rng.integers(0,len(S),len(C))
for i,(key,v,V,T,N,U,ph) in enumerate(S):
    k=np.nonzero(which==i)[0]; n=len(k); q=add(f"LITTER_ms_{key[2:]}{v}",key[2:],V,T,N,U,1.,.42,ph); s=rng.uniform(.45,.75,n) if v!="C" or key=="msgc1" else rng.uniform(.8,1.1,n); place(q,mats(np.c_[C[k],z[k]-.006],rng.uniform(0,6.283,n),s,s*rng.uniform(.85,1.2,n)),rng.uniform(.8,1.12,n))
f.close(); L["msplants"]=1; json.dump(L,open(E+"LITTER.json","w")); print("ms meshes",sum("_ms_" in m["name"] for m in L["meshes"]),"unique tris",sum(m["nt"] for m in L["meshes"] if "_ms_" in m["name"]),"placed M",round(sum(m["nt"]*m["inst"] for m in L["meshes"] if "_ms_" in m["name"])/1e6,1))
for k in ("msdan","msdl1","msdl2","msdl3","msgc1","msgc2","msgc3"): c=np.asarray(Image.open(f"{ms.R}/flora/tex/FL_{k}_col.jpg").convert("RGB"),float)/255; al=ms.alpha(k)>.2; c=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)[al]; print(k,"albedo",c.mean(0).round(3))
