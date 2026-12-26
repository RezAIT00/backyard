"""props.py: everything that stands along the roads, built in numpy without Blender -> unreal/export/WOBJ.{bin,json} (.inst for things used more than once). ~10 s.   props.py [only=NAME]   Also writes places.json (where Poly Haven models and lamps stand)
Frames: front of a thing looks along local -Y, +X right, Z up. Paint materials (P_*): colour = (shade, wear, second paint); wood, signs, glass: colour multiplies the picture"""
import sys, os, json, math, time, random, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from shapes import *; import mb; from mb import MB, trans, rotz, rotx, roty, A as V3
T0 = time.time(); E = ROOT + "/unreal/export/"; CELL = json.load(open(ROOT + "/assets/other/WORLD/signs.json")); K1 = (1, 0, 0); RN = random.Random(77); NR = np.random.default_rng(77); W1 = (1, 1, 1)
OUT = []                                                                     # (name, MB, [matrices] or None, opt)
SC = np.load(ROOT + "/assets/ms/_made/WORLD/shapes.npz")                      # scanned things, scans.py makes them
def scan(k, sc=1., seed=2): m = MB(seed); m.quads(SC[k + "_P"] * sc, "WP_" + k, W1, SC[k + "_N"], SC[k + "_U"]); return m
LIGHTS, SITS, READS = [], [], []
WOODS = {"WP_pole", "WP_wood", "WP_wood_green"}
_RZ = None
def zr(x, y):
    """heights of the real road mesh (geo.py writes roadz.npz), plan.surface beside the road"""
    global _RZ
    if _RZ is None:
        from scipy.interpolate import LinearNDInterpolator
        d = np.load(H + "/roadz.npz"); _RZ = LinearNDInterpolator(d["p"], d["z"])
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); o = np.asarray(plan.surface(x, y), float).ravel().copy(); m = shapely.contains_xy(C, x, y)
    if m.any(): v = _RZ(x[m], y[m]); o[m] = np.where(np.isfinite(v), v, o[m])
    return o
def z0(x, y): return float(zr(x, y)[0])
def rs(key, s, off):
    """x, y, z, heading of travel along the line at station s"""
    p = pt(key, s, off); q0, q1 = pt(key, s - .5, off), pt(key, s + .5, off); return float(p[0]), float(p[1]), z0(p[0], p[1]), math.atan2(q1[1] - q0[1], q1[0] - q0[0])
def M4(x, y, z, rz=0., lean=(0, 0), sc=1.): return trans(x, y, z) @ rotx(lean[0]) @ roty(lean[1]) @ rotz(rz) @ mb.scale(sc)
def face(h): return h - math.pi / 2                                          # front (-Y) looks back along the heading: what a driver who comes along h sees
def add(name, m, at=None, **opt): OUT.append((name, m, at, opt))
def cell(n, x0=0., x1=1., y0=0., y1=1.):
    """uv (Blender sense, v up) of the corners of a sign picture: function of local 0..1 coordinates"""
    x, y, w, h = CELL[n]; return lambda u, v: (x + w * np.asarray(u), 1 - y - h * (1 - np.asarray(v)))
def plate(m, n, w, h, x=0., y=0., z=0., shape="rect", t=.0025, r=.035, both=False, back="P_galv", mat="WP_signs"):
    """a sheet metal sign, centre at x, z; front at y, looks along -Y"""
    if shape == "oct": a = np.arange(8) * math.pi / 4 + math.pi / 8; k = .5 / math.cos(math.pi / 8); P = np.stack([np.cos(a) * k * w, np.sin(a) * k * h], 1)
    elif shape == "dia":
        P = []
        for c, a0 in (((0, -.5), -135), ((.5, 0), -45), ((0, .5), 45), ((-.5, 0), 135)): q = np.array(c) * (1 - .085); P += [q * [w, h] + .03 * w * np.array([math.cos(math.radians(a0 + d)), math.sin(math.radians(a0 + d))]) for d in (0, 30, 60, 90)]
        P = np.array(P)
    else: P = np.array([[sx_ * (w / 2 - r) + r * math.cos(b), sy_ * (h / 2 - r) + r * math.sin(b)] for sx_, sy_, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for b in np.radians([a0, a0 + 30, a0 + 60, a0 + 90])])
    f = cell(n); uv = np.stack(f(P[:, 0] / w + .5, P[:, 1] / h + .5), 1); q = lambda yy: np.stack([P[:, 0] + x, np.full(len(P), yy), P[:, 1] + z], 1); m.poly(q(y), mat, W1, out=(0, -1, 0), uv=uv)
    if both: uv2 = np.stack(f(.5 - P[:, 0] / w, P[:, 1] / h + .5), 1); m.poly(q(y + t), mat, W1, out=(0, 1, 0), uv=uv2)
    else: m.poly(q(y + t), back, (1, .1, 0), out=(0, 1, 0))
    a, b = q(y), q(y + t); i = np.arange(len(P)); j = (i + 1) % len(P); c = (a + b).mean(0) / 2; m.quads(np.stack([a[i], a[j], b[j], b[i]], 1), back, (1, .5, 0), out=(a[i] + a[j]) / 2 - a.mean(0))
def hexbolt(m, x, y, z, r=.008, l=.006, mat="P_galv", axis="-y", col=(1, .3, 0)): m.lathe([(0, l), (r * .8, l), (r, l * .7), (r, 0)], mat, col, 6, x, y, z, axis=axis)
def dirt(m, z=0., h=.35, wear=.35, dark=.55):
    """splash zone at the foot of things: darker, more rust"""
    for L in (m.q, m.t):
        for i, (P, n, uv, c, k) in enumerate(L): f = np.clip(1 - (P[..., 2] - z) / h, 0, 1)[..., None] ** 1.5; paint = np.isin(k, [v for q, v in m.keys.items() if q.startswith("P_")])[:, None, None]; c2 = c * (1 - (1 - dark) * f); c2 = np.where(paint, np.concatenate([c2[..., :1], np.clip(c[..., 1:2] + wear * f, 0, 1), c[..., 2:]], -1), c2); L[i] = (P, n, uv, c2, k)
    return m
# ------------------------------------------------------------------ poles, wires
def pole(seed, h=10.2, arm=True, can=False, lamp=None, lean=(0, 0), tag=True, riser=False, papers=(), guy=None):
    """axis of the wires = local Y. returns (mesh builder, {name: attachment point})"""
    m = MB(seed); r = m.rng; n, k = 22, 18; m.edge = .25; R = lambda z: .165 - .062 * np.clip(z / h, 0, 1); bx_, by_ = r.uniform(-.03, .03), r.uniform(-.03, .03); ax = lambda z: np.stack([lean[0] * z * .9 + bx_ * np.sin(z / h * 3), lean[1] * z * .9 + by_ * np.sin(z / h * 3)], -1); ph = r.uniform(0, 6)
    def F(u, v): z = -.8 + (h + .8) * v; a = u * 2 * math.pi; q = R(z) * (1 + .018 * np.sin(3 * a + ph) + .012 * np.sin(7 * a + z * 1.1)); c = ax(z); return np.stack([c[:, 0] + np.cos(a) * q, c[:, 1] + np.sin(a) * q, z], 1)
    m.grid(F, k, n, "WP_pole"); P, nn, uv, c, kk = m.q[-1]; z = P[..., 2]; uv2 = np.stack([uv[..., 1], uv[..., 0]], -1); f = np.clip(1 - z / 2.2, 0, 1); g = np.clip((z - 4) / 6, 0, 1); col = np.stack([.62 - .30 * f + .25 * g, .56 - .28 * f + .27 * g, .50 - .26 * f + .30 * g], -1); m.q[-1] = (P, nn, uv2, col, kk); c0 = ax(np.array(float(h))); m.lathe([(R(h) + .001, 0), (R(h) * .8, .012), (0, .03)], "WP_pole", (.35, .33, .31), 18, c0[0], c0[1], h)
    at = {}; T = lambda z: ax(np.array(float(z)))
    def insulator(x, y, z, s=1., mt="WP_porcelain"): m.cyl(x, y, z, z + .10, .010, "P_galv", (1, .3, 0), 8); m.lathe([(0, .19), (.020, .19), (.026, .178), (.022, .165), (.022, .15), (.045, .135), (.050, .122), (.030, .118), (.030, .10), (.056, .085), (.062, .07), (.034, .066), (.024, .06)], mt, W1, 14, x, y, z, )
    if arm:
        c = T(h - .5); m.bev = .008; m.bx(c[0] - 1.22, c[0] + 1.22, c[1] - .215, c[1] - .115, h - .56, h - .44, "WP_wood", (.80, .74, .68)); m.bev = .002
        for s in (-1, 1): m.beam((c[0] + s * .70, c[1] - .222, h - .56), (c[0], c[1] - .145, h - 1.22), .006, .032, "P_galv", (1, .25, 0), up=(0, 1, 0)); hexbolt(m, c[0] + s * .70, c[1] - .23, h - .54)
        hexbolt(m, c[0], c[1] - .215, h - .5, .016, .02); hexbolt(m, c[0], c[1] - .15, h - 1.2, .014, .02)
        for nm, s in (("p1", -1.12), ("p2", .45), ("p3", 1.12)): insulator(c[0] + s, c[1] - .165, h - .44); at[nm] = (c[0] + s, c[1] - .165, h - .245)
    for nm, zz, off in (("neu", h - 2.6, -1), ("sec", h - 2.95, -1), ("cab1", 6.0, 1), ("cab2", 5.65, 1)):
        c = T(zz); q = c[1] + off * (R(zz) + .045); m.bx(c[0] - .022, c[0] + .022, min(c[1], q), max(c[1], q), zz - .05, zz + .05, "P_galv", (1, .3, 0)); at[nm] = (c[0], q + off * .02, zz)
        if off < 0: m.lathe([(0, -.04), (.034, -.04), (.034, -.018), (.018, -.006), (.018, .006), (.034, .018), (.034, .04), (0, .04)], "WP_porcelain", W1, 12, c[0], q, zz)
        else: m.bx(c[0] - .04, c[0] + .04, q - .012, q + .03, zz - .025, zz + .02, "P_galv", (1, .4, 0)); hexbolt(m, c[0] - .024, q + .03, zz, .009, .02, axis="y"); hexbolt(m, c[0] + .024, q + .03, zz, .009, .02, axis="y")
    # earth wire with its wooden cover, number plate, staples
    a = r.uniform(2.2, 3.6); zs = np.linspace(-.3, h - 1.4, 26); c = np.array([T(z) for z in zs]); m.tube(np.stack([c[:, 0] + np.cos(a) * (R(zs) + .006), c[:, 1] + np.sin(a) * (R(zs) + .006), zs], 1), .0045, "WP_cable", (1.6, 1.2, .9), 5); c = T(1.2)
    with m.at(c[0] + math.cos(a) * (R(1.2) + .008), c[1] + math.sin(a) * (R(1.2) + .008), 0, a - math.pi / 2): m.bev = .004; m.bx(-.022, .022, -.005, .016, -.2, 2.45, "WP_wood", (.62, .56, .50), along="z")
    if tag:
        b = -math.pi / 2 + r.uniform(-.3, .3); c = T(1.9)
        with m.at(c[0] + math.cos(b) * (R(1.9) - .001), c[1] + math.sin(b) * (R(1.9) - .001), 0, b + math.pi / 2): plate(m, f"num{seed % 6}", .085, .048, 0, -.004, 1.92, r=.004, t=.001); [m.bx(-.02, .02, -.004, .014, 1.80 - i * .05, 1.835 - i * .05, "P_galv", (.9, .2, 0)) for i in range(2)]
    for i, pn in enumerate(papers):                                         # notices nailed to the pole, wrapped round it
        zc, b = 1.45 + .12 * i + r.uniform(-.1, .1), -math.pi / 2 + (i * 1.5 - .5) + r.uniform(-.2, .2); c = T(zc); w = .19; f = cell(pn); tilt = r.uniform(-.06, .06)
        def G(u, v): a = b + (u - .5) * w / R(zc); rr = R(zc) + .002 + .012 * np.maximum(0, (v - .82) * 5) * (u > .5) * r.random(); zz = zc + (v - .5) * .245 + (u - .5) * w * tilt; return np.stack([c[0] + np.cos(a) * rr, c[1] + np.sin(a) * rr, zz], 1)
        m.grid(G, 6, 4, "WP_signs"); P, nn, uv, cc, kk = m.q[-1]; uu, vv = np.meshgrid(np.linspace(0, 1, 7), np.linspace(0, 1, 5)); cu = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2).reshape(-1, 4); uv = np.stack(f(cu(uu), cu(vv)), -1); m.q[-1] = (P, nn, uv, cc, kk)
    # splice case and amplifier box near the pole
    c = T(5.32); m.bx(c[0] + .10, c[0] + .24, c[1] + .06, c[1] + .52, 5.28, 5.46, "WP_plastic", (.55, .55, .55), bev=.02)
    if can:
        c = T(h - 1.8); m.edge = .3; m.lathe([(0, 0), (.16, 0), (.215, .02), (.235, .05), (.235, .80), (.250, .805), (.250, .835), (.235, .845), (.12, .90), (0, .915)], "P_can", (1, .10, 0), 26, c[0] + .02, c[1] - .47, h - 2.28); [m.lathe([(.237, zz), (.243, zz + .012), (.237, zz + .024)], "P_can", (.8, .2, 0), 26, c[0] + .02, c[1] - .47, h - 2.28) for zz in (.18, .62)]
        [m.bx(c[0] - .06, c[0] + .10, c[1] - .245, c[1] - .13, h - 2.28 + zz, h - 2.20 + zz, "P_galv", (1, .3, 0)) for zz in (.14, .62)]; m.lathe([(.028, 0), (.05, .02), (.03, .035), (.05, .055), (.03, .07), (.046, .09), (.028, .105), (.018, .19), (.012, .24), (0, .245)], "WP_porcelain", W1, 14, c[0] - .06, c[1] - .50, h - 1.40)
        for i in range(3): m.lathe([(0, .05), (.018, .05), (.026, .03), (.026, 0)], "WP_porcelain", W1, 10, c[0] + .02 + (i - 1) * .085, c[1] - .705, h - 1.72, axis="-y")
        for i in (-1, 0, 1): x_ = c[0] + .02 + i * .085; m.tube([(x_, c[1] - .75, h - 1.72), (x_ * .7 + c[0] * .3, c[1] - .80, h - 2.05), (c[0] * 1. + i * .03, c[1] - .45, h - 2.62), (c[0], c[1] - .20, h - 2.90 + .1 * i)], .009, "WP_cable", W1, 6)
        x_ = c[0] - .82; m.bx(x_ - .02, x_ + .02, c[1] - .30, c[1] - .20, h - .62, h - .55, "P_galv", K1); m.lathe([(.018, 0), (.034, .02), (.018, .04), (.034, .06), (.018, .08), (.034, .10), (.018, .12), (.034, .14), (.018, .16)], "WP_porcelain", W1, 10, x_, c[1] - .33, h - .86); m.tube([(x_ + .0, c[1] - .37, h - .92), (x_ + .05, c[1] - .47, h - .66)], .011, "WP_wood", (.5, .3, .2), 6)      # fused cut-out
        m.tube([(c[0] - 1.12, c[1] - .165, h - .25), (c[0] - 1.0, c[1] - .35, h - .45), (x_, c[1] - .33, h - .70)], .005, "WP_cable", (1.8, 1.3, .9), 5); m.tube([(x_, c[1] - .33, h - .87), (c[0] - .45, c[1] - .52, h - 1.18), (c[0] - .06, c[1] - .50, h - 1.155)], .005, "WP_cable", (1.8, 1.3, .9), 5)
    if riser:
        a = r.uniform(-.4, .4); c = T(1.5); zs = np.linspace(-.3, 5.2, 14); q = np.array([T(z) for z in zs]); m.tube(np.stack([q[:, 0] + math.cos(a) * (R(zs) + .032), q[:, 1] + math.sin(a) * (R(zs) + .032), zs], 1), np.where(zs < 2.9, .030, .024), "P_galv", (1, .15, 0), 12)
        for zz in (.5, 1.7, 2.8, 4.1): c = T(zz); m.lathe([(R(zz) + .001, -.012), (R(zz) + .005, -.012), (R(zz) + .005, .012), (R(zz) + .001, .012)], "P_galv", (.9, .35, 0), 18, c[0], c[1], zz)
    if lamp is not None:                                                     # arm with a cobra head. lamp = (direction, height, reach)
        a, zl, l = lamp; c = T(zl); d = np.array([math.cos(a), math.sin(a)]); p = lambda s, zz: (c[0] + d[0] * s, c[1] + d[1] * s, zz); s_ = np.linspace(0, 1, 11); m.tube([p(R(zl) - .02 + (l - .1) * t, zl - .55 + .62 * math.sin(t * math.pi / 2) ** .8) for t in s_], .026, "P_galv", (1, .12, 0), 12); m.tube([p(R(zl) - .02, zl - 1.0), p(l * .42, zl - .10)], .014, "P_galv", (1, .2, 0), 8)
        with m.at(c[0], c[1], zl - .55, a - math.pi / 2): m.bx(-.05, .05, R(zl) - .01, R(zl) + .012, -.16, .16, "P_galv", (1, .3, 0)); [hexbolt(m, 0, R(zl) + .012, zz, .012, .014, axis="y") for zz in (-.11, .11)]
        with m.at(*p(l - .02, zl + .07), a):                                 # head along +X
            def hd(u, v):
                th = u * 2 * math.pi; w_ = np.interp(v, [0, .12, .35, .62, .85, 1], [.036, .055, .105, .155, .14, .05]); hh = np.interp(v, [0, .12, .35, .62, .85, 1], [.036, .055, .085, .105, .085, .03]); x = v * .62; return np.stack([x, np.cos(th) * w_, np.sin(th) * hh * np.where(np.sin(th) < 0, .42, 1.) + .01], 1)
            m.grid(hd, 20, 12, "P_galv", (1, .08, 0)); m.poly([(0.615, .05 * math.cos(t), .03 * math.sin(t) * (.42 if math.sin(t) < 0 else 1) + .01) for t in np.linspace(0, 6.283, 13)[:-1]], "P_galv", K1, out=(1, 0, 0)); m.grid(lambda u, v: np.stack([.40 + np.sin(v * math.pi / 2) * .17 * np.cos(u * 6.2832), np.sin(v * math.pi / 2) * .115 * np.sin(u * 6.2832), -.018 - .055 * np.cos(v * math.pi / 2)], 1), 18, 6, "WP_lens"); m.cyl(.36, 0, .10, .16, .028, "WP_plastic", (.35, .36, .38), 10)
    if guy:                                                                  # stay wire to the ground: (direction, reach)
        a, l = guy; c = T(h - 1.0); e = (c[0] + math.cos(a) * l, c[1] + math.sin(a) * l, -.05); m.tube([(c[0] + math.cos(a) * .12, c[1] + math.sin(a) * .12, h - 1.), e], .006, "P_galv", (1, .2, 0), 5); f = lambda t: tuple(np.array(e) + (np.array([c[0], c[1], h - 1.]) - np.array(e)) * t); m.tube([f(.02), f(.26)], .026, "P_guard", (1, .05, 0), 10); m.tube([f(-.01), f(.05)], .012, "P_galv", (.8, .6, 0), 6)
    dirt(m, 0, .5, .2, .8); return m, at
