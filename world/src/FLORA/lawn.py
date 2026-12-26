"""Lawn and meadow patches: one mesh = one square of grass, made of thousands of true blades (film LAWN prototypes), edges ragged so that neighbours interlock.
G_mown_a..f (1 m), G_mown_h* (.5 m), G_mown_q* (.25 m), G_wild (1 m, 15-30 cm, not mown), G_edge (fence feet, .5 m), G_meadow (2 m, 40-80 cm with flowers and seed heads), G_far (4 m for the views)"""
import numpy as np, math, fl, lawn_protos as L
from fl import nrm
from scipy.spatial import cKDTree
_P = {}
def protos():
    if not _P:
        for nm, cls, lv, b, p in L.library(): _P.setdefault((cls, lv), []).append(p)
    return _P
def wuv(V, ph, w=None):
    """wind data in the UV: u = phase / 2 pi, v = weight (1 at 6.5 cm, film LAWN), 0 on things that lie on the soil"""
    W = np.clip(V[:, 2] / .065, 0, 2.2) ** 1.7; return np.stack([(ph / 6.283) % 1, W if w is None else np.where(w > 0, W, 0)], 1)
def quads(p): f = p["f"]; return np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]) if (f[:, 0] != f[:, 3]).any() else f[:, :3]
def stamp(m, ps, r, x, y, s=1., sz=1., tint=1., tilt=.06):
    """puts prototypes of the list ps at x, y with random turn"""
    n = len(x); s = np.broadcast_to(s, (n,)); sz = np.broadcast_to(sz, (n,)); tint = np.broadcast_to(np.asarray(tint, float), (n, 3)) if np.ndim(tint) < 2 else tint; k = r.integers(0, len(ps), n); az = r.uniform(0, 6.283, n); c, q = np.cos(az), np.sin(az); tx, ty = r.normal(0, tilt, n), r.normal(0, tilt, n)
    for j in np.unique(k):
        i = np.nonzero(k == j)[0]; p = ps[j]; v = p["v"]; N = len(v); X = (v[None, :, 0] * c[i, None] - v[None, :, 1] * q[i, None]) * s[i, None]; Y = (v[None, :, 0] * q[i, None] + v[None, :, 1] * c[i, None]) * s[i, None]; Z = v[None, :, 2] * (s * sz)[i, None]; V = np.stack([X + x[i, None] + Z * tx[i, None], Y + y[i, None] + Z * ty[i, None], Z], -1).reshape(-1, 3)
        t = quads(p); T = (t[None] + (np.arange(len(i)) * N)[:, None, None]).reshape(-1, 3); C = (p["col"][None, :, :3] * tint[i][:, None]).reshape(-1, 3); m.add(V, T, C, ("blade", "blade"), wuv(V, (p["ph"][None] + r.uniform(0, 6.283, (len(i), 1))).ravel(), np.tile(p["w"], len(i))), a=np.tile(p["col"][:, 3], len(i)))
    return m
def jit(r, size, dens, clump=0., clear=None):
    """blue-noise-like points in a square centred on 0, density per m2, clump 0..1 thins them by a soft pattern"""
    n = max(1, int(round(math.sqrt(dens) * size))); g = (np.stack(np.meshgrid(np.arange(n), np.arange(n)), -1).reshape(-1, 2) + r.uniform(.02, .98, (n * n, 2))) / n * size - size / 2; x, y = g.T
    if clump: w = sum(np.sin(x * a + y * b + c) for a, b, c in zip(r.normal(0, 7 / size, 5), r.normal(0, 7 / size, 5), r.uniform(0, 6.28, 5))) / 3; k = r.random(len(x)) < 1 - clump * np.clip(.5 - w, 0, 1); x, y = x[k], y[k]
    return x, y
def tone(r, x, y, amt=.10, size=.6):
    w = sum(np.sin(x * a + y * b + c) for a, b, c in zip(r.normal(0, 3 / size, 4), r.normal(0, 3 / size, 4), r.uniform(0, 6.28, 4))) / 2.4; return np.exp(np.stack([w * amt * 1.2, w * amt * .7, w * amt * .2], 1)) * np.exp(r.normal(0, .05, (len(x), 1)))
def fld(r, n=7):
    """a soft random field, about -1..1. field(x, y, metres per wave)"""
    A_ = r.normal(0, 1, (n, 2)); A_ /= np.linalg.norm(A_, axis=1, keepdims=True); A_ *= r.uniform(.6, 1.5, (n, 1)); c = r.uniform(0, 6.283, n)
    return lambda x, y, w: sum(np.sin((x * a + y * b) * 6.283 / w + k + .9 * np.sin((x * b - y * a) * 4.1 / w + 2 * k)) for (a, b), k in zip(A_, c)) / (n * .5) ** .5 / 1.6
