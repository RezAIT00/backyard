import bpy, sys, numpy as np, json
A=sys.argv[-1]; out=[]
sc=bpy.context.scene; vl=bpy.context.view_layer; sc.frame_set(1)
if A not in [c.name for c in sc.collection.children]: sc.collection.children.link(bpy.data.collections[A])
for o in bpy.data.objects:
    if o.type!="MESH": out.append(dict(n=o.name,t=o.type)); continue
    bb=np.array([o.matrix_world@__import__("mathutils").Vector(c) for c in o.bound_box]); me=o.data
    out.append(dict(n=o.name,t="MESH",lo=bb.min(0).round(3).tolist(),hi=bb.max(0).round(3).tolist(),tri=sum(p.loop_total-2 for p in me.polygons) if len(me.polygons)<3e6 else -1,mesh=me.name,users=me.users,mod=[m.type+":"+m.name for m in o.modifiers],mat=[s.material.name if s.material else None for s in o.material_slots],hide=o.hide_render,col=[c.name for c in o.users_collection],attr=[a.name+":"+a.domain[0]+":"+a.data_type for a in me.attributes if not a.name.startswith(".")]))
json.dump(out,open(f"C:/Backyard/world/src/YARD/probe_{A}.json","w")); print("BY probe",A,len(out),sum(q.get("tri",0) for q in out))
