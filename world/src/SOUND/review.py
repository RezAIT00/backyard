import numpy as np,soundfile as sf,sys
from find import A
def peak(x):return max(abs(x).max(),.00001)
out=[]
for k in sys.argv[1:]:
 x,s=sf.read(A/(k+'.mp3'),always_2d=True);x=x.mean(1)
 v=np.array([peak(q) for q in np.array_split(x,round(len(x)/s*10))])
 print(k,''.join(' .-+*#@'[int(q)] for q in np.clip(6+np.log2(v/v.max()),0,6)))
 out.extend(np.interp(np.arange(0,len(x),s/16000),np.arange(len(x)),x)/peak(x)*.7)
sf.write('checks/SOUND/listen.wav',out,16000)
