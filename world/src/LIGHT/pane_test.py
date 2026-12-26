import bpy, sys, numpy as np, math
from mathutils import Vector
R="C:/Backyard/"; src=open(R+"world/src/LIGHT/ref.py").read(); sc=bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
exec(src[src.index("g = bpy.data.materials.new"):src.index("for m in bpy.data.meshes:")])
def slab(z,s,m):
    me=bpy.data.meshes.new("s"); me.from_pydata([(-s,-s,z),(s,-s,z),(s,s,z),(-s,s,z)],[],[(0,1,2,3)]); me.materials.append(m) if m else None; o=bpy.data.objects.new("s",me); sc.collection.objects.link(o); return o
slab(0,5,None); p=slab(1,1,g)
L=bpy.data.lights.new("sun","SUN"); L.energy=60; L.angle=.01; s=bpy.data.objects.new("sun",L); s.rotation_euler=Vector((-.434084,.694680,.573576)).to_track_quat("Z","Y").to_euler(); sc.collection.objects.link(s); sc.world=bpy.data.worlds.new("w")
c=bpy.data.objects.new("c",bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera=c; c.location=(0,0,.9); c.data.angle=2.4
sc.render.engine="CYCLES"; sc.cycles.samples=16; sc.render.resolution_x=sc.render.resolution_y=64; sc.render.image_settings.file_format="OPEN_EXR"
for nm,v in (("with pane",False),("without",True)):
    p.hide_render=v; sc.render.filepath="C:/Backyard/checks/LIGHT/pane.exr"; bpy.ops.render.render(write_still=True); a=np.array(bpy.data.images.load(sc.render.filepath,check_existing=False).pixels).reshape(64,64,4); print("BY",nm,a[...,:3].max(),"min",a[...,:3].min().round(3),"mean",a[...,:3].mean().round(3))