WI = [("p1", .62, .0060, "wire", .9), ("p2", .66, .0060, "wire", 1.), ("p3", .60, .0060, "wire", .8), ("neu", .72, .007, "wire", .7), ("sec", .78, .013, "cable", .5), ("cab1", .55, .013, "cable", 0), ("cab2", .82, .018, "cable", 0)]
WIRES = {}                                                                   # group -> list of raw arrays
def wire(grp, P, Q, sag, rad, sway=.6, n=None, sides=5):
    P, Q = np.array(P, float), np.array(Q, float); D = Q - P; L = np.hypot(D[0], D[1]); n = n or max(8, int(L * 1.0)); u = np.linspace(0, 1, n + 1); X = D / np.linalg.norm(D); Y = np.array([-D[1], D[0], 0]) / max(L, 1e-6); c = P + D * u[:, None]; c[:, 2] -= 4 * sag * u * (1 - u); t = np.gradient(c, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; Z = np.cross(t, Y); a = np.linspace(0, 2 * math.pi, sides + 1)[:-1]; N = np.cos(a)[None, :, None] * Y + np.sin(a)[None, :, None] * Z[:, None]; W = c[:, None] + N * rad
    i = np.arange(n)[:, None]; j = np.arange(sides)[None]; k = (j + 1) % sides; q = lambda a_, b_: (a_ * sides + b_ + 0 * i * j); I = np.concatenate([np.stack([q(i, j), q(i, k), q(i + 1, k)], -1).reshape(-1, 3), np.stack([q(i, j), q(i + 1, k), q(i + 1, j)], -1).reshape(-1, 3)]); U = np.stack([np.repeat(u, sides), np.full((n + 1) * sides, rad)], 1); C = np.tile([.5 + .5 * Y[0], .5 + .5 * Y[1], 0, sway], ((n + 1) * sides, 1)); WIRES.setdefault(grp, []).append((W.reshape(-1, 3), I, N.reshape(-1, 3), U, C))
PL = {}
def put_pole(tag, x, y, rot, seed, h=10.2, z=None, **k):
    m, at = pole(seed, h, **k); z = float(plan.z(x, y)) if z is None else z; add("WP_pole_" + tag, m, [M4(x, y, z, rot)]); c, s = math.cos(rot), math.sin(rot); PL[tag] = {a: np.array([x + p[0] * c - p[1] * s, y + p[0] * s + p[1] * c, z + p[2]]) for a, p in at.items()}
def span(a, b, grp, skip=()):
    for k, sg, rr, mt, sw in WI:
        if k in skip or k not in PL[a] or k not in PL[b]: continue
        p, q = PL[a][k], PL[b][k]; wire(f"{grp}_{mt}", p, q, sg * (np.linalg.norm(p - q) / 35) ** 2, rr, sw)
        if k == "cab2" and np.linalg.norm(p - q) > 20:                       # loops of spare cable and lashing under the strand
            L = np.linalg.norm(p - q); t = np.linspace(0, 1, int(L / .5)); c = p + (q - p) * t[:, None]; c[:, 2] -= 4 * sg * (L / 35) ** 2 * t * (1 - t) + .02 + .008 * np.sin(t * L * 2.1)
def poles():
    pi = math.pi
    put_pole("R1", 8.75, 17.78, pi / 2 + .03, 1, 10.3, can=True, lean=(.0053, -.0035)); put_pole("R2", -26.5, 18.4, pi / 2, 2, 10.0, lean=(-.0089, .0027)); put_pole("R3", 43., 17.2, pi / 2 - .04, 3, 10.6, riser=True); put_pole("R4", -62, 18.6, pi / 2, 4, 10.2, can=True, lean=(.004, .006)); put_pole("R5", 79, 17, pi / 2, 5, 10.2, can=True); put_pole("R6", 115, 17.2, pi / 2, 6, 10.0, lean=(.006, 0)); put_pole("R7", 151, 17.4, pi / 2, 7, 10.4, can=True); put_pole("R8", 187, 17., pi / 2, 8, 10.2, lean=(-.007, .002)); put_pole("R9", 222, 16., pi / 2, 9, 10.2, guy=(-pi / 2, 5.))
    # the film's front line (HORIZON.blend F1-F3), 1 m nearer to the house along the film's line of sight, because birch, maple and oak of the front stand on the old line; as high as it looked there
    put_pole("F1", -13.6, -12.6, pi / 2, 31, 9.8, lean=(.004, -.003)); put_pole("F2", 24.2, -12.4, pi / 2, 32, 10.2, can=True, lean=(-.003, .004)); put_pole("F3", -54.6, -12.9, pi / 2 + .02, 33, 9.7, lean=(.005, .002)); span("F1", "F2", "front"); span("F3", "F1", "front")
    for a, b in (("R2", "R1"), ("R1", "R3"), ("R4", "R2"), ("R3", "R5"), ("R5", "R6"), ("R6", "R7"), ("R7", "R8"), ("R8", "R9")): span(a, b, "rear")
    x, y, z, h = rs(SIDE, 42.6, -(float(lims(SIDE, 42.6)[0]) + .5)); put_pole("Q1", x, y, pi / 4 + .1, 10, 10.4, lean=(.003, .003), riser=True); x, y, z, h = rs(SIDE, 13., -(float(lims(SIDE, 13)[0]) + .5)); put_pole("Q2", x, y, 0, 11, 10.2, lamp=(pi, 7.9, 2.1), papers=("paper3",))
    span("R4", "Q1", "side"); span("Q1", "Q2", "side")
    # home street, south verge, on along Mill Road's west verge
    S = [22, 60, 97, 136, 172, 208, 243, 281, 322, 362, 401, 441, 478, 512, 547, 582, 617, 651]; cans = {60, 172, 243, 322, 441, 547, 617}; lamps = {60, 136, 208, 281, 362, 441, 512, 582, 651}; pap = {208: ("paper0", "paper1"), 281: ("paper2",), 362: ("paper1",), 582: ("paper3", "paper0")}
    for i, s in enumerate(S):
        o = float(lims("thru", s)[0]) + (.62 if not 490 < s < 590 else .82); x, y, z, h = rs("thru", s, -o); h2 = 9.9 + .7 * RN.random(); rot = h - pi / 2
        put_pole(f"H{i:02d}", x, y, rot, 20 + i, h2, can=s in cans, lamp=(pi, 7.8 + .1 * (i % 3), 2.2) if s in lamps else None, lean=(RN.uniform(-.010, .010), RN.uniform(-.006, .006)), riser=i % 4 == 1, papers=pap.get(s, ()), guy=((-pi / 2, 4.6) if i == 0 else (pi / 2, 4.) if s == S[-1] else (0., 3.2) if s == 441 else None))
        if i: span(f"H{i - 1:02d}", f"H{i:02d}", "home" if s < 420 else "mill")
    span("Q2", "H03", "side")                                                # the side street's line ends at the pole across the road
    # the film's service drops
    D = [("sec", (6.20, .16, 3.82), .34, .0075), ("cab1", (7.05, .52, 2.80), .30, .0045), ("sec", (8.9, 32.2, 5.75), .4, .009), ("cab1", (8.7, 32.0, 5.1), .5, .0045), ("sec", (12.0, 33.4, 3.5), .4, .009), ("sec", (14.55, 12.9, 5.25), .25, .009)]
    for k, q, sg, r in D: wire("drops_cable", PL["R1"][k], q, sg, r, .8)
def drops():
    """service drops to STREET's houses: drops.json from drops.py. Wire, drip loops, pipe and meter on the wall"""
    f = H + "/drops.json"; m = MB(33); m.edge = .3
    for tg, x, y, z, nx, ny, g in (json.load(open(f)) if os.path.exists(f) else []):
        q = (x + nx * .10, y + ny * .10, z); L = float(np.linalg.norm(PL[tg]["sec"] - np.array(q))); wire("drops_cable", PL[tg]["sec"], q, .45 * (L / 20) ** 2 + .12, .0085, .8); wire("drops_cable", PL[tg]["cab1"], (x + nx * .06 - ny * .3, y + ny * .06 + nx * .3, max(z - .5, g + 2.3)), .4 * (L / 20) ** 2 + .1, .0045, .8)
        with m.at(x, y, 0, math.atan2(ny, nx) + math.pi / 2):                  # -Y = away from the wall
            m.cyl(0, -.05, g + 1.75, z - .16, .021, "P_galv", (1, .2, 0), 12); m.tube([(0, -.05, z - .18), (0, -.06, z - .06), (0, -.12, z - .02), (0, -.17, z - .08)], .030, "P_galv", (.9, .3, 0), 10); [m.tube([(k * .012, -.16, z - .08), (k * .03, -.24, z - .24), (k * .02, -.16, z - .14 + .05 * k), (0, -.10, z)], .006, "WP_cable", W1, 5) for k in (-1, 0, 1)]
            m.bx(-.02, .02, -.10, 0, z - .015, z + .015, "P_galv", (1, .4, 0)); m.lathe([(0, -.03), (.026, -.03), (.014, 0), (.026, .03), (0, .03)], "WP_porcelain", W1, 10, 0, -.10, z)
            m.bx(-.11, .11, -.12, 0, g + 1.32, g + 1.76, "P_meter", (1, .12, 0), bev=.008); m.lathe([(.085, 0), (.085, .02), (.075, .03), (.072, .075), (.060, .092), (0, .096)], "WP_lens", (.8, .85, .85), 18, 0, -.12, g + 1.60, axis="-y"); m.lathe([(.090, 0), (.090, .024), (.080, .026)], "P_galv", K1, 18, 0, -.12, g + 1.60, axis="-y"); m.cyl(0, -.05, g - .1, g + 1.33, .016, "P_galv", (1, .3, 0), 10); [m.bx(-.035, .035, -.075, 0, zz, zz + .02, "P_galv", (.9, .4, 0)) for zz in (g + .6, min(g + 2.6, z - .6))]
    if m.q: add("WP_service", m, None)
# ------------------------------------------------------------------ signs
def upost(m, h=2.6, x=0., y=.02):
    """steel U-channel post with its holes"""
    pr = [(-.044, 0), (-.030, 0), (-.018, .030), (.018, .030), (.030, 0), (.044, 0), (.044, .004), (.033, .004), (.021, .034), (-.021, .034), (-.033, .004), (-.044, .004)]; P = [(x + a, y + b, z) for z in (-.3, h) for a, b in pr]; n = len(pr); P = np.array(P); i = np.arange(n); j = (i + 1) % n; e = np.array(pr)[j] - np.array(pr)[i]; m.quads(np.stack([P[i], P[j], P[j + n], P[i + n]], 1), "P_galv", (1, .15, 0), np.stack([e[:, 1], -e[:, 0], 0 * e[:, 0]], 1)); m.poly(P[n:][[0, 1, 2, 3, 4, 5]], "P_galv", (.6, .4, 0), out=(0, 0, 1))
    zs = np.arange(.1, h - .02, .0508); m.quads(np.stack([np.stack([x + dx + 0 * zs, y + .0284 + 0 * zs, zs + dz], 1) for dx, dz in ((-.005, -.005), (.005, -.005), (.005, .005), (-.005, .005))], 1), "WP_plastic", (.05, .05, .05), out=(0, -1, 0))
def sign(name, items, h=2.75):
    m = MB(len(OUT)); upost(m, h)
    for n, w, hh, z, sh in items: plate(m, n, w, hh, 0, .0173, z, sh); [hexbolt(m, 0, .0173, z + d * hh * .36, .009, .006) for d in (-1, 1)]      # its back lies on the flanges of the post
    dirt(m, 0, .3, .5, .6); return m
def signs():
    big = dict(stop=("stop", .762, .762, 2.35, "oct"), speed=("speed", .61, .762, 2.35, "rect"), walk=("walk", .92, .92, 2.3, "dia"), dead=("deadend", .92, .92, 2.3, "dia"), curve=("curve", .92, .92, 2.3, "dia"), slow=("slow", .92, .92, 2.3, "dia"), nopark=("nopark", .305, .457, 2.2, "rect"), park2=("park2h", .305, .457, 2.2, "rect"), weight=("weight", .61, .762, 2.3, "rect"), bus=("bus", .38, .56, 2.35, "rect"), roadwork=("roadwork", 1.0, .43, 1.9, "rect"))
    at = {k: [] for k in big}
    def put(k, key, s, off, back=False, turn=0.):
        x, y, z, h = rs(key, s, off); h = h + math.pi if back else h; at[k].append(M4(x, y, z, face(h) + turn, (RN.uniform(-.03, .03), RN.uniform(-.025, .025))))
    kb = lambda key, s: float(lims(key, s)[0]) + .55
    put("stop", SIDE, 6.2, kb(SIDE, 6), True, -.1); put("stop", "thru", LEN["thru"] - 13.4, -kb("thru", 680), turn=.05); put("stop", "thru", 3, -4.5) if 0 else None
    for s, b in ((66, 0), (330, 0), (398, 1), (150, 1), (560, 1), (468, 0)): put("speed", "thru", s, (1 if b else -1) * kb("thru", s), bool(b))
    put("slow", "thru", 214, -kb("thru", 214)); put("slow", "thru", 290, kb("thru", 290), True); put("curve", "thru", 393, -kb("thru", 393)); put("weight", "thru", 640, kb("thru", 640), True); put("dead", SIDE, 12., -kb(SIDE, 12)); put("dead", "thru", 98, kb("thru", 98), True)
    zs = ZEBRA[0]; put("walk", MAIN, zs[1] - 22, -(5.3 + .5)); put("walk", MAIN, zs[2] + 22, 5.3 + .5, True); put("walk", MAIN, zs[1] - 1.2, -(5.3 + .5)); put("walk", MAIN, zs[2] + 1.2, 5.3 + .5, True)
    for i, s in enumerate(np.arange(sx(285), LEN[MAIN] - 20, 41)):
        for m_ in (1, -1):
            if abs(s - (zs[1] + zs[2]) / 2) > 12: put("park2" if (i + (m_ > 0)) % 3 else "nopark", MAIN, clear_of_drive(float(s) + 9 * (m_ > 0), m_), m_ * (5.3 + .5), m_ > 0)
    put("roadwork", MAIN, sx(320), -(5.3 + .6)); put("roadwork", MAIN, sx(352), 5.3 + .6, True)
    put("bus", "thru", 341.2, kb("thru", 341), True); put("bus", MAIN, sx(88), -(5.3 + .5)); put("bus", MAIN, sx(212), 5.3 + .5, True)
    for k, l in at.items():
        if l: add("WP_sign_" + k, sign(k, [big[k]]), l, col=1)
    # street name posts
    def names(a, b, nm):
        m = MB(5); m.cyl(0, 0, -.3, 2.95, .030, "P_galv", (1, .12, 0), 14); m.cyl(0, 0, 2.95, 3.02, .036, "P_galv", (1, .3, 0), 14); plate(m, a, .76, .167, 0, -.0015, 3.11, r=.012, both=True, t=.003)
        with m.at(rz=math.pi / 2): plate(m, b, .76, .167, 0, -.0015, 3.295, r=.012, both=True, t=.003)
        m.bx(-.05, .05, -.006, .006, 3.185, 3.215, "P_galv", (1, .4, 0)); m.cyl(0, 0, 3.0, 3.03, .02, "P_galv", K1, 8); return dirt(m, 0, .3, .5, .6)
    x, y = -90 + 5.6, -18.95; add("WP_name_quarry", names("n_linden", "n_quarry", ""), [M4(x, y, z0(x, y), 0, (.01, -.012))]); q = rs("thru", LEN["thru"] - 11.5, 4.6); add("WP_name_mill", names("n_main", "n_mill", ""), [M4(q[0], q[1], q[2], .03, (-.012, .01))]); q = rs("thru", S_MILL - 2, kb("thru", 413)); add("WP_name_bend", names("n_linden2", "n_mill", ""), [M4(q[0], q[1], q[2], -.9, (.0, .02))]); x, y = -90 + 4.4, 47.6; add("WP_name_orchard", names("n_orchard", "n_quarry", ""), [M4(x, y, z0(x, y), 0, (.02, 0))])
    # welcome board (field side of Mill Road, for people who come from Main Street), trail board
    m = MB(9); m.bev = .008
    for s in (-1, 1): m.bx(s * 1.12 - .06, s * 1.12 + .06, -.06, .06, -.4, 1.95, "WP_wood", (.75, .72, .66)); m.lathe([(.075, 0), (.085, .02), (.05, .04), (.06, .075), (.045, .11), (0, .125)], "WP_wood", (.75, .72, .66), 14, s * 1.12, 0, 1.95)
    plate(m, "welcome", 2.1, 1.05, 0, -.03, 1.30, r=.04, t=.03, back="WP_wood"); m.bx(-1.1, 1.1, -.05, .03, 1.83, 1.88, "WP_wood", (.7, .66, .6)); q = rs("thru", 647, -(6.35 + .75)); add("WP_welcome", dirt(m, 0, .5, .3, .6), [M4(q[0], q[1], q[2], face(q[3] + math.pi) - .35, (.01, .005))]); q = rs(MAIN, sx(322), -(8.7 + .8)); OUT[-1][2].append(M4(q[0], q[1], q[2], face(q[3]) + .3, (0, .01)))
# ------------------------------------------------------------------ Main Street lamps and meters
def acorn():
    m = MB(3); m.edge = .2; k = 32; prof = [(.215, 0), (.215, .05), (.19, .07), (.175, .10), (.165, .36), (.15, .40), (.165, .43), (.165, .47), (.125, .52), (.085, .60), (.075, .66), (.090, .68), (.090, .71), (.070, .74), (.058, 2.35), (.075, 2.37), (.080, 2.41), (.058, 2.44), (.052, 2.60), (.085, 2.66), (.115, 2.75), (.125, 2.79), (.115, 2.82)]
    m.lathe(prof, "P_lamp", (1, .06, 0), k); a = np.linspace(0, 2 * math.pi, 13)[:-1]
    for t in a:                                                              # flutes: thin ribs on shaft, panels on the base
        with m.at(rz=float(t)): m.beam((.069, 0, .76), (.058, 0, 2.33), .012, .010, "P_lamp", (1.0, .10, 0), up=(1, 0, 0), bev=.004)
    def panel(u, v):                                                         # raised field that follows the round, tapering base
        q = [0, .1, .2, .8, .9, 1]; e = [0, .012, .05, .95, .988, 1]; hh = [-.004, .003, .0045, .0045, .003, -.004]; a = -math.pi / 2 + (np.interp(u, q, e) - .5) * .44; z = .13 + .20 * np.interp(v, q, e); rr = .175 - (z - .10) / .26 * .010 + np.minimum(np.interp(u, q, hh), np.interp(v, q, hh)); return np.stack([rr * np.cos(a), rr * np.sin(a), z], 1)
    for t in np.arange(8) * math.pi / 4:
        with m.at(rz=float(t)): m.grid(panel, 10, 10, "P_lamp", (1, .12, 0)); hexbolt(m, 0, -.203, .054, .012, .016, "P_lamp", "z")
    m.lathe([(.105, 2.80), (.135, 2.90), (.158, 3.02), (.160, 3.12), (.140, 3.24), (.118, 3.31)], "WP_globe", W1, 28); m.lathe([(.125, 3.30), (.150, 3.315), (.140, 3.35), (.085, 3.42), (.040, 3.46), (.028, 3.50), (.040, 3.525), (.022, 3.56), (.010, 3.62), (0, 3.64)], "P_lamp", (1, .1, 0), 24)
    for t in np.arange(4) * math.pi / 2 + .4: m.tube([(.118 * math.cos(t), .118 * math.sin(t), 2.80), (.166 * math.cos(t), .166 * math.sin(t), 3.06), (.128 * math.cos(t), .128 * math.sin(t), 3.32)], .005, "P_lamp", K1, 6)
    return dirt(m, 0, .3, .35, .6)
def main_street():
    zc = (ZEBRA[0][1] + ZEBRA[0][2]) / 2; at = []; a = sx(296); L = LEN[MAIN]
    for i, s in enumerate(np.arange(a, L - 4, 25.2)):
        for m_ in (1, -1):
            s2 = float(s) + (12.6 if m_ < 0 else 0); 
            if s2 > L - 3: continue
            if abs(s2 - zc) < 3: s2 = zc + 4.5
            s2 = clear_of_drive(s2, m_, .9)
            x, y, z, h = rs(MAIN, s2, m_ * (5.3 + .62)); at.append(M4(x, y, z + .009, RN.random() * 6, (RN.uniform(-.006, .006), RN.uniform(-.006, .006))))
    for m_ in (1, -1): x, y, z, h = rs(MAIN, zc + 3.4, m_ * 5.92); at.append(M4(x, y, z + .009, 0))
    add("WP_acorn", acorn(), at, col=1); global LAMPS; LAMPS = [(float(q[0, 3]), float(q[1, 3])) for q in at]; mt = []
    for i, (k, s, o) in enumerate(BAYS):
        m_ = 1 if o > 0 else -1; x, y, z, h = rs(k, s + 2.4 * (1 if m_ < 0 else -1), m_ * (5.3 + .42))
        if min(math.hypot(x - a_, y - b_) for a_, b_ in LAMPS) > .5: mt.append(M4(x, y, z + .009, h + (math.pi if m_ < 0 else 0), (RN.uniform(-.05, .05) if RN.random() < .3 else 0, RN.uniform(-.03, .03))))
    import meter as mtr
    for v in range(3): add("WP_meter" + ("", "_b", "_c")[v], mtr.build(MB, hexbolt, dirt, v), mt[v::3], col=1)      # three heads: number, time left, sticker
# ------------------------------------------------------------------ hydrants, letterboxes, street furniture
def hydrants():
    P = [("thru", 118, 1), ("thru", 226, 1), ("thru", 327, 1), ("thru", 404, 1), ("thru", 498, 1), ("thru", 600, 1), (SIDE, 34, 1), (MAIN, sx(230.6), 1), (MAIN, sx(139), 1), (MAIN, sx(60), -1), (MAIN, sx(20), 1)]; at = []; 
    for k, s, m_ in P: o = float(lims(k, s)[0]) + (.55 if k != MAIN else .75); x, y, z, h = rs(k, s, m_ * o); at.append(M4(x, y, z + (.008 if k == MAIN else -.01), h + (math.pi if m_ < 0 else 0) + RN.uniform(-.1, .1), (RN.uniform(-.03, .03), RN.uniform(-.03, .03)))); HY.append((x, y))
    add("WP_hydrant", scan("hyd0", 1.08), [M for i, M in enumerate(at) if i not in (2, 5, 7)], col=1); add("WP_hydrant_b", scan("hyd1", 1.12), [at[i] for i in (2, 5, 7)], col=1)
HY = []
def tin(m, w=.165, h=.17, l=.48, z=1.06, mat="P_galv", num=None, flag=True, open_=False):
    """round-topped letterbox, door at the front (-Y)"""
    r = w / 2; a = np.linspace(0, math.pi, 13); pr = [(-r, 0)] + [(-r * math.cos(t), h - r + r * math.sin(t)) for t in a] + [(r, 0)]; pr = np.array(pr); q = lambda y, k=1.: np.stack([pr[:, 0] * k, np.full(len(pr), y), z + pr[:, 1] * k], 1); f, b = q(-l / 2), q(l / 2); e = np.diff(pr, axis=0); n = np.stack([-e[:, 1], 0 * e[:, 0], e[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; vn = np.zeros((len(pr), 3)); vn[:-1] += n; vn[1:] += n; vn[1:3] = n[0] * [[1], [0]] + vn[1:3] * [[0], [1]]; vn /= np.linalg.norm(vn, axis=1)[:, None]; i = np.arange(len(pr) - 1); m.quads(np.stack([f[i], f[i + 1], b[i + 1], b[i]], 1), mat, (1, .10, 0), np.stack([vn[i], vn[i + 1], vn[i + 1], vn[i]], 1), out=n)
    for y_ in (-l * .28, l * .28): p1, p2 = q(y_ - .006, 1.02), q(y_ + .006, 1.02); m.quads(np.stack([p1[i], p1[i + 1], p2[i + 1], p2[i]], 1), mat, (1, .3, 0), n, out=n)
    m.poly(q(l / 2), mat, (1, .15, 0), out=(0, 1, 0)); m.bx(-r - .002, r + .002, -l / 2 - .012, l / 2, z - .006, z, mat, (.8, .3, 0))
    d = q(-l / 2 - .010, 1.03); m.poly(d, mat, (1, .15, 0), out=(0, -1, 0)); d2 = q(-l / 2 + .012, 1.03); m.quads(np.stack([d[i], d[i + 1], d2[i + 1], d2[i]], 1), mat, (1, .4, 0), n, out=n); m.bx(-.012, .012, -l / 2 - .030, -l / 2 - .010, z + h * .72, z + h * .86, mat, (1, .3, 0), bev=.003)
    if flag: m.bx(r + .0004, r + .0040, -l * .18 + .003, -l * .18 + .021, z + .05, z + .19, "P_red", (1, .15, 0)); m.bx(r + .001, r + .005, -l * .18, -l * .18 + .085, z + .155, z + .20, "P_red", (1, .15, 0)); m.lathe([(0, .01), (.009, .01), (.009, 0)], "P_galv", (1, .3, 0), 8, r, -l * .18 + .011, z + .065, axis="x")
    if num:
        with m.at(-r - .001, l * .02, z + .075, -math.pi / 2): plate(m, num, .11, .062, 0, 0, 0, r=.003, t=.001)
def box(v):
    m = MB(30 + v); m.bev = .006; m.edge = .3; r = m.rng; num = f"num{v % 6}"
    if v == 0:
        m.bx(-.045, .045, .06, .15, -.4, 1.16, "WP_wood", (.78, .74, .68)); m.bx(-.04, .04, -.20, .30, .97, 1.055, "WP_wood", (.78, .74, .68)); m.beam((0, .09, .72), (0, -.14, .98), .07, .07, "WP_wood", (.72, .68, .62)); tin(m, num=num)
    elif v == 1: m.bx(-.045, .045, -.045, .045, -.4, 1.036, "WP_wood_white", (.95, .95, .93), bev=.006); m.bx(-.058, .058, -.058, .058, .955, 1.0, "WP_wood_white", (.95, .95, .93), bev=.008); m.bx(-.056, .056, -.056, .056, -.1, .13, "WP_wood_white", (.85, .85, .82), bev=.008); m.beam((0, .04, .80), (0, .17, 1.02), .04, .05, "WP_wood_white", (.9, .9, .88)); m.beam((0, -.04, .80), (0, -.17, 1.02), .04, .05, "WP_wood_white", (.9, .9, .88)); m.bx(-.07, .07, -.2, .2, 1.035, 1.06, "WP_wood_white", (.9, .9, .88)); tin(m, .20, .22, .52, mat="P_black", num=num)
    elif v == 2:
        m.edge = .1; m.bx(-.075, .075, -.075, .13, -.3, 1.02, "WP_plastic", (.42, .36, .26), bev=.018); m.bx(-.13, .13, -.28, .24, .99, 1.07, "WP_plastic", (.42, .36, .26), bev=.02); tin(m, .235, .25, .55, z=1.07, mat="WP_plastic_tan", num=num); m.bx(-.10, .10, -.10, .14, .72, .86, "WP_plastic", (.42, .36, .26), bev=.012)
    elif v == 3:
        m.edge = .0; m.bx(-.23, .23, -.21, .25, -.3, 1.22, "WP_brick", (1, 1, 1), bev=.004); m.bx(-.27, .27, -.25, .29, 1.22, 1.29, "WP_stone", (1, 1, 1), bev=.01); m.edge = .3; m.bx(-.15, .15, -.225, -.205, .84, 1.06, "P_black", (1, .15, 0), bev=.006); m.bx(-.125, .125, -.235, -.22, .865, 1.035, "P_black", (1, .3, 0), bev=.004); m.bx(-.02, .02, -.25, -.232, .99, 1.01, "P_brass", (1, .1, 0), bev=.003); plate(m, num, .16, .09, 0, -.2145, 1.14, r=.004, t=.003)
    elif v == 4:
        m.lathe([(.16, 0), (.165, .02), (.165, .36), (.10, .52), (.075, .55), (.095, .58), (.095, .60), (.03, .60)], "P_rusty", (1, .55, 0), 22); m.cyl(0, 0, .5, 1.02, .022, "P_galv", (1, .5, 0), 12); m.bx(-.07, .07, -.2, .2, 1.01, 1.035, "WP_wood", (.7, .65, .6)); tin(m, z=1.035, mat="P_rusty", num=num)      # on an old milk can
    else:
        m.tube([(0, .30, -.3), (0, .30, .82), (0, .22, .95), (0, .05, 1.0), (0, -.16, 1.0)], .024, "P_black", (1, .3, 0), 12); m.bx(-.06, .06, -.2, .2, 1.02, 1.035, "P_black", (1, .3, 0)); tin(m, z=1.035, mat="P_green", num=num)
    return dirt(m, 0, .35, .4, .6)
def letterboxes():
    at = {i: [] for i in range(6)}; r = random.Random(5); used = []
    for i, d in enumerate(DRIVES):
        if d["id"] in ("S14",): continue
        k = "thru" if d["road"][:4] in ("home", "mill") else SIDE if d["road"][:4] == "side" else REAR; ln = LineString(LINE[k]); s = ln.project(Point(d["x"], d["y"])); w = plan.where({"thru": HOME}.get(k, k), d["x"], d["y"]) if k != "thru" else None; p, n = frame(k, s); side = 1 if (d["x"] - p[0]) * n[0] + (d["y"] - p[1]) * n[1] > 0 else -1; o = side * (float(lims(k, s)[0]) + (.42 if k != REAR else .8)); s2 = s + (d["w"] / 2 + 1.15) * (1 if i % 2 else -1); x, y, z, h = rs(k, s2, o)
        if any(math.hypot(x - a, y - b) < 1.2 for a, b in HY + used): s2 = s - (d["w"] / 2 + 1.15) * (1 if i % 2 else -1); x, y, z, h = rs(k, s2, o)
        if math.hypot(x + 6.7, y + 27.8) < 2.5: continue                         # house 155 (STREET) has its letter box on the wall
        if any(math.hypot(x - a, y - b) < 1.0 for a, b in [(v["p2"][0], v["p2"][1]) for v in PL.values() if "p2" in v]): continue
        used.append((x, y)); v = r.choices(range(6), (5, 3, 3, 1.2, .8, 2))[0]; M_ = M4(x, y, z, h + (0 if side > 0 else math.pi) + r.uniform(-.07, .07), (r.uniform(-.04, .04), r.uniform(-.05, .05)))
        if d["road"] != "mill_road": at[v].append(M_)                          # Mill Road: the houses have their own letterboxes at the gate (YARD), two each looked silly
    for v, l in at.items():
        if l: add(f"WP_letterbox{v}", box(v), l, col=1)
    global BOXES; BOXES = used
def collection():
    """blue collection box: rounded top, chute door, four short legs"""
    m = MB(8); m.edge = .3; m.bev = .008; w, d = .28, .27; pr = [(-d, .16), (-d, 1.02)] + [(-d * math.cos(t), 1.02 + d * .92 * math.sin(t)) for t in np.linspace(0, math.pi, 15)[1:-1]] + [(d, 1.02), (d, .16)]; P = np.array(pr); f = lambda x: np.stack([np.full(len(P), x), P[:, 0], P[:, 1]], 1); a, b = f(-w), f(w); e = np.diff(P, axis=0); n = np.stack([0 * e[:, 0], -e[:, 1], e[:, 0]], 1); n /= np.linalg.norm(n, axis=1)[:, None]; i = np.arange(len(P) - 1); vn = np.zeros((len(P), 3)); vn[:-1] += n; vn[1:] += n; vn /= np.linalg.norm(vn, axis=1)[:, None]; m.quads(np.stack([a[i], b[i], b[i + 1], a[i + 1]], 1), "P_blue", (1, .08, 0), np.stack([vn[i], vn[i], vn[i + 1], vn[i + 1]], 1), out=n)
    for x, o in ((-w, -1), (w, 1)): m.poly(f(x), "P_blue", (1, .12, 0), out=(o, 0, 0)); q = f(x + o * .006); [m.tube(q[j:j + 2], .008, "P_blue", (1, .3, 0), 6) for j in range(len(q) - 1)]
    m.poly([(-w, -d, .16), (w, -d, .16), (w, d, .16), (-w, d, .16)], "P_blue", (.4, .4, 0), out=(0, 0, -1)); [m.bx(sx_ * (w - .03) - .02, sx_ * (w - .03) + .02, sy_ * (d - .03) - .02, sy_ * (d - .03) + .02, 0, .17, "P_blue", (.9, .4, 0)) for sx_ in (-1, 1) for sy_ in (-1, 1)]
    m.bx(-.20, .20, -.285, -.262, .98, 1.16, "P_blue", (1, .25, 0)); m.tube([(-.12, -.285, 1.12), (-.12, -.315, 1.12), (.12, -.315, 1.12), (.12, -.285, 1.12)], .008, "P_galv", (1, .1, 0), 8); m.bx(-.17, .17, -.280, -.265, .30, .72, "P_blue", (1, .25, 0)); m.lathe([(0, .012), (.014, .012), (.016, 0)], "P_brass", (1, .1, 0), 12, .12, -.28, .52, axis="-y"); plate(m, "letters", .22, .136, 0, -.284, .86, r=.006, t=.002); return dirt(m, 0, .3, .4, .6)
def padbox():
    m = MB(12); m.edge = .3; m.bev = .012; m.bx(-.72, .72, -.70, .70, -.25, .09, "WP_stone", (.9, .9, .88), bev=.015); m.bx(-.55, .55, -.02, .50, .09, 1.0, "P_padgreen", (1, .1, 0)); q = [(-.56, -.42, .09), (-.56, -.42, .80), (-.56, -.02, 1.02), (-.56, .52, 1.02), (-.56, .52, .98), (-.56, 0, .98), (-.56, 0, .09)]; F_ = lambda x: np.array([(x, b, c) for _, b, c in q]); a, b = F_(-.56), F_(.56); i = np.arange(5); m.quads(np.stack([a[i], b[i], b[i + 1], a[i + 1]], 1), "P_padgreen", (1, .12, 0), out=[(0, -1, 0), (0, -.4, 1), (0, 0, 1), (0, 1, 0), (0, 0, -1)]); [m.quads(np.array([p[j] for j in (0, 1, 2, 5)] + [p[j] for j in (0, 5, 6, 6)])[None, :4], "P_padgreen", (1, .15, 0), out=(o, 0, 0)) or m.quads(np.array([p[0], p[5], p[6]])[None], "P_padgreen", (1, .15, 0), out=(o, 0, 0)) for p, o in ((a, -1), (b, 1))]
    m.bx(-.004, .004, -.426, -.418, .12, .80, "WP_plastic", (.05, .05, .05)); m.bx(-.05, .05, -.445, -.42, .52, .62, "P_galv", (1, .3, 0)); m.lathe([(0, .05), (.018, .05), (.018, .008), (0, .008)], "P_brass", (1, .2, 0), 12, 0, -.455, .47); plate(m, "volt", .24, .157, -.27, -.4225, .60, r=.006, t=.001); [m.bx(sx_ * .56 - .006, sx_ * .56 + .006, .1, .42, zz, zz + .012, "WP_plastic", (.05, .05, .05)) for sx_ in (-1, 1) for zz in np.arange(.3, .8, .05)]; return dirt(m, .09, .35, .45, .6)
def pedestal():
    m = MB(13); m.edge = .15; m.bx(-.11, .11, -.10, .10, -.2, .82, "P_ped", (1, .08, 0), bev=.012); m.bx(-.125, .125, -.115, .115, .80, .97, "P_ped", (1, .1, 0), bev=.03); m.bx(-.075, .075, -.106, -.10, .30, .62, "P_ped", (.92, .2, 0), bev=.002); hexbolt(m, 0, -.106, .60, .01, .01); return dirt(m, 0, .3, .3, .6)
def bench():
    m = MB(14); m.edge = .2; m.bev = .008
    for s in (-1, 1):
        x = s * .70; m.tube([(x, -.24, .0), (x, -.235, .22), (x, -.20, .40), (x, .10, .425), (x, .19, .40), (x, .245, .60), (x, .285, .86)], .020, "P_lamp", (1, .2, 0), 10); m.tube([(x, .22, 0), (x, .16, .2), (x, .13, .41)], .020, "P_lamp", (1, .2, 0), 10); m.tube([(x, -.22, .38), (x, -.25, .60), (x, -.20, .645), (x, .0, .65), (x, .24, .62)], .016, "P_lamp", (1, .25, 0), 10); [m.bx(x - .035, x + .035, yy - .05, yy + .05, -.02, .012, "P_lamp", (.9, .4, 0)) for yy in (-.24, .22)]
    for i in range(5): yy = -.20 + i * .078; m.bx(-.84, .84, yy - .032, yy + .032, .435 - .004 * i, .465 - .004 * i, "WP_wood_green", (1, 1, 1))
    for i in range(4):
        with m.at(0, .205 + i * .027, .53 + i * .092, M=None): m.beam((-.84, 0, 0), (.84, 0, 0), .024, .074, "WP_wood_green", (1, 1, 1), up=(0, .28, 1))
    return dirt(m, 0, .2, .3, .7)
def bin_():
    m = MB(15); m.edge = .2; m.lathe([(.20, .03), (.235, .035), (.25, .06), (.26, .80), (.275, .81), (.275, .84), (.23, .85), (.22, .82)], "P_lamp", (1, .1, 0), 28); m.lathe([(.22, .82), (.215, .30), (0, .30)], "WP_plastic", (.12, .12, .12), 20)
    for t in np.arange(28) * 2 * math.pi / 28:
        with m.at(rz=float(t)): m.beam((.262, 0, .07), (.270, 0, .80), .022, .010, "P_lamp", (1, .2, 0), up=(1, 0, 0), bev=.003)
    return dirt(m, 0, .2, .3, .6)
def shelter():
    """bus shelter 3.0 x 1.4 m, front open to -Y"""
    m = MB(16); m.edge = .25; m.bev = .006; w, d = 1.5, 1.4; g = (1, .15, 0)
    for x in (-w, 0, w): m.bx(x - .035, x + .035, d - .07, d, .0, 2.22, "P_shelter", g); m.bx(x - .07, x + .07, d - .11, d + .04, .0, .012, "P_shelter", (.9, .5, 0))
    for x in (-w, w): m.bx(x - .035, x + .035, 0, .07, 0, 2.42, "P_shelter", g); m.bx(x - .03, x + .03, .07, d - .07, .28, .34, "P_shelter", g); m.bx(x - .03, x + .03, .07, d - .07, 1.98, 2.04, "P_shelter", g); m.bx(x - .004, x + .004, .07, d - .07, .34, 1.98, "WP_shelter_glass", W1, bev=0); m.beam((x, -.28, 2.46), (x, d + .12, 2.22), .06, .08, "P_shelter", g)
    for a, b in ((-w, 0), (0, w)): m.bx(a + .035, b - .035, d - .065, d - .005, .28, .34, "P_shelter", g); m.bx(a + .035, b - .035, d - .065, d - .005, 1.98, 2.04, "P_shelter", g); m.bx(a + .035, b - .035, d - .039, d - .031, .34, 1.98, "WP_shelter_glass", W1, bev=0)
    m.bx(-w - .05, w + .05, .0, .07, 2.33, 2.41, "P_shelter", g); xs = np.arange(-1.78, 1.781, .0127); hz = .010 * np.sin(xs / .076 * 2 * math.pi); zr = lambda y: 2.505 - (y + .32) * .1715
    for off, o in ((.0, 1), (-.0015, -1)): P = np.stack([np.stack([xs, 0 * xs - .34, zr(-.34) + hz + off], 1), np.stack([xs, 0 * xs + d + .18, zr(d + .18) + hz + off], 1)]); i = np.arange(len(xs) - 1); nx = np.stack([-np.gradient(hz, xs), 0 * xs + .17, np.ones(len(xs))], 1) * o; m.quads(np.stack([P[0][i], P[0][i + 1], P[1][i + 1], P[1][i]], 1), "P_roof", (1, .30, 0), np.stack([nx[i], nx[i + 1], nx[i + 1], nx[i]], 1), out=(0, 0, o))
    m.bx(-1.78, 1.78, -.345, -.325, 2.43, 2.53, "P_shelter", g); m.bx(-w - .12, w + .12, -.10, d + .12, -.25, .004, "WP_stone", (.9, .9, .9), bev=.01)
    plate(m, "timetable", .45, .55, -w + .045, 0, 0, r=.01) if 0 else None
    with m.at(-w + .008, .62, 1.42, math.pi / 2): plate(m, "timetable", .46, .56, 0, 0, 0, r=.008, t=.004)
    with m.at(w - .008, .5, 1.5, -math.pi / 2): plate(m, "paper0", .19, .245, 0, 0, 0, r=.002, t=.0006); plate(m, "paper1", .19, .245, .27, 0, -.06, r=.002, t=.0006); plate(m, "paper2", .19, .245, .05, 0, -.30, r=.002, t=.0006)
    m.merge(bench(), trans(.35, d - .42, .004)); return dirt(m, 0, .3, .4, .65)
def furniture():
    # bus shelter on Linden Street, north side between N9 and N10
    sx_ = 144.6; y = -16.72; z = float(plan.z(sx_, y)) + .02; add("WP_shelter", shelter(), [M4(sx_, y, z, 0)], col=1); SITS.append(dict(x=sx_ + .35, y=y + .98, z=z, face=-math.pi / 2)); add("WP_bin", bin_(), [M4(sx_ - 1.95, y + .5, z - .01, .4)], col=1); b = []
    q = rs("thru", 531, -(6.35 + .62)); b.append(M4(q[0], q[1], q[2], q[3] + math.pi / 2 + math.pi / 2 + math.pi / 2)); SITS.append(dict(x=q[0], y=q[1], z=q[2], face=q[3] - math.pi / 2)); add("WP_bench", bench(), b, col=1)
    q = rs(MAIN, sx(186.2), 5.3 + .75); c = [M4(q[0], q[1], q[2] + .008, q[3])]; q = rs("thru", 283.5, 4.35); c.append(M4(q[0], q[1], q[2], q[3])); add("WP_collection", collection(), c, col=1)
    pb = [(66.5 + 5.2, -16.0, 0.), (-39.5, -30.3, math.pi), (205.5 + 8, -15.8, 0), (-93.8 - 3.2, 20., math.pi / 2)]; add("WP_padbox", padbox(), [M4(x, y, float(plan.z(x, y)), r) for x, y, r in pb], col=1)
    pd = [(-43.2, -16.45), (30.2, -16.4), (74.4, -16.45), (120.0, -16.5), (165.0, -16.4), (188.6, -16.45), (-35, -30.05), (12, -29.55), (61, -30.05), (135, -30.05), (160, -30.0), (-110, -30.0)]; at = [M4(x, y, float(plan.z(x, y)), 0 if y > -20 else math.pi, (RN.uniform(-.06, .06), RN.uniform(-.06, .06))) for x, y in pd]; [at.append(M4(*rs("thru", s, 6.35 + .4)[:3], rs("thru", s, 0)[3])) for s in (505, 552, 596)]; add("WP_pedestal", pedestal(), at, col=1)
# ------------------------------------------------------------------ covers in the road, gratings
_HR = []
def hero_road(x, y, rad=.5):
    """plane through the road of a hero patch round (x, y), from its own geometry -> height, slope x, slope y; None outside"""
    if not _HR: _HR.extend([np.concatenate([Z[k] for k in Z.files if "_road_" in k and k.endswith("|P")]) for Z in (np.load(f"{H}/hero/geo_{n}.npz") for n in ("STORE", "HOME") if os.path.exists(f"{H}/hero/geo_{n}.npz"))])
    for P in _HR:
        k = np.hypot(P[:, 0] - x, P[:, 1] - y) < rad
        if k.sum() > 12: A = np.c_[P[k, 0] - x, P[k, 1] - y, np.ones(k.sum())]; return np.linalg.lstsq(A, P[k, 2], rcond=None)[0][[2, 0, 1]]
    return None
def onroad(x, y, rz=0., up=.0):
    e = .4; z = lambda a, b: z0(a, b); zc = z(x, y); gx, gy = (z(x + e, y) - z(x - e, y)) / (2 * e), (z(x, y + e) - z(x, y - e)) / (2 * e); q = hero_road(x, y) if in_hero(x, y) else None; zc, gx, gy = (zc, gx, gy) if q is None else q; n = np.array([-gx, -gy, 1.]); n /= np.linalg.norm(n); X = np.array([math.cos(rz), math.sin(rz), 0]); X -= n * (X @ n); X /= np.linalg.norm(X); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = X, np.cross(n, X), n, (x, y, zc + up); return M
def manhole(v=0):
    """scanned lid (Megascans): its own relief as shape and as normal picture, in a collar of tar"""
    k = f"lid{v}"; P, U = SC[k + "_P"].astype(float), SC[k + "_U"].astype(float); R = float(np.abs(P[:, 0, 0]).max() * 0 + np.hypot(P[0, :, 0], P[0, :, 1]).max()); P = P + [0, 0, .0085]; c = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2).reshape(-1, 4, X.shape[-1]); m = MB(17 + v); Q = c(P); m.quads(Q, "WP_" + k, W1, np.tile([0., 0., 1.], (len(Q), 4, 1)), c(U), out=(0, 0, 1)); m.lathe([(R + .100, -.014), (R + .060, .0042), (R + .043, .0055), (R - .001, .0060), (R - .001, -.02)], "WP_tar", W1, 72); return m
def valve(): m = MB(19); m.lathe([(.099, -.012), (.095, .003), (.088, .008), (.070, .008), (.068, .003), (.064, .003), (.062, .008), (0, .009)], "WP_iron", (.95, .95, .95), 32); m.bx(-.04, .04, -.007, .007, .008, .012, "WP_iron", (1.1, 1.1, 1.1), bev=.002); return m
def grate():
    """storm drain: scanned cast iron cover (Megascans) on the ledge of a frame, over a real pit (geo.py leaves a hole). local X along the kerb, kerb face at y = +.205"""
    m = MB(18); m.edge = .2; c = (1.0, .90, .80); m.bev = .006; m.boxes([(-.406, .406, -.201, -.165, -.05, .0), (-.406, .406, .165, .201, -.05, .0), (-.406, -.373, -.165, .165, -.05, 0), (.373, .406, -.165, .165, -.05, 0)], "WP_iron", c); m.boxes([(-.392, .392, -.188, -.146, -.066, -.049), (-.392, .392, .146, .188, -.066, -.049)], "WP_iron", (.6, .55, .5))
    P = SC["drain_P"].astype(float); k = np.array([.742, .327, .048]) / np.ptp(P.reshape(-1, 3), axis=0); N = SC["drain_N"] / k; N /= np.linalg.norm(N, axis=2, keepdims=True); m.quads(P * k + [0, 0, -.0495], "WP_drain", W1, N, SC["drain_U"])
    X, Y, a, b = .402, .197, -.012, -.70
    for q, o in ([[(-X, -Y, a), (X, -Y, a), (X, -Y, b), (-X, -Y, b)], (0, 1, 0)], [[(-X, Y - .012, a), (X, Y - .012, a), (X, Y - .012, b), (-X, Y - .012, b)], (0, -1, 0)], [[(-X, -Y, a), (-X, Y, a), (-X, Y, b), (-X, -Y, b)], (1, 0, 0)], [[(X, -Y, a), (X, Y, a), (X, Y, b), (X, -Y, b)], (-1, 0, 0)], [[(-X, -Y, -.55), (X, -Y, -.55), (X, Y, -.55), (-X, Y, -.55)], (0, 0, 1)]): m.poly(q, "WP_stone", (.25, .23, .20), out=o)
    return m
def beadline():
    """points along the outer edge of the drain's frame (local metres) and the direction outwards; at the corners both ways"""
    c4 = [(-.404, -.199), (.404, -.199), (.404, .199), (-.404, .199)]; p = []
    for i in range(4): a, b = np.array(c4[i]), np.array(c4[(i + 1) % 4]); n = int(np.linalg.norm(b - a) / .02); p.append(a + (b - a) * (np.arange(n) / n)[:, None])
    p = np.concatenate(p); return p, np.stack([np.sign(p[:, 0]) * (np.abs(p[:, 0]) > .4039), np.sign(p[:, 1]) * (np.abs(p[:, 1]) > .1989)], 1)
def bead(Z, OFF, seed):
    """mortar round one drain, in the frame's own coordinates: from the iron over the rim of the concrete, then out over it and under it. Z = measured height of the concrete at the distances OFF from the frame (beadz.py), so nothing stands off and no slit is left (HOME 82, STORE 99)"""
    p, s = beadline(); n = len(p); rg = np.random.default_rng(seed); w = rg.normal(size=n); w = np.clip((w + np.roll(w, 1) + np.roll(w, -1)) / 1.7, -1, 1); sn = np.linalg.norm(s, axis=1); L = np.array([.002, .012, .023]); R = np.zeros((5, n, 3)); N = np.zeros_like(R); D = np.zeros((3, n)); H_ = np.zeros((3, n)); NN = np.zeros((3, n, 2))
    for i in range(n):                                                        # walk up the concrete's own outline, millimetres along the surface: some kerbs climb like a wall
        o = np.isfinite(Z[i]); d = OFF[o] * sn[i] if o.any() else np.array([.02, .06]); z = Z[i][o] if o.any() else np.zeros(2); z = np.convolve(np.r_[z[0], z, z[-1]], (.25, .5, .25), "valid"); l = np.r_[0, np.cumsum(np.hypot(np.diff(d), np.diff(z)))]; q = L + np.array([0, .003, .003]) * w[i]; D[:, i] = np.interp(q, l, d); H_[:, i] = np.interp(q, l, z)
        a, b = np.maximum(q - .003, 0), q + .003; t = np.stack([np.interp(b, l, d) - np.interp(a, l, d), np.interp(b, l, z) - np.interp(a, l, z)], 1); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); NN[:, i] = np.stack([-t[:, 1], t[:, 0]], 1)
    up = np.array([.0022, .0010, -.006])[:, None] + np.array([.0006, 0, 0])[:, None] * w; D, H_ = D + NN[..., 0] * up, H_ + NN[..., 1] * up; u = s / sn[:, None]
    R[0] = np.c_[p, np.full(n, -.008)]; R[1] = np.c_[p + u * np.minimum(.004, np.maximum(D[0] * .5, .001))[:, None], np.clip(.25 * H_[0], .0012, .01)]
    for k in range(3): R[k + 2] = np.c_[p + u * np.maximum(D[k], .002 + .002 * k)[:, None], H_[k]]
    dn = np.roll(R, -1, 1) - np.roll(R, 1, 1)
    for k in range(5): N[k] = np.cross(dn[k], R[min(k + 1, 4)] - R[max(k - 1, 0)])
    N *= np.where(N[..., 2:] < 0, -1, 1); N /= np.linalg.norm(N, axis=2, keepdims=True); j = np.roll(np.arange(n), -1); g = lambda A: np.concatenate([np.stack([A[k], A[k][j], A[k + 1][j], A[k + 1]], 1) for k in range(4)])
    far_ = np.concatenate([[np.zeros(n)], np.cumsum(np.linalg.norm(np.diff(R, axis=0), axis=2), 0)]); return g(R), g(N), g(R[:1, :, :2] + u[None] * far_[..., None])      # texture laid out along the bead: seen from above only, its steep flanks were streaks
_KP = []
def pan(x, y, nx, ny):
    """plane of the gutter pan round a drain: slope along the kerb, slope towards the kerb, height. From the hero patch's own kerb, else from the profile in hard.py"""
    if not _KP: _KP.extend([np.concatenate([Z[k] for k in Z.files if "_kerb_" in k and k.endswith("|P")]) for Z in (np.load(f"{H}/hero/geo_{n}.npz") for n in ("STORE", "HOME") if os.path.exists(f"{H}/hero/geo_{n}.npz"))] + ([np.load(H + "/panpts.npy")] if os.path.exists(H + "/panpts.npy") else []))      # the old kerbs' own gutter too (hard.py): by the formula below the frame lay 2 cm too deep and out of level
    for P in _KP:
        d = P[:, :2] - [x, y]; k = np.abs(d).max(1) < 1.1; d, z = d[k], P[k, 2]; l, o = d @ [-ny, nx], d @ [nx, ny]; g = (np.abs(l) > .42) & (np.abs(l) < .75) & (o > -.2035) & (o < .17)
        if g.sum() > 9: return np.linalg.lstsq(np.c_[l[g], o[g], np.ones(g.sum())], z[g], rcond=None)[0]
    e = .4; z = lambda t: float(plan.z(x + nx * .215 - ny * t, y + ny * .215 + nx * t)); return np.array([(z(e) - z(-e)) / (2 * e), -.081, z(0) - .130])
def gratem(x, y, nx, ny):
    """where the cover of a drain lies: in the slope of the pan, 2 mm under its surface"""
    gl, go, zc = pan(x, y, nx, ny); Y = np.array([nx, ny, go]); X = np.array([ny, -nx, -gl]); Y /= np.linalg.norm(Y); X -= Y * (X @ Y); X /= np.linalg.norm(X); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = X, Y, np.cross(X, Y); M[:3, 3] = (x, y, zc - .002); assert M[2, 2] > .9; return M
def covers():
    a, b, v = [], [], []; r = random.Random(3)
    for s in range(24, int(LEN["thru"]) - 20, 47): x, y, z, h = rs("thru", s + r.uniform(-4, 4), r.choice((-1.6, .2, 1.55))); (a if r.random() < .6 else b).append(onroad(x, y, r.uniform(0, 6)))
    for s in np.arange(sx(300), LEN[MAIN] - 12, 38): x, y, z, h = rs(MAIN, float(s) + r.uniform(-4, 4), r.choice((-1.9, 1.8, .9))); (b if r.random() < .6 else a).append(onroad(x, y, r.uniform(0, 6)))
    for s in (20, 52): x, y, z, h = rs(SIDE, s, .9); a.append(onroad(x, y, 1.))
    for s in np.arange(15, LEN["thru"] - 15, 29): x, y, z, h = rs("thru", float(s) + r.uniform(-6, 6), r.choice((-1, 1)) * r.uniform(2.2, 3.1)); v.append(onroad(x, y, r.uniform(0, 6)))
    for s in np.arange(sx(300), LEN[MAIN] - 15, 24): x, y, z, h = rs(MAIN, float(s) + r.uniform(-6, 6), r.choice((-1, 1)) * r.uniform(2.3, 4.7)); v.append(onroad(x, y, r.uniform(0, 6)))
    a, b, v = ([M for M in X if not in_hero(M[0, 3], M[1, 3])] for X in (a, b, v))
    for d in HEROES:                                                         # the hero patches say themselves where their lids are
        for i, q in enumerate(d["manholes"]): x, y, z, h = rs(d["key"], d["s0"] + q["u"], q["v"]); (b if i else a).append(onroad(x, y, 1.1 + i))
        for q in d["valves"]: x, y, z, h = rs(d["key"], d["s0"] + q["u"], q["v"]); v.append(onroad(x, y, q["u"]))
    add("WP_manhole0", manhole(0), a, col=0); add("WP_manhole1", manhole(1), b, col=0); add("WP_valve", valve(), v, col=0); D = drain_spots(); g = []
    B = np.load(H + "/beadz.npz") if os.path.exists(H + "/beadz.npz") else None; m = {}
    for i, (x, y, a_, nx, ny) in enumerate(D):
        M = gratem(x, y, nx, ny); g.append(M); k = int(np.abs(B["at"] - [x, y]).sum(1).argmin()) if B is not None else 0
        if B is None or np.abs(B["at"][k] - [x, y]).sum() > .02: print("drain", i, "was never measured: run beadz.py"); continue
        Q, N, U = bead(B["Z"][k], B["OFF"], i); b = m.setdefault((round(x / 60), round(y / 60)), MB(18)); b.edge = .2
        with b.at(M=M): b.quads(Q, "WP_stone", (.43, .41, .38), N, U)
    for i, b in enumerate(m.values()): add(f"WP_bead{i}", b, col=0)
    add("WP_grate", grate(), g, col=1)
def under():
    """dark soil 30 cm under house and back yard: geo.py leaves that ground to HOUSE and YARD, and between their slabs and beds one looked through into the sky (HOME holes 88)"""
    from shapes import HOLE
    import shapely; x0, y0, x1, y1 = HOLE.bounds; m = MB(31); xs, ys = np.linspace(x0 - .1, x1 + .1, 18), np.linspace(y0 - .1, y1 + .1, 28); X, Y = np.meshgrid(xs, ys); Z = np.asarray(plan.z(X.ravel(), Y.ravel())).reshape(X.shape) - .30; V = np.stack([X, Y, Z], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3)
    c = Q.mean(1); Q = Q[shapely.contains_xy(HOLE.buffer(.3), c[:, 0], c[:, 1])]; m.quads(Q, "WP_stone", (.20, .15, .11), out=(0, 0, 1)); add("WP_under", m)
# ------------------------------------------------------------------ tar over cracks and round patches, leaves and twigs in the gutters
def tar():
    r = np.random.default_rng(12); L = []
    for g, dz, seal in PATCH:
        if seal: c = np.array(g.exterior.coords); L += [(c[i], c[i + 1], .035, .012) for i in range(len(c) - 1)]
    for key, step, w in (("thru", 7., 3.1), (MAIN, 6., 4.6), (SIDE, 8., 2.7), (REAR, 8., 1.6)):
        s = 5.
        while s < LEN[key] - 5:
            u = r.random(); o0 = r.uniform(-w, w)
            if u < .45: a, b = (s, -w * r.uniform(.2, 1)), (s + r.normal(0, .8), w * r.uniform(.2, 1))
            elif u < .85: a, b = (s, o0), (min(s + r.uniform(2, 11), LEN[key] - 3), float(np.clip(o0 + r.normal(0, .5), -w, w)))
            else: s += step; continue
            L.append((pt(key, a[0], a[1]), pt(key, b[0], b[1]), r.uniform(.022, .042), .10)); s += step * r.uniform(.5, 1.7)
    for d in HEROES: L += [(pt(d["key"], d["s0"] + u, -d["hw"] + .425), pt(d["key"], d["s0"] + u, d["hw"] - .425), .036, .007, .0012) for u in (0, d["L"])]      # sealed saw cut over both ends of a hero patch
    m = MB(90)
    for a, b, w, wob, *sm in L:
        if sm: pass
        elif in_hero(*a) or in_hero(*b) or in_hero(*(np.array(a) + b) / 2): continue
        a, b = np.array(a), np.array(b); D = np.hypot(*(b - a)); n = max(3, int(D / .10)); t = np.linspace(0, 1, n + 1); d = (b - a) / D; q = np.array([-d[1], d[0]]); f = np.cumsum(r.normal(0, 1, n + 1)); f = f - f[0] - (f[-1] - f[0]) * t; f = f / (np.abs(f).max() + 1e-6) * wob * min(D, 4) * .5; c = a + (b - a) * t[:, None] + q * f[:, None]; tt = np.gradient(c, axis=0); tt /= np.hypot(*tt.T)[:, None]; nn = np.stack([-tt[:, 1], tt[:, 0]], 1); ww = w * (1 + .35 * np.sin(t * D * 9 + r.random() * 6) * r.random() + r.normal(0, .12, n + 1)); R = [c + nn * (ww * k)[:, None] for k in (-1, -.55, .55, 1)]; Z = [zr(*p.T) + h + sum(sm) for p, h in zip(R, (.0004, .0024, .0024, .0004) if sm else (.0005, .0042, .0042, .0005))]; Q = [np.concatenate([p, z[:, None]], 1) for p, z in zip(R, Z)]; Nn = [np.stack([nn[:, 0] * k, nn[:, 1] * k, np.ones(n + 1)], 1) for k in ((-.10, -.03, .03, .10) if sm else (-.5, -.1, .1, .5))]
        for i in range(3): m.quads(np.stack([Q[i][:-1], Q[i][1:], Q[i + 1][1:], Q[i + 1][:-1]], 1), "WP_seal", W1, np.stack([Nn[i][:-1], Nn[i][1:], Nn[i + 1][1:], Nn[i + 1][:-1]], 1), out=(0, 0, 1))
    # one mesh per 170 m, so that Unreal can cull it
    P, n, uv, c, k = m.cat()[0]; g = np.floor(P[:, 0, :2] / 170).astype(int); K = {}
    for u in np.unique(g, axis=0): s = (g == u).all(1); mm = MB(0); mm.quads(P[s], "WP_seal", c[s], n[s], uv[s]); add(f"WP_seal_{u[0] + 5}_{u[1] + 5}", mm, None, col=0, shadow=0)
def litter():
    """fallen leaves, twigs and maple keys: heaps of loose real-size leaves, used again and again along gutters and kerb backs"""
    def heap(seed, L, W, n):
        m = MB(seed); r = np.random.default_rng(seed); x = r.uniform(-L / 2, L / 2, n); y = np.abs(r.normal(0, W * .45, n)) * np.where(r.random(n) < .15, -1, 1); k = np.abs(y) < W * 1.6; x, y = x[k], y[k]; n = len(x); a = r.uniform(0, 6.28, n); s = r.uniform(.022, .050, n); lift = r.uniform(.001, .004, n) + .006 * np.exp(-(y / W) ** 2 * 3) * r.random(n); tl = r.normal(0, .30, (n, 2)); cu = r.uniform(.1, .5, n); pal = np.array([(.17, .095, .035), (.11, .065, .030), (.22, .14, .05), (.075, .050, .028), (.16, .15, .045), (.10, .13, .035)]); c = pal[r.choice(6, n, p=[.28, .27, .13, .2, .07, .05])] * r.uniform(.7, 1.25, (n, 1))
        out = np.array([(-1, 0), (-.55, .42), (0, .55), (.5, .34), (1, 0), (.5, -.34), (0, -.55), (-.55, -.42)]); ca, sa = np.cos(a), np.sin(a); f = lambda u, v, z: np.stack([x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, lift + z + (u * tl[:, 0] + v * tl[:, 1]) * s * .5], 1); mid = [f(u * .5, 0, -.25 * cu * s * (1 - (u * .5) ** 2)) for u in (-1, 0, 1)]
        E_ = [f(u, v, cu * s * .55 * (abs(v) + .25 * abs(u))) for u, v in out]; N_ = np.stack([-tl[:, 0] * .5, -tl[:, 1] * .5, np.ones(n)], 1); C_ = mid[1]
        for i in range(0, 8, 2): m.quads(np.stack([C_, E_[i], E_[(i + 1) % 8], E_[(i + 2) % 8]], 1), "WP_leaf", c, None, out=(0, 0, 1))
        for _ in range(max(1, n // 14)): p = np.array([r.uniform(-L / 2, L / 2), r.normal(0, W * .4), .006]); b = r.uniform(0, 3.14); l = r.uniform(.05, .16); q = [p + np.array([math.cos(b) * l * t, math.sin(b) * l * t, .004 * abs(t)]) + r.normal(0, .006, 3) * (1, 1, .3) for t in (-1, -.3, .4, 1)]; m.tube(q, [.0028, .0025, .002, .0012], "WP_leaf", (.10, .075, .05), 4)
        return m
    r = np.random.default_rng(3); H_ = [heap(200 + i, *a) for i, a in enumerate(((1.6, .10, 110), (2.4, .07, 90), (1.0, .16, 120), (.8, .22, 46), (3.0, .5, 60), (1.4, .35, 34)))]; at = [[] for _ in H_]
    for key in LINE:
        if key == REAR: continue
        s = 3.
        while s < LEN[key] - 3:
            for m_ in (1, -1):
                w = float(plan.noise(np.array([s * 1.]), np.array([m_ * 40.]), 14.)[0])
                if key == MAIN and (s < sx(330) or r.random() < .55): continue
                if r.random() < .42 + .7 * w:
                    x, y, z, h = rs(key, s, m_ * (float(lims(key, s)[0]) - .10)); i = int(r.choice(6, p=[.26, .24, .18, .12, .10, .10])); off = (0 if i < 3 else r.uniform(-.5, 0)); q = pt(key, s, m_ * (float(lims(key, s)[0]) - .10 + off))
                    if inside_c(q): zt = float(plan.z(*q)) - .115 - .020 if abs(off) < .3 else z0(*q) + .002; at[i].append(M4(q[0], q[1], zt, h + (math.pi if m_ > 0 else 0), (0, 0), r.uniform(.8, 1.2)))
                if r.random() < .30 + .6 * w and key != MAIN: o_ = m_ * float(r.choice((lims(key, s)[1] - .05, lims(key, s)[2] + .03, lims(key, s)[1] + r.uniform(.1, 1.3)))); q = pt(key, s + 1, o_); at[int(r.integers(3, 6))].append(M4(q[0], q[1], float(plan.z(*q)) + .012, r.uniform(0, 6.3), (0, 0), r.uniform(.7, 1.1)))
            s += r.uniform(1.4, 3.2)
    hz = HERO_ALL.buffer(2.6) if HEROES else None; at = [[M for M in X if hz is None or not shapely.contains_xy(hz, M[0, 3], M[1, 3])] for X in at]      # a heap is 3 m long: none may reach into a patch, the gutter lies lower there
    for i, m in enumerate(H_):
        if at[i]: add(f"WP_litter{i}", m, at[i], col=0, shadow=1)
def inside_c(q): return bool(shapely.contains_xy(C, q[0], q[1]))
# ------------------------------------------------------------------ guard rail along the slope of Mill Road
def guardrail():
    s0, s1, off = 486., 588., .46; pr = [(-.041, -.156), (-.041, -.128), (-.006, -.118), (.0, -.100), (.041, -.068), (.041, -.046), (.0, -.016), (-.006, .0), (.0, .016), (.041, .046), (.041, .068), (.0, .100), (-.006, .118), (-.041, .128), (-.041, .156)]; m = MB(40); m.edge = .2; S = np.arange(s0, s1 + .1, 3.81); m2 = MB(41); m2.edge = .1
    side = lambda s, o: rs("thru", s, -(float(lims("thru", s)[0]) + o)); nn = len(S)
    for i in range(nn - 1):
        a, b = S[i] - .16, S[i + 1] + .16; ss_ = np.linspace(a, b, 7); P = []
        sh, we, sag = RN.uniform(.85, 1.05), RN.uniform(.05, .55) ** 1.3, RN.choice((0, 0, 0, 0, .05, .10))
        for q in ss_:
            x, y, z, h = side(q, off); zz = np.interp(q, [s0, s0 + 7, s1 - 7, s1], [.16, .55, .55, .16]); t = (q - a) / (b - a); P.append((x, y, z + zz, h, sag * math.sin(t * math.pi) + .004 * (i % 2)))
        ring = np.array([[(x + math.cos(h + math.pi / 2) * (d + g), y + math.sin(h + math.pi / 2) * (d + g), z + e) for d, e in pr] for x, y, z, h, g in [(p[0], p[1], p[2], p[3], -p[4]) for p in P]]); n, k = ring.shape[:2]; j, l = np.meshgrid(np.arange(n - 1), np.arange(k - 1), indexing="ij"); j, l = j.ravel(), l.ravel(); du, dv = np.gradient(ring, axis=0), np.gradient(ring, axis=1); N = np.cross(du, dv); N /= np.linalg.norm(N, axis=2)[..., None]; pl = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]); uu = np.stack(np.broadcast_arrays((ss_ - a)[:, None] + i * 1.7, pl[None]), -1); g = lambda X: np.stack([X[j, l], X[j + 1, l], X[j + 1, l + 1], X[j, l + 1]], 1); col = np.zeros((n, k, 3)); col[..., 0] = sh; col[..., 1] = we + .25 * (np.abs(np.arange(k) - 7) > 5); col[[0, -1], :, 1] += .3; m.quads(g(ring), "P_rail", g(col), g(N), g(uu))
        for q, dz in [(S[i + 1] - .10, d) for d in (-.10, .10, -.03, .03)] + [(S[i + 1] + .06, d) for d in (-.10, .10)]: x, y, z, h = side(q, off - .012); zz = np.interp(q, [s0, s0 + 7, s1 - 7, s1], [.16, .55, .55, .16]); M = M4(x, y, z + zz + dz, h + math.pi); 
    for i, s in enumerate(np.arange(s0 + 1.2, s1 - 1, 1.905)):
        x, y, z, h = side(s, off + .20); zz = float(np.interp(s, [s0, s0 + 7, s1 - 7, s1], [.16, .55, .55, .16]))
        with m2.at(M=M4(x, y, z, h, (RN.uniform(-.03, .03), RN.uniform(-.03, .03)))):
            c = RN.uniform(.7, 1.); m2.bev = .008; m2.bx(-.075, .075, -.10, .06, -.4, zz + .19, "WP_wood", (c, c * .97, c * .92), along="z")
            if zz > .3: m2.bx(-.07, .07, .06, .165, zz - .17, zz + .17, "WP_wood", (c * .9, c * .87, c * .82), along="z"); m2.lathe([(0, .012), (.014, .012), (.018, 0)], "P_rail", (1, .3, 0), 10, 0, .200, zz, axis="y")
            if i % 6 == 2: m2.bx(-.045, .045, .19, .197, zz - .045, zz + .045, "P_reflect", K1)
    add("WP_rail", m, None); add("WP_railposts", dirt(m2, -99, 1, 0, 1), None)
# ------------------------------------------------------------------ the ends of the world: closed road, gates, bollards
def barricade():
    m = MB(50); m.edge = .3; m.bev = .004
    for s in (-1, 1): m.bx(s * .85 - .025, s * .85 + .025, -.025, .025, .04, 1.52, "P_galv", (1, .2, 0)); m.bx(s * .85 - .025, s * .85 + .025, -.60, .60, 0, .05, "P_galv", (1, .35, 0)); m.beam((s * .85, -.5, .04), (s * .85, 0, .55), .03, .03, "P_galv", (1, .3, 0)); m.bx(s * .85 - .2, s * .85 + .2, -.55, -.32, .05, .14, "WP_sandbag", W1, bev=.045)
    f = cell("stripes")
    for z in (.42, .90, 1.38): m.bx(-1.22, 1.22, -.052, -.028, z - .10, z + .10, "WP_wood_white", (.9, .9, .88), bev=.003, skip="S"); m.quads([[(-1.22, -.0525, z - .10), (1.22, -.0525, z - .10), (1.22, -.0525, z + .10), (-1.22, -.0525, z + .10)]], "WP_signs", W1, out=(0, -1, 0), uv=np.stack(f([0, 1, 1, 0], [.02, .02, .98, .98]), 1))
    return m
def bollard(): m = MB(52); m.edge = .2; m.lathe([(.12, 0), (.12, .06), (.095, .08), (.085, .12), (.075, .72), (.092, .74), (.092, .79), (.075, .81), (.085, .86), (.06, .93), (0, .955)], "P_lamp", (1, .12, 0), 24); return dirt(m, 0, .3, .4, .6)
def gate(w=3.9):
    """five-bar field gate, closed"""
    m = MB(53); m.bev = .006; c = lambda: (lambda q: (q, q * .97, q * .93))(m.rng.uniform(.75, 1.))
    for x in (-w / 2 - .12, w / 2 + .12): m.bx(x - .09, x + .09, -.09, .09, -.5, 1.45, "WP_wood", c(), along="z")
    for z in (.22, .42, .64, .88, 1.14): m.bx(-w / 2 + .03, w / 2 - .03, -.018, .018, z - .045, z + .045, "WP_wood", c())
    for x in (-w / 2 + .07, 0, w / 2 - .07): m.bx(x - .045, x + .045, -.04, -.018, .16, 1.22, "WP_wood", c(), along="z")
    m.beam((-w / 2 + .1, .03, .24), (0, .03, 1.12), .022, .085, "WP_wood", c()); m.beam((w / 2 - .1, .03, .24), (0, .03, 1.12), .022, .085, "WP_wood", c()); m.tube([(w / 2 - .02, -.05, .9), (w / 2 + .1, -.11, .86), (w / 2 + .2, -.05, .8), (w / 2 + .12, .10, .84)], .007, "P_rusty", (1, .4, 0), 6); [m.bx(-w / 2 - .06, -w / 2 + .35, -.052, -.042, z - .02, z + .02, "P_rusty", (1, .4, 0)) for z in (.24, 1.12)]; return m
def ends():
    B, Cn = [], []; x, y, z, h = rs(MAIN, sx(338), 0)
    for o in (-3.9, -1.3, 1.3, 3.9): x, y, z, h = rs(MAIN, sx(338) + .12 * abs(o), o); B.append(M4(x, y, z, face(h) + math.pi + RN.uniform(-.06, .06)))
    for o in (-1.35, 1.35): x, y, z, h = rs("thru", 6., o); B.append(M4(x, y, z, face(h) + math.pi + RN.uniform(-.08, .08)))
    add("WP_barricade", barricade(), B, col=1); r = random.Random(8)
    for i in range(9): x, y, z, h = rs(MAIN, sx(334) - i * 1.9 * 0 + r.uniform(-1, 1) * .5 + (i % 3) * 1.7, -4.4 + i * 1.1); Cn.append(M4(x, y, z, r.random() * 6, (r.uniform(-.02, .02), 0)))
    add("WP_cone", scan("cone0"), Cn[::2], col=1); add("WP_cone_b", scan("cone1"), Cn[1::2], col=1); m = MB(60); plate(m, "closed", 1.22, .386, 0, -.056, 1.15, r=.02); add("WP_closed", m, [B[1] @ trans(1.3, 0, 0), B[4] @ trans(1.35, 0, 0)])
    q = [plan.at(MAIN, LEN[MAIN] + 3.1, o) for o in (-3.2, -1.1, 1.1, 3.2)] if False else [tuple(np.array(plan.at(MAIN, LEN[MAIN], o)[:2]) + np.array([math.cos(plan.at(MAIN, LEN[MAIN])[2]), math.sin(plan.at(MAIN, LEN[MAIN])[2])]) * .75) for o in (-4.2, -2.1, 0, 2.1, 4.2)]; add("WP_bollard", bollard(), [M4(a, b, z0(a, b) + .01, 0, (RN.uniform(-.02, .02), RN.uniform(-.02, .02))) for a, b in q], col=1)
    G = [(REAR, 1.5, 0), (REAR, LEN[REAR] - 1.5, 0)]; add("WP_gate", gate(), [M4(*rs(k, s, 0)[:3], face(rs(k, s, 0)[3]) + (math.pi if s > 50 else 0)) for k, s, _ in G], col=1); m = MB(61); plate(m, "private", .70, .42, 0, -.05, .86, r=.02); add("WP_private", m, [M4(*rs(k, s, 0)[:3], face(rs(k, s, 0)[3]) + (0 if s > 50 else math.pi)) for k, s, _ in G])
    m = MB(62); m.bev = .008; [m.bx(s * .62 - .045, s * .62 + .045, -.045, .045, -.4, 1.75, "WP_wood", (.8, .76, .7), along="z") for s in (-1, 1)]; plate(m, "trail", 1.15, .805, 0, -.05, 1.25, r=.02, t=.03, back="WP_wood"); a = plan.at(MAIN, LEN[MAIN]); p = np.array(plan.at(MAIN, LEN[MAIN], -5.9)[:2]) + np.array([math.cos(a[2]), math.sin(a[2])]) * 4.3; add("WP_trail", dirt(m, 0, .4, .3, .7), [M4(p[0], p[1], float(plan.z(*p)), face(a[2]) + .25)], col=1); READS.append((float(p[0]), float(p[1])))
def READ():
    """little lines of text for things you can read"""
    o = []; x, y = 144.6 - 1.5, -16.72 + .62; o.append(("timetable", x, y, float(plan.z(x, y)) + 1.45, "Route 4, Town to Lake. The last bus left at 18:56, and it was not very full.")); x = 144.6 + 1.5; o.append(("notices", x, y, float(plan.z(x, y)) + 1.45, "Lost: grey cat, answers to Biscuit when he feels like it."))
    if READS: x, y = READS[0]; o.append(("trail", x, y, float(plan.z(x, y)) + 1.3, "Mill Pond Path. Footbridge 0.2 mi, Mill Pond 0.4 mi, Orchard Lane 0.5 mi."))
    return o
# ------------------------------------------------------------------ write
def write_mb(OUT, put):
    def part(name, P, n, uv, c, S, keys, at, opt):
        X = P.reshape(-1, 3); _, first, inv = np.unique(np.round(X * 2e4).astype(np.int64), axis=0, return_index=True, return_inverse=True); I = inv.reshape(-1, 3).astype(np.int32); us = np.unique(S); mp = np.zeros(len(keys), np.int32); mp[us] = np.arange(len(us)); n = n.reshape(-1, 3); n = n / np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]; put(name, X[first], I, n, uv.reshape(-1, 2), np.concatenate([c.reshape(-1, 3), np.ones((len(X), 1))], 1), mp[S], [["tile", ("WORLD_" if keys[i].startswith("P_") else "") + keys[i]] for i in us], at, opt)
    for name, m, at, opt in OUT:
        (P, n, uv, c, k), (P3, n3, uv3, c3, k3) = m.cat(); q = lambda a: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]]]); P, n, uv, c = (np.concatenate([q(a), b]) for a, b in ((P, P3), (n, n3), (uv, uv3), (c, c3))); S = np.concatenate([k, k, k3]); ar = np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-10; P, n, uv, c, S = P[ar], n[ar], uv[ar], c[ar], S[ar]; keys = list(m.keys); wd = np.isin(S, [i for i, x in enumerate(keys) if x in ("WP_pole", "WP_wood", "WP_wood_green", "WP_wood_white")]); uv = np.where(wd[:, None, None], uv[..., ::-1], uv)
        gl = np.isin(S, [i for i, x in enumerate(keys) if "glass" in x])        # Nanite cannot hold glass: own mesh
        for nm, sel in ((name, ~gl), (name + "_glass", gl)):
            if sel.any(): part(nm, P[sel], n[sel], uv[sel], c[sel], S[sel], keys, at, opt if nm == name else {})
