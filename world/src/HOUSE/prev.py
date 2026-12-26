"""quick Cycles look at a new area in Blender.  ./bl.sh ../../world/blend/AREA.blend ../../world/src/HOUSE/prev.py cams.json OUTDIR spp [names]
cams.json = a shots.json. Sun and sky as in the film (sun 32 degrees left of +Y, 35 high)"""
import bpy, sys, json, math; from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; J = json.load(open(a[0])); out = a[1]; sc = bpy.context.scene; want = a[3:]
sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices()
for d in p.devices: d.use = d.type == "OPTIX"
sc.cycles.device = "GPU"; sc.cycles.samples = int(a[2]); sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1280, 720, 60; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "AgX"
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (1.4, 1.7, 2.1, 1)
g_ = bpy.data.meshes.new("g"); g_.from_pydata([(-40, -40, -.3), (40, -40, -.3), (40, -9.4, -.3), (-40, -9.4, -.3), (-40, .2, -.3), (40, .2, -.3), (40, 40, -.3), (-40, 40, -.3), (-5.6, -5.5, 2.6), (7.4, -5.5, 2.6), (7.4, 0, 2.6), (-5.6, 0, 2.6), (-5.6, -9.5, 3.1), (7.4, -9.5, 3.1), (7.4, -4.5, 5.0), (-5.6, -4.5, 5.0)], [], [(0, 1, 2, 3), (4, 5, 6, 7)] + ([] if "FRONT" in bpy.data.collections else [(8, 9, 10, 11), (12, 13, 14, 15)])); g_m = bpy.data.materials.new("g"); g_m.use_nodes = True; next(n for n in g_m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value = (.075, .095, .035, 1); next(n for n in g_m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Roughness"].default_value = 1; g_.materials.append(g_m); sc.collection.objects.link(bpy.data.objects.new("g", g_))      # ground outside, roof and the film room's ceiling as plain sheets
l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 60; l.data.angle = .0093; l.data.color = (1, .905, .77); az, el = math.radians(32), math.radians(35); l.rotation_euler = Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(l)
if "FRONT" in bpy.data.collections:                                       # the hall behind the front door and the back of the house
    for f, c in (("world/blend/HALL.blend", "HALL"), ("world/blend/EXTERIOR.blend", "EXTERIOR")):
        with bpy.data.libraries.load("C:/Backyard/" + f, link=True) as (x, y): y.collections = [c]
        sc.collection.children.link(y.collections[0])
for m in bpy.data.materials:                                             # see-through things: plain glass that lets the light in
    if m.get("ue_mat"):
        P = json.loads(m["ue_mat"])["parent"]; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); mx = t.nodes.new("ShaderNodeMixShader"); mx.inputs[0].default_value = .08 if "Glass" in P else .02; g = t.nodes.new("ShaderNodeBsdfGlossy"); g.inputs["Roughness"].default_value = .02; t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(g.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
cam = bpy.data.cameras.new("R"); o = bpy.data.objects.new("R", cam); sc.collection.objects.link(o); sc.camera = o; cam.sensor_width = 36; cam.clip_start = .02
for x in bpy.data.objects:                                               # doors that would hide things
    if x.name in ("HALL_laundry_leaf",): x.hide_render = True
sc.view_layers[0].use_pass_z = False
for s in J["shots"]:
    if want and s["name"] not in want: continue
    f = Vector(s["fwd"]).normalized(); r = f.cross(Vector(s.get("up", (0, 0, 1)))).normalized(); u = r.cross(f); M = Matrix((r, u, -f)).transposed().to_4x4(); M.translation = Vector(s["pos"]); o.matrix_world = M; cam.lens = 18 / math.tan(math.radians(s["hfov"] / 2)); sc.view_settings.exposure = s["ev"]; sc.render.image_settings.file_format = "PNG"; sc.render.filepath = f"{out}/{s['name']}.png"; bpy.ops.render.render(write_still=True); print("R", s["name"], flush=True)
