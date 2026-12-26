"""stones: steps at the falls, boulders half sunk in creek and banks, cobbles on the bed, rocks in the woods, rim of the pond. Everything stands in cground.gz"""
import numpy as np, math, ck, cground as g, plan, b_water
from plan import noise
BIG = []        # x, y, radius of everything that stops a walker
def kit(id, names, moss, desat, tint, key):
    """several single stones of one scan on ONE material -> [(mesh, size xyz)]"""
    out, m0 = [], None
    for i, n in enumerate(names):
        for me in ck.model(f"{key}{i}", id, moss=moss, desat=desat, tint=tint, name="CREEK_" + key, only=n):
            if m0 is None: m0 = me.materials[0]
            else: me.materials[0] = m0
            c = ck.co(me); me.name = f"CREEK_{key}{i}"; out.append((me, c.max(0) - c.min(0)))
    return out
class Put:
    def __init__(s, seed): s.r = np.random.default_rng(seed); s.n = 0
    def __call__(s, k, x, y, size=None, sink=.35, rz=None, tilt=.14, top=None, solid=None, sq=.12, name="rock"):
        """stone k of a kit at x,y with longest side `size`. sink = part of its height in the ground, or top = height its top must reach. False if it would make a trap"""
        me, d = k; r = s.r; f = (size or max(d[:2])) / max(d[0], d[1]); sc = f * (1 + r.uniform(-sq, sq, 3)); rz = r.uniform(0, 6.3) if rz is None else rz; R = max(d[0] * sc[0], d[1] * sc[1]) / 2; a = np.linspace(0, 6.283, 7)[:-1]; h = g.gz(np.r_[x, x + .7 * R * np.cos(a)], np.r_[y, y + .7 * R * np.sin(a)]); H = d[2] * sc[2]; z = .45 * h.min() + .55 * h[0] - sink * H
        if top is not None: z = min(top - H, h.min() + .02)
        hi = z + H - h.min(); solid = (hi > .30 and R > .22) if solid is None else solid
        if solid:
            for bx, by, br in BIG:
                q = math.hypot(x - bx, y - by); rr = R * .85 + br
                if rr * .80 < q < rr + .62: return False
            BIG.append((x, y, R * .85))
        ck.obj(f"CREEK_{name}_{s.n:04d}", me, ck.T(x, y, z, rz, sc, r.normal(0, tilt, 2)), ue_col=1 if solid else 0); s.n += 1; s.last = (R, z + H); return True
