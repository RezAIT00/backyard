"""soiledge.py: the same dive (soil.py edge) in the finished LAWN_SOIL.bin, positions and normals; once (flag "edge")"""
import json,numpy as np,sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import soil,bywrite as W
E=W.EXP+"/"; J=json.load(open(E+"LAWN_SOIL.json")); assert not J.get("edge"); f=open(E+"LAWN_SOIL.bin","r+b")
for m in J["meshes"]:
    f.seek(m["off"]); P=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3).astype(float); T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); at=np.array(m.get("at",(0,0,0)),float); Q=(P+at)*[.01,-.01,.01]; d=soil.edge(Q[:,0],Q[:,1]); P2=P.copy(); P2[:,2]-=d*100; f.seek(m["off"]); f.write(P2.astype(np.float32).tobytes()); k=(d[T]>0).any(1); S=Q.copy(); S[:,2]-=d; N=W.normals(S,T); o=m["off"]+m["nv"]*12+m["nt"]*12; i=np.nonzero(k)[0]; f.seek(o); A=np.fromfile(f,np.float32,m["nt"]*9).reshape(-1,3,3); A[i]=N[T[i]]*np.array([1,-1,1],np.float32); f.seek(o); f.write(A.tobytes()); print(m["name"],"points lowered",(d>0).sum(),"deepest cm",round(d.max()*100,1),"normal up",round(float(A[i][:,:,2].mean()),2),"before",round(float(N[:,2].mean()),2))
J["edge"]=1; f.close(); json.dump(J,open(E+"LAWN_SOIL.json","w"))
