"""FLORA scatter tool: plants for any area, stands everything on plan.z, keeps roads, pavements, houses, drives, paths and water free by itself.
Run with the normal `python` (numpy, scipy, cv2). Nothing of yours is touched: a planting becomes its own level.

    import sys; sys.path.insert(0, "C:/Backyard/world/src/FLORA"); import scatter
    P = scatter.Planting("FL_CREEK", seed=3)                         # becomes /Game/Maps/FL_CREEK. Name it FL_ + your area
    P.put("oak", x, y, s=1.1)                                        # one plant. "oak" = any variant, "oak_b" = that one. rz in radians, sink in metres
    P.scatter({"alder": 3, "hazel": 1}, area, spacing=6, clump=.5)   # weights; spacing = mean distance (m); clump 0 even .. 1 groves and gaps
    P.lawn(area, "mown")                                             # mown | dry | wild | meadow: closed cover with clean edges along everything hard
    P.hedge([(x0, y0), (x1, y1)], h=1.4)                             # clipped hedge along a line
    P.bed(area)                                                      # flower bed with tulips, daffodils, perennials
    P.save()                                                         # then:  cd unreal/tools; ./ue.sh ue_flora.py plant FL_CREEK
area = polygon [(x, y), ...] | [polygon, ...] | scatter.along(line, d0, d1) strip left of a line (negative = right) | scatter.disc(x, y, r) | function f(x, y) -> 0..1 (density)
more for scatter(): near=(line, d0, d1) distance to a line, slope=(0, .6) allowed steepness, clear=1.5 free distance to anything hard, tree=2 distance to trunks, size=(.8, 1.2), avoid=[polygons], tilt=True follow the ground
Keep plants away from your own things:  world/zones/AREA.json = [{"poly": [[x, y], ...], "kind": "hard"}]   hard = no plant and no grass, "notree" = grass only. world/keepout/AREA.json {"circles": [[x, y, r], ...]} = no trunk.
`python scatter.py list` prints all plants with height, width and triangles. ASK ME FOR A PLANTING INSTEAD: msg.py send FLORA "PLANT area, what it should look like, polygon" and I do it."""
import sys, os, json, glob, math, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, ROOT + "/world"); OUT = ROOT + "/assets/flora/out"
import plan, cv2
from scipy.spatial import cKDTree
RES = .125; X0, X1, Y0, Y1 = -330., 420., -340., 250.; W, H = int((X1 - X0) / RES), int((Y1 - Y0) / RES)
def px(p): p = np.asarray(p, float).reshape(-1, 2); return np.round(np.stack([(p[:, 0] - X0) / RES, (p[:, 1] - Y0) / RES], 1) * 16).astype(np.int32)      # 4 fractional bits
def fill(im, poly, v=255): cv2.fillPoly(im, [px(poly)], v, shift=4)
def stroke(im, line, width, v=255):
    """a line with a true width, as filled quads"""
    P = np.asarray(line, float); d = np.diff(P, axis=0); l = np.hypot(*d.T); n = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(l, 1e-9)[:, None] * width / 2
    for a, b, m in zip(P[:-1], P[1:], n): cv2.fillPoly(im, [px([a - m, b - m, b + m, a + m])], v, shift=4)
    if len(P) > 2:
        for a in P[1:-1]: cv2.circle(im, tuple(int(q) for q in px(a)[0]), int(width / 2 / RES * 16), v, -1, shift=4)
def rd(f, d):
    try: return json.load(open(ROOT + "/" + f))
    except Exception: return d
def along(line, d0, d1):
    """strip between d0 and d1 metres left of a line (negative = right)"""
    L = line if not isinstance(line, str) else plan.ROADS[line]["line"]; a = plan.offset(L, d0); b = plan.offset(L, d1); return list(a) + list(b)[::-1]
