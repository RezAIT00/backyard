"""shedcorner.py: at three corners of the shed the two white corner boards ended 1 to 2 cm apart, one looked through a slit into the dark (seen 25 Dec 18:58 beside the water butt). The board on the long side moves over the end of the other one, 32 mm. After shedwood.py and barge.py. Flag "corner" in YARD.json; the old points are in checks/YARD/before19/shed_trim_P.npy"""
import json,os,sys,numpy as np; H=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,H); import fprobe as FP; E=FP.E; J=json.load(open(E+"YARD.json")); assert not J.get("corner"),"already done"
m=[m for m in J["meshes"] if m["name"]=="YARD_shed_trim"][0]; f=open(E+"YARD.bin","r+b"); P,T=FP.read(f,m)[:2]; X=P*[.01,-.01,.01]; l=FP.pieces(X*100,T); f.seek(m["off"]); raw=np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3); np.save(H+"/../../../checks/YARD/before19/shed_trim_P.npy",raw); n=0
for i in range(l.max()+1):
    q=np.unique(T[l==i]); a,b=X[q].min(0),X[q].max(0)
    if b[2]-a[2]<1.2 or b[1]-a[1]<.05 or b[0]-a[0]>.03: continue
    dy=-(a[1]-13.909) if a[1]<14.5 else 15.890-b[1]; assert .02<abs(dy)<.04,dy; raw[q,1]-=dy*100; n+=1; print("board",i,a.round(3),b.round(3),"moves",round(float(dy),3))
assert n==3; f.seek(m["off"]); f.write(raw.astype(np.float32).tobytes()); f.close(); J["corner"]=1; t=E+"YARD.json.tmp"; json.dump(J,open(t,"w")); os.replace(t,E+"YARD.json")
