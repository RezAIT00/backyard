"""Area HALL: corridor behind the living room, entry hall with front door and stairs, study, laundry cupboard. Built with the film's own SHELL and DOOR parts.
./bl.sh - ../../world/src/HALL/build.py [nofurn]      -> world/blend/HALL.blend, world/src/HALL/doors.json"""
import bpy, bmesh, sys, os, math, json, time, numpy as np
from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); bpy.ops.wm.read_factory_settings(use_empty=True)
import shellkit as K; from shellkit import kit, mats, ROOT, ASSETS; from kit import MB, box, flat, sweep, lathe, solid; sys.path.insert(0, ROOT + "/unreal/tools"); import uemat
T0 = time.time(); mats.make(); C = bpy.data.collections.new("HALL"); sc = bpy.context.scene; sc.collection.children.link(C); sc["dens"] = 620
X0, Y0 = -3.6, -5.66; HX0, HX1, HY0, HY1, HZ = -.75, .35, -8.30, -5.78, 2.42; EX0, SX0, SX1, EX1, FY = .47, 2.20, 2.30, 3.10, -9.24; SE = -.87      # corridor; entry hall west side, stair string, stair wall; inside of the front wall; study's corridor wall
FD = 1.2; OPY = (-8.04, -6.66); SDY = (-7.60, -6.74); ED = (-.595, .195); WS = (-2.2, 1.70, .62, 2.05); WT = (2.70, .56, 1.30, 2.05); STY, STZ, N_ST = -8.72, .1943, 14; TR = (HY1 - STY) / (N_ST - 1); UPZ = STZ * N_ST; roofz = lambda y: 5.0 - abs(y + 4.5) * .3854 - .10
T, DP, W, CE = "SHELL_trim", "SHELL_doorpaint", "SHELL_wall_hall", "SHELL_ceil"
def named(o, n): o.name = n; o.data.name = n; return o
def fin(mb, n, a=40): return named(mb.obj(C, a), n)
def sheet(n, *a, mat=W, **k): return named(K.sheet(n, C, mat, *a, **k), "HALL_" + n)
G = .014; win = lambda w: (w[0] - w[1] / 2 - G, w[0] + w[1] / 2 + G, w[2] - G, w[3] + G); fdh = (FD - .490, FD + .490, -.2, 2.065); wsh, wth = win(WS), win(WT)
# ---------------------------------------------------------------- walls and ceilings
dl = (SDY[0] - .0195, SDY[1] + .0195, -.2, 2.045); op = (OPY[0] - .012, OPY[1] + .012, -.2, 2.062); hh = (-.712, .312, -.2, 2.062); de = (*ED, -.2, 2.045); st_hole = (SX1, EX1, -8.25, HY1 + .02)
sheet("wall_left", 0, HX0, 1, HY0 - .01, HY1 + .01, -.01, HZ + .01, [dl], 201, tz1=2.55); sheet("wall_right", 0, HX1, -1, HY0 - .01, HY1 + .01, -.01, HZ + .01, [op], 202, tz1=2.55); sheet("wall_end", 1, HY0, 1, HX0 - .01, HX1 + .01, -.01, HZ + .01, [de], 203, tz1=2.55); sheet("wall_near", 1, HY1, -1, HX0 - .01, HX1 + .01, -.01, HZ + .01, [hh], 204, tz1=2.55)
sheet("ceil", 2, HZ, -1, HX0 - .01, HX1 + .01, HY0 - .01, HY1 + .01, (), 205, mat=CE, joints=())
sheet("entry_west", 0, EX0, 1, FY - .01, HY1 + .01, -.01, HZ + .01, [op], 211, tz1=2.55); sheet("entry_north", 1, HY1, -1, EX0 - .01, SX0 + .02, -.01, HZ + .01, (), 212, tz1=2.55); sheet("entry_front", 1, FY, 1, EX0 - .01, EX1 + .01, -.01, HZ + .01, [fdh, wth], 213, tz1=2.55); sheet("entry_ceil", 2, HZ, -1, EX0 - .01, EX1 + .01, FY - .01, HY1 + .01, [st_hole], 214, mat=CE, joints=())
over = [(-5.755, -4.90, -.2, 2.60)]      # the upper landing lies over the film room: nothing of the stairwell may hang down into it
sheet("stair_wall", 0, EX1, -1, FY - .01, -4.94, -.01, 4.9, over, 215, tz1=2.55); sheet("stair_side", 0, SX0, -1, -7.20, HY1 + .01, -.01, HZ + .01, (), 216, tz1=2.55); sheet("stair_in", 0, SX1, 1, -7.20, -4.94, -.01, 4.9, over, 217, tz1=2.55); sheet("stair_in_top", 0, SX1, 1, -8.26, -7.20, HZ, 4.9, (), 218, tz1=2.55); sheet("stair_front_top", 1, -8.25, 1, SX1 - .01, EX1 + .01, HZ, 4.9, (), 219, tz1=2.55); sheet("stair_top", 1, -4.95, -1, SX1 - .01, EX1 + .01, UPZ, 4.95, [(2.36, 3.04, UPZ - .1, UPZ + 1.93)], 220, tz1=2.55)
sl = MB("stair_slope"); sl.add([(SX1 - .02, -8.3, roofz(-8.3)), (EX1 + .02, -8.3, roofz(-8.3)), (EX1 + .02, -4.9, roofz(-4.9)), (SX1 - .02, -4.9, roofz(-4.9))], [(0, 3, 2, 1)], [[(0, 0), (0, 1), (1, 1), (1, 0)]], T); fin(sl, "HALL_stair_slope"); wc = MB('wallcap'); box(wc, SX0 - .002, SX1 + .002, -7.204, -7.186, 0, HZ + .005, T, .002); fin(wc, 'HALL_wallcap')
sheet("study_west", 0, X0, 1, FY - .01, HY1 + .01, -.01, HZ + .01, (), 231, tz1=2.55); sheet("study_north", 1, HY1, -1, X0 - .01, SE + .01, -.01, HZ + .01, (), 232, tz1=2.55); sheet("study_front", 1, FY, 1, X0 - .01, SE + .01, -.01, HZ + .01, [wsh], 233, tz1=2.55); sheet("study_east", 0, SE, -1, FY - .01, HY1 + .01, -.01, HZ + .01, [dl], 234, tz1=2.55); sheet("study_ceil", 2, HZ, -1, X0 - .01, SE + .01, FY - .01, HY1 + .01, (), 235, mat=CE, joints=(-7.0, -8.22))
LY = -8.42; sheet("laundry_west", 0, HX0, 1, FY - .01, LY + .01, -.01, HZ + .01, (), 241, tz1=2.55); sheet("laundry_east", 0, HX1, -1, FY - .01, LY + .01, -.01, HZ + .01, (), 242, tz1=2.55); sheet("laundry_front", 1, FY, 1, HX0 - .01, HX1 + .01, -.01, HZ + .01, (), 243, tz1=2.55); sheet("laundry_door", 1, LY, -1, HX0 - .01, HX1 + .01, -.01, HZ + .01, [de], 244, tz1=2.55); sheet("laundry_ceil", 2, HZ, -1, HX0 - .01, HX1 + .01, FY - .01, LY + .01, (), 245, mat=CE, joints=())
# solid cores between the painted sheets: nothing shines through, and you walk into something thick
RW = uemat.flat("HALL_wood_rough", (.25, .19, .13), rough=.85); co = MB("core"); core = K.core
core(co, 0, HX1 + .012, EX0 - .012, FY - .1, HY1 + .01, -.12, HZ + .1, [op]); core(co, 0, SE + .012, HX0 - .012, FY - .1, HY1 + .01, -.12, HZ + .1, [dl]); core(co, 1, LY + .012, HY0 - .012, HX0 - .1, HX1 + .1, -.12, HZ + .1, [de]); core(co, 0, EX1 + .014, EX1 + .12, FY - .1, -5.70, -.12, 3.4); core(co, 0, EX1 + .014, EX1 + .12, -5.70, -4.84, 2.61, 3.4); core(co, 0, X0 - .15, X0 - .012, FY - .1, HY1 + .01, -.12, HZ + .1)
core(co, 1, FY - .125, FY - .012, X0 - .15, EX1 + .12, -.12, HZ + .1, [wsh, fdh, wth]); core(co, 0, SX0 + .012, SX1 - .012, -7.188, HY1 + .01, -.12, HZ + .1); core(co, 0, SX1 - .10, SX1 - .014, -8.35, -5.70, HZ + .012, 3.4); core(co, 0, SX1 - .10, SX1 - .014, -5.70, -4.84, 2.61, 3.4); core(co, 1, -8.35, -8.264, SX1 - .1, EX1 + .1, HZ + .012, 3.4); core(co, 1, -4.89, -4.80, SX1 - .1, EX1 + .1, 2.72, 4.9)
for a in ((X0 - .15, SX1 - .014, FY - .1, HY1 + .01), (SX1 - .014, EX1 + .12, FY - .1, -8.262)): flat(co, *a, HZ + .012, HZ + .10, "SHELL_subfloor")
for a in ((X0 - .15, -.79, FY - .1, HY1 + .01), (.385, EX1 + .12, FY - .1, HY1 + .01), (-.79, .385, FY - .1, HY0 - .02)): flat(co, *a, -.12, -.0095, "SHELL_subfloor")
sys.path.insert(0, ROOT + "/world/src/HOUSE"); import mix; o = fin(co, "HALL_core"); mix.cut_above(o, (0, -9.935, 2.905 - .10), (0, -.3595, .9331)); mix.cut_above(o, (0, .535, 2.905 - .10), (0, .3842, .9232)); o.data.materials.clear(); o.data.materials.append(RW); o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32))
# ---------------------------------------------------------------- floor: same oak, same .083 grid, boards cut from the film's own floor mesh
def floor():
    with bpy.data.libraries.load(ROOT + "/scene/backyard-pov-scene/publish/SHELL.blend") as (a, b): b.objects = ["SHELL_floor"]
    f = b.objects[0]; me = f.data; nv = len(me.vertices); co = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3); uvl = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uvl); uvl = uvl.reshape(-1, 2); li = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", li); uv = np.zeros((nv, 2), np.float32); uv[li] = uvl; ti = np.empty(nv * 4, np.float32); me.attributes["tint"].data.foreach_get("color", ti); ti = ti.reshape(-1, 4)
    y = co[::11, 1]; dv, dy = np.diff(uv[::11], axis=0), np.diff(y); k = np.median(np.hypot(*dv.T)[dy < -.05] / -dy[dy < -.05]); cut = np.nonzero((np.abs(np.diff(co[::11, 0])) > .02) | (dy > -1e-6) | (np.abs(np.hypot(*dv.T) + k * dy) > .004))[0] + 1; st = np.concatenate([[0], cut]) * 11; en = np.concatenate([cut, [nv // 11]]) * 11      # one ring of 11 points after the other, a board ends where the next starts
    pool = [(a, b, float(co[a, 1] - co[b - 11, 1])) for a, b in zip(st, en) if b - a >= 44]; print("board pool", len(pool), "longest", max(p[2] for p in pool)); r = np.random.default_rng(77); P = .0830; fb = MB("floor"); TI = []; ED = []
    for i in range(int((EX1 + .03 - (X0 - .035)) / P) + 1):
        x = X0 - .035 + i * P; mid = x + P / 2; prev = []
        if -.78 < mid < .38: continue                                                     # the film's floor already runs down the corridor
        yy = HY1 + .012 - r.uniform(0, .02); first = True
        while yy > FY + .001:
            c = pool[int(r.integers(len(pool)))]; ln = min(c[2], 1.55) * (r.uniform(.4, 1) if first else r.uniform(.85, 1)); first = False
            if ln < .3 and yy - FY > .5: continue
            if yy - ln < FY + .25: ln = yy - FY
            if ln > c[2]: c = max(pool, key=lambda q: q[2]) if r.random() < .5 else next(q for q in sorted(pool, key=lambda q: q[2]) if q[2] >= min(ln, 1.5)); ln = min(ln, c[2])
            a, b, L_ = c; u0, u1 = uv[a:a + 11], uv[b - 11:b]; xl = co[a:a + 11, 0] - co[a, 0]; w = float(xl[-1]); s = [0, .0009] + list(np.linspace(.02, ln - .02, max(2, int(ln / .2) + 1))) + [ln - .0012, ln - .0003]; be = .00085; dz = np.array([-.007, -be * .8, 0, 0, 0, 0, 0, 0, 0, -be * .8, -.007]); tilt = r.normal(0, .0008); lip = float(np.clip(r.normal(0, .00012), -.0003, .0003)); VV = []; UU = []
            for si in s:
                e = -be * .8 if si in (s[0], s[-1]) else 0; z = np.where(dz <= -.006, -.007, np.minimum(dz, e) + lip + tilt * (xl - w / 2)); VV += [(x + .0002 + xl[k], yy - si, z[k]) for k in range(11)]; UU += [tuple(u0[k] + (u1[k] - u0[k]) * si / L_) for k in range(11)]; ED += [(1., 0, 0, 1) if (dz[k] < 0 or e) else ((.1, 0, 0, 1) if k in (2, 8) else (0, 0, 0, 1)) for k in range(11)]
            n = len(s); F = [(j * 11 + k, (j + 1) * 11 + k, (j + 1) * 11 + k + 1, j * 11 + k + 1) for j in range(n - 1) for k in range(10)] + [tuple(range(11)), tuple(range(n * 11 - 1, (n - 1) * 11 - 1, -1))]; fb.add(VV, F, [[UU[q] for q in f_] for f_ in F], "SHELL_floor"); TI += [tuple(ti[a])] * len(VV); yy -= ln
    o = named(fb.obj(C, 30, attr="edge"), "HALL_floor"); o.data.attributes["edge"].data.foreach_set("color", np.array(ED, np.float32).ravel()); q = o.data.attributes.new("tint", "FLOAT_COLOR", "POINT"); q.data.foreach_set("color", np.array(TI, np.float32).ravel()); bpy.data.objects.remove(f); print("floor", len(o.data.polygons))
floor()
lf = bpy.data.objects.new("HALL_laundry_floor", bpy.data.meshes.new("HALL_laundry_floor")); C.objects.link(lf); lf.data.from_pydata([(HX0, FY, -.002), (HX1, FY, -.002), (HX1, HY0 - .02, -.002), (HX0, HY0 - .02, -.002)], [], [(0, 1, 2, 3)]); uemat.box_uv(lf); lf.data.materials.append(uemat.tile("HALL_laundry_lino", "old_linoleum_flooring_01", size=1.6))
# ---------------------------------------------------------------- skirting, door cases, doors
ht = MB("trim"); CW = K.CW; base = K.base; casing = K.casing; K.use(ft=MB("fittings"), tm=ht)
casing(ht, ED[0] + .005, ED[1] - .005, 0, 2.040, HY0, 1, seed=71); casing(ht, SDY[0] - .0045, SDY[1] + .0045, 0, 2.040, HX0, 1, axis=0, seed=81); casing(ht, SDY[0] - .0045, SDY[1] + .0045, 0, 2.040, SE, -1, axis=0, seed=82); casing(ht, OPY[0] - .005, OPY[1] + .005, 0, 2.055, HX1, -1, axis=0, seed=91); casing(ht, OPY[0] - .005, OPY[1] + .005, 0, 2.055, EX0, 1, axis=0, seed=92); casing(ht, FD - .463, FD + .463, 0, 2.038, FY, 1, seed=11)
for a, b in ((ED[0] + .0005, ED[0] + .0145), (ED[1] - .0145, ED[1] - .0005)): box(ht, a, b, LY + .001, HY0 + .0005, 0, 2.044, DP, .001)
box(ht, ED[0] + .001, ED[1] - .001, LY + .001, HY0 + .0005, 2.032, 2.0445, DP, .001)
for a, b in ((SDY[0] - .019, SDY[0]), (SDY[1], SDY[1] + .019)): box(ht, SE - .0005, HX0 + .0005, a, b, 0, 2.044, DP, .001)
box(ht, SE - .0005, HX0 + .0005, SDY[0] - .019, SDY[1] + .019, 2.034, 2.0445, DP, .001)
for a, b in ((SDY[0], SDY[0] + .011), (SDY[1] - .011, SDY[1])): box(ht, SE + .038, SE + .066, a, b, 0, 2.034, DP, .001)                                        # stops
box(ht, SE + .038, SE + .066, *SDY, 2.023, 2.034, DP, .001); box(ht, HX1 - .0005, EX0 + .0005, OPY[0] - .012, OPY[0], 0, 2.062, T, .0015); box(ht, HX1 - .0005, EX0 + .0005, OPY[1], OPY[1] + .012, 0, 2.062, T, .0015); box(ht, HX1 - .0005, EX0 + .0005, OPY[0] - .011, OPY[1] + .011, 2.050, 2.062, T, .0015)
sd0, sd1, o0, o1 = SDY[0] - .0045 - CW, SDY[1] + .0045 + CW, OPY[0] - .005 - CW, OPY[1] + .005 + CW; f0, f1 = FD - .463 - CW, FD + .463 + CW
for q in ((0, HX0, 1, HY0, sd0), (0, HX0, 1, sd1, HY1), (0, HX1, -1, HY0, o0), (0, HX1, -1, o1, HY1), (0, EX0, 1, FY, o0), (0, EX0, 1, o1, HY1), (1, HY1, -1, EX0, SX0), (1, FY, 1, EX0, f0), (1, FY, 1, f1, EX1), (0, SX0, -1, STY - .02, HY1), (0, EX1, -1, FY, STY - .02), (0, X0, 1, FY, HY1), (1, HY1, -1, X0, SE), (1, FY, 1, X0, SE), (0, SE, -1, FY, sd0), (0, SE, -1, sd1, HY1), (0, HX0, 1, FY, LY), (0, HX1, -1, FY, LY), (1, FY, 1, HX0, HX1)): base(ht, *q, ck=False, seed=int(abs(q[1] * 100 + q[3] * 10)) + 7)
doors = []
def hinge3(mb, x, y, zs=(.22, 1.02, 1.80)): [lathe(mb, [(0, -.003), (.004, -.003), (.0058, 0), (.0058, .089), (.004, .092), (0, .092)], (x, y, z), "SHELL_brass", 14) for z in zs]
def solo(o): o["solo"] = 1; return o
# study door: opens into the study, pin on the study side
m = MB("leaf"); w = SDY[1] - SDY[0] - .006; M = Matrix.Translation((SE + .0365, SDY[0] + .003, .009)) @ Matrix.Rotation(math.pi / 2, 4, "Z"); K.leaf(m, M, w, 2.02, DP); K.knob(m, M, w - .068, .95); K.knob(m, M, w - .068, .95, 1); hinge3(m, SE - .003, SDY[0] + .001); solo(fin(m, "HALL_study_leaf")); doors.append(dict(id="HOUSE_study", hinge=[SE - .003, SDY[0] + .001, .009], open=88, kind="wood", parts=["HALL_study_leaf"]))
# cupboard door at the end of the corridor: opens towards you, pin on the corridor side
m = MB("leaf"); w = ED[1] - ED[0] - .035; Me = Matrix.Translation((ED[1] - .0175, HY0 - .010, .010)) @ Matrix.Rotation(math.pi, 4, "Z"); K.leaf(m, Me, w, 2.02, DP); K.knob(m, Me, .067, .95); hinge3(m, ED[0] + .0145, HY0 + .003); solo(fin(m, "HALL_laundry_leaf")); doors.append(dict(id="HOUSE_laundry", hinge=[ED[0] + .0145, HY0 + .003, .010], open=94, kind="wood", walk=False, parts=["HALL_laundry_leaf"]))
# closed door on the landing upstairs
m = MB("leaf"); M = Matrix.Translation((2.385, -4.94, UPZ + .012)); K.leaf(m, M, .63, 1.88, DP); K.knob(m, M, .57, .93); fin(m, "HALL_up_leaf"); casing(ht, 2.375, 3.025, UPZ, UPZ + 1.91, -4.95, -1, legs_to=UPZ, seed=95)
# front door: the film's back door turned round, still in its older red
def front():
    with bpy.data.libraries.load(ROOT + "/scene/backyard-pov-scene/publish/DOOR.blend") as (a, b): b.objects = list(a.objects)
    P = {}; tr = Matrix.Translation((FD, -9.4, 0)) @ Matrix.Rotation(math.pi, 4, "Z"); obs = [o for o in b.objects if o]; [sc.collection.objects.link(o) for o in obs]; [o.animation_data_clear() for o in obs]
    for o in obs:
        if o.type == "EMPTY": o.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update(); mw = {o: (o.matrix_world.copy(), o.parent.name.replace("DOOR_PIVOT_", "").split(".")[0] if o.parent else None) for o in obs if o.type == "MESH"}; seen = set()
    for o, (Mw, p) in mw.items():
        o.parent = None; o.matrix_world = Matrix.Identity(4)
        if o.data in seen: o.data = o.data.copy()
        seen.add(o.data); o.data.transform(tr @ Mw); sc.collection.objects.unlink(o); C.objects.link(o); s = o.name; o.name = s.replace("DOOR_", "HALL_front_"); g = s.startswith("DOOR_glass"); small = any(k in s for k in ("crumbs", "straws", "screws", "slots", "caulk", "seal", "strike"))
        if g: solo(o); P.setdefault("leaf", []).append(o.name)
        elif p: solo(o); n = f"HALL_front_{p}_all"; o["ue_join"] = n; P.setdefault(p, []).append(n)
        elif small or "hinge" in s: o["ue_join"] = "HALL_front_small"
        if (p and p != "leaf") or small: o["ue_col"] = 0
        if "crumbs" in s or "straws" in s: bpy.data.objects.remove(o); continue
        if g: src = o; q = o.copy(); q.data = o.data.copy(); q.name = o.name.replace("glass", "dirt"); C.objects.link(q); inn = "glass_in" in s; q.data.transform(Matrix.Translation((0, .0012 if inn else -.0012, 0))); m = bpy.data.materials.new(q.name); m.use_nodes = True; m["ue"] = "glass"; ny = sum(f.normal.y for f in q.data.polygons); m["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/M_HouseDirt", s=dict(k_r=.42 if inn else .5, k_g=0, k_b=0, haze=.004, power=1.35, flip=1 if ny < 0 else -1), t=dict(dirt=[ASSETS + f"DOOR/glass_{'in' if inn else 'out'}.png", "orm"]))); q.data.materials.clear(); q.data.materials.append(m); q["ue_col"] = 0; q["ue_shadow"] = 0; P["leaf"].append(q.name)
    for o in obs:
        try:
            if o.type == "EMPTY": bpy.data.objects.remove(o)
        except ReferenceError: pass
    srgb = lambda c: ((c / 255 + .055) / 1.055) ** 2.4 if c > 10 else c / 255 / 12.92; sys.path.insert(0, K.SRC + "/work/DOOR"); t = next(l for l in open(K.SRC + "/work/DOOR/build.py") if l.startswith("CREAM, OLDGREEN")); n = 0
    PC = dict(zip([x.strip() for x in t.split("=")[0].split(",")], eval(t.split("=")[1].split("#")[0]))); lin = {k: np.array([srgb(c) for c in v]) for k, v in PC.items()}; swap = {"BLUEGREEN": np.array((.215, .034, .026)), "RED": lin["BLUEGREEN"]}      # brick red, the blue-green shows where it is chipped
    for m in bpy.data.materials:
        if not m.name.startswith(("DOOR_paint_out", "DOOR_paint_edge")): continue
        for nd in m.node_tree.nodes:
            for i in nd.inputs:
                if i.type != "RGBA" or i.is_linked: continue
                v = np.array(i.default_value[:3])
                for k, w_ in swap.items():
                    q = v / lin[k]
                    if np.ptp(q) < .32 and abs(q.mean() - .95) < .12: i.default_value = (*(w_ * q), 1); n += 1; break
    print("front door parts", {k: len(v) for k, v in P.items()}, "repainted", n); glassm = [m for m in bpy.data.materials if m.name.startswith("DOOR_glass")]
    for m in glassm: m["ue"] = "glass"; m["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/M_HouseGlass", s=dict(rough=.03, opacity=0.), v=dict(trans=[.93, .95, .94], col=[0, 0, 0])))
    P = {k: sorted(set(v)) for k, v in P.items()}; q = tr @ Vector((.4575, -.1665, .03)); l = tr @ Vector((-.385, -.14, .96)); return dict(id="HOUSE_front", hinge=list(map(float, q)), open=98, kind="glass", parts=P["leaf"] + P["latch"], handles=[dict(parts=P["lever_in"] + P["lever_out"], pivot=list(map(float, l)), axis=[0, -1, 0], turn=38)])
doors.append(front()); json.dump(doors, open(HERE + "/doors.json", "w"), indent=1)
# ---------------------------------------------------------------- windows, made as in the film's back wall and turned round
def windows():
    wn, gm, tm2 = MB("win"), MB("pane"), MB("wtrim"); K.use(wn=wn, gm=gm, sm=MB("x"), tm=tm2); V = "SHELL_vinyl"; f = K.FR(.026, .0905, .0585); fy = K.FY; box_ = kit.box
    for (xc, w, z0, z1), sd in ((WS, 31), (WT, 51)):
        x = -xc; a0, a1 = x - w / 2, x + w / 2
        for a, b in ([(a0, x - .035), (x + .035, a1)] if w > 1 else [(a0, a1)]):
            K.frame4(wn, a, b, z0, z1, fy, f, .035, .035, .030, .030, V); i0, i1 = a + .0275, b - .0275; mz = (z0 + z1) / 2; K.sash(i0, i1, z0 + .024, mz + .018, fy + .0275, .046, .046, .062, .038); K.sash(i0, i1, mz - .018, z1 - .024, fy + .0610, .046, .046, .038, .050); K.lock((a + b) / 2, mz + .018, fy + .0275)
            for q in ((a + .22, b - .22) if w > 1 else ()): box_(wn, q - .05, q + .05, fy + .0205, fy + .029, z0 + .060, z0 + .068, V, .002)
        K.inside((a0, a1, z0, z1), -.205, .07 if w < 1 else .10, z0 + .022, None, sd)
        if w > 1: box_(wn, x - .0355, x + .0355, fy, fy + .100, z0, z1, V, .001); sweep(tm2, [(-.040, 0), (-.040, .0100), (-.0375, .0125), (.0375, .0125), (.040, .0100), (.040, 0)], (x, -.1605, z0 + .022), (x, -.1605, z1 + .004), (1, 0, 0), (0, -1, 0), T, groove=[.6, .1, 0, 0, .1, .6])
    tr = Matrix.Translation((0, -9.4, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
    for mb, n in ((wn, "HALL_windows"), (tm2, "HALL_window_trim"), (gm, "HALL_panes")): o = fin(mb, n, 80 if n == "HALL_panes" else 32); o.data.transform(tr)
    p = bpy.data.objects["HALL_panes"]; p["ue_col"] = 0; gmat = bpy.data.materials["SHELL_glass"]; gmat["ue"] = "glass"; gmat["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/M_HouseGlass", s=dict(rough=.03, opacity=0.), v=dict(trans=[.93, .95, .94], col=[0, 0, 0])))
    d = p.copy(); d.data = p.data.copy(); d.name = "HALL_dirt"; C.objects.link(d); d.data.transform(Matrix.Translation((0, -.001, 0))); m = bpy.data.materials.new("HALL_dirt"); m.use_nodes = True; m["ue"] = "glass"; m["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/M_HouseDirt", s=dict(k_r=.055, k_g=.05, k_b=.09, haze=.0025, power=1., flip=1 if d.data.polygons[0].normal.y < 0 else -1), t=dict(dirt=["C:/Backyard/assets/house/pane_dirt.png", "orm"]))); d.data.materials.clear(); d.data.materials.append(m); d["ue_shadow"] = 0
windows()
# ---------------------------------------------------------------- stairs: painted, with a worn carpet runner; steep, as in small old houses
def stairs():
    m = MB("stairs"); r = MB("runner"); x0, x1 = SX1 + .001, EX1 - .001; xm = (x0 + x1) / 2; Yn = lambda i: STY + i * TR
    for i in range(N_ST):
        z = STZ * (i + 1); y = Yn(i); d = TR if i < N_ST - 1 else .86; box(m, x0, x1, y - .024, y + d + .003, z - .028, z, T, .006, 3, dirt=.35); box(m, x0, x1, y, y + .016, z - STZ, z - .026, T, .001, dirt=.4)
    box(m, x0, x1, Yn(0) + .006, HY1 + .02, -.01, .02, T, 0); prof = []     # 6 mm behind the first riser: in one plane with it a strip along the floor flickered
    for i in range(N_ST):                                                                 # runner: up the riser, round the nose, over the tread
        z = STZ * (i + 1); y = Yn(i); prof += [(y - .007, z - STZ + .010), (y - .007, z - .040), (y - .030, z - .034), (y - .034, z - .014), (y - .029, z + .003), (y - .016, z + .009), (y + TR - .020, z + .009)]
    prof += [(HY1 + .55, UPZ + .009)]; P = np.array(prof); s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); hw = .29; V_ = []; U_ = []; n = 5
    for j, (y, z) in enumerate(P):
        for k in range(n): a = -hw + 2 * hw * k / (n - 1); e = -.006 if k in (0, n - 1) else 0; V_.append((xm + a, y + (0 if j % 7 > 2 else 0), z + e)); U_.append((a + hw, s[j]))
    F = [(j * n + k, j * n + k + 1, (j + 1) * n + k + 1, (j + 1) * n + k) for j in range(len(P) - 1) for k in range(n - 1)]; r.add(V_, F, [[U_[q] for q in f] for f in F], "HALL_runner"); return m, r, Yn
