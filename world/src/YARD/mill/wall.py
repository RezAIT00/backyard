"""wall.py: the simulated walls (wall_sim.py) set along the road, every stone kind one instanced mesh"""
import numpy as np,sys; import out as O; from out import plan
W=[("A",.3,6.95),("B",44.35,6.95),("C",50.55,6.95)]      # piece, metre where it begins, distance from the middle of the road
D=np.load(O.R+"assets/mill/stones.npz"); n=int(D["n"]); X=[[] for _ in range(n)]; r=np.random.default_rng(4); Z=[]
for nm,s0,off in W:
    for i,u,v,z,w,x,y,q,s in np.load(O.R+f"assets/mill/wall_{nm}.npz")["X"]:
        px,py,h=O.rd(s0+u,off+v); gx,gy,_=O.rd(s0+u,off+np.clip(v,-.3,.3)) if abs(v)<.5 else (px,py,0); g=float(plan.surface(gx,gy)); A=np.array([[1-2*(y*y+q*q),2*(x*y-w*q),2*(x*q+w*y)],[2*(x*y+w*q),1-2*(x*x+q*q),2*(y*q-w*x)],[2*(x*q-w*y),2*(y*q+w*x),1-2*(x*x+y*y)]]); c,k=np.cos(h),np.sin(h); B=np.eye(4); B[:3,:3]=np.array([[c,-k,0],[k,c,0],[0,0,1]])@A*s; B[:3,3]=(px,py,g+z-.04); X[int(i)].append(B)
    L=max(np.load(O.R+f"assets/mill/wall_{nm}.npz")["X"][:,1]); Z.append([list(O.rd(a,o)[:2]) for a,o in [(s0+t,off-.42) for t in np.linspace(0,L,6)]+[(s0+t,off+.42) for t in np.linspace(L,0,6)]])
O.begin(["stone"]); t=0
for i in range(n):
    if X[i]: t+=O.inst(f"stone_{i:02d}",D[f"P{i}"].astype(float),D[f"T{i}"],D[f"N{i}"].astype(float),D[f"U{i}"].astype(float),["MILL_"+str(D["pic"][i])],X[i],col=1)
print("stones",sum(map(len,X)),"placed triangles",t); O.end(); import json; json.dump(Z,open(O.H+"/zone_wall.json","w"))
