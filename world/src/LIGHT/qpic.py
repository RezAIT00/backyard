"""qpic.py    the settings of qlap.py as still pictures: qpic_store.json, qpic_home.json (every setting at every place, base first and last) -> checks/LIGHT/qp_NAME;   qpic.py diff NAME   = how far each one is from the base, against the difference between the two base pictures. LIGHT"""
import json,sys,numpy as np
from qlap import BASE,V,R,W
S5={s["name"]:s for s in json.load(open(W+"shop5.json"))["shots"]}; FA={s["name"]:s for f in ("film_all","garden") for s in json.load(open(W+f+".json"))["shots"]}; PH={s["name"]:s for s in json.load(open(W+"pf_store.json"))["shots"]}
C=dict(store=[dict(S5["aisle"],ev=.9),dict(S5["veg"],ev=.9),dict(PH["outB"],ev=-.4,hfov=78),dict(PH["stE"],ev=-2.2,hfov=78)],home=[FA["f0820"],dict(FA["f0471"],ev=-2.4),FA["f1500"],FA["f0005"]])
T=dict(store="base loc4 adapt chk rough3 gi2 int2 front0 mega sp77 sp87 hist100 base2".split(),home="base dir4 adapt lod0 chk rough3 gi2 int2 front0 sp77 sp87 hist100 base2".split())
if sys.argv[1:2]!=["diff"]:
    for n in C:
        sh=[]
        for c in C[n]:
            for i,x in enumerate(T[n]): sh.append(dict(c,name=f"{c['name']}_{x}",settle=300 if i==0 else 110,cmds=[f"{a} {b}" for a,b in {**BASE,**V.get(x,{})}.items()]))
        sh[-1]=dict(sh[-1]); json.dump({"out":R+f"checks/LIGHT/qp_{n}","settle":110,"measure":10,"profile":False,"shots":sh},open(W+f"qpic_{n}.json","w"),indent=0); print(n,len(sh))
else:
    import cv2; n=sys.argv[2]; D=R+f"checks/LIGHT/qp_{n}/"; g=lambda p:cv2.imread(D+p+".png").astype(np.float32); b=lambda a,s:cv2.GaussianBlur(a,(0,0),s)
    print("place_setting         mean diff  p99  | blotches (after 15 px blur) mean  p99.5 | brightness ours/base | fine detail ours/base")
    for c in C[n]:
        r=g(c["name"]+"_base"); f=lambda a:(a-b(a,1.5)).std()
        for x in T[n][1:]:
            try: a=g(f"{c['name']}_{x}")
            except Exception: print(c["name"],x,"missing"); continue
            d=abs(a-r).mean(2); e=abs(b(a,15)-b(r,15)).mean(2); print(f"{c['name']+'_'+x:20s} {d.mean():8.2f} {np.percentile(d,99):6.0f}  | {e.mean():6.2f} {np.percentile(e,99.5):6.1f}  | {a.mean()/r.mean():.3f}  | {f(a)/f(r):.3f}")
