"""mspot.py: the scanned clay pot (Megascans flower_pot, Fab licence) in place of two of the four modelled ones, PLANTS_pot_933 and _937: same place, same width and height, own turn. Its pictures: export/tex/PLANTS_mspot_*.png. Can be repeated.   python mspot.py"""
import sys,os,json,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import glb,fprobe as FP; from mend_io import wr
E=FP.E; J=json.load(open(E+"PLANTS.json")); f=open(E+"PLANTS.bin","r+b"); P0,T,N,U,X=glb.load("flower_pot_tmckfishw"); sg=np.sign((np.cross(P0[T[:,1]]-P0[T[:,0]],P0[T[:,2]]-P0[T[:,0]])*N.mean(1)).sum(1).mean())
for k in ("base","orm","n"): X[k].convert("RGB").save(f"{E}tex/PLANTS_mspot_{k}.png")
for n,yaw in (("PLANTS_pot_933",.8),("PLANTS_pot_937",3.9)):
    m=next(m for m in J["meshes"] if m["name"]==n); 
    if "pot0" not in m: m["pot0"]=dict(at=m["at"],size=m["size"])
    at,sz=np.array(m["pot0"]["at"])*[.01,-.01,.01],np.array(m["pot0"]["size"]); s=np.array([sz[:2].mean()/np.ptp(P0,axis=0)[:2].mean()]*2+[sz[2]/P0[:,2].max()]); c,q=np.cos(yaw),np.sin(yaw); R=np.array([[c,-q,0],[q,c,0],[0,0,1]]); P=(P0*s)@R.T+[at[0],at[1],at[2]-sz[2]/2]; nn=N/s; nn/=np.linalg.norm(nn,axis=2,keepdims=True); t=T if sg*m.get("w",1)>0 else T
    m["slots"]=[["atlas","PLANTS_mspot"]]; wr(f,m,P,t,nn@R.T,U,np.ones((len(T),3,4)),np.zeros(len(T),np.int32)); m["nuv"]=1; print(n,"scale",s.round(2),"triangles",len(T),"at",np.round(m["at"],1),"size",np.round(m["size"],2),"winding",sg)
f.close(); t=E+"PLANTS.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"PLANTS.json")
