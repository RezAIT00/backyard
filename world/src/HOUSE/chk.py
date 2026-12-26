import bpy
for o in bpy.data.objects:
    if o.type=="EMPTY" or "glass" in o.name or "dirt" in o.name: print("Q",o.name,o.type,tuple(round(x,4) for x in o.matrix_world.translation),[round(x*57.2958,2) for x in o.rotation_euler], o.animation_data and o.animation_data.action, o.parent and o.parent.name)
    if o.type=="MESH" and ("glass" in o.name or "dirt" in o.name or "panes" in o.name or "screens" in o.name):
        me=o.data; n=[p.normal.y for p in me.polygons]; print("Q  normals y",o.name,min(n),max(n),len(n),[u.name for u in me.uv_layers])
print("Q frame",bpy.context.scene.frame_current)
