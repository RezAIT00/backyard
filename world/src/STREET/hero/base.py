"""shared by the hero files: paths, builders, small geometry helpers. World = (-1 - x, -36 - y): local x to the right when you stand in the street looking at the house, local -y towards the street"""
import sys, os, math, random, json, numpy as np
ROOT = "C:/Backyard"; S = ROOT + "/world/src/STREET"; sys.path[:0] = [ROOT + "/world", S, ROOT + "/world/src/SHOPS", ROOT + "/unreal/tools", S + "/hero"]
import plan; from mb import *; from parts import *; import roofs
OX, OY = -1.0, -36.0; ZG = float(plan.z(OX, OY)); HM = trans(OX, OY, ZG) @ rotz(math.pi)
wld = lambda x, y: (OX - np.asarray(x, float), OY - np.asarray(y, float))
gz = lambda x, y: plan.z(*wld(x, y)) - ZG                                   # ground height in house coordinates
W2, DP_ = 4.4, 7.6; PITCH = .90; EO = .28; ZS = 2.40; ZE = 2.56             # half width, depth, roof slope, eave overhang, soffit height, height of the shingles at the eave edge (y = -EO - .03)
roofz = lambda y: ZE + PITCH * (np.minimum(y, DP_ - y) + EO + .03)
TR = (.71, .705, .67); WALL = (.565, .540, .462); LAPE = .1143
def extr(m, P, mat, col, cols=None, smooth=False, uvs=None, out=None):
    """P (K profile points, J stations, 3): sheet, smooth along the stations, creased (or smooth) across the profile"""
    P = np.asarray(P, float); K, J = P.shape[:2]; dj = np.gradient(P, axis=1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0))]); V = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1))]); C = np.broadcast_to(np.asarray(col, float), (K, J, 3)) if cols is None else cols
    if smooth: n = np.cross(dj, np.gradient(P, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9)
    c4 = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2); U = np.stack(np.meshgrid(L, V), -1) if uvs is None else uvs
    if smooth: N_ = c4(n)
    else:
        e = np.diff(P, axis=0); a = np.cross(dj[:-1], e); b = np.cross(dj[1:], e); a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-9); b /= np.maximum(np.linalg.norm(b, axis=2, keepdims=True), 1e-9); N_ = np.stack([a[:, :-1], a[:, 1:], b[:, 1:], b[:, :-1]], 2)
    Q, N_, C4, U4 = c4(P).reshape(-1, 4, 3), N_.reshape(-1, 4, 3), c4(C).reshape(-1, 4, 3), c4(U).reshape(-1, 4, 2)
    if out is not None and (N_.reshape(-1, 3) @ np.asarray(out, float)).mean() < 0: N_ = -N_
    m.quads(Q, mat, C4, N_, U4)
def pane(m, x0, x1, z0, z1, y, mat="glass", k=.004):
    a, b = m.np.normal(0, k, 2); m.quads([[(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)]], mat, (1, 1, 1), n=[(a, -1, b)], uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]])
