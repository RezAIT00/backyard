"""WORLD ground: soil, asphalt, kerbs, pavement slabs of the whole mile, straight to the Unreal export format.
  C:/Python314/python.exe geo.py [quick]   -> unreal/export/WGEO.{bin,json}.  merge.py then puts it into WORLD.{bin,json} next to the props from Blender
One Delaunay net over everything, with rows of points along every edge that must be sharp, so soil, asphalt and paint meet exactly."""
import sys, os, json, math, time; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from shapes import *
from scipy.spatial import Delaunay, cKDTree
T0 = time.time(); say = lambda *a: print(f"[{time.time()-T0:5.1f}s]", *a, flush=True); QUICK = "quick" in sys.argv; rng = np.random.default_rng(11); FAR = 1500.
LOOP = np.array(plan.LOOP)
def thr(f, x, y, n=60000):
    from concurrent.futures import ThreadPoolExecutor
    with ThreadPoolExecutor(6) as e: return np.concatenate(list(e.map(lambda i: f(x[i:i + n], y[i:i + n]), range(0, len(x), n))))
def inside(g, x, y): shapely.prepare(g); b = g.bounds; o = np.zeros(len(x), bool); m = (x >= b[0]) & (x <= b[2]) & (y >= b[1]) & (y <= b[3]); o[m] = shapely.contains_xy(g, x[m], y[m]); return o
# ------------------------------------------------------------------ points
def target(x, y):
    """wanted edge length of the ground mesh: .25 m where you walk, coarser with the distance"""
    d = plan.dist(LOOP, x, y)[0]; t = np.where(d < 8, .25, .25 + (d - 8) * .05); o = np.full(len(x), 1e9)
    for k in LINE: o = np.minimum(o, plan.dist(LINE[k], x, y)[0] - lims(k, 0.)[2])
    t = np.minimum(t, .6 + .10 * np.maximum(o, 0)); return np.clip(t * (2 if QUICK else 1), .25, 64)
def quad():
    g = np.arange(-1536, 1536, 64.) + 32; X, Y = np.meshgrid(g + 0., g - 60.); x, y, s, out = X.ravel(), Y.ravel(), 64., []
    while len(x):
        t = thr(target, x, y) if s > .3 else np.full(len(x), 9.); lo = t + s * .35 if s > 1 else t; split = (lo < s * .75) & (s > .3); out.append(np.stack([x[~split], y[~split], np.full((~split).sum(), s)], 1)); x, y = x[split], y[split]; s /= 2; q = s / 2
        x, y = np.concatenate([x - q, x + q, x - q, x + q]), np.concatenate([y - q, y - q, y + q, y + q])
    P = np.concatenate(out); P[:, :2] += rng.uniform(-.22, .22, (len(P), 2)) * P[:, 2:3]; return P
CON, CKD, KEEP = [], [], []                                                   # rows of points along edges; nothing else may come nearer than KEEP
def resample(P, h, closed=False):
    P = np.asarray(P, float); P = np.concatenate([P, P[:1]]) if closed and np.hypot(*(P[0] - P[-1])) > 1e-6 else P; l = np.hypot(*np.diff(P, axis=0).T); keep = np.concatenate([[True], l > 1e-6]); P = P[keep]; l = l[l > 1e-6]; o = []
    a = np.arctan2(*(np.diff(P, axis=0).T[::-1])); turn = np.abs((np.diff(a) + math.pi) % (2 * math.pi) - math.pi); corner = [0] + [i + 1 for i in range(len(turn)) if turn[i] > .3] + [len(P) - 1]; cs = np.concatenate([[0], np.cumsum(l)])
    for i, j in zip(corner, corner[1:]): n = max(1, round((cs[j] - cs[i]) / h)); q = np.linspace(cs[i], cs[j], n + 1)[:-1]; o.append(np.stack([np.interp(q, cs, P[:, 0]), np.interp(q, cs, P[:, 1])], 1))
    if not closed: o.append(P[-1:])
    return np.concatenate(o)
def normals(P, closed=False):
    """unit normals to the RIGHT of the direction of travel, stretched at corners so that parallel rows stay parallel"""
    d = np.diff(np.concatenate([P[-1:], P, P[:1]]) if closed else np.concatenate([2 * P[:1] - P[1:2], P, 2 * P[-1:] - P[-2:-1]]), axis=0); d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]; a, b = d[:-1], d[1:]; n = np.stack([a[:, 1] + b[:, 1], -a[:, 0] - b[:, 0]], 1); l = np.hypot(n[:, 0], n[:, 1])[:, None]; n = n / np.maximum(l, 1e-6); c = (n[:, 0] * a[:, 1] - n[:, 1] * a[:, 0])[:, None]; return n / np.clip(c, .4, 1)