def disc(x, y, r, n=32): return [(x + r * math.cos(a), y + r * math.sin(a)) for a in np.arange(n) / n * 2 * math.pi]
_M = {}
def hard():
    """distance in metres to the next hard thing (road, pavement, path, building, drive, water, zones), < 0 inside"""
    if "D" in _M: return _M["D"]
    im = np.zeros((H, W), np.uint8); nt = np.zeros((H, W), np.uint8)
    for r, R in plan.ROADS.items():
        e = plan.edge(r); stroke(im, R["line"], R["w"] + (.30 if R["walk"] else 0))
        if R["walk"]:
            m = (e["verge_end"] + e["back"]) / 2
            for s in (1, -1): stroke(im, plan.offset(R["line"], s * m), R["walk"])
    for d in rd("world/drives.json", []):
        if "road" in d and d["road"] in plan.ROADS: s, o = plan.where(d["road"], d["x"], d["y"]); e = plan.edge(d["road"]); h = d.get("w", 3.) / 2; q = 1 if o > 0 else -1; fill(im, [plan.at(d["road"], s + a, q * b)[:2] for a, b in ((-h - .4, e["kerb"]), (h + .4, e["kerb"]), (h, e["back"]), (-h, e["back"]))])
    L = rd("world/src/STREET/lots.json", {})
    for f in L.get("footprints", []): fill(im, f["poly"])
    for f in L.get("drives", []): fill(im, f["poly"])
    for f in L.get("paths", []): stroke(im, f["line"], f["width"])
    for f in L.get("keep", []): fill(nt, f["poly"] if isinstance(f, dict) else f)
    for f in rd("world/src/TOWN/footprints.json", []) + rd("world/bays.json", []) + rd("world/paving.json", []):
        if isinstance(f, dict) and ("poly" in f or "pts" in f): fill(im, f.get("poly") or f["pts"])
        elif isinstance(f, dict) and "line" in f: stroke(im, f["line"], f.get("width", f.get("w", 1.5)))
    for f in glob.glob(ROOT + "/world/zones/*.json"):
        for z in json.load(open(f)):
            for t in ([im] if z.get("kind", "hard") == "hard" else [nt]): fill(t, z["poly"]) if "poly" in z else stroke(t, z["line"], z.get("width", 1.5))
    for f in glob.glob(ROOT + "/world/keepout/*.json"):
        for x, y, r, *_ in json.load(open(f)).get("circles", []): fill(nt, disc(x, y, r + .25, 16))
    fill(im, [(-8.2, -9.4), (8.2, -9.4), (8.2, 17.2), (-8.2, 17.2)]); stroke(im, plan.PATH, 1.7); P = np.array(plan.CREEK); cs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); hw = plan.creek_hw(cs)
    for i in range(len(P) - 1): stroke(im, P[i:i + 2], hw[i] * 2 + .1); cv2.circle(im, tuple(int(q) for q in px(P[i])[0]), int((hw[i] + .05) / RES * 16), 255, -1, shift=4)
    stroke(im, plan.OUTLET, 1.5); a = np.arange(180) / 180 * 2 * math.pi; ex = []
    for t in a: q = 1 + .07 * math.sin(2 * t + 1) + .05 * math.sin(3 * t + .4) + .025 * math.sin(7 * t); ex.append((plan.POND["c"][0] + plan.POND["r"][0] * q * math.cos(t), plan.POND["c"][1] + plan.POND["r"][1] * q * math.sin(t)))
    fill(im, ex); D = cv2.distanceTransform(255 - im, cv2.DIST_L2, 5) * RES - RES / 2; D[im > 0] = -(cv2.distanceTransform(im, cv2.DIST_L2, 5) * RES - RES / 2)[im > 0]; _M["D"] = D; _M["nt"] = nt; return D
