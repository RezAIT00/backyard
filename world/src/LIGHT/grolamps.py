"""grolamps.py     world/lights/GROCER.json with my test lamps -> world/src/LIGHT/grocer_lamps.json, for ue_lamps.py. LIGHT"""
import json,sys; R="C:/Backyard/"; J=json.load(open(R+"world/lights/GROCER.json")); L=[l for l in J["lights"]]; J["lights"]=L; K=float(sys.argv[4]) if len(sys.argv)>4 else 4400; VW=float(sys.argv[5]) if len(sys.argv)>5 else 7000
UP=float(sys.argv[1]) if len(sys.argv)>1 else 16000; BW=float(sys.argv[2]) if len(sys.argv)>2 else 9000; CW=float(sys.argv[3]) if len(sys.argv)>3 else 9000
for l in L:
    if l["dir"][2]==1.0: l["lumens"]=UP
    if l["pos"][0]==120.8832: l["lumens"]=12000
S=[.1104,-.9939,0.]; W=[-.9939,-.1104,0.]
L.append(dict(type="rect",pos=[120.25,-298.55,-2.42],dir=[.1086,-.978,-.178],lumens=BW,kelvin=4000,reach=4.2,size=[5.,.3],side=[.9939,.1104,0.],boost=1.7))
L.append(dict(type="rect",pos=[116.2,-296.6,-2.42],dir=[-.978,-.1086,-.178],lumens=CW,kelvin=4000,reach=4.2,size=[5.,.3],side=S,boost=1.7))
L.append(dict(type="rect",pos=[123.55,-295.4,-2.42],dir=[.978,.1086,-.178],lumens=VW,kelvin=4000,reach=4.2,size=[5.,.3],side=S,boost=1.7))
for l in L:
    if l["kelvin"]==4000: l["kelvin"]=K
json.dump(J,open(R+"world/src/LIGHT/grocer_lamps.json","w"),indent=1); print(len(L))
