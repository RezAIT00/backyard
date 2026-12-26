"""packshot.py  photographs of my own goods for the posters: transparent ground, studio light -> tex/SHOT_*.png.   ./bl.sh - ../../world/src/SHOPS/packshot.py -- [names]"""
import sys; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from packs import *; import bring, bpy, math, random; from mathutils import Matrix, Vector; from mathutils.bvhtree import BVHTree
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; rr = random.Random(5); a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"] if "--" in sys.argv else []
#      name: ([(package or model, x, y, turn, lean, scale)], drops)
SHOT = dict(cola=([("soda_cola", -.035, 0, 8, 0, 1), ("sod_cola", .070, -.085, -14, 0, 1)], 1),
            dew=([("dew_powder", -.04, .02, 20, 0, 1), ("dew_liq", .135, -.045, -8, 0, 1)], 0),
            oj=([("oj_carton", -.03, .03, 24, 0, 1), ("ms_orange", .062, -.06, 40, 0, 1), ("ms_orange", -.004, -.095, 160, 0, .93)], 0),
            coffee=([("mor_can", -.05, .03, 12, 0, 1), ("cof_bag", .085, .045, -14, 0, 1)], 0))
def drops(o, n):
    """cold: beads of water, denser low down"""
    me = o.data; M = o.matrix_world; t = BVHTree.FromPolygons([tuple(M @ v.co) for v in me.vertices], [tuple(p.vertices) for p in me.polygons]); c = [M @ Vector(q) for q in o.bound_box]; lo = Vector([min(q[i] for q in c) for i in range(3)]); hi = Vector([max(q[i] for q in c) for i in range(3)]); b = B(); g = clear(); k = 0
    while k < n:
        p = Vector((rr.uniform(lo.x, hi.x), lo.y - .3, lo.z + (hi.z - lo.z) * rr.random() ** 1.15)); h, nn, _, _ = t.ray_cast(p, Vector((0, 1, 0)), 1)
        k += 1
        if h is None or nn.y > -.15: continue
        q = min(.0045, .0009 + rr.expovariate(1 / .0009)); b.lathe([(q, 0), (q * .93, q * .24), (q * .7, q * .44), (q * .35, q * .56), (0, q * .6)], g, loc=tuple(h), rot=tuple(math.degrees(x) for x in nn.to_track_quat("Z", "Y").to_euler()), seg=14)
    d = bpy.data.objects.new("drops", b.mesh("drops")); sc.collection.objects.link(d); return d
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens = 100; cam.data.sensor_width = 36; w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.9, .95, 1, 1); bg.inputs[1].default_value = .55
for loc, e, s in (((-.9, -.9, 1.1), 26, .5), ((1.0, -.5, .5), 12, .25), ((.1, .9, 1.0), 16, .6)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = e; l.data.size = s; l.location = loc; l.rotation_euler = (Vector((0, 0, .12)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.render.image_settings.color_mode = "RGBA"
for n, (L, wet) in SHOT.items():
    if a and n not in a: continue
    O = []
    for k, x, y, tz, ln, s in L:
        for me in (bring.get(k) if k.startswith("ms_") else pk(k, 0)):
            me = me if hasattr(me, "polygons") else me.data; o = bpy.data.objects.new(k, me); sc.collection.objects.link(o); z0 = min(v.co.z for v in me.vertices); o.matrix_world = Matrix.Translation((x, y, -z0 * s)) @ Matrix.Rotation(math.radians(tz), 4, "Z") @ Matrix.Rotation(math.radians(ln), 4, "X") @ Matrix.Scale(s, 4); O.append(o)
    bpy.context.view_layer.update(); D = [drops(o, 900 if "soda" in o.name else 420) for o in O] if wet else []; bpy.context.view_layer.update()
    C = [o.matrix_world @ Vector(q) for o in O for q in o.bound_box]; lo = Vector([min(q[i] for q in C) for i in range(3)]); hi = Vector([max(q[i] for q in C) for i in range(3)]); mid = (lo + hi) / 2; W, H = hi.x - lo.x, hi.z - lo.z; asp = W / H * 1.02; h_ = 1100; w_ = int(min(1100, max(500, h_ * asp * 1.10))); d = max(H * 1.32 / (36 / 100 * h_ / max(w_, h_)), W * 1.20 / (36 / 100 * w_ / max(w_, h_)))
    cam.location = mid + Vector((0, -d * math.cos(math.radians(7)), d * math.sin(math.radians(7)))); cam.rotation_euler = (mid - cam.location).to_track_quat("-Z", "Y").to_euler(); bring.render(f"{TEX}SHOT_{n}.png", w_, h_, 160); print("BY shot", n, w_, h_)
    [bpy.data.objects.remove(o) for o in O + D]
