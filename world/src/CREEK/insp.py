import bpy,sys,numpy as np
R="C:/Backyard/assets/ph/"
for id in sys.argv[sys.argv.index("--")+1:]:
    with bpy.data.libraries.load(f"{R}{id}/{id}_2k.blend") as (a,b): b.objects=list(a.objects)
    for o in b.objects:
        if o and o.type=="MESH":
            bpy.context.scene.collection.objects.link(o)
    bpy.context.view_layer.update()
    for o in b.objects:
        if o and o.type=="MESH": print("M",id,o.name,"dim",[round(v,2) for v in o.dimensions],"loc",[round(v,2) for v in o.matrix_world.translation],"faces",len(o.data.polygons),"mats",[m.name for m in o.data.materials])
