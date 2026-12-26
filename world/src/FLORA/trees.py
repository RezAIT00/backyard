"""Trees: skeleton (trunk with flare, scaffold limbs, space colonisation in a lumpy crown), pipe-model radii, one continuous tapered tube per branch with a collar, real relief on the lower trunk,
and the places where sprays.py parts sit. tree(name) -> (wood M, {part name: (n,4,4)}, info).  python trees.py [names]"""
import numpy as np, math, sys, time, os
from scipy.spatial import cKDTree
import fl, sprays
from fl import nrm
UP = np.array([0, 0, 1.])
# h height, r crown radius, base first limbs, tr trunk radius at 1.3 m, prof crown shape, limbs number, ang (low, top) limb angle from vertical, natt/di/dk/step colonisation, n sprays wanted, bark
SP = dict(
 maple  =dict(h=13.0, r=4.9, base=2.7, tr=.21, prof="round", limbs=11, ang=(68, 28), n=2600, bark="maple", spray="maple", thr=.40, lump=2.3, kink=.07, dead=80),
 oak    =dict(h=15.0, r=7.2, base=2.9, tr=.37, prof="spread", limbs=11, ang=(78, 32), n=4200, bark="oak", spray="oak", thr=.40, lump=2.2, wob=.75, crook=.10, step=.20, dk=.34, natt=1.0, smooth=1, kink=.20, dead=150),
 linden =dict(h=14.0, r=4.4, base=2.6, tr=.23, prof="oval", limbs=14, ang=(62, 25), n=2700, bark="linden", spray="linden", thr=.36, lump=2.0),
 birch  =dict(h=12.5, r=2.9, base=2.4, tr=.12, prof="oval", limbs=15, ang=(48, 25), n=1500, bark="birch", spray="birch", thr=.42, lump=1.5, trop=-.10, leader=.93),
 alder  =dict(h=11.5, r=2.9, base=2.0, tr=.14, prof="oval", limbs=15, ang=(65, 35), n=1500, bark="alder", spray="alder", thr=.38, lump=1.5, leader=.9),
 willow =dict(h=11.5, r=5.6, base=2.3, tr=.36, prof="spread", limbs=9, ang=(58, 25), n=2500, bark="willow", spray="willow", thr=.36, lump=2.2, wob=.4),
 cherry =dict(h=5.4, r=3.3, base=1.45, tr=.115, prof="spread", limbs=7, ang=(62, 35), n=1500, bark="cherry", spray="cherry", thr=.34, lump=1.2, dk=.26, step=.15, wob=.35),
 apple  =dict(h=4.8, r=2.7, base=1.35, tr=.105, prof="spread", limbs=6, ang=(66, 38), n=900, bark="alder", spray="apple", thr=.36, lump=1.1, dk=.26, step=.15, wob=.5, crook=.14),
 young  =dict(h=6.2, r=1.9, base=1.9, tr=.048, prof="oval", limbs=10, ang=(52, 25), n=520, bark="maple", spray="maple", thr=.32, lump=1.1, dk=.28, step=.15, leader=.88),
 hazel  =dict(h=3.9, r=1.9, base=.5, tr=.022, prof="round", limbs=3, ang=(40, 20), n=420, bark="alder", spray="hazel", thr=.30, lump=1.0, dk=.26, step=.14, stems=8),
 hornb  =dict(h=7.5, r=2.8, base=1.1, tr=.075, prof="round", limbs=10, ang=(66, 30), n=1000, bark="platan", spray="hornb", thr=.34, lump=1.4, dk=.3, step=.16),
 spruce =dict(h=15.5, r=2.9, base=.7, tr=.18, conifer=True, n=2600, bark="pine", spray="spruce"),
 pine   =dict(h=16.5, r=3.0, base=6.5, tr=.19, conifer=True, n=1900, bark="pine", spray="pine"),
 plum   =dict(h=5.6, r=2.9, base=1.5, tr=.10, prof="round", limbs=8, ang=(55, 28), n=1100, bark="cherry", spray="plum", thr=.36, lump=1.2, dk=.26, step=.15, wob=.35, kink=.08, dead=30),
 snag   =dict(h=9.5, r=2.8, base=2.6, tr=.17, prof="spread", limbs=7, ang=(65, 35), n=0, bark="oak", spray="oak", thr=.52, lump=2.2, wob=.6, crook=.16),
)
BIRCHV = {}
VAR = {"maple": 4, "oak": 3, "linden": 3, "birch": 4, "alder": 3, "willow": 2, "cherry": 3, "apple": 2, "young": 4, "hazel": 4, "hornb": 3, "spruce": 4, "pine": 3, "snag": 2, "plum": 2}
WAY = (2.85, .5, 3.25, 1.6, .95)      # street trees: nothing lower than 2.85 m beside the trunk, 3.25 m from 1.6 m outwards, at scale 1 (planted at .88 and more: 2.5 and 2.85 m), and a ragged lower edge up to .95 m higher
def lim(w, x, y):
    r = np.hypot(x, y); a = np.arctan2(y, x); g = .5 + .22 * np.sin(2 * a + 1.3) + .17 * np.sin(5 * a + r * 1.1) + .11 * np.sin(9 * a - r * 2.3 + 2.); return w[0] + (w[2] - w[0]) * np.clip((r - w[1]) / (w[3] - w[1]), 0, 1) + w[4] * np.clip(g, 0, 1) * np.clip((r - .7) / .9, 0, 1)
