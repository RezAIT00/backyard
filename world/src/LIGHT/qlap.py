"""qlap.py make store|home [set]     path and settings for one quiet run: the same short lap again and again, one setting changed per lap, base laps between them -> qlap_NAME.json (path), qlap_NAME.txt (AT=), qlap_NAME.lst
qlap.py read store|home [set]     table: graphics card ms per setting against the base laps before and after, at the same metres of the lap. The first 3 s after a switch are left out.   qlap.sh NAME [set] does both. LIGHT"""
import csv,json,math,sys,numpy as np
R="C:/Backyard/"; W=R+"world/src/LIGHT/"
SV="r.Shadow.Virtual."; L="r.Lumen."
BASE={SV+"SMRT.RayCountLocal":8,SV+"SMRT.RayCountDirectional":8,SV+"SMRT.AdaptiveRayCount":0,SV+"ResolutionLodBiasDirectional":-1.5,SV+"ResolutionLodBiasDirectionalMoving":-1.5,L+"Reflections.DownsampleFactor":1,L+"Reflections.DownsampleCheckerboard":0,L+"Reflections.MaxRoughnessToTraceClamp":1,L+"HardwareRayTracing.LightingMode":1,L+"ScreenProbeGather.IntegrateDownsampleFactor":1,L+"ScreenProbeGather.ShortRangeAO.DownsampleFactor":1,L+"TranslucencyReflections.FrontLayer.Enable":1,"r.ScreenPercentage":100,"r.TSR.History.ScreenPercentage":200,"r.MegaLights.EnableForProject":0,L+"Reflections.AsyncCompute":0,"r.TSR.AlphaChannel":-1}
V=dict(base={},warm={},loc4={SV+"SMRT.RayCountLocal":4},dir4={SV+"SMRT.RayCountDirectional":4},adapt={SV+"SMRT.AdaptiveRayCount":1},lod0={SV+"ResolutionLodBiasDirectional":0,SV+"ResolutionLodBiasDirectionalMoving":0},chk={L+"Reflections.DownsampleFactor":2,L+"Reflections.DownsampleCheckerboard":1},rough3={L+"Reflections.MaxRoughnessToTraceClamp":.3},gi2={L+"HardwareRayTracing.LightingMode":2},
 int2={L+"ScreenProbeGather.IntegrateDownsampleFactor":2,L+"ScreenProbeGather.ShortRangeAO.DownsampleFactor":2},front0={L+"TranslucencyReflections.FrontLayer.Enable":0},sp77={"r.ScreenPercentage":77},sp87={"r.ScreenPercentage":87},hist100={"r.TSR.History.ScreenPercentage":100},mega={"r.MegaLights.EnableForProject":1},rasync={L+"Reflections.AsyncCompute":1},alpha={"r.TSR.AlphaChannel":1})
F_={**V["loc4"],**V["adapt"],**V["chk"],**V["int2"]}; V.update(fast=F_,fasta={**F_,**V["alpha"]},fastr={**F_,**V["rough3"]},fastf={**F_,**V["front0"]},fasts={**F_,**V["sp87"]},fastd={**F_,**V["dir4"]})
LAP=dict(store=[[115.9,-289.32,-5.2],[117.83,-289.61,-5.16],[118.07,-291.79,-5.16],[118.22,-295.1,-5.16],[118.07,-291.79,-5.16],[117.83,-289.61,-5.16],[115.9,-289.32,-5.2]],
 home=[[-4.8,6.2,-.17],[-5.2,12.6,-.19],[-1.5,15.2,-.18],[.2,11,-.18],[-2,7,-.17],[-4.8,6.2,-.17]])
B_="warm base fast alpha base fasta fastr base fastf fastd base fasts fast base".split(); C_="warm base loc4 adapt base chk int2 base rough3 front0 base fast alpha base fasta fastr base fasts fast base hist100 sp87 base".split(); SETS=dict(store=dict(a="warm base loc4 adapt base chk rough3 base gi2 int2 base front0 mega base sp77 hist100 base".split(),b=B_,c=C_),home=dict(a="warm base dir4 adapt lod0 base chk rough3 base gi2 int2 base front0 rasync base sp77 hist100 base".split(),b=B_,c=C_))
def cmd(v,prev): return ";".join(f"{k} {x}" for k,x in {**BASE,**v}.items() if prev is None or {**BASE,**prev}[k]!=x) or "stat none"
def make(n,s):
    P=LAP[n]; ln=sum(math.dist(a[:2],b[:2]) for a,b in zip(P,P[1:])); S=SETS[n][s]; path=list(P)
    for _ in S[1:]: path+=P[1:]
    json.dump({"path":path},open(W+f"qlap_{n}.json","w")); T=ln/1.45; pv=None; at=[]
    for i,x in enumerate(S): at.append(f"{max(.1,i*T):.2f}|{cmd(V[x],pv)}"); pv=V[x]
    open(W+f"qlap_{n}.txt","w").write("#".join(at)); json.dump([S,ln,[float(a.split('|')[0]) for a in at]],open(W+f"qlap_{n}.lst","w")); print(n,len(S),"laps of",round(ln,1),"m,",round(T,1),"s, in all",round(T*len(S)),"s")
def read(n,s):
    S,ln,sw=json.load(open(W+f"qlap_{n}.lst")); F=list(csv.DictReader(open(R+f"checks/LIGHT/ql_{n}/frames.csv"))); c=lambda k:np.array([float(f[k]) for f in F]); ms,g,m=c("ms"),c("gpu"),c("m"); t=np.cumsum(ms)/1000
    k=np.searchsorted(sw,t)-1; ok=(k>=0)&(t-np.array(sw)[k.clip(0)]>3); ph=(m%ln//1).astype(int); lap=lambda i:{p:np.median(g[ok&(k==i)&(ph==p)]) for p in np.unique(ph[ok&(k==i)]) if (ok&(k==i)&(ph==p)).sum()>8}
    A=[lap(i) for i in range(len(S))]; B=[i for i,x in enumerate(S) if x=="base"]; print(n,len(F),"frames",round(t[-1]),"s"); print(f"{'setting':9s}{'middle':>8s}{'95%':>7s}{'frame':>7s}{'>16.7':>7s}   against base, same metre: middle (10% .. 90%)")
    for i,x in enumerate(S):
        q=ok&(k==i)
        if q.sum()<50: print(x,"no frames"); continue
        nb=[b for b in B if b!=i]; b0=[b for b in nb if b<i][-1:]+[b for b in nb if b>i][:1]; d=[A[i][p]-np.mean([A[b][p] for b in b0 if p in A[b]]) for p in A[i] if any(p in A[b] for b in b0)]
        print(f"{x:9s}{np.median(g[q]):8.2f}{np.percentile(g[q],95):7.2f}{np.median(ms[q]):7.2f}{100*(ms[q]>16.7).mean():6.0f}%   "+(f"{np.median(d):+.2f}  ({np.percentile(d,10):+.2f} .. {np.percentile(d,90):+.2f})" if d else "-"))
    q=np.isin(k,B)&ok; w=[(np.median(g[q&(ph==p)]),p) for p in np.unique(ph[q])]; print("heaviest metres, base:",[(round(float(a),1),int(p),tuple(np.round([np.median(c('x')[q&(ph==p)]),np.median(c('y')[q&(ph==p)])],1))) for a,p in sorted(w)[::-1][:4]])
if __name__=="__main__": (make if sys.argv[1]=="make" else read)(sys.argv[2],sys.argv[3] if len(sys.argv)>3 else "a")
