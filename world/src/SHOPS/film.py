"""Look development in Cycles with the film's sun and sky, the real street outside. bl.sh world/blend/AREA.blend film.py AREA shell name:u,v,w,yaw,pitch[,hfov[,inside]] ...   yaw 0 = into the shop, 90 = right.  -> checks/SHOPS/f_AREA_name.exr, then develop.py
SPP=128 W=1600  TOWNS=1 0  (street outside)"""
import bpy, sys, os, json, math, time; from mathutils import Matrix, Vector
a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; A, sh = a[:2]; R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/SHOPS"); sys.path.insert(0, R + "/unreal/tools"); J = json.load(open(R + "/world/src/TOWN/shells.json"))[sh]; W = Matrix(J["matrix_uvw_to_film"]); sc = bpy.context.scene; t0 = time.time(); import uemat
E = lambda k, d: type(d)(os.environ.get(k, d))
if A + "_COLLIDER" in bpy.data.objects: bpy.data.objects[A + "_COLLIDER"].hide_render = True
with bpy.data.libraries.load(R + "/scene/backyard-pov-scene/publish/LIGHT.blend", link=False) as (x, y): y.worlds = ["LIGHT_world"]; y.objects = ["LIGHT_sun"]
sc.world = y.worlds[0]; sc.collection.objects.link(y.objects[0])
for l in json.load(open(f"{R}/world/lights/{A}.json"))["lights"] if os.path.exists(f"{R}/world/lights/{A}.json") else []:
    d = bpy.data.lights.new("L", dict(point="POINT", spot="SPOT", rect="AREA")[l["type"]]); d.energy = l["lumens"] * 6e-4 * l.get("boost", 1); d.use_temperature = True; d.temperature = l["kelvin"]
    if l["type"] == "rect": d.shape = "RECTANGLE"; d.size, d.size_y = l["size"]
    else: d.shadow_soft_size = l.get("radius", .05)
    if l["type"] == "spot": d.spot_size = math.radians(l["cone"])
    o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.visible_camera = o.visible_glossy = o.visible_transmission = False; o.location = l["pos"]; X = Vector(l["dir"]).normalized(); Y = Vector(l.get("side", (0, 0, 1))); o.rotation_euler = X.to_track_quat("-Z", "Y").to_euler() if "side" not in l else Matrix((Y.normalized(), (-X).cross(Y.normalized()), -X)).transposed().to_euler()
C = W @ Vector((J["width"] / 2, 0, 0))
if E("TOWNS", 1):
    with bpy.data.libraries.load(R + "/world/blend/TOWN.blend", link=True) as (x, y): y.objects = list(x.objects)
    n = 0
    HERO = sh == "grocer" and os.path.exists(R + "/world/blend/HS_TOWN.blend")      # TOWN's new hero front replaces the old one
    if HERO:
        w_ = W.inverted(); inb = lambda o: (lambda q: -.3 < q.x < 13.3 and -1. < q.y < 19)(w_ @ (o.matrix_basis @ (sum((Vector(c) for c in o.bound_box), Vector()) / 8)))
        y.objects = [o for o in y.objects if o and o.type == "MESH" and not any(k in o.name for k in ("grocer", "dime")) and not inb(o)]
    old = list(y.objects)
    if HERO:
        with bpy.data.libraries.load(R + "/world/blend/HS_TOWN.blend", link=True) as (x, y): y.objects = list(x.objects)
        old += [o for o in y.objects if o and not o.hide_render]
    for o in old:
        if o and o.type == "MESH" and (o.matrix_basis.translation - C).length < 60 or (o and o.type == "MESH" and any((o.matrix_basis @ Vector(c) - C).length < 32 for c in o.bound_box)): sc.collection.objects.link(o); n += 1
    print("BY street objects", n, round(time.time() - t0, 1), "s")
    with bpy.data.libraries.load(R + "/world/blend/SIGNS.blend", link=True) as (x, y): y.objects = [k for k in x.objects if any(q in k for q in ("grocer", "hardware", "radio", "tailor"))]
    [sc.collection.objects.link(o) for o in y.objects if o]
from kit import B
b = B(); z = J["pavement_z_at_door"] - J["floor_z"]; b.box((70, 3.4, .12), (J["width"] / 2, -1.7, z - .06), uemat.tile("f_pave", "concrete_pavement", size=3., tint=(1., .98, .95)) if os.path.isdir(R + "/assets/ph/concrete_pavement") else uemat.flat("f_pave", (.42, .40, .37), .9)); b.box((70, 12, .12), (J["width"] / 2, -9.4, z - .18), uemat.flat("f_road", (.10, .10, .102), .92)); b.box((70, 40, .1), (J["width"] / 2, -35, z - .06), uemat.flat("f_pave2", (.4, .38, .35), .9)); o = bpy.data.objects.new("street", b.mesh("street")); sc.collection.objects.link(o); o.matrix_world = W
if E("TEX", 0): sc.render.use_simplify = True; sc.cycles.texture_limit_render = str(E("TEX", 0)); sc.cycles.texture_limit = str(E("TEX", 0))      # less memory
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; c = sc.cycles; c.device = "GPU"; c.samples = E("SPP", 128); c.use_adaptive_sampling = True; c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = "OPENIMAGEDENOISE"; c.denoising_use_gpu = True; c.max_bounces = 12; c.diffuse_bounces = 7; c.glossy_bounces = 5; c.transmission_bounces = 10; c.transparent_max_bounces = 16; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 12
sc.render.resolution_x = E("W", 1600); sc.render.resolution_y = sc.render.resolution_x * 9 // 16; sc.render.resolution_percentage = 100; sc.render.image_settings.file_format = "OPEN_EXR"; sc.render.image_settings.color_depth = "16"; sc.render.use_persistent_data = True; sc.view_settings.view_transform = "Standard"
for m in bpy.data.materials:      # window glass must let the sun through without caustics
    if m.get("ue") == "glass" or (m.library and "glass" in m.name.lower()):
        if m.library: m = m.make_local() or m
        t = m.node_tree; O = next((n for n in t.nodes if n.type == "OUTPUT_MATERIAL"), None)
        if O and O.inputs[0].is_linked: s = O.inputs[0].links[0].from_socket; mx = t.nodes.new("ShaderNodeMixShader"); lp = t.nodes.new("ShaderNodeLightPath"); tr = t.nodes.new("ShaderNodeBsdfTransparent"); ad = t.nodes.new("ShaderNodeMath"); ad.operation = "MAXIMUM"; t.links.new(lp.outputs["Is Shadow Ray"], ad.inputs[0]); t.links.new(lp.outputs["Is Diffuse Ray"], ad.inputs[1]); t.links.new(ad.outputs[0], mx.inputs[0]); t.links.new(s, mx.inputs[1]); t.links.new(tr.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], O.inputs[0])
for s in a[2:]:
    n, q = s.split(":"); q = [float(x) for x in q.split(",")]; u, v, z, yaw, pit = q[:5]; hf = q[5] if len(q) > 5 else 78.; y, p = math.radians(yaw), math.radians(pit); d = Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))); cam.location = W @ Vector((u, v, z)); cam.rotation_euler = (W.to_3x3() @ d).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(hf); f = f"{R}/checks/SHOPS/f_{A}_{n}"; sc.render.filepath = f + ".exr"; json.dump(dict(hfov=hf, inside=q[6] if len(q) > 6 else 1), open(f + ".json", "w")); t1 = time.time(); bpy.ops.render.render(write_still=True); print("BY shot", n, round(time.time() - t1, 1), "s")
