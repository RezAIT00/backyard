"""joined.py    all exports: meshes longer than 3 m that hold many loose pieces (Lumen has only 12 cards per mesh, the rest counts as black)"""
import json,glob,os,numpy as np,sys
from concurrent.futures import ProcessPoolExecutor
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def one(f):
    A=os.path.basename(f)[:-5]; out=[]
    if A.endswith("_inc") or not os.path.exists(f[:-5]+".bin"): return A,out
    J=json.load(open(f)); b=open(f[:-5]+".bin","rb")
    for r in J.get("meshes",[]):
        if "at" not in r or max(r["size"])<3 or r["nt"]>400000 or all(k=="glass" for k,_ in r["slots"]) or (r.get("opt") or {}).get("hidden"): continue
        b.seek(r["off"]); P=np.frombuffer(b.read(r["nv"]*12),"<f4").reshape(-1,3); I=np.frombuffer(b.read(r["nt"]*12),"<i4").reshape(-1,3); w=np.unique(np.round(P,1),axis=0,return_inverse=True)[1].ravel(); T=w[I]
        k,l=connected_components(coo_matrix((np.ones(len(T)*2),(np.r_[T[:,0],T[:,1]],np.r_[T[:,1],T[:,2]])),shape=(w.max()+1,)*2),directed=False)
        if k>25: out.append((r["name"],[round(x,1) for x in r["size"]],int(k),r["nt"]))
    return A,out
if __name__=="__main__":
    with ProcessPoolExecutor(6) as p:
        for A,o in p.map(one,sorted(glob.glob("unreal/export/*.json"))):
            if o: print(A,len(o),"joined meshes, worst:",*sorted(o,key=lambda x:-x[2])[:4],sep="\n    ")
