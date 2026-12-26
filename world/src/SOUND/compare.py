"""Compare identical 30 s windows and band power densities with the reference and runtime."""
from pathlib import Path
import numpy as np,soundfile as sf,sys,json
from scipy.signal import welch
C=Path(__file__).resolve().parents[3]/'checks/SOUND'
def db(x):return 10*np.log10(x+1e-15)
def measure(x,s):
 f,p=welch(x,s,nperseg=s//2)
 b=[db(p[(f>q/2**.5)&(f<q*2**.5)].mean()) for q in (125,500,1250,2500,5000)]
 r=db(np.mean(x*x));return np.round(np.array([r,*b,b[-1]-b[1]],float),1).tolist()
def compare(path):
 x,s=sf.read(path,dtype='float32',always_2d=True)
 m=x.mean(1);q={'peak':round(float(20*np.log10(abs(x).max()+1e-9)),2)}
 if path.stem=='reference':
  q['garden']=measure(m[16*s:54*s],s)
 else:
  for n,i,j in [('street',60,120),('mill',260,300),('town',420,480),('creek',740,820),('pond',945,990),('return',1090,1150)]:
   if j*s<=len(m):q[n]=measure(m[i*s:j*s],s)
 w=s*30;r=[db((m[i:i+w]**2).mean()) for i in range(0,len(m)-w+1,w)]
 q['RMS']=round(float(db((m*m).mean())),2)
 if r:q['range30']=np.round(np.array([min(r),max(r),max(r)-min(r)],float),2).tolist()
 r=db(np.mean(m[:len(m)//s*s].reshape(-1,s)**2,axis=1))
 q['range1']=np.round(np.array([r.min(),r.max(),r.max()-r.min()],float),2).tolist()
 return q
def report():
 summary={}
 print('RMS dBFS, mean PSD dB/Hz at 125,500,1250,2500,5000 Hz; 5k-500 contrast')
 for name in ('reference','before','walk','game'):
  f=C/(name+'.wav')
  if not f.exists():continue
  summary[name]=compare(f);print(name,summary[name])
 (C/'comparison.json').write_text(json.dumps(summary,indent=1))
if __name__=='__main__':report()
