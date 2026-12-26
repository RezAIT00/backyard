"""Area FRONT: front wall, both side walls, front roof slope, porch, garage door, path, drive, bins and small things, all with the film's EXTERIOR functions.
./bl.sh - ../../world/src/FRONT/build.py     -> world/blend/FRONT.blend"""
import bpy, bmesh, sys, os, math, json, time, re, numpy as np; from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); bpy.ops.wm.read_factory_settings(use_empty=True)
import conf, extkit as K; from extkit import N, G, at, T, RZ, FRONT, LEFT, RIGHT, box, tube, lathe, sweep, spline, grid_faces, add, use; sys.path.insert(0, conf.ROOT + "/unreal/tools"); import uemat, plan
T0 = time.time(); C = bpy.data.collections.new("FRONT"); sc = bpy.context.scene; sc.collection.children.link(C); sc["dens"] = 620; sc["joinuv"] = "conc"; PX, CAS = conf.PX, conf.CAS; A = np.array; R = np.random.default_rng(91); SMO = dict(shingle=25, siding=28, conc=50, alu=32, brick=40); DENS = dict(shingle=.42, siding=.70, conc=.55, dark=.05, joint=.3, brick=.85, trim=.75, soffit=.45, garage=.7, alu=.6, litter=.3, frost=.5, fence=.6)
gz = lambda x, y: float(plan.z(-x, -9.4 - y))                                   # ground under a point of the front frame
def wall(n):
    w = conf.W[n]; use(**{k: w[k] for k in ("X0", "X1", "NC", "ZT", "MZ0", "MZ1", "HOLES", "JOINTS", "WINS", "LIGHTX", "LIGHTZ", "BIB")}); use(ZB=conf.ZB, GX=lambda x, z: x, ZDARK=3.02); return w
