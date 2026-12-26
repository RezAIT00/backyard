"""chips.py: after bake.sh PLANTS / leaves.py / petiole.py. Every bark chip of the beds lies on what is really under it (bed soil, lawn soil, chips below): a height map of 4 mm, chips taken from the lowest up, only downwards.
Positions only, PLANTS.bin in place; may be run again"""
import json,numpy as np,time; import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
E="C:/Backyard/unreal/export/"; F=np.array([.01,-.01,.01]); R=.004; t0=time.time(); rng=np.random.default_rng(3)
X0,Y0=-9.,-1.5; NX,NY=int(18.5/R),int(20/R); H=np.full((NX,NY),-9.,np.float32)
def pts(P,T,step,put=None):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; L=np.maximum(np.linalg.norm(b-a,axis=1),np.maximum(np.linalg.norm(c-a,axis=1),np.linalg.norm(c-b,axis=1))); k=np.clip(np.ceil(L/step),1,400).astype(int); o=[]; a,b,c=(x.astype(np.float32) for x in(a,b,c))
    for n in np.unique(k):      # a regular net on every triangle
        i=np.nonzero(k==n)[0]; u,v=np.meshgrid(np.arange(n+1)/n,np.arange(n+1)/n); q=u+v<=1.0001; u,v=u[q][None,:,None].astype(np.float32),v[q][None,:,None].astype(np.float32)
        for s in range(0,len(i),max(1,600000//u.shape[1])): j=i[s:s+max(1,600000//u.shape[1])]; z=((1-u-v)*a[j][:,None]+u*b[j][:,None]+v*c[j][:,None]).reshape(-1,3); put(z) if put else o.append(z)
    return np.concatenate(o) if o else None
def cell(q): i=((q[:,0]-X0)/R).astype(int); j=((q[:,1]-Y0)/R).astype(int); return i,j,(i>=0)&(j>=0)&(i<NX)&(j<NY)
def load(f,m): f.seek(m["off"]); P=(np.frombuffer(f.read(m["nv"]*12),np.float32).reshape(-1,3)+np.array(m.get("at",(0,0,0)),np.float32))*F; return P,np.frombuffer(f.read(m["nt"]*12),np.int32).reshape(-1,3)
J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","r+b"); L=json.load(open(E+"LAWN_SOIL.json")); fl=open(E+"LAWN_SOIL.bin","rb"); n=0
def low(q): i,j,ok=cell(q); np.maximum.at(H,(i[ok],j[ok]),q[ok,2])
cb=np.array([[m["at"][0]*.01-m["size"][0]/2-.25,m["at"][0]*.01+m["size"][0]/2+.25,-m["at"][1]*.01-m["size"][1]/2-.25,-m["at"][1]*.01+m["size"][1]/2+.25] for m in J["meshes"] if "_chips" in m["name"]]); M=np.zeros((190,200),bool)
for b in cb: M[max(int((b[0]-X0)*10),0):int((b[1]-X0)*10)+1,max(int((b[2]-Y0)*10),0):int((b[3]-Y0)*10)+1]=1
def near(c): i,j=((c[:,0]-X0)*10).astype(int),((c[:,1]-Y0)*10).astype(int); ok=(i>=0)&(j>=0)&(i<190)&(j<200); return ok&M[np.clip(i,0,189),np.clip(j,0,199)]
for g,ms in ((f,[m for m in J["meshes"] if m["name"].startswith("PLANTS_bed")]),(fl,[m for m in L["meshes"] if "at" in m and m["name"]!="LAWN_walk"])):
    for m in ms:
        P,T=load(g,m); k=(P[T][:,:,0].max(1)>X0)&(P[T][:,:,1].max(1)>Y0); k&=near(P[T].mean(1)); pts(P,T[k],R*.9,low); n+=1; print('under',m['name'],k.sum())
ch=[m for m in J["meshes"] if "_chips" in m["name"]]; D=[]; al=[]
for a,m in enumerate(ch):
    P,T=load(f,m); key=np.round(P/.0004).astype(np.int64); _,iv=np.unique(key,axis=0,return_inverse=True); iv=iv.reshape(-1); t=iv[T]; q=iv.max()+1; _,l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(q,q)),directed=False); lv=l[iv]; lt=lv[T[:,0]]; P=P.astype(np.float64).copy(); D.append([m,P])
    o=np.argsort(lt,kind="stable"); _,s=np.unique(lt[o],return_index=True); ov=np.argsort(lv,kind="stable"); uv,sv=np.unique(lv[ov],return_index=True); V=dict(zip(uv,np.split(ov,sv[1:]))); 
    for p in np.split(o,s[1:]): v=V[lt[p[0]]]; al.append((P[v,2].min(),a,p,v))
    D[-1].append(T)
al.sort(key=lambda t:t[0]); dr=[]; no=0
for z,a,p,v in al:
    m,P,T=D[a]; q=pts(P,T[p],R*.9); i,j,ok=cell(q); i,j,q=i[ok],j[ok],q[ok]
    if not len(q): no+=1; continue
    h=H[i,j]; g=(q[:,2]-h)[h>-8]
    if not len(g): no+=1; continue
    d=np.percentile(g,1.5)      # a splinter may sink in, the chip has to lie
    if d>.0025: P[v,2]-=d-.0005; q[:,2]-=d-.0005; dr.append(d)
    if True: np.maximum.at(H,(i,j),q[:,2])
dr=np.array(dr); print("chips",len(al),"lowered",len(dr),"median %.1f cm, most %.1f cm"%(np.median(dr)*100,dr.max()*100),"over nothing",no)
for m,P,T in D: f.seek(m["off"]); f.write((P/F-np.array(m["at"],np.float64)).astype(np.float32).tobytes())
f.close(); print("s",round(time.time()-t0))
