import bpy, json, numpy as np
from mathutils import Matrix
W=Matrix(json.load(open("C:/Backyard/world/src/TOWN/shells.json"))["grocer"]["matrix_uvw_to_film"]).inverted()
o=bpy.data.objects["TOWN_grocer"]; me=o.data; M=W@o.matrix_world
P=np.array([M@p.center for p in me.polygons]); mi=np.array([p.material_index for p in me.polygons])
for i,m in enumerate(me.materials):
    q=P[mi==i]
    if len(q): f=q[(q[:,1]<0)]; print("BY",i,m.name,len(q),"lo",q.min(0).round(1),"hi",q.max(0).round(1),"front",len(f), f.min(0).round(1) if len(f) else "", f.max(0).round(1) if len(f) else "")
