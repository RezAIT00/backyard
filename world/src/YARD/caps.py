"""caps.py [test]: closes the open ends of stalks and twigs (PLANTS, solid slot "vc") from 1.5 mm radius up: a fan over the ring, its middle pushed out a little, colour of the ring a bit paler. Flag "caps" in PLANTS.json. Finer ends stay open, nobody sees them. After it: compact.py PLANTS"""
import json,sys,os,time,numpy as np; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components as cc
H=os.path.dirname(os.path.abspath(__file__)); E=H+"/../../../unreal/export/"; A="PLANTS"; test="test" in sys.argv; J=json.load(open(E+A+".json")); assert test or not J.get("caps"),"already done"; f=open(E+A+".bin","rb" if test else "r+b"); t0=time.time(); tot=add=0
for m in J["meshes"]:
    vc=[i for i,s in enumerate(m["slots"]) if s[0]=="vc"]
    if not vc: continue
    k=m.get("nuv") or 1; nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); P=np.fromfile(f,np.float32,nv*3).reshape(-1,3); T=np.fromfile(f,np.int32,nt*3).reshape(-1,3); N=np.fromfile(f,np.float32,nt*9).reshape(-1,3,3); U=[np.fromfile(f,np.float32,nt*6).reshape(-1,3,2) for _ in range(k)]; C=np.fromfile(f,np.float32,nt*12).reshape(-1,3,4); S=np.fromfile(f,np.int32,nt)
    ti=np.nonzero(np.isin(S,vc))[0]; w=np.unique(np.round(P/.002).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); t=w[T[ti]]; ok=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); ti=ti[ok]; t=t[ok]
    if not len(t): continue
    d=np.concatenate([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); raw=np.concatenate([T[ti][:,[0,1]],T[ti][:,[1,2]],T[ti][:,[2,0]]]); tr=np.tile(ti,3); q=np.sort(d,1); q=q[:,0].astype(np.int64)*(w.max()+1)+q[:,1]; _,inv,c=np.unique(q,return_inverse=True,return_counts=True); b=np.nonzero(c[inv.reshape(-1)]==1)[0]
    if not len(b): continue
    D,rw,tb=d[b],raw[b],tr[b]; n=w.max()+1; l=cc(coo_matrix((np.ones(len(D)),D.T),shape=(n,n)),False)[1][D[:,0]]; _,l=np.unique(l,return_inverse=True); l=l.reshape(-1); g=l.max()+1; ne=np.bincount(l,minlength=g); deg=np.bincount(D.ravel(),minlength=n); bad=np.bincount(l,(deg[D]!=2).any(1),g)
    X=P[rw[:,0]].astype(float); ctr=np.stack([np.bincount(l,X[:,j],g) for j in range(3)],1)/ne[:,None]; r=np.sqrt(np.bincount(l,((X-ctr[l])**2).sum(1),g)/ne)
    a=P[rw[:,1]].astype(float)-ctr[l]; ax=np.cross(a,X-ctr[l]); A3=np.stack([np.bincount(l,ax[:,j],g) for j in range(3)],1); ar=np.linalg.norm(A3,axis=1); A3/=ar[:,None]+1e-9; rnd=ar/2/(3.1416*r*r+1e-9)      # 1 = a full circle, a slit or a leaf edge is far below
    use=(ne>=3)&(ne<=32)&(bad==0)&(r>=.15)&(r<4)&(rnd>.35); tot+=int(use.sum()); e=np.nonzero(use[l])[0]
    if not len(e): continue
    ids=np.nonzero(use)[0]; new=np.full(g,-1); new[ids]=nv+np.arange(len(ids)); tip=ctr[ids]+A3[ids]*r[ids,None]*.22
    T2=np.stack([rw[e,1],rw[e,0],new[l[e]]],1); P2=np.concatenate([P,tip.astype(np.float32)]); tri=P2[T2]; fn=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]); fn/=np.linalg.norm(fn,axis=1,keepdims=True)+1e-9
    # how do the normals of this mesh stand to the turning sense of its triangles
    g0=np.cross(P[T[ti][:,1]]-P[T[ti][:,0]],P[T[ti][:,2]]-P[T[ti][:,0]]); sg=np.sign(np.median((g0*N[ti].mean(1)).sum(1))) or 1; N2=np.repeat((fn*sg)[:,None],3,1); col=C[tb[e]].mean(1,keepdims=True).repeat(3,1); col[...,:3]=np.minimum(col[...,:3]*1.25,1)
    add+=len(T2); print(f"{m['name']:26s} ends {len(ids):5d} triangles {len(T2):6d} radius mm {r[ids].min()*10:.1f} to {r[ids].max()*10:.1f}, outwards {float((A3[ids]*1).shape[0])>0}") if len(ids)>150 or test and len(ids)>400 else None
    if test: continue
    f.seek(0,2); m["off"]=f.tell(); m["nv"],m["nt"]=len(P2),nt+len(T2); [f.write(np.ascontiguousarray(x,y).tobytes()) for x,y in [(P2,np.float32),(np.concatenate([T,T2]),np.int32),(np.concatenate([N,N2]),np.float32)]+[(np.concatenate([u,np.zeros((len(T2),3,2))]),np.float32) for u in U]+[(np.concatenate([C,col]),np.float32),(np.concatenate([S,S[tb[e]]]),np.int32)]]
f.close(); print("ends closed",tot,"triangles",add,"s",round(time.time()-t0,1))
if not test: J["caps"]=1; t=E+A+".json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+A+".json")
