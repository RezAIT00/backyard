"""quick Cycles look at a shop: bl.sh world/blend/AREA.blend look.py AREA shell expo name:u,v,w,yaw,pitch[,hfov] ...   yaw 0 = into the shop, 90 = to the right"""
import bpy, sys, os, json, math; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import bring; from mathutils import Matrix, Vector
a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; A, sh, ex = a[0], a[1], float(a[2]); R = bring.ROOT; W = Matrix(json.load(open(R + "/world/src/TOWN/shells.json"))[sh]["matrix_uvw_to_film"]) if sh != "-" else Matrix(); sc = bpy.context.scene; J = json.load(open(R + "/world/src/TOWN/shells.json")).get(sh)
if A + "_COLLIDER" in bpy.data.objects: bpy.data.objects[A + "_COLLIDER"].hide_render = True
f = f"{R}/world/lights/{A}.json"
for i, l in enumerate(json.load(open(f))["lights"] if os.path.exists(f) else []):
    d = bpy.data.lights.new("L", dict(point="POINT", spot="SPOT", rect="AREA")[l["type"]]); d.energy = l["lumens"] * 6e-4 * l.get("boost", 1); d.use_temperature = True; d.temperature = l["kelvin"]
    if l["type"] == "rect": d.shape = "RECTANGLE"; d.size, d.size_y = l["size"]
    else: d.shadow_soft_size = l.get("radius", .05)
    if l["type"] == "spot": d.spot_size = math.radians(l["cone"])
    o = bpy.data.objects.new("L", d); sc.collection.objects.link(o); o.location = l["pos"]; o.rotation_euler = Vector(l["dir"]).to_track_quat("-Z", "Y").to_euler()
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.72, .85, 1, 1); bg.inputs[1].default_value = 3.; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 60; l.data.angle = .01; l.data.color = (1, .93, .82); sc.collection.objects.link(l); l.rotation_euler = Vector((.45, -.75, -.61)).to_track_quat("-Z", "Y").to_euler()
if J:      # rough street: solid front with the glass left open, ground, a sunlit wall opposite
    import numpy as np; from kit import B; import uemat
    b = B(); g = uemat.flat("gr", (.3, .29, .27), .9); wd, dp = J["width"], J["depth"]; T = J["front"]["transom"][1]; H = J["interior"]["w"][1]; sr = J["front"]["stall_riser"]
    b.box((60, 30, .1), (wd / 2, -15, -.08), g); b.box((60, .5, 9), (wd / 2, -22, 4.5), uemat.flat("wl", (.5, .4, .32), .9)); b.box((wd + 1, .24, 3), (wd / 2, 0, T + 1.5), g); [b.box((.75, .5, 5), (x, .0, 2.5), g) for x in (.1, wd - .1)]; b.box((wd, dp, .1), (wd / 2, dp / 2, H + .1), g); [b.box((.2, dp, H), (x, dp / 2, H / 2), g) for x in (.15, wd - .15)]
    P = [q for q in J["front"]["line"] if q["kind"] == "glass"]
    for q in P: p0, p1 = Vector(q["a"]), Vector(q["b"]); m = (p0 + p1) / 2; L = (p1 - p0).length; an = math.degrees(math.atan2(p1.y - p0.y, p1.x - p0.x)); b.box((L, .06, sr), (m.x, m.y + .03, sr / 2), g, rot=an); b.box((L, .06, .1), (m.x, m.y + .03, 2.67), g, rot=an)
    rw = J.get("rear_window"); x0, x1 = (rw["u"] - rw["width"] / 2, rw["u"] + rw["width"] / 2) if rw else (1, 1); [b.box((s1 - s0, .2, z1 - z0), ((s0 + s1) / 2, dp - .1, (z0 + z1) / 2), g) for s0, s1, z0, z1 in ((0, x0, 0, H), (x1, wd, 0, H), (x0, x1, 0, .9), (x0, x1, 2.6, H))]
    o = bpy.data.objects.new("front", b.mesh("front")); sc.collection.objects.link(o); o.matrix_world = W
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.clip_start = .02; sc.view_settings.exposure = ex; sc.cycles.max_bounces = 8; sc.view_settings.view_transform = "AgX"; W0, H0 = 1600, 900; spp = int(os.environ.get("SPP", 64))
for s in a[3:]:
    n, q = s.split(":"); q = [float(x) for x in q.split(",")]; u, v, z, yaw, pit = q[:5]; y, p = math.radians(yaw), math.radians(pit); d = Vector((math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p))); cam.location = W @ Vector((u, v, z)); cam.rotation_euler = (W.to_3x3() @ d).to_track_quat("-Z", "Y").to_euler(); cam.data.angle = math.radians(q[5] if len(q) > 5 else 78); bring.render(f"{R}/checks/SHOPS/{A}_{n}.jpg", W0, H0, spp)