ROWS4 = (0, .36, .74, 1)
def ribbons(m, b):
    p = b.out(); m.add(p["v"], quads(p), p["col"][:, :3], ("blade", "blade"), wuv(p["v"], p["ph"], p["w"]), a=p["col"][:, 3])
MIX = [((.046, .100, .022), .30), ((.074, .155, .026), .40), ((.112, .200, .030), .22), ((.150, .205, .042), .08)]      # kentucky blue, rye, annual meadow grass, a yellowish one
def mown(v, size=1., weeds=1., dens=1., patch=None, H=.052):
    """closed mown sward, 4 cm to 8 cm, about 27 000 green blades per m2 over a mat of dead ones. patch: "dry" (straw-yellow spot) or "thin" (soil and moss show), always with a soft border inside the square, so that squares never show"""
    r = np.random.default_rng(300 + v * 7 + int(size * 100)); m = fl.M(); hs = size / 2; f1, f2, f3, f4, f5 = [fld(r) for _ in range(5)]
    if patch:
        n_ = r.integers(2, 5); px, py, pr = r.uniform(-.2, .2, n_) * size, r.uniform(-.2, .2, n_) * size, r.uniform(.14, .29, n_) * size
        def Y(x, y):
            d = np.min([np.hypot(x - a, (y - b) * 1.25) / q for a, b, q in zip(px, py, pr)], 0) + .38 * f5(x, y, .22) + .2 * f5(y, x, .08); return np.clip(1.35 - d, 0, 1) * np.clip((hs * .97 - np.maximum(abs(x), abs(y))) / (.16 * size), 0, 1)
    else: Y = lambda x, y: x * 0
    thin = patch == "thin"
    # shoots of three leaves, denser and thinner by the hand's breadth
    n = int(10400 * dens * size * size); x, y = r.uniform(-hs - .012, hs + .012, (2, n)); d = f1(x, y, .11) * .32 + f2(x, y, .34) * .16; yy = Y(x, y); keep = r.random(n) < np.clip(.80 + d, .25, 1) * (1 - yy * (.86 if thin else .38)); x, y, yy = x[keep], y[keep], yy[keep]; n = len(x)
    j = np.tile(np.arange(3), n); i = np.repeat(np.arange(n), 3); N = len(i); tall = np.clip(1 + .16 * f3(x, y, .19) + .22 * np.clip(f1(x, y, .11), 0, 1) - .22 * yy, .6, 1.5)[i]; X, Y_ = x[i] + r.normal(0, .0016, N), y[i] + r.normal(0, .0016, N); yb = yy[i]
    kind = np.clip(.5 + .33 * f2(x, y, .27) + r.normal(0, .17, n), 0, .999)[i]; edges = np.cumsum([w for _, w in MIX]); g = np.searchsorted(edges, kind).clip(0, 3); col = np.array([c for c, _ in MIX])[g]
    col = col * np.exp(r.normal(0, .17, (N, 1))) * np.exp(r.normal(0, .10, (N, 1)) * np.array([1., .25, -.5])) * np.exp(f3(X, Y_, .5)[:, None] * np.array([.10, .05, 0.]))
    flop = 3.1416 * f4(x, y, .42)[i]; az = r.uniform(0, 6.283, N); az = np.arctan2(np.sin(az) + .75 * np.sin(flop), np.cos(az) + .75 * np.cos(flop)); th = np.array([14., 32, 54])[j] + r.normal(0, 13, N); kp = np.array([26., 55, 62])[j] * r.uniform(.2, 1.8, N); Ln = np.array([.062, .070, .060])[j] * r.normal(1, .24, N).clip(.5, 1.7) * tall * (H / .052)
    W = np.array([.0021, .0030, .0022, .0034])[g] * r.normal(1, .2, N).clip(.55, 1.6) * 1.15; cut = (np.cos(np.radians(th + kp * .4)) * Ln > H * .8 * tall) & (r.random(N) < .55)
    st = L.STRAW[r.integers(0, 6, N)]; dry = r.random(N) < .05 + yb * (.35 if thin else .62); col = np.where(dry[:, None], st * r.uniform(.6, 1.05, (N, 1)), col); pale = (yb * .55 * ~dry)[:, None]; col = col * (1 - pale) + pale * np.array([.235, .225, .075])
    z0 = r.uniform(0, .006, N); b = L.Bag(); L.sweep(b, r, np.stack([X, Y_, z0], 1), az, Ln, W, np.abs(th), kp, rows=ROWS4, cols=2, fold=0., col=col, tipc=(L.STRAW[r.integers(0, 4, N)], np.where(r.random(N) < .16 + .3 * yb, r.uniform(.3, .9, N), 0), r.uniform(.1, .4, N)), cut=cut, sheath=.35, trans=np.where(dry, .35, .5)); ribbons(m, b)
    # the dead mat below: short straw lying in all directions, grey-brown lower down
    k = int(6200 * size * size); x, y = r.uniform(-hs, hs, (2, k)); yy = Y(x, y); ex = r.random(k) < .62 + .38 * yy; x, y, yy = x[ex], y[ex], yy[ex]; k = len(x); c = L.STRAW[r.integers(0, 6, k)] * r.lognormal(-.55, .35, (k, 1)) * (1 + .5 * yy[:, None])
    b = L.Bag(); L.sweep(b, r, np.stack([x, y, r.uniform(.001, .012, k)], 1), r.uniform(0, 6.283, k), r.lognormal(-3.25, .45, k).clip(.012, .10), r.uniform(.0012, .0034, k), r.uniform(68, 98, k), r.uniform(-30, 45, k), rows=(0, .5, 1), cols=2, fold=0., col=c.clip(.02, .5), sheath=0, trans=.25, wx=0); ribbons(m, b)
    P = protos()
    def spot(k, n, s=1., where=None):
        n = r.poisson(n * size * size * weeds)
        if n: stamp(m, k, r, r.uniform(-.5, .5, n) * size * .9, r.uniform(-.5, .5, n) * size * .9, r.uniform(.85, 1.2, n) * s, 1.)
    if weeds: spot(P["dand", 0], .45); spot(P["dandf", 0], .3); spot(P["plan", 0], .45); spot(P["crab", 0], .8); spot(P["annua", 0], 5); spot(P["fine", 0], 6)
    if thin:
        q = 60; x, y = r.uniform(-hs, hs, (2, 400)); w = Y(x, y) > r.uniform(.35, 1, 400); x, y = x[w][:q], y[w][:q]
        if len(x): stamp(m, P["moss", 0], r, x, y, r.uniform(.5, 1., len(x)), 1.)
    return m
