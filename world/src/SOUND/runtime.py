"""Compare live captures at physical route distances, not matching wall clock seconds."""
import numpy as np, soundfile as sf, json, re
from pathlib import Path
from compare import measure,C
from scipy import signal
def frames(n):
 f=C/n/'frames.csv'
 return np.loadtxt(f,skiprows=1,delimiter=',',encoding='utf-8-sig')
def levels(name):
 x,s=sf.read(C/f'{name}.wav',dtype='float32',always_2d=True)
 return dict(seconds=round(len(x)/s,2),sample_rate=s,channels=x.shape[1],peak=round(float(20*np.log10(abs(x).max()+1e-12)),2),full_scale=int((abs(x)>.99996).sum()),mono_rms=measure(x.mean(1),s)[0])
stats={}
for name in ['base','smoke','doors']+[f'part{i}' for i in range(0,1710,285)]:
 if not (C/f'{name}.wav').exists():continue
 info=levels(name);stats[name]=info
 path=C/name
 log=path/('doorsound.log' if name=='doors' else 'sound.log')
 if log.exists():
  lines=log.read_text(encoding='utf8',errors='replace').splitlines()
  info['timing_warnings']=sum('the sound run is' in l for l in lines)
  info['summary']=[l.split('LogByGame:')[-1].strip() for l in lines if any(q in l for q in ['BYWALK steps on:','BYWALK SUMMARY','BYDOORS done','BYSOUND missing','BYWALK sound '])]
 if (path/'frames.csv').exists():
  a=frames(name)
  info['route']=[a[0,0],a[-1,0]]
  for i,k in enumerate(['gpu','game','render'],2):
   info[k+'_p50_p95_ms']=np.round(np.percentile(a[:,i],[50,95]),2).tolist()
 print(name,info)
if (C/'game.wav').exists():
 starts=json.loads((C/'parts.json').read_text());ms=[];ts=[]
 for part in starts:
  a=frames('part'+str(part['start_m']))
  ms.extend(np.maximum.accumulate(a[:,0]));ts.extend(part['start_s']+np.linspace(0,part['duration'],len(a)))
 stats['zones']={}
 for n,i,j in [('street',60,120),('mill',260,300),('town',420,480),('creek',740,820),('pond',945,990),('return',1090,1150)]:
  a,b=np.interp(np.array([i,j])*1.45,ms,ts)
  x,s=sf.read(C/'game.wav',start=int(48000*a),stop=int(48000*b),dtype='float32')
  stats['zones'][n]=measure(x.mean(1),s)
 print(stats['zones'])
(C/'runtime.json').write_text(json.dumps(stats,indent=1))