def look(A, x, y, bi=True):
    """value of a map at x, y"""
    u, v = (np.asarray(x) - X0) / RES - .5, (np.asarray(y) - Y0) / RES - .5
    if not bi: return A[np.clip(np.round(v).astype(int), 0, H - 1), np.clip(np.round(u).astype(int), 0, W - 1)]
    i, j = np.clip(np.floor(u).astype(int), 0, W - 2), np.clip(np.floor(v).astype(int), 0, H - 2); a, b = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1); return (A[j, i] * (1 - a) + A[j, i + 1] * a) * (1 - b) + (A[j + 1, i] * (1 - a) + A[j + 1, i + 1] * a) * b
def amask(area, avoid=()):
    """area -> (uint8 mask 0..255, bbox)"""
    im = np.zeros((H, W), np.uint8)
    if callable(area): gx, gy = np.meshgrid(np.arange(X0, X1, 1.), np.arange(Y0, Y1, 1.)); im = cv2.resize((np.clip(area(gx, gy), 0, 1) * 255).astype(np.uint8), (W, H), interpolation=cv2.INTER_LINEAR)
    else:
        for p in ([area] if np.ndim(area[0][0]) == 0 else area): fill(im, p)
    for p in avoid: fill(im, p, 0)
    ys, xs = np.nonzero(im.any(1))[0], np.nonzero(im.any(0))[0]
    if not len(ys): return im, (0, 0, 0, 0)
    return im, (X0 + xs[0] * RES, Y0 + ys[0] * RES, X0 + (xs[-1] + 1) * RES, Y0 + (ys[-1] + 1) * RES)
def noise(x, y, size, seed):
    """0..1 soft clumps about `size` metres. Turned and bent, so no border runs along the map's axes"""
    x, y = np.asarray(x, float), np.asarray(y, float); a = .6 + seed * 1.13; c, q = math.cos(a), math.sin(a); x, y = x * c - y * q + 977.3 * seed, x * q + y * c - 613.7 * seed; w = size * .55; x, y = x + w * plan.noise(x + 71.3, y - 19.7, size * .83), y + w * plan.noise(x - 53.1, y + 88.9, size * .83)
    return np.clip(.5 + .62 * plan.noise(x, y, size) + .28 * plan.noise(x - 311.1, y + 127.9, size * .41), 0, 1)
def ground(x, y): return np.asarray(plan.z(np.asarray(x, float), np.asarray(y, float)))
def normal(x, y, e=.35): return np.stack([ground(x - e, y) - ground(x + e, y), ground(x, y - e) - ground(x, y + e), np.full(len(x), 2 * e)], 1) / np.sqrt((ground(x - e, y) - ground(x + e, y)) ** 2 + (ground(x, y - e) - ground(x, y + e)) ** 2 + 4 * e * e)[:, None]
_LIB = {}
ALIAS = dict(perennial=("geranium", "hosta", "strap", "bluebell"), shrub=("viburnum", "wild", "spirea", "lilac"), evergreen=("laurel", "box"), litter=("L_oak", "L_maple", "L_few"), conifer=("spruce", "pine"), street=("linden", "maple"))
def lib():
    """plant name -> meshes: "T_oak_a", "oak_a", "oak" (all variants), "tulip" (all colours) and the groups in ALIAS. From lib.json (pack.py writes it)"""
    if not _LIB:
        def put(k, n): q = _LIB.setdefault(k, []); (q.append(n) if n not in q else None)
        own = {}
        for n in sorted([q for q in rd("assets/flora/out/lib.json", {}) if q[0] in "TBHFWIGL"], key=lambda n: ("TBHFWIGL".index(n[0]), n)):
            k = n.split("_", 1)[1]; w = k.split("_"); put(n, n); b = k[:-2] if len(w) > 1 and len(w[-1]) == 1 else k.rstrip("0123456789"); put(n[:2] + b, n); [put(q, n) for q in {k, b} if own.setdefault(q, n[0]) == n[0]]      # "oak" is the tree, the leaves on the ground are "L_oak"
            if n[0] == "F": put(w[0], n)
        for k, v in ALIAS.items(): [put(k, n) for p in v for n in _LIB.get(p, [])]
    return _LIB
