"""lap4.py NAME     frame times of quiet4.sh: gpu ms on the same 2 m of the way, A (coarse mirror meshes) against B (fine). The 3 s after each switch are left out. LIGHT"""
import csv,sys,numpy as np
n=sys.argv[1]; R="C:/Backyard/"; F=list(csv.DictReader(open(R+f"checks/LIGHT/q4_{n}/frames.csv"))); ms=np.array([float(f["ms"]) for f in F]); t=np.cumsum(ms)/1000; g=np.array([float(f["gpu"]) for f in F]); p=np.array([(float(f["x"]),float(f["y"])) for f in F])
sw=[float(a.split("|")[0]) for a in open(R+f"world/src/LIGHT/lap4_{n}.txt").read().split("#")]; k=np.searchsorted(sw,t)-1; ok=(k>=0)&(t-np.array(sw)[k.clip(0)]>3); A=ok&(k%2==0); B=ok&(k%2==1)
print(n,len(F),"frames",f"{t[-1]:.0f} s"); 
for q,m in (("A coarse",A),("B fine",B)): print(f"  {q}: gpu middle {np.median(g[m]):.2f}  95% {np.percentile(g[m],95):.2f}  worst {g[m].max():.1f}   frame middle {np.median(ms[m]):.2f}  95% {np.percentile(ms[m],95):.2f}  over 16.7 ms {100*(ms[m]>16.7).mean():.1f} %")
c=(p//2).astype(int); d=[(np.median(g[B&(c==u).all(1)])-np.median(g[A&(c==u).all(1)]),np.median(g[A&(c==u).all(1)]),tuple(u*2+1)) for u in np.unique(c[A|B],axis=0) if (A&(c==u).all(1)).sum()>20 and (B&(c==u).all(1)).sum()>20]
D=np.array([x[0] for x in d]); print(f"  B - A on the same place: middle {np.median(D):+.2f} ms, from {D.min():+.2f} to {D.max():+.2f}, {len(d)} places"); print("  heaviest places A:",[(round(float(x[1]),1),tuple(int(v) for v in x[2])) for x in sorted(d,key=lambda x:-x[1])[:4]])
