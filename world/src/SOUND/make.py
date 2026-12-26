"""Build mono PCM bank from CC0 Freesound previews and procedural Foley."""
from pathlib import Path
import sys,json,functools
import numpy as np, soundfile as sf
from scipy import signal as sig
from find import A,D
R=A.parents[1]; W=R/'world/src/SOUND'; OUT=W/'wav'
sys.path.insert(0,str(R/'source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core'))
import wind
s=48000; rng=np.random.default_rng(775); u=rng.uniform
used=set()
def time(d):return np.arange(round(s*d))/s
def gain(db):return 10**(db/20)
def filt(x,l=45,h=15500):return sig.sosfilt(sig.butter(2,[l,h],fs=s,btype='band',output='sos'),x)
def rate(x,r):return np.interp(np.arange(0,len(x)-1,r),np.arange(len(x)),x)
def edge(x,a=.004,b=.04):
 x=x.copy()
 for y,d in ((x,a),(x[::-1],b)):
  n=min(len(y),int(s*d)); y[:n]*=np.sin(np.linspace(0,np.pi/2,n))**2
 return x
def norm(x,d=0,steady=False):
 p=np.sqrt(np.mean(x*x)) if steady else np.sqrt(np.max(sig.fftconvolve(x*x,np.ones(min(len(x),3840))/3840,'same')))
 return x*gain(d)/max(1e-8,p)
@functools.lru_cache(None)
def read(k):
 used.add(str(k)); x,sr=sf.read(A/f'{k}.mp3',always_2d=True)
 return filt(sig.resample_poly(x.mean(1),s,sr))
def clip(k,a=0,b=60,r=1):return norm(edge(rate(read(k)[int(s*a):int(s*b)],r)))
def mix(*parts):
 y=np.zeros(max(round(t*s)+len(x) for t,x in parts))
 for t,x in parts:n=round(t*s); y[n:n+len(x)]+=x
 return y