def sided(n): G["siding_" + n] = G.pop("siding")
# ================= front wall
with at(FRONT):
    w = wall("front"); X0, X1 = w["X0"], w["X1"]; N["siding"](); sided("front"); N["trim"](); N["corners"](((X0, -1), (X1, 1)))
    g0, g1, gb, gt = conf.GAR
    for a, b in ((X0, g0 - .02), (g1 + .02, X1)): use(X0=a, X1=b); N["concrete"]()
    use(X0=X0, X1=X1)
    with at(T((PX, 0, 0))): N["nose"]()
    # ---- main roof slope, eave in two pieces: the porch roof grows out of it in between
    use(EAVE_Y=.535, EAVE_Z=2.905, RIDGE_Y=-4.9, RIDGE_Z=5.0, RX0=X0 - .30, RX1=X1 + .30, VENTS=[(-3.6, .86)], STACK=(3.95, .55), SOF=(2.717, 4.85)); N["roof"](); PW = 1.28
    for a, b, gj, ds in ((X0 - .30, PX - PW + .10, (X0 + 2.6,), [-7.22]), (PX + PW - .10, X1 + .30, (3.3,), [5.45])): use(RX0=a, RX1=b, X0=a + .3, X1=b - .3, GJ=gj, DSP=ds); N["eave"](); N["splash"]()
    use(X0=X0, X1=X1)
    # ---- porch: slab, posts, beams, ceiling, gable, its own roof
    box("conc", PX - 1.22, PX + 1.22, -.01, 1.50, -.42, -.150, .014, .10, w=.005, dirt=lambda V: .30 + .45 * np.exp(-(V[:, 2] + .30) / .05).clip(0, 1) + .2 * (np.abs(V[:, 0] - PX) > 1.0), seed=6)
    for s in (-1, 1):
        x = PX + s * .98; box("trim", x - .055, x + .055, 1.245, 1.355, -.150, 2.37, .004, .25, seed=60 + s, dirt=lambda V: .15 + .7 * np.exp(-(V[:, 2] + .15) / .10)); box("trim", x - .075, x + .075, 1.225, 1.375, -.149, .03, .005, .06, seed=62 + s, dirt=.45); box("trim", x - .072, x + .072, 1.228, 1.372, 2.28, 2.36, .006, 0, dirt=.2); box("trim", x - .06, x + .06, -.01, 1.36, 2.36, 2.60, .003, .3, seed=64 + s, dirt=.15); box("trim", x - .06, x + .06, -.012, .040, -.15, 2.36, .003, .3, seed=66 + s, dirt=.25)
        e = PX + s * 1.245; box("trim", e - .010, e + .010, .02, 1.53, 2.628, 2.772, .002, .3, seed=68 + s, dirt=.25); box("soffit", min(PX + s * 1.03, e), max(PX + s * 1.03, e), .02, 1.36, 2.632, 2.642, 0, .3, dirt=.2)
    box("trim", PX - .93, PX + .93, 1.245, 1.355, 2.36, 2.60, .003, .3, seed=70, dirt=.15)
    for i in range(17): y = .02 + i * .073; box("soffit", PX - .93, PX + .93, y + .001, y + .072, 2.575, 2.587, .0022, .3, w=.0008, dirt=.15, seed=i)
    gh = lambda d: 3.392 - abs(d) * .584; P = [(PX - 1.25, 2.595), (PX + 1.25, 2.595), (PX + 1.25, gh(1.25)), (PX, gh(0)), (PX - 1.25, gh(1.25))]; add("trim", [(x, 1.33, z) for x, z in P], [(4, 3, 2, 1, 0)], dirt=.2)
    for i in range(-8, 9): x = PX + i * .143; h = gh(abs(i) * .143 + .012); box("trim", x - .018, x + .018, 1.328, 1.343, 2.60, h, .002, .3, seed=80 + i, dirt=.25)
    box("trim", PX - 1.12, PX + 1.12, 1.33, 1.362, 2.585, 2.665, .003, .3, seed=79, dirt=.2)
    use(EAVE_Y=PW, EAVE_Z=2.78, RIDGE_Y=0., RIDGE_Z=3.52, VENTS=(), STACK=None, SOF=(2.655, 3.385))
    with at(T((PX, 0, 0)) @ RZ(-90)): use(RX0=-1.55, RX1=1.25, X0=-1.36, X1=1.25, CAPS=1); N["roof"]()
    with at(T((PX, 0, 0)) @ RZ(90)): use(RX0=-1.25, RX1=1.55, X0=-1.25, X1=1.36, CAPS=0); N["roof"]()
    use(EAVE_Y=.535, EAVE_Z=2.905, RIDGE_Y=-4.9, RIDGE_Z=5.0, X0=X0, X1=X1, RX0=X0 - .3, RX1=X1 + .3)
    # ---- garage door: four sections with pressed panels, set back in its frame
    for i in range(4):
        h = (gt - .03 - gb) / 4; z0 = gb + .02 + i * h; d = lambda V, k=i: .22 + (.55 * np.exp(-(V[:, 2] - gb) / .16) if k == 0 else 0) + .18 * np.exp(-(V[:, 2] - z0) / .02); box("garage", g0 + .006, g1 - .006, -.115, -.085, z0, z0 + h - .004, .004, .3, seed=30 + i, dirt=d)
        for j in range(5): pw = (g1 - g0 - .10) / 5; a = g0 + .05 + j * pw; box("garage", a + .045, a + pw - .045, -.090, -.076, z0 + .075, z0 + h - .075, .013, 0, seg=3, dirt=d, w=.0006); box("garage", a + .065, a + pw - .065, -.080, -.0715, z0 + .095, z0 + h - .095, .0085, 0, seg=2, dirt=lambda V, d=d: .10 + .85 * d(V), w=.0006)
    box("rubber", g0 + .004, g1 - .004, -.118, -.080, gb - .002, gb + .024, .004, .3, dirt=.6); xm = (g0 + g1) / 2; box("black", xm - .07, xm + .07, -.086, -.079, .74, .80, .002, dirt=.3); tube("black", spline([(xm - .055, -.078, .77), (xm - .05, -.040, .77), (xm + .05, -.040, .77), (xm + .055, -.078, .77)], 5), .007, 10, dirt=.3)
    for a, b in ((g0 - .02, g0 + .004), (g1 - .004, g1 + .02)): box("trim", a, b, -.20, .0, gb, gt + .01, .002, .3, dirt=.3); 
    box("trim", g0 - .02, g1 + .02, -.20, .0, gt - .012, gt + .012, .002, .3, dirt=.2); add("dark", [(g0 - .1, -.16, gb - .1), (g1 + .1, -.16, gb - .1), (g1 + .1, -.16, gt + .1), (g0 - .1, -.16, gt + .1)], [(0, 1, 2, 3)])
    for a, b, s in ((g0 - CAS - .03, g0 + .008, 1), (g1 - .008, g1 + CAS + .03, 2)): box("trim", a, b, -.0135, .0225, gb, gt + .004, .002, .035, seed=120 + s, dirt=lambda V: .1 + .7 * np.exp(-(V[:, 2] - gb) / .12))
    box("trim", g0 - CAS - .034, g1 + CAS + .034, -.0135, .024, gt - .006, gt + .115, .002, .10, seed=123, dirt=.12); box("trim", g0 - CAS - .046, g1 + CAS + .046, -.02, .043, gt + .115, gt + .131, .003, .3, rot=Matrix.Rotation(math.radians(-7), 3, "X"), piv=(0, -.02, gt + .115), seed=124, dirt=.35)
    # ---- things on the wall
    K.fixture("porch light"); lx = PX - .765; box("black", lx - .145, lx + .145, .006, .105, 1.06, 1.33, .006, .1, dirt=.3, w=.0008); box("black", lx - .152, lx + .152, .002, .135, 1.33, 1.342, .003, .1, rot=Matrix.Rotation(math.radians(-14), 3, "X"), piv=(lx, .002, 1.342), dirt=.35, w=.0008); box("dark", lx - .11, lx + .11, .1045, .1078, 1.262, 1.290, .0005, 0, w=0)
    for s in (-1, 1): tube("black", spline([(lx + s * .085, .05, 1.06), (lx + s * .085, .05, 1.005), (lx + s * .085, .085, .985), (lx + s * .085, .118, 1.005), (lx + s * .085, .122, 1.03)], 5), .0035, 7)
    box("grey", PX + .565, PX + .600, .000, .034, 1.02, 1.10, .003, dirt=.2); lathe("pvc", (PX + .5825, .033, 1.06), (0, 1, 0), [(0, .010), (.003, .010), (.005, .008), (.005, 0)], 20)
    # ---- path of old bricks, one by one
    yb = 7.50; W_ = 1.10; BL, BW, J_ = .200, .095, .008; r = np.random.default_rng(5); n = 0
    def brick(x, y, a, l=BL):
        global n
        z = gz(x, y) + .040 + .006 * math.sin(x * 3.1 + y * 1.7) + r.normal(0, .0022); q = r.random(); c = (A((.235, .112, .080)) if q > .20 else A((.135, .082, .070)) if q > .07 else A((.33, .215, .155))) * r.uniform(.62, 1.22) * (1 + r.normal(0, .05, 3)); n += 1
        box("brick", x - l / 2, x + l / 2, y - BW / 2, y + BW / 2, z - .05, z, r.uniform(.0035, .0075), .067, rot=Matrix.Rotation(a + r.normal(0, .008), 3, "Z") @ Matrix.Rotation(r.normal(0, .008), 3, "X") @ Matrix.Rotation(r.normal(0, .006), 3, "Y"), w=.0022, seed=float(r.uniform(0, 50)), dirt=float(r.uniform(.05, .5)), col=c, seg=2)
    for s in (-1, 1):
        for y in np.arange(1.56 + BL / 2, yb - .02, BL + J_): brick(PX + s * (W_ / 2 - BW / 2), y, math.pi / 2)
    in_ = W_ / 2 - BW - J_
    for k, y in enumerate(np.arange(1.56 + BW / 2, yb - BW / 2 + .01, BW + J_)):
        x = PX - in_
        if k % 2 == 0: brick(x + (BL - J_) / 4, y, 0, (BL - J_) / 2); x += (BL + J_) / 2
        while PX + in_ - x > .04: l = min(BL, PX + in_ - x); brick(x + l / 2, y, 0, l); x += l + J_
    x = np.linspace(PX - W_ / 2 - .015, PX + W_ / 2 + .015, 24); y = np.linspace(1.49, yb, 130); X, Y = np.meshgrid(x, y); z = plan.z(-X, -9.4 - Y) + .026 + .006 * np.sin(X * 3.1 + Y * 1.7) + .0035 * np.sin(X * 41 + Y * 17) * np.sin(Y * 53) - .06 * ((np.abs(X - PX) > W_ / 2 + .01)); add("joint", np.c_[X.ravel(), Y.ravel(), np.asarray(z).ravel()], grid_faces(24, 130)); print("bricks", n)
    # ---- drive: three slabs of concrete with joints, dished and stained
    d0, d1 = g0 - .22, g1 + .22; e = [-.10, 2.42, 4.95, yb]
    dz = lambda x, y: -.205 + (gz((d0 + d1) / 2, yb) + .012 + .205) * np.clip(np.asarray(y) / yb, 0, 1)
    for i, (a, b) in enumerate(zip(e[:-1], e[1:])):
        ed = A([0, .004, .012, .03]); x = np.r_[d0 + ed, np.linspace(d0 + .08, d1 - .08, 56), (d1 - ed)[::-1]]; y = np.r_[a + .006 + ed, np.linspace(a + .08, b - .08, 46), (b - .006 - ed)[::-1]]; X, Y = np.meshgrid(x, y); q = np.minimum(np.minimum(X - d0, d1 - X), np.minimum(Y - a - .006, b - .006 - Y)); s = N["sines"]
        Z = dz(X, Y) - .010 * np.exp(-q / .004) - .004 * np.exp(-((np.abs(X - (d0 + d1) / 2) - .78) / .22) ** 2) + s(X + Y * .37, 5 + i, .003, 1.6) + s(Y * 1.3 - X * .21, 9 + i, .0025, 1.1) + (.004, -.003, .002)[i]; dirt = .22 + .35 * np.exp(-q / .06) + .22 * np.exp(-((np.abs(X - (d0 + d1) / 2) - .78) / .25) ** 2) + .75 * np.exp(-(((X - xm) / .30) ** 2 + ((Y - 2.0 + (i == 1) * 9) / .42) ** 2)) + .12 * s(X * 2 + Y, 31 + i, 1., .8)
        nx, ny = len(x), len(y); add("conc", np.c_[X.ravel(), Y.ravel(), Z.ravel()], grid_faces(nx, ny), dirt=np.clip(dirt, 0, 1).ravel())
        ix = np.arange(nx * ny).reshape(ny, nx); L = np.r_[ix[0, :], ix[1:, -1], ix[-1, -2::-1], ix[-2:0:-1, 0]]; V = np.c_[X.ravel(), Y.ravel(), Z.ravel()][L]; m = len(L); add("conc", np.r_[V, V - A((0, 0, .16))], np.stack([np.arange(m) + m, (np.arange(m) + 1) % m + m, (np.arange(m) + 1) % m, np.arange(m)], 1), dirt=.7)
    x = np.linspace(d0 + .01, d1 - .01, 30); y = np.linspace(-.08, yb, 60); X, Y = np.meshgrid(x, y); add("joint", np.c_[X.ravel(), Y.ravel(), (dz(X, Y) - .016).ravel()], grid_faces(30, 60))
    # ---- slabs for the bins, between stair window and drive
    for i in range(3): x = -2.62 - i * .47; box("conc", x - .225, x + .225, .10, .78, gz(x, .4) - .03, gz(x, .4) + .035 + .004 * i, .006, .08, rot=Matrix.Rotation(R.normal(0, .012), 3, "Z"), w=.004, dirt=.55, seed=200 + i)
