"""bedleaf.py: the fallen leaves in the beds (PLANTS_leaf_* with the maple and birch pictures) had false colours, purple and pink (WORLD's fault 14): their tint was baked per point over a picture that changes faster than the points.
They are the same shapes as the loose leaves of LITTER, so each becomes one more placement of that mesh with its good material. Also 313 actors less. Flag "bedleaf" in both json"""
import json,os,numpy as np; from scipy.spatial import cKDTree; import sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import fprobe as FP
E=FP.E; J=json.load(open(E+"PLANTS.json")); L=json.load(open(E+"LITTER.json")); assert not J.get("bedleaf"); f=open(E+"PLANTS.bin","rb"); g=open(E+"LITTER.bin","rb"); rng=np.random.default_rng(14); put={}; err=[]; miss=[]
M={}
for m in L["meshes"]:
    if "fallen" in m["name"] and "twig" not in m["name"]: g.seek(m["off"]); P=np.fromfile(g,np.float32,m["nv"]*3).reshape(-1,3); M[m["name"]]=(m,P.astype(float),np.fromfile(g,np.int32,m["nt"]*3).reshape(-1,3))
def fit(A,B):
    """B = s R A + t"""
    a,b=A.mean(0),B.mean(0); U,S,V=np.linalg.svd((B-b).T@(A-a)); d=np.sign(np.linalg.det(U@V)); D=np.diag([1,1,d]); R=U@D@V; s=(S*[1,1,d]).sum()/((A-a)**2).sum(); X=np.eye(4); X[:3,:3]=R*s; X[:3,3]=b-R@a*s; return X,s
cor=lambda P,T:P[T.ravel()]
keep=[]
for m in J["meshes"]:
    if not any("fallen" in s[1] for s in m["slots"]): keep.append(m); continue
    f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+np.array(m["at"],np.float32); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); best=None
    for n,(q,PP,TT) in M.items():
        if q["nt"]==m["nt"]:
            X,s=fit(cor(PP,TT),cor(P.astype(float),T)); e=np.sqrt((((cor(PP,TT)@X[:3,:3].T+X[:3,3])-cor(P,T))**2).sum(1).mean()); best=min(best or (9e9,),(e,n,s,X),key=lambda t:t[0])
    if best is None or best[0]>.6:
        kind=[s[1] for s in m["slots"] if "fallen" in s[1]][0].split("_")[-1]; cand=[n for n,(q,_,_) in M.items() if (kind in q["slots"][0][1]) or (kind=="birch" and "birch" in n)]; miss.append((m["name"],m["nt"],None if best is None else round(best[0],2))); n=cand[len(miss)%len(cand)]; q,PP,_=M[n]; c=P.mean(0); w,e=np.linalg.eigh(np.cov((P-c).T)); w2,e2=np.linalg.eigh(np.cov((PP-PP.mean(0)).T)); R=e@e2.T; R=R*np.sign(np.linalg.det(R)) if np.linalg.det(R)>0 else (e*[1,1,-1])@e2.T; s=np.sqrt(w[2]/w2[2]); X=np.eye(4); X[:3,:3]=R*s; X[:3,3]=c-R@PP.mean(0)*s; best=(0,n,s,X)
    err.append(best[0]); put.setdefault(best[1],[]).append(best[3])
print("leaves",len(err),"fit error cm median %.3f max %.3f"%(np.median(err),max(err)),"by shape only",len(miss),miss[:6],"scale",np.round(np.percentile([np.linalg.norm(x[:3,0]) for v in put.values() for x in v],[0,50,100]),2))
if "dry" in sys.argv: sys.exit()
for n,A in put.items():
    X=np.array(A); a=np.fromfile(E+n+".inst",np.float32).reshape(-1,4,4); b=X.astype(np.float32); b=b.transpose(0,2,1) if abs(a[0,3,:3]).max()>1 else b; np.concatenate([a,b]).tofile(E+n+".inst"); np.concatenate([np.fromfile(E+n+".cust",np.float32),rng.random(len(A)).astype(np.float32)]).tofile(E+n+".cust"); M[n][0]["inst"]=len(a)+len(A)
J["meshes"]=keep; [J["leaf"].pop(k) for k in list(J["leaf"]) if "fallen" in k]; J["bedleaf"]=L["bedleaf"]=1; json.dump(J,open(E+"PLANTS.json","w")); json.dump(L,open(E+"LITTER.json","w"))