def rows(P, offs, h=.25, closed=False, clear=.05):
    P = resample(P, h, closed); n = normals(P, closed); Q = np.concatenate([P + n * o for o in offs])
    if CON: k = cKDTree(np.concatenate(CON)).query(Q, distance_upper_bound=clear)[0]; Q = Q[~np.isfinite(k)]
    CON.append(Q)
for l in KERB: rows(np.array(l.coords), (-.42, -.30, .10, .155))
for l in EDGE:
    if l.length > 30: rows(np.array(l.coords), (0., .5))
for g in (PV.geoms if hasattr(PV, "geoms") else [PV]): rows(np.array(ccw(g.simplify(.003)).exterior.coords)[:-1], (0, -.05), .25, True, .09)
rows(np.array(HOLE.exterior.coords)[:-1], (0,), .25, True)
for f in FOOT if isinstance(FOOT, list) else []:
    p = Polygon(f["poly"])
    if f.get("kind") == "path": rows(np.array(ccw(p).exterior.coords)[:-1], (0, -.06), .3, True); continue
    p = p.buffer(-.15, join_style="mitre")
    if not p.is_empty and p.geom_type == "Polygon": rows(np.array(ccw(p).exterior.coords)[:-1], (0, -.06), .3, True)
for p, dz, _ in PATCH: rows(np.array(ccw(p).exterior.coords)[:-1], (0, -.05), .22, True, .06)
for d in HEROES:                                                              # a row of points right on both ends of a hero patch: the old road ends exactly there. Before, whole triangles of it lay in and over the new one
    for u in (0, d["L"]):
        W_ = d["back"] + .2; at_ = lambda v: np.array([pt(d["key"], d["s0"] + u, w) for w in v], float); fine = np.linspace(-W_, W_, 4001); q_ = at_(fine); cut = []
        for _, q in PAINT:                                                    # and in it the very points where the edges of a painted line cross: else the line jumps to the next net point, a kink of up to 5 cm at the cut (r8 seam0a)
            i_ = np.flatnonzero(np.diff(shapely.contains_xy(Polygon(q), q_[:, 0], q_[:, 1]).astype(int))); cut += [(fine[i] + fine[i + 1]) / 2 for i in i_]
        v_ = np.arange(-W_, W_ + .05, .10); cut = np.array(sorted(cut)); v_ = v_[np.abs(v_[:, None] - cut[None]).min(1) > .035] if len(cut) else v_; CON.append(at_(np.concatenate([v_, cut]))); print("seam", d["key"], u, "paint edges at", np.round(cut, 3))
PGEO = {k: [Polygon(q) for kk, q in PAINT if kk == k] for k in ("white", "yellow")}
for k, q in PAINT:
    q = np.array(q, float); a, b = np.hypot(*(q[1] - q[0])), np.hypot(*(q[2] - q[1])); n, m = max(1, round(a / .18)), max(1, round(b / .18)); u, v = np.linspace(0, 1, n + 1)[:, None], np.linspace(0, 1, m + 1)[:, None]
    Q = np.concatenate([q[0] + (q[1] - q[0]) * u, q[3] + (q[2] - q[3]) * u] + ([q[0] + (q[3] - q[0]) * v[1:-1], q[1] + (q[2] - q[1]) * v[1:-1]] if m > 1 else [])); CON.append(Q)
CON = np.concatenate(CON); say("edge points", len(CON))
P = quad(); say("free points", len(P)); k = cKDTree(CON).query(P[:, :2], distance_upper_bound=.17, workers=6)[0]; P = P[~np.isfinite(k)][:, :2]
a = np.linspace(0, 2 * np.pi, 400, endpoint=False); V = np.concatenate([CON, P]); V = V[np.unique(np.round(V, 3), axis=0, return_index=True)[1]]
tri = Delaunay(V).simplices; e1, e2 = V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]]; cr = e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]; tri[cr < 0] = tri[cr < 0][:, ::-1]; tri = tri[np.abs(cr) > 1e-7]; c = V[tri].mean(1); say("net", len(V), "points", len(tri), "triangles")
# ------------------------------------------------------------------ heights
x, y = V[:, 0], V[:, 1]; KM = MultiLineString([l.coords for l in KERB]); REDGE = MultiLineString([l.coords for l in EDGE if l.length > 30]); shapely.prepare(KM); shapely.prepare(REDGE); LAST = LineString(ccw(C).exterior.coords); shapely.prepare(LAST)
dr = np.full(len(x), 1e9)
for k in LINE: dr = np.minimum(dr, thr(lambda a, b, k=k: plan.dist(LINE[k], a, b)[0], x, y))
near = np.where(dr < 13)[0]; pts = shapely.points(V[near]); inC = np.zeros(len(x), bool); inC[near] = inside(C, x[near], y[near]); dk = np.full(len(x), 99.); dk[near] = shapely.distance(LAST, pts); dkk = np.full(len(x), 99.); dkk[near] = shapely.distance(KM, pts); dree = np.full(len(x), 99.); dree[near] = shapely.distance(REDGE, pts)
gz = thr(plan.z, x, y); say("plan.z")
def crown(x, y, dk, dkk):
    """height of the road surface under the kerb top. dk: distance to the road's edge, dkk: to the nearest kerb"""
    hw = np.full(len(x), 3.75); best = np.full(len(x), 1e9)
    for k in LINE: d, s = plan.dist(LINE[k], x, y); w = lims(k, s)[0]; m = d / w < best; hw = np.where(m, w, hw); best = np.where(m, d / w, best)
    amp = .035 + .080 * ss(4.0, .3, dkk - dk); return amp * (1 - np.clip(dk / hw, 0, 1)) ** 1.7
