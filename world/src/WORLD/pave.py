"""pave.py: hard ground that others ask for in world/paving.json [{id, pts, kind: brick | concrete | asphalt}] -> unreal/export/WPAV.{bin,json}. Real bricks (herringbone or rings) on a sand bed, cast slabs, asphalt with parking bays. About 10 s.   Then merge.py"""
import sys, os, json, math, zlib; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); from shapes import *
rng = np.random.default_rng(77); f = open(ROOT + "/unreal/export/WPAV.bin", "wb"); MS = []; UP = .014; CB = C.buffer(.165)
zf = lambda Q: plan.z(Q[:, 0], Q[:, 1]) - low(Q[:, 0], Q[:, 1])
def nz(x, y, e=.4): a = np.stack([plan.z(x - e, y) - plan.z(x + e, y), plan.z(x, y - e) - plan.z(x, y + e), np.full(len(x), 2 * e)], 1); return a / np.linalg.norm(a, axis=1)[:, None]
def write(name, P, I, N, U, CO, slot, **opt):
    lo, hi = P.min(0), P.max(0); c = (lo + hi) / 2; MS.append(dict(name=name, nv=len(P), nt=len(I), off=f.tell(), slots=[["tile", slot]], cscale=1, size=(hi - lo).tolist(), at=[float(c[0] * 100), float(-c[1] * 100), float(c[2] * 100)], **({"opt": opt} if opt else {})))
    for a, t in (((P - c) * 100 * [1, -1, 1], "<f4"), (I, "<i4"), (N * [1, -1, 1], "<f4"), (U, "<f4"), (np.clip(CO, 0, 1), "<f4"), (np.zeros(len(I)), "<i4")): f.write(np.ascontiguousarray(a, dtype=t).tobytes())
def tri(g):
    """triangles of a polygon"""
    o = []
    for q in (g.geoms if hasattr(g, "geoms") else [g]):
        if q.geom_type == "Polygon" and q.area > 1e-5: o += [np.array(ccw(t).exterior.coords)[:3] for t in shapely.constrained_delaunay_triangles(q).geoms]
    return o
def cells(g, h, a=0.):
    """polygon cut into squares of h metres, turned by a: big flat ground must follow the hill"""
    c = g.centroid; k = shapely.affinity.rotate(g, -a, c, use_radians=True); x0, y0, x1, y1 = k.bounds; shapely.prepare(k); o = []
    for x in np.arange(x0, x1, h):
        for y in np.arange(y0, y1, h):
            b = box(x, y, x + h, y + h)
            if k.intersects(b): o.append(shapely.affinity.rotate(b if k.contains(b) else k.intersection(b), a, c, use_radians=True))
    return o
