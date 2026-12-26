import bpy,collections,sys
A=sys.argv[-1]; c=collections.defaultdict(set)
for m in bpy.data.materials:
    if not m.node_tree or not m.users: continue
    for t in [m.node_tree]+[n.node_tree for n in m.node_tree.nodes if n.type=="GROUP" and n.node_tree]:
        for n in t.nodes:
            if n.type in("TEX_COORD","OBJECT_INFO","NEW_GEOMETRY","ATTRIBUTE","HAIR_INFO","PARTICLE_INFO","LIGHT_PATH","AMBIENT_OCCLUSION","BEVEL","LAYER_WEIGHT","FRESNEL","CAMERA","TANGENT","UVMAP","VERTEX_COLOR"):
                for o in n.outputs:
                    if o.is_linked: c[n.type+"."+o.name+((":"+n.attribute_name+"/"+n.attribute_type) if n.type=="ATTRIBUTE" else "")+((":"+n.object.name) if n.type=="TEX_COORD" and n.object else "")].add(m.name)
print("C",A,{k:(len(v),sorted(v)[:3]) for k,v in sorted(c.items())})
