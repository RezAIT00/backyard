"""lapwhere.py home|store    where on the lap the time goes, and the shape of the long frames, from the last qlap run. LIGHT"""
import csv,json,sys,numpy as np
n=sys.argv[1]; S,ln,sw=json.load(open(f"world/src/LIGHT/qlap_{n}.lst")); F=list(csv.DictReader(open(f"checks/LIGHT/ql_{n}/frames.csv"))); c=lambda k:np.array([float(f[k]) for f in F]); ms,g,m,gm=c("ms"),c("gpu"),c("m"),c("game"); t=np.cumsum(ms)/1000; lap=np.searchsorted(sw,t)-1; d=m%ln
ok=np.array([t[i]-sw[max(lap[i],0)]>3 for i in range(len(t))]); B=np.isin(lap,[k for k,s in enumerate(S) if s=="base"])&ok; names=[x for x in dict.fromkeys(S) if x not in("base","warm") and (lap==S.index(x)).any()]
print("base frame %.1f gpu %.1f game %.1f, metres walked %.0f of %.0f"%(np.median(ms[B]),np.median(g[B]),np.median(gm[B]),m.max(),ln*len(S))); print("  m  base gpu frame  95%  >25 | frame ms: "+" ".join(f"{x:>6s}" for x in names))
for a in np.arange(0,ln,2 if n=="home" else 1.5):
    w=(d>=a)&(d<a+(2 if n=="home" else 1.5)); k=B&w
    if k.sum()<20: continue
    print(f"{a:4.1f} {np.median(g[k]):8.1f} {np.median(ms[k]):5.1f} {np.percentile(ms[k],95):5.1f} {100*(ms[k]>25).mean():3.0f}% |           "+" ".join(f"{np.median(ms[(lap==S.index(x))&ok&w]) if ((lap==S.index(x))&ok&w).any() else np.nan:6.1f}" for x in names))
L=np.where(B&(ms>25))[0]; run=np.split(L,np.where(np.diff(L)>1)[0]+1); print("long frames in base laps:",len(L),"in",len(run),"groups; group sizes",np.bincount([len(r) for r in run])[:8]); print("gpu in long frames %.1f, frame %.1f, game %.1f"%(np.median(g[L]),np.median(ms[L]),np.median(gm[L]))); print("gap between groups, frames:",np.percentile(np.diff([r[0] for r in run]),[10,50,90]))
