"""zones.py: world/zones/MILL.json = where FLORA's scatter plants nothing on Mill Road (walls, stand, gate, worn earth)"""
import json,os,sys; H=os.path.dirname(os.path.abspath(__file__)).replace("\\","/"); R=H+"/../../../../"; sys.path.insert(0,R+"world"); import plan; sys.path.insert(0,H); import out as O
P=lambda *q:[[round(float(v),2) for v in O.rd(s,o)[:2]] for s,o in q]; Z=[]; add=lambda i,p,k="hard":Z.append(dict(poly=p,kind=k,id=i))
for f,n in(("zone_wall.json","wall"),("zone_ground.json","earth")): [add(f"{n}{i}",[[round(float(v),2) for v in q[:2]] for q in p]) for i,p in enumerate(json.load(open(H+"/"+f)))]
add("stand",P((41.15,6.5),(44.05,6.5),(44.05,8.1),(41.15,8.1))); add("sack",P((40.4,7.0),(41.2,7.0),(41.2,7.7),(40.4,7.7))); add("potatoes",P((44.0,7.0),(44.7,7.0),(44.7,7.75),(44.0,7.75))); add("slate",P((44.1,3.75),(44.9,3.75),(44.9,4.4),(44.1,4.4)))
add("gate",P((47.6,-6.95),(52.9,-6.95),(52.9,-7.65),(47.6,-7.65))); add("trough",P((53.8,-8.1),(56.4,-8.1),(56.4,-9.2),(53.8,-9.2))); add("gateway",P((47.4,-6.2),(53.0,-6.2),(53.0,-20),(47.4,-20)),"notree"); add("standview",P((40.2,3.4),(45.2,3.4),(45.2,8.4),(40.2,8.4)),"notree")
o=R+"world/zones/MILL.json"; json.dump(Z,open(o+".tmp","w"),indent=0); os.replace(o+".tmp",o); print(len(Z),"zones")
