"""planting of the hero patch from FLORA's meshes: FLORA's own FL_CREEK planting put on the finished ground, taken off gravel, water and path, plus what the photos show: leaves everywhere, twigs, slim trees leaning over the water
-> assets/flora/out/plant/FL_CREEKP (same format, ue_flora.py plant FL_CREEKP)"""
import json, os, glob, math, numpy as np, pg; from pg import F, at, HZ, noise, ss, g
SRC = pg.R + "/assets/flora/out/plant/FL_CREEK/"; DST = pg.R + "/assets/flora/out/plant/FL_CREEKP/"; os.makedirs(DST, exist_ok=True); [os.remove(f) for f in glob.glob(DST + "*")]; rng = np.random.default_rng(5); J = json.load(open(SRC + "plants.json")); OUT = {}; REC = {r["mesh"]: r for r in J["plants"]}
from placed import PLACED
BC = pg.BC; S = pg.stones(); big = S[S[:, 3] > .16]
def f(n, x, y, far): i = pg.inside(x, y); o = np.full(np.shape(x), float(far)); o[i] = at(n, x[i], y[i]); return o
def fields(x, y):
    u, s = pg.plan.creek_uv(x, y); d, ps = pg.dist(pg.plan.PATH, x, y); hw = np.where(np.abs(u) < 14, HZ(x, y) - pg.plan._water_s(s), 9); return dict(u=np.abs(u) - pg.plan.creek_hw(s), us=u, s=s, d=d, ps=ps, hw=hw, grav=f("grav", x, y, 0), tread=f("tread", x, y, 0), mud=f("mud", x, y, 0), moss=f("moss", x, y, 0))
def frame(x, y, yaw, sc, tilt=None, dz=0., lean=(0, 0), z=None):
    """(n,4,4) film matrices"""
    n = len(x); z = HZ(x, y) + dz if z is None else np.broadcast_to(z, n); e = .15; gx, gy = (HZ(x + e, y) - HZ(x - e, y)) / (2 * e), (HZ(x, y + e) - HZ(x, y - e)) / (2 * e); t = 1. if tilt else 0.; N = np.stack([-gx * t + np.broadcast_to(lean[0], n), -gy * t + np.broadcast_to(lean[1], n), np.ones(n)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); a = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 1); a -= N * (a * N).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; M[:, :3, 0], M[:, :3, 1], M[:, :3, 2] = a * sc[:, None], np.cross(N, a) * sc[:, None], N * sc[:, None]; M[:, :3, 3] = np.stack([x, y, z], 1); return M
def slope(x, y): e = .4; return np.hypot((HZ(x + e, y) - HZ(x - e, y)) / (2 * e), (HZ(x, y + e) - HZ(x, y - e)) / (2 * e))
def put(mesh, M):
    if mesh[:2] == "T_" and len(M) and np.hypot(M[:, 0, 3] - BC[0], M[:, 1, 3] - BC[1]).min() < 60 and "whip" not in mesh: M[:, 2, 3] -= np.clip(slope(M[:, 0, 3], M[:, 1, 3]), 0, 1.2) * (.08 if mesh[:4] == "T_ck" else .34)      # on a bank the trunk stands deeper, or its roots stick out into the air
    len(M) and OUT.setdefault(mesh, []).append(M)