_LOW = {}
def low(sp, j):
    """points of a spray, to know how deep it hangs"""
    if not _LOW:
        import json
        for m in json.load(open(fl.OUT + "/sprays.json"))["meshes"]: _LOW[m["name"]] = m
    m = _LOW[f"S_{sp}_{j:02d}"]; m = m if isinstance(m, np.ndarray) else np.fromfile(fl.OUT + "/sprays.bin", "f4", m["nv"] * 3, offset=m["off"]).reshape(-1, 3) * [.01, -.01, .01]; m = m if len(m) < 500 else m[np.random.default_rng(1).choice(len(m), 400, replace=False)]; _LOW[f"S_{sp}_{j:02d}"] = m; return m
def street(sp, seed, **k): return (sp, dict(dict(maple=dict(h=10.4, r=2.9, tr=.15, base=2.95, limbs=13, ang=(54, 22), crook=.03, n=1900, dead=45, rag=.45, thr=.40, lump=1.9), linden=dict(h=10.6, r=3.0, tr=.15, base=2.95, limbs=15, ang=(54, 22), crook=.03, n=1900, dead=40, rag=.35, thr=.36, lump=1.7), oak=dict(h=11., r=3.3, tr=.18, base=3.05, limbs=12, ang=(60, 26), crook=.05, n=2300, dead=60, rag=.5, thr=.41, lump=2.0, natt=1.3, step=.19, dk=.32), cherry=dict(h=5.9, r=2.1, crook=.06, tr=.085, base=2.75, limbs=8, ang=(46, 24), n=1000, dead=25, rag=.3), young=dict(h=6.6, crook=.03, r=1.35, tr=.05, base=2.8, n=560, limbs=10))[sp], seed=seed, res=.016, way=WAY if sp not in ("cherry", "young") else (2.68, .4, 2.8, 1.0, .5), **k))
BIG = {"locust_a": ("linden", dict(h=8.4, r=3.35, tr=.115, base=2.3, n=880, limbs=10, ang=(48, 22), seed=351, dead=14, rag=.75, thr=.53, lump=1.5, spray="locust")), "spruce_film": ("spruce", dict(h=14.9, r=2.3, tr=.17, n=4200, slim=1, spray="sprucef", seed=907, res=.028)), "plum_tall": ("plum", dict(h=8.8, r=3.1, tr=.135, base=2.65, n=1700, limbs=9, seed=519, dead=40, rag=.4, trim=(.8, 1., 1, 1.9))), "linden_hero": ("linden", dict(h=8.6, r=2.5, tr=.092, base=2.75, n=1250, limbs=13, seed=733, dead=40, rag=.35, thr=.38, lump=1.5, trim=(0., 1., 0, -1.))), "maple_hero": ("maple", dict(h=14.4, r=6.0, tr=.25, base=3.2, n=2900, limbs=12, seed=905, dead=130, rag=.5, thr=.47, lump=2.2, trim=(2.2, .95, -1, 2.6))), "oak_hero": ("oak", dict(h=14.0, r=5.46, tr=.35, base=3.3, n=4600, natt=1.5, step=.19, dk=.31, limbs=11, seed=412, dead=190, rag=.55, thr=.45, lump=2.9)), **{f"st{k}_{v}": street(k, d) for k, v, d in (("maple", "a", 1501), ("linden", "a", 1502), ("oak", "a", 1503), ("cherry", "a", 1504), ("maple", "b", 1511), ("linden", "b", 1512), ("oak", "b", 1513), ("young", "a", 1521), ("young", "b", 1522))}, "oak_big": ("oak", dict(h=18.5, r=10.0, tr=.62, base=3.2, n=6200, limbs=12, ang=(84, 35), seed=77))}
PROF = dict(round=lambda u: np.sqrt(np.clip(1 - (2 * u - .86) ** 2 / 1.3, 0, 1)), spread=lambda u: np.clip(1.25 * np.sqrt(np.clip(1 - u ** 2.2, 0, 1)) * np.clip(.45 + 1.6 * u, 0, 1), 0, 1.), oval=lambda u: np.sin(np.pi * np.clip(.10 + .88 * u, 0, 1)) ** .7)
def noise(p, scale, seed):
    r = np.random.default_rng(seed); G = 24; g = r.random((G, G, G)); q = p / scale + 100.; i = np.floor(q).astype(int); f = q - i; f = f * f * (3 - 2 * f); o = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): o = o + np.where(a, f[:, 0], 1 - f[:, 0]) * np.where(b, f[:, 1], 1 - f[:, 1]) * np.where(c, f[:, 2], 1 - f[:, 2]) * g[(i[:, 0] + a) % G, (i[:, 1] + b) % G, (i[:, 2] + c) % G]
    return o
def catmull(P, step):
    P = np.asarray(P, float); Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]]); o = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1:i + 3]; n = max(1, int(np.linalg.norm(c - b) / step)); u = np.linspace(0, 1, n, endpoint=False)[:, None]; o.append(.5 * ((2 * b) + (-a + c) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (-a + 3 * b - 3 * c + d) * u ** 3))
    return np.vstack([np.vstack(o), P[-1:]])
class Sk:
    def __init__(s): s.P, s.par, s.tag = [], [], []
    def add(s, p, par, tag): s.P.append(np.asarray(p, float)); s.par.append(par); s.tag.append(tag); return len(s.P) - 1
    def chain(s, Q, par, tag):
        o = []
        for q in Q: par = s.add(q, par, tag); o.append(par)
        return o