def carpet(v, R_=.46):
    """white clover running through the grass: thick in the middle, single leaves at the rim, a few heads"""
    r = np.random.default_rng(900 + v); P = protos(); m = fl.M(); f = fld(r); n = 90; a, q = r.uniform(0, 6.283, n), R_ * r.random(n) ** .62; k = r.random(n) < np.clip(1.25 - q / R_ + .3 * f(q * np.cos(a), q * np.sin(a), .3), 0, 1); x, y = (q * np.cos(a))[k], (q * np.sin(a))[k] * .85
    stamp(m, P["clover", 1], r, x, y, r.uniform(.62, .85, len(x)), r.uniform(1.0, 1.35, len(x)), (.88, 1.0, .50)); h = 5 + 2 * v; stamp(m, P["clovh", 0], r, *(r.normal(0, .19, (2, h))), 1.05, 1.); return m
def blades(m, r, x, y, Ln, W, c0, c1, th=(12, 11), kap=(15, 80), K=6, tr=.45, tip=.25):
    """long blades, one ribbon each: x, y root positions"""
    b = L.Bag(); n = len(x); az = r.uniform(0, 6.283, n); col = c0 * np.exp(r.normal(0, .16, (n, 1))) * np.exp(r.normal(0, .06, (n, 3))); f = r.random(n)[:, None]; col = col * (1 - f) + c1 * f * np.exp(r.normal(0, .12, (n, 1)))
    L.sweep(b, r, np.stack([x, y, 0 * x], 1), az, Ln, np.broadcast_to(W, (n,)) * r.uniform(.7, 1.25, n), np.abs(r.normal(th[0], th[1], n)), r.uniform(*kap, n), rows=np.linspace(0, 1, K + 1)[1:], cols=3, fold=.2, col=col, tipc=(L.STRAW[r.integers(0, 4, n)], np.where(r.random(n) < tip, r.uniform(.3, .9, n), 0), r.uniform(.1, .4, n)), trans=tr, waver=0.); p = b.out(); m.add(p["v"], quads(p), p["col"][:, :3], ("blade", "blade"), wuv(p["v"], p["ph"]), a=p["col"][:, 3]); return m
