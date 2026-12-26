import bpy, json, sys
print("OBJ", [(o.name, o.type, o.data.type if o.type=="LIGHT" else "", getattr(o.data,"energy",None), tuple(getattr(o.data,"color",())), tuple(round(v,3) for v in o.location), o.data.cycles.is_portal if o.type=="LIGHT" else "") for o in bpy.data.objects])
for w in bpy.data.worlds:
    print("WORLD", w.name)
    for n in w.node_tree.nodes: print(" ", n.type, n.name, [(i.name, tuple(i.default_value) if hasattr(i.default_value,"__len__") else i.default_value) for i in n.inputs if hasattr(i,"default_value") and not i.is_linked], getattr(n,"operation",""), [round(o.default_value,4) for o in n.outputs if n.type=="VALUE"], (n.image.filepath, tuple(n.image.size)) if n.type=="TEX_IMAGE" and n.image else "")
