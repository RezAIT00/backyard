"""ref.py    path traced reference of a shop in Cycles: the shop as SHOPS built it, TOWN's front and street, the film's sun and sky. Two linear pictures per camera: _day (sun and sky) and _lamp (all lamps at boost 1), so any lamp strength is a sum.
   cd unreal/tools; ./bl.sh ../../world/blend/GROCER.blend ../../world/src/LIGHT/ref.py GROCER grocer [spp] [w]      cameras: world/src/LIGHT/ref_grocer.json (written by refcam.py, the same file drives shots.sh)"""
import bpy, sys, json, math, os, time; from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; A, sh = a[0], a[1]; spp = int(a[2]) if len(a) > 2 else 200; W = int(a[3]) if len(a) > 3 else 960; R = "C:/Backyard/"; O = R + f"checks/LIGHT/ref_{sh}/"; os.makedirs(O, exist_ok=True); sc = bpy.context.scene; t0 = time.time()
opt = {x.split("=")[0]: x.split("=")[1] for x in a[4:]}; only = opt.get("only", "").split(",") if opt.get("only") else None; tag = opt.get("tag", "")      # awning=0 rolls TOWN's awning up, only=door,back  tag=NAME (folder)
if tag: O = O[:-1] + "_" + tag + "/"; os.makedirs(O, exist_ok=True)
J = json.load(open(R + f"world/src/LIGHT/ref_{sh}.json")); X0 = Vector(json.load(open(R + "world/src/TOWN/shells.json"))[sh]["matrix_uvw_to_film"][i][3] for i in range(3))
for o in list(bpy.data.objects):
    if o.type in ("LIGHT", "CAMERA") : bpy.data.objects.remove(o)
    elif o.name.endswith("_COLLIDER"): o.hide_render = True
with bpy.data.libraries.load(R + "world/blend/TOWN.blend", link=False) as (f, t): t.objects = [n for n in f.objects if not n.startswith("TOWN_b_")]
n = 0
for o in t.objects:
    if o is None or o.type != "MESH": continue
    sc.collection.objects.link(o)
bpy.context.view_layer.update()
for o in t.objects:
    if o is None or o.type != "MESH": continue
    b = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(v[i] for v in b) for i in range(3)]; hi = [max(v[i] for v in b) for i in range(3)]
    if hi[0] < X0.x - 45 or lo[0] > X0.x + 35 or hi[1] < X0.y - 25 or lo[1] > X0.y + 45 or o.hide_render: bpy.data.objects.remove(o)
    else: n += 1
if opt.get("awning") == "0":
    import bmesh; me = bpy.data.objects[f"TOWN_{sh}"].data; ix = [i for i, m in enumerate(me.materials) if m and m.name.startswith("TOWN_cloth")]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ix], context="FACES"); bm.to_mesh(me); bm.free()
elif "awning" in opt:      # awning=.5 pulls the cloth in to that part of its reach, same slope
    me = bpy.data.objects[f"TOWN_{sh}"].data; T = Matrix(json.load(open(R + "world/src/TOWN/shells.json"))[sh]["matrix_uvw_to_film"]).inverted() @ bpy.data.objects[f"TOWN_{sh}"].matrix_world; B = T.inverted(); k = float(opt["awning"]); ix = [i for i, m in enumerate(me.materials) if m and m.name.startswith("TOWN_cloth")]; vs = {v for p in me.polygons if p.material_index in ix for v in p.vertices}
    q = {i: T @ me.vertices[i].co for i in vs}; print("BY cloth v", min(c.y for c in q.values()), max(c.y for c in q.values()), "w", min(c.z for c in q.values()), max(c.z for c in q.values()))
    for i, c in q.items(): d = max(0, -.10 - c.y); c.y += d * (1 - k); c.z += (1 - k) * .62 * d / 1.25; me.vertices[i].co = B @ c