_TR = {}
def trunk(nm):
    """radius and centre of a tree's trunk between .4 and 1.6 m, from its mesh. For the invisible cylinders people bump into"""
    if nm not in _TR:
        J = json.load(open(f"{OUT}/{nm}.json"))["meshes"][0]
        with open(f"{OUT}/{nm}.bin", "rb") as f: f.seek(J["off"]); V = np.fromfile(f, "f4", J["nv"] * 3).reshape(-1, 3) * [.01, -.01, .01]
        q = V[(V[:, 2] > .4) & (V[:, 2] < 1.6)]
        if len(q) < 12: _TR[nm] = (0., 0., 0.)
        else: c = np.median(q[:, :2], 0); d = np.hypot(*(q[:, :2] - c).T); r = float(np.median(d)); k = d < 2.2 * r; c = q[k, :2].mean(0); _TR[nm] = (float(np.median(np.hypot(*(q[k, :2] - c).T))), float(c[0]), float(c[1]))
        import trees; k = nm[2:]; o = dict(trees.SP.get(k.rsplit("_", 1)[0], {}), **(trees.BIG[k][1] if k in trees.BIG else {})); top = 1.45 * o.get("tr", .30)
        if _TR[nm][0] > top: _TR[nm] = (top / 1.3, 0., 0.)       # low branches in the way of the measurement (spruce, hazel)
    return _TR[nm]