def heads(m, r, x, y, H, kind="fescue"):
    """flowering grass stalks with an open or a dense head"""
    n = len(x); b = L.Bag(); az = r.uniform(0, 6.283, n); base = np.stack([x, y, 0 * x], 1); V = L.sweep(b, r, base, az, H, np.full(n, .0014), r.uniform(1, 10, n), r.uniform(2, 22, n), rows=np.linspace(0, 1, 7)[1:], cols=2, fold=0, prof=lambda s: 1 - .5 * s, col=np.tile([[.17, .20, .08]], (n, 1)) * r.uniform(.8, 1.3, (n, 1)), sheath=0, trans=.3); ax = V.mean(2); k = 34 if kind == "fescue" else 60; i = np.repeat(np.arange(n), k); f = r.random(len(i)); a, e = ax[i, 3 if kind == "fescue" else 4], ax[i, 5]; p = a * (1 - f[:, None]) + e * f[:, None]; a2 = r.uniform(0, 6.283, len(i)); d = ((1 - f) * .030 + .004 if kind == "fescue" else np.full(len(i), .0035)) * (H[i] / .6); w = r.random(len(i)); p = p + np.stack([np.cos(a2) * d * w, np.sin(a2) * d * w, d * w * .35], 1)
    L.sweep(b, r, p, a2, r.uniform(.006, .011, len(i)), np.full(len(i), .0021), r.uniform(5, 50, len(i)), np.zeros(len(i)), rows=(0, .5, 1), cols=2, fold=0, prof=lambda s: .25 + .75 * np.sin(np.pi * np.clip(s, .05, .95)), col=(np.array([.30, .22, .15]) if kind == "fescue" else np.array([.24, .27, .13]))[None] * np.exp(r.normal(0, .18, (len(i), 1))), sheath=0, trans=.4, twist=r.uniform(-1, 1, len(i)), wx=1.); q = b.out(); near = cKDTree(np.stack([x, y], 1)).query(q["v"][:, :2])[1]; m.add(q["v"], quads(q), q["col"][:, :3], ("blade", "blade"), wuv(q["v"], near * 2.4), a=q["col"][:, 3]); return m
GA, GB, GC = np.array([.060, .112, .036]), np.array([.098, .150, .046]), np.array([.17, .175, .072])
def wild(v, size=1., H=.22, dens=1700, edge=False, seedheads=9):
    """grass nobody mows: tufts of different height, leaning, straw at the foot"""
    r = np.random.default_rng(500 + v * 13 + int(size * 100)); P = protos(); m = fl.M(); nt = int(26 * size * size); tx, ty = jit(r, size * 1.02, 26); th = H * np.clip(r.lognormal(0, .34, len(tx)), .45, 1.9); n = int(dens * size * size); i = r.integers(0, len(tx), n); q = np.abs(r.normal(0, .062, n)); a = r.uniform(0, 6.283, n); x, y = tx[i] + q * np.cos(a), ty[i] + q * np.sin(a)
    blades(m, r, x, y, th[i] * r.uniform(.6, 1.45, n), r.choice([.0028, .0040, .0058], n, p=(.45, .4, .15)), GA, GB, th=(9, 12), kap=(20, 105), K=7); x, y = jit(r, size, 45); stamp(m, P["turf", 0], r, x, y, 1.15, 1.35, tone(r, x, y)); x, y = jit(r, size, 22); stamp(m, P["thatch", 0], r, x, y, 1.3, 1.6, .85); x, y = jit(r, size, 9, .4); stamp(m, P["dead", 0], r, x, y, 1.6, 2.2)
    k = r.poisson(seedheads * size * size)
    if k: heads(m, r, r.uniform(-.5, .5, k) * size, r.uniform(-.5, .5, k) * size, H * r.uniform(1.4, 2.4, k), "fescue" if v % 2 else "timothy")
    return m
