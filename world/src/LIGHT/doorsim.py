"""doorsim.py   ByEye's rule with the light the film's camera REALLY saw (meter.py), against the exposure fitted to the film's frames (evfit2). First at the film's speed, then walking faster. Variants = changes to the rule. LIGHT"""
import sys; sys.argv=["x"]; import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): import doorlag as D
import numpy as np, math, eye_live as E
T={1:.017,300:.2,330:.230,372:.289,388:.454,404:.599,455:.506,465:.490,471:.512,540:.841,605:.302,700:.9,820:1.848}; FIT={330:.33,372:.22,388:.14,404:.06,455:-.99,465:-1.21,471:-1.46,540:-2.18,605:-2.08,820:-2.22}
n=np.arange(1,821); x=np.interp(n,list(T),np.log2(list(T.values()))); w=D.w[:820]; y=D.y[:820]
def run(speed,start=300,floor=None,hold=0,**p):
    e=D.Eye(x[0],w[0]); e.P=dict(D.Eye.P,**p); o=np.zeros(820); out=99.; 
    for i in range(820):
        dt=1/30/(speed if i>340 else 1); q=x[i]
        if w[i]>.85: out=0
        else: out+=dt
        if floor is not None and w[i]<.85 and i>340: k=max(0,1-out/hold); q=max(q,q+(math.log2(floor)-q)*k*(1-w[i]) if q<math.log2(floor) else q)
        o[i]=e.step(q,w[i],dt)
    return o
N=[330,372,388,404,430,455,465,471,500,540,605,820]; print(f"{'frame':22s}"+" ".join(f"{k:6d}" for k in N)); print(f"{'y':22s}"+" ".join(f"{y[k-1]:6.2f}" for k in N)); print(f"{'film frames':22s}"+" ".join(f"{FIT[k]:6.2f}" if k in FIT else "      " for k in N))
for nm,s,p in (("game x1",1,{}),("game x1.6",1.6,{}),("floor .8 3 s",1.6,dict(floor=.8,hold=3)),("floor 1.1 3 s",1.6,dict(floor=1.1,hold=3)),("floor 1.1 5 s",1.6,dict(floor=1.1,hold=5)),("floor 1.1 5 s su .4",1.6,dict(floor=1.1,hold=5,su=.4)),("x1 floor 1.1 5 s",1,dict(floor=1.1,hold=5))):
    o=run(s,**p); print(f"{nm:22s}"+" ".join(f"{o[k-1]:6.2f}" for k in N))