class Planting:
    def __init__(s, name, seed=1, off=(0, 0, None)): s.name, s.r, s.seed, s.I, s.T, s.opt, s.fixed = name, np.random.default_rng(seed), seed, {}, [], {}, []
    def add(s, mesh, x, y, z, rz, sc, n=None, sz=None):
        """instances of one mesh: arrays"""
        x, y, z, rz, sc = np.broadcast_arrays(*[np.asarray(a, float) for a in (x, y, z, rz, sc)]); k = len(x); X = np.zeros((k, 4, 4), "f4"); c, q = np.cos(rz), np.sin(rz); R = np.zeros((k, 3, 3)); R[:, 0, 0] = c; R[:, 0, 1] = -q; R[:, 1, 0] = q; R[:, 1, 1] = c; R[:, 2, 2] = 1
        if n is not None: u = n; a = np.stack([1 - u[:, 0] ** 2 / (1 + u[:, 2]), -u[:, 0] * u[:, 1] / (1 + u[:, 2]), -u[:, 0]], 1); b = np.stack([-u[:, 0] * u[:, 1] / (1 + u[:, 2]), 1 - u[:, 1] ** 2 / (1 + u[:, 2]), -u[:, 1]], 1); R = np.stack([a, b, u], 2) @ R
        X[:, :3, :3] = R * sc[:, None, None]
        if sz is not None: X[:, :3, 2] *= np.asarray(sz)[:, None]
        X[:, :3, 3] = np.stack([x, y, z], 1); X[:, 3, 3] = 1; s.I.setdefault(mesh, []).append(X)
    def names(s, plant):
        L = lib(); q = L.get(plant)
        if not q: raise KeyError(f"no plant '{plant}'. python scatter.py list")
        return q
    def put(self, plant, x, y, s=1., rz=None, sink=0., tilt=False, z=None, s_=None):
        """one plant or arrays of them. s = scale, rz = turn (radians, None = random), z = height (None = plan.z)"""
        s = s if s_ is None else s_; r = self.r; x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); n = len(x); q = self.names(plant); i = r.integers(0, len(q), n); rz = r.uniform(0, 6.283, n) if rz is None else np.broadcast_to(rz, (n,)); s = np.broadcast_to(np.asarray(s, float), (n,)); zz = (ground(x, y) if z is None else np.broadcast_to(z, (n,))) - sink
        for j in np.unique(i): m = i == j; self.add(q[j], x[m], y[m], zz[m], rz[m], s[m], normal(x[m], y[m]) if tilt else None)
        if q[0].startswith("T_"): self.T += [(float(a), float(b)) for a, b in zip(x, y)]
        return self
    def trunks(s): return s.T + [tuple(t) for f in glob.glob(OUT + "/plant/*/trunks.json") if os.path.basename(os.path.dirname(f)) != s.name for t in json.load(open(f))]
    def scatter(s, plants, area, spacing=3., clump=.4, grain=None, clear=.3, tree=0., near=None, slope=None, size=(.85, 1.18), avoid=(), tilt=False, sink=0., most=200000, cond=None):
        """returns the positions"""
        plants = {plants: 1.} if isinstance(plants, str) else ({p: 1. for p in plants} if not isinstance(plants, dict) else plants); im, (x0, y0, x1, y1) = amask(area, avoid)
        if x1 <= x0: return np.zeros((0, 2))
        r = s.r; st = spacing * .72; g = np.stack(np.meshgrid(np.arange(x0, x1, st), np.arange(y0, y1, st)), -1).reshape(-1, 2); g = g + r.uniform(0, st, g.shape); x, y = g.T; f = look(im, x, y, False) / 255.; k = f > 0; x, y, f = x[k], y[k], f[k]; k = look(hard(), x, y) > clear; x, y, f = x[k], y[k], f[k]
        if any(q[0].startswith("T_") for q in map(s.names, plants)): k = look(_M["nt"], x, y, False) == 0; x, y, f = x[k], y[k], f[k]
        f = f * (1 - clump + clump * np.clip((noise(x, y, grain or spacing * 4, s.seed + len(s.I)) - .38) * 5, 0, 1.6)) * .72 ** 2 * 1.25
        if near is not None: d = plan.dist(near[0], x, y)[0]; f = f * ((d >= near[1]) & (d <= near[2]))
        if slope is not None: q = normal(x, y); a = np.hypot(q[:, 0], q[:, 1]) / q[:, 2]; f = f * ((a >= slope[0]) & (a <= slope[1]))
        if cond is not None: f = f * cond(x, y)
        k = r.random(len(x)) < f; x, y = x[k], y[k]
        if tree: t = s.trunks(); k = cKDTree(np.array(t)).query(np.stack([x, y], 1))[0] > tree if t and len(x) else np.ones(len(x), bool); x, y = x[k], y[k]
        if len(x) > 1:      # nobody closer than .55 of the spacing
            p = np.stack([x, y], 1); o = np.ones(len(x), bool)
            for a, b in sorted(cKDTree(p).query_pairs(spacing * .55)): o[b] &= not o[a]
            x, y = x[o], y[o]
        (x, y) = (x, y) if len(x) <= most else (lambda q: (x[q], y[q]))(np.sort(r.choice(len(x), most, replace=False))); w = np.array(list(plants.values()), float); i = r.choice(len(w), len(x), p=w / w.sum()); N = list(plants)
        if len(w) > 1 and clump: i = np.where(r.random(len(x)) < clump * .8, (noise(x, y, spacing * 5, s.seed + 50) * .999 * 1.0 * len(w)).astype(int).clip(0, len(w) - 1), i)
        for j in np.unique(i): m = i == j; s.put(N[j], x[m], y[m], r.uniform(*size, m.sum()), sink=sink, tilt=tilt)
        return np.stack([x, y], 1)
    LAWN = dict(mown=("G_mown", "G_mown_h", "G_mown_q", "G_rim"), dry=("G_mown", "G_mown_h", "G_mown_q", "G_rim"), wild=("G_wild", "G_edge", "G_wild_q", "G_rimw"), meadow=("G_meadow", "G_edge", "G_wild_q", "G_rimw"))
    def lawn(s, area, kind="mown", rim=True, turn=0., avoid=(), clear=.0, high=(.9, 1.12), far=None, worn=None):
        """closed grass cover: squares of 2, 1, .5 and .25 m inside, strips along every edge. mown and dry mix in squares with a yellow or a thin spot, in groups. worn(x, y) -> 0..1: where people walk"""
        im, (x0, y0, x1, y1) = amask(area, avoid); r = s.r
        if x1 <= x0: return s
        pad = 2; i0, i1, j0, j1 = [int(np.clip(v, 0, m)) for v, m in (((x0 - X0) / RES - pad / RES, W), ((x1 - X0) / RES + pad / RES, W), ((y0 - Y0) / RES - pad / RES, H), ((y1 - Y0) / RES + pad / RES, H))]; a = im[j0:j1, i0:i1] > 127; Da = cv2.distanceTransform(a.astype(np.uint8), cv2.DIST_L2, 5) * RES - RES / 2; Dh = hard()[j0:j1, i0:i1] - clear; D = np.minimum(Da, Dh); L = lib(); big, half, quart, edge = s.LAWN[kind]
        def at(x, y): u, v = np.clip(((x - X0) / RES - i0).astype(int), 0, D.shape[1] - 1), np.clip(((y - Y0) / RES - j0).astype(int), 0, D.shape[0] - 1); return D[v, u]
        ca, sa = math.cos(turn), math.sin(turn); cx, cy = (x0 + x1) / 2, (y0 + y1) / 2; R = math.hypot(x1 - x0, y1 - y0) / 2 + 2; sizes = [2., 1., .5, .25] if big == "G_meadow" else [1., .5, .25]; top = sizes[0]; k = np.arange(-math.ceil(R / top), math.ceil(R / top)) * top + top / 2; U, V = [q.ravel() for q in np.meshgrid(k, k)]
        for a in sizes:
            x, y = cx + U * ca - V * sa, cy + U * sa + V * ca; d = at(x, y); ok = d > (a * .5 if a > .25 else .06); mesh = L[{2.: "G_meadow", 1.: big if big != "G_meadow" else "G_wild", .5: half, .25: quart}[a]]
            if ok.any():
                xx, yy = x[ok], y[ok]; n = normal(xx, yy); z = ground(xx, yy); q = r.integers(0, len(mesh), len(xx))
                if a == 1. and big == "G_mown" and "G_mown_thin" in L:
                    e = kind == "dry"; w = worn(xx, yy) if worn else 0 * xx; pt = np.clip((noise(xx, yy, 4.3, s.seed + 31) - (.56 if e else .74)) * 5, .02, .5) + w; pd = np.clip((noise(xx, yy, 5.5, s.seed + 32) - (.34 if e else .50)) * 5, .08, .85); k_ = r.random(len(xx)); mesh = L["G_mown"] + L["G_mown_dry"] + L["G_mown_thin"]; n1, n2 = len(L["G_mown"]), len(L["G_mown_dry"]); q = np.where(k_ < pt, n1 + n2 + q % len(L["G_mown_thin"]), np.where(k_ < pt + pd, n1 + q % n2, q % n1))
                if a == .5 and big == "G_mown" and "G_mown_hd" in L: n1 = len(L["G_mown_h"]); k_ = r.random(len(xx)) < np.clip((noise(xx, yy, 4., s.seed + 33) - (.35 if kind == "dry" else .52)) * 5, .06, .8) + (worn(xx, yy) if worn else 0); mesh = L["G_mown_h"] + L["G_mown_hd"]; q = np.where(k_, n1 + q % len(L["G_mown_hd"]), q % n1)
                tn = turn + r.integers(0, 4, len(xx)) * math.pi / 2; h = r.uniform(*high, len(xx)) if kind in ("mown", "dry") else .8 + .5 * noise(xx, yy, 9, s.seed)
                for j in np.unique(q): m = q == j; s.add(mesh[j], xx[m], yy[m], z[m] - .004, tn[m], np.full(m.sum(), 1.03), n[m], h[m])
            rest = ~ok & (d > -a * .75); U, V = U[rest], V[rest]; o = a / 4; U, V = np.concatenate([U - o, U + o, U - o, U + o]), np.concatenate([V - o, V - o, V + o, V + o])
        if rim:
            from contourpy import contour_generator
            em = L[edge]; Dn = np.where(Da > .3, Dh, -1.); P = []       # edges against hard things only
            for c in contour_generator(z=np.where(Da > .12, Dh, np.minimum(Dh, .02) - .02), name="serial").lines(.0):
                q = c * RES + [X0 + i0 * RES + RES / 2, Y0 + j0 * RES + RES / 2]; l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(q, axis=0).T))])
                if l[-1] < .5: continue
                t = np.arange(.2, l[-1], .42) + r.uniform(-.04, .04, len(np.arange(.2, l[-1], .42))); g = lambda w: np.stack([np.interp(np.clip(w, 0, l[-1]), l, q[:, 0]), np.interp(np.clip(w, 0, l[-1]), l, q[:, 1])], 1); e = g(t + .2) - g(t - .2); P.append(np.concatenate([g(t), e / np.maximum(np.hypot(*e.T), 1e-6)[:, None]], 1))
            if P:
                P = np.concatenate(P); n_ = np.stack([-P[:, 3], P[:, 2]], 1); inn = P[:, :2] + n_ * .2; b = look(hard(), *inn.T) < look(hard(), *(P[:, :2] - n_ * .2).T); n_[b] *= -1; ok = (look(im, *(P[:, :2] + n_ * .3).T, False) > 127); P, n_ = P[ok], n_[ok]; x, y = P[:, 0], P[:, 1]; q = r.integers(0, len(em), len(x)); az = np.arctan2(n_[:, 1], n_[:, 0]) - math.pi / 2
                gx, gy = x + n_[:, 0] * .15, y + n_[:, 1] * .15; N = normal(gx, gy); z = ground(gx, gy); z = z - (N[:, 0] * (x - gx) + N[:, 1] * (y - gy)) / N[:, 2]
                for j in np.unique(q): m = q == j; s.add(em[j], x[m], y[m], z[m] - .004, az[m], np.full(m.sum(), 1.), N[m], r.uniform(.8, 1.25, m.sum()))
        return s
    def hedge(s, line, h=1.4, w=None, plant="hedge", **k):
        """clipped hedge: 1 m pieces end to end along the line, a little uneven"""
        L = lib(); q = L[plant]; P = np.asarray(line, float); d = np.diff(P, axis=0); l = np.hypot(*d.T)
        for a, e, n in zip(P[:-1], d, l):
            m = max(1, round(n / .92)); t = (np.arange(m) + .5) / m; x, y = a[0] + e[0] * t, a[1] + e[1] * t; az = math.atan2(e[1], e[0]) + s.r.integers(0, 2, m) * math.pi; i = s.r.integers(0, len(q), m)
            ends = [e_ for e_ in ((0, P[0]), (m - 1, P[-1])) if np.hypot(*(np.array([x[e_[0]], y[e_[0]]]) - e_[1])) < n / m]; E = L.get(plant + "_e")
            for e_, p_ in (ends if E else ()): i[e_] = -1; s.add(E[int(s.r.integers(len(E)))], x[e_:e_ + 1], y[e_:e_ + 1], ground(x[e_:e_ + 1], y[e_:e_ + 1]) - .03, [math.atan2(*(p_ - [x[e_], y[e_]])[::-1])], [n / m / .92], None, [h / 1.4])      # leafy ends
            for j in np.unique(i[i >= 0]): g = i == j; s.add(q[j], x[g], y[g], ground(x[g], y[g]) - .03, az[g], np.full(g.sum(), n / m / .92 * (1. if w is None else 1.)), None, s.r.uniform(.96, 1.04, g.sum()) * h / 1.4)
        return s
    def bed(s, area, plants=None, spacing=.24, **k): return s.scatter(plants or {"tulip": 3, "daffodil": 2, "perennial": 3, "lavender": 1, "narcissus": 1}, area, spacing, clump=.75, grain=1.6, clear=k.pop("clear", .12), **k)
    def again(s, folder=None):
        """the same plants once more (from raw.npz, or from an old folder with .inst files): when the ground or the lawn rules changed, nobody moves"""
        f = f"{OUT}/plant/{s.name}/raw.npz"
        if folder:
            import foot
            for q in glob.glob(folder + "/*.inst"): s.I[os.path.basename(q)[:-5]] = [foot.inst(q)]
            s.T = [tuple(t) for t in json.load(open(folder + "/trunks.json"))]
        else: q = np.load(f); s.fixed = [tuple(v) for v in q["fixed"]]; s.T = [tuple(v) for v in q["T"]]; s.I = {k[2:]: [q[k]] for k in q.files if k[:2] == "m_"}
        s.I.pop("K_trunk", None); return s
    def save(s, stand=True):
        s.I.pop("K_trunk", None); K = []
        os.makedirs(f"{OUT}/plant/{s.name}", exist_ok=True); np.savez(f"{OUT}/plant/{s.name}/raw.npz", fixed=np.array(s.fixed, float).reshape(-1, 3), T=np.array(s.T, float).reshape(-1, 2), **{"m_" + m: np.concatenate(q) for m, q in s.I.items() if q})      # as planted, before it is set on the ground: again()
        if stand: import foot; foot.stand(s, plan.z, (X0, X1, Y0, Y1), {k: v["size"] for k, v in rd("assets/flora/out/lib.json", {}).items()})      # real ground, no doubled lawns, nothing on paving
        for m, q in s.I.items():       # trees themselves do not collide (their low branches would), a hidden cylinder in the trunk does
            if m[:2] == "T_":
                r, cx, cy = trunk(m); X = np.concatenate(q); k = np.linalg.norm(X[:, :3, 0], axis=1); Y = np.zeros_like(X); Y[:, 0, 0] = Y[:, 1, 1] = k * r * 1.08; Y[:, 2, 2] = 2.6; Y[:, 3, 3] = 1; Y[:, :3, 3] = (X[:, :3, :3] @ np.array([cx, cy, 0.])) + X[:, :3, 3]; K += [Y] if r > .025 else []
        if K: s.I["K_trunk"] = K
        D = f"{OUT}/plant/{s.name}"; os.makedirs(D, exist_ok=True); [os.remove(f) for f in glob.glob(D + "/*.inst")]; J = []; F = np.diag([1., -1, 1, 1]); nt = 0; info = rd("assets/flora/out/lib.json", {})
        for m, q in sorted(s.I.items()): X = F @ np.concatenate(q) @ F; X[:, :3, 3] *= 100; X.astype("f4").tofile(f"{D}/{m}.inst"); J.append(dict(mesh=m, file=m, n=len(X), **({"opt": s.opt[m]} if m in s.opt else {}))); nt += len(X)
        json.dump(dict(plants=J), open(D + "/plants.json", "w")); json.dump(s.T, open(D + "/trunks.json", "w")); print(f"{s.name}: {nt} instances of {len(J)} meshes, {len(s.T)} trees.   cd unreal/tools; ./ue.sh ue_flora.py plant {s.name}", {j['mesh']: j['n'] for j in J} if len(J) < 12 else ""); return s
if __name__ == "__main__" and "list" in sys.argv:
    for n, v in sorted(rd("assets/flora/out/lib.json", {}).items()): print(f"{n:22s} {v['size'][2]:6.2f} m high  {max(v['size'][:2]):5.2f} m wide  {v['nt']:9d} tris")
