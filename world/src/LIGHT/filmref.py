"""filmref.py    the film's own scene, linear light and surface colours for the nine film frames -> assets/light/filmref/fNNNN.exr (multilayer: Combined, DiffCol, DiffDir, DiffInd). Reads the read-only scene, writes nothing there.
   cd unreal/tools; ./bl.sh ../../scene/backyard-pov-scene/backyard-pov.blend ../../world/src/LIGHT/filmref.py [spp] [w] [frames,...]"""
import bpy, sys, os, time
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; spp = int(a[0]) if a else 128; W = int(a[1]) if len(a) > 1 else 960; F = [int(x) for x in a[2].split(",")] if len(a) > 2 else [5, 1500, 1757, 330, 1240, 1260, 1000, 605, 820]
O = "C:/Backyard/assets/light/filmref/"; os.makedirs(O, exist_ok=True); sc = bpy.context.scene; r = sc.render; cy = sc.cycles; t0 = time.time()
pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; cy.device = "GPU"
print("BY engine", r.engine, "samples", cy.samples, "bounces", cy.max_bounces, cy.diffuse_bounces, cy.glossy_bounces, cy.transmission_bounces, cy.transparent_max_bounces, "clamp", cy.sample_clamp_direct, cy.sample_clamp_indirect, "caustics", cy.caustics_reflective, cy.caustics_refractive, "gi approx", getattr(cy, "use_fast_gi", None), "view", sc.view_settings.view_transform, sc.view_settings.exposure, flush=True)
cy.samples = spp; r.use_motion_blur = False; r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 9 // 16, 100; r.use_persistent_data = True; r.use_compositing = False; r.use_sequencer = False
vl = sc.view_layers[0]; vl.use_pass_diffuse_color = vl.use_pass_diffuse_direct = vl.use_pass_diffuse_indirect = vl.use_pass_glossy_direct = vl.use_pass_glossy_indirect = vl.use_pass_glossy_color = True
im = r.image_settings
try: im.media_type = "MULTI_LAYER_IMAGE"
except Exception as e: print("BY", e)
im.file_format = "OPEN_EXR_MULTILAYER"; im.color_depth = "16"
if sc.camera and sc.camera.data.dof: sc.camera.data.dof.use_dof = False
for f in F: sc.frame_set(f); r.filepath = f"{O}f{f:04d}.exr"; bpy.ops.render.render(write_still=True); print("BY frame", f, round(time.time() - t0), "s", flush=True)
