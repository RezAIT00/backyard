"""pick.py SHOTS.json NAME px,py [px,py ...] [AREAS=PLANTS,YARD,LITTER]    what stands at a pixel of a game picture (1920 x 1080): mesh, triangle, slot, distance, front or back"""
import json,sys,numpy as np; E="C:/Backyard/unreal/export/"; a=[x for x in sys.argv[1:] if "=" not in x]; kv=dict(x.split("=") for x in sys.argv[1:] if "=" in x); s=next(q for q in json.load(open(a[0]))["shots"] if q["name"]==a[1]); c=np.array(s["pos"]); F=np.array(s["fwd"]); F/=np.linalg.norm(F); r=np.cross(F,s.get("up",[0,0,1])); r/=np.linalg.norm(r); up=np.cross(r,F); t=np.tan(np.radians(s["hfov"]/2)); D=[]
for q in a[2:]: x,y=map(float,q.split(",")); d=F+r*(x/960-1)*t+up*(1-y/540)*t*9/16; D.append((q,d/np.linalg.norm(d)))
H={q:[] for q,_ in D}
for ar in kv.get("AREAS","PLANTS,YARD,LITTER").split(","):
    J=json.load(open(E+ar+".json")); f=open(E+ar+".bin","rb"); I=np.fromfile(E+ar+".inst",np.float32) if False else None
    for m in J["meshes"]:
        if "at" not in m: continue
        f.seek(m["off"]); P=(np.fromfile(f,np.float32,m["nv"]*3).reshape(-1,3)+m["at"])*[.01,-.01,.01]-c; lo,hi=P.min(0),P.max(0); go=[]
        for q,d in D:
            with np.errstate(divide="ignore",invalid="ignore"): u,v=lo/d,hi/d
            if np.minimum(u,v).max()<=np.maximum(u,v).min() and np.maximum(u,v).min()>0: go.append((q,d))
        if not go: continue
        T=np.fromfile(f,np.int32,m["nt"]*3).reshape(-1,3); A=P[T[:,0]]; e1,e2=P[T[:,1]]-A,P[T[:,2]]-A; qq=np.cross(-A,e1)
        for q,d in go:
            h=np.cross(d,e2); de=(e1*h).sum(1); de[de==0]=1e-20; u=(-A*h).sum(1)/de; v=(qq@d)/de; w=(e2*qq).sum(1)/de; k=np.nonzero((u>0)&(v>0)&(u+v<1)&(w>.02))[0]
            H[q]+=[(round(float(w[i]),3),ar,m["name"],int(i),m["nt"],"front" if de[i]*1<0 else "back") for i in k]
for q in H: print(q,*sorted(H[q])[:5],sep="\n   ")
