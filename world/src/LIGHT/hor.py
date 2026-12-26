import bpy,json
from mathutils import Vector
size={}
for c in bpy.data.collections:
    if c.name.startswith("HORIZON_tree"):
        v=[o.matrix_world@Vector(q) for o in c.all_objects if o.type=="MESH" for q in o.bound_box]
        if v: size[c.name]=[round(max(x[i] for x in v)-min(x[i] for x in v),1) for i in range(3)]
print("BY sizes",size); L=[]
for o in bpy.data.objects:
    if o.instance_type=="COLLECTION" and o.instance_collection: L.append((o.instance_collection.name.replace("HORIZON_",""),[round(x,1) for x in o.matrix_world.translation],round(o.matrix_world.to_scale().x,2)))
for x in sorted(L): print("BY",*x)
for o in bpy.data.objects:
    if o.type=="MESH" and not any(k in o.name for k in ("birch_","arbor","maple_","oak_","elm_","spruce_","tree")) : print("BY mesh",o.name,[round(x) for x in o.matrix_world.translation],[round(x,1) for x in o.dimensions])
json.dump(dict(size=size,trees=L),open("C:/Backyard/world/src/LIGHT/film_trees.json","w"))
