"""Assemble six real-time master captures without time stretching. Keep raw files for clipping checks."""
from pathlib import Path
import json,numpy as np,soundfile as sf
C=Path(__file__).resolve().parents[3]/'checks/SOUND'
log=[];t=0
with sf.SoundFile(C/'game.wav','w',48000,2,'PCM_16') as dst:
 for q in range(0,1710,285):
  f=C/f'part{q}.wav'
  x,s=sf.read(f,dtype='float32',always_2d=True)
  assert s==48000 and x.shape[1]==2 and len(x)>s*60,f
  clip=int((abs(x)>=.99996).sum());peak=float(abs(x).max())
  a=np.linspace(0,1,480)[:,None]
  x[:480]*=a;x[-480:]*=a[::-1]
  dst.write(x)
  log.append(dict(start_m=q,start_s=t,duration=len(x)/s,peak=peak,full_scale_samples=clip))
  t+=len(x)/s
print(log)
(C/'parts.json').write_text(json.dumps(log,indent=2))