def flower(m, r, x, y, H, kind):
    """meadow flowers with stem, leaves and true petals"""
    import gen, species as SP; n = len(x); mb = gen.MB(); p0 = np.stack([x, y, 0 * x], 1); d = nrm(np.stack([r.normal(0, .10, n), r.normal(0, .10, n), np.ones(n)], 1)); Pt = gen.grow(r, p0, d, H, 7, .02, .07); gen.tubes(mb, Pt, np.linspace(.0013, .0008, 7)[None], 4, np.broadcast_to((.10, .145, .05), (n, 3)), "stem"); c = Pt[:, -1]; ax = nrm(Pt[:, -1] - Pt[:, -2] + r.normal(0, .25, (n, 3)))
    i, u, p, dd, _ = gen.children(r, Pt, H, 16 if kind != "poppy" else 9, .05, .7, .7); gen.blades(mb, r, p, dd, r.uniform(.03, .08, len(p)), .005, np.array(GA), np.array(GB), grav=.4, K=4, m="blade")
    if kind == "daisy": SP.florets(mb, r, c, ax, r.uniform(.016, .021, n), np.array([.78, .78, .74]), np.array([.84, .84, .82]), 17, cup=.05, curl=.15); gen.ball(mb, r, c + ax * .001, np.full(n, .0052), np.array([.75, .44, .02]), "petal", seg=8, ring=4, sq=(1, 1, .6), axis=ax)
    elif kind == "butter": SP.florets(mb, r, c, ax, r.uniform(.010, .013, n), np.array([.78, .55, .01]), np.array([.85, .62, .02]), 5, rows=2, cup=.55, curl=.1); gen.ball(mb, r, c + ax * .002, np.full(n, .003), np.array([.55, .45, .04]), "petal", seg=6, ring=3, axis=ax)
    elif kind == "poppy": SP.florets(mb, r, c, ax, r.uniform(.030, .040, n), np.array([.42, .012, .006]), np.array([.62, .035, .012]), 4, rows=3, cup=.55, curl=-.2); gen.ball(mb, r, c + ax * .006, np.full(n, .006), np.array([.03, .035, .02]), "petal", seg=8, ring=4, axis=ax)
    elif kind == "corn": SP.florets(mb, r, c, ax, r.uniform(.014, .019, n), np.array([.07, .10, .42]), np.array([.12, .17, .62]), 10, rows=1, cup=.45, curl=.3); gen.ball(mb, r, c - ax * .004, np.full(n, .005), np.array([.08, .11, .05]), "stem", seg=6, ring=4, axis=ax, sq=(1, 1, 1.4))
    elif kind == "clover": k = 46; q = nrm(r.normal(size=(n * k, 3)) + UP3 * .35); ii = np.repeat(np.arange(n), k); gen.petals(mb, r, c[ii] + q * .003, q, nrm(q + r.normal(0, .3, q.shape)), .0085, .0022, np.array([.55, .38, .42]), np.array([.46, .13, .27]), cup=1.2, curl=-.2, rows=1)
    elif kind == "umbel":        # cow parsley: rays, umbellets, tiny white flowers
        k = 11; ii = np.repeat(np.arange(n), k); az = np.tile(np.arange(k), n) * 2.39996; rr = np.sqrt((np.tile(np.arange(k), n) + .5) / k) * .034; a, b = gen.perp(ax); q = c[ii] + (a[ii] * np.cos(az)[:, None] + b[ii] * np.sin(az)[:, None]) * rr[:, None] + ax[ii] * .026; gen.tubes(mb, np.stack([c[ii], q], 1), np.full((1, 2), .0005), 3, np.broadcast_to((.12, .17, .06), (len(ii), 3)), "stem"); j = np.repeat(np.arange(len(q)), 9); e = q[j] + r.normal(0, .0045, (len(j), 3)) * [1, 1, .35]; SP.florets(mb, r, e, ax[ii][j] + r.normal(0, .3, (len(j), 3)), .0026, np.array([.74, .76, .70]), np.array([.80, .82, .78]), 4)
    elif kind == "sorrel": k = 40; f = r.random((n, k)); q, _ = gen.at(Pt, np.repeat(np.arange(n), k), .55 + .44 * f.ravel()); gen.ball(mb, r, q + r.normal(0, .007, q.shape), np.full(len(q), .0024), np.array([.33, .10, .06]), "petal", seg=4, ring=2, sq=(1, .4, 1))
    t = fl.from_mb(mb, None, .55, lambda s: ("blade", "blade")); tr = cKDTree(np.stack([x, y], 1))
    for V, T, N, U, C, S in t.p: m.add(V, T - T.min(), C[:, :3], ("blade", "blade"), wuv(V, tr.query(V[:, :2])[1] * 2.4 + 1), N, C[:, 3])
    return m