def sheet(name, T, lift, U, CO, slot, **opt): P = np.concatenate(T); P = np.stack([P[:, 0], P[:, 1], zf(P) + lift], 1); I = np.arange(len(P)).reshape(-1, 3); write(name, P, I, nz(P[:, 0], P[:, 1]), U(P), CO(P), slot, **opt)
def longest(g): r = np.array(g.minimum_rotated_rectangle.exterior.coords); d = np.diff(r, axis=0)[:2]; e = d[np.argmax(np.hypot(*d.T))]; return math.atan2(e[1], e[0])
import shapely.affinity
BL, BW, J = .200, .098, .0065                                               # paver length, width, joint
def bricks(g, kind, c0):
    """list of (centre, angle, length, width) or polygons that fill g"""
    a = longest(g); inn = g.buffer(-(BW + J)); shapely.prepare(inn); R = []; ed = g.buffer(-(BW / 2 + .002))
    for e in (ed.geoms if hasattr(ed, "geoms") else [ed]):                     # a row along the edge holds the rest together
        for l in [e.exterior, *e.interiors]:
            n = max(3, round(l.length / (BL + J))); s = (np.arange(n) + .5) * l.length / n; h = l.length / n / 2
            for t in s: p, q = l.interpolate(t - h), l.interpolate((t + h) % l.length); R.append(((p.x + q.x) / 2, (p.y + q.y) / 2, math.atan2(q.y - p.y, q.x - p.x), math.hypot(q.x - p.x, q.y - p.y) - J, BW, None))
    x0, y0, x1, y1 = inn.bounds; cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; D = math.hypot(x1 - x0, y1 - y0) / 2 + .3; C_ = []
    if kind == "ring":
        for i in range(int(12 / (BW + J))):
            r = (i + .5) * (BW + J); n = max(4, round(2 * math.pi * r / (BL + J)))
            for k in range(n): t = (k + .5 * (i % 2)) / n * 2 * math.pi + i * .7; C_.append((c0[0] + r * math.cos(t), c0[1] + r * math.sin(t), t + math.pi / 2, 2 * math.pi * r / n - J, BW))
    elif kind == "running":
        for i in range(-int(D / (BW + J)), int(D / (BW + J)) + 1):
            for k in range(-int(D / (BL + J)) - 1, int(D / (BL + J)) + 2): u, v = (k + .5 * (i % 2)) * (BL + J), i * (BW + J); b = a + math.pi / 2; C_.append((cx + u * math.cos(b) - v * math.sin(b), cy + u * math.sin(b) + v * math.cos(b), b, BL, BW))
    else:                                                                    # herringbone at 45 degrees
        m = (BL + J) / 2; b = a + math.pi / 4; n = int(D / m) + 3
        for i in range(-n, n):
            for k in range(-n // 2 - 1, n // 2 + 2):
                for hz in (1, 0): u, v = ((i + 4 * k + 1) * m, (i + .5) * m) if hz else ((i + 4 * k - .5) * m, (i + 1) * m); (abs(u) < D and abs(v) < D) and C_.append((cx + u * math.cos(b) - v * math.sin(b), cy + u * math.sin(b) + v * math.cos(b), b if hz else b + math.pi / 2, BL, BW))
    M = np.array(C_); c, s = np.cos(M[:, 2]), np.sin(M[:, 2]); K = np.stack([np.stack([M[:, 0] + c * M[:, 3] / 2 * p - s * M[:, 4] / 2 * q, M[:, 1] + s * M[:, 3] / 2 * p + c * M[:, 4] / 2 * q], 1) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], 1); PO = shapely.polygons(K); ok = shapely.contains(inn, PO); hit = shapely.intersects(inn, PO) & ~ok; R += [(*r, None) for r in M[ok]]
    for i in np.where(hit)[0]:
        q = inn.intersection(PO[i])
        if q.geom_type == "Polygon" and q.area > .0016: R.append((*M[i], np.array(ccw(q.simplify(.002)).exterior.coords)[:-1]))
    return R
def brick_mesh(R, tone):
    P, I, N, U, CO = [], [], [], [], []; o = 0; Z0 = zf(np.array([r[:2] for r in R])); nn = nz(np.array([r[0] for r in R]), np.array([r[1] for r in R])); far = plan.noise(np.array([r[0] for r in R]), np.array([r[1] for r in R]), 1.6)
    for (x, y, a, l, w, po), z0, n0, fa in zip(R, Z0, nn, far):
        if po is None: c, s = math.cos(a), math.sin(a); po = np.array([(x + c * l / 2 * p - s * w / 2 * q, y + s * l / 2 * p + c * w / 2 * q) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        m = len(po); ce = po.mean(0); d = po - ce; t = rng.normal(0, .006, 2) - n0[:2] / n0[2]; h = UP + .006 * fa + rng.normal(0, .0012); k = 1 - .0045 / np.maximum(np.hypot(*d.T), .02)[:, None]; r0, r1, r2 = d, d, d * k
        zz = lambda q, e: z0 + (np.array([[x, y]]) * 0 + (ce - (x, y))) @ (-n0[:2] / n0[2]) + q @ t + h + e; X = np.concatenate([np.c_[ce + r0, zz(r0, -.03)], np.c_[ce + r1, zz(r1, -.004)], np.c_[ce + r2, zz(r2, 0.)]]); i = np.arange(m); j = (i + 1) % m
        T = np.concatenate([np.stack([b + i, b + j, b + m + j], 1) for b in (0, m)] + [np.stack([b + i, b + m + j, b + m + i], 1) for b in (0, m)] + [np.stack([np.full(m - 2, 2 * m), 2 * m + np.arange(1, m - 1), 2 * m + np.arange(2, m)], 1)])
        e = po[j] - po; en = np.stack([e[:, 1], -e[:, 0]], 1) / np.maximum(np.hypot(*e.T), 1e-6)[:, None]; side = np.c_[en, np.zeros(m)]; bev = (side + [0, 0, 1]) / 2 ** .5; up = np.array([-t[0], -t[1], 1.]); NN = np.concatenate([np.repeat(side, 3, 0), np.repeat(bev, 3, 0), np.repeat(side, 3, 0), np.repeat(bev, 3, 0), np.tile(up, (3 * (m - 2), 1))])
        g = tone(rng, fa); u = X[:, :2] + rng.uniform(0, 9, 2); cl = np.r_[np.full(m, .15), np.full(m, .55), np.full(m, .95)]; P.append(X); I.append(T + o); N.append(NN); U.append(u[T.ravel()]); CO.append(np.c_[np.tile(g, (3 * m, 1)), cl][T.ravel()] * np.r_[1, 1, 1, 1]); o += 3 * m
    return [np.concatenate(q) for q in (P, I, N, U, CO)]
CLAY = np.array([(.46, .185, .115), (.40, .150, .100), (.52, .235, .150), (.33, .125, .095), (.44, .205, .145), (.27, .115, .100)])
def tone(r, fa): c = CLAY[r.choice(6, p=(.3, .24, .16, .12, .12, .06))] * r.uniform(.86, 1.12); g = c.mean(); return np.clip((c + (g - c) * .12) * (1 - .10 * fa) * 1.35, 0, 1)
done, weeds = [], []; TB = unary_union(done) if done else None
for p in PAVING:
    if "pts" not in p: continue
    g = Polygon(p["pts"]).buffer(0).difference(PV).difference(CB).difference(C); g = g.difference(unary_union(done).buffer(.004)) if done else g; g = max(g.geoms, key=lambda q: q.area) if hasattr(g, "geoms") else g; done.append(Polygon(p["pts"]).buffer(0)); n = "WORLD_pave_" + p["id"].replace("TOWN_", ""); kd = p["kind"]
    if kd == "brick":
        T = [t for c in cells(g, .5) for t in tri(c)]; sheet(n + "_bed", T, .002, lambda P: P[:, :2], lambda P: np.tile([.62, .55, .46, .5], (len(P), 1)), "WP_sand"); st = "ring" if "ring" in p["id"] else "running" if any(k in p["id"] for k in ("walk", "slip", "lib", "post")) else "herring"
        R = bricks(g, st, (145., -250.)); X = brick_mesh(R, tone); write(n, *X, "WORLD_paver", col=0); q = np.array([r[:2] for r in R]); k = rng.random(len(q)) < np.clip(.05 + .10 * plan.noise(q[:, 0], q[:, 1], 2.5) + .10 * (shapely.distance(g.boundary, shapely.points(q)) < .25), 0, 1); weeds += [(a, b, "joint") for a, b in q[k] + .05]; print(n, st, len(R), "bricks", len(X[1]), "tris")
    elif kd == "concrete":
        a = longest(g); size = 3.0 if g.area > 200 else 1.6; T, C4, UV = [], [], []
        for c in cells(g, size, a):
            for q in (c.geoms if hasattr(c, "geoms") else [c]):
                q = q.buffer(-.006, join_style="mitre")
                if q.geom_type != "Polygon" or q.area < .02: continue
                sh = np.clip(rng.normal(.92, .06), .74, 1.08); wm = rng.normal(0, .02); dz = rng.normal(0, .002); uo = rng.uniform(0, 40, 2); inn = q.buffer(-.012, join_style="mitre"); ring = lambda e, h: [np.c_[t, np.full(3, 0.)] for t in []]
                po = np.array(ccw(q).exterior.coords); pi = np.array(ccw(inn).exterior.coords) if inn.geom_type == "Polygon" and not inn.is_empty else None
                for t in (t for cc in cells(q, .75, a) for t in tri(cc)): T.append(np.c_[t, np.full(3, dz)]); C4.append(np.tile([sh * (1 + wm), sh, sh * (1 - 1.6 * wm), .95], (3, 1))); UV.append(t + uo)
                for u, v in zip(po[:-1], po[1:]): T += [np.c_[np.array([u, v, v]) , [dz - .06, dz - .06, dz]], np.c_[np.array([u, v, u]), [dz - .06, dz, dz]]]; C4 += [np.tile([.35 * sh, .35 * sh, .33 * sh, .2], (3, 1))] * 2; UV += [np.array([u, v, v]) + uo, np.array([u, v, u]) + uo]
        Q = np.concatenate(T); P = np.c_[Q[:, :2], zf(Q[:, :2]) + UP + Q[:, 2]]; I = np.arange(len(P)).reshape(-1, 3); N = np.cross(P[1::3] - P[::3], P[2::3] - P[::3]); up = np.abs(N[:, 2]) > 1e-7; sd = N / np.maximum(np.linalg.norm(N, axis=1), 1e-9)[:, None]; NN = np.where(np.repeat(up, 3)[:, None], nz(P[:, 0], P[:, 1]), np.repeat(sd, 3, 0)); K = np.concatenate(C4); K[:, :3] *= (1 + .09 * plan.noise(P[:, 0], P[:, 1], 1.1) + .10 * plan.noise(P[:, 0], P[:, 1], 6.))[:, None]; write(n, P, I, NN, np.concatenate(UV), K, "WORLD_slab_old"); print(n, len(I), "tris")
        b = np.array(g.exterior.coords); l = g.exterior; weeds += [(q.x, q.y, "joint") for q in (l.interpolate(t) for t in rng.uniform(0, l.length, int(l.length * .7)))]
    else:                                                                    # asphalt, bays along both long sides
        a = longest(g); c = g.centroid; k = shapely.affinity.rotate(g, -a, c, use_radians=True); x0, y0, x1, y1 = k.bounds; L = []
        for x in np.arange(x0 + 1.2, x1 - 1., 2.7): L += [box(x - .05, y1 - 5., x + .05, y1 - .3), box(x - .05, y0 + .3, x + .05, y0 + 5.)]
        lines = shapely.affinity.rotate(unary_union(L if p.get("lines", True) else []), a, c, use_radians=True).intersection(g.buffer(-.25)); T, W4 = [], []
        for q in cells(g, 1., a):
            for part, w in ((q.difference(lines), 0), (q.intersection(lines), 1)): t = tri(part) if not part.is_empty else []; T += t; W4 += [w] * len(t)
        W4 = np.repeat(W4, 3); col = lambda P: np.c_[W4, W4 * 0, W4 * 0, np.clip(1 - shapely.distance(g.boundary, shapely.points(P[:, :2])) / 1.1, 0, 1) * .8]; ca, sa = math.cos(a), math.sin(a); sheet(n, T, UP, lambda P: np.c_[P[:, 0] * ca + P[:, 1] * sa, -P[:, 0] * sa + P[:, 1] * ca], col, "WORLD_asphalt_old"); print(n, len(T), "tris")
f.close(); json.dump(dict(area="WORLD", meshes=MS, leaf={}, cls={}, glass={}, tile={}), open(ROOT + "/unreal/export/WPAV.json", "w")); W0 = [w for w in json.load(open(ROOT + "/world/weeds.json")) if len(w) < 6]
for x, y, k in weeds: W0.append([round(float(x), 3), round(float(y), 3), round(float(plan.z(np.array([x]), np.array([y]))[0]), 3), round(float(rng.uniform(.3, .8)), 2), k, "pave"])
json.dump(W0, open(ROOT + "/world/weeds.json", "w")); print("PAVE", len(MS), "meshes", sum(m["nt"] for m in MS), "tris", len(weeds), "weed points")