Y = np.diag([1., -1, 1, 1])
# 1. FLORA's planting, moved onto the finished ground. Within 46 m her garden trees give way to forest grown ones (ptrees.py) at the same spots
FOREST = dict(T_maple=["T_ckmaple_a", "T_ckmaple_b", "T_ckmaple_c"], T_linden=["T_ckmaple_a", "T_ckbeech_a"], T_oak=["T_ckoak_a", "T_ckmaple_c"], T_hornb=["T_ckbeech_a", "T_ckbeech_b"], T_birch=["T_ckbirch_a"], T_spruce=["T_ckhem_a", "T_ckbeech_b", "T_ckmaple_b"], T_pine=["T_ckhem_a", "T_ckbeech_a"], T_young=["T_ckpole_a", "T_ckpole_b", "T_ckwhip_a"], T_alder=["T_ckmaple_b", "T_ckbeech_b"], T_willow=["T_ckmaple_b"], T_cherry=["T_ckbirch_a"], T_plum=["T_ckpole_b"], T_snag=["T_ckpole_a"])
from_ = {}
for r in J["plants"]:
    X = np.fromfile(SRC + r["file"] + ".inst", "f4").reshape(-1, 4, 4).astype(float); X = Y @ X @ Y; X[:, :3, 3] *= .01; x, y = X[:, 0, 3], X[:, 1, 3]; d = np.hypot(x - BC[0], y - BC[1]); n = r["mesh"]; k = d < (150 if n[0] == "T" else 60); X, x, y, d = X[k], x[k], y[k], d[k]
    if not len(X): continue
    q = fields(x, y); near = pg.inside(x, y); z0 = np.where(near, pg.plan.z(x, y), 0); X[:, 2, 3] += np.where(near, HZ(x, y) - z0, 0); rs = rng.random(len(X)); wet = (q["hw"] < .12) | (q["grav"] > .35)
    if n[0] == "T":
        ok = (q["u"] > .5) & (q["d"] > 1.25) & ~(wet & near) & (n[:7] != "T_hazel") if True else 0; f_ = (d < 46) & ok; far_ = (d >= 46); fam = n.rsplit("_", 1)[0]; l = FOREST.get(fam)
        if l and f_.any():
            m = rng.integers(0, len(l), len(X))
            for i, nm in enumerate(l): j = f_ & (m == i); c = int(j.sum()); c and put(nm, frame(x[j], y[j], rng.uniform(0, 6.283, c), rng.uniform(.84, 1.14, c), None, -.10, (rng.normal(0, .02, c), rng.normal(0, .02, c))))
        if fam in ("T_spruce", "T_pine"):      # conifers behind each other are a black wall. In the photos the wood behind is bright leaves with light in them
            m = rng.random(len(X)); put(n, X[far_ & (m < .3)]); put("T_maple_a", X[far_ & (m >= .3) & (m < .6)]); put("T_birch_a", X[far_ & (m >= .6) & (m < .8)]); put("T_hornb_a", X[far_ & (m >= .8)])
        else: put(n, X[far_])
        from_[n] = (len(X), int(f_.sum())); continue
    shade = noise(x, y, 5.5)
    if n.startswith("F_bluebell"): continue
    if n[:2] == "L_" or n.startswith(("W_ivyground", "F_bluebell", "F_daffodil", "F_narcissus", "W_nettle", "W_bramble", "B_")): keep = ~near
    elif n.startswith(("G_wild", "W_parsley", "W_dock")): keep = ~near | ((q["d"] > 1.5) & ~wet & (shade > .42) & (rs < .5))
    elif n.startswith("F_"): keep = ~near | ((q["d"] > 1.0) & ~wet & (noise(x, y, 4.5) > .25) & (rs < .4))
    elif n.startswith("W_fern"): keep = ~near
    else: keep = ~near | ((q["tread"] < .12) & (q["d"] > .75) & ~wet & (rs < .6))
    for b in big[np.hypot(big[:, 0] - BC[0], big[:, 1] - BC[1]) < 30]: keep &= np.hypot(x - b[0], y - b[1]) > b[3] * .8
    for b in PLACED: keep &= np.hypot(x - b[1], y - b[2]) > b[5]
    put(n, X[keep]); from_[n] = (len(X), int(keep.sum()))
trees = np.concatenate([m[:, :2, 3] for n, l in OUT.items() if n[0] == "T" and "whip" not in n for m in l]); tn = trees[np.hypot(*(trees - BC).T) < 26]; print("trees from FLORA's spots", len(tn))
def box(n): return rng.uniform(pg.X0 + .8, pg.X0 + pg.NX * pg.ST - .8, n), rng.uniform(pg.Y0 + .8, pg.Y0 + pg.NY * pg.ST - .8, n)
def disc(rad): return lambda n: (lambda a, r: (BC[0] + np.cos(a) * r, BC[1] + np.sin(a) * r))(rng.uniform(0, 6.283, n), rad * np.sqrt(rng.random(n)))
def hexa(gap, jit):
    """even cover without rows: hexagons, each point shifted at random"""
    def f(n): a, b = np.meshgrid(np.arange(pg.X0 + .7, pg.X0 + pg.NX * pg.ST - .7, gap), np.arange(pg.Y0 + .7, pg.Y0 + pg.NY * pg.ST - .7, gap * .87), indexing="ij"); a = a + (np.arange(a.shape[1]) % 2)[None] * gap / 2; return a.ravel() + rng.normal(0, jit, a.size), b.ravel() + rng.normal(0, jit, a.size)
    return f
