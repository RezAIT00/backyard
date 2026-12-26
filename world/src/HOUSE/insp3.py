import bpy, sys, numpy as np
A=sys.argv[-1]
for o in bpy.data.objects:
    if o.type!="MESH": continue
    b=[o.matrix_world@__import__("mathutils").Vector(c) for c in o.bound_box]; lo=[min(v[i] for v in b) for i in range(3)]; hi=[max(v[i] for v in b) for i in range(3)]
    print("O",A,o.name,"|",len(o.data.polygons),"|"," ".join("%.2f"%x for x in lo),"|"," ".join("%.2f"%x for x in hi),"|",o.parent.name if o.parent else "","|",",".join(s.material.name.split("_",1)[-1] if s.material else "-" for s in o.material_slots)[:160])