def road_bumps(x, y): return .010 * plan.noise(x, y, 3.1) + .012 * plan.noise(x + 40, y + 9, 7.7) + .003 * plan.noise(x, y + 70, .9)
Z = gz.copy(); r = inC; Z[r] -= crown(x[r], y[r], dk[r], dkk[r]); m = r & (dk > .43); Z[m] += (road_bumps(x[m], y[m]) - .006) * ss(.43, 1.2, dk[m])
pan = r & (dkk < .40) & (dkk <= dk + .01); Z[pan] = gz[pan] - .19; kb = ~r & (dkk < .13); Z[kb] = gz[kb] - .19
PITS = np.array([(q[0], q[1], q[3], q[4]) for q in drain_spots()])
for px_, py_, nx_, ny_ in PITS: m = pan & (np.abs((x - px_) * -ny_ + (y - py_) * nx_) < .78) & (np.abs((x - px_) * nx_ + (y - py_) * ny_) < .30); Z[m] -= .65
for p, dz, _ in PATCH: b = p.bounds; m = np.where((x > b[0]) & (x < b[2]) & (y > b[1]) & (y < b[3]) & r)[0]; m = m[shapely.contains_xy(p.buffer(-.03), x[m], y[m])]; Z[m] += dz
q = r & (dr < 9) & (dk > .40); np.savez_compressed(H + "/roadz.npz", p=V[q], z=Z[q])
hard = np.where(near.size, 0, 0); pv = np.zeros(len(x), bool); pv[near] = inside(PV, x[near], y[near]); dpv = np.full(len(x), 99.); shapely.prepare(PV); dpv[near] = shapely.distance(PV, pts); PB = PV.boundary; shapely.prepare(PB); dpv_in = np.zeros(len(x)); dpv_in[near] = shapely.distance(PB, pts)
soil = ~r & ~kb; Z[near] -= low(x[near], y[near]) * ~inC[near]; Z[soil] -= .014 * (1 - ss(0, .5, np.minimum(dkk, dpv)[soil])); pvi = pv & (dpv_in > .03); Z[pvi & soil] -= .010
pav_ = [Polygon(q["pts"]).buffer(-.35) for q in PAVING if "pts" in q]; pav_ = unary_union([q for q in pav_ if not q.is_empty]) if pav_ else None                    # paving of others (pave.py) lies on a bed
if pav_ is not None: Z[inside(pav_, x, y) & soil] -= .04
sh = ~r & (dree < 1.4) & (dkk > 1); Z[sh] -= .035 * (1 - ss(.1, 1.2, dree[sh])) + .012 * (1 - ss(0, .4, dree[sh]))          # the lane behind has no kerb: its shoulder comes down to it
cb = thr(plan.creek_band, x, y); m = cb > 1; Z[m] -= .35 * ss(1, 2, cb[m])
foot = np.zeros(len(x))
for f in FOOT if isinstance(FOOT, list) else []:
    p = Polygon(f["poly"]); d = .05 if f.get("kind") == "path" else .6; g = p.buffer(-.03 if d < .1 else -.18, join_style="mitre")
    if not g.is_empty: foot[inside(g, x, y)] = d
