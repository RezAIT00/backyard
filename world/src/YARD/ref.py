"""Cycles pictures of the real film scene from any camera, linear light x 2^ev, sRGB (Standard), to compare with the game's untouched light.
bl.sh scene/backyard-pov-scene/backyard-pov.blend ref.py SHOTS.json OUTDIR [names=a,b] [hide=TREES,PLANTS] [spp=64] [w=960] [frame=1000] [ev=-1]"""
import bpy, sys, json, os, time; from mathutils import Vector, Matrix
a=sys.argv[sys.argv.index("--")+1:]; kv=dict(x.split("=",1) for x in a[2:]); J=json.load(open(a[0])); s=bpy.context.scene; os.makedirs(a[1],exist_ok=True); t0=time.time(); a[1]=os.path.abspath(a[1])
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.get_devices(); [setattr(d,"use",d.type=="OPTIX") for d in p.devices]; s.cycles.device="GPU"
s.frame_set(int(kv.get("frame",1000))); s.use_nodes=False; s.render.use_compositing=False; s.render.use_motion_blur=False
hide=[h for h in kv.get("hide","").split(",") if h]+["BODY","LIFE_air"]
def rec(c):
    if any(c.name==h for h in hide): c.hide_render=True
    [rec(q) for q in c.children]
rec(s.collection)
for o in s.objects:
    if any(o.name.startswith(h) for h in hide if h not in ("BODY",)): o.hide_render=True
if "add" in kv:      # add=FILE.blend: puts its objects into the scene (the gate, the passage)
    with bpy.data.libraries.load(kv["add"]) as (src,dst): dst.objects=[n for n in src.objects]
    for ob in dst.objects:
        if ob and ob.type=="MESH": s.collection.objects.link(ob); ob.hide_render=False; print("BY add",ob.name)
w=int(kv.get("w",960)); s.render.resolution_x=w; s.render.resolution_y=w*9//16; s.render.resolution_percentage=100; s.cycles.samples=int(kv.get("spp",64)); s.cycles.use_denoising=True; s.view_settings.view_transform="Standard"; s.view_settings.look="None"; s.view_settings.gamma=1; s.render.image_settings.file_format="PNG"
import math
cd=bpy.data.cameras.new("ref"); co=bpy.data.objects.new("ref",cd); s.collection.objects.link(co); s.camera=co; cd.sensor_fit="HORIZONTAL"; cd.clip_start=.02; cd.clip_end=5000
for q in J["shots"]:
    if "names" in kv and q["name"] not in kv["names"].split(","): continue
    f=Vector(q["fwd"]).normalized(); u=Vector(q["up"]); r=f.cross(u).normalized(); u=r.cross(f); co.matrix_world=Matrix.Translation(q["pos"])@Matrix((r,u,-f)).transposed().to_4x4(); cd.angle_x=math.radians(q["hfov"]); s.view_settings.exposure=float(kv.get("ev",q.get("ev",0))); s.render.filepath=f"{a[1]}/{q['name']}.png"; bpy.ops.render.render(write_still=True); print("BY ref",q["name"],f"{time.time()-t0:.0f}s")