def save():
    f = open(E + "WOBJ.bin", "wb"); J = dict(area="WORLD", meshes=[], leaf={}, cls={}, glass={}, tile={}, mat={}); FL = np.array([1., -1., 1.]); FM = np.diag([1., -1., 1., 1.]); st = 0; only = next((a[5:] for a in sys.argv if a.startswith("only=")), None)
    def put(name, P, I, N, U, C, S, slots, Ms, opt):
        nonlocal st
        r = dict(name=name, nv=len(P), nt=len(I), off=f.tell(), slots=slots, cscale=1, size=(P.max(0) - P.min(0)).tolist(), **(dict(opt=opt) if opt else {})); ct = np.zeros(3)
        if Ms is None: ct = (P.max(0) + P.min(0)) / 2; r["at"] = [float(ct[0] * 100), float(-ct[1] * 100), float(ct[2] * 100)]
        else: X = FM @ np.stack(Ms) @ FM; X[:, :3, 3] *= 100; X.astype(np.float32).tofile(f"{E}/{name}.inst"); r["inst"] = len(X)
        for a in ((P - ct) * 100 * FL, I, N * FL, U * [1, -1] + [0, 1], np.clip(C, 0, 1), S): f.write(np.ascontiguousarray(a, dtype=np.int32 if a is I or a is S else np.float32).tobytes())
        J["meshes"].append(r); st += len(I) * (1 if Ms is None else len(Ms))
    write_mb(OUT, put)
    for g, L in WIRES.items():
        o = np.cumsum([0] + [len(l[0]) for l in L]); P = np.concatenate([l[0] for l in L]); I = np.concatenate([l[1] + a for l, a in zip(L, o)]).astype(np.int32); q = I.ravel(); N, U, C = (np.concatenate([l[i] for l in L])[q] for i in (2, 3, 4)); U = U * [1, -1] + [0, 1]; put("WP_wire_" + g, P, I, N, U, C, np.zeros(len(I), np.int32), [["tile", "WP_wire"]], None, dict(col=0, shadow=0))
    f.close(); json.dump(J, open(E + "WOBJ.json", "w")); print(f"props {time.time() - T0:.0f}s: {len(J['meshes'])} meshes, {sum(m['nt'] for m in J['meshes'])} triangles, {st} placed, {round(os.path.getsize(E + 'WOBJ.bin') / 1e6)} MB, biggest", sorted(((m["nt"], m["name"]) for m in J["meshes"]), reverse=True)[:6])