# ================= side walls with gables
def gable(n, F, sgn, extra):
    w = wall(n); X0, X1 = w["X0"], w["X1"]; tw = (lambda x: x) if n == "left" else (lambda x: -x); top = lambda x: conf.rake(tw(np.asarray(x)))
    lo, hi = (lambda z: -9.905 + (z - 2.717) / .39463), (lambda z: .505 - (z - 2.717) / .42617); ends = (lambda z: (lo(z), hi(z))) if n == "left" else (lambda z: (-hi(z), -lo(z)))
    def GX(x, z): a, b = ends(np.asarray(z) - .03); return np.clip(x, np.minimum(a, b), np.maximum(a, b))
    with at(F):
        use(GX=GX, ZDARK=2.70); N["siding"](); sided(n); add("dark", [(X0, -.024, 2.69), (X1, -.024, 2.69), (X1, -.024, float(top(X1)) - .02), (-4.5 if n == "left" else 4.5, -.024, 4.84), (X0, -.024, float(top(X0)) - .02)], [(0, 1, 2, 3, 4)]); N["trim"](); N["concrete"]()
        ap = -4.5 if n == "left" else 4.5
        for a, b, sd in ((X0 - .004, ap, 1), (ap, X1 + .004, 2)):                  # board under the sloping soffit; ends at the corner of the wall, inside the closed eave box (WORLD 65)
            z0, z1 = float(top(a)), float(top(b)); L = math.hypot(b - a, z1 - z0); an = math.atan2(z1 - z0, b - a); c = ((a + b) / 2, .005, (z0 + z1) / 2); box("trim", c[0] - L / 2, c[0] + L / 2, -.010, .021, c[2] - .105, c[2] - .002, .002, .3, rot=Matrix.Rotation(-an, 3, "Y"), piv=c, seed=140 + sd, dirt=.2)
        # louvred vent high in the gable
        v, z = ap, 4.02; add("dark", [(v - .20, .006, z - .18), (v + .20, .006, z - .18), (v + .20, .006, z + .18), (v - .20, .006, z + .18)], [(3, 2, 1, 0) if False else (0, 1, 2, 3)])
        for a0, a1, b0, b1 in ((-.27, -.19, -.25, .25), (.19, .27, -.25, .25), (-.27, .27, .17, .25), (-.285, .285, -.26, -.18)): box("trim", v + a0, v + a1, -.012, .030, z + b0, z + b1, .002, .2, dirt=.35, seed=int(a0 * 90))
        for q in np.linspace(-.15, .15, 8): box("trim", v - .20, v + .20, .004, .012, z + q - .026, z + q + .026, .001, .2, rot=Matrix.Rotation(math.radians(-42), 3, "X"), dirt=.4, w=.0008)
        extra(w)