def spread(names, n, w, smin, smax, tilt=True, dz=0., gap=0., have=None, where=box, lean=0.):
    x, y = where(n); q = fields(x, y); k = (rng.random(len(x)) < w(x, y, q)) & ((names[0][0] == "T") | ~pg.inside(x, y) | pg.inside(x, y, .9)); x, y = x[k], y[k]      # my ground dives under WORLD's along the edge
    if gap:
        P = np.array(have if have is not None else np.zeros((0, 2)), float).reshape(-1, 2); keep = []
        for i in range(len(x)):
            if not len(P) or ((P[:, 0] - x[i]) ** 2 + (P[:, 1] - y[i]) ** 2).min() > gap ** 2: P = np.vstack([P, [x[i], y[i]]]); keep.append(i)
        x, y = x[keep], y[keep]
    m = rng.integers(0, len(names), len(x))
    for i, nm in enumerate(names): j = m == i; c = int(j.sum()); c and put(nm, frame(x[j], y[j], rng.uniform(0, 6.283, c), rng.uniform(smin, smax, c), tilt, dz, (rng.normal(0, lean, c), rng.normal(0, lean, c)) if lean else (0, 0)))
    return np.stack([x, y], 1)
# 2. slim trees along the banks, leaning over the water as in Grays Run
lean = []
for s, u, nm, a, sc in [(301.5, -3.6, "T_ckbeech_b", .16, .95), (302.4, -4.3, "T_ckpole_a", .10, 1.1), (307.2, -3.5, "T_ckmaple_b", .12, .9), (311.6, -4.0, "T_ckbeech_b", .18, .9), (313.4, 4.9, "T_ckbirch_a", .10, .95), (308.6, 5.6, "T_ckpole_b", .08, 1.2), (298.6, 5.2, "T_ckmaple_a", .08, .95), (331.0, -3.3, "T_ckbeech_a", .12, .9), (332.4, -3.9, "T_ckpole_a", .10, 1.1), (336.0, 3.9, "T_ckmaple_b", .14, .95), (341.5, -5.0, "T_ckmaple_a", .06, .95), (343.5, 4.2, "T_ckbirch_a", .12, .95), (328.8, 5.4, "T_ckhem_b", .04, 1.), (320.0, 5.6, "T_ckmaple_c", .03, .95)]:
    x, y, h = g.creek_at(s, u); q = -np.sign(u); lx, ly = -math.sin(h) * q, math.cos(h) * q
    if len(tn) and np.hypot(*(tn - [x, y]).T).min() < 1.4: continue
    put(nm, frame(np.array([x]), np.array([y]), rng.uniform(0, 6.28, 1), np.array([sc]), None, -.04, (lx * a, ly * a))); lean.append((x, y))
def gaps():
    """light comes in patches: at chosen spots of water, path and banks the sun gets through. Every crown between such a spot and the sun goes, of the spots nearby the one that costs the fewest trees"""
    sun = np.array([-.434, .6947, .5736]); INF = {n: json.load(open(f"{pg.R}/assets/flora/out/{n}.pl.json")) for n in OUT if n[:4] == "T_ck"}; from ptrees import TREES
    T = [(n, i, j, m[j, 0, 3], m[j, 1, 3], m[j, 2, 3], float(np.linalg.norm(m[j, :3, 0]))) for n, l in OUT.items() if n in INF and "whip" not in n for i, m in enumerate(l) for j in range(len(m))]; A = np.array([t[3:7] for t in T]); H = np.array([(INF[t[0]]["h"], INF[t[0]]["r"], TREES[t[0]][1]["base"]) for t in T]) * A[:, 3:4]; gone = np.zeros(len(T), bool)
    def block(p, rad):
        c = np.zeros(len(T), bool)
        for z in np.linspace(0, 1, 9)[1:-1]: zz = A[:, 2] + H[:, 2] + (H[:, 0] - H[:, 2]) * z; k = (zz - p[2]) / sun[2]; c |= (k > 0) & (np.hypot(p[0] + sun[0] * k - A[:, 0], p[1] + sun[1] * k - A[:, 1]) < H[:, 1] * .92 * math.sqrt(1 - (2 * z - 1) ** 2) + rad)
        return c & ~gone
    at_ = lambda kind, s, u: (lambda q: (float(q[0]) , float(q[1])))(g.creek_at(s, u) if kind == "c" else (lambda x, y, h: (x - math.sin(h) * u, y + math.cos(h) * u))(*(float(v) for v in g.path_at(s))))
    for kind, s, u, rad in [("c", 317.0, .2, .3), ("c", 327.5, .3, .3), ("p", 313.5, .3, .2), ("c", 304.8, 0, .3), ("p", 330.5, 1.6, .2)]:
        best = None
        for ds in np.arange(-1.6, 1.7, .4):
            for du in np.arange(-.8, .9, .4): x, y = at_(kind, s + ds, u + du); z = float(HZ(np.array([x]), np.array([y]))[0]); b = block((x, y, z), rad); c = int(b.sum()) + .15 * (abs(ds) + abs(du)); best = (c, x, y, b) if best is None or c < best[0] else best
        if best[3].sum() <= 7: gone[best[3]] = True; print("sun at", kind, s, "trees out", int(best[3].sum()))
        else: print("sun at", kind, s, "too many trees", int(best[3].sum()))
    for t, z in zip(T, gone):
        if z: OUT[t[0]][t[1]][t[2], 0, 0] = np.nan
    for n in INF: OUT[n] = [m[~np.isnan(m[:, 0, 0])] for m in OUT[n]]
    print("canopy trees", len(T), "->", int((~gone).sum()), "within 25 m", int((np.hypot(A[:, 0] - BC[0], A[:, 1] - BC[1])[~gone] < 25).sum()))
