"""small things in front of the house: number, bins, pots, boots, hose, mat, fence on the right"""
import bpy, bmesh, math, numpy as np, sys
from mathutils import Matrix, Vector
sys.path.insert(0, "C:/Backyard/world/src/SHOPS"); import bring, uemat, plan
bring.M.update(f_bin=("ov", "f2b9e0a9c402491d84d124b6898854c3", 1.08, "h", {}), f_bin2=("ov", "576e6bcadb764bb5ad91bf48d93a95a5", 1.06, "h", {}), f_pot=("ph", "planter_pot_clay", 0, "r", {}), f_boots=("ph", "rubber_boots", 0, "r", dict(only="dirty_l_LOD0|dirt_r_LOD0")), f_can=("ph", "watering_can_metal_01", 0, "r", {}), f_hose1=("ph", "garden_hose_wall_mounted_01", 0, "r", dict(only="garden_hose")), f_plant=("ph", "potted_plant_02", 0, "r", {}))
NR = "27"
def run(C, K, conf):
    cnt = {}
    def put(key, x, y, z=None, rz=0, s=1., col=1, name=None, rx=0):
        z = float(plan.z(x, y)) if z is None else z
        for m in bring.get(key):
            n = name or key[2:].rstrip("1"); cnt[n] = cnt.get(n, 0) + 1; o = bpy.data.objects.new(f"FRONT_{n}_{cnt[n]}", m); C.objects.link(o); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Scale(s, 4); o["ue_col"] = col; o["solo"] = 1
    for m in ("f_bin", "f_bin2", "f_pot", "f_boots", "f_can", "f_hose1", "f_plant"): q = bring.get(m); print(m, [tuple(round(v, 2) for v in o.dimensions) if hasattr(o, "dimensions") else [round(max(v.co[i] for v in o.vertices) - min(v.co[i] for v in o.vertices), 2) for i in range(3)] for o in q])
    zs = -.150; import json
    for q in bring.get("f_boots"):
        for m in q.materials: d = json.loads(m["tile"]); d["tint"] = [.16, .22, .13]; m["tile"] = json.dumps(d)
    for k, f in (("f_bin", "bin_a.png"), ("f_bin2", "bin_b.png")):                       # cleaned pictures, see bintex.py
        for q in bring.get(k):
            for m in q.materials:
                d = json.loads(m["tile"]); old = d.get("base"); d["base"] = conf.OUT + "/" + f; m["tile"] = json.dumps(d); im = bpy.data.images.load(d["base"], check_existing=True)
                for n in m.node_tree.nodes:
                    if n.type == "TEX_IMAGE" and n.image and "_base" in n.image.filepath: n.image = im
    for q in bring.get("f_bin"):                                                       # a crumb of the scan hangs in the air inside the wheel arch
        b = bmesh.new(); b.from_mesh(q); b.verts.ensure_lookup_table(); nv = len(b.verts)   # parts by PLACE, not by link: the scan has double points along every seam of its picture layout, by link each small patch of the layout was a "crumb" and 566 holes came into the bin (fault 84)
        co = np.round(np.array([v.co for v in b.verts]) * 1e5).astype(np.int64); _, w_ = np.unique(co, axis=0, return_inverse=True); w_ = w_.reshape(-1); up = np.arange(w_.max() + 1)
        def root(a):
            while up[a] != a: up[a] = up[up[a]]; a = up[a]
            return a
        for e in b.edges:
            r1, r2 = root(w_[e.verts[0].index]), root(w_[e.verts[1].index])
            if r1 != r2: up[r1] = r2
        ro = np.array([root(a) for a in w_]); id_, n_ = np.unique(ro, return_counts=True); bad = set(id_[n_ < 200].tolist()); L_ = [v for v in b.verts if int(ro[v.index]) in bad]
        assert len(L_) < .01 * nv, ("bin: too much would go", len(L_), nv)
        bmesh.ops.delete(b, geom=L_, context="VERTS"); b.to_mesh(q); b.free(); print("bin: crumbs taken away", len(bad), "of", len(id_), "parts, points", len(L_), "of", nv)
    put("f_bin", 2.72, -9.86, -.236, 4); put("f_bin2", 3.42, -9.84, -.232, -7)
    put("f_pot", .22, -9.72, zs, 20, 1.0); put("f_pot", 2.18, -10.62, zs, 100, .82); put("f_boots", 2.14, -9.62, zs, 190, col=0); put("f_can", .22, -10.10, zs, 60, col=0)
    put("f_hose1", -5.624, -7.55, .98, -90, col=0)       # the asset hangs on a wall at its +y side; its second object "Cable" is another hose
    # ------------------------------------------------ what people leave at a front door (from the photos: checks/HOUSE/photo_vs1.jpg)
    bring.M.setdefault("fr_bench", ("ph", "painted_wooden_bench", 0, "r", {})); bring.M.setdefault("fr_gnome", ("ph", "garden_gnome", 0, "r", {}))
    from mathutils.bvhtree import BVHTree
    def top(x, y, names, z=3.):                                                    # height of what stands there
        best = -9
        for o in C.objects:
            if o.type == "MESH" and o.name.startswith(names):
                t = BVHTree.FromPolygons([o.matrix_world @ v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]); h = t.ray_cast(Vector((x, y, z)), Vector((0, 0, -1)))[0]
                if h: best = max(best, h.z)
        return best
    def size(k): q = bring.get(k); a = np.array([v.co for m in q for v in m.vertices]); return a.min(0), a.max(0)
    for k in ("fr_bench", "fr_gnome", "f_pot", "fern_a", "fern_b", "broom", "gloves", "trowel", "h_box", "seed_tray"): print("size", k, *[np.round(v, 2) for v in size(k)])
    put("fr_bench", -.74, -9.80, None, 1.5, name="bench", col=2)
    b = top(-.45, -9.80, "FRONT_bench"); put("gloves", -.42, -9.82, b + .001, 35, name="gloves", col=0); put("trowel", -.66, -9.86, b + .001, 70, name="trowel", col=0); put("seed_tray", -1.05, -9.78, b + .001, 4, name="seedtray", col=0)
    put("h_box", 1.95, -9.60, zs, 7, .62, name="parcel", col=0); put("broom", .60, -9.50, zs, 12, name="broom", col=0, rx=-6)
    put("fern_a", .22, -9.72, zs + size("f_pot")[1][2] * .80, 40, .62, name="fern", col=0); put("fern_b", 2.18, -10.62, zs + size("f_pot")[1][2] * .82 * .80, 160, .55, name="fern", col=0)
    put("fr_gnome", -.30, -10.28, None, 38, .62, name="gnome", col=0)
    for q in bring.get("fr_gnome"):
        for m in q.materials: d = json.loads(m["tile"]); d["tint"] = [.55, .53, .48]; d["rough_add"] = .15; m["tile"] = json.dumps(d)          # years of rain and sun
    # louvred shutters beside the study window
    m = uemat.tile("FRONT_shutter", "fine_grained_wood", size=.9, tint=(.105, .135, .138), rough_mul=.85, var=.12); uemat.use_col(m); r = np.random.default_rng(27); a, b_, z0, z1 = conf.WS; W_, z0, z1 = .37, z0 - .045, z1 + conf.CAS - .02
    for i, x0 in enumerate((a - conf.CAS - .012 - W_, b_ + conf.CAS + .012)):
        b = bmesh.new(); cl = b.loops.layers.color.new("Col") if hasattr(b.loops.layers, "color") else None
        def slab(x, X, y, Y, z, Z, tilt=0., k=1., bev=.0025):
            n0 = len(b.verts); g = bmesh.ops.create_cube(b, size=1)["verts"]; ctr = Vector(((x + X) / 2, (y + Y) / 2, (z + Z) / 2)); R = Matrix.Rotation(tilt, 3, "X")
            for v in g: v.co = ctr + R @ Vector((v.co.x * (X - x), v.co.y * (Y - y), v.co.z * (Z - z)))
            f0 = {f for v in g for f in v.link_faces}; q = bmesh.ops.bevel(b, geom=list({e for v in g for e in v.link_edges}), offset=bev, segments=1, affect="EDGES")
            for f in f0 | set(q["faces"]):
                if f.is_valid:
                    for l in f.loops: h = np.clip((l.vert.co.z - z0) / .25, 0, 1); c = k * (.62 + .38 * h); l[cl] = (c * 1.04, c, c * (.90 + .10 * h), 1)
        Y0, Y1, st = .020, .052, .052
        slab(x0, x0 + st, Y0, Y1, z0, z1, k=r.uniform(.9, 1.05)); slab(x0 + W_ - st, x0 + W_, Y0, Y1, z0, z1, k=r.uniform(.9, 1.05)); mid = (z0 + z1) / 2 - .06
        for z, h in ((z0, .095), (mid, .06), (z1 - .065, .065)): slab(x0 + st, x0 + W_ - st, Y0 + .002, Y1 - .002, z, z + h, k=r.uniform(.88, 1.05))
        for u, v in ((z0 + .095, mid), (mid + .06, z1 - .065)):
            n = int((v - u) / .034)
            for j in range(n): z = u + (j + .5) * (v - u) / n; slab(x0 + st - .004, x0 + W_ - st + .004, .017, .055, z - .0028, z + .0028, tilt=math.radians(-48 + r.normal() * 1.2 + (14 if r.random() < .03 else 0)), k=r.uniform(.82, 1.08), bev=.0009)
        me = bpy.data.meshes.new(f"FRONT_shutter_{i}"); b.to_mesh(me); b.free(); o = bpy.data.objects.new(f"FRONT_shutter_{i}", me); me.materials.append(m); C.objects.link(o); o.matrix_world = Matrix(((-1, 0, 0, 0), (0, -1, 0, -9.4), (0, 0, 1, 0), (0, 0, 0, 1))); o["ue_col"] = 0; uemat.box_uv(o)
    # number
    c = bpy.data.curves.new("nr", "FONT"); c.body = NR; c.size = .17; c.extrude = .005; c.bevel_depth = .0012; c.space_character = 1.12; c.align_x = "CENTER"; o = bpy.data.objects.new("nr", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); q = bpy.data.objects.new("FRONT_number", me); C.objects.link(q); me.materials.clear(); me.materials.append(bpy.data.materials["FRONT_black"]); q.matrix_world = Matrix.Translation((1.965, -9.4 - .0085, 1.47)) @ Matrix.Rotation(math.radians(90), 4, "X"); q["ue_col"] = 0
    # coir mat
    m = uemat.tile("FRONT_mat_coir", "hessian_230", size=.35, tint=(.52, .36, .20), bump=1.6); b = bmesh.new(); bmesh.ops.create_cube(b, size=1); [setattr(v, "co", Vector((v.co.x * .72, v.co.y * .44, v.co.z * .016))) for v in b.verts]; bmesh.ops.bevel(b, geom=list(b.edges), offset=.005, segments=2, affect="EDGES"); me = bpy.data.meshes.new("FRONT_mat"); b.to_mesh(me); b.free(); o = bpy.data.objects.new("FRONT_mat", me); C.objects.link(o); me.materials.append(m); uemat.box_uv(o); o.matrix_world = Matrix.Translation((1.18, -9.83, zs + .008)) @ Matrix.Rotation(math.radians(2.5), 4, "Z"); o["ue_col"] = 0
    # right hand boundary: the garden fence goes on beside the house, one panel closes the gap to the front
    with bpy.data.libraries.load(conf.ROOT + "/scene/backyard-pov-scene/publish/YARD.blend") as (a, b): b.objects = ["YARD_fence_right"]
    f = b.objects[0]; f.parent = None; W = f.matrix_world.copy(); f.data = f.data.copy()
    def islands(me):
        n = len(me.vertices); p = np.arange(n); e = np.empty(len(me.edges) * 2, np.int64); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2)
        while True:
            m = np.minimum(p[e[:, 0]], p[e[:, 1]]); q = p.copy(); np.minimum.at(q, e[:, 0], m); np.minimum.at(q, e[:, 1], m); q = q[q]
            if (q == p).all(): return p
            p = q
    co = np.empty(len(f.data.vertices) * 3); f.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3) @ np.array(W.to_3x3()).T + np.array(W.translation); isl = islands(f.data); u, inv = np.unique(isl, return_inverse=True); lo = np.full((len(u), 3), 1e9); hi = -lo; np.minimum.at(lo, inv, co); np.maximum.at(hi, inv, co); mid = (lo + hi) / 2; print("fence pieces", len(u))
    tall = np.nonzero(hi[:, 2] - lo[:, 2] > 1.2)[0]; tall = tall[np.argsort(mid[tall, 1])]; dx = np.zeros(len(u)); dx[tall] = np.where(np.arange(len(tall)) % 2, -.0055, -.0075); Wi = W.inverted().to_3x3()       # boards: all of them onto their rails, neighbours 2 mm apart (they overlap and flickered)
    q = np.zeros((len(co), 3)); q[:, 0] = np.where((hi[:, 0] - lo[:, 0] < .06), dx, 0)[inv]; f.data.vertices.foreach_get("co", (w_ := np.empty(len(co) * 3))); f.data.vertices.foreach_set("co", (w_.reshape(-1, 3) + q @ np.array(Wi).T).ravel()); f.data.update(); print("boards moved", int((q[:, 0] != 0).sum()))
    def part(name, keep, M):
        me = f.data.copy(); me.transform(W); b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[v for v in b.verts if not keep[inv[v.index]]], context="VERTS"); b.to_mesh(me); b.free(); me.transform(M); me.name = name; o = bpy.data.objects.new(name, me); C.objects.link(o); print(name, len(me.polygons)); return o
    part("FRONT_fence_right", (mid[:, 1] > 6.9) & (mid[:, 1] < 16.15), Matrix.Translation((0, -16.35, 0)))
    part("FRONT_fence_gap", (mid[:, 1] > 3.02) & (mid[:, 1] < 3.62) & (hi[:, 2] - lo[:, 2] > 1.2), Matrix.Translation((7.72, -9.28, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Translation((-7.92, -3.32, 0)))
    r_ = (lo[:, 1] < 9.5) & (hi[:, 1] > 9.5) & (hi[:, 1] - lo[:, 1] > 2) & (hi[:, 2] - lo[:, 2] < .2); assert r_.sum() == 3, r_.sum()       # the gap panel has three rails behind it too (its boards hung in the air)
    o = part("FRONT_fence_gap_rails", r_, Matrix.Identity(4)); b = bmesh.new(); b.from_mesh(o.data); [bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=(0, y_, 0), plane_no=(0, s_, 0), clear_outer=True) for y_, s_ in ((9.0, -1), (9.64, 1))]; b.to_mesh(o.data); b.free(); o.data.transform(Matrix.Translation((7.355, -9.327, 0)) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Translation((-7.985, -9.0, 0))); l_, h_ = ([f_(v.co[i] for v in o.data.vertices) for i in range(3)] for f_ in (min, max)); print("gap rails", [round(x, 3) for x in l_ + h_])
    # ground between the right-hand wall, the fence and the neighbour's lawn (nobody else's: without it there is a hole beside the boards)
    PHT = conf.ROOT + "/assets/ph/leafy_grass/leafy_grass_"; m = uemat.tile("FRONT_soil", files=dict(base=PHT + "Diffuse_2k.jpg", orm=PHT + "arm_2k.jpg", n=PHT + "nor_dx_2k.jpg"), size=1.7, tint=(.30, .36, .34), bump=1.3)
    xs = np.linspace(7.36, 8.25, 15); ys = np.linspace(-9.50, -.08, 120); q = np.random.default_rng(5); b = bmesh.new(); g_ = [[b.verts.new((x, y, -.276 + (0 if i in (0, 14) or j in (0, 119) else .012 * math.sin(3.1 * y + 5 * x) + q.normal() * .004) - .010 * (i == 14))) for i, x in enumerate(xs)] for j, y in enumerate(ys)]
    for j in range(119):
        for i in range(14): b.faces.new((g_[j][i], g_[j][i + 1], g_[j + 1][i + 1], g_[j + 1][i]))
    me = bpy.data.meshes.new("FRONT_soil"); b.to_mesh(me); b.free(); o = bpy.data.objects.new("FRONT_soil", me); me.materials.append(m); C.objects.link(o); [setattr(f_, "use_smooth", True) for f_ in me.polygons]; uemat.box_uv(o)
    bpy.data.objects.remove(f)