def left(w):
    a, b, c, d = conf.WB                                                       # bathroom: frosted sash
    for x0, x1, z0, z1, y0, y1 in ((a, a + .035, c, d, -.10, -.012), (b - .035, b, c, d, -.10, -.012), (a, b, d - .035, d, -.10, -.012), (a, b, c, c + .04, -.10, -.012), (a + .035, a + .075, c + .04, d - .035, -.075, -.040), (b - .075, b - .035, c + .04, d - .035, -.075, -.040), (a + .075, b - .075, d - .075, d - .035, -.075, -.040), (a + .075, b - .075, c + .04, c + .085, -.075, -.040), (a + .075, b - .075, (c + d) / 2 - .02, (c + d) / 2 + .02, -.080, -.036)): box("trim", x0, x1, y0, y1, z0, z1, .0015, .2, dirt=.3, seed=int(abs(x0) * 50))
    x, z = np.meshgrid(np.linspace(a + .07, b - .07, 60), np.linspace(c + .08, d - .07, 80)); q = np.random.default_rng(3).random((80, 60)); add("frost", np.c_[x.ravel(), -.056 + .0008 * q.ravel(), z.ravel()], grid_faces(60, 80)); K.fixture("hose bib")
    p = -2.18; tube("pvc", [(p, .075, -.30), (p, .075, 1.2), (p, .075, 2.66)], .0445, 20, dirt=.35); [lathe("pvc", (p, .075, q), (0, 0, 1), [(0, .0445), (.002, .053), (.05, .053), (.052, .0445)], 20, dirt=.4, cap=False) for q in (.02, 1.55)]; tube("pvc", spline([(p - .50, -.01, .42), (p - .50, .075, .42), (p - .44, .075, .40), (p - .04, .075, .33)], 6), .021, 14, dirt=.35)
    for q in (.9, 2.2): box("galv", p - .058, p + .058, -.002, .128, q - .012, q + .012, .003, dirt=.4)