print("leaning", len(lean)); allt = np.vstack([trees, lean])
# stems as dense as in the photos: one every four metres, hemlocks in groups away from the water, thin poles between
free = lambda x, y, q: (q["d"] > 1.9) & (q["u"] > 1.5) & (q["hw"] > .3); hem = lambda x, y: ss(.25, .55, noise(x + 13, y, 14.))
n1 = spread(["T_ckmaple_a", "T_ckmaple_b", "T_ckmaple_c", "T_ckbeech_a", "T_ckbeech_a", "T_ckbeech_b", "T_ckoak_a", "T_ckbirch_a"], 2400, lambda x, y, q: free(x, y, q) * (1 - hem(x, y)), .82, 1.14, None, -.02, 3.3, allt, disc(46), .025); allt = np.vstack([allt, n1])
n2 = spread(["T_ckhem_a", "T_ckhem_a", "T_ckhem_b"], 1500, lambda x, y, q: free(x, y, q) * hem(x, y) * (q["u"] > 7), .8, 1.12, None, -.02, 4.4, allt, disc(46), .012); allt = np.vstack([allt, n2])
n3 = spread(["T_ckpole_a", "T_ckpole_b"], 420, lambda x, y, q: free(x, y, q) * .5, .75, 1.2, None, -.03, 2.7, allt, disc(38), .05); allt = np.vstack([allt, n3])
n4 = spread(["T_ckwhip_a", "T_ckwhip_b", "T_ckwhip_c", "T_ckwhip_a"], 1500, lambda x, y, q: (np.hypot(x - BC[0], y - BC[1]) > 7.5) * (q["d"] > 1.7) * (q["u"] > .9) * (q["hw"] > .4) * (.08 + .5 * ss(.1, .5, noise(x, y + 9, 6.)) + .5 * ss(13, 20, np.hypot(x - BC[0], y - BC[1]))), .75, 1.5, None, -.02, 1.3, allt, disc(44), .06); print("stems", len(n1), "hemlocks", len(n2), "poles", len(n3), "whips", len(n4))
gaps()
allt = np.concatenate([m[:, :2, 3] for n, l in OUT.items() if n[:4] == "T_ck" for m in l])
def foot(n):
    """radius of the trunk where it meets the ground"""
    r = json.load(open(f"{pg.R}/assets/flora/out/{n}.json"))["meshes"][0]; P = np.fromfile(f"{pg.R}/assets/flora/out/{n}.bin", "f4", r["nv"] * 3, offset=int(r["off"])).reshape(-1, 3); k = (np.abs(P[:, 2]) < 9) & (np.hypot(P[:, 0], P[:, 1]) < 90); return float(np.median(np.hypot(P[k, 0], P[k, 1]))) / 100 if k.any() else .03
deeper = 0
for n, l in OUT.items():      # a trunk stands with its zero on the ground at its middle, the scanned foot (pfeet.py) follows the slope. Poles and whips have none: they go 3 cm in on the low side
    if n[:4] != "T_ck": continue
    big_ = foot(n) > .075 and "pole" not in n; fr = foot(n) * 1.3; w_ = np.arange(12) * math.pi / 6
    for m in l:
        if not len(m): continue
        sc = np.linalg.norm(m[:, :3, 0], axis=1); g0 = HZ(m[:, 0, 3], m[:, 1, 3]) - .015
        if not big_: g0 = np.minimum(g0, HZ((m[:, 0, 3:4] + sc[:, None] * fr * np.cos(w_)).ravel(), (m[:, 1, 3:4] + sc[:, None] * fr * np.sin(w_)).ravel()).reshape(len(m), -1).min(1) - .03)
        deeper += 1; m[:, 2, 3] = g0
