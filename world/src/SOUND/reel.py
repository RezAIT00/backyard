"""Short offline listening reel covering locations that the street route does not enter."""
from pathlib import Path
import numpy as np,soundfile as sf,json
from scipy import signal
W=Path(__file__).resolve().parent;C=W.parents[2]/'checks/SOUND';s=48000
bank={a.stem:sf.read(a)[0] for a in (W/'wav').glob('*/*.wav') if not a.stem.startswith('L_seq')}
t=np.arange(30*s)/s;mix=np.zeros((len(t),2))
def put(n,start,v=1,pan=0,offset=0,duration=30,lp=None):
 x=bank[n];a=round(s*start);l=min(round(s*duration),len(t)-a)
 if n.startswith('L_'):x=x[(np.arange(l)+round(s*offset))%len(x)]
 else:x=x[:l];l=len(x)
 if lp:x=signal.sosfilt(signal.butter(2,lp,fs=s,output='sos'),x)
 if isinstance(v,np.ndarray):v=v[a:a+l]
 mix[a:a+l]+=np.outer(v*x,np.sqrt([.5-.5*pan,.5+.5*pan]))
def env(*pairs):return np.interp(t,*np.array(pairs).T)
room=env((0,0),(.4,1),(5,1),(7,0))
put('L_room',0,room,.12);put('L_fridge',0,room*.57,.56);put('L_tick',0,room*.78,-.54)
for i,f in enumerate(['rug','rug','wood','wood','wood','wood']):put('S_step_'+f+'_walk_0'+str(i+1),1.05+.49*i,.85,(-1)**i*.16)
put('S_door_wood_handle_01',4,.8,-.14);put('S_door_wood_open_01',4.24,.91,.22)
put('S_door_wood_stop_01',5.21,.81,.39)
outside=env((0,0),(.4,.08),(4,.08),(5.25,.68),(6,1),(12,1),(12.5,0))
put('L_garden',0,outside,-.34,17)
put('L_leaves',0,outside*.72,.55)
put('E_titmouse',2,.1,.38,lp=1650);put('E_robin',5.03,.82,-.54)
for i in range(6):put('S_step_grass_walk_0'+str(i+1),5.8+.53*i,.9,(-1)**i*.18)
put('E_bee',8,.56,.53)
for i,(bed,obj) in enumerate([('cafe','cup'),('room','paper'),('vent','tools'),('cooler','paper')]):
 a=12.5+i*4.3;b=a+4.3
 g=env((a,0),(a+.3,1),(b-.32,1),(b,0))
 put('L_'+bed,a,g,-.25,i*3,4.3)
 put('E_'+obj,a+1.54,.84,.4)
 if i==0:
  put('S_door_shop_open_01',a+.15,.7,-.1);put('E_steam',a+.3,g*.59,.38)
mix[-4800:]*=np.linspace(1,0,4800)[:,None]
print('reel peak dBFS',20*np.log10(np.max(abs(mix))))
sf.write(C/'inside.wav',mix,s)
