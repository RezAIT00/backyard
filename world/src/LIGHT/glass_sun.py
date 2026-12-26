"""glass_sun.py PATCH   which see-through meshes of a patch are in the sun, and how much of their area (exports, no Unreal). Panes facing away from the sun or fully shaded cannot flash. LIGHT"""
import sys, numpy as np; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/WORLD/inspect"); import load, checks as C
W,t=load.load(sys.argv[1]); s=C.Scene(W,t); S=np.array([-.434084,.694680,.573576]); rng=np.random.default_rng(1); out={}
for m in np.nonzero(s.glass)[0]:
    I=np.nonzero(t.tmesh==m)[0]; T=t.T[t.off[m]:t.off[m+1]].reshape(-1,3,3).astype(float)
    for i in I[:6]:
        M=np.asarray(t.M[i]); V=np.einsum("ij,nkj->nki",M[:,:3],T)+M[:,3]; n=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]); a=np.linalg.norm(n,axis=1)/2; A=a.sum()
        if A<.05: continue
        q=rng.choice(len(a),300,p=a/A); u=np.sort(rng.random((300,2)),1); w=np.c_[u[:,0],u[:,1]-u[:,0],1-u[:,1]]; P=np.einsum("nk,nkj->nj",w,V[q]); d=np.full(300,2e-3); free=np.ones(300,bool); live=np.ones(300,bool)
        for _ in range(10):
            z,t2,i2=t.ray(P+S*d[:,None],np.tile(S,(300,1)),40.); h=np.isfinite(z)&live; live&=h
            if not h.any(): break
            pc=t.base[np.maximum(i2,0)]+t.tc[np.maximum(t2,0)]; g=s.glass[s.mesh[pc]]; free[h&~g]=False; live&=g; d[live]+=z[live]+1e-3
        f=abs((n/np.maximum(np.linalg.norm(n,axis=1),1e-9)[:,None])@S); out.setdefault((W["area"][m],W["names"][m]),[]).append((A,free.mean(),(f*a).sum()/A,V.reshape(-1,3).mean(0)))
for k,v in sorted(out.items(),key=lambda x:-max(q[0]*q[1] for q in x[1])):
    v=max(v,key=lambda q:q[0]*q[1]); v[1]>.02 and print(f"{k[0]}:{k[1]:34s} area {v[0]/2:6.2f} m2  in sun {v[1]*100:3.0f} %  cos {v[2]:.2f}  at {v[3].round(1)}")
