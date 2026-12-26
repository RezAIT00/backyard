"""Strip incidental voices from location recordings without touching other clips."""
from pathlib import Path
import numpy as np,soundfile as sf
from scipy import signal as sig
W=Path(__file__).resolve().parent
def isolate(k,n,start,end,hp,lo,d,grain=False):
 raw,sr=sf.read(W.parents[2]/'assets/SOUND'/f'{k}.mp3',always_2d=True)
 s=48000;x=sig.resample_poly(raw.mean(1),s,sr)[round(start*s):round(end*s)]
 x=sig.sosfilt(sig.butter(4,[hp,lo],fs=s,btype='band',output='sos'),x)
 if grain:
  rng=np.random.default_rng(122);y=np.zeros(s*3);w=np.hanning(3840)
  for i in range(0,len(y)-3840,1920):
   j=rng.integers(0,len(x)-3840);y[i:i+3840]+=w*x[j:j+3840]
  x=y
 ramp=min(len(x)//4,7500);a=np.linspace(0,1,ramp)**2;x[:ramp]*=a;x[-ramp:]*=a[::-1]
 x*=10**(d/20)/np.sqrt(sig.fftconvolve(x*x,np.ones(3840)/3840,'same').max())
 sf.write(W/'wav'/n,.49*np.tanh(x/.49),s)
isolate(153290,'Indoor/E_steam.wav',1,3.4,3900,12700,-25,True)
isolate(153196,'Outdoor/E_takeoff.wav',0,1,965,10200,-25,True)
isolate(61503,'Outdoor/E_kids.wav',.1,2.72,510,3450,-25)

