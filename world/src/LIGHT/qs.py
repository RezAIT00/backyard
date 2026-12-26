"""qs.py make | read     STORE measured in one quiet run, through the shop door only once: laps on the street (there and back), then rings round the shelves. One setting per lap, compared with the base laps before and after AT THE SAME SPOT (half metre cells).   qs.sh check = the path without a picture, qs.sh = the quiet run. LIGHT"""
import csv,json,math,sys,numpy as np; sys.path.insert(0,"C:/Backyard/world/src/LIGHT"); from qlap import BASE,V,R,W,L,SV; import qlap
SPEED=1.635; O=R+"checks/LIGHT/qs/"
SMALL={**V["loc4"],**V["lod0"],**V["chk"],**V["int2"]}; M2=V["gi2"]; X=dict(out={**M2},outfast={**SMALL,**M2},outfast87={**SMALL,**M2,**V["sp87"]},out1={},base={},fast=SMALL,fast87={**SMALL,**V["sp87"]},gi2=M2)
STREET=[[118.6,-279.5,-5.2],[118.5,-284.5,-5.2],[118.0,-287.6,-5.2],[117.1,-288.3,-5.2],[116.1,-287.6,-5.2],[116.0,-284.5,-5.2],[116.3,-280.0,-5.2],[117.4,-278.8,-5.2],[118.6,-279.5,-5.2]]
WAY=[[118.5,-284.5,-5.2],[117.828,-289.607,-5.16],[118.071,-291.794,-5.16],[118.221,-293.689,-5.16]]
RING=[[118.221,-293.95,-5.16],[118.224,-294.896,-5.16],[118.688,-299.07,-5.16],[119.029,-300.059,-5.16],[121.02,-299.868,-5.16],[122.505,-299.652,-5.16],[122.737,-299.023,-5.16],[122.185,-294.053,-5.16],[121.9,-293.45,-5.16],[118.221,-293.95,-5.16]]
A_="out out outfast out outfast87 out out1 out".split(); B_="base base fast base fast87 base gi2 base".split()
dist=lambda P: sum(math.dist(a[:2],b[:2]) for a,b in zip(P,P[1:]))
def make():
    P=[STREET[0]]; at=[]; pv=None; m=0
    for piece,S in ((STREET,A_),(None,None),(RING,B_)):
        if piece is None: P+=WAY; m=dist(P); continue
        if P[-1]!=piece[0]: P.append(piece[0]); m=dist(P)
        for x in S: at.append([max(.1,m/SPEED),x,"in" if piece is RING else "out"]); P+=piece[1:]; m=dist(P)
    json.dump({"path":P},open(W+"qs_path.json","w")); json.dump(at,open(W+"qs_at.json","w")); s=[]
    for t,x,_ in at: v={**BASE,**X[x]}; s.append(f"{t:.2f}|"+(";".join(f"{k} {a}" for k,a in v.items() if pv is None or pv[k]!=a) or "stat none")); pv=v
    open(W+"qs_at.txt","w").write("#".join(s)); print("laps",len(at),"metres",round(m),"seconds",round(m/SPEED),"street lap",round(dist(STREET),1),"ring",round(dist(RING),1))
def read():
    at=json.load(open(W+"qs_at.json")); F=list(csv.DictReader(open(O+"frames.csv"))); c=lambda k:np.array([float(f[k]) for f in F]); ms,g,x,y=c("ms"),c("gpu"),c("x"),c("y"); t=np.cumsum(ms)/1000; sw=np.array([a[0] for a in at]); k=np.searchsorted(sw,t)-1; end=np.append(sw[1:],t[-1]); ok=(k>=0)&(t-sw[k.clip(0)]>2.5)
    cell=np.char.add(np.round(x*2).astype(int).astype(str),np.char.add("_",np.round(y*2).astype(int).astype(str))); inside=y<-293.0
    ok&=np.array([(at[i][2]=="in")==bool(q) if i>=0 else False for i,q in zip(k,inside)]); print(len(F),"frames",round(t[-1]),"s"); print(f"{'':4s}{'setting':10s}{'frame ms':>9s}{'95%':>7s}{'gpu':>7s}{'>16.7':>7s}{'>25':>5s}   frame ms against base at the same spot: middle (10% .. 90%)")
    med=lambda q:{p:np.median(ms[q&(cell==p)]) for p in np.unique(cell[q]) if (q&(cell==p)).sum()>6}; A=[med(ok&(k==i)) for i in range(len(at))]
    for i,(s,n,w) in enumerate(at):
        q=ok&(k==i); b0=[j for j,a in enumerate(at) if a[2]==w and a[1]==("base" if w=="in" else "out") and j!=i and j not in (0,len(A_))]; b=[j for j in b0 if j<i][-1:]+[j for j in b0 if j>i][:1]
        if q.sum()<50: print(w,n,"no frames"); continue
        d=[A[i][p]-np.mean([A[j][p] for j in b if p in A[j]]) for p in A[i] if any(p in A[j] for j in b)]
        print(f"{w:4s}{n:10s}{np.median(ms[q]):9.2f}{np.percentile(ms[q],95):7.2f}{np.median(g[q]):7.2f}{100*(ms[q]>16.7).mean():6.0f}%{100*(ms[q]>25).mean():4.0f}%   "+(f"{np.median(d):+.2f}  ({np.percentile(d,10):+.2f} .. {np.percentile(d,90):+.2f})" if d else "-"))
if __name__=="__main__": (make if sys.argv[1]=="make" else read)()
