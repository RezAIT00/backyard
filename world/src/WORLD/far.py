"""far.py: everything seen beyond the walk, so that no edge shows. Woods on the hills (patches of 16 crowns), single trees behind the lots, roofs of the next streets, barn and silo, water tower, mast, hay bales -> unreal/export/WFAR.{bin,json,inst}. numpy only, ~20 s"""
import sys, os, json, math, time, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
from shapes import *; import props as PR; from props import MB, M4, trans, rotz, K1, W1, plate, cell; T0 = time.time(); rg = np.random.default_rng(21); RAW = []
def hillz(x, y):
    """ground height with the hills of geo.py (keep the two the same)"""
    x, y = np.asarray(x, float), np.asarray(y, float); R_ = np.hypot(x - 15, y + 75); an = np.arctan2(y + 75, x - 15); return plan.z(x, y) + ss(420, 1150, R_) * (34 + 15 * np.sin(an * 2 + 1.1) + 10 * np.sin(an * 5 + 4) + 6 * np.sin(an * 11 + 2)) + 5 * plan.noise(x, y, 120.) * ss(380, 700, R_)
def h1(x, y): return float(np.ravel(hillz(np.array([x]), np.array([y])))[0])
# ------------------------------------------------------------------ trees made of leaf clumps
def sphere(n, r): k = np.arange(n) + .5; ph = np.arccos(1 - 2 * k / n); th = math.pi * (1 + 5 ** .5) * k + r.uniform(0, 6); return np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], 1)
SPEC = dict(maple=(12.5, 4.6, .30, 13), oak=(11.5, 5.6, .24, 14), ash=(15., 4.4, .34, 12), birch=(12., 2.7, .28, 9), linden=(13.5, 4.4, .22, 12), apple=(5.2, 2.7, .22, 7))      # height, radius, where the crown begins, lobes
def tree(kind, seed, ts=.34, dens=1.):
    """triangles of one tree: P (n,3,3), N (n,3,3), colour (n,3) = (light 0..1, warm 0..1, bark 0/1)"""
    r = np.random.default_rng(seed); P, N, C = [], [], []
    def leaves(c, rad, n, ref, sh0):
        d = sphere(n, r) + r.normal(0, .12, (n, 3)); d /= np.linalg.norm(d, axis=1)[:, None]; q = c + d * rad * (1 + r.normal(0, .10, (n, 1)) + .10 * np.sin(d @ np.array([5., 3, 4]) + seed)[:, None]); return q, d
    def tri(q, d, s, light, warm, flat=.75):
        n = len(q); a = r.normal(0, 1, (n, 3)); nn = d * flat + a * (1 - flat); nn /= np.linalg.norm(nn, axis=1)[:, None]; u = np.cross(nn, r.normal(0, 1, (n, 3))); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(nn, u); s = s[:, None] * r.uniform(.7, 1.3, (n, 1)); t = np.stack([q + u * s, q - u * s * .55 + v * s * .85, q - u * s * .45 - v * s * .85], 1); P.append(t); m = d + nn * .35 + [0, 0, .15]; m /= np.linalg.norm(m, axis=1)[:, None]; N.append(np.repeat(m[:, None], 3, 1)); C.append(np.stack([light, warm, np.zeros(n)], 1))
    def limb(a, b, r0, r1, k=6): a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); u = np.cross(d, [.3, .9, .1]); u /= np.linalg.norm(u); v = np.cross(d, u); t = np.arange(k + 1) / k * 2 * math.pi; e = np.cos(t)[:, None] * u + np.sin(t)[:, None] * v; A_, B_ = a + e * r0, b + e * r1; P.append(np.concatenate([np.stack([A_[:-1], A_[1:], B_[1:]], 1), np.stack([A_[:-1], B_[1:], B_[:-1]], 1)])); N.append(np.concatenate([np.stack([e[:-1], e[1:], e[1:]], 1), np.stack([e[:-1], e[1:], e[:-1]], 1)])); C.append(np.tile([.8, .5, 1.], (2 * k, 1)))
    if kind in ("spruce", "pine"):
        h = 16. if kind == "spruce" else 17.; z0_ = .06 if kind == "spruce" else .42; limb((0, 0, -.8), (0, 0, h * .96), .24, .03); tiers = 17 if kind == "spruce" else 9
        for i in range(tiers):
            f = i / (tiers - 1); z = h * (z0_ + (1 - z0_) * f ** .92); R = (3.1 * (1 - f) ** .85 + .15) if kind == "spruce" else 3.4 * math.sin(math.pi * min(1, .25 + .75 * f) ) ** .7 + .3; nb = 11 if kind == "spruce" else 7
            for b in range(nb):
                a = (b + r.random() * .8) / nb * 6.283 + i; L = R * r.uniform(.75, 1.12); k = max(3, int(L / ts * 3.2 * dens)); t = r.uniform(.15, 1, k); q = np.stack([np.cos(a) * L * t, np.sin(a) * L * t, z - (.30 if kind == "spruce" else -.18) * L * t + .12 * L * t ** 2], 1) + r.normal(0, .13 + .10 * (1 - t)[:, None], (k, 3)); d = np.stack([np.cos(a) * t, np.sin(a) * t, .55 + 0 * t], 1); tri(q, d / np.linalg.norm(d, axis=1)[:, None], np.full(k, ts * .95), .30 + .55 * t * r.uniform(.8, 1.1, k), np.full(k, r.random() * .3), .55)
    else:
        h, R, z0_, nl = SPEC[kind]; cz = h * (z0_ + 1) / 2; hz = h * (1 - z0_) / 2; lobes = []; limb((0, 0, -.8), (r.normal(0, .15), r.normal(0, .15), h * .55), .026 * h, .012 * h)
        d = sphere(nl, r); d[:, 2] = d[:, 2] * .95 + .05
        for i in range(nl): p = np.array([d[i, 0] * R * .60, d[i, 1] * R * .60, cz + d[i, 2] * hz * .62]) + r.normal(0, R * .07, 3); lobes.append((p, R * r.uniform(.40, .58) * (1 if kind != "birch" else .8))); limb((0, 0, h * r.uniform(.22, .45)), p, .010 * h, .004 * h, 4)
        lobes.append((np.array([0, 0, cz + hz * .1]), R * .62)); K = np.array([l[0] for l in lobes]); RR = np.array([l[1] for l in lobes])
        for i, (c, rad) in enumerate(lobes):
            n = int(4 * math.pi * rad * rad / (ts * ts * .72) * 1.05 * dens); q, dd = leaves(c, rad, n, None, 0); e = np.linalg.norm(q[:, None] - K[None], axis=2) / RR; e[:, i] = 9; keep = e.min(1) > .80; q, dd = q[keep], dd[keep]; g = np.linalg.norm((q - [0, 0, cz]) / [R, R, hz], axis=1); o = (q - [0, 0, cz]) / [R, R, hz]; o /= np.linalg.norm(o, axis=1)[:, None]; l = np.clip(.30 + .55 * np.clip(g - .35, 0, 1) + .22 * dd[:, 2] + .10 * o[:, 2], .08, 1) * r.uniform(.78, 1.15, len(q)); tri(q, dd * .55 + o * .6, np.full(len(q), ts), l, np.clip(r.normal(.35, .2) + r.normal(0, .12, len(q)), 0, 1))
            n = max(8, n // 7); q = c + sphere(n, r) * rad * .72; tri(q, sphere(n, r), np.full(n, ts * 2.1), np.full(n, .10), np.full(n, .2), 1.)       # dark inside, so light does not fall straight through
    return np.concatenate(P), np.concatenate(N), np.concatenate(C)
def raw(name, parts, at, **opt):
    """parts: [(P, N, C, mat)] -> one mesh"""
    RAW.append((name, parts, at, opt))
def leafmesh(t, M=None):
    P, N, C = t
    if M is not None: P = P @ M[:3, :3].T + M[:3, 3]; N = N @ (M[:3, :3] / np.cbrt(np.linalg.det(M[:3, :3]))).T
    return P, N, C
KINDS = ["maple", "oak", "ash", "linden", "birch", "spruce", "pine", "apple"]
def woods():
    T = {k: [tree(k, 7 * i + j * 100 + 3, .33) for j in range(2 if k not in ("apple", "pine", "birch") else 1)] for i, k in enumerate(KINDS)}; print(f"[{time.time() - T0:.0f}s] trees", {k: len(v[0][0]) for k, v in T.items()})
    # single trees behind the lots and around the fields
    U = []; cand = rg.uniform((-430, -470), (520, 330), (26000, 2)); x, y = cand.T; dl = plan.dist(plan.LOOP, x, y)[0]; rd = np.min([plan.dist(l, x, y)[0] for l in LINE.values()], 0); L = json.load(open(ROOT + "/world/src/STREET/lots.json")); ho = np.array([(h["x"], h["y"]) for h in L["houses"]]); dh = np.hypot(x[:, None] - ho[:, 0], y[:, None] - ho[:, 1]).min(1); cr = np.minimum(plan.dist(plan.CREEK, x, y)[0], plan.dist(plan.PATH, x, y)[0]); n1 = plan.noise(x, y, 60.); n2 = plan.noise(x + 90, y, 26.)
    hollow = (x > 118) & (x < 262) & (y < -66) & (y > -196); mid = (x > -92) & (x < 118) & (y < -62) & (y > -200); barn = np.hypot(x - 128, y + 128) < 26; east = (x > 305) & (y > -215) & (y < 40); north = (y > 84) & (x > -70); south = (y < -318)
    p = np.zeros(len(x)); p[(dl > 105)] = .30; p[mid] = np.where((y[mid] > -80) | (y[mid] < -186), .8, np.where(n2[mid] > .32, .55, .03)); p[hollow] = np.where(np.abs(x[hollow] - 124) < 6, .7, np.where((y[hollow] > -72) & (x[hollow] < 236), .5, .006)); p[east] = np.where(n1[east] > .05, .6, .02); p[north] = np.where((n1[north] > -.1) | (np.abs(y[north] - 88) < 5), .6, .03); p[south] = np.where((n1[south] > -.2) | (np.abs(y[south] + 324) < 5), .7, .05); p[(x < -98) & (dl > 45)] = .85; p[(dh < 13) | (rd < 9) | (cr < 14) | barn] = 0; p[(np.abs(x - 340) < 40) & (np.abs(y + 236) < 40)] *= .3; p[(y > -205) & (y < 82) & (x > -98) & (x < 305) & ~mid & ~hollow] = 0; p[(y < -205) & (y > -318) & (x > -40) & (x < 318)] = 0; p[(np.hypot(x - 128, y + 128) < 90) & hollow & (y > -170) & (np.abs(x - 124) > 6)] *= .3
    p[(dl < 90) | (rd < 45) & (dl < 118)] = 0                                # there stand real trees now (plant.py field, FLORA's creek woods)
    ok = rg.random(len(x)) < p; q = cand[ok]; from scipy.spatial import cKDTree; o = np.ones(len(q), bool); [o.__setitem__(b, False) for a, b in sorted(cKDTree(q).query_pairs(6.2)) if o[a]]; q = q[o]; z = hillz(*q.T); w = np.array([5, 5, 2.5, 2, 1.3, 1.7, 1.0, .5]); k = rg.choice(len(KINDS), len(q), p=w / w.sum()); z8 = z
    for i, kd in enumerate(KINDS):
        for j, t in enumerate(T[kd]):
            s = (k == i) & (np.arange(len(q)) % len(T[kd]) == j)
            if s.any(): raw(f"WF_tree_{kd}{j}", [(*leafmesh(t), "WF_leaf")], [M4(a, b, c - .15, rg.uniform(0, 6.28), rg.normal(0, .025, 2), rg.uniform(.72, 1.25)) for (a, b), c in zip(q[s], z8[s])], col=0)
    print(f"[{time.time() - T0:.0f}s] single trees", len(q)); json.dump([[round(float(a), 1), round(float(b), 1)] for a, b in q if plan.dist(plan.LOOP, a, b)[0] < 130], open(ROOT + "/checks/WORLD/fartrees.json", "w"))
    # the hills: patches of crowns, 46 m wide, coarse leaves
    Tc = {k: tree(k, 900 + i, .85, .9) for i, k in enumerate(KINDS[:7])}; PT = []
    for v in range(6):
        g = np.stack(np.meshgrid(np.arange(5), np.arange(5)), -1).reshape(-1, 2) * 9.4 - 18.8 + rg.uniform(-3, 3, (25, 2)); pw = np.array([5, 5, 3, 3, 1, 2, 1.]) * (1, 1, 1, 1, 1, .3 if v < 4 else 4, .3 if v < 4 else 3); S = [leafmesh(Tc[KINDS[i]], M4(a, b, 0, rg.uniform(0, 6.28), (0, 0), rg.uniform(.85, 1.25))) for (a, b), i in zip(g, rg.choice(7, 25, p=pw / pw.sum()))]; PT.append(tuple(np.concatenate([s[i] for s in S]) for i in range(3))); PT[-1][2][:, 1] = np.clip(PT[-1][2][:, 1] + np.repeat(rg.normal(0, .25, 25), [len(s[0]) for s in S]), 0, 1)
    G = np.stack(np.meshgrid(np.arange(-1500, 1500, 38.), np.arange(-1500, 1500, 38.)), -1).reshape(-1, 2) + [15, -75]; G = G + rg.uniform(-9, 9, G.shape); R = np.hypot(G[:, 0] - 15, G[:, 1] + 75); n = plan.noise(G[:, 0], G[:, 1], 210.) + .5 * plan.noise(G[:, 0], G[:, 1], 80.); ok = (R > 430) & (R < 1330) & (n > np.interp(R, [430, 620, 800], [.10, -.22, -.6])) & ~((np.abs(G[:, 1] + 210) < 70) & (G[:, 0] > 0) & (R < 520)); G = G[ok]; zz = hillz(G[:, 0], G[:, 1]); e = 12.; gx, gy = (hillz(G[:, 0] + e, G[:, 1]) - hillz(G[:, 0] - e, G[:, 1])) / (2 * e), (hillz(G[:, 0], G[:, 1] + e) - hillz(G[:, 0], G[:, 1] - e)) / (2 * e); v = rg.integers(0, 6, len(G))
    for i in range(6):
        A = []
        for (a, b), c, sx_, sy_ in zip(G[v == i], zz[v == i], gx[v == i], gy[v == i]): M = np.eye(4); M[2, 0], M[2, 1] = sx_, sy_; A.append(trans(a, b, c - .6) @ M @ rotz(rg.uniform(0, 6.28)) @ np.diag([1, 1, rg.uniform(.85, 1.2), 1.]))
        raw(f"WF_wood{i}", [(*PT[i], "WF_leaf")], A, col=0, shadow=0)
    print(f"[{time.time() - T0:.0f}s] wood patches", len(G), "triangles each", len(PT[0][0]))
# ------------------------------------------------------------------ roofs of the next streets
def house(v):
    m = MB(70 + v); r = m.rng; m.bev = 0; w, d = r.uniform(10, 14), r.uniform(7.6, 9.4); two = v % 3 != 1; h = 5.6 if two else 2.9; p = r.uniform(.45, .75); wc = [(.62, .60, .55), (.36, .13, .10), (.30, .36, .40), (.60, .52, .36), (.44, .46, .40), (.66, .66, .64)][v]; rc = [(.16, .15, .15), (.13, .10, .08), (.18, .17, .16), (.12, .12, .13), (.17, .11, .08), (.15, .16, .15)][v]; tr = (.70, .69, .65); o = .35
    m.bx(-w / 2, w / 2, -d / 2, d / 2, -1, h, "WF_wall", wc); ry = d / 2 + o; rz_ = h + p * d / 2; e = h - p * o
    for s in (-1, 1): m.poly([(-w / 2 - o, s * ry, e), (w / 2 + o, s * ry, e), (w / 2 + o, 0, rz_ + .12), (-w / 2 - o, 0, rz_ + .12)], "WF_roof", rc, out=(0, s, 1)); m.bx(-w / 2 - o, w / 2 + o, min(s * ry, s * (ry - .04)), max(s * ry, s * (ry - .04)), e - .18, e, "WF_wall", tr)
    for s in (-1, 1): m.poly([(s * w / 2, -d / 2, h), (s * w / 2, d / 2, h), (s * w / 2, 0, rz_)], "WF_wall", wc, out=(s, 0, 0)); [m.beam((s * (w / 2 + o - .03), t * ry, e - .08), (s * (w / 2 + o - .03), 0, rz_ + .02), .05, .18, "WF_wall", tr) for t in (-1, 1)]
    for s in (-1, 1):
        for fl in range(2 if two else 1):
            n = 4
            for i in range(n): x = -w / 2 + w * (i + .5) / n + r.uniform(-.3, .3); zc = 1.65 + fl * 2.7; m.bx(x - .56, x + .56, s * d / 2 - .03, s * d / 2 + .03, zc - .72, zc + .72, "WF_wall", tr); m.bx(x - .45, x + .45, s * d / 2 - .04, s * d / 2 + .04, zc - .62, zc + .62, "WF_pane", W1)
    for s in (-1, 1): m.bx(s * w / 2 - .03, s * w / 2 + .03, -.5, .5, h - 1.9, h - .5, "WF_wall", tr); m.bx(s * w / 2 - .04, s * w / 2 + .04, -.4, .4, h - 1.8, h - .6, "WF_pane", W1)
    x = r.uniform(-.3, .3) * w; m.bx(x - .42, x + .42, .3, .95, h - .5, rz_ + 1.0, "WP_brick", W1)
    if v in (0, 2, 5): q = r.choice((-1, 1)); m.bx(min(q * w / 2, q * (w / 2 + 4)), max(q * w / 2, q * (w / 2 + 4)), -d / 2 + 1, d / 2 - 1.2, -1, 2.6, "WF_wall", wc); [m.poly([(q * w / 2, t * (d / 2 - .8) - .1, 2.5), (q * (w / 2 + 4.3), t * (d / 2 - .8) - .1, 2.5), (q * (w / 2 + 4.3), -.1, 4.1), (q * w / 2, -.1, 4.1)], "WF_roof", rc, out=(0, t, 1)) for t in (-1, 1)]
    return m
def houses():
    at = {i: [] for i in range(6)}; rows_ = [((-60, 104), (290, 112), 24), ((-50, 140), (330, 150), 25), ((335, 40), (342, -190), 26), ((372, 60), (380, -170), 26), ((-10, -352), (300, -340), 24), ((20, -392), (330, -380), 25), ((330, 78), (520, 66), 26), ((380, -300), (520, -270), 28)]; L = []
    for (x0, y0), (x1, y1), st in rows_:
        n = int(math.hypot(x1 - x0, y1 - y0) / st)
        for i in range(n + 1):
            if rg.random() < .16: continue
            t = i / max(n, 1); x, y = x0 + (x1 - x0) * t + rg.normal(0, 1.5), y0 + (y1 - y0) * t + rg.normal(0, 1.8)
            if min(plan.dist(l, x, y)[0] for l in LINE.values()) < 16: continue
            at[int(rg.integers(0, 6))].append(M4(x, y, float(h1(x, y)), math.atan2(y1 - y0, x1 - x0) + rg.normal(0, .06) + (math.pi if rg.random() < .5 else 0))); L.append((x, y))
    for i, a in at.items():
        if a: PR.add(f"WF_house{i}", house(i), a, col=0)
    return L
def landmarks():
    m = MB(80); m.bev = 0; w, d, h = 11., 17., 4.6; red = (.30, .062, .040); tr = (.62, .60, .56); g = [(-w / 2, h), (-w / 2 + 2.0, h + 3.1), (0, h + 4.6), (w / 2 - 2.0, h + 3.1), (w / 2, h)]      # barn with a broken roof
    m.bx(-w / 2, w / 2, -d / 2, d / 2, -1, h, "WF_board", red)
    for s in (-1, 1): m.poly([(x, s * d / 2, z) for x, z in g], "WF_board", red, out=(0, s, 0)); m.bx(-1.9, 1.9, s * d / 2 - .05, s * d / 2 + .05, 0, 3.4, "WF_board", (.24, .05, .035)); [m.beam((-1.9 * a, s * (d / 2 + .06), .1), (1.9 * a, s * (d / 2 + .06), 3.3), .05, .2, "WF_wall", tr, up=(0, s, 0)) for a in (-1, 1)]; [m.bx(a - .1, a + .1, s * d / 2 - .07, s * d / 2 + .07, 0, 3.5, "WF_wall", tr) for a in (-2, 2)]; m.bx(-2.1, 2.1, s * d / 2 - .07, s * d / 2 + .07, 3.4, 3.6, "WF_wall", tr); m.bx(-.7, .7, s * d / 2 - .06, s * d / 2 + .06, h + 1.4, h + 2.8, "WF_pane", W1)
    for (x0, z0_), (x1, z1) in zip(g, g[1:]): xs = np.linspace(-d / 2 - .4, d / 2 + .4, 30); m.poly([(x0 * 1.03, -d / 2 - .4, z0_ + .05), (x1 * 1.03, -d / 2 - .4, z1 + .05), (x1 * 1.03, d / 2 + .4, z1 + .05), (x0 * 1.03, d / 2 + .4, z0_ + .05)], "WORLD_P_roof", (.95, .5, 0), out=((x0 + x1) / 2, 0, 5)); [m.beam((x0 * 1.03, y, z0_ + .06), (x1 * 1.03, y, z1 + .06), .04, .05, "WORLD_P_roof", (.9, .4, 0)) for y in xs]
    m.bx(-.7, .7, -1, 1, h + 4.4, h + 5.6, "WF_wall", tr); m.lathe([(1.15, 0), (.0, .9)], "WORLD_P_roof", (.9, .4, 0), 4, 0, 0, h + 5.6, a0=math.pi / 4, a1=2.25 * math.pi)
    m.lathe([(2.1, -1), (2.1, 11.2), (2.0, 11.4), (1.7, 12.3), (1.0, 12.9), (0, 13.1)], "WORLD_P_roof", (1.05, .10, 0), 30, 9.6, -5.); [m.lathe([(2.1, z), (2.14, z + .04), (2.1, z + .08)], "WORLD_P_roof", (.8, .3, 0), 30, 9.6, -5.) for z in np.arange(.5, 11, .75)]; m.bx(9.6 - .35, 9.6 + .35, -7.6, -6.9, 0, 11.6, "WORLD_P_roof", (.9, .3, 0)); m.bx(w / 2, w / 2 + 5, 1, 7.5, -1, 2.6, "WF_board", (.27, .06, .04)); m.poly([(w / 2, .7, 3.8), (w / 2 + 5.4, .7, 2.5), (w / 2 + 5.4, 7.8, 2.5), (w / 2, 7.8, 3.8)], "WORLD_P_roof", (.9, .5, 0), out=(0, 0, 1))
    PR.add("WF_barn", m, [M4(128, -128, float(plan.z(128, -128)), .35)])
    m = MB(81); m.edge = .1; hz = 27.; c = (1, .12, 0)                       # water tower
    for i in range(6):
        a = i * math.pi / 3; m.tube([(5.2 * math.cos(a), 5.2 * math.sin(a), -1), (3.9 * math.cos(a), 3.9 * math.sin(a), hz)], .26, "WORLD_P_tower", c, 10); b = a + math.pi / 3
        for z0_, z1 in ((1, 9.5), (9.5, 18), (18, 26.5)): R = lambda z: 5.2 - 1.3 * (z + 1) / (hz + 1); m.tube([(R(z0_) * math.cos(a), R(z0_) * math.sin(a), z0_), (R(z1) * math.cos(b), R(z1) * math.sin(b), z1)], .035, "WORLD_P_tower", c, 5); m.tube([(R(z0_) * math.cos(b), R(z0_) * math.sin(b), z0_), (R(z1) * math.cos(a), R(z1) * math.sin(a), z1)], .035, "WORLD_P_tower", c, 5); m.tube([(R(z1) * math.cos(a), R(z1) * math.sin(a), z1), (R(z1) * math.cos(b), R(z1) * math.sin(b), z1)], .10, "WORLD_P_tower", c, 6)
    m.cyl(0, 0, -1, hz - 1.8, .55, "WORLD_P_tower", c, 16); m.lathe([(.55, hz - 2.4), (2.2, hz - 1.5), (3.7, hz - .4), (4.3, hz + .8), (4.3, hz + 5.2), (4.45, hz + 5.25), (4.45, hz + 5.45), (2.4, hz + 7.0), (.3, hz + 7.9), (.3, hz + 8.4), (0, hz + 8.5)], "WORLD_P_tower", c, 48); m.lathe([(4.3, hz + .7), (5.1, hz + .7), (5.1, hz + .8), (4.3, hz + .8)], "WORLD_P_tower", c, 36)
    for i in range(36): a = i * math.pi / 18; m.tube([(5.05 * math.cos(a), 5.05 * math.sin(a), hz + .8), (5.05 * math.cos(a), 5.05 * math.sin(a), hz + 1.8)], .02, "WORLD_P_tower", c, 4)
    [m.lathe([(5.03, z), (5.07, z), (5.07, z + .04), (5.03, z + .04)], "WORLD_P_tower", c, 36, 0, 0, hz) for z in (1.3, 1.8)]; f = cell("tower")
    for a0 in (-2.6, .54):
        G = lambda u, v: np.stack([4.33 * np.cos(a0 + (u - .5) * 2.2), 4.33 * np.sin(a0 + (u - .5) * 2.2), hz + 2.0 + 2.1 * v], 1); m.grid(G, 24, 2, "WP_signs"); P, nn, uv, cc, kk = m.q[-1]; uu, vv = np.meshgrid(np.linspace(0, 1, 25), np.linspace(0, 1, 3)); cu = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2).reshape(-1, 4); m.q[-1] = (P, nn, np.stack(f(cu(uu), cu(vv)), -1), cc, kk)
    PR.add("WF_tower", m, [M4(436, 28, float(h1(436, 28)), 0)])
    m = MB(82); hh = 62.                                                     # lattice mast on the southern hill
    for i in range(3):
        a, b = i * 2.0944, (i + 1) * 2.0944
        for k in range(20): z0_, z1 = hh * k / 20, hh * (k + 1) / 20; R = lambda z: 2.3 * (1 - z / hh) + .35; col = (1, .1, k // 3 % 2); p = lambda t, z: (R(z) * math.cos(t), R(z) * math.sin(t), z); m.tube([p(a, z0_), p(a, z1)], .09, "WORLD_P_mast", col, 5); m.tube([p(a, z0_), p(b, z1)], .04, "WORLD_P_mast", col, 4); m.tube([p(b, z0_), p(a, z1)], .04, "WORLD_P_mast", col, 4)
    m.cyl(0, 0, hh, hh + 6, .06, "WORLD_P_mast", (1, 0, 0), 6); x, y = 330., -620.; PR.add("WF_mast", m, [M4(x, y, float(h1(x, y)) - 1, .3)], shadow=0)
    m = MB(83); n = 26; m.lathe([(0, .62), (.05, .62), (.62, .60), (.66, .55), (.67, 0), (.66, -.55), (.62, -.60), (.05, -.62), (0, -.62)], "WF_hay", W1, n, axis="x"); at = []      # hay bales in the hollow
    for i in range(34):
        x, y = rg.uniform(150, 250), rg.uniform(-185, -78); 
        if plan.dist(plan.ROADS[MILL]["line"], x, y)[0] < 22: continue
        at.append(M4(x, y, float(plan.z(x, y)) + .60, rg.uniform(-.4, .4)))
    PR.add("WF_bale", m, at, col=1)
def save():
    f = open(PR.E + "WFAR.bin", "wb"); J = dict(area="WORLD", meshes=[], leaf={}, cls={}, glass={}, tile={}, mat={}); FL = np.array([1., -1., 1.]); FM = np.diag([1., -1., 1., 1.]); tot = 0
    def put(name, X, I, n, uv, c, S, slots, Ms, opt):
        nonlocal tot
        X_ = FM @ np.stack(Ms) @ FM; X_[:, :3, 3] *= 100; X_.astype(np.float32).tofile(f"{PR.E}/{name}.inst"); r = dict(name=name, nv=len(X), nt=len(I), off=f.tell(), slots=slots, cscale=1, size=(X.max(0) - X.min(0)).tolist(), inst=len(Ms), opt=opt); [f.write(np.ascontiguousarray(a, dtype=np.int32 if a is I or a is S else np.float32).tobytes()) for a in (X * 100 * FL, I, n * FL, uv * [1, -1] + [0, 1], np.clip(c, 0, 1), S)]; J["meshes"].append(r); tot += len(I) * len(Ms)
    for name, parts, at, opt in RAW:
        for P, N, C, mat in parts: X = P.reshape(-1, 3); I = np.arange(len(X), dtype=np.int32).reshape(-1, 3); put(name, X, I, N.reshape(-1, 3), X[:, :2] * .3, np.concatenate([np.repeat(C, 3, 0), np.ones((len(X), 1))], 1), np.zeros(len(I), np.int32), [["tile", mat]], at, opt)
    PR.write_mb(PR.OUT, put); f.close(); json.dump(J, open(PR.E + "WFAR.json", "w")); print(f"far {time.time() - T0:.0f}s: {len(J['meshes'])} meshes, {sum(m['nt'] for m in J['meshes'])} triangles, {sum(m['inst'] for m in J['meshes'])} instances, {tot / 1e6:.0f} M placed, {os.path.getsize(PR.E + 'WFAR.bin') / 1e6:.0f} MB")
if __name__ == "__main__": woods(); L = houses(); landmarks(); save()
