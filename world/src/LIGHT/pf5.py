"""pf5.py   the shop with stored light (LightingMode 0): what else is needed for 16.6 ms at the two dearest spots -> pf5.json (qshots.sh pf5 Test_HERO_STORE); m0pic.json = stills of all shop cameras with full light, mode 2 and mode 0 -> checks/LIGHT/m0pic. LIGHT"""
import json; from pf3 import B,F,V,L,SV,FA,RC,W,C
import json
A=L+"ScreenProbeGather.ShortRangeAO.HorizonSearch.ForegroundSampleRejectDistanceFraction"; B={**B,A:.3}; N={**F,A:.04,L+"HardwareRayTracing.LightingMode":0}; O6={L+"ScreenProbeGather.TracingOctahedronResolution":6}; L2={SV+"SMRT.RayCountLocal":2}
S=dict(base={},m0=N,m0fl={**N,FA:0},m0flr3={**N,FA:0,RC:.3},m0flr3l2={**N,FA:0,RC:.3,**L2},m0flr3l2o6={**N,FA:0,RC:.3,**L2,**O6},m0s87={**N,**V["sp87"]},m0flr3s87={**N,FA:0,RC:.3,**V["sp87"]},m0b=N)
R="C:/Backyard/"; cm=lambda s:[f"{k} {v}" for k,v in {**B,**s}.items()]
json.dump(dict(out=R+"checks/LIGHT/pf5",settle=100,measure=60,profile=True,shots=[{**C[c],"name":f"{c}_{n}","settle":300 if n=="base" else 100,"cmds":cm(s)} for c in ("ra","rb") for n,s in S.items()]),open(W+"pf5.json","w"),indent=0)
d=json.load(open(W+"shopd.json")); print([s["name"] for s in d["shots"]],d["shots"][0].get("cmds"))
sh=[{**s,"name":f"{s['name']}_{n}","settle":200 if n=="m1" else 90,"cmds":cm(v)} for s in d["shots"] if s["name"]!="w" for n,v in dict(m1={},m0={**N},m0flr3={**N,FA:0,RC:.3}).items()]
json.dump(dict(out=R+"checks/LIGHT/m0pic",settle=90,measure=5,shots=sh),open(W+"m0pic.json","w"),indent=0); print(len(sh),"stills")
