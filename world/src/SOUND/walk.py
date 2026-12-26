"""Offline 24 kHz stereo route audit, direct sound. Unreal geometry, reverb and mixer excluded."""
from pathlib import Path
import json,sys,math
import numpy as np,soundfile as sf
from scipy import signal
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt
W=Path(__file__).resolve().parent; C=W.parents[2]/'checks/SOUND'
sys.path.insert(0,str(W.parents[1]))
import plan as p
S=24000; rng=np.random.default_rng(87);u=rng.uniform
bank={f.stem:signal.resample_poly(sf.read(f,dtype='float32')[0],1,2) for f in (W/'wav').glob('*/*.wav')}
points=np.array(p.LOOP)
dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(points,axis=0),axis=1))]
T=dist[-1]/1.45; t=np.arange(0,T+.1,.1)
x,y=[np.interp(t*1.45,dist,q) for q in points.T]
theta=np.unwrap(np.arctan2(np.gradient(y),np.gradient(x)))
theta=signal.savgol_filter(theta,15,2)
z=np.interp(t,t[::8],p.z(x[::8],y[::8]))+1.68
out=np.zeros((int(T*S),2),'f4')
steps=[];events=[];outliers=[];src=json.loads((W/'sources.json').read_text())
for name,X,Y,Z,r,v,pitch,gap in src:
 dx=X-x;dy=Y-y;d=np.sqrt(dx*dx+dy*dy+(z-Z)**2)
 if d.min()>=r:continue
 amp=v*np.clip((1-d/r)/.86,0,1)
 pan=np.clip((dx*np.sin(theta)-dy*np.cos(theta))/np.maximum(d,2),-.93,.93)
 raw=bank[name]; samples=np.arange(len(raw)); phase=u(0,.55*gap) if gap else 0
 while phase<T:
  end=min(T,phase+len(raw)/S/pitch) if gap else T
  a=int(phase*S); b=int(end*S)
  for j in range(a,b,4*S):
   k=min(b,j+4*S)
   if not np.any(amp[max(0,int(j*10/S)-1):int(k*10/S)+2]):continue
   idx=np.arange(j,k)
   q=np.interp((idx-a)*pitch%len(raw),samples,raw)
   g=np.interp(idx,t*S,amp);h=np.interp(idx,t*S,pan)
   jump=np.abs(np.diff(q*g))
   if jump.max()>.115:outliers.append([name,float((j+jump.argmax())/S),float(jump.max())])
   out[j:k,0]+=q*g*np.sqrt(.5-.5*h)
   out[j:k,1]+=q*g*np.sqrt(.5+.5*h)
  if not gap:break
  if amp[int(phase*10)]>.1:events.append((round(phase,1),name))
  phase+=gap*u(.55,1.45)
def db(q):return 20*np.log10(np.maximum(q,1e-7))
def rms(q):return np.sqrt((q**2).mean())
def levels():
 m=out[:int(T)*S].reshape(-1,S,2)
 return db(np.sqrt(np.mean(m*m,axis=(1,2))))
places=levels()
pathdist,along=p.dist(p.PATH,x,y);step=0;last=[0,0];at=.28
while at<T:
 i=int(at*10);mat='concrete'
 if pathdist[i]<1.65:
  mat='gravel' if along[i]<80 or along[i]>p.length(p.PATH)-40 else 'dirt'
  for j,b in enumerate(p.BRIDGES):
   if abs(along[i]-b['s'])<b['span']/2:mat=['stone','planks'][j]
 elif abs(x[i]+90)<4 and y[i]>44:mat='asphalt'
 foot=step%2; n=rng.choice([j for j in range(1+foot,9,2) if j!=last[foot]]);last[foot]=n
 raw=bank[f'S_step_{mat}_walk_{n:02}'];a=int(at*S);b=min(len(out),a+len(raw))
 out[a:b]+=raw[:b-a,None]*np.array([.77,.64])[::1-2*foot]*u(.80,1.14)
 steps.append([round(at,4),mat,int(n)])
 at+=u(.46,.54);step+=1
out[:1200]*=np.linspace(0,1,1200)[:,None];out[-2400:]*=np.linspace(1,0,2400)[:,None]
mix=levels()
print('time, steps, events, peak, RMS',T,step,len(events),db(abs(out).max()),db(rms(out)),flush=True)
print('places, total p0/10/50/90/100',np.percentile(places,[0,10,50,90,100]),np.percentile(mix,[0,10,50,90,100]),flush=True)
print('loudest',mix.argmax(),places.argmax(),'quietest',places.argmin())
(C/'outliers.json').write_text(json.dumps(outliers))
assert abs(out).max()<.998
sf.write(C/'walk.wav',out,S)
(C/'steps.json').write_text(json.dumps(steps))
(C/'events.json').write_text(json.dumps(events))
np.savetxt(C/'levels.csv',np.c_[np.arange(len(mix)),places,mix],delimiter=',',fmt='%.3f',header='second,ambience_rms_dbfs,total_rms_dbfs')
for label,start,stop in [('walk',0,int(T)),('street',0,155),('town',365,595),('creek',620,1030)]:
 fig,(a,b)=plt.subplots(2,1,figsize=(14,5),height_ratios=[1,2],sharex=True,layout='constrained')
 a.plot(places,color='#318773',label='Places');a.plot(mix,color='#212e43',label='With footsteps',lw=.82);a.set_xlim(start,stop);a.set_ylim(-58,-8);a.legend(ncol=2);a.set_ylabel('1 s RMS (dBFS)')
 mono=out[start*S:stop*S].mean(1)
 f,tt,m=signal.spectrogram(mono,S,nperseg=1024,noverlap=0,nfft=1024)
 b.imshow(10*np.log10(m[:430]+1e-14),extent=(start,stop,0,10),origin='lower',aspect='auto',cmap='magma',vmin=-98,vmax=-51)
 b.set_ylabel('Frequency (kHz)');b.set_xlabel('Time (s)');a.set_title('Backyard  /  '+label+'     •     1.45 m/s     •     direct sound simulation')
 fig.savefig(C/(label+'.png'),dpi=105);plt.close(fig)

