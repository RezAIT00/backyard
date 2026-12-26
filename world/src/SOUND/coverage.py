"""Geometry-only upper bounds. Counts do not include footstep and UI voices or model CPU time."""
from pathlib import Path
import json,numpy as np,sys,soundfile as sf
W=Path(__file__).resolve().parent;C=W.parents[2]/'checks/SOUND'
sys.path.insert(0,str(W.parents[1]));import plan
q=np.array(plan.LOOP);d=np.r_[0,np.cumsum(np.linalg.norm(np.diff(q,axis=0),axis=1))]
t=np.arange(0,d[-1]/1.45,.2);x,y=[np.interp(t*1.45,d,z) for z in q.T]
z=np.interp(t,t[::8],plan.z(x[::8],y[::8]))+1.68
beds=np.zeros(len(t));ev=beds.copy();active=beds.copy()
bank={f.stem:sf.info(f).duration for f in (W/'wav').glob('*/*.wav')}
for name,X,Y,Z,r,v,pitch,gap in json.loads((W/'sources.json').read_text()):
 hits=(X-x)**2+(Y-y)**2+(Z-z)**2<r*r
 if gap:
  ev+=hits
  active+=hits*min(1,bank[name]/gap)
 else:beds+=hits
stats={}
for n,a,b in [('full',0,1180),('home',60,120),('mill',260,300),('town',420,480),('creek',740,820),('pond',945,990)]:
 k=(t>a)&(t<b)
 stats[n]=dict(max_beds=int(beds[k].max()),max_in_range_events=int(ev[k].max()),mean_estimated_voices=round(float((beds+active)[k].mean()),2),max_in_range=int((beds+ev)[k].max()))
print(stats);(C/'coverage.json').write_text(json.dumps(stats,indent=2))