def right(w): x, z = 6.4, .95; box("grey", x - .16, x + .16, -.004, .055, z - .11, z + .11, .006, dirt=.3); [box("grey", x - .14, x + .14, .050, .060, z + q - .004, z + q + .004, .001, dirt=.4) for q in (-.07, -.035, 0, .035, .07)]
gable("left", LEFT, -1, left); gable("right", RIGHT, 1, right)
# ---- closed ends of the eaves, front and back (the film never looked at them)
for F, rx, xs, sl in ((FRONT, (-7.7, 5.9), (-7.4, 5.6), .3855), (Matrix(), (-5.9, 7.7), (-5.6, 7.4), .4161)):
    with at(F):
        for k, s in ((0, 1), (1, -1)):
            x, wx = rx[k] + s * .006, xs[k]; zt = lambda y: 2.905 + (.535 - y) * sl - .03
            for x_, fl in ((x, s > 0), (x + s * .012, s < 0)): f = [(x_, -.02, 2.7135), (x_, .519, 2.7135), (x_, .519, zt(.519)), (x_, -.02, zt(-.02))]; add("trim", f, [(0, 1, 2, 3) if not fl else (3, 2, 1, 0)], dirt=.25)
            ry = -4.9 if F is FRONT else -4.5; x_ = rx[k] + s * .015; f = [(x_, .506, 2.7215), (x_, .506, 2.80), (x_, ry, 4.90), (x_, ry, 4.8545)]; add("trim", f, [(0, 1, 2, 3) if s < 0 else (3, 2, 1, 0)], dirt=.3)
            a, b = sorted((x, wx + s * .02)); add("soffit", [(a, .0, 2.7135), (b, .0, 2.7135), (b, .0, 2.96), (a, .0, 2.96)], [(0, 3, 2, 1), ], dirt=.3)
