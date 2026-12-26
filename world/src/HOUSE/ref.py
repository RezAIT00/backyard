"""Cycles reference pictures of the film scene from my shot json, same camera and exposure. bl.sh backyard-pov.blend ref.py -- shots.json OUTDIR scale spp [names]"""
import bpy, sys, json, math; from mathutils import Matrix, Vector
a=sys.argv[sys.argv.index("--")+1:]; J=json.load(open(a[0])); out=a[1]; sc=bpy.context.scene; want=a[4:] 
p=bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type="OPTIX"; p.refresh_devices()
for d in p.devices: d.use=d.type=="OPTIX"
sc.cycles.device="GPU"; sc.frame_set(1); sc.render.use_motion_blur=False; sc.render.use_compositing=False; sc.render.use_sequencer=False
for c in sc.collection.children:
    if c.name=="BODY": c.hide_render=True
cam=bpy.data.cameras.new("R"); o=bpy.data.objects.new("R",cam); sc.collection.objects.link(o); sc.camera=o; cam.sensor_width=36; cam.clip_start=.02; cam.clip_end=3000
for L in bpy.app.handlers.frame_change_pre[:]: pass
sc.render.resolution_x,sc.render.resolution_y=1280,720; sc.render.resolution_percentage=int(a[2]); sc.cycles.samples=int(a[3]); sc.cycles.use_adaptive_sampling=True; sc.cycles.use_denoising=True; sc.render.use_persistent_data=True
print("R view",sc.view_settings.view_transform,sc.view_settings.look,sc.view_settings.exposure,sc.view_settings.gamma, flush=True)
for s in J["shots"]:
    if want and s["name"] not in want: continue
    f=Vector(s["fwd"]).normalized(); r=f.cross(Vector(s["up"])).normalized(); u=r.cross(f); M=Matrix((r,u,-f)).transposed().to_4x4(); M.translation=Vector(s["pos"]); o.matrix_world=M; cam.lens=18/math.tan(math.radians(s["hfov"])/2)
    sc.view_settings.exposure=s["ev"]; sc.render.image_settings.file_format="PNG"; sc.render.filepath=f"{out}/{s['name']}.png"; bpy.ops.render.render(write_still=True); print("R",s["name"], flush=True)