uemat.tile("HALL_runner", "poly_wool_herringbone", size=.45, tint=(.42, .30, .26), rough_add=.1); sm, rn, Yn = stairs(); fin(sm, "HALL_stairs"); ro = fin(rn, "HALL_stair_runner", 60); ro["ue_col"] = 0
def soft(p, n=3):
    """rounds a closed outline (Chaikin): the rails were seven-sided bars"""
    p = np.array(p, float)
    for _ in range(n): q = np.roll(p, -1, 0); p = np.stack([p * .78 + q * .22, p * .22 + q * .78], 1).reshape(-1, 2)
    return [tuple(x) for x in p]
def balustrade():
    m = MB("balustrade"); sl = STZ / TR; zs = lambda y: (y - STY) * sl + STZ; a, b = STY - .03, -7.19
    top = lambda y: zs(y) + .06; n = 14; p = [(a, -.005), (b, -.005), (b, top(b)), (a, top(a))]; solid(m, p, SX0 + .004, SX1, 0, T, .002, 2)                 # closed string, boarded down to the floor
    for i, y in enumerate(np.arange(a + .16, b - .02, .108)): solid(m, kit.rrect(.028, .028, .004, 2, (SX0 + SX1) / 2, y), top(y) - .01, zs(y) + .86, 2, T, .001, 1, dirt=.2)
    sweep(m, soft([(-.026, 0), (-.030, .010), (-.030, .030), (-.020, .046), (0, .052), (.020, .046), (.030, .030), (.030, .010), (.026, 0)]), ((SX0 + SX1) / 2, a, zs(a) + .855), ((SX0 + SX1) / 2, b, zs(b) + .855), (1, 0, 0), (0, -math.sin(math.atan(sl)), math.cos(math.atan(sl))), "HALL_oak", closed=True)
    x, y = (SX0 + SX1) / 2, a - .035; box(m, x - .045, x + .045, y - .045, y + .045, -.005, 1.14, T, .003, dirt=.4); lathe(m, [(.050, 0), (.060, .010), (.060, .022), (.040, .030), (.036, .036), (.048, .060), (.052, .080), (.046, .102), (.028, .118), (0, .122)], (x, y, 1.14), T, 40)
    sweep(m, soft([(-.022, 0), (-.026, .02), (-.016, .042), (.016, .042), (.026, .02), (.022, 0)]), (EX1 - .055, Yn(1), zs(Yn(1)) + .86), (EX1 - .055, HY1 + .3, zs(HY1 + .3) + .86), (1, 0, 0), (0, -math.sin(math.atan(sl)), math.cos(math.atan(sl))), "HALL_oak", closed=True)
    for y in (Yn(1) + .35, (Yn(1) + HY1) / 2, HY1 - .25):                          # brackets of the rail on the wall
        z = zs(y) + .86 - .052; lathe(m, [(0, 0), (.005, 0), (.005, .052), (.026, .052), (.028, .059), (0, .059)], (EX1 - .055, y, z), "SHELL_brass", 20, axis=0); lathe(m, [(0, -.005), (.005, -.005), (.005, .046), (.016, .050), (.016, .060), (0, .060)], (EX1 - .055, y, z), "SHELL_brass", 16, axis=2)
    return m