# ================= materials and objects
M = N["materials"](); Mat = K.Mat; painted = K.painted
def siding_mat(n):
    m = Mat("siding_" + n); c = m.img(f"{conf.OUT}/siding_{n}_col.jpg", ext="EXTEND"); rh = m.sep(m.img(f"{conf.OUT}/siding_{n}_rh.jpg", data=True, ext="EXTEND")); g = m.img(K.kit.TEX + "/paint_grain.jpg", "UVgrain", data=True); c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", .62, g, clamp=True), .45), c, m.mix(1., c, (.62, .62, .61), "MULTIPLY")); return m.done(c, m.math("MULTIPLY_ADD", m.math("SUBTRACT", g, .5), -.18, rh[0]), m.bump(rh[1], .004, 1., m.bump(g, .0011, .8)), spec=.35)
for n in conf.W: M["siding_" + n] = siding_mat(n)
# white wood and garage door: the film's recipe is made for close-ups in the sun and looks blotchy like concrete over a whole front; on photos of such houses white paint is even, the dirt sits low down and in the joints (vertex dirt)
M["garage"] = painted("garage", (.60, .59, .555), .40, .06, .02, .10, (.26, .235, .19), grain=.10, scale=.45)
M["trim"] = painted("trim", (.70, .682, .63), .42, .10, .05, .12, (.27, .25, .205), grain=.12, scale=.5)
M["alu"] = painted("alu", (.72, .72, .69), .36, .12, .05, .14, (.17, .16, .13), scale=.7)
m = Mat("brick"); a = m.attr("tone").outputs["Color"]; d = m.attr("dirt").outputs["Fac"]; g = m.sep(m.img(K.kit.TEX + "/grime.jpg", scale=1.7, data=True)); h = m.img(K.kit.PH + "/concrete_floor_worn_02/concrete_floor_worn_02_Displacement_2k.png", scale=1.3, data=True); f = m.noise(500, 3); c = m.mix(1., a, m.mix(f, (.62, .60, .60), (1.35, 1.35, 1.32)), "MULTIPLY"); c = m.mix(m.math("MULTIPLY", g[0], m.math("MULTIPLY_ADD", d, .9, .10), clamp=True), c, (.135, .118, .088)); c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", g[2], .55, clamp=True), 1.6, clamp=True), c, (.060, .078, .030)); M["brick"] = m.done(c, .88, m.bump(h, .008, .9, m.bump(f, .0009, .9)), spec=.3)
m = Mat("joint"); f = m.noise(9, 5); f2 = m.noise(160, 4); c = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", f, .40, clamp=True), 4., clamp=True), (.105, .080, .052), (.045, .062, .018)); c = m.mix(1., c, m.mix(f2, (.45, .45, .45), (1.6, 1.6, 1.6)), "MULTIPLY"); M["joint"] = m.done(c, .97, m.bump(f2, .012, 1.), spec=.15)
m = Mat("frost"); M["frost"] = m.done(m.mix(m.noise(3.2, 3), (.30, .335, .34), (.44, .47, .46)), .24, m.bump(m.noise(330, 2), .0022, .8), spec=.6)
for g in list(G): o = K.finish(C, "FRONT", g, g, M[g], next((v for k, v in SMO.items() if g.startswith(k)), 35)); o["dens_k"] = next((v for k, v in DENS.items() if g.startswith(k)), 1.)
# the roof in two halves: one atlas for all of it would be 8192 pixels, and Blender then needs several GB in one block
o = bpy.data.objects["FRONT_shingle"]; q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = "FRONT_shingle_r"; C.objects.link(q)
for ob, left in ((o, True), (q, False)):
    b = bmesh.new(); b.from_mesh(ob.data); bmesh.ops.delete(b, geom=[f for f in b.faces if (f.calc_center_median().x < .9) != left], context="FACES"); b.to_mesh(ob.data); b.free()