def envelope(o, r, n):
    pts = np.zeros((0, 3)); prof = PROF[o["prof"]]; sd = o["seed"]
    while len(pts) < n:
        m = 50000; u = r.random(m); a = r.random(m) * 2 * np.pi; q = r.random(m) ** .45; lob = 1 + .16 * np.sin(2 * a + sd) + .12 * np.sin(3 * a + 2.1 * sd + 5 * u) + .07 * np.sin(5 * a + 9 * u); dn = np.stack([np.cos(a), np.sin(a), u * 1.9], 1); big = noise(dn, .62, sd + 40); fin = noise(dn, .27, sd + 41)
        R = o["r"] * prof(u) * lob * (.64 - .5 * o.get("rag", 0) + (.50 + o.get("rag", 0)) * big + .26 * fin); p = np.stack([q * R * np.cos(a), q * R * np.sin(a), o["base"] * .92 + u * (o["h"] - o["base"] * .92)], 1); keep = r.random(m) < (R / o["r"]) ** 2 + .04; p[:, 2] += (big - .5) * u * (.14 + .25 * o.get("rag", 0)) * o["h"] - (q ** 2) * .06 * o["r"] * (1 - u); p[:, :2] += np.array(o["lean"]) * u[:, None] ** 1.4 * o["h"]
        keep &= .65 * noise(p, o["lump"], sd) + .35 * noise(p, o["lump"] * .45, sd + 1) > o["thr"]; pts = np.concatenate([pts, p[keep]])
    return pts[:n]
def colonise(S, A, di, dk, st, r, trop, wob, block):
    kids = np.zeros(400000, int); np.add.at(kids, np.array(S.par)[np.array(S.par) >= 0], 1); kids[block] = 9; near = np.full(len(A), 1e9); ni = np.zeros(len(A), int); start = 0
    for it in range(160):
        new = np.array(S.P[start:]); d, i = cKDTree(new).query(A); b = d < near; near[b] = d[b]; ni[b] = i[b] + start; start = len(S.P); al = (near > dk) & (near < di * (1 if it > 6 else 3))
        if not al.any(): break
        P = np.array(S.P); v = nrm(A[al] - P[ni[al]]); acc = np.zeros_like(P); np.add.at(acc, ni[al], v); act = np.unique(ni[al]); act = act[kids[act] < 3]; par = np.array(S.par)[act]; prev = nrm(P[act] - P[np.maximum(par, 0)]); d = nrm(acc[act]); d = nrm(d + .6 * prev * (kids[act] == 0)[:, None] + .12 * prev + r.normal(0, wob * .6, d.shape) + UP * trop); Q = P[act] + d * st; dd = cKDTree(P).query(Q)[0]; ok = dd > st * .6; kids[act[~ok]] = 9
        if not ok.any(): break
        for a, q in zip(act[ok], Q[ok]): S.add(q, int(a), S.tag[a] if S.tag[a] else 99); kids[a] += 1
    return S
def skeleton(o, r):
    S = Sk(); st = o.get("step", .21); stems = o.get("stems", 1); blk = []; crook = o.get("crook", .07)
    for k in range(stems):
        a0 = 2.4 * k + r.uniform(0, .6); off = (np.array([math.cos(a0), math.sin(a0), 0]) * r.uniform(.06, .22)) if stems > 1 else np.zeros(3); spread = (np.array([math.cos(a0), math.sin(a0), 0]) * r.uniform(.10, .42)) if stems > 1 else np.zeros(3); H = o["h"] * o.get("leader", .72) * (r.uniform(.7, 1.) if stems > 1 else 1)
        zs = np.linspace(0, 1, 9); Q = np.stack([off + spread * z * H * .8 + np.array([o["lean"][0], o["lean"][1], 0]) * z ** 1.4 * H + UP * z * H + np.append(np.cumsum(r.normal(0, crook * H / 9 * .5, (9, 2)), 0)[j] * (z > .12), 0) for j, z in enumerate(zs)]); Q = np.vstack([Q[0] - UP * .45, Q]); tr = S.chain(catmull(Q, st * .8), -1 if k == 0 else 0, 0); blk += [i for i in tr if S.P[i][2] < o["base"] * .85]; TP = np.array([S.P[i] for i in tr])
        nl = o["limbs"]; az = r.uniform(0, 6.28)
        for q in range(nl):
            f = (q + r.uniform(0, .5)) / nl; z0 = o["base"] + (H * .97 - o["base"]) * f ** 1.15; i = tr[int(np.abs(TP[:, 2] - z0).argmin())]; az += 2.39996 + r.normal(0, .35); an = math.radians(o["ang"][0] * (1 - f) + o["ang"][1] * f + r.normal(0, 6)); u = z0 / o["h"]; R = o["r"] * PROF[o["prof"]](np.array((z0 - o["base"]) / (o["h"] - o["base"]) * .8 + .12)) * r.uniform(.42, .66); ln = max(.35, R / max(math.sin(an), .35)); ln = min(ln, (o["h"] - z0) * .85 / max(math.cos(an), .15)); hd = np.array([math.cos(az), math.sin(az), 0]); sd = np.array([-hd[1], hd[0], 0]); wb = o.get("wob", .22); p = [S.P[i]]; an0 = an * .82
            for m in range(1, 6): e = m / 5; aa = an0 + (an - an0) * min(1, e * 2) - math.radians(16) * max(0, e - .5) * 2; p.append(p[-1] + (hd * math.sin(aa) + UP * math.cos(aa)) * ln / 5 + sd * r.normal(0, wb * ln / 9) + UP * r.normal(0, wb * ln / 14))
            S.chain(catmull(p, st)[1:], i, q + 1)
    return S, blk
