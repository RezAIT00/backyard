"""pane_sun.py   who shades the kitchen window's glass? rays from win.json's first pose to the glass, from there to the sun (exports, no Unreal). LIGHT"""
import sys, json, numpy as np; R="C:/Backyard/"; sys.path.insert(0,R+"world/src/WORLD/inspect"); import load, checks as C
W,t=load.load("HOME",([-12,-1.5,.3],[4.5,20,15])); s=C.Scene(W,t); k=[q for q in json.load(open(R+"world/src/LIGHT/win.json"))["shots"] if q["name"]=="base_30"][0]
f=np.array(k["fwd"]); r=np.cross(f,k["up"]); r/=np.linalg.norm(r); u=np.cross(r,f); h=np.tan(np.radians(k["hfov"])/2); X=np.arange(1380,1700,8); Y=np.arange(330,560,12); g=[(x,y) for y in Y for x in X]
D=np.array([f+r*h*(x/960-1)-u*h*(y/960-540/960) for x,y in g]); D/=np.linalg.norm(D,axis=1)[:,None]; O=np.tile(np.array(k["pos"]),(len(D),1)); d,tr,ins=t.ray(O,D,60.); S=np.array([-.434084,.694680,.573576]); P=O+D*(np.minimum(d,50))[:,None]
nm=lambda d_,tr_,i_:[("-" if not np.isfinite(a) else s.name(t.base[i]+t.tc[q])+"["+s.slot(q,s.mesh[t.base[i]+t.tc[q]])+"]") for a,q,i in zip(d_,tr_,i_)]
A=nm(d,tr,ins); a=np.full(len(P),2e-3); B=["?"]*len(P); d2=np.zeros(len(P))
for _ in range(12):      # through glass
    z,t2,i2=t.ray(P+S*a[:,None],np.tile(S,(len(P),1)),40.); b=nm(z,t2,i2)
    for j in range(len(P)):
        if B[j]=="?" and "glass" not in b[j]: B[j]=b[j]; d2[j]=a[j]+z[j] if np.isfinite(z[j]) else 0
        elif B[j]=="?": a[j]+=z[j]+1e-3; L={}
for j,(a,b) in enumerate(zip(A,B)): L.setdefault((a,b),[]).append(j)
K={}; 
for n,(q,v) in enumerate(sorted(L.items(),key=lambda z:-len(z[1]))): c="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ"[min(n,51)]; [K.__setitem__(j,c) for j in v]; n<26 and print(c,len(v),q[0],"| sun blocked by",q[1],"at %.2f m, point %s"%(np.median(d2[v]) if np.isfinite(d2[v]).all() else 0,P[v[len(v)//2]].round(2)))
for y in range(len(Y)): print("".join(K[y*len(X)+x] for x in range(len(X))))