for g in ("trim", "garage", "alu", "soffit"):                                    # dirt where the rain splashes: strong at the foot, little higher up
    o = bpy.data.objects.get("FRONT_" + g); d = o and o.data.attributes.get("dirt")
    if d:
        me = o.data; n = len(me.vertices); P = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", P); z = P.reshape(-1, 3)[:, 2]
        if d.domain == "CORNER": k = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", k); z = z[k]
        v = np.empty(len(d.data), np.float32); d.data.foreach_get("value", v); d.data.foreach_set("value", v * (.38 + .75 * np.exp(-np.clip(z - .1, 0, 9) / .30))); print("dirt lower on", g, d.domain, v.mean())
for g in ("dark", "litter", "jar", "joint"):
    if "FRONT_" + g in bpy.data.objects: bpy.data.objects["FRONT_" + g]["ue_col"] = 0
for m in bpy.data.materials: m.name = m.name.replace("EXTERIOR_", "FRONT_")
import furnish; furnish.run(C, K, conf)
for o in C.objects:
    if "fence" in o.name: o["dens_k"] = .55
sys.path.insert(0, conf.ROOT + "/world/src/HOUSE"); import mend; assert mend.joints("FRONT_alu") == 2; import flip
for o in C.objects:                                                            # the film's generator winds boards and shingles inwards (Cycles does not care, light cards and the fault finder do)
    if o.type == "MESH" and o.name.startswith(("FRONT_siding_", "FRONT_shingle", "FRONT_conc")): flip.outward(o)
K.split_mixed(C); bpy.context.preferences.filepaths.save_version = 0; bpy.data.orphans_purge(do_recursive=True); bpy.ops.file.make_paths_absolute(); p = conf.ROOT + "/world/blend/FRONT.blend"; bpy.ops.wm.save_as_mainfile(filepath=p, compress=False); print("SAVED FRONT", len(C.objects), "objects", sum(len(o.data.polygons) for o in C.objects if o.type == "MESH"), "faces", f"{time.time() - T0:.0f}s")