mats.simple("oakrail", (.24, .125, .055), .34, var=.35, dirt=.5, bump=(60, .0002)); bpy.data.materials["SHELL_oakrail"].name = "HALL_oak"; fin(balustrade(), "HALL_balustrade")
def gate():
    """child gate across the foot of the stairs, shut"""
    m = MB("gate"); y = STY - .055; x0, x1 = SX1 + .035, EX1 - .02; W_ = "SHELL_whiteplastic"
    for z in (.075, .765): box(m, x0, x1, y - .011, y + .011, z, z + .024, W_, .006, 3)
    for x in np.linspace(x0 + .011, x1 - .011, 13): lathe(m, [(.0065, .09), (.0065, .772)], (x, y, 0), W_, 12)
    for x in (x0 - .012, x1 + .008):
        for z in (.087, .777): lathe(m, [(0, 0), (.016, 0), (.016, .012), (0, .012)], (x, y, z), "SHELL_ink", 18, axis=0); a_, b_ = (SX1 - .015, x0 + .006) if x < x0 else (x1 - .006, EX1 + .004); lathe(m, [(0, 0), (.0055, 0), (.0055, b_ - a_), (0, b_ - a_)], (a_, y, z), "SHELL_ink", 14, axis=0)
    box(m, x0 + .06, x0 + .155, y - .02, y + .02, .787, .818, W_, .006, 3); box(m, x0 + .075, x0 + .115, y - .012, y + .012, .816, .824, "SHELL_ink", .003); return m