print("tree kinds set on the ground", deeper)
TF = [(float(m[j, 0, 3]), float(m[j, 1, 3]), foot_ * float(np.linalg.norm(m[j, :3, 0])), n[4:-2]) for n, l in OUT.items() if n[:4] == "T_ck" for foot_ in [foot(n)] for m in l for j in range(len(m)) if np.hypot(m[j, 0, 3] - BC[0], m[j, 1, 3] - BC[1]) < 30]
json.dump(TF, open(pg.R + "/checks/CREEK/ptrees.json", "w"))
# mats are flat, the ground is not. lay() puts each one on the plane that fits the ground under it best and refuses places where part of it would hang in the air
RM = dict(L_ckfl=.68, L_ckdr=.46, L_ckfe=.46, L_ckbi=.27, L_twig=.55, L_bran=.85); _a = np.arange(8) * math.pi / 4; DISC = np.concatenate([[[0., 0.]]] + [np.stack([np.cos(_a + k * .39), np.sin(_a + k * .39)], 1) * r for k, r in enumerate((.35, .68, 1.))]); LS = np.linalg.pinv(np.c_[np.ones(len(DISC)), DISC]); MISS = {}
def lay(nm, x, y, sc, lim, dz=0.):
    """puts what fits, -> True for each place that was refused"""
    r = RM[nm[:6]] * sc; G = HZ((x[:, None] + r[:, None] * DISC[:, 0]).ravel(), (y[:, None] + r[:, None] * DISC[:, 1]).ravel()).reshape(len(x), -1); f = G @ LS.T; e = f[:, :1] + f[:, 1:] @ DISC.T - G; sink = np.clip(np.percentile(e, 80, axis=1), 0, .012); top = np.percentile(e, 92, axis=1) - sink; ok = (top < lim) & (np.hypot(f[:, 1], f[:, 2]) / r < 1.05); n = int(ok.sum()); t = MISS.setdefault(nm[:6], [0, 0]); t[0] += len(x); t[1] += len(x) - n
    if n:
        gx, gy = f[ok, 1] / r[ok], f[ok, 2] / r[ok]; N = np.stack([-gx, -gy, np.ones(n)], 1); N /= np.linalg.norm(N, axis=1, keepdims=True); yaw = rng.uniform(0, 6.283, n); a = np.stack([np.cos(yaw), np.sin(yaw), 0 * yaw], 1); a -= N * (a * N).sum(1, keepdims=True); a /= np.linalg.norm(a, axis=1, keepdims=True); M = np.zeros((n, 4, 4)); M[:, 3, 3] = 1; s_ = sc[ok, None]; M[:, :3, 0], M[:, :3, 1], M[:, :3, 2] = a * s_, np.cross(N, a) * s_, N * s_; M[:, :3, 3] = np.stack([x[ok], y[ok], f[ok, 0] - sink[ok] + dz], 1); put(nm, M)
    return ~ok
BITS = ["L_ckbit_" + c for c in "abcdef"]
def mats(names, n, w, smin, smax, lim=.020, fill=None, gap=0., where=box, dz=0.):
    """like spread(), for mats. fill = distance of the small pieces that take over where the big mat does not fit"""
    x, y = where(n); q = fields(x, y); k = rng.random(len(x)) < w(x, y, q); x, y = x[k], y[k]
    if gap:
        P = np.zeros((0, 2)); keep = []
        for i in range(len(x)):
            if not len(P) or ((P[:, 0] - x[i]) ** 2 + (P[:, 1] - y[i]) ** 2).min() > gap ** 2: P = np.vstack([P, [x[i], y[i]]]); keep.append(i)
        x, y = x[keep], y[keep]
    m = rng.integers(0, len(names), len(x)); sc = rng.uniform(smin, smax, len(x)); no = np.zeros(len(x), bool)
    for i, nm in enumerate(names): j = np.nonzero(m == i)[0]; no[j] = lay(nm, x[j], y[j], sc[j], lim, dz) if len(j) else False
    if fill and no.any():
        c = np.stack([x[no], y[no]], 1); a = np.arange(6) * math.pi / 3; O = np.concatenate([[[0, 0]], np.stack([np.cos(a), np.sin(a)], 1) * fill]); P = (c[:, None] + O[None]).reshape(-1, 2) + rng.normal(0, .035, (len(c) * 7, 2)); q = fields(P[:, 0], P[:, 1]); P = P[rng.random(len(P)) < w(P[:, 0], P[:, 1], q)]
        for s0, s1, li in ((.88, 1.12, .020), (.62, .78, .020)):      # what does not fit either is tried once more with a smaller one, then the place stays bare earth
            m = rng.integers(0, 6, len(P)); no = np.zeros(len(P), bool); sc = rng.uniform(s0, s1, len(P))
            for i, nm in enumerate(BITS): j = np.nonzero(m == i)[0]; no[j] = lay(nm, P[j, 0], P[j, 1], sc[j], li, dz) if len(j) else False
            P = P[no]
            if not len(P): break
    return np.stack([x, y], 1)