def mat(name, col, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; p = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; return m
def slab(x0, x1, y0, y1, z, m): me = bpy.data.meshes.new("s"); me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)]); me.materials.append(m); o = bpy.data.objects.new("s", me); sc.collection.objects.link(o)
sys.path.insert(0, R + "world"); import plan
z = lambda x, y: float((lambda v: v[0] if isinstance(v, (tuple, list)) else v)(plan.surface(x, y))); cx = X0.x - 6
slab(cx - 60, cx + 60, X0.y - .5, X0.y + 4.6, z(cx, X0.y + 2) - .005, mat("pave", (.34, .32, .29))); slab(cx - 60, cx + 60, X0.y + 4.6, X0.y + 40, z(cx, X0.y + 12) - .01, mat("road", (.11, .108, .105)))      # pavement and road as plain colours of WORLD's
# window glass as ours in Unreal: clear, thin, mirrors both faces, lets light pass
g = bpy.data.materials.new("pane"); g.use_nodes = True; nt = g.node_tree; nt.nodes.clear(); tr = nt.nodes.new("ShaderNodeBsdfTransparent"); tr.inputs[0].default_value = (.92, .935, .925, 1); gl = nt.nodes.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = .02; fr = nt.nodes.new("ShaderNodeFresnel"); fr.inputs["IOR"].default_value = 1.5; k = nt.nodes.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = 1.8; k.use_clamp = True; mx = nt.nodes.new("ShaderNodeMixShader"); ou = nt.nodes.new("ShaderNodeOutputMaterial")
ge = nt.nodes.new("ShaderNodeNewGeometry"); io = nt.nodes.new("ShaderNodeMapRange"); io.inputs["To Min"].default_value = 1.5; io.inputs["To Max"].default_value = 1 / 1.5; nt.links.new(ge.outputs["Backfacing"], io.inputs[0]); nt.links.new(io.outputs[0], fr.inputs["IOR"])      # from behind the node inverts the index: without this the pane is a full mirror there and no sun comes in
nt.links.new(fr.outputs[0], k.inputs[0]); nt.links.new(k.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], ou.inputs[0])
for m in bpy.data.meshes:
    for i, q in enumerate(m.materials):
        if q and q.name.split(".")[0] == "TOWN_window": m.materials[i] = g
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = next(x for x in nt.nodes if x.type == "BACKGROUND"); e = nt.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(R + "assets/light/T_skycube.hdr"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Rotation"].default_value = (0, 0, -math.pi / 2); tc = nt.nodes.new("ShaderNodeTexCoord"); nt.links.new(tc.outputs["Generated"], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])
L = bpy.data.lights.new("sun", "SUN"); L.energy = 60; L.color = (1, .905, .77); L.angle = math.radians(.533); sun = bpy.data.objects.new("sun", L); sun.rotation_euler = Vector((-.434084, .694680, .573576)).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(sun); lamps = []
for l in json.load(open(R + f"world/lights/{A}.json"))["lights"]:
    d = bpy.data.lights.new("L", dict(point="POINT", spot="SPOT", rect="AREA")[l["type"]]); d.energy = l["lumens"] * 6e-4; d.use_temperature = True; d.temperature = l["kelvin"]
    if l["type"] == "rect": d.shape = "RECTANGLE"; d.size, d.size_y = l["size"]
    else: d.shadow_soft_size = l.get("radius", .05)
    o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = l["pos"]; o.rotation_euler = Vector(l["dir"]).to_track_quat("-Z", "Y").to_euler(); lamps.append(o)
sc.render.engine = "CYCLES"; cy = sc.cycles; pr = bpy.context.preferences.addons["cycles"].preferences; pr.compute_device_type = "OPTIX"; pr.get_devices(); [setattr(d, "use", d.type == "OPTIX") for d in pr.devices]; cy.device = "GPU"; cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.max_bounces = 16; cy.diffuse_bounces = 12; cy.transparent_max_bounces = 24; cy.sample_clamp_indirect = 40; cy.use_denoising = True; cy.denoiser = "OPENIMAGEDENOISE"; sc.render.use_persistent_data = True
r = sc.render; r.resolution_x, r.resolution_y, r.resolution_percentage = W, W * 9 // 16, 100; r.image_settings.file_format = "OPEN_EXR"; r.image_settings.color_depth = "32"
c = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(c); sc.camera = c; c.data.clip_start = .02; c.data.clip_end = 5000
print("BY scene ready", n, "town objects", len(bpy.data.objects), "in all", round(time.time() - t0), "s", flush=True)
if "probe" in opt:      # what stands between the floor and the sun
    M = Matrix(json.load(open(R + "world/src/TOWN/shells.json"))[sh]["matrix_uvw_to_film"]); D = Vector((-.434084, .694680, .573576)); dg = bpy.context.evaluated_depsgraph_get(); print("BY sun in shop axes u v w", [round(x, 2) for x in M.to_3x3().inverted() @ D])
    for u in (2., 4., 5.5, 7.2, 9., 11.):
        for v in (.6, 1.5, 2.5, 3.5):
            q = M @ Vector((u, v, .3)); names = []
            for _ in range(8):
                ok, loc, no, fi, ob, _m = sc.ray_cast(dg, q, D, distance=300)
                if not ok: break
                ma = ob.data.materials[ob.data.polygons[fi].material_index].name if ob.type == "MESH" and ob.data.materials else "?"; q = loc + D * .002; loc = M.inverted() @ loc
                if ma != "pane": names.append(f"{ob.name}/{ma}@{loc.x:.1f},{loc.y:.1f},{loc.z:.1f}"); break
            print("BY", u, v, names or "SUN", flush=True)
    sys.exit(0)
for part, on in (("day", True), ("lamp", False)):
    sun.hide_render = not on; bg.inputs[1].default_value = 1. if on else 0.
    for o in lamps: o.hide_render = on
    for s in J["shots"]:
        if s["name"].startswith("w_") or (only and s["name"] not in only) or (part == "lamp" and "nolamp" in opt): continue
        f, u = Vector(s["fwd"]).normalized(), Vector(s["up"]); x = f.cross(u).normalized(); y = x.cross(f); c.matrix_world = Matrix.Translation(s["pos"]) @ Matrix((x, y, -f)).transposed().to_4x4(); c.data.angle_x = math.radians(s["hfov"])
        r.filepath = f"{O}{s['name']}_{part}.exr"; bpy.ops.render.render(write_still=True); print("BY", s["name"], part, round(time.time() - t0), "s", flush=True)