Z -= foot
R_ = np.hypot(x - 15, y + 75); hill = np.array([.5 + .5 * math.sin(v) for v in range(1)]); an = np.arctan2(y + 75, x - 15); Z += ss(420, 1150, R_) * (34 + 15 * np.sin(an * 2 + 1.1) + 10 * np.sin(an * 5 + 4) + 6 * np.sin(an * 11 + 2)) + 5 * plan.noise(x, y, 120.) * ss(380, 700, R_); say("heights")
# ------------------------------------------------------------------ what each triangle is
cx, cy = c[:, 0], c[:, 1]; kind = np.zeros(len(tri), np.int8); cd = dr[tri].min(1) < 12; q = np.where(cd)[0]                        # 0 soil 1 asphalt 2 bed under kerbs, slabs
ci = inside(C, cx[q], cy[q]); kind[q[ci]] = 1; cdk = shapely.distance(KM, shapely.points(c[q])); kind[q[(cdk < .42) & ci]] = 2; kind[q[(cdk < .155) & ~ci]] = 2
drop_h = np.zeros(len(tri), bool)
if HEROES:
    drop_h[q] = inside(HERO_ROAD, cx[q], cy[q]) & ci; full = unary_union([hero_box(d, 0, d["L"], -d["hw"], d["hw"]) for d in HEROES]); vin = np.zeros(len(x), bool); vq = np.unique(tri[q]); vin[vq] = inside(HERO_ROAD.buffer(-.004), x[vq], y[vq])
    drop_h[q] |= inside(full, cx[q], cy[q]) & vin[tri[q]].any(1)                # asphalt that still reached from the gutter up to 8 cm under the fine road, 4 mm below it
patch = np.zeros(len(tri), bool); patch[q] = inside(unary_union([p for p, *_ in PATCH]), cx[q], cy[q]) & ci; drop = inside(HOLE, cx, cy) | drop_h; white, yellow = np.zeros(len(tri), bool), np.zeros(len(tri), bool)
for nm, arr in (("white", white), ("yellow", yellow)): g = unary_union(PGEO[nm]); arr[q] = inside(g, cx[q], cy[q]) & ci
tri, kind, white, yellow, patch, c = tri[~drop], kind[~drop], white[~drop], yellow[~drop], patch[~drop], c[~drop]; cx, cy = c[:, 0], c[:, 1]
def vnorm(tri, Z):
    A = np.concatenate([V, Z[:, None]], 1); n = np.cross(A[tri[:, 1]] - A[tri[:, 0]], A[tri[:, 2]] - A[tri[:, 0]]); o = np.stack([np.bincount(tri.ravel(), np.repeat(n[:, i], 3), len(V)) for i in range(3)], 1); return o / np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]
NS, NA = vnorm(tri[kind != 1], Z), vnorm(tri[kind == 1], Z)
# soil weights: R meadow, G woods litter, B gravel, A mud, rest = lawn soil. uv = (dampness and shade, wear)
n1, n2, n3 = plan.noise(x, y, 17.), plan.noise(x + 5, y, 4.1), plan.noise(x, y + 3, 1.1); W = np.zeros((len(x), 4)); creek = np.maximum(ss(-92, -112, x + 6 * n1) , 0); up = np.maximum(ss(72, 92, y + 8 * n1) * (x < 400), 0); dl = dr
woods = np.clip(np.maximum(creek * ss(6, 14, dl), up * ss(-40, -80, x)) + ss(350, 480, R_), 0, 1); town = ss(-205, -222, y) * ss(-26, -12, x)
field = np.clip(ss(262, 252, x) * ss(178, 190, x + 5 * n1) * ss(-62, -74, y + 4 * n1) * ss(-198, -188, y) + ss(300, 322, x + 4 * n1) + ss(60, 80, y + 5 * n1) * (x > -60) + ss(-300, -330, y + 6 * n1), 0, 1) * (1 - woods)
W[:, 0] = np.clip(field + .35 * ss(.1, .6, n1 + .5 * n2) * (1 - woods), 0, 1); W[:, 1] = woods; bare = np.clip(ss(.35, .75, n2 + .4 * n3 + .2 * n1) * .5, 0, 1); W[:, 3] = bare * (1 - .6 * woods)
sg = np.clip((1 - ss(.0, .9, dree + .25 * n3)) + (1 - ss(0, .35, dkk + .1 * n3)) * .35, 0, 1) * (~inC); W[:, 2] = sg; W[sg > .05, 0] *= .4
UV = np.stack([np.clip((1 - ss(0, .5, np.minimum(dkk, dpv))) * .5 + .2 * (n2 > .3), 0, 1), pvi.astype(float)], 1)
kb2 = pvi | kb; W[kb2] = (0, 0, .25, .75)
for px_, py_, nx_, ny_ in PITS: W[(np.abs(x - px_) < .95) & (np.abs(y - py_) < .95) & r] = (0, 0, .1, .9)      # the wall of a pit is earth, not lawn
# asphalt: R white paint, G yellow paint, B patch, A dirt and leaf dust along the edges. uv = metres along and across the road
road = np.full(len(tri), -1, np.int8); a_ = kind == 1; ia = np.where(a_)[0]; sc = np.full(len(ia), 1e9)
for i, k in enumerate(LINE): d, s = plan.dist(LINE[k], cx[ia], cy[ia]); f = d / lims(k, s)[0] + (.35 if k == SIDE else .3 * (k == "thru") * (s > LEN["thru"] - 9) if k in (SIDE, "thru") else 0); b = f < sc; sc[b] = f[b]; road[ia[b]] = i
AW = np.zeros((len(x), 4)); AW[:, 3] = np.clip(1 - ss(.35, 1.25, dk + .35 * n2 + .15 * n3), 0, 1) * .9
say("weights")
# ------------------------------------------------------------------ writer
f = open(ROOT + "/unreal/export/WGEO.bin", "wb"); J = dict(area="WORLD", meshes=[], leaf={}, cls={}, glass={}, tile={}); STAT = {}
def write(name, P, I, N, U, CO, S, slots, extra=None):
    lo, hi = P.min(0), P.max(0); ct = (lo + hi) / 2; r = dict(name=name, nv=len(P), nt=len(I), off=f.tell(), slots=[["tile", s] for s in slots], cscale=1, size=(hi - lo).tolist(), at=[float(ct[0] * 100), float(-ct[1] * 100), float(ct[2] * 100)], **(extra or {}))
    for a in ((P - ct) * 100 * np.array([1, -1, 1]), I, N * np.array([1, -1, 1]), U, np.clip(CO, 0, 1), S): f.write(np.ascontiguousarray(a, dtype=np.int32 if a is I or a is S else np.float32).tobytes())
    J["meshes"].append(r); STAT[name.split("_")[1]] = STAT.get(name.split("_")[1], 0) + len(I)
