import bpy, numpy as np
s=bpy.context.scene
def vis(o):
    a=o.animation_data and o.animation_data.action; r=[]
    if not a: return r
    try: fcs=a.fcurves
    except AttributeError: fcs=a.layers[0].strips[0].channelbags[0].fcurves
    for f in fcs:
        if f.data_path=="hide_render": r=[(int(k.co[0]),int(k.co[1])) for k in f.keyframe_points]
    return r
for o in sorted(bpy.data.objects,key=lambda o:o.name):
    if o.type=="MESH":
        me=o.data; n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get("co",c); c=c.reshape(-1,3) if n else np.zeros((1,3)); print("BY",o.name,"lo",c.min(0).round(3).tolist(),"hi",c.max(0).round(3).tolist(),"par",o.parent and o.parent.name,"scale",[round(x,3) for x in o.matrix_world.to_scale()],"attrs",[a.name for a in me.attributes if a.name not in("position","sharp_face",".edge_verts",".corner_vert",".corner_edge","material_index")],"hide",vis(o)[:6])
for m in bpy.data.materials:
    if m.node_tree and m.name.startswith("LIFE"): print("BY mat",m.name,[n.bl_idname.replace("ShaderNode","") for n in m.node_tree.nodes][:14],[tuple(round(x,3) for x in n.inputs["Base Color"].default_value) for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeBsdfPrincipled"],[n.image.name for n in m.node_tree.nodes if n.bl_idname=="ShaderNodeTexImage" and n.image])