fin(gate(), "HALL_gate")
# ---------------------------------------------------------------- switches, sockets, lamps
for o in [o for o in C.objects if o.name.startswith("HALL_stair_") and "runner" not in o.name]:              # walls of the stairwell end under the roof
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=(0, -4.5, 4.93), plane_no=(0, -.3854, 1), clear_outer=True); b.to_mesh(o.data); b.free()
ft = K.N["ft"]; K.switch(0, HX1, -1, -6.40, 1.18, (False, False)); K.switch(1, FY, 1, FD + .66, 1.18, (True, False)); K.switch(0, SE, -1, SDY[1] + .20, 1.18, (False,)); K.outlet(0, EX0, 1, -8.55, .32); K.outlet(1, HY1, -1, 1.95, .32); K.outlet(0, X0, 1, -6.6, .32); K.outlet(1, FY, 1, -3.25, .32); K.outlet(1, FY, 1, -.35, 1.05, "SHELL_whiteplastic")
K.dome(1.25, -7.35, .15, HZ); K.dome(-2.25, -7.45, .15, HZ); lathe(ft, [(0, .0360), (.018, .0358), (.030, .0345), (.044, .0305), (.052, .0262), (.0535, .0240), (.0535, .0215), (.0500, .0205), (.0500, .0150), (.0640, .0115), (.0655, .0080), (.0655, 0)], (.95, -6.4, HZ), "SHELL_whiteplastic", 48, 2, -1)
fin(ft, "HALL_fittings"); bpy.data.objects["HALL_fittings"]["ue_col"] = 0; fin(ht, "HALL_trim", 32)
if "nofurn" not in sys.argv: import furnish; furnish.run(C, dict(globals()))
for o in list(bpy.data.objects):
    if o.name not in C.objects: bpy.data.objects.remove(o)
mix.lamp_domes(C, dict(HALL_lamp_entry=(1.25, -7.35), HALL_lamp_study=(-2.25, -7.45))); mix.split_mixed(C); import mend; assert mend.titles()      # invented names on the books
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=ROOT + "/world/blend/HALL.blend", compress=True); print("SAVED HALL", len(C.objects), "objects", sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in C.objects), "faces", f"{time.time() - T0:.0f}s")