def conifer(o, r):
    S = Sk(); H, R, base = o["h"], o["r"], o["base"]; pine = o["spray"] == "pine"; slim = o.get("slim"); st = .2; z = np.arange(-.45, H, st); wx = np.cumsum(r.normal(0, .010 if not pine else .022, (len(z), 2)), 0); wx -= wx[2]; tr = S.chain(np.stack([wx[:, 0] + o["lean"][0] * np.maximum(z, 0), wx[:, 1] + o["lean"][1] * np.maximum(z, 0), z], 1), -1, 0); y = base; T = []
    while y < H - (.5 if not pine else .35):
        u = (y - base) / (H - base); nb = r.integers(6, 9) if slim else r.integers(4, 7) if not pine else r.integers(2, 5); a0 = r.random() * 6.28
        for b in range(nb):
            if r.random() < (.22 if pine else .08): continue
            a = a0 + 6.283 * b / nb + r.normal(0, .22); L = (.07 + .098 * (H - y)) * r.uniform(.78, 1.12) * (1 if r.random() > .06 else .55) if slim else R * ((1 - u) ** 1.0 * (1 - .25 * u) + .03) * r.uniform(.66, 1.15) * (1 if r.random() > .1 else .55) if not pine else R * (np.sin(np.pi * min(1, .28 + .72 * u)) ** .8 + .12) * r.uniform(.5, 1.15); i = tr[min(len(tr) - 1, max(0, int((y + r.normal(0, .12) + .45) / st)))]; slope = (.10 - .45 * (1 - u)) if slim else (.34 - .72 * (1 - u)) if not pine else .25 + .5 * u; d = nrm(np.array([math.cos(a), math.sin(a), slope])); q = S.P[i].copy(); s0 = 0; prev = i
            while s0 < L:
                s0 += .16; d = nrm(d + np.array([0, 0, (.045 if s0 > .5 * L else -.015) if not pine else .03]) + r.normal(0, .035, 3)); q = q + d * .16; prev = S.add(q, prev, b + 1); e = s0 / L
                if s0 > (.12 * L if not pine else .45 * L):
                    lat = nrm(np.cross(d, UP))
                    for sd in (1, -1):
                        l2 = min((L - s0) * .55 + .10, .85) if not pine else r.uniform(.05, .55)
                        if l2 < .22: T.append((prev, nrm(d * .75 + lat * sd * r.uniform(.6, 1.1) - UP * .05), e)); continue
                        ee = nrm(d * .75 + lat * sd + r.normal(0, .12, 3) + UP * (-.12 if not pine else .25)); w = q.copy(); pr = prev; s1 = 0
                        while s1 < l2: s1 += .16; ee = nrm(ee + UP * (-.05 if not pine else .06) + r.normal(0, .05, 3)); w = w + ee * .16; pr = S.add(w, pr, b + 1); T.append((pr, nrm(ee + lat * sd * r.uniform(-.5, .8)), e))
            T.append((prev, d, 1.))
        y += r.uniform(.33, .43) if slim else r.uniform(.28, .44) if not pine else r.uniform(.45, .95)
    for k in range(3): T.append((tr[-1 - k], nrm(UP + r.normal(0, .25, 3)), 1.))
    if slim: T += [(i, nrm(d + r.normal(0, .42, 3) * [1, 1, .25]), e) for i, d, e in T for _ in (0, 1)]      # dense dark fans
    return S, T
def radii(P, par, tr, tip, z13):
    n = len(P); kids = np.bincount(par[par >= 0], minlength=n); lo, hi = 1.3, 4.0; base = int(np.abs(P[:, 2] - z13).argmin()) if False else 0
    for _ in range(30):
        e = (lo + hi) / 2; a = np.zeros(n)
        a[kids == 0] = tip ** e
        for i in range(n - 1, 0, -1): a[par[i]] += a[i]
        r = a ** (1 / e)
        if r[base] > tr: lo = e
        else: hi = e
    return r, kids, e
def tube(P, R, k, u0=0., sz=(1.2, 1.2), cap=True):
    """one tapered tube. returns V, T, N, UV. The texture shrinks with the branch, so bark grain fits its thickness"""
    K = len(P); t = nrm(np.gradient(P, axis=0)); a = np.empty((K, 3)); ref = np.array([1., 0, 0]) if abs(t[0, 2]) > .8 else UP; a[0] = nrm(np.cross(t[0], ref))
    for i in range(1, K): v = a[i - 1] - t[i] * (a[i - 1] @ t[i]); a[i] = v / max(np.linalg.norm(v), 1e-9)
    b = np.cross(t, a); th = np.linspace(0, 2 * np.pi, k + 1); D = a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]; V = P[:, None] + D * R[:, None, None]; g = -np.gradient(R) / np.maximum(np.linalg.norm(np.gradient(P, axis=0), axis=1), 1e-6); N = nrm(D + t[:, None] * np.clip(g, -.8, .8)[:, None, None])
    nu = max(1, round(2 * np.pi * R[0] / sz[0])); ds = np.concatenate([[0], np.linalg.norm(np.diff(P, axis=0), axis=1)]); vv = np.cumsum(ds * nu / (2 * np.pi * np.maximum(R, .012)) * sz[0] / sz[1]) + u0; U = np.stack([np.broadcast_to(th / (2 * np.pi) * nu + u0, (K, k + 1)), np.broadcast_to(vv[:, None], (K, k + 1))], -1)
    i = np.arange(K * (k + 1)).reshape(K, k + 1); q = np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4); T = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]])
    return V.reshape(-1, 3), T, N.reshape(-1, 3), U.reshape(-1, 2), (K, k + 1), a, b, t