# 3. leaves: closed brown cover on the wood floor, drifts at the path's edges and against stones, few on path and gravel
dryw = lambda x, y, q: np.clip(1.5 * ss(.16, .36, q["hw"]) * (1 - ss(.10, .55, q["tread"])) * (1 - ss(.15, .6, q["grav"])) * (1 - .85 * ss(.35, .8, q["moss"])) * (1 - .35 * q["mud"]), 0, 1)
fl_ = ["L_ckfloor_" + c for c in "abcde"]; few = ["L_ckfew_" + c for c in "abcde"]; dr = ["L_ckdrift_" + c for c in "abc"]
print("floor", len(mats(fl_, 0, dryw, .88, 1.12, .020, .27, where=hexa(.78, .13))), "drift", len(mats(dr, 16000, lambda x, y, q: np.exp(-((q["d"] - .95) / .26) ** 2) * (q["hw"] > .3) * (.25 + .9 * (noise(x, y, 1.7) > -.1)), .6, 1.05, .020, .20, .42)), "foot", len(mats(dr, 20000, lambda x, y, q: q["mud"] * (q["hw"] > .14) * (q["hw"] < 1.1) * .6, .5, .85, .020, .18, .4)))
mats(few, 9000, lambda x, y, q: np.clip(.75 * q["tread"] + .34 * q["grav"] * (q["hw"] > .06) + .30 * q["mud"] * (q["hw"] > .06) + .4 * q["moss"], 0, 1), .7, 1.25, .022)
print("bits on bare slopes", len(mats(BITS, 15000, lambda x, y, q: (q["hw"] > .14) * (1 - ss(.10, .5, q["tread"])) * (1 - ss(.10, .5, q["grav"])) * (.10 + .55 * (noise(x, y, .9) > -.05)) * (.35 + .65 * ss(.1, .5, noise(x + 9, y, 2.4) + .3)), .55, 1.05, .018)))      # moss, mud and steep earth had no leaves at all: pale and smooth in the sun
mats(["L_twigs_a", "L_twigs_b", "L_twigs_c"], 2300, lambda x, y, q: np.clip(.55 * ss(.15, .4, q["hw"]) * (1 - .85 * q["tread"]) + .1 * q["grav"] * (q["hw"] > .03), 0, 1), .6, 1.25, .024, dz=.004); mats(["L_branch_a", "L_branch_b", "L_branch_c"], 280, lambda x, y, q: .5 * ss(.1, .4, q["hw"]) * (q["d"] > 2.1), .6, 1.10, .05, dz=-.025)
print("mats tried, refused", MISS)
# 4. low green: ferns in beds as in the photos, sedge at the lip, small herbs along the path. nothing on the gravel
bed = lambda x, y: ss(-.02, .30, noise(x + 5, y, 4.6) + .25 * noise(x, y, 1.6))
spread(["L_moss_a", "L_moss_b", "L_moss_c"], 4000, lambda x, y, q: q["moss"] ** 1.5 * 1. * (q["hw"] > .12), .5, 1.0, dz=-.004)
print("ferns", len(spread(["W_fern_a", "W_fern_b", "W_fern_c", "W_fern_d"], 9000, lambda x, y, q: (q["hw"] > .60) * (q["d"] > 1.15) * (.02 + .85 * bed(x, y)) * (q["grav"] < .05) * (q["moss"] < .7) * (q["u"] > 1.1), .30, .70, True, -.01, .34, None, disc(24)))); spread(["W_fern_a", "W_fern_b", "W_fern_c", "W_fern_d"], 6000, lambda x, y, q: (np.hypot(x - BC[0], y - BC[1]) > 23) * (q["hw"] > .5) * (q["d"] > 1.3) * .6 * bed(x, y), .5, .95, True, -.01, .60, None, disc(44)); spread(["W_sedge_a", "W_sedge_b", "W_sedge_c", "W_tuft_a", "W_tuft_c"], 1100, lambda x, y, q: (q["hw"] > .06) * np.clip(np.exp(-((q["u"] - .7) / .6) ** 2) * (noise(x, y, 2.2) > .2) + .07 * (q["d"] < 1.7) * (q["d"] > .8), 0, 1) * (1 - q["grav"]) * (q["tread"] < .1), .4, .85, True, 0., .16)
spread(["F_geranium_a", "F_geranium_b", "W_dock_a", "W_plantain_a", "W_clover_a", "W_clover_b"], 1500, lambda x, y, q: (q["hw"] > .15) * np.clip(.22 * (q["d"] > .8) * (q["d"] < 2.2) + .16 * (q["u"] > .8) * (q["u"] < 2.6) + .05, 0, 1) * (noise(x, y, 1.9) > .05) * (q["tread"] < .15) * (q["grav"] < .1), .35, .8)
# hay-scented fern in soft beds, tree seedlings in the leaves, moss cushions at stems, on damp banks and between stones
hay = lambda x, y: ss(.12, .36, noise(x - 21, y + 7, 5.2) + .2 * noise(x, y, 1.4))
print("hay fern", len(spread(["W_hayfern_a", "W_hayfern_b", "W_hayfern_c"], 7000, lambda x, y, q: (q["hw"] > .55) * (q["d"] > 1.35) * (q["u"] > 1.0) * (q["grav"] < .05) * hay(x, y), .55, .95, True, -.03, .62, None, disc(30))), "seedlings", len(spread(["W_seedmaple_a", "W_seedmaple_b", "W_seedmaple_c", "W_seedbeech_a", "W_seedbeech_b", "W_seedbeech_c"], 5200, lambda x, y, q: (q["hw"] > .4) * (q["tread"] < .15) * (q["grav"] < .05) * (.06 + .5 * ss(0, .4, noise(x + 3, y - 8, 3.1))), .6, 1.15, None, -.004, .20, None, disc(26))), "patches", len(spread(["W_seedpatch_a", "W_seedpatch_b", "W_seedpatch_c"], 500, lambda x, y, q: (q["hw"] > .5) * (q["d"] > 1.5) * (q["grav"] < .05) * ss(.15, .4, noise(x + 3, y - 8, 3.1)) * .6, .8, 1.2, True, -.004, 1.3, None, disc(28))))
st_ = allt[np.hypot(*(allt - BC).T) < 24]; a = rng.uniform(0, 6.283, (len(st_), 5)); d_ = rng.uniform(.20, .62, a.shape); cx, cy = (st_[:, :1] + np.cos(a) * d_).ravel(), (st_[:, 1:] + np.sin(a) * d_).ravel(); q = fields(cx, cy); k = (q["hw"] > .15) & (q["d"] > .7) & (rng.random(len(cx)) < .55); cn = ["L_cush_a", "L_cush_a", "L_cush_b", "L_cush_e"]; m = rng.integers(0, 4, len(cx))
for i, nm in enumerate(cn): j = k & (m == i); c = int(j.sum()); c and put(nm, frame(cx[j], cy[j], rng.uniform(0, 6.283, c), rng.uniform(.6, 1.15, c), True, -.012))
print("cushions", int(k.sum()), "+", len(spread(cn, 5200, lambda x, y, q: (q["hw"] > .10) * (q["hw"] < 1.3) * (q["tread"] < .1) * np.clip(q["moss"] * .8 + .10 * (q["u"] < 1.6) + .02, 0, 1), .5, 1.1, True, -.012, .20, None, disc(20))))
# 5. leaves caught at boulders and stones, and on the bridge
for bx_, by_, bz_, br in big[:, :4]:
    m = 3 if br > .3 else 1; a = rng.uniform(0, 6.283, m); x, y = bx_ + np.cos(a) * br * rng.uniform(.75, 1.15, m), by_ + np.sin(a) * br * rng.uniform(.75, 1.15, m); q = fields(x, y); k = q["hw"] > .10
    if k.any(): lay(few[rng.integers(5)], x[k], y[k], rng.uniform(.45, .8, int(k.sum())), .025, .006)
