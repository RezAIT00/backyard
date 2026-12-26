"""linerin.py: fault 31, the real cause. The inner wall of the shed (YARD_shed_liner) faced outwards, so from inside it was not drawn and one saw the back of the outer boards with the sun between them. Every face now looks to the middle of the shed. Run after outward.py. Can be repeated.   python linerin.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fprobe as FP
E=FP.E; J=json.load(open(E+"YARD.json")); m=next(m for m in J["meshes"] if m["name"]=="YARD_shed_liner"); f=open(E+"YARD.bin","r+b"); P,T,N,U,C=FP.read(f,m); nv,nt=m["nv"],m["nt"]; mid=(P.min(0)+P.max(0))/2
X=P[T]; g=np.cross(X[:,1]-X[:,0],X[:,2]-X[:,0]); n=N.mean(1); W=np.sign((g*n).sum(1)); print("winding against normal",W,"slots",m["slots"])
for i in range(nt): print(i,X[i].mean(0).round(0),"normal",n[i].round(1),"looks in" if n[i]@(mid-X[i].mean(0))>0 else "looks OUT")
ref=-1.      # every other mesh of the export: cross product against the normal
want=np.where((n*(mid-X.mean(1))).sum(1)>0,1,-1); N2=N*want[:,None,None]; T2=T.copy(); U2=U.copy(); C2=C.copy(); s=np.sign((g*N2.mean(1)).sum(1)); k=s*ref<0
for A in (T2,N2,U2,C2): A[k]=A[k][:,::-1]
f.seek(m["off"]+nv*12); [f.write(np.ascontiguousarray(a,dtype=t).tobytes()) for a,t in ((T2,np.int32),(N2,np.float32),(U2,np.float32),(C2,np.float32))]; f.close(); print("normals turned",int((want<0).sum()),"windings turned",int(k.sum()),"nuv",m.get("nuv",1))