LEAFS = [[(0, 0), (.22, .16), (.30, .42), (.20, .75), (0, 1), (-.20, .75), (-.30, .42), (-.22, .16)], [(0, 0), (.30, .10), (.20, .30), (.52, .42), (.24, .58), (.22, .80), (0, 1), (-.22, .80), (-.24, .58), (-.52, .42), (-.20, .30), (-.30, .10)]]
LCOL = np.array([(.23, .13, .055), (.30, .19, .08), (.17, .095, .05), (.36, .25, .11), (.26, .10, .05), (.21, .16, .08)])
LEAFQ = [(np.array(l["uv"]), np.array(l["up"]), l["len"]) for l in json.load(open(S + "/hero/leafs.json"))]
def litter(m, P, size=(.035, .075), cols=None, flat=.35, ground=None, fit=None):
    """dry curled leaves at the points P (n,3): scanned leaves (leafs.py), each a curled sheet of 104 triangles cut along its real outline. ground(x, y) -> z: every leaf is let down until it touches. fit(X) -> X: keeps it inside something"""
    r = m.np
    for p in np.asarray(P, float).reshape(-1, 3):
        s = r.uniform(*size); uv, up, L_ = LEAFQ[int(r.integers(len(LEAFQ)))]; mid = uv.mean(0); q = (uv - mid) / L_ * s; q = np.stack([q @ [up[1], -up[0]] * (1 if r.random() < .5 else -1), q @ up], 1); K = len(q); rg = np.array([1., .72, .38])[:, None, None]; Q = np.concatenate([(rg * q[None]).reshape(-1, 2), [[0, 0]]]); U = np.concatenate([(mid + rg * (uv - mid)[None]).reshape(-1, 2), [mid]])
        c, d = r.uniform(.2, 1.) / s * flat * 1.6, r.uniform(-.3, .9) / s * flat; a, b = r.normal(0, flat * .5, 2); x, y = Q[:, 0], Q[:, 1]; ph = r.uniform(0, 6.3, 3); e = np.hypot(x, y) / s; z = c * x * x + d * y * y + s * .05 * flat * 2 * e * (np.sin(np.arctan2(y, x) * 3 + ph[0]) + .6 * np.sin(np.arctan2(y, x) * 7 + ph[1])) - s * .02 * np.exp(-(x / (.05 * s)) ** 2); X = np.stack([x, y, (z + a * x + b * y) * (1 if r.random() < .8 else -1)], 1); X[:, 2] -= X[:, 2].min() - .001
        t = r.uniform(0, 6.283); R = np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]]); X[:, :2] = X[:, :2] @ R.T; X += p; X[:, 2] -= (X[:, 2] - ground(X[:, 0], X[:, 1])).min() - .0008 if ground is not None else 0.; X = X if fit is None else fit(X)
        i = np.arange(K); j = (i + 1) % K; F = np.concatenate([np.stack([o + i, o + j, o + K + j], 1) for o in (0, K)] + [np.stack([o + i, o + K + j, o + K + i], 1) for o in (0, K)] + [np.stack([2 * K + i, 2 * K + j, 0 * i + 3 * K], 1)]); fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); fn *= np.where(fn[:, 2:] < 0, -1, 1); N_ = np.zeros_like(X); [np.add.at(N_, F[:, k], fn) for k in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-12)
        m.quads(X[F], "leaf_dry", np.clip(np.array([1., .95, .88]) * r.uniform(.55, 1.) * np.array([1, r.uniform(.9, 1.05), r.uniform(.8, 1.05)]), 0, 1), N_[F], U[F])
def _ico():
    g = (1 + 5 ** .5) / 2; V = [np.array(v, float) / math.hypot(1, g) for v in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]; F = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]; mid = {}; G = []
    def h(a, b):
        k = (min(a, b), max(a, b))
        if k not in mid: q = V[a] + V[b]; V.append(q / np.linalg.norm(q)); mid[k] = len(V) - 1
        return mid[k]
    for a, b, c in F: x, y, z = h(a, b), h(b, c), h(c, a); G += [(a, x, z), (b, y, x), (c, z, y), (x, y, z)]
    return np.array(V), np.array(G)
ICO = _ico()
def lumps(m, P, size, mat, col, ground=None):
    """crumbs of dry earth: broken lumps of 80 triangles, no two alike, each let down until it touches. P (n,3), size (n,) = half length"""
    r = m.np; V, F = ICO
    for p, s in zip(np.asarray(P, float).reshape(-1, 3), np.broadcast_to(size, (len(P),))):
        d = r.normal(size=(5, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); k = 1 + r.normal(0, .07, len(V)); X = V * k[:, None]
        for n_, c in zip(d, r.uniform(.52, .86, 5)): t = X @ n_; X = X - n_ * (np.maximum(t - c, 0) * .88)[:, None]          # broken faces
        a = r.uniform(0, 6.283); ca, sa = math.cos(a), math.sin(a); X = X * (s * np.array([1, r.uniform(.62, .95), r.uniform(.45, .75)])) @ np.array([[ca, sa, 0], [-sa, ca, 0], [0, 0, 1]]); X += p; X[:, 2] -= (X[:, 2] - (ground(X[:, 0], X[:, 1]) if ground is not None else p[2])).min() + s * .06
        fn = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N_ = np.zeros_like(X); [np.add.at(N_, F[:, k_], fn) for k_ in range(3)]; N_ /= np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-15); f_ = fn / np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-15); N2 = N_[F] * .45 + f_[:, None] * .55; N2 /= np.linalg.norm(N2, axis=2, keepdims=True); m.quads(X[F], mat, np.clip((np.asarray(col) * r.uniform(.62, 1.1))[None, None] * r.uniform(.80, 1.12, len(V))[F][..., None], 0, 1), N2)
def noise2(u, v, o=3, s=0): u, v = np.broadcast_arrays(np.asarray(u, float), np.asarray(v, float)); return fbm(np.stack([u, v, np.zeros_like(u)], -1).reshape(-1, 3), o, s).reshape(u.shape)
def screw(m, x, y, z, r=.0035, mat="galv", col=(.6, .6, .58)): m.lathe([(0, 0), (r, 0), (r * .7, r * .5), (0, r * .6)], mat, col, 6, x, y, z, axis="-y")