b = pg.B; h = b["heading"]; L = b["span"] / 2 + .25; c_, s_ = math.cos(h), math.sin(h); hz_ = pg.plan.z(BC[0] + c_ * np.array([-L, L]), BC[1] + s_ * np.array([-L, L])) + .035; dk = lambda t: np.interp(t, [-L, L], hz_) + .10 * (1 - (t / L) ** 2)      # height of the boards, as in pbridge.py
r2 = np.random.default_rng(77)      # own dice, so that everything above stays where it is
for i in range(30):      # leaves at their real size (they were whole mats shrunk to a third): most along the edges under the rail, some in the middle
    t = r2.uniform(-L + .3, L - .3); sc = r2.uniform(.62, .95); e_ = .57 - .26 * sc; o = r2.choice([-1, 1]) * (e_ - abs(r2.normal(0, .05)) if i % 5 else r2.uniform(0, .2)); a = (dk(t + .1) - dk(t - .1)) / .2; put(BITS[r2.integers(6)], frame(np.array([BC[0] + c_ * t - s_ * o]), np.array([BC[1] + s_ * t + c_ * o]), r2.uniform(0, 6.283, 1), np.array([sc]), None, 0, (-a * c_, -a * s_), dk(t) + .003))
# 6. undergrowth: in every photo leaves reach up to the rail, we had no shrub within 18 m of the bridge
SH = ["B_wild_a", "B_wild_b", "B_wild_c", "B_wild_d", "B_dogwood_a", "B_dogwood_b"]; tr_ = np.concatenate([m[:, :2, 3] for n, l in OUT.items() if n[:4] == "T_ck" and "whip" not in n for m in l]); cams_ = [c for f in ("patch_cams", "fault_cams") for c in json.load(open(f"{pg.R}/checks/CREEK/{f}.json"))["shots"]]; got = []
def shrub_(x, y, sc, gap, hand=False):
    q = fields(np.array([x]), np.array([y])); r = 1.2 * sc
    if q["hw"][0] < .45 or q["d"][0] < .60 + r * .8 or np.hypot(*(tr_ - [x, y]).T).min() < .45 or any(math.hypot(x - a, y - b) < gap for a, b in got): return False
    for c in cams_:
        dx, dy = x - c["pos"][0], y - c["pos"][1]; e = math.hypot(dx, dy); f = c["fwd"]; w = abs((math.atan2(dy, dx) - math.atan2(f[1], f[0]) + math.pi) % (2 * math.pi) - math.pi)
        if e < r + .5 or (e < 3.5 and w < .45 and not hand): return False
    got.append((x, y)); put(SH[r2.integers(6)], frame(np.array([x]), np.array([y]), r2.uniform(0, 6.283, 1), np.array([sc]), None, -.05, (r2.normal(0, .05), r2.normal(0, .05)))); return True