BARK = dict(maple=("tree_bark_03", 1.0, .014), oak=("bark_willow_02", 1.15, .022), linden=("bark_brown_02", 1.2, .012), birch=("birch", 1.2, .004), alder=("trident_maple_bark", 1.1, .006), willow=("bark_willow", 1.3, .024), cherry=("sakura_bark", 1.0, .005), pine=("pine_bark", 1.1, .016), platan=("bark_platanus", 1.3, .004))
_H = {}
def height(b):
    """displacement map of a bark, 0-centred, tiling"""
    if b not in _H:
        from PIL import Image; import glob; Image.MAX_IMAGE_PIXELS = None; f = glob.glob(f"{fl.ROOT}/assets/ph/{b}/*isp*_2k.png"); h = None
        if f: h = np.asarray(Image.open(f[0]).convert("F") if Image.open(f[0]).mode not in ("I;16", "I") else Image.open(f[0]), "f4"); h = h[..., 0] if h.ndim == 3 else h; h = (h - h.mean()) / (np.percentile(h, 98) - np.percentile(h, 2) + 1e-6); h = h[: h.shape[0] // 2 * 2, : h.shape[1] // 2 * 2]; h = (h[::2, ::2] + h[1::2, ::2] + h[::2, 1::2] + h[1::2, 1::2]) / 4
        _H[b] = h
    return _H[b]
def sample(h, u, v):
    if h is None: return np.zeros(np.shape(u))
    H, W = h.shape; x = (u % 1) * W - .5; y = ((1 - v) % 1) * H - .5; i, j = np.floor(x).astype(int), np.floor(y).astype(int); a, b = x - i, y - j; return (h[j % H, i % W] * (1 - a) + h[j % H, (i + 1) % W] * a) * (1 - b) + (h[(j + 1) % H, i % W] * (1 - a) + h[(j + 1) % H, (i + 1) % W] * a) * b
def wood(m, P, par, r, kids, o, rg, res=.012):
    """all branches as tubes. vertex colour: rgb tint, a = 1 thick bark .. 0 smooth twig"""
    n = len(P); ch = [[] for _ in range(n)]
    for i in range(1, n): ch[par[i]].append(i)
    bk, sz, amp = BARK[o["bark"]]; slot = ("tile", "bark_" + o["bark"]); starts = [(0, -1)]; tw = np.array(sprays.S[o["spray"]]["wood"]) if o["spray"] in sprays.S else np.array((.10, .07, .05)); nb = 0
    while starts:
        s, p = starts.pop(); c = [s]
        while ch[c[-1]]: k = max(ch[c[-1]], key=lambda j: r[j]); starts += [(j, c[-1]) for j in ch[c[-1]] if j != k]; c.append(k)
        c = np.array(c); Q = P[c]; R = r[c].copy(); nb += 1; u0 = float(rg.random())
        if p >= 0:
            e = nrm(Q[0] - P[p]); Q = np.vstack([P[p], Q]); R = np.concatenate([[R[0]], R]); R = np.minimum(R, r[p] * .92)
        if len(Q) < 2: continue
        if R[0] > .010 and len(Q) > 2: Q2 = catmull(Q, max(.05, min(.2, R[0] * 1.5)) * (1 if res < .02 else 1.8)); s0 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); s2 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q2, axis=0), axis=1))]); R = np.interp(s2 / s2[-1], s0 / s0[-1], R); Q = Q2
        if p >= 0:
            s2 = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); R = R * (1 + .55 * np.exp(-np.maximum(s2 - r[p] * .9, 0) / (1.3 * R[0] + .004))); R = np.minimum(R, np.where(s2 < r[p] * 1.1, r[p] * .95, 9)); R[-1] *= .55
        k = (20 if R.max() > .10 else 14 if R.max() > .05 else 9 if R.max() > .022 else 6 if R.max() > .009 else 4) if res < .02 else (14 if R.max() > .10 else 9 if R.max() > .05 else 6 if R.max() > .022 else 4 if R.max() > .009 else 3)
        if p < 0 and R[0] > .06:      # the trunk: flare, roots, relief
            L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(Q, axis=0), axis=1))]); top = min(L[-1] * .8, 5.2 if R[0] < .3 else 6.); nz = int(top / res); s2 = np.linspace(0, top, nz); Q3 = np.stack([np.interp(s2, L, Q[:, j]) for j in range(3)], 1); R3 = np.interp(s2, L, R); w = 9; Q3 = np.stack([np.convolve(np.pad(Q3[:, j], w, "edge"), np.ones(2 * w + 1) / (2 * w + 1), "valid") for j in range(3)], 1); Q3[0] = Q[0]; kk = int(np.clip(2 * np.pi * R[0] * 1.15 / res, 40, 420)); V, T, N, U, g, a, b, t = tube(Q3, R3, kk, u0, (sz, sz)); V = V.reshape(*g, 3); U = U.reshape(*g, 2); th = np.linspace(0, 2 * np.pi, kk + 1); D = a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]
            zz = np.maximum(Q3[:, 2] - 0., -.4); nr = rg.integers(5, 8); ra = np.sort(rg.uniform(0, 2 * np.pi, nr)) + 0.; ra = np.arange(nr) * 2 * np.pi / nr + rg.normal(0, .28, nr); rs = rg.uniform(.55, 1.25, nr); wd = rg.uniform(.30, .46, nr); dl = (th[:, None] - ra[None] + np.pi) % (2 * np.pi) - np.pi; lob = (rs * np.exp(-(dl / wd) ** 2)).max(1); f1 = .20 * np.exp(-np.maximum(zz, -.1) / (R[0] * 2.2)); f2 = 1.0 * np.exp(-np.maximum(zz, -.12) / (R[0] * .95)); flute = .035 * np.sin(3 * th + u0 * 9)[None] + .025 * np.sin(5 * th + u0 * 5)[None]
            hh = sample(height(bk), U[..., 0], U[..., 1]) * amp * np.clip(R3 / .24, .25, 1.25)[:, None] * (1 - np.clip((s2 - top + .5) / .5, 0, 1))[:, None]; off = R3[:, None] * (f1[:, None] + f2[:, None] * lob[None] * .80 + flute * np.exp(-np.maximum(zz, 0) / 2.5)[:, None]) + hh; V = V + D * off[..., None]
            dv = np.gradient(V, axis=0); du = np.empty_like(V); du[:, 1:-1] = V[:, 2:] - V[:, :-2]; du[:, 0] = du[:, -1] = V[:, 1] - V[:, -2]; N = nrm(np.cross(du, dv)); C = np.ones((*g, 3)) * np.clip(.82 + .18 * np.clip(zz / .5, 0, 1), 0, 1)[:, None, None]; green = np.exp(-np.maximum(zz, 0) / .55)[:, None] * (.35 + .65 * np.clip(np.cos(th - 1.6), 0, 1))[None] * np.clip(noise(V.reshape(-1, 3), .16, 5).reshape(g) * 2.4 - .6, 0, 1); C = C * (1 - green[..., None] * .75) + green[..., None] * .75 * np.array([.62, .85, .34]); m.add(V.reshape(-1, 3), T, C.reshape(-1, 3), slot, U.reshape(-1, 2), N.reshape(-1, 3), 1.)
            for q in range(nr if R[0] > .13 else 0):      # roots that run out over the ground and dive under it
                w_ = a[0] * math.cos(ra[q]) + b[0] * math.sin(ra[q]); w_ = nrm(w_ * [1, 1, 0]); sd_ = np.cross(UP, w_); K_ = 12; e = np.linspace(0, 1, K_); far = R[0] * (1.6 + 2.0 * rs[q] * rg.uniform(.4, 1.2)); dist_ = R[0] * .55 + e * far; wv = np.cumsum(rg.normal(0, .035, K_)) * e; rr_ = R[0] * (.40 * rs[q] * (1 - e) ** .7 + .07)
                pz = R[0] * .16 * (1 - e) ** 3 - rr_ * (.62 + .5 * e) - .03 * e + np.sin(e * 9 + q) * .012; Qr = Q[0] * [1, 1, 0] + w_ * dist_[:, None] + sd_ * wv[:, None] + UP * pz[:, None]; Qr = catmull(Qr, .05); rr_ = np.interp(np.linspace(0, 1, len(Qr)), e, rr_); Vr, Tr, Nr, Ur, gr, *_ = tube(Qr, rr_, 14, u0 + q * .3, (sz, sz)); h_ = sample(height(bk), Ur[:, 0], Ur[:, 1]) * amp * .55; m.add(Vr + Nr * h_[:, None], Tr, np.full((len(Vr), 3), .84) * (1, .98, .92), slot, Ur, Nr, 1.)
            j = max(1, np.searchsorted(L, top) - 1); vl = U[-1, 0, 1]; s4 = np.concatenate([[top - .03], L[L > top]]); Q = np.stack([np.interp(s4, L, Q[:, q]) for q in range(3)], 1); R = np.interp(s4, L, R); V, T, N, U, g, *_ = tube(Q, R, max(k, 24), u0, (sz, sz)); U = U + [0, vl]
        else: V, T, N, U, g, *_ = tube(Q, R, k, u0, (sz, sz))
        rr = np.repeat(R, g[1]); bn = np.clip((rr - .012) / .035, 0, 1); C = (np.ones((len(V), 3)) * bn[:, None] + (1 - bn[:, None]) * tw / .2) * np.exp(rg.normal(0, .06)); m.add(V, T, C, slot, U, N, bn)
    if o.get("dead"):      # dead twigs inside the crown, where the light no longer reaches
        cen = np.array([0, 0, o["base"] + .4 * (o["h"] - o["base"])]); dep = np.linalg.norm((P - cen) / [o["r"], o["r"], o["h"] - cen[2]], axis=1); c = np.nonzero((dep < .62) & (r < .05) & (r > .006) & (P[:, 2] > o["base"] * .9))[0]
        for i in rg.choice(c, min(o["dead"], len(c)), replace=False) if len(c) else ():
            d = nrm(rg.normal(size=3) * [1, 1, .6] - UP * .15); L = rg.uniform(.22, .85); w = tw * .5 + np.array([.15, .14, .125]) * .5
            for f, (o0, l) in enumerate(((0, L), (rg.uniform(.3, .6), L * .45), (rg.uniform(.5, .8), L * .3))):
                q0 = P[i] if not f else Q0[int(o0 * 6)]; dd = d if not f else nrm(d + rg.normal(0, .8, 3)); k_ = nrm(dd + np.cumsum(rg.normal(0, .16, (7, 3)), 0)); Q_ = q0 + np.vstack([np.zeros(3), np.cumsum(k_[1:] * l / 6, 0)])
                if not f: Q0 = Q_
                V, T, N, U, g, *_ = tube(Q_, np.linspace(.0062, .0016, 7) * (1 if not f else .55), 4, 0., (sz, sz)); m.add(V, T, np.broadcast_to(w / .2, (len(V), 3)), slot, U, N, 0.)
    return nb
