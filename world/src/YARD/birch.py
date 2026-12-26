"""birch.py: fault 52, second part ("the dark ring round the trunk begins with a hard straight edge, like tape"). The trunk was two tubes, a fine one up to 1.20 m (ring every 1.5 cm) and a coarse one from 1.12 m (ring every 6 to 10 cm, 20 sides) that overlapped: the colour of the joints ended where the first tube ended.
Now one tube with 40 sides and a ring every 1.5 cm to the top, no steps in its girth; the black patches round the joints are worked out again on it, with a wide soft edge. TREES.json flag "onebirch"; the old mesh block stays in TREES.bin.   python birch.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fprobe as FP; from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
E=FP.E; J=json.load(open(E+"TREES.json")); m=next(m for m in J["meshes"] if m["name"]=="TREES_birch_wood"); assert not J.get("onebirch"),"done before"; f=open(E+"TREES.bin","r+b"); nv,nt=m["nv"],m["nt"]; print("nuv",m.get("nuv"),"keys",sorted(m))
P,T=FP.read(f,m)[:2]; P=P.astype(float); f.seek(m["off"]+nv*12+nt*12); rd=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s); N=rd((nt,3,3)); U=[rd((nt,3,2)) for _ in range(4)]; C=rd((nt,3,4)); S=rd((nt,),np.int32); l=FP.pieces(P,T)
def tube(q,n): v=np.unique(T[l==q]); assert (np.diff(v)==1).all() and len(v)%n==0; c=np.zeros((nv,4)); c[T.ravel()]=C.reshape(-1,4); return P[v].reshape(-1,n,3),c[v].reshape(-1,n,4)
z=[(q,np.ptp(P[T[l==q]].reshape(-1,3)[:,2]),(l==q).sum()) for q in range(l.max()+1)]; z.sort(key=lambda a:-a[1]); up=z[0][0]; lo=next(q for q,h,n in z if P[T[l==q]][:,:,2].min()<-15 and n>5000); print("upper",up,"lower",lo); A,CA=tube(lo,40); B,CB=tube(up,20)
if A[0,:,2].mean()>A[-1,:,2].mean(): A,CA=A[::-1],CA[::-1]
A0=A; keep=A[:,:,2].mean(1)<118.8; A,CA=A[keep],CA[keep]; c=A[-1].mean(0); ang=np.unwrap(np.arctan2(*(A[-1]-c)[:,:2].T[::-1])); s=np.sign(ang[-1]-ang[0])
def ring(R,CR):      # the same 40 directions as the lower tube
    c=R.mean(0); a=np.arctan2(*(R-c)[:,:2].T[::-1]); o=np.argsort(a); a=a[o]; x=np.r_[a-2*np.pi,a,a+2*np.pi]; t=(ang+np.pi)%(2*np.pi)-np.pi; V=np.concatenate([(R-c)[o]]*3); K=np.concatenate([CR[o]]*3); return c,np.stack([np.interp(t,x,V[:,i]) for i in range(3)],1)*1.004,np.stack([np.interp(t,x,K[:,i]) for i in range(4)],1)
Q=[ring(b,k) for b,k in zip(B,CB) if b[:,2].min()>122.5]; cen=np.array([q[0] for q in Q]); D=np.array([q[1] for q in Q]); K=np.array([q[2] for q in Q]); L=np.linalg.norm(D,axis=2).mean(1); L2=np.minimum.accumulate(gaussian_filter1d(L,1.5,mode="nearest")); D*=(L2/L)[:,None,None]; K[:,:,0]=np.sqrt(L2*.01/.17)[:,None]; print("girth, radius cm before",L[:14].round(2),"after",L2[:14].round(2))
cen=np.r_[A[-3:].mean(1),cen]; D=np.r_[A[-3:]-A[-3:].mean(1)[:,None],D]; K=np.r_[CA[-3:],K]; t=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]; tt=np.arange(t[2]+1.5,t[-1],1.5); tt=np.r_[tt,t[-1]]; g=lambda a:PchipInterpolator(t,a,axis=0)(tt); V=np.r_[A,g(cen)[:,None]+g(D)]; CV=np.r_[CA,g(K)]; nr=len(V); print("rings",nr,"z",V[0,:,2].mean().round(1),V[-1,:,2].mean().round(1),"biggest step between rings cm",np.abs(np.diff(np.linalg.norm(V-V.mean(1)[:,None],axis=2).mean(1))).max().round(3))
V=V.reshape(-1,3); CV=CV.reshape(-1,4); i=np.arange(nr-1)[:,None]*40; j=np.arange(40); j2=(j+1)%40; q=np.stack([i+j,i+j2,i+40+j2,i+40+j],-1).reshape(-1,4); X=np.r_[q[:,[0,1,2]],q[:,[0,2,3]]]
nn=lambda T_:np.cross(P[T_[:,1]]-P[T_[:,0]],P[T_[:,2]]-P[T_[:,0]]); o=T[l==lo]; so=np.sign((nn(o)*N[l==lo].mean(1)).sum(1)).mean(); e=np.cross(V[X[:,1]]-V[X[:,0]],V[X[:,2]]-V[X[:,0]]); out=V[X].mean(1)-np.repeat(V.reshape(nr,40,3).mean(1)[None,:-1],80,1).reshape(2,-1,3)[0].repeat(1,0)[:len(X)] if 0 else None
axis=V.reshape(nr,40,3).mean(1); rid=X.min(1)//40; so2=np.sign((e*(V[X].mean(1)-axis[rid])).sum(1)).mean(); print("winding old",so.round(2),"new",so2.round(2))
if so*so2<0: X=X[:,::-1].copy(); e=-e
vn=np.zeros_like(V); [np.add.at(vn,X[:,a],e*so) for a in range(3)]; vn/=np.linalg.norm(vn,axis=1,keepdims=True)
# black patches round the joints, as in collar.py but on this tube
from scipy.spatial import cKDTree
F=np.array([.01,-.01,.01]); PF,VF=P*F,V*F; rad=np.zeros(nv); rad[T.ravel()]=.17*C[:,:,0].ravel()**2; kt=cKDTree(VF); dark=np.zeros(len(V)); n=0
for q in range(l.max()+1):
    if q in (lo,up): continue
    v=np.unique(T[l==q]); W=PF[v]; r=rad[v]; i=r.argmax(); r0=r[i]
    if r0<.0045: continue
    b=W[(np.linalg.norm(W-W[i],axis=1)<r0*2.4)&(r>r0*.97)].mean(0); d,_=kt.query(b)
    if d>.09: continue
    far=W[(np.linalg.norm(W-b,axis=1)>.08)&(np.linalg.norm(W-b,axis=1)<.16)]
    if len(far)<4: continue
    e_=far.mean(0)-b; e_/=np.linalg.norm(e_); w=VF-(b+e_*max(d,.03)); a=2.1*r0+.012; hz=np.linalg.norm(w[:,:2],axis=1); u=w[:,2]; k=np.hypot(hz/(a*(.80+np.clip(-u/a,0,1.6)*.45)),(u-a*.1)/(a*np.where(u>0,1.0,1.7))); dark=np.maximum(dark,np.clip(1.25-.72*k,0,1)); n+=1
CV[:,2]=dark; R=dark.reshape(nr,40); st=np.abs(np.diff(R,axis=0)).max(); print("joints",n,"dark mean",dark.mean().round(3),"biggest step from ring to ring",st.round(2))
k=~np.isin(l,[lo,up]); no=nv; T2=np.r_[T[k],X+no]; P2=np.r_[P,V]; N2=np.r_[N[k],vn[X].astype(np.float32)]; C2=np.r_[C[k],CV[X].astype(np.float32)]; uv=np.stack([(X%40)/40.,(X//40)*.015],-1).astype(np.float32); U2=[np.r_[a[k],uv if x==0 else np.zeros_like(uv)] for x,a in enumerate(U)]; S2=np.r_[S[k],np.zeros(len(X),np.int32)]
use=np.unique(T2); mp=np.zeros(len(P2),np.int64); mp[use]=np.arange(len(use)); P2=P2[use]; T2=mp[T2]; at=(P2.min(0)+P2.max(0))/2; f.seek(0,2); off=f.tell(); w=lambda a,t=np.float32:f.write(np.ascontiguousarray(a,dtype=t).tobytes()); w(P2-at); w(T2,np.int32); w(N2); [w(a) for a in U2]; w(C2); w(S2,np.int32); f.close()
m.update(off=off,nv=len(P2),nt=len(T2),at=at.tolist()); J["onebirch"]=1; tmp=E+"TREES.json.tmp"; json.dump(J,open(tmp,"w")); os.replace(tmp,E+"TREES.json"); print("triangles",nt,"->",len(T2),"slots",m["slots"],"S",np.unique(S2))