SOIL = ["WORLD_ground_lawn_soil", "WORLD_ground_meadow_soil", "WORLD_ground_leaves", "WORLD_ground_gravel", "WORLD_ground_mud"]; ASPH = "WORLD_asphalt_old"; NAMES = SOIL + [ASPH]
w5 = np.concatenate([np.clip(1 - W.sum(1, keepdims=True), 0, 1), W], 1); slot = w5[tri].mean(1).argmax(1); slot[kind == 1] = 5
def tiles(idx, x0, y0, s):
    if len(idx) == 0: return
    if len(idx) > 17000 and s > 4:
        h = s / 2; a, b = cx[idx] >= x0 + h, cy[idx] >= y0 + h
        for i in (0, 1):
            for j in (0, 1): yield from tiles(idx[(a == i) & (b == j)], x0 + i * h, y0 + j * h, h)
    else: yield idx, x0, y0, s
nt = 0
for idx, x0, y0, s in tiles(np.arange(len(tri)), -1600., -1660., 3200.):
    t = tri[idx]; u, I = np.unique(t, return_inverse=True); I = I.reshape(-1, 3); A = np.concatenate([V[u], Z[u, None]], 1); as_ = kind[idx] == 1; a3 = np.repeat(as_, 3); vi = t.ravel(); N = np.where(a3[:, None], NA[vi], NS[vi]); CO = np.where(a3[:, None], AW[vi], W[vi]); U = UV[vi].copy()
    if as_.any():
        CO[np.repeat(white[idx], 3), 0] = 1; CO[np.repeat(yellow[idx], 3), 1] = 1; CO[np.repeat(patch[idx], 3), 2] = 1; rd = np.repeat(road[idx], 3)
        for i, k in enumerate(LINE):
            m = rd == i
            if m.any():
                X_, Y_ = V[vi[m], 0], V[vi[m], 1]; d, sta = plan.dist(LINE[k], X_, Y_); p, n = frame(k, sta); U[m] = np.stack([sta, d * np.where((X_ - p[:, 0]) * n[:, 0] + (Y_ - p[:, 1]) * n[:, 1] >= 0, 1, -1)], 1)
    sl = slot[idx]; us = np.unique(sl); mp = np.zeros(6, int); mp[us] = np.arange(len(us)); write(f"WORLD_ground_{nt:03d}", A, I, N, U, CO, mp[sl], [NAMES[i] for i in us]); nt += 1
say("ground tiles", nt)
exec(open(H + "/hard.py", encoding="utf-8").read())
f.close(); json.dump(J, open(ROOT + "/unreal/export/WGEO.json", "w")); say("DONE", len(J["meshes"]), "meshes, triangles:", STAT)
