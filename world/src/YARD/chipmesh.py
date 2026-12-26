"""chipmesh.py: the bark chips of the beds were flat-sided blocks (WORLD's fault 15) in 222 meshes. Now every chip is one of four photo-scanned pieces of bark (Poly Haven bark_debris_01, CC0, debris.py), in the place, direction and size of the film's chip.
LITTER gets LITTER_chip_a..d with 44 000 placements, per instance: grey-red, tone. PLANTS loses the blocks, its .bin is written again without the dead parts. Flag "scanchips". After chips.py"""
import json,os,sys,numpy as np,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP,bywrite as W
E=FP.E; t0=time.time(); rng=np.random.default_rng(15); J=json.load(open(E+"PLANTS.json")); L=json.load(open(E+"LITTER.json")); assert not J.get("scanchips"); f=open(E+"PLANTS.bin","rb"); F=np.array([.01,-.01,.01]); Z=np.load("C:/Backyard/assets/YARD_debris.npz"); cen=[];rot=[];dim=[]
for m in J["meshes"]:
    if "_chips" not in m["name"]: continue
    f.seek(m["off"]); P=((np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+np.array(m["at"],np.float32))*F).astype(float); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); l=FP.pieces(P*100,T); o=np.argsort(l,kind="stable")
    for t in np.split(o,np.nonzero(np.diff(l[o]))[0]+1):
        V=P[np.unique(T[t])]; c=V.mean(0); e=np.linalg.eigh(np.cov((V-c).T))[1][:,::-1]; e=e*np.array([1 if rng.random()<.5 else -1,1,np.sign(e[2,2]) or 1]); e[:,1]=np.cross(e[:,2],e[:,0]); s=(V-c)@e; lo,hi=s.min(0),s.max(0); cen.append(c+e@((lo+hi)/2)); rot.append(e); dim.append(hi-lo)
cen,rot,dim=np.array(cen),np.array(rot),np.array(dim); n=len(cen); print("chips",n,"cm",np.round(np.percentile(dim*100,[5,50,95],axis=0),2).tolist())
dim[:,1]=np.clip(dim[:,1],.24*dim[:,0],.62*dim[:,0]); dim[:,2]=np.clip(dim[:,2],.10*dim[:,0],.24*dim[:,0]); cen-=rot[:,:,2]*(dim[:,2]*.10)[:,None]      # a rough chip lies a little deeper than a flat one
A=W.Area("CHIPS"); kind=rng.integers(0,4,n)
for k,h in enumerate("abcd"):
    P,T,U,N=[Z[f"bark_debris_01_{h}_LOD3|{q}"] for q in "PTUN"]; P=P.astype(float); c=P.mean(0); e=np.linalg.eigh(np.cov((P-c).T))[1][:,::-1]; e[:,1]=np.cross(e[:,2],e[:,0]); q=(P-c)@e; lo,hi=q.min(0),q.max(0); s=(hi-lo).max(); q=(q-(lo+hi)/2)/s*.06      # a chip of 6 cm
    w=(N.reshape(-1,3)@e); A.mesh("LITTER_chip_"+h,q,T,N=w.astype(np.float32),uv=[U.reshape(-1,2)],slots=[("chip","bark")],shape=0); z=kind==k; d=(hi-lo)/s*.06; M=np.zeros((z.sum(),4,4)); M[:,:3,:3]=rot[z]*(dim[z]/d)[:,None,:]; M[:,:3,3]=cen[z]; M[:,3,3]=1; A.place("LITTER_chip_"+h,M,np.stack([rng.beta(1.6,1.6,z.sum()),rng.lognormal(0,.28,z.sum()).clip(.5,1.7)],1)); print(h,z.sum(),"triangles",len(T))
A.done(); g=open(E+"LITTER.bin","ab"); b=open(E+"CHIPS.bin","rb").read(); o=g.tell(); g.write(b); g.close()
for m in A.J["meshes"]: m["off"]+=o; L["meshes"].append(m)
L["scanchips"]=1; json.dump(L,open(E+"LITTER.json","w")); os.remove(E+"CHIPS.bin"); os.remove(E+"CHIPS.json")
J["meshes"]=[m for m in J["meshes"] if "_chips" not in m["name"]]; J["scanchips"]=1; g=open(E+"PLANTS.new","wb"); a=os.path.getsize(E+"PLANTS.bin")
for m in J["meshes"]: k=m["nv"]*12+m["nt"]*(12+36+24*m.get("nuv",1)+48+4); f.seek(m["off"]); m["off"]=g.tell(); g.write(f.read(k))
f.close(); g.close(); json.dump(J,open(E+"PLANTS.json","w")); os.replace(E+"PLANTS.new",E+"PLANTS.bin"); print("PLANTS.bin MB",a//10**6,"->",os.path.getsize(E+"PLANTS.bin")//10**6,"meshes",len(J["meshes"]),"s",round(time.time()-t0))