hand = sum(shrub_(BC[0] + c_ * t - s_ * o, BC[1] + s_ * t + c_ * o, sc, .7, True) for t, o, sc in ((-4.7, -1.75, .62), (-5.6, -2.7, .80), (-7.2, -2.3, .55), (-4.3, 3.1, .50), (-8.6, 2.4, .70), (4.8, 1.80, .66), (5.9, 2.6, .85), (4.7, -1.80, .60), (6.2, -2.3, .78), (7.6, 1.9, .55), (5.2, -3.6, .9), (8.4, -2.0, .6)))
n_ = 0
for _ in range(1500):
    x, y = (float(v[0]) for v in disc(23)(1)) if False else (BC + (lambda a, r: np.array([math.cos(a), math.sin(a)]) * r)(r2.uniform(0, 6.283), 23 * math.sqrt(r2.random())))
    if n_ < 46 and float(noise(np.array([x + 31.]), np.array([y - 17.]), 4.6)[0]) > .10 and pg.inside(np.array([x]), np.array([y]), 1.)[0]: n_ += shrub_(float(x), float(y), r2.uniform(.45, .95), 1.25)
print("undergrowth at the bridge", hand, "in the wood", n_)
_bf = pg.R + "/checks/CREEK/stand_bad.json"; BAD = {}; dropped = 0
for k_, x_, y_, *_v in (json.load(open(_bf)) if os.path.exists(_bf) else []):
    if not _v: BAD.setdefault(k_, []).append((x_, y_)); continue
R_ = []; n = 0
for k, l in sorted(OUT.items()):
    M = np.concatenate(l)
    if k in BAD: b_ = np.array(BAD[k]); go = (np.abs(M[:, None, 0, 3] - b_[None, :, 0]) < .002) & (np.abs(M[:, None, 1, 3] - b_[None, :, 1]) < .002); go = go.any(1); dropped += int(go.sum()); M = M[~go]
    if k[:2] in ("W_", "F_", "G_") and len(M): t_ = np.array([q[:3] for q in TF], float); go = (np.hypot(M[:, None, 0, 3] - t_[None, :, 0], M[:, None, 1, 3] - t_[None, :, 1]) < 1.1 * t_[None, :, 2]).any(1); inside_ = globals().get("inside_", 0) + int(go.sum()); M = M[~go]      # plants that would stand inside a trunk
    if k[:6] in ("L_cush", "L_moss"): go = M[:, 2, 2] / np.linalg.norm(M[:, :3, 2], axis=1) < .66; go &= pg.inside(M[:, 0, 3], M[:, 1, 3]); print("off the walls", k, int(go.sum())); M = M[~go]      # the bank is undercut there, the height field is not: cushions hung up to 5 cm in front of it (FLORA, CREEK 19)
    if not len(M): continue
    X = Y @ M @ Y; X[:, :3, 3] *= 100; X.astype("f4").tofile(DST + k + ".inst"); r = dict(REC.get(k, dict(mesh=k, file=k))); k[:7] in ("L_ckflo", "L_ckdri", "L_ckfew", "L_ckbit") and r.update(cull=9000 if "flo" in k or "dri" in k else 7000); r.update(mesh=k, file=k, n=len(M)); R_.append(r); n += len(M)
J["plants"] = R_; json.dump(J, open(DST + "plants.json", "w")); print("left out inside trunks", globals().get("inside_", 0)); print("plants", n, "in", len(R_), "meshes;", {k: len(np.concatenate(v)) for k, v in OUT.items() if k[:2] in ("L_", "T_")})
