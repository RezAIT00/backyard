"""Validate the source bank, level manifest, mix headroom and credit coverage."""
from pathlib import Path
import json,hashlib,re
import numpy as np,soundfile as sf
W=Path(__file__).resolve().parent;R=W.parents[2];C=R/'checks/SOUND'
bank={f.stem:f for f in (W/'wav').glob('*/*.wav')}
steps=set();onsets=[];peaks={}
for n,f in bank.items():
 info=sf.info(f);assert info.channels==1 and info.samplerate==48000 and info.subtype=='PCM_16',n
 x=sf.read(f)[0];peaks[n]=float(np.max(abs(x)))
 assert .0001<peaks[n]<.5,n
 if n.startswith('S_step_'):
  steps.add(hashlib.sha256(x.tobytes()).digest())
  onsets.append(int(np.argmax(abs(x)>.01*peaks[n])))
assert len(steps)==208 and max(onsets)<240
for mat in 'wood rug tile concrete asphalt grass gravel dirt stone leaves metal planks water'.split():
 for gait in ('walk','run'):
  for n in range(1,9):assert f'S_step_{mat}_{gait}_{n:02}' in bank
sources=json.loads((W/'sources.json').read_text())
for n,x,y,z,r,v,p,g in sources:
 assert n in bank and (n.startswith('E_')==bool(g)) and r>0 and v>0 and p>0
credits=(R/'assets/SOUND/CREDITS.md').read_text(encoding='utf8')
ids=re.findall(r'freesound.org/s/(\d+)/',credits)
full=(R/'assets/CREDITS.md').read_text(encoding='utf8',errors='replace')
for k in ids:assert f'freesound.org/s/{k}/' in full
stats=dict(waves=len(bank),distinct_steps=len(steps),latest_onset_ms=max(onsets)/48,recordings=len(ids),sources=len(sources),events=sum(bool(a[-1]) for a in sources))
for n in ['walk','inside']:
 f=C/(n+'.wav');info=sf.info(f);assert info.channels==2
 peak=max(np.max(abs(x)) for x in sf.blocks(f,blocksize=96000))
 assert peak<1
 stats[n]=dict(seconds=info.duration,peak_dbfs=float(20*np.log10(peak)))
(C/'audit.json').write_text(json.dumps(stats,indent=2))
print(stats)
