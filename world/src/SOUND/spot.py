from pathlib import Path
import soundfile as sf,numpy as np
from scipy.signal import resample_poly
W=Path(__file__).resolve().parent
files=sorted((W/'wav').glob('*/E_*.wav'))
for i in range(0,len(files),6):
 parts=[]
 for f in files[i:i+6]:
  x=sf.read(f)[0];y=np.pad(x,(0,max(0,48000-len(x))))
  start=int(np.clip(np.argmax(abs(x))-18000,0,len(y)-48000))
  parts.append(np.clip(resample_poly(y[start:start+48000],1,3),-1,1))
 sf.write(W.parents[2]/f'checks/SOUND/listen{i}.wav',np.concatenate(parts),16000)
 print(i,' '.join(f.stem[2:] for f in files[i:i+6]))