def join(m):
    """the detailed lower trunk and the plain tube above it are two pieces and do not meet (the smoothing of the trunk's line shortens it): an open ring of about 1 cm at 4.7 m. Here the top of the trunk runs 3 cm into the tube: same surface, bark picture goes on, same tint.
    returns (open gap before mm, step before mm, step after mm, jump of the bark before, tint before)"""
    g = lambda q: int(q[1][0][2] - q[1][0][0]) - 1; V, T, N, U, C, S = m.p[0]; n = g(m.p[0]); V = V.reshape(-1, n, 3).astype(float); c = V[:, :-1].mean(1)
    j = next((i for i, q in enumerate(m.p[1:], 1) if g(q) == 25 and np.linalg.norm(q[0][:24].mean(0) - c[-1]) < .08), None)
    if j is None or n < 30: return None
    Vt, Tt, Nt, Ut, Ct, St = m.p[j]; W = Vt.reshape(-1, 25, 3).astype(float); c0, c1 = W[0, :24].mean(0), W[1, :24].mean(0); ax = (c1 - c0) / np.linalg.norm(c1 - c0); ln = np.linalg.norm(c1 - c0); a = W[0, 0] - c0; r0 = np.linalg.norm(a); a /= r0; b = W[0, 6] - c0; b /= np.linalg.norm(b)
    def on(P):      # the point of the tube's surface at the same height and angle
        h = (P - c0) @ ax; q = P - c0 - h[..., None] * ax; th = (np.arctan2(q @ b, q @ a) / (2 * np.pi) * 24) % 24; i = th.astype(int) % 24; f = (th - np.floor(th))[..., None]; t = np.clip(h / ln, 0, 1)[..., None]
        s = (W[0, i] * (1 - f) + W[0, i + 1] * f) * (1 - t) + (W[1, i] * (1 - f) + W[1, i + 1] * f) * t + ax * np.minimum(h, 0)[..., None]; x = c0 + h[..., None] * ax; d = s - x; return h, s, d / np.linalg.norm(d, axis=-1, keepdims=True)
    gap = lambda P: float(np.abs(((P[-1] - on(P[-1])[1]) * on(P[-1])[2]).sum(-1)).max() * 1000)
    before, open_ = gap(V), float(-on(V[-1])[0].mean() * 1000); h = on(V)[0]; V = V + ax * (np.clip((h + .50) / .47, 0, 1) * (.030 - h[-1].mean()))[..., None]; h, s, d = on(V); w = np.clip((h + .50) / .47, 0, 1); w = (w * w * (3 - 2 * w))[..., None]; V = V * (1 - w) + (s + d * (.0004 - .0016 * np.clip(h / .03, 0, 1))[..., None]) * w
    U = U.copy(); Ut, Ct = Ut.copy(), Ct.copy(); hh = h.mean(1); v0 = np.interp(0, hh, U.reshape(-1, n, 2)[:, 0, 1]); jump = float(Ut[0, 1] - v0); Ut[:, 1] -= jump; k = (C.reshape(-1, n, 4)[-1, :, :3].mean(0) / Ct[:24, :3].mean(0)); Ct[:, :3] *= k
    nu = [float(np.ptp(x)) for x in (U.reshape(-1, n, 2)[0, :, 0], Ut[:25, 0])]; m.p[0] = (V.reshape(-1, 3).astype("f4"), T, N, U, C, S); m.p[j] = (Vt, Tt, Nt, Ut, Ct, St); return round(open_, 1), round(before, 1), round(gap(V), 1), round(jump % 1, 2), round(float(1 / k[1]), 2), nu
