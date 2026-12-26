from pathlib import Path
import numpy as np,soundfile as sf
from scipy.signal import resample_poly,correlate
W=Path(__file__).resolve().parent
raw,s=sf.read(W.parents[2]/'checks/SOUND/before.wav')
for at in [973.57,989.60,992.57,995.65,1032.54,1034.45]:
 offset=int((at-.12)*s);a=raw[offset:offset+int(.27*s)].mean(1)
 i=abs(np.diff(a)).argmax(); j=offset+i
 print(j/s,a[i],a[i+1])
 vals=[]
 for f in (W/'wav').glob('*/*.wav'):
  b=resample_poly(sf.read(f)[0],1,2)
  if 'step' not in f.name:continue
  x=raw[j-240:j+480].mean(1);v=correlate(b,x,'valid');w=np.cumsum(np.r_[0,b**2]);den=np.sqrt((w[len(x):]-w[:-len(x)])*sum(x*x))
  vals.append((round(float(max(v/(den+1e-9))),3),f.stem))
 print(sorted(vals,reverse=True)[:2])
