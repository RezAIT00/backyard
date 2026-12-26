"""mend2.py: 51 hinge straps of both gates lay flat in the air and came out through the boards -> turned a quarter, flat on the rail. 52 birch branches that began beside the middle of the trunk showed their cut foot -> the foot goes into the wood. Positions and normals in place, flags "strap" (YARD, YARDGATE) and "foot" (TREES)"""
import sys,os,json,numpy as np; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP
E=FP.E; F=np.array([.01,-.01,.01])
for A,n in (("YARDGATE","YARD_sidegate_gate_iron"),("YARD","YARD_fence_right_gate_iron")):
    J=json.load(open(E+A+".json")); 
    if J.get("strap"): continue
    m=[m for m in J["meshes"] if m["name"]==n][0]; f=open(E+A+".bin","r+b"); P,T,N,U,C=FP.read(f,m); P=(P*F).astype(float); N=N*np.array([1,-1,1],np.float32); l=FP.pieces(P*100,T); k=0
    for q in range(l.max()+1):
        t=l==q; v=np.unique(T[t]); V=P[v]; c=(V.min(0)+V.max(0))/2; s=np.ptp(V,axis=0)
        if s[2]>.03 or s.max()<.25: continue      # only the straps
        h=int(np.argmin(np.where(np.arange(2)==np.argmax(s[:2]),9,s[:2]))); x=V-c; y=x.copy(); y[:,h],y[:,2]=x[:,2],-x[:,h]; P[v]=c+y; M=N[t].copy(); M[...,h],M[...,2]=N[t][...,2],-N[t][...,h]; N[t]=M; k+=1; print(n,q,"was",s.round(3),"now",np.ptp(P[v],axis=0).round(3),"at",c.round(3))
    at=np.array(m["at"]); f.seek(m["off"]); f.write((P/F-at).astype(np.float32).tobytes()); f.seek(m["nt"]*12,1); f.write((N*np.array([1,-1,1])).astype(np.float32).tobytes()); f.close(); J["strap"]=k; json.dump(J,open(E+A+".json","w"))
J=json.load(open(E+"TREES.json"))
if not J.get("foot"):
    m=[m for m in J["meshes"] if m["name"]=="TREES_birch_wood"][0]; f=open(E+"TREES.bin","r+b"); nv,nt=m["nv"],m["nt"]; f.seek(m["off"]); g=lambda s,t=np.float32:np.fromfile(f,t,int(np.prod(s))).reshape(s); P=(g((nv,3))*F).astype(float); T=g((nt,3),np.int32); f.seek(nt*(36+4*24),1); C=g((nt,3,4)); l=FP.pieces(P*100,T); rad=np.zeros(nv); rad[T.ravel()]=.17*C[:,:,0].ravel()**2; big=[q for q in range(l.max()+1) if np.ptp(P[T[l==q]].reshape(-1,3)[:,2])>1. and rad[T[l==q]].max()>.04]; S=np.unique(T[np.isin(l,big)]); zs=np.arange(-.2,4.6,.1); AX=[];RR=[]
    for z in zs: k=S[abs(P[S,2]-z)<.07]; AX.append(P[k].mean(0)[:2] if len(k)>5 else AX[-1]); RR.append(np.median(np.hypot(*(P[k,:2]-AX[-1]).T)) if len(k)>5 else RR[-1])
    AX,RR=np.array(AX),np.array(RR); print("trunk pieces",big,"radius",RR[::6].round(3)); ax=lambda z:np.stack([np.interp(z,zs,AX[:,0]),np.interp(z,zs,AX[:,1])],-1); n=0
    for q in range(l.max()+1):
        if q in big: continue
        v=np.unique(T[l==q]); V=P[v]; r=rad[v]; i=r.argmax(); k=np.linalg.norm(V-V[i],axis=1)<r[i]*2.4; b=V[k&(r>r[i]*.97)].mean(0); a=ax(b[2]); R=np.interp(b[2],zs,RR); d=np.hypot(*(b[:2]-a))
        if d>R+.03 or r[i]<.004: continue      # grows on another branch
        need=max(.75*R-r[i],0); 
        if d<=need: continue
        w=np.r_[(a-b[:2])*(1-need/max(d,1e-6)),-.012]; t=np.linalg.norm(V-b,axis=1); s=np.clip(1-(t-r[i]*1.5)/.13,0,1); P[v]=V+w*(s*s*(3-2*s))[:,None]; n+=1; print(" branch",q,"z",b[2].round(2),"foot r cm",round(r[i]*100,1),"off the middle cm",round(d*100,1),"->",round(need*100,1),"trunk r",round(R*100,1))
    f.seek(m["off"]); f.write((P/F).astype(np.float32).tobytes()); f.close(); J["foot"]=n; json.dump(J,open(E+"TREES.json","w"))