if __name__ == "__main__":
    poles(); drops(); signs(); main_street(); hydrants(); letterboxes(); furniture(); covers(); under(); tar(); litter(); guardrail(); ends(); save()
    B = [dict(id=f"WORLD_bench{i}", type="sit", eye=[s["x"] + math.cos(s["face"]) * .05, s["y"] + math.sin(s["face"]) * .05, s["z"] + 1.18], yaw=round(math.degrees(s["face"]), 1), stand=[s["x"] + math.cos(s["face"]) * .75, s["y"] + math.sin(s["face"]) * .75]) for i, s in enumerate(SITS)]
    B += [dict(id=f"WORLD_{k}", type="read", at=[x, y, z], text=t) for k, x, y, z, t in READ()]; json.dump({"things": B}, open(ROOT + "/world/interact/WORLD.json", "w"), indent=1)
    Zn = [dict(poly=[[144.6 - 2.3, -16.95], [144.6 + 1.9, -16.95], [144.6 + 1.9, -14.95], [144.6 - 2.3, -14.95]], kind="hard")]; os.makedirs(ROOT + "/world/zones", exist_ok=True)
    for n, m, at, o in OUT:
        r = dict(WP_padbox=.78, WP_bench=.9, WP_collection=.35, WP_pedestal=.16, WP_hydrant=.2, WP_hydrant_b=.2, WP_acorn=.2).get(n)
        if r: Zn += [dict(poly=[[float(M[0, 3]) + r * a, float(M[1, 3]) + r * b] for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], kind="hard") for M in at]
        if n.startswith("WP_pole_"): Zn.append(dict(poly=[[float(at[0][0, 3]) + (1.2 if n.startswith("WP_pole_F") else 2.6) * math.cos(t), float(at[0][1, 3]) + (1.2 if n.startswith("WP_pole_F") else 2.6) * math.sin(t)] for t in np.arange(8) * math.pi / 4], kind="notree"))
    json.dump(Zn, open(ROOT + "/world/zones/WORLD.json", "w"))
