"""unz.py [write]: two pieces of one mesh with faces in the same plane, looking the same way, flicker against each other (WORLD's list zfight: 420 of my 487 places are fences).
1 rails that run up to 15 cm into each other at a post: the shorter one stops at the other's end.  2 roofing felt: the upper strip lies 2.5 mm on the lower one in the lap.
3 everything else: where a face of the smaller piece lies in the bigger one's face it goes in, as deep as needed + 1.2 mm, never more than 6 mm. Running it twice is harmless."""
import sys,os,json,collections,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP; from scipy.spatial import cKDTree; from scipy.interpolate import LinearNDInterpolator as LI, NearestNDInterpolator as NN
LIFT=.5; DONE=False; E=FP.E; W="write" in sys.argv
NAMES=dict(YARD=("YARD_fence_left","YARD_fence_right","YARD_fence_rear","YARD_shed_roof","YARD_compost_boards","YARD_junk_timber","YARD_table","YARD_wash_post","YARD_shed_trim","YARD_shed_boards"),YARDGATE=("YARD_fence_front","YARD_sidegate","YARD_sidegate_gate"),PLANTS=("PLANTS_vegbox",))
def fine(P,T,w=.002):      # pieces by equal points only: boards that touch, and the two halves of a cracked post, stay apart
    import scipy.sparse as sp; from scipy.sparse.csgraph import connected_components as cc
    k=np.unique(np.round(P/w).astype(np.int64),axis=0,return_inverse=True)[1].reshape(-1); t=k[T]; n=k.max()+1; l=cc(sp.coo_matrix((np.ones(len(t)*2),(np.r_[t[:,0],t[:,1]],np.r_[t[:,1],t[:,2]])),shape=(n,n)),directed=False)[1][t[:,0]]; return np.unique(l,return_inverse=True)[1]
def find(P,T,lt,ext,dmax,cosm=.985,r=1.1):
    rng=np.random.default_rng(1); a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; N=np.cross(b-a,c-a); A=np.linalg.norm(N,axis=1)/2; N/=2*A[:,None]+1e-12
    k=np.maximum(1,np.minimum(400,(A*1.2).astype(int)+1)); i=np.repeat(np.arange(len(T)),k); u=rng.random((len(i),2)); f=u.sum(1)>1; u[f]=1-u[f]; S=a[i]+(b-a)[i]*u[:,:1]+(c-a)[i]*u[:,1:]
    R=cKDTree(S).query_pairs(r,output_type="ndarray"); R=np.concatenate([R,R[:,::-1]]); x,y=i[R[:,0]],i[R[:,1]]; sm=(ext[lt[x]]<ext[lt[y]])|((ext[lt[x]]==ext[lt[y]])&(lt[x]<lt[y])); k=(lt[x]!=lt[y])&sm; R,x,y=R[k],x[k],y[k]      # x small piece, y big one
    h=((S[R[:,0]]-a[y])*N[y]).sum(1); ok=((N[x]*N[y]).sum(1)>cosm)&(np.abs(h)<dmax); e1,e2=(b-a)[y],(c-a)[y]; w=S[R[:,0]]-a[y]; d11,d12,d22=(e1*e1).sum(1),(e1*e2).sum(1),(e2*e2).sum(1); w1,w2=(w*e1).sum(1),(w*e2).sum(1); de=d11*d22-d12*d12+1e-12; bu,bv=(d22*w1-d12*w2)/de,(d11*w2-d12*w1)/de; ok&=(bu>-.01)&(bv>-.01)&(bu+bv<1.01)
    return N,x[ok],y[ok],S[R[ok,0]],h[ok]