def tree(name, v=0, over=None, res=None):
    res = res or (over or {}).get("res") or (.012 if over else .028)      # hero trees keep their bark relief, the others are never seen closer than some metres
    t0 = time.time(); o = dict(SP[name], **(over or {})); sd = o.get("seed", 100 * sorted(SP).index(name) + 11 * v + 3); rg = np.random.default_rng(sd); o["seed"] = sd; f = 1 if over else rg.uniform(.88, 1.12); g = 1 if over else rg.uniform(.88, 1.14); o["h"] *= f; o["r"] *= g; o["tr"] *= (f * g) ** .7; o["lean"] = rg.normal(0, .035 if "conifer" not in o else .008, 2); con = o.get("conifer")
    if con: S, T = conifer(o, rg)
    else:
        S, blk = skeleton(o, rg); st = o.get("step", .21); vol = o["r"] ** 2 * o["h"]; A = envelope(o, rg, int(np.clip(26 * vol, 2500, 26000) * (1.0 if o["n"] else .35) * o.get("natt", 1.))); A = A[A[:, 2] > lim(o["way"], A[:, 0], A[:, 1]) + .3] if o.get("way") else A; colonise(S, A, 2.4, o.get("dk", .40), st, rg, o.get("trop", .05), o.get("wob", .22), blk)
    P, par, tag = np.array(S.P), np.array(S.par), np.array(S.tag); n = len(P)
    for _ in range(o.get("smooth", 2) if not con else 0):
        kd = np.zeros((n, 3)); c = np.zeros(n); q = par[1:]; np.add.at(kd, q, P[1:]); np.add.at(c, q, 1); mk = (c > 0) & (par >= 0) & (tag != 0); P2 = P.copy(); P2[mk] = P[mk] * .5 + .25 * P[par[mk]] + .25 * kd[mk] / c[mk][:, None]; P = P2
    if o.get("kink") and not con:      # bends of half a metre, a branch never runs like a wire
        mk = tag > 0; K = o["kink"]; P[mk] += np.stack([noise(P[mk], .55, sd + 60 + q) - .5 for q in range(3)], 1) * K * 1.3 + np.stack([noise(P[mk], .24, sd + 70 + q) - .5 for q in range(3)], 1) * K * .45
    if o.get("way"):      # the pruning saw: a branch below the limit goes away unless it carries something above it
        up = (tag == 0) | (P[:, 2] > lim(o["way"], P[:, 0], P[:, 1]) + .05); keep = up.copy()
        for i in range(len(P) - 1, 0, -1): keep[par[i]] |= keep[i]
        new = np.cumsum(keep) - 1; P, tag = P[keep], tag[keep]; par = par[keep]; par[1:] = new[par[1:]]; n = len(P)
    r, kids, ex = radii(P, par, o["tr"] * 1.1, .0042 if not con else .0036, 1.3); r = np.maximum(r, .0036)
    if con: z = P[:, 2]; t0_ = tag == 0; r[t0_] = np.maximum(o["tr"] * 1.1 * (1 - np.clip(z[t0_] / o["h"], 0, 1)) ** .8, .006); rr = np.minimum(r, .034); r = np.where(t0_, r, rr)
    m = fl.M(); nb = wood(m, P, par, r, kids, o, rg, res); d = nrm(P - P[np.maximum(par, 0)]); info = dict(h=round(float(P[:, 2].max()), 2), r=round(float(np.percentile(np.hypot(P[:, 0], P[:, 1]), 98)), 2), nodes=n, branches=nb, exp=round(ex, 2), wood=m.nt)
    pl = {}
    if o["n"]:
        cen = np.array([0, 0, o["base"] + .35 * (o["h"] - o["base"])])
        if con: i = np.array([t[0] for t in T]); D = np.array([t[1] for t in T]); w = np.array([.35 + t[2] for t in T])
        else:
            thin = np.nonzero((r < .013) & (tag != 0) | (kids == 0))[0]; out = nrm((P[thin] - cen) * [1, 1, .7]); D0 = nrm(d[thin] + out * .15); term = kids[thin] == 0; side = nrm(np.cross(D0, rg.normal(size=D0.shape))); D1 = nrm(D0 * .5 + side * .8 + UP * .2 + out * .25); D2 = nrm(D0 * .5 - side * .8 + UP * .2 + out * .25); sh = np.clip(np.sqrt(((P[thin] - cen) / [o["r"], o["r"], (o["h"] - cen[2])]) ** 2 @ np.ones(3)), 0, 1.2)
            i = np.concatenate([thin[term], thin, thin]); D = np.concatenate([D0[term], D1, D2]); w = np.concatenate([np.full(term.sum(), 9.), .08 + sh ** 1.5, (.08 + sh ** 1.5) * .7])
            if name == "willow": D[:, 2] = np.minimum(D[:, 2], 0) - rg.uniform(.6, 2.6, len(D)); D = nrm(D)
            if name == "birch": D[:, 2] -= rg.uniform(0, 1.1, len(D)); D = nrm(D)
        if o.get("way"): ok = P[i][:, 2] > lim(o["way"], P[i][:, 0], P[i][:, 1]) + .12; i, D, w = i[ok], D[ok], w[ok]
        k = min(o["n"], len(i)); q = np.argsort(-(np.log(rg.random(len(i))) / w))[-0:] if k >= len(i) else np.argsort(np.log(rg.random(len(i))) / w)[-k:]; i, D = i[q], D[q]; ix, Rm = sprays.pick(o["spray"], D, rg); Rm = Rm * np.clip(.60 + .05 * (o["h"] - P[i, 2]), .60, 1.1)[:, None, None] if o.get("slim") else Rm; X = np.tile(np.eye(4), (len(i), 1, 1)); X[:, :3, :3] = Rm; X[:, :3, 3] = P[i] - D * .01
        if o.get("way"):      # and every spray whose lowest leaf hangs below it
            ok = np.ones(len(i), bool)
            for a in np.unique(ix): j = np.nonzero(ix == a)[0]; p = np.einsum("nij,vj->nvi", X[j, :3, :3], low(o["spray"], a)) + X[j, None, :3, 3]; ok[j] = (p[..., 2] > lim(o["way"], p[..., 0], p[..., 1])).all(1)
            info["cut"] = int((~ok).sum()); i, ix, X = i[ok], ix[ok], X[ok]
        if o.get("trim"):      # a garden tree beside a pavement: only the sprays on that side that hang lower than 2.45 m go away, the rest of the tree stays as it was
            tz, ts, side, d0 = o["trim"]; u = np.array([math.cos(-tz) * 0 - math.sin(-tz) * side, math.sin(-tz) * 0 + math.cos(-tz) * side]); ok = np.ones(len(i), bool)
            for a in np.unique(ix): j = np.nonzero(ix == a)[0]; p = np.einsum("nij,vj->nvi", X[j, :3, :3], low(o["spray"], a)) + X[j, None, :3, 3]; ok[j] = ~((p[..., 2] * ts < 2.52) & (p[..., :2] @ u * ts > d0)).any(1)
            info["cut"] = int((~ok).sum()); i, ix, X = i[ok], ix[ok], X[ok]
        for a in np.unique(ix): pl[f"S_{o['spray']}_{a:02d}"] = X[ix == a]
        info["sprays"] = len(i); info["cand"] = len(q)
    info["t"] = round(time.time() - t0, 1); return m, pl, info
def names(): return [(f"T_{k}_{'abcdef'[v]}", k, v, None) for k, n in VAR.items() for v in range(n)] + [(f"T_{k}", s, 0, ov) for k, (s, ov) in BIG.items()]
if __name__ == "__main__":
    for nm, k, v, ov in names():
        if len(sys.argv) < 2 or any(a in nm for a in sys.argv[1:]): m, pl, inf = tree(k, v, ov); print(nm, inf, flush=True)
