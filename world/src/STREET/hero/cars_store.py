"""./bl.sh - ../../world/src/STREET/hero/cars_store.py [car ...]   -> world/blend/HS_CARS.blend, collection HS_CARS (parked cars on Main Street in front of the grocer). Places agreed with TOWN; wheels stand on WORLD's own road mesh (geo_STORE.npz)
C:/Python314/python.exe cars_store.py places     only prints where the wheels stand"""
import sys, os, time, importlib; sys.path.insert(0, "C:/Backyard/world/src/STREET/hero"); from carkit import *
KERB = 5.3                                                                      # kerb line, metres from the middle of the road
# name, module, along the patch (u), side (1 south, -1 north), gap tyre to kerb, crooked (degrees), collision
CARS = [("sedan60", "cars_sedan60", 8.24, 1, .21, .9), ("sedan80", "cars_sedan80", 14.55, -1, .27, -.6), ("van", "cars_van", 27.10, -1, .19, .4), ("pickup", "cars_pickup", 52.45, 1, .24, -.5)]
_g = np.load(ROOT + "/world/src/WORLD/hero/geo_STORE.npz"); _T = np.concatenate([_g[k][_g[k.replace("|P", "|I")]] for k in _g.files if k.endswith("|P") and k.startswith(("HS_road", "HS_kerb"))]); _U = np.concatenate([_g[k.replace("|P", "|U")] for k in _g.files if k.endswith("|P") and k.startswith("HS_road")]); _X = np.concatenate([_g[k][_g[k.replace("|P", "|I")].ravel()] for k in _g.files if k.endswith("|P") and k.startswith("HS_road")]); UV = np.linalg.lstsq(np.c_[_U, np.ones(len(_U))], _X[:, :2], rcond=None)[0]
xy = lambda u, v: np.array([u, v + 11., 1.]) @ UV; HEAD = math.atan2(-UV[0, 1], -UV[0, 0])       # u runs west; the south side drives east
_CELL = {}
def _tile(x, y):
    """the triangles that touch the metre square of x, y, looked up once per square"""
    q = (math.floor(x), math.floor(y))
    if q not in _CELL: lo, hi = _T[:, :, :2].min(1), _T[:, :, :2].max(1); k = (lo[:, 0] <= q[0] + 1) & (hi[:, 0] >= q[0]) & (lo[:, 1] <= q[1] + 1) & (hi[:, 1] >= q[1]); _CELL[q] = _T[k]
    t = _CELL[q]; return t[:, 0], t[:, 1], t[:, 2]
def road(x, y):
    """height of WORLD's road or gutter under x, y (highest triangle)"""
    a, b, c = _tile(x, y); k = (np.minimum(np.minimum(a, b), c)[:, 0] <= x) & (np.maximum(np.maximum(a, b), c)[:, 0] >= x) & (np.minimum(np.minimum(a, b), c)[:, 1] <= y) & (np.maximum(np.maximum(a, b), c)[:, 1] >= y); a, b, c = a[k], b[k], c[k]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); d = np.where(np.abs(d) < 1e-12, 1e-12, d); l = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; m = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; o = (l > -1e-6) & (m > -1e-6) & (l + m < 1 + 1e-6)
    return float((l * a[:, 2] + m * b[:, 2] + (1 - l - m) * c[:, 2])[o].max()) if o.any() else float(plan.surface(x, y))        # outside the patch: the plain road
def place(u, side, gap, crook, WH, W=.20):
    """frame of the car and the rest of the unevenness for each wheel (springs)"""
    half = max(abs(a) for a, _ in WH) + W / 2 + .012; v = side * (KERB - gap - half); a = HEAD + math.pi / 2 + (0 if side > 0 else math.pi) + math.radians(crook); c = xy(u, v); ca, sa = math.cos(a), math.sin(a); P = np.array([[(lambda q: road(c[0] + ca * q[0] - sa * q[1], c[1] + sa * q[0] + ca * q[1]))((px + dx, py + dy)) for dx in (-.07, 0, .07) for dy in (-.07, 0, .07)] for px, py in WH]).mean(1)
    k = np.linalg.lstsq(np.array([[x, y, 1] for x, y in WH]), P, rcond=None)[0]; n = nrm(np.array([-k[0], -k[1], 1])); fw = nrm(np.array([0, 1, 0]) - n * n[1]); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(fw, n), fw, n; return trans(c[0], c[1], k[2] - .0190) @ rotz(a) @ M, P - np.array([[x, y, 1] for x, y in WH]) @ k, P
