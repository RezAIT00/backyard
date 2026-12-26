"""hosta.py: the leaves of the seven hostas new: 6 ribs a side in arcs from stalk to tip as real relief, tissue swollen between them, pointed heart shape, wavy rim, the old slug holes. Old leaf = 137 flat triangles. Place, bend, size and colour of every leaf stay (its old corners give a smooth surface). Own picture export/tex/PLANTS_hosta_new.jpg.
Old meshes are kept in checks/YARD/hosta_before.npz, so it can be repeated. After rounder.py.   python hosta.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[H]; import fprobe as FP; from mend_io import wr; from bywrite import normals; from PIL import Image; from scipy.ndimage import gaussian_filter as gf; from scipy.spatial import cKDTree; from matplotlib.path import Path; import scipy.sparse as sp
E=FP.E; R=H+"/../../../"; J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","r+b"); B=R+"checks/YARD/hosta_before.npz"; M=[m for m in J["meshes"] if m["name"].startswith("PLANTS_hosta")]; F=np.array([.01,-.01,.01]); K=6
def rd(m):
    nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda n,t=np.float32:np.fromfile(f,t,n); P=g(nv*3).reshape(-1,3); T=g(nt*3,np.int32).reshape(-1,3); N=g(nt*9).reshape(-1,3,3); U=g(nt*6).reshape(-1,3,2); C=g(nt*12).reshape(-1,3,4); S=g(nt,np.int32); return (P+np.array(m["at"]))*F,T,N*[1,-1,1],U,C,S
if not os.path.exists(B): np.savez(B,**{f"{m['name']}|{k}":a for m in M for k,a in zip("PTNUCS",rd(m))}); print("kept",B)
Z=np.load(B); r=np.random.default_rng(8)
# ---- picture: u across (-1..1), v from stalk to tip. Mean like the old one
W,L=1024,2048; t,s=np.meshgrid((np.arange(W)+.5)/W*2-1,(np.arange(L)+.5)/L); no=lambda a,b:(lambda q:q/q.std())(gf(r.normal(size=(L,W)),(a,b)))
wob=no(160,30)*.006; x=np.abs(t+wob)*(K+.5); main=np.exp(-((x-np.round(x))/.055)**2)*(np.round(x)>0)*np.clip(1.1-abs(t),0,1)+1.5*np.exp(-((t+wob)/.016)**2)*(1.1-s); fine=np.exp(-(((x*4)%1-.5)/.12)**2)*.22; cross=np.clip(no(1.1,9)-1.5,0,1.2)*.35
lum=1+.035*no(150,90)+.03*no(26,16)+.015*no(4,3)+.15*main+.06*fine+.05*cross-.07*np.clip(np.abs(t)-.9,0,.1)*10-.05*np.abs(np.sin(np.pi*x))**.7*0; im0=(np.asarray(Image.open(R+"scene/backyard-pov-scene/assets/PLANTS/PLANTS_hosta_col.jpg").convert("RGB"),float)/255); im0=np.where(im0<=.04045,im0/12.92,((im0+.055)/1.055)**2.4); uu=np.concatenate([Z[f"{m['name']}|U"][Z[f"{m['name']}|S"]==1].mean(1) for m in M]); mean0=im0[np.clip((uu[:,1]*im0.shape[0]).astype(int),0,im0.shape[0]-1),np.clip((uu[:,0]*im0.shape[1]).astype(int),0,im0.shape[1]-1)].mean(0)      # the film's green where leaves really lie on the picture

hue=np.stack([1+.05*no(90,60)+.10*main,np.ones_like(t),1-.04*no(90,60)+.05*main],-1); col=lum[...,None]*hue*mean0
sp_=np.zeros((L,W)); 
for i in range(26): y0,x0,q=r.integers(80,L-80),r.integers(60,W-60),r.uniform(2,8); yy,xx=np.ogrid[-20:20,-20:20]; sp_[y0-20:y0+20,x0-20:x0+20]=np.maximum(sp_[y0-20:y0+20,x0-20:x0+20],np.exp(-((yy**2*.6+xx**2*2)/q**2)**1.5)) if y0>20 and x0>20 and x0<W-20 else 0
col=col*(1-.75*sp_[...,None])+sp_[...,None]*.75*np.array([.20,.13,.05]); col*=mean0/col.reshape(-1,3).mean(0); col=np.clip(col,0,1); Image.fromarray((np.where(col<=.0031308,col*12.92,1.055*col**(1/2.4)-.055)*255+.5).astype(np.uint8)).save(E+"tex/PLANTS_hosta_new.jpg",quality=95); mean=col.reshape(-1,3).mean(0)
nu,nv=2*K*4+1,44; tt=np.linspace(-1,1,nu); ss=np.linspace(0,1,nv)**1.0; SS,TT=np.meshgrid(ss,tt,indexing="ij"); w=np.where(ss<.36,(1-np.abs((ss-.36)/.36)**2.4).clip(0)**.62,(1-((ss-.36)/.64).clip(0,1)**1.75).clip(0)**.95); w=np.maximum(w,.012); idx=np.arange(nu*nv).reshape(nv,nu); a,b,c,d=idx[:-1,:-1],idx[:-1,1:],idx[1:,1:],idx[1:,:-1]; FF=np.concatenate([np.stack([a,b,c],-1).reshape(-1,3),np.stack([a,c,d],-1).reshape(-1,3)]); basis=lambda s,t:np.stack([s**i*t**j for i in range(5) for j in range(4) if i+j<=6],-1)
tot=0; err=[]; gap=[]
for m in M:
    P,T,N,U,C,S=[Z[f"{m['name']}|{k}"] for k in "PTNUCS"]; l=FP.pieces(P*100,T); stalk=cKDTree(P[np.unique(T[S==0])]); keep=S!=1; PP=[P]; TT_=[T[keep]]; NN=[N[keep]]; UU=[U[keep]]; CC=[C[keep]]; SL=[S[keep]]; n0=len(P); g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); sg=np.sign(np.median((g*N.mean(1)).sum(1)[S==1])); nh=0
    for i in np.unique(l[S==1]):
        k=(l==i)&(S==1); p=P[T[k]].reshape(-1,3); u=U[k].reshape(-1,2).astype(float); q,j=np.unique(u.round(4),axis=0,return_index=True); p=p[j]; u=u[j]; lo,hi=u.min(0),u.max(0); s=(u[:,1]-lo[1])/(hi[1]-lo[1]); mid=np.median(u[:,0][(s>.2)&(s<.8)]); half=(hi[0]-lo[0])/2; mid=(hi[0]+lo[0])/2; t_=(u[:,0]-mid)/half
        d0,d1=stalk.query(p[s<.04].mean(0))[0],stalk.query(p[s>.96].mean(0))[0]
        if d1<d0: s=1-s
        foot=p[np.argsort(s)[:3]].mean(0); ww=np.r_[np.ones(len(p)),20.]; A=basis(np.r_[s,0],np.r_[t_,0]); X=np.linalg.solve((A*ww[:,None]).T@A+1e-5*np.eye(A.shape[1]),(A*ww[:,None]).T@np.r_[p,foot[None]]); err.append(np.abs(basis(s,t_)@X-p).max()); ev=lambda s,t:basis(s.ravel(),t.ravel())@X
        q0=ev(SS,TT*w[:,None]).reshape(nv,nu,3); du=np.gradient(q0,axis=1); dv=np.gradient(q0,axis=0); nn=np.cross(du,dv); nn/=np.linalg.norm(nn,axis=-1,keepdims=True)+1e-12; up=np.sign((nn[nv//2]@[0,0,1.]).mean()) or 1; nn*=up; wid=np.linalg.norm(q0[:,-1]-q0[:,0],axis=1)[:,None]; y=np.abs(TT)*(K+.5); e=np.sin(np.pi*np.clip(SS*1.04,0,1))**.5; h=wid*.0165*np.abs(np.sin(np.pi*y))**.75*e*np.clip(1.25-np.abs(TT),0,1)-wid*.012*np.exp(-(TT/.05)**2)*e; ph=r.uniform(0,6.28,3); h+=wid*.030*np.abs(TT)**3*np.sin(SS*(13+r.uniform(-2,3))+ph[0]+(TT>0)*ph[1])*e; Q=(q0+nn*h[...,None]).reshape(-1,3); st=np.stack([SS.ravel(),(TT*w[:,None]).ravel()],1); tri=FF; uv=np.stack([(TT.ravel()+1)/2,SS.ravel()],1)
        # holes: inner rims of the old leaf in s,t; corners next to the rim are drawn onto it, triangles inside go
        ed=np.unique(U[k].reshape(-1,2).round(4),axis=0,return_inverse=True)[1].reshape(-1,3); q_=np.unique(U[k].reshape(-1,2).round(4),axis=0).astype(float); ee=np.concatenate([ed[:,[0,1]],ed[:,[1,2]],ed[:,[2,0]]]); es=set(map(tuple,ee.tolist())); bd={x:y for x,y in es if (y,x) not in es}; loops=[]
        while bd:
            x0=next(iter(bd)); lp=[x0]; x_=bd.pop(x0)
            while x_ in bd and x_!=x0: lp.append(x_); x_=bd.pop(x_)
            loops.append(lp)
        S_=(q_[:,1]-lo[1])/(hi[1]-lo[1]); S_=1-S_ if d1<d0 else S_; Q_=np.stack([S_,(q_[:,0]-mid)/half],1); loops.sort(key=len); big=max(loops,key=lambda z:np.ptp(Q_[z],axis=0).prod())
        for lp in loops:
            if lp is big or len(lp)<4: continue
            if np.ptp(Q_[lp],axis=0).prod()>.12: continue      # a second outer rim, no slug eats that much
            pl=Q_[lp]; o=pl[(np.arange(len(pl)*10)//10)]*(1-(np.arange(len(pl)*10)%10/10)[:,None])+np.roll(pl,-1,0)[np.arange(len(pl)*10)//10]*(np.arange(len(pl)*10)%10/10)[:,None]
            for _ in range(4): o=(np.roll(o,2,0)+o+np.roll(o,-2,0))/3
            ins=Path(o).contains_points(st); 
            if not ins.any(): continue
            tr=tri; mix=ins[tr]; rim=np.unique(tr[mix.any(1)&~mix.all(1)]); kt=cKDTree(o*[1,.35]); dd,jj=kt.query(st[rim]*[1,.35]); mv=rim[ins[rim]|(dd<.012)]; jj=jj[ins[rim]|(dd<.012)]; ho=h.ravel()[mv]; st=st.copy(); st[mv]=o[jj]; Q[mv]=ev(st[mv,0],st[mv,1])+nn.reshape(-1,3)[mv]*ho[:,None]; uv[mv]=np.stack([(np.clip(st[mv,1]/np.interp(st[mv,0],ss,w),-1,1)+1)/2,st[mv,0]],1); cen=st[tri].mean(1); tri=tri[~Path(o).contains_points(cen)]; nh+=1
        ar=np.linalg.norm(np.cross(Q[tri[:,1]]-Q[tri[:,0]],Q[tri[:,2]]-Q[tri[:,0]]),axis=1); tri=tri[ar>1e-10]; gap.append(np.linalg.norm(ev(np.zeros(1),np.zeros(1))[0]-foot)); vn=normals(Q,tri).astype(float); vn*=np.sign((vn@[0,0,1.]).sum()) if False else 1
        g=np.cross(Q[tri[:,1]]-Q[tri[:,0]],Q[tri[:,2]]-Q[tri[:,0]]); on=N[k].mean((0,1)); 
        if (g.sum(0)@on)<0: tri=tri[:,::-1]; vn=normals(Q,tri).astype(float)
        if sg<0: tri=tri[:,::-1]
        cc=C[k].reshape(-1,4).mean(0); PP.append(Q); TT_.append(tri+n0); n0+=len(Q); NN.append(vn[tri]); UU.append(uv[tri]); CC.append(np.tile(cc,(len(tri),3,1))); SL.append(np.ones(len(tri),np.int32))
    P2=np.concatenate(PP); T2=np.concatenate(TT_); us,inv=np.unique(T2,return_inverse=True); wr(f,m,P2[us],inv.reshape(-1,3).astype(np.int32),np.concatenate(NN),np.concatenate(UU),np.concatenate(CC),np.concatenate(SL)); tot+=len(T2); print(m["name"],"leaves",len(PP)-1,"holes",nh,"triangles",len(T),"->",len(T2),"winding",sg)
q=J["leaf"]["PLANTS_hosta"]; q["tex"]["col"]=os.path.abspath(E+"tex/PLANTS_hosta_new.jpg"); q["mean_col"]=mean.tolist()
f.close(); t=E+"PLANTS.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"PLANTS.json"); print("triangles",tot,"largest miss of the smooth surface mm: median",round(np.median(err)*1000,1),"max",round(max(err)*1000,1),"foot mm",round(max(gap)*1000,1),"mean",mean.round(3),mean0.round(3))
