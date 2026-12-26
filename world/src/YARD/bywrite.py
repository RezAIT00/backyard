"""Writes what unreal/tools/ue_area.py and ByImport read (.bin .json .inst .cust), from plain numpy arrays in film metres. Works in Blender and in ordinary Python.
  w = Area("LAWN"); w.mesh(name, P(nv,3), tri(nt,3), N corner or vertex normals, uv=[(ncorner or nv,2)...], col(nv or ncorner,4) linear, slots=[(kind, material)], sid(nt)); w.place(name, M(n,4,4), cust(n,k)); w.done()"""
import numpy as np, json, os
EXP="C:/Backyard/unreal/export"
def normals(P,T):
    a,b,c=P[T[:,0]],P[T[:,1]],P[T[:,2]]; f=np.cross(b-a,c-a); N=np.zeros_like(P,dtype=np.float64)
    for k in range(3):
        for j in range(3): N[:,j]+=np.bincount(T[:,k],f[:,j],len(P))
    return (N/np.maximum(np.linalg.norm(N,axis=1),1e-20)[:,None]).astype(np.float32)
def quads(F):
    """(n,4) quads, a triangle repeats its last index"""
    t=F[:,2]==F[:,3]; return np.concatenate([F[:,:3],F[~t][:,[0,2,3]]]) if t.any() or True else None
class Area:
    def __init__(s,area,out=EXP): s.a=area; s.o=out; s.f=open(f"{out}/{area}.bin","wb"); s.J=dict(area=area,meshes=[],leaf={},glass={},tile={}); s.R={}
    def mesh(s,name,P,T,N=None,uv=None,col=None,slots=(("vc","x"),),sid=None,at=None,**extra):
        P=np.asarray(P,np.float32); T=np.asarray(T,np.int32); nt=len(T); q=T.ravel(); N=normals(P,T) if N is None else np.asarray(N,np.float32); corner=lambda a:a if len(a)==nt*3 and len(a)!=len(P) else a[q]
        uv=[np.zeros((len(P),2),np.float32)] if uv is None else uv; col=np.ones((len(P),4),np.float32) if col is None else col; sid=np.zeros(nt,np.int32) if sid is None else sid
        r=dict(name=name,nv=len(P),nt=nt,off=s.f.tell(),slots=[list(k) for k in slots],cscale=1,size=(P.max(0)-P.min(0)).tolist(),**extra)
        if len(uv)>1: r["nuv"]=len(uv)
        W=lambda a,t=np.float32:s.f.write(np.ascontiguousarray(a,dtype=t).tobytes()); m=np.array([1,-1,1],np.float32); W(P*100*m); W(T,np.int32); W(corner(N)*m)
        for i,u in enumerate(uv): u=corner(np.asarray(u,np.float32)); W(u*np.array([1,-1],np.float32)+np.array([0,1],np.float32) if i==0 and extra.get("texuv",1) else u)
        W(np.clip(corner(np.asarray(col,np.float32)),0,1)); W(sid,np.int32)
        if at is not None: r["at"]=[float(at[0]*100),float(-at[1]*100),float(at[2]*100)]
        s.J["meshes"].append(r); s.R[name]=r
    def place(s,name,M,cust=None):
        M=np.asarray(M,np.float64); F=np.diag([1.,-1.,1.,1.]); X=F@M@F; X[:,:3,3]*=100; X.astype(np.float32).tofile(f"{s.o}/{name}.inst"); r=s.R[name]; r["inst"]=len(X)
        if cust is not None: c=np.asarray(cust,np.float32); c.tofile(f"{s.o}/{name}.cust"); r["ncust"]=c.shape[1]
    def done(s):
        s.f.close(); json.dump(s.J,open(f"{s.o}/{s.a}.json","w")); m=s.J["meshes"]; print("BY",s.a,"meshes",len(m),"unique tris",sum(q["nt"] for q in m),"placements",sum(q.get("inst",1) for q in m),"placed tris M",round(sum(q["nt"]*q.get("inst",1) for q in m)/1e6,1),"MB",os.path.getsize(f"{s.o}/{s.a}.bin")//10**6)
def euler_mats(p,r,s):
    """position, XYZ euler (Blender), scale -> 4x4"""
    a,b,c=np.asarray(r,float).T; ca,sa,cb,sb,cc,sc=np.cos(a),np.sin(a),np.cos(b),np.sin(b),np.cos(c),np.sin(c); M=np.zeros((len(a),4,4)); M[:,:3,:3]=np.stack([cb*cc,sa*sb*cc-ca*sc,ca*sb*cc+sa*sc,cb*sc,sa*sb*sc+ca*cc,ca*sb*sc-sa*cc,-sb,sa*cb,ca*cb],-1).reshape(-1,3,3)*np.asarray(s)[:,None,:]; M[:,:3,3]=p; M[:,3,3]=1; return M
def quat_mats(p,q,s):
    w,x,y,z=np.asarray(q,float).T; M=np.zeros((len(w),4,4)); M[:,:3,:3]=np.stack([1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y),2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x),2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)],-1).reshape(-1,3,3)*np.asarray(s,float).reshape(-1,1,1); M[:,:3,3]=p; M[:,3,3]=1; return M