def write(name,x,d,loop=False):
 f=OUT/(name+'.wav'); f.parent.mkdir(parents=True,exist_ok=True)
 if loop:
  n=min(len(x)//4,s*2); a=np.linspace(0,np.pi/2,n)
  x=np.r_[x[n:-n],x[-n:]*np.cos(a)+x[:n]*np.sin(a)]
 else:x=edge(x,.0007,.026)
 # Match close contact levels independently of the ambience. Catch isolated high-crest grains
 # before raising gain, so a hot micro-impact cannot dominate an otherwise quiet footstep.
 if name.startswith('Steps/'):
  d+=5.7
  from scipy.ndimage import maximum_filter1d
  pk=maximum_filter1d(abs(x),size=480)
  x*=np.minimum(1,3.1/np.maximum(pk,1e-8))
 elif name.startswith('Doors/'):d+=5
 elif name.startswith(('Things/','Body/')):d+=4
 elif name.startswith('Outdoor/'):
  d+=dict(pool=7,riffle=9,rapids=11,traffic=-4,branches=9,leaves=10,garden=11,wires=10,
          jay=11,titmouse=13,robin=14,robin2=13,bee=7,dog=11,car=12,mower=13,clock=14,pigeons=11,
          frog=12,duck=13,drum=13,creak=9,halyard=10).get(name.split('_',1)[1],0)
 elif name.startswith('Indoor/') and name.split('_',1)[1] in ('fridge','cooler','room','vent','tick','steam','paper','cup','tools'):d+=8
 if name.startswith(('Outdoor/','Indoor/')):
  from scipy.ndimage import maximum_filter1d, uniform_filter1d
  # Look ahead in the source, not at the final mix. Limit 1 ms outliers relative
  # to their local 180 ms neighbourhood while preserving the slower envelopes.
  mode='wrap' if loop else 'nearest'
  mag=np.abs(x)
  local=np.sqrt(np.maximum(0,uniform_filter1d(x*x,8640,mode=mode)))
  spike=maximum_filter1d(mag,384,mode=mode)
  correction=np.minimum(1,(5.4*local+.00001)/(spike+.00001))
  x=x*uniform_filter1d(correction,288,mode=mode)
  if name.startswith('Outdoor/'):
   d+=4.8 if loop else 3.6
   if name.endswith(('_crow','_clock','_gust','_spray','_pass','_garden')):d-=2.2
   if name.endswith(('_wires','_grasswind')):d-=4.5
  elif name.endswith(('_cafe','_cup','_paper','_steam','_tools')):d+=2
 x=norm(x,d,loop)
 assert np.isfinite(x).all() and max(abs(x.min()),abs(x.max()))>.0001,name
 sf.write(f,.49*np.tanh(x/.49),s,subtype='PCM_16')
def air(d,l,h,a=.1,b=.2):
 t=time(d);return norm(edge(filt(rng.normal(size=len(t)),l,h),a,b))
def ring(f,tau):
 t=time(tau*6);return norm(np.sin(2*np.pi*f*t)*np.exp(-t/tau))
@functools.lru_cache(None)
def strikes(k):
 x=read(k); a=x[:len(x)//96*96].reshape(-1,96)
 e=np.sqrt((a*a).mean(1)); e=np.convolve(e,np.ones(5)/5,'same')
 pk=sig.find_peaks(e,distance=120 if k in (273113,278925,273406,249930) else 180,prominence=np.max(e)*.055)[0]
 out=[]
 for p in sorted(pk,key=lambda p:-e[p]):
  start=p
  while start>max(0,p-47) and e[start]>.13*e[p]:start-=1
  y=x[start*96:start*96+18240]
  if k in (273113,278925,273406) and p<1150:continue
  if len(y)>5700:out.append(norm(edge(y,.001,.115)))
 if not out:out=[clip(k)]
 return out[:12]
def strike(k,i,r=1):
 q=strikes(k);return rate(q[i%len(q)],r)
# main tread, contact layer, sole resonance, level, lowpass
spec=dict(wood=(405114,119132,126,-26,8500),rug=(271925,234855,88,-32,3200),
 tile=(138058,371015,165,-27,11000),concrete=(273113,138058,105,-27,7900),
 asphalt=(371015,353799,89,-28,5200),grass=(48248,335176,74,-30,7500),
 gravel=(398778,267499,103,-28,8600),dirt=(278925,353799,81,-29,5900),
 stone=(138058,422756,137,-26,9900),leaves=(179339,259697,78,-29,9900),
 metal=(422687,371015,209,-27,11000),planks=(119132,407450,96,-26,7100),
 water=(249930,249911,74,-27,11600))
for mat,(k,j,f,d,h) in spec.items():
 for run in (0,1):
  for i in range(8):
   r=(1+.125*run)*u(.94,1.03)*(1+.031*(i%2))
   k0={'wood':273406,'gravel':401346,'asphalt':273113}.get(mat,k) if run else k
   # The third soil strike had an isolated ~3 ms crack, also reachable by the run deck.
   ix=i+run*3
   if k0==278925 and ix==2:ix=11
   main=strike(k0,ix,r)
   if k0 in (273113,278925,273406,249930):main=edge(main[:int(s*.245)],.001,.095)
   scuff=strike(j,7-i+run,r*u(.89,1.14))
   t=time(.19); heel=norm(np.sin(2*np.pi*f*u(.94,1.06)*t*(1-.8*t))*np.exp(-t*36))
   y=mix((0,main),(.002,heel*(.34+.18*run)),(u(.032,.074),scuff*(.28 if mat!='asphalt' else .54)),(0,air(.083,85,550,.002,.077)*.35))
   if mat in ('metal','planks'):y=mix((0,y),(.005,ring(f*1.43,.086)*.22),(.018,ring(f*3.72,.064)*.13))
   write(f"Steps/S_step_{mat}_{('walk','run')[run]}_{i+1:02}",filt(y,48,h),d+run*1.6+u(-1,1))
for i in range(4):
 cloth=air(u(.21,.36),520,u(2700,4500),.076,.16)
 write(f'Body/S_cloth_walk_{i+1:02}',cloth,-37)
 write(f'Body/S_breath_run_{i+1:02}',mix((0,air(.55,510,1670,.22,.32)),(.61,air(.81,260,1130,.24,.52)*.88),(.58,clip(427365,1.15,1.96,u(.94,1.12))*.38)),-38)
click=strike(249931,0); thunk=strike(119132,1)
for name,x,d in [('lamp_on',click,-30),('lamp_off',strike(249931,1,.85),-30),('pickup',mix((0,cloth),(.044,.72*click)),-35),('putdown',mix((0,thunk),(.025,.4*click)),-31),('sit',mix((0,cloth),(.14,clip(396429,0,1.2,.88)),(.24,.68*thunk)),-29),('standup',mix((0,clip(396429,.4,1.68)),(.26,cloth)),-32)]:
 write('Things/S_'+name+'_01',x,d)
for n,r in zip(['move','ok','back'],[1.23,1,.82]):write('UI/S_ui_'+n,rate(click[:3400],r),-39)
bell=mix(*[(t,ring(f,.31)*v) for t,f,v in [(0,1798,1),(.009,2850,.54),(.11,1820,.69),(.131,3541,.37)]])
bell=clip(394625,.04,2.36,.82)
write('Doors/S_bell_01',bell,-31)
for i,kind in enumerate('wood glass shop screen gate metal cupboard drawer'.split()):
 r=[.9,1.04,1.13,1.2,.79,.83,1.32,1.17][i]
 handle=strike(345312,i,r)
 swing=mix((0,air(.86,80,570,.32,.44)*.58),(.08,filt(clip(368094,.33,1.34,r*.94),120,4200)*.63),(.015,air(.18,720,3500,.035,.14)*.39))
 if kind=='gate':swing=mix((0,swing),(.03,clip(95264,8.64,9.85,1.3)))
 if kind=='shop':swing=mix((0,swing),(.15,bell*1.52))
 close=mix((0,clip(426585,.59,1.84,r)),(.12,handle*.6))
 for n,x,d in [('open',swing,-30),('handle',handle,-26),('close',close,-24),('stop',rate(thunk,r),-32),('locked',mix((0,handle),(.155,.6*click)),-28)]:
  write(f'Doors/S_door_{kind}_{n}_01',x,d)
print('steps and interactions done',flush=True)



def weave(k,d,l,h):
 # Nonperiodic overlap-add of short, decorrelated grains. Sum squared windows = 1.
 src=filt(read(k),l,h); hop=int(min(s*1.49,len(src)/3))
 w=np.sin(np.linspace(0,np.pi,2*hop)); y=np.zeros(round(s*d)+4*hop)
 for i in range(0,len(y)-2*hop,hop):
  j=rng.integers(0,len(src)-2*hop)
  y[i:i+2*hop]+=norm(src[j:j+2*hop],0,True)*w*u(.77,1.21)
 return y[hop:hop+round(s*d)]
def bed(n,x,d,inside=False):write(('Indoor/' if inside else 'Outdoor/')+'L_'+n,x,d,True)
def event(n,x,d,inside=False):write(('Indoor/' if inside else 'Outdoor/')+'E_'+n,x,d)
for n,k,d,l,h,db in [('pool',119501,24,90,4300,-34),('riffle',179364,29,105,6700,-29),('rapids',275468,31,125,6000,-30),('traffic',154858,42,65,920,-36),('branches',347557,37,145,8900,-36),('leaves',347557,33,450,11100,-39)]:
 bed(n,weave(k,d,l,h),db)
t=time(64);gust=wind.at(t[::240],-3,8)
# High leaves ride over a softer broadband wind. Keep the lower air moving through lulls.
foliage=weave(347557,64,220,10900)
airflow=filt(np.random.default_rng(501).normal(size=len(t)),105,740)
garden=norm(foliage,0,True)*.68+norm(airflow,0,True)*.84
bed('garden',garden*np.interp(t,t[::240],(.15+gust)**1.46),-34)
def hum(d,f):
 t=time(d)
 return sum(np.sin(2*np.pi*(t*f*q+.09*np.sin(2*np.pi*t*.32)))*v for q,v in [(1,.55),(2,1),(3,.23),(4,.1)])
bed('wires',hum(19,60)+air(19,165,660)*.52,-46)
bed('room',air(31,55,450)+.24*air(31,350,1650),-43,True)
bed('fridge',weave(200979,26,50,1900)+hum(26,60)*.38,-38,True)
bed('cooler',weave(200979,24,90,2400)+air(24,230,830),-36,True)
bed('vent',air(22,90,1100)+hum(22,90)*.18,-39,True)
tick=read(321084); bed('tick',np.tile(tick[int(.48*s):int(2.48*s)],4)[:int(8*s)],-50,True)
for n,k,a,b,l,h,d in [
 ('jay',57906,.06,.94,700,7800,-32),('titmouse',271150,0,1.3,1100,9300,-33),
 ('robin',434024,4.95,7.18,800,9500,-32),('robin2',434024,10.1,13.97,850,8700,-35),
 ('bee',170760,.22,3.7,135,4700,-39),('dog',393828,.1,2.55,125,2400,-33),
 ('car',268865,0,3.5,65,2750,-31),('mower',156223,0,18,66,1400,-35),
 ('clock',76405,0,4.5,90,3900,-28),('pigeons',138029,.17,3.94,160,6900,-32),
 ('frog',391520,0,4.4,210,5300,-33),('duck',418509,0,.85,180,5900,-31),
 ('drum',389304,.65,2.98,190,7600,-29),('creak',95264,7.12,10.33,95,4200,-31),
 ('steam',153290,.05,4.1,210,4800,-34)]:
 x=filt(clip(k,a,b),l,h)
 if n in ('bee','car','mower'):x=edge(x,(b-a)*.38,(b-a)*.42)
 event(n,x,d,n=='steam')
event('halyard',mix(*[(t,ring(630,.045)*.42+air(.27,340,4700,.001,.265)) for t in (0,.18,.91)]),-34)
event('paper',clip(426815,.22,1.24,.9),-35,True)
event('cup',clip(275585,.2,1.39),-36,True)
event('tools',mix((0,ring(1537,.138)),(.13,ring(1081,.125)),(.15,click)),-33,True)
exec(compile((W/'details.py').read_text(encoding='utf-8-sig'),str(W/'details.py'),'exec'))
credits=['## SOUND','CC0 1.0 Freesound recordings, edited, filtered, layered and resampled. Metadata via FSD50K (Fonseca et al., https://zenodo.org/records/4060432).']
for k in sorted(used):credits.append(f"- {D[k]['title']} by {D[k]['uploader']} https://freesound.org/s/{k}/ ({D[k]['license']})")
(A/'CREDITS.md').write_text('\n'.join(credits)+'\n',encoding='utf8')
print(len(used),'CC0 recordings')
import isolate  # final removal of incidental words
