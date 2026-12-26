"""Second pass. Executed by make.py with the bank's shared DSP and credit tracking."""
# Grain the CC0 conference dining-room crowd at 90 ms, too short for dialogue.
def walla(k,d):
 src=filt(read(k),150,6900)
 y=np.zeros(round(d*s)); hop=2160
 w=np.sin(np.linspace(0,np.pi,hop*2))
 for i in range(0,len(y)-2*hop,hop):
  j=rng.integers(0,len(src)-2*hop)
  y[i:i+2*hop]+=src[j:j+2*hop]*w
 return y
bed('cafe',walla(174229,32),-21,True)
bed('porch',walla(174229,23),-24)
bed('sparrows',weave(427369,27,1250,11500),-27)
bed('van',weave(125169,24,58,4900),-19)
bed('grasswind',weave(424740,27,145,8300),-34)
bed('treetop',weave(336652,29,340,10800),-24)
bed('seep',weave(405138,26,120,10500),-26)
bed('eddies',weave(83157,21,85,8000),-21)
bed('field',weave(194244,24,300,11500),-31)
bed('bush',weave(182503,27,440,10800),-26)
bed('corner',weave(232686,23,55,5600),-23)
# name, CC0 recording, start, end, highpass, lowpass, strongest 80 ms dBFS
for name,k,a,b,lo,hi,db in [
 ('crow',361470,0,.4,260,10200,-16),('flock',56234,.1,4.6,250,9300,-21),
 ('wren',213341,2,6.9,1250,11000,-22),('chirps',182502,.2,4.4,1000,12100,-21),
 ('finetail',182507,.1,3.7,900,11000,-23),('call',233255,0,.3,900,10500,-22),
 ('bough',417743,4,11,700,11200,-24),('hedge',427893,1,7,1200,10900,-21),
 ('sparrow',341899,.3,6,900,11600,-20),('insects',202749,.4,9,1200,11500,-27),
 ('cricket',208836,4,9,1000,9800,-27),('fly',117145,0,3.5,110,8200,-26),
 ('hopper',397679,2,8,600,12500,-24),('buzz',328398,1,5,90,7000,-29),
 ('mowstart',84764,0,11.8,80,2900,-21),('ball',381410,1,6,95,4200,-22),
 ('kids',61503,.3,3.9,450,3300,-27),('chimes',399538,1,8,260,10800,-26),
 ('hammer',347841,1,5.1,160,5800,-24),('bin',254982,.1,2.3,100,4500,-23),
 ('pass',128124,0,13.2,55,7400,-15),('bicycle',276001,0,10.1,125,9500,-22),
 ('cyclebell',405627,0,4.1,550,10200,-24),('cardoor',208695,0,.6,60,8300,-20),
 ('awning',280205,1.2,5.2,90,8900,-21),('canvas',244978,0,.4,110,8300,-23),
 ('shoes',138093,.9,6.9,115,4600,-24),('boots',273109,4,8.9,75,6500,-22),
 ('wing',153277,0,1.2,160,9400,-22),('takeoff',153196,0,1,100,9000,-22),
 ('dishes',127200,.05,4.1,125,11600,-22),('plates',193060,.1,2.8,185,11700,-23),
 ('cutlery',275582,0,2.1,340,11500,-23),('grind',56563,.1,5.3,115,6200,-25),
 ('till',387992,.1,4.9,150,8500,-25),('pour',213737,2,6.5,140,9400,-24),
 ('wrench',399011,0,.6,170,10400,-23),('gust',146932,0,7.6,80,9500,-17),
 ('breeze',337692,0,8.9,120,10800,-24),('drips',108456,2,6,450,11000,-25),
 ('splash',386440,1,4,150,9900,-22),('brook',222752,0,5.3,125,9000,-21),
 ('geese',389302,2,7,180,7500,-21),('landing',430040,.5,6.3,120,9400,-22),
 ('pond',179337,.2,5.4,210,8900,-24),('twig',354103,0,2.9,175,9600,-25)]:
 x=filt(clip(k,a,b),lo,hi)
 fade=min(.16,len(x)/s*.08) if b-a>1.5 else .003
 if name in ('pass','gust','breeze','insects','cricket','bough','hopper','mowstart','kids'):fade=(b-a)*.29
 event(name,edge(x,fade,fade),db,name in ('till','grind','wrench','pour','cutlery'))
# Rotating impact sprinkler. Gate recorded spray with a spring return.
spray=weave(347557,12,1500,13600);t=time(12)
pulse=np.mod(t,.37)
event('spray',edge((.21+.79*np.exp(-pulse*11))*(.5*spray+.5*air(12,1400,10200))+.035*weave(328879,12,400,6400),.8,1.8),-22)
# AM tuning, no speech or music.
t=time(3.8)
radio=air(3.8,580,3600)*np.interp(t,[0,.65,.98,1.74,2,3.8],[.1,1,.14,.32,.91,.03])
radio+=np.sin(2*np.pi*np.cumsum(420+1030*(t-.9)**2)/s)*np.exp(-((t-.83)/.27)**2)*.33
event('radio',radio,-29,True)

