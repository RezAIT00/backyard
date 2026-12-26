import bpy, sys, json, collections
A=sys.argv[-1]; J={r["name"] for r in json.load(open(f"C:/Backyard/unreal/export/{A}.json"))["meshes"]}
c=collections.Counter(o.type for o in bpy.data.objects); print("I",A,dict(c),"scene",[x.name for x in bpy.data.scenes], "cols",[(x.name,len(x.all_objects)) for x in bpy.data.collections][:20])
for o in bpy.data.objects:
    miss = o.name not in J
    if o.type in("EMPTY",): continue
    if miss or o.type!="MESH" or o.particle_systems:
        n=(len(o.data.polygons) if o.type=="MESH" else len(o.data.curves) if o.type=="CURVES" else len(o.data.splines) if o.type=="CURVE" else 0)
        print("I",A,"MISSING" if miss else "has", o.type,o.name,n,"hide",o.hide_render,"mods",[(m.type,getattr(getattr(m,'node_group',None),'name','')) for m in o.modifiers],"mat",[s.material.name if s.material else None for s in o.material_slots][:4],"cam",o.visible_camera,"sh",o.visible_shadow)
an=[o.name for o in bpy.data.objects if o.animation_data and (o.animation_data.action or o.animation_data.drivers)]; print("I",A,"animated",len(an),an[:12])