UP3 = np.array([0, 0, 1.])
def meadow(v, size=2.):
    r = np.random.default_rng(700 + v); m = wild(v, size, .42, 1050, seedheads=26); mix = (("daisy", 9, .45), ("butter", 9, .42), ("clover", 6, .30), ("sorrel", 3, .6)) if v % 4 == 0 else (("umbel", 5, .72), ("butter", 7, .45)) if v % 4 == 1 else (("poppy", 4, .48), ("corn", 5, .50), ("daisy", 5, .45)) if v % 4 == 2 else (("sorrel", 5, .62), ("clover", 3, .3))
    for k, n, H in mix:
        n = r.poisson(n * size * size * .8); cx, cy = r.uniform(-.4, .4, (2, 4)) * size; i = r.integers(0, 4, n); sp = np.where(r.random(n) < .7, .22 * size, .5 * size); x, y = np.clip(cx[i] + r.normal(0, 1, n) * sp, -size / 2, size / 2), np.clip(cy[i] + r.normal(0, 1, n) * sp, -size / 2, size / 2)
        if n: flower(m, r, x, y, H * r.uniform(.75, 1.25, n), k)
    return m
def rim(v, wildg=False, L_=.5, W=.24):
    """strip that closes the lawn against pavement, kerb, wall: origin on the edge, +Y into the grass. a little taller, some blades hang over the edge"""
    r = np.random.default_rng(900 + v + 50 * wildg); P = protos(); m = fl.M(); n = int((15 if not wildg else 18) * L_ / .5); x, y = r.uniform(-L_ / 2, L_ / 2, n), W * r.random(n) ** 1.15 + .012; H = 1.6 if wildg else 1.12; stamp(m, P["turf", 0], r, x, y, r.uniform(.8, 1.05, n), H * r.uniform(.8, 1.35, n), tone(r, x, y))
    k = int(9 * L_ / .5); x, y = r.uniform(-L_ / 2, L_ / 2, k), W * r.random(k); stamp(m, P["edge", 0], r, x, y, .85, r.uniform(.6, 1.1, k) * H * .8, tone(r, x, y)); k = 7; stamp(m, P["thatch", 0], r, r.uniform(-L_ / 2, L_ / 2, k), W * r.random(k) + .03, .8, .7, .8); k = 3; stamp(m, P["dead", 0], r, r.uniform(-L_ / 2, L_ / 2, k), W * r.random(k) + .02, .8, .9)
    if r.random() < .5: stamp(m, P["dand", 0] + P["plan", 0], r, r.uniform(-.2, .2, 1), r.uniform(.05, .2, 1), .8, .9)
    if wildg: k = 260; blades(m, r, r.uniform(-L_ / 2, L_ / 2, k), W * r.random(k), .16 * r.lognormal(0, .35, k), r.choice([.0028, .004, .005], k), GA, GB, th=(12, 13), kap=(20, 100))
    return m
def make(rough=False):
    o = {}
    for v in range(6): o[f"G_mown_{'abcdef'[v]}"] = mown(v)
    for v in range(4): o[f"G_mown_dry_{'abcd'[v]}"] = mown(20 + v, patch="dry")
    for v in range(3): o[f"G_mown_thin_{'abc'[v]}"] = mown(26 + v, patch="thin")
    for v in range(2): o[f"G_mown_h{v}"] = mown(30 + v, .5); o[f"G_mown_q{v}"] = mown(40 + v, .25, 0)
    for v in range(3): o[f"G_mown_hd{v}"] = mown(33 + v, .5, patch=("dry", "thin", "dry")[v])
    for v in range(3): o[f"G_clov_{'abc'[v]}"] = carpet(v)
    for v in range(2 if rough else 4): o[f"G_wild_{'abcd'[v]}"] = wild(v)
    for v in range(3): o[f"G_rim_{'abc'[v]}"] = rim(v); o[f"G_rimw_{'abc'[v]}"] = rim(v, True)
    for v in range(2): o[f"G_wild_q{v}"] = wild(20 + v, .25, .18, 2200, seedheads=8)
    for v in range(2): o[f"G_edge_{'ab'[v]}"] = wild(10 + v, .5, .17, 2300, seedheads=14)
    for v in range(2 if rough else 4): o[f"G_meadow_{'abcd'[v]}"] = meadow(v)
    return o
if __name__ == "__main__":
    import time, sys; t = time.time(); o = make("rough" in sys.argv)
    for k, m in o.items(): print(k, m.nt, np.round(m.bounds()[1] - m.bounds()[0], 2), [s[1] for s in m.slots])
    print(f"{time.time()-t:.1f}s"); fl.write("lawn", o); print(f"{time.time()-t:.1f}s")
