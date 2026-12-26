"""out.py: writes the export of area MILL (unreal/export/MILL.{bin,json}, MILL_*.inst) in film metres. Every block script calls begin(PREFIXES) = its old meshes go, then mesh() / inst(), then end()."""
import json,os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); R=os.path.abspath(H+"/../../../..").replace("\\","/")+"/"; sys.path[:0]=[H+"/..",R+"world"]; from mend_io import wr; import plan
E=R+"unreal/export/"; AR="MILL"; F=np.diag([1.,-1.,1.])
def begin(pre):
    global J,f; p=E+AR+".json"; J=json.load(open(p)) if os.path.exists(p) else dict(area=AR,meshes=[]); J["meshes"]=[m for m in J["meshes"] if not any(m["name"].startswith("MILL_"+q) for q in pre)]; f=open(E+AR+".bin","r+b" if os.path.exists(E+AR+".bin") else "w+b")
def nrm(P,T): g=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]); return np.repeat((g/(np.linalg.norm(g,axis=1,keepdims=True)+1e-12))[:,None],3,1)
def mesh(name,P,T,N,U,slots,S=None,C=None,col=1,**k):
    """P T N(nt,3,3) U(nt,3,2) in metres, z up. slots = names of pictures (export/tex/NAME_base.png ...). col 0 none, 1 the mesh itself"""
    P=np.asarray(P,float); T=np.asarray(T,np.int32); n=len(T); N=nrm(P,T) if N is None else N; m=dict(name="MILL_"+name,slots=[s if isinstance(s,list) else ["atlas",s] for s in slots],cscale=1,opt=dict(col=col),nuv=1,**k); wr(f,m,P,T,N,U,np.ones((n,3,4)) if C is None else C,np.zeros(n,np.int32) if S is None else S); J["meshes"].append(m); return n
def inst(name,P,T,N,U,slots,X,col=0,**k):
    """one mesh, many places. X = list of 4x4 matrices in film metres (columns = axes). The mesh stays round 0"""
    n=mesh(name,P,T,N,U,slots,col=col,**k); m=J["meshes"][-1]; at=np.array(m.pop("at"))*[.01,-.01,.01]; X=np.asarray(X,float).copy(); A=np.eye(4); A[:3,3]=at; X=X@A; Y=X.copy(); Y[:,:3,:3]=F@X[:,:3,:3]@F; Y[:,:3,3]=X[:,:3,3]*[100,-100,100]; Y.astype(np.float32).tofile(E+m["name"]+".inst"); m["inst"]=len(Y); return n*len(Y)
def end():
    f.close(); t=E+AR+".json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+AR+".json"); print(AR,"meshes",len(J["meshes"]),"triangles",sum(m["nt"] for m in J["meshes"]),"placed",sum(m["nt"]*m.get("inst",1) for m in J["meshes"]),"MB",round(os.path.getsize(E+AR+".bin")/1e6))
_G=[(d,float(np.exp(-(d/1.7)**2/2))) for d in np.arange(-3.6,3.7,.6)]
def rd(s,off):
    """like plan.at("mill_road",s,off), but the road's corners are rounded: x, y, heading"""
    q=[(w,plan.at("mill_road",max(s+d,0) if s>0 else s,off)) for d,w in _G]; W=sum(w for w,_ in q); x,y=[sum(w*p[i] for w,p in q)/W for i in(0,1)]; h=np.arctan2(sum(w*np.sin(p[2]) for w,p in q),sum(w*np.cos(p[2]) for w,p in q)); return float(x),float(y),float(h)
def at(s,off,dz=0.):
    """place on Mill Road: x, y, z of the ground, heading of the road. off > 0 = house side (left when walking to the shops)"""
    x,y,h=rd(s,off); return x,y,float(plan.surface(x,y))+dz,h
def M(x,y,z,rz=0.,s=1.,rx=0.,ry=0.):
    c,q=np.cos,np.sin; A=np.array([[c(rz),-q(rz),0],[q(rz),c(rz),0],[0,0,1]])@np.array([[c(ry),0,q(ry)],[0,1,0],[-q(ry),0,c(ry)]])@np.array([[1,0,0],[0,c(rx),-q(rx)],[0,q(rx),c(rx)]]); B=np.eye(4); B[:3,:3]=A*s; B[:3,3]=(x,y,z); return B
def scan(n): D=np.load(R+f"assets/mill/{n}.npz",allow_pickle=True); return D["P"].astype(float),D["T"],D["N"].astype(float),D["U"].astype(float)