def fix(P,T,lt,ext,name):
    n=lt.max()+1; lv=np.zeros(len(P),int); lv[T.ravel()]=np.repeat(lt,3); P=P.copy(); info=collections.Counter()
    if name=="YARD_shed_roof":
        if DONE: return P,info
        for hi,lo in ((4,5),(1,0),(2,1),(3,4),(3,2)):
            L=np.unique(T[lt==lo]); H=np.unique(T[lt==hi]); x0,x1=max(P[L][:,0].min(),P[H][:,0].min()),min(P[L][:,0].max(),P[H][:,0].max()); V=P[H]; out=np.maximum(np.maximum(x0-V[:,0],V[:,0]-x1),0); near=out<5; rel=lambda G:G[:,2]+.443*np.abs(G[:,0]-.6); lz=NN(P[L][:,:2],rel(P[L]))(V[:,:2]); lz2=LI(P[L][:,:2],rel(P[L]))(V[:,:2]); lz=np.where(np.isnan(lz2),lz,lz2)-.443*np.abs(V[:,0]-.6); need=np.clip(lz+.28-V[:,2],0,1.2); g=(out==0)&(V[:,2]>lz-1.5); m=float(np.percentile(need[g],97))+LIFT; s=np.where(g,m,0); lift=s.copy(); ramp=near&(out>0); lift[ramp]=m*(1-out[ramp]/5); P[H,2]+=lift; info["lap"]+=int(g.sum()); print("      lap",hi,"on",lo,"%.1f cm"%(x1-x0),"lift mean %.2f max %.2f"%(s[g].mean(),s.max()))
        return P,info
    N,x,y,Q,h=find(P,T,lt,ext,.07)
    for p,q in set(zip(lt[x].tolist(),lt[y].tolist())):      # rails
        A,B=P[lv==p],P[lv==q]; sa,sb=np.ptp(A,0),np.ptp(B,0); k=sa.argmax()
        if k==2 or sb.argmax()!=k or min(sa[k],sb[k])<50: continue
        ov=min(A[:,k].max(),B[:,k].max())-max(A[:,k].min(),B[:,k].min())
        if not .1<ov<16: continue
        v=np.flatnonzero(lv==p)
        if A[:,k].mean()>B[:,k].mean(): P[v,k]=np.maximum(P[v,k],B[:,k].max()+.05)
        else: P[v,k]=np.minimum(P[v,k],B[:,k].min()-.05)
        info["rails"]+=1; info["rail_cm"]=max(info["rail_cm"],round(ov,1))
    for it in range(4):
        N,x,y,Q,h=find(P,T,lt,ext,.07); 
        if not len(x): break
        bad={(a,b,tuple(np.round(N[t]).astype(int))) for a,b,t in zip(lt[x],lt[y],x)}; N,x,y,Q,h=find(P,T,lt,ext,.5); mv={}
        D=np.round(N[x]).astype(int)
        for p,q,d in bad:
            k=(lt[x]==p)&(lt[y]==q)&(D==d).all(1)
            if not k.any(): continue
            s=min(max(h[k].max(),0)+.12,.6); nn=N[x[k]].mean(0); nn/=np.linalg.norm(nn)
            for v in np.unique(T[np.unique(x[k])]):
                o=mv.get(v)
                mv[v]=(nn*s if o is None else o+nn*max(s-o@nn,0))
        for v,m in mv.items(): P[v]-=m
        info["pushed"]+=len(mv)
    return P,info
if __name__=="__main__":
    for A,L in NAMES.items():
        J=json.load(open(E+A+".json")); DONE=bool(J.get("unz")); fh=open(E+A+".bin","r+b" if W else "rb")
        for m in J["meshes"]:
            if m["name"] not in L: continue
            fh.seek(m["off"]); nv,nt=m["nv"],m["nt"]; P0=np.fromfile(fh,np.float32,nv*3).reshape(-1,3); T=np.fromfile(fh,np.int32,nt*3).reshape(-1,3); P=P0.astype(float); lt=FP.pieces(P,T) if m['name']=='YARD_shed_roof' else fine(P,T); ext=np.bincount(lt,np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1)/2)
            a=len(find(P,T,lt,ext,.07)[1]); P1,info=fix(P,T,lt,ext,m["name"]); b=len(find(P1,T,lt,ext,.07)[1]); mv=np.linalg.norm(P1-P0,axis=1); print(A,m["name"],"pieces",len(ext),"spots",a,"->",b,dict(info),"moved points",(mv>1e-4).sum(),"largest without rails cm %.2f"%np.sort(np.abs(P1-P0).max(1))[-1])
            if W: fh.seek(m["off"]); fh.write(P1.astype(np.float32).tobytes())
        fh.close()
        if W: J["unz"]=1; json.dump(J,open(E+A+".json","w"))
