from pathlib import Path
import sys,json,math,numpy as np
W=Path(__file__).resolve().parent
sys.path.insert(0,str(W.parents[1]))
import plan as p
rng=np.random.default_rng(651);u=rng.uniform
sources=[];zones=[]
# center, dimensions, yaw in film coordinates, exterior LPF, interior LPF, priority
volumes=[['home',.9,-4.7,1.75,13,9.36,4,0,4900,1800,5],
 ['hall',1.175,-7.51,1.6,3.85,3.46,3.6,0,2850,3800,6],
 ['study',-2.235,-7.51,1.6,2.73,3.46,3.6,0,2200,2400,7],
 ['street',150,-279,1,360,26,16,6.34,13400,14500,2],
 ['woods',-214,-68,0,154,399,22,0,11100,12500,1],
 ['north',-156,106,0,124,64,22,0,11600,13100,1.1]]
def add(n,x,y,h,r,v=1,g=0,z=None):
 sources.append([('E_' if g else 'L_')+n,x,y,z if z!=None else h,r,v,1 if n in ['tick','garden'] else round(u(.934,1.059),4),g,z is None])
def zone(n,x,y,w,d,z,e,wet,vol=1,doors=[]):
 zones.append(dict(id=n,box=[[x-w/2,y-d/2,z],[x+w/2,y+d/2,z+(4.6 if doors else 20)]],reverb='/Game/SOUND/Mix/RE_'+e,wet=wet,outdoor=vol,doors=doors))
home=['HOUSE_back','HOUSE_front']
zone('home',.9,-4.7,13,9.38,-.38,'livingroom',.32,.20,home)
zone('hall',1.175,-7.51,3.85,3.46,-.38,'hall',.18,.13,home)
zone('study',-2.235,-7.51,2.73,3.46,-.38,'hall',.15,.09,['HOUSE_study'])
for n,x,y,z,r,v in [('room',0,-4,2,13,1),('fridge',4,-3,1,9,1),('tick',-3,-2,1.9,8,1),('garden',-3,8,4,25,1),('leaves',6,13,3,20,.82)]:
 add(n,x,y,0,r,v,z=z)
for n,x,y,h,r,v,g in [('titmouse',-5,6,4,32,1,12),('robin',5,14,3,39,1,15),('bee',-2,6,1,6,.92,20),('bee',6,10,1,5,.93,13),('jay',-11,16,6,42,.76,34),('mower',31,9,1,67,.8,74),('dog',-24,-8,1,53,.94,39)]:add(n,x,y,h,r,v,g)
exec(compile((W/'streets.py').read_text(encoding='utf-8-sig'),str(W/'streets.py'),'exec'))
add('clock',145,-238,13,134,1.55,74)
add('halyard',151,-248,6,52,1,13)
add('pigeons',136,-267,1,39,1,21)
shells=json.loads((W.parent/'TOWN/shells.json').read_text(encoding='utf-8-sig'))
for n in p.SHOPS:
 sh=shells[n];m=np.array(sh['matrix_uvw_to_film']);w=sh['width']
 def pt(a,b):return (m@np.array([a,b,0,1]))[:2]
 depth=11.5 if n in ('cafe','bookshop') else 14.5
 # Slice angled rooms into overlapping world-axis boxes.
 volumes.append([n,*pt(w/2,(1.36+depth)/2),sh['floor_z']+1.9,w-.5,depth-1.36,4.35,sh['rot_z_deg'],5400,2400,5])
 for v in np.linspace(1.36,depth-1.36,10):
  x,y=pt(w/2,v+.68)
  zone(n,x,y,w-.54,1.52,sh['floor_z']-.32,'shop',.34,.24,['TOWN_'+n])
 add(dict(cafe='cafe',hardware='vent',bookshop='room',grocer='cooler')[n],*pt(w/2,6),2,13,1.12)
 add(dict(cafe='steam',hardware='tools',bookshop='paper',grocer='paper')[n],*pt(w/2+2,7),1.5,12,.91,17)
 if n=='cafe':add('cup',*pt(w/2-2,4),1.1,15,1,12)
 if n=='cafe':add('cafe',*pt(w/2,.6),1.6,14,.43)
 for j,detail in enumerate(dict(cafe=['cutlery','pour','grind'],hardware=['radio','wrench'],grocer=['till'],bookshop=[])[n]):
  add(detail,*pt(w/2-2+j,4+j),1.3,15,1,14+5*j)
for s in np.arange(4,p.length(p.CREEK),18):
 x,y,_=p.at(p.CREEK,s);pool=min(abs(s-q) for q in p.POOLS)<11
 add('pool' if pool else ['riffle','seep','eddies','riffle'][int(s//18)%4],x,y,0,30,.68 if pool else .76,z=float(p.WATER(x,y))+.37)
for s,drop in p.FALLS:
 x,y,_=p.at(p.CREEK,s);add('rapids',x,y,0,34,.39+1.07*drop,z=float(p.WATER(x,y))+.48)
add('rapids',*p.at(p.OUTLET,5)[:2],0,41,.91,z=p.POND_Z+.12)
x,y=p.POND['c']
for n,dx,dy,r,g in [('frog',-11,-13,48,18),('duck',8,-11,59,16),('pool',5,-15,43,0),('frog',17,-8,35,22)]:add(n,x+dx,y+dy,0,r,1,g,z=p.POND_Z+.4)
for n,dx,dy,g in [('geese',-6,-9,29),('landing',7,-14,23),('pond',-15,-11,15)]:
 add(n,x+dx,y+dy,0,42,1.1,g,z=p.POND_Z+.8)
for i,s in enumerate(np.arange(22,p.length(p.PATH),27)):
 x,y,_=p.at(p.PATH,s,(-1)**i*u(4,11))
 n=['twig','insects','buzz','brook','drips','cricket','wren','splash','flock','hopper','crow'][i%11]
 if n in ('brook','drips','splash'):
  _,cs=p.creek_uv(x,y);cx,cy,_=p.at(p.CREEK,float(cs))
  add(n,cx,cy,0,29,1,15,z=float(p.WATER(cx,cy))+.25)
 else:add(n,x,y,2,25,1,16)
 zone('woods'+str(i),x,y,63,63,-13,'woods',.18)
 add('branches' if i%2 else 'leaves',x,y,5,46,1)
 add(['robin','jay','titmouse','robin2'][i%4],x,y,6,39,.84,18+3*(i%3))
 if i%3==1:add('drum',x,y,5,48,.86,29)
 if i%3==2:add('creak',x,y,6,38,.8,24)
zz=p.z(*np.array([a[1:3] for a in sources]).T)
for a,z in zip(sources,zz):
 if a.pop():a[3]+=float(z)
 if a[0] in ('L_bush','L_van','L_porch'):a[5]*=.81
 if a[0]=='L_branches':a[5]*=.89
(W/'sources.json').write_text(json.dumps(sources,indent=1))
(W.parents[1]/'sound/SOUND.json').write_text(json.dumps(dict(zones=zones),indent=2))
print(len(sources),len(zones))

(W/'volumes.json').write_text(json.dumps(volumes,indent=1))
