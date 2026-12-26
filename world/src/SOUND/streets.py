"""Spatial score, in film metres. Compass and elevations come from the route."""
def emit(road,q,off,n,h,r,v,g=0):
 add(n,*p.at(road,q,off)[:2],h,r,v,g)
# House fronts, side lane and rear access have no traffic bed.
for road in (p.HOME,p.SIDE,p.REAR):
 length=p.length(p.ROADS[road]['line'])
 for i,q in enumerate(np.arange(6,length,17.5)):
  off=10 if road==p.HOME else 6
  if i%3!=1:emit(road,q,off if i%4 else -off,'treetop' if i%5==2 else 'branches',5,24,u(.48,1.07))
  n=['wren','hedge','jay','finetail','chirps','robin2','crow','titmouse','bough','flock','robin','call'][i%12]
  emit(road,q,off+u(0,4),n,u(3,6),u(20,33),u(.67,1.2),int(u(8,17)))
  if i%3==0:emit(road,q,-off,'dog' if i%2 else 'ball',1,39,.75,23)
  if i%5==1:emit(road,q,off,'bush',3,21,.81)
for x,y,n,h,r,v,g in [
 (14,-12,'chimes',2,17,.83,13),(29,-14,'spray',.6,18,1.23,17),(46,-34,'kids',1,47,.91,21),
 (57,-13,'bin',1,23,.8,29),(74,-14,'bicycle',1,26,1.1,33),(89,-11,'treetop',4,24,1.17,0),
 (104,-14,'crow',5,28,1.22,10),(116,-11,'spray',.5,19,1.22,15),(128,-15,'bush',3,24,1.19,0),
 (140,-10,'fly',1,11,.96,10),(148,-8,'mowstart',1,37,1.14,24),(172,-10,'hammer',1,28,.86,18),
 (192,-16,'cyclebell',1,20,.84,19),(202,-19,'car',1,35,.99,26),(-34,-12,'kids',1,31,.89,19),
 (-55,-15,'spray',1,22,1.02,18),(-76,-10,'ball',1,26,.91,16),(-79,21,'chimes',2,20,.92,15)]:
 add(n,x,y,h,r,v,g)
# The exposed slope has only wind, wires, grass insects and one actual pass.
for q,off,n,h,r,v,g in [
 (8,7,'bough',3,26,1,13),(24,-8,'treetop',6,25,.7,0),(42,6,'wires',6,22,1,0),
 (58,-10,'field',2,21,.76,0),(76,-10,'gust',3,36,1,17),(90,5,'wires',6,25,1.1,0),
 (105,-8,'grasswind',1,24,.88,0),(122,0,'pass',1,53,1.16,52),(135,5,'wires',6,19,.95,0),
 (152,-10,'hopper',1,22,.69,24),(168,-7,'grasswind',1,29,.95,0),(183,6,'wires',6,23,1.2,0),
 (201,-8,'breeze',3,30,.8,17),(216,-9,'grasswind',1,24,.8,0),(233,5,'gust',4,29,1,18),
 (249,5,'wires',6,22,.9,0),(263,3,'cardoor',1,24,.92,18)]:
 emit(p.MILL,q,off,n,h,r,v,g)
# Storefronts and civic square. Parked engine, shaded arcades, passing walkers.
def main(x,off,n,h,r,v,g=0):
 line=np.array(p.ROADS[p.MAIN]['line'])[::-1]
 add(n,x,float(np.interp(x,*line.T))+off,h,r,v,g)
for i,x in enumerate(range(-16,331,16)):
 y=float(np.interp(x,*np.array(p.ROADS[p.MAIN]['line'])[::-1].T))
 if i%3==0:zone('street'+str(i),x,y,53,30,-10,'street',.23)
 n=['shoes','takeoff','boots','sparrow','awning','wing','canvas','pigeons'][i%8]
 main(x,u(5,8),n,3 if n in ('awning','sparrow','canvas') else 1.3,23,u(.79,1.16),int(u(11,21)))
 if i%4==1:main(x+3,8,'sparrows',3,22,.82)
 if i%4==2:main(x-6,4,'cardoor',1,25,.87,26)
for x,off,n,h,r,v,g in [
 (303,1,'corner',2,38,1.23,0),(276,7,'bicycle',1,29,.99,20),(259,5,'van',1,23,.92,0),
 (238,7,'bush',3,24,.86,0),(224,6,'cyclebell',1,21,.91,24),(207,6,'dishes',1,22,.93,13),
 (190,7,'porch',1.5,22,1.15,0),(182,6,'plates',1,19,1,12),(167,4,'van',1.4,23,1.36,0),
 (151,9,'pigeons',1,27,1.04,17),(143,7,'sparrows',4,24,1,0),(128,5,'boots',1,22,1,12),
 (110,4,'corner',1,23,.87,0),(94,7,'awning',3,24,1,15),(78,6,'bicycle',1,31,.98,22),
 (59,7,'wing',1,17,1,13),(41,6,'chimes',2,22,.93,17),(21,4,'van',1,21,.8,0),
 (1,8,'sparrows',3,21,.83,0),(-12,6,'takeoff',1.5,19,.78,13)]:
 main(x,off,n,h,r,v,g)