def build():
    P = Put(7); r = P.r; L = g.CCS[-1]
    A = kit("rock_moss_set_01", [f"rock_moss_set_01_rock0{i}" for i in range(1, 7)], .45, .15, (.95, .97, .92), "mossa"); B = kit("rock_moss_set_02", [f"rock_moss_set_02_rock{i:02d}" for i in range(7, 14)], .45, .15, (.95, .97, .92), "mossb")
    C = kit("namaqualand_boulder_05", ["namaqualand_boulder_05_LOD0"], .55, .8, (.72, .74, .72), "bould5") + kit("namaqualand_boulder_06", ["namaqualand_boulder_06_LOD0"], .55, .8, (.72, .74, .72), "bould6") + kit("boulder_01", ["boulder_01_LOD0"], .55, .6, (.8, .82, .8), "bould1")
    S = kit("rock_07", ["rock_07_LOD0"], .1, .55, (.86, .87, .86), "cob7") + kit("namaqualand_stones_01", [f"namaqualand_stones_01_{q}_LOD0" for q in "abcde"], .1, .8, (.72, .74, .74), "cobn"); F = kit("rock_09", ["rock_09_LOD0"], .1, .5, (.85, .86, .88), "flat9"); W = C + B; near_bridge = lambda x, y, m=2.4: any(math.hypot(x - b["c"][0], y - b["c"][1]) < b["span"] / 2 + m for b in plan.BRIDGES)
    foam = lambda s, u, R, st: b_water.FOAM.append((float(s), float(u), float(max(R, .12)), float(st)))
    def cr(s, u): x, y, h = g.creek_at(s, u); return float(x), float(y), float(h)
    def free(x, y, m=1.5): d = float(g.dist(plan.PATH, np.array([x]), np.array([y]))[0][0]); return d > m and min([9] + [float(g.dist(p, np.array([x]), np.array([y]))[0][0]) - w for p, w in g._TR]) > .5
    # 1 falls: a sill of stones, water between them
    for f, d in plan.FALLS:
        hw = float(plan.creek_hw(f)); up = float(b_water.surface(np.array([f - .8]))[0]); us = np.arange(-hw - .25, hw + .3, .52) + r.uniform(-.08, .08)
        for u in us:
            e = abs(u) / hw; x, y, h = cr(f + .05 + r.uniform(-.12, .22), u); k = W[r.integers(len(W))]; low = e < .55 and r.random() < .75; t = up - r.uniform(.03, .08) if low else up + r.uniform(.05, .20) + .10 * (e > .8)
            if P(k, x, y, r.uniform(.62, .95), top=t, solid=False if low else None, name="sill") and not low: foam(f, u, P.last[0], .8)
        for q in range(int(4 + d * 14)): s, u = f + r.uniform(.6, 3.2), r.uniform(-1, 1) * hw; x, y, h = cr(s, u); wl = float(b_water.surface(np.array([s]))[0]); P(W[r.integers(len(W))], x, y, r.uniform(.28, .55), top=wl + r.uniform(-.06, .12), name="fallrock") and foam(s, u, P.last[0], .7)
        for sd in (-1, 1): x, y, h = cr(f + r.uniform(-.4, .5), sd * (hw + r.uniform(.45, .8))); free(x, y) and P(A[r.integers(6)], x, y, r.uniform(1.3, 1.9), sink=.42, name="bould")
    # 2 boulders in the water and on the banks, in groups
    s = 6.
    while s < L - 4:
        s += r.exponential(7.5) + 1.2
        if s > L - 4: break
        hw = float(plan.creek_hw(s)); sd = r.choice([-1, 1]); u = sd * hw * r.choice([r.uniform(.25, .7), r.uniform(.85, 1.35)], p=[.45, .55]); x, y, h = cr(s, u)
        if near_bridge(x, y) or not free(x, y): continue
        big = r.random() < .42; k = (A if big else W)[r.integers(len(A if big else W))]; z = r.uniform(1.1, 2.1) if big else r.uniform(.5, 1.05)
        if abs(u) < hw * .75: z = min(z, hw * .95)
        if P(k, x, y, z, sink=r.uniform(.28, .5), name="bould"):
            R, top = P.last; wl = float(b_water.surface(np.array([s]))[0]); abs(u) < hw + .2 and top > wl and foam(s, u, R * .85, .55)
            for q in range(r.integers(2, 6)):          # smaller ones lean against it, mostly downstream
                s2, u2 = s + r.normal(.35, .5) * (1 + R), u + r.normal(0, .5) * (.6 + R); x, y, h = cr(s2, u2); free(x, y, 1.2) and P(W[r.integers(len(W))], x, y, r.uniform(.2, .48), sink=r.uniform(.3, .5), solid=False, name="small") and abs(u2) < hw and foam(s2, u2, P.last[0], .3)
    # 3 cobbles on bed and gravel banks
    n = int(L * 6); s, q = r.uniform(3, L - 3, n), r.normal(0, .62, n); hw = plan.creek_hw(s); u = q * hw; x, y, h = g.creek_at(s, u); dens = noise(x, y, 2.6) + .5 * noise(x, y, .8); fall = sum(np.exp(-((s - f - 1.) / 3.) ** 2) for f, _ in plan.FALLS); ok = (dens + .9 * fall + .18 > r.uniform(-.55, .9, n)) & (np.abs(q) < 1.45); s, u, x, y = s[ok], u[ok], x[ok], y[ok]; H = g.gz(x, y); sz = np.exp(r.normal(np.log(.115), .42, len(x))).clip(.05, .30)
    dp = g.dist(plan.PATH, x, y)[0]; kk = r.integers(0, len(S) + 1, len(x))
    for i in range(len(x)):
        if dp[i] < 1.3: continue
        me, d = (S + F)[kk[i]]; f = sz[i] / max(d[:2]); hh = d[2] * f; ck.obj(f"CREEK_cob_{i:05d}", me, ck.T(x[i], y[i], H[i] - hh * r.uniform(.15, .45), r.uniform(0, 6.3), f, r.normal(0, .25, 2)), ue_col=0)
    print("BY cobbles", len(x), flush=True)
    # 3b beds of round cobbles: six patches of about 45 stones each, laid along the ground
    import stones as st; cm = ck.prop("CREEK_cobble", "mossy_rock", size=.9, tint=(1.15, 1.13, 1.1), moss=.12, desat=.75, rough_mul=.9); PAL = np.array([(1.0, .95, .88), (1.35, 1.2, .98), (.62, .64, .68), (1.7, 1.5, 1.2), (.95, .78, .66), (.5, .47, .44), (1.25, 1.27, 1.3)]); V6 = []
    for j in range(6):
        rr = np.random.default_rng(60 + j); pts, sz = [], []
        for _ in range(900):
            z = float(np.exp(rr.normal(np.log(.10), .45)).clip(.035, .24)); a, d = rr.uniform(0, 6.283), .85 * rr.uniform(0, 1) ** .62; p = np.array([d * math.cos(a), d * math.sin(a)])
            if d + z * .3 < .9 and all(np.hypot(*(p - o)) > (z + w) * .43 for o, w in zip(pts, sz)): pts.append(p); sz.append(z)
            if len(pts) >= 62: break
        pts, sz = np.array(pts), np.array(sz); m = len(sz); S3 = np.stack([sz * rr.uniform(1.0, 1.35, m), sz * rr.uniform(.78, 1.0, m), sz * rr.uniform(.48, .75, m)], 1); az = rr.uniform(0, 6.283, m); X_ = np.stack([np.cos(az), np.sin(az), rr.normal(0, .16, m)], 1); X_ /= np.linalg.norm(X_, axis=1, keepdims=True); Z_ = np.cross(X_, np.stack([-np.sin(az), np.cos(az), 0 * az], 1)); Y_ = np.cross(Z_, X_)
        v, f, u, c = st.stones(S3, st.frame(np.c_[pts, S3[:, 2] * rr.uniform(.0, .22, m)], X_, Y_, Z_), seed=70 + j, n=7, k=2.35, rough=.02, tint=.16, base=PAL[rr.integers(0, len(PAL), m)]); V6.append(ck.mesh(f"CREEK_cobbles{j}", v, f, uv=u, col=c, mats=[cm]))
    n = int(L * 5.2); s, q = r.uniform(3, L - 3, n), r.uniform(-1.25, 1.25, n); hw = plan.creek_hw(s); x, y, h = g.creek_at(s, q * hw); dens = noise(x, y, 3.2) + .5 * noise(x, y, 1.1); fall = sum(np.exp(-((s - f - 1.2) / 2.6) ** 2) for f, _ in plan.FALLS); pool = sum(np.exp(-((s - p) / 5) ** 2) for p in plan.POOLS); ok = dens + .8 * fall - .5 * pool - .25 * np.abs(q) > .02; x, y = x[ok], y[ok]; keep = []
    for i in range(len(x)):
        if all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > .95 for j in keep[-400:] if abs(x[i] - x[j]) < 1) and all((x[i] - x[j]) ** 2 + (y[i] - y[j]) ** 2 > .95 for j in keep[:-400] if abs(x[i] - x[j]) < 1): keep.append(i)
    x, y = x[keep], y[keep]; e = .45; hx1, hx0, hy1, hy0, h0 = g.gz(x + e, y), g.gz(x - e, y), g.gz(x, y + e), g.gz(x, y - e), g.gz(x, y)
    for i in range(len(x)): Zn = ck.Vector((-(hx1[i] - hx0[i]) / 2 / e, -(hy1[i] - hy0[i]) / 2 / e, 1)).normalized(); M = ck.Matrix.Translation((x[i], y[i], (h0[i] * 2 + hx1[i] + hx0[i] + hy1[i] + hy0[i]) / 6)) @ Zn.to_track_quat("Z", "Y").to_matrix().to_4x4() @ ck.Matrix.Rotation(r.uniform(0, 6.283), 4, "Z") @ ck.Matrix.Scale(r.uniform(.8, 1.25), 4); ck.obj(f"CREEK_cbed_{i:04d}", V6[r.integers(6)], M, ue_col=0)
    print("BY cobble beds", len(x), flush=True)
    # 4 rocks in the woods floor, groups on both sides of the path
    s = 34.
    while s < g.PL - 40:
        s += r.uniform(9, 26); o = r.choice([-1, 1]) * r.uniform(1.9, 6.5); x, y, h = map(float, g.path_at(s, o)); u = abs(float(plan.creek_uv(np.array([x]), np.array([y]))[0][0]))
        if u < 3.4 or float(plan.pond_e(np.array([x]), np.array([y]))[0]) < 1.12 or float(plan.creek_band(np.array([x]), np.array([y]))[0]) < 1.2 or near_bridge(x, y) or not free(x, y, 1.6): continue
        if P(A[r.integers(6)], x, y, r.uniform(.9, 2.2), sink=r.uniform(.3, .52), name="wood"):
            for q in range(r.integers(1, 5)): x2, y2 = x + r.normal(0, 1.1), y + r.normal(0, 1.1); free(x2, y2, 1.4) and P(W[r.integers(len(W))], x2, y2, r.uniform(.22, .6), sink=.42, solid=False, name="woods")
    # 5 pond rim
    for a in np.arange(0, 360, 7.):
        if r.random() < .55: continue
        t = math.radians(a + r.uniform(-3, 3)); lo, hi = 0., 60.
        for _ in range(26): m = (lo + hi) / 2; X, Y = plan.POND['c'][0] + m * math.cos(t), plan.POND['c'][1] + m * math.sin(t); lo, hi = (m, hi) if float(plan.pond_e(np.array([X]), np.array([Y]))[0]) < r.uniform(.985, 1.0) else (lo, m)
        X, Y = plan.POND['c'][0] + lo * math.cos(t), plan.POND['c'][1] + lo * math.sin(t)
        if free(X, Y, 1.7) and float(g.dist(plan.OUTLET, np.array([X]), np.array([Y]))[0][0]) > 2: P((A if r.random() < .4 else W)[r.integers(6)], X, Y, r.uniform(.5, 1.5), sink=r.uniform(.4, .55), name="pondrock")
    print("BY rocks", P.n, "solid", len(BIG), "foam", len(b_water.FOAM), flush=True)