if __name__ == "__main__":
    A_ = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]; T0 = time.time(); say = lambda *a: print("BY", *a, f"{time.time() - T0:.0f}s", flush=True)
    if A_ == ["places"]:
        for n, mod, u, sd, gap, cr in CARS: WH = importlib.import_module(mod).WH0; M, dz, P = place(u, sd, gap, cr, WH); print(n, M[:3, 3].round(3), "road", P.round(4), "springs mm", (dz * 1000).round(1), "tilt", round(math.degrees(math.acos(M[2, 2])), 2))
        sys.exit()
    import bpy, mats, uemat as U; from mathutils import Matrix
    bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.data.collections.new("HS_CARS"); bpy.context.scene.collection.children.link(COL); MT = mats.make(); from cars_mats import car_mats; car_mats(MT, U, mats, ROOT)
    def text(m, items, shear=.0):
        for M, s, x, y, z, size, col, mt in items:
            cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size * 1.38; cu.extrude = .003; cu.bevel_depth = .0012; cu.bevel_resolution = 1; cu.resolution_u = 6; cu.shear = shear; cu.space_character = 1.12; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); nn = np.array([q.normal[:] for q in me.loop_triangles]); P = v[t][..., [0, 2, 1]] * [1, -1, 1]; nr = nn[:, [0, 2, 1]] * [1, -1, 1]
            with m.at(M=M @ trans(x, y - .004, z)): m.quads(P, mt, col, out=nr)
            bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(cu)
    def add(name, m, M, **k):
        "leaves" in name or k.setdefault("ue_prec", 8)          # points on 1/256 cm, see hero/build.py
        if m.q or m.t: me = m.mesh("HS_CARS_" + name, MT); o = bpy.data.objects.new("HS_CARS_" + name, me); COL.objects.link(o); o.matrix_world = Matrix(np.eye(4) if M is None else M); o["solo"] = 1; [o.__setitem__(a, b) for a, b in k.items()]; say(name, m.tris(), "triangles")
    for n, mod, u, sd, gap, cr in CARS:
        if A_ and n not in A_: continue
        Y = importlib.import_module(mod); M, dz, P = place(u, sd, gap, cr, Y.WH0); s = Y.make(text, dz); say(n, "at", M[:3, 3].round(3), "road", P.round(3), "springs mm", (dz * 1000).round(1)); add(n, s.m, M, ue_col=2); add(n + "_glass", s.G, M, ue_col=0, ue_shadow=0); add(n + "_leaves", s.L, M, ue_col=0)
        D, r = MB(34), np.random.default_rng(s.seed)                              # crumbs of dry mud from the wheel arches, leaves caught by the tyres
        for wx, wy in s.WH:
            Q = (M @ np.stack([wx + r.normal(0, .13, 46), wy + r.normal(.20, .20, 46), np.zeros(46), np.ones(46)]))[:3].T; Q[:, 2] = [road(x, y) for x, y in Q[:, :2]]; [lumps(D, [q], np.minimum(r.lognormal(-5.7, .5), .013), "clod", (.205, .160, .108), None) for q in Q]
        L = []
        for wx, wy in s.WH:
            for _ in range(3): q = M @ np.array([wx + r.normal(0, .09), wy + r.choice([-1, 1]) * (s.R * .75 + abs(r.normal(0, .05))), 0, 1]); L.append((q[0], q[1], road(q[0], q[1]) + .002))
        litter(D, L, (.02, .05), flat=.4, ground=np.vectorize(road)); add(n + "_ground", D, None, ue_col=0)
    bpy.data.orphans_purge(do_recursive=True); F_ = ROOT + "/world/blend/HS_CARS.blend"; bpy.ops.wm.save_as_mainfile(filepath=F_ + ".new.blend", compress=False)
    for _ in range(60):
        try: os.replace(F_ + ".new.blend", F_); break
        except OSError: time.sleep(1)
    say("saved", len(COL.objects), "objects")
