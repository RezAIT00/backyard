"""single stones and rubble walls, numpy only. A part = (V, [F...], UV, Col)"""
import numpy as np
def _cube(n):
    g = np.linspace(-1, 1, n + 1); V, F, UV, k = [], [], [], 0
    for a in range(3):
        for s in (-1, 1):
            u, v = np.meshgrid(g, g, indexing="ij"); p = np.zeros((n + 1, n + 1, 3)); p[..., a] = s; p[..., (a + 1) % 3] = u; p[..., (a + 2) % 3] = v; V.append(p.reshape(-1, 3)); i = (np.arange(n)[:, None] * (n + 1) + np.arange(n)[None]).ravel() + k; q = np.stack([i, i + n + 1, i + n + 2, i + 1], 1); F.append(q if s > 0 else q[:, ::-1]); k += (n + 1) ** 2
    return np.concatenate(V), np.concatenate(F)
_C = {}
def stones(size, M, seed=0, n=5, k=5., rough=.035, tint=.18, base=(1, 1, 1)):
    """many rounded blocks at once. size m,3 full sizes; M m,4,4 placements. k = how square (4 round .. 12 sharp). returns V, F, UV (metres), Col"""
    if n not in _C: _C[n] = _cube(n)
    P, F = _C[n]; r = np.random.default_rng(seed); size, M = np.asarray(size, float), np.asarray(M, float); m = len(size); Q = P / (np.abs(P) ** k).sum(1, keepdims=True) ** (1 / k); w = r.uniform(-1, 1, (m, 3, 3)) * 2.4; ph = r.uniform(0, 6.3, (m, 3)); d = 0
    X = Q[None] * (1 + r.normal(0, .06, (m, 1, 3)))
    for j in range(3): d = d + np.sin(np.einsum("nk,mk->mn", P, w[:, j]) * (1 + j * 1.1) + ph[:, j:j + 1]) / (1 + j * .8)
    sk = r.normal(0, .07, (m, 3, 3)); X = X + np.einsum("mij,mnj->mni", sk, np.broadcast_to(P, (m,) + P.shape)) * .8; X = X * (1 + rough * 2 * d[..., None] / size.mean(1)[:, None, None] * .3); L = X * size[:, None] / 2; W = np.einsum("mij,mnj->mni", M[:, :3, :3], L) + M[:, None, :3, 3]
    ax = np.argmax(np.abs(P), 1); u = np.where(ax == 0, 1, 0); v = np.where(ax == 2, 1, 2); idx = np.arange(len(P)); UV = np.stack([L[:, idx, u], L[:, idx, v]], -1) + r.uniform(0, 5, (m, 1, 2)); c = np.asarray(base) * (1 + tint * r.normal(0, 1, (m, 1))) * (1 + tint * .25 * r.normal(0, 1, (m, 3))); cav = np.clip(1 - .32 * (np.abs(P) ** 6).sum(1) / 3 * 1.0, 0, 1)
    C = np.clip(c[:, None] * (1 - .30 * (np.abs(P).max(1) >= .999) * ((np.abs(P) > .75).sum(1) >= 2))[None, :, None], .05, 1.6); f = (F[None] + (np.arange(m) * len(P))[:, None, None]).reshape(-1, 4); return W.reshape(-1, 3), [f], UV.reshape(-1, 2), np.broadcast_to(C, (m, len(P), 3)).reshape(-1, 3)
def frame(o, X, Y, Z):
    """4x4 from origin and three axes, arrays welcome"""
    o = np.atleast_2d(o); m = len(o); M = np.zeros((m, 4, 4)); M[:, :3, 0] = X; M[:, :3, 1] = Y; M[:, :3, 2] = Z; M[:, :3, 3] = o; M[:, 3, 3] = 1; return M
def add(*ps):
    V, F, U, C, k = [], [], [], [], 0
    for p in ps:
        if p is None: continue
        v, f, u, c = p; V.append(v); U.append(u); C.append(c); F += [q + k for q in f]; k += len(v)
    q = [f for f in F if f.shape[1] == 4]; t = [f for f in F if f.shape[1] == 3]; return np.concatenate(V), [np.concatenate(l) for l in (q, t) if l], np.concatenate(U), np.concatenate(C)
def courses(v0, v1, seed, lo=.12, hi=.23):
    r = np.random.default_rng(seed); v = [v0]
    while v[-1] < v1 - lo * 1.3: v.append(min(v1, v[-1] + r.uniform(lo, hi)))
    v[-1] = v1; return v
def wall(x0, x1, ztop, zbot, hole=None, depth=.38, seed=0, lmin=.16, lmax=.44, v0=-3., gap=.012, skip=0., tint=.18, base=(1, 1, 1), top=None):
    """rubble wall in the plane x-z, stones go through in y. ztop(x), zbot(x) functions; hole(z) -> half width of an arch opening at height z or 0. returns size, centres, tilt"""
    r = np.random.default_rng(seed); S, O, R_ = [], [], []
    for a, b in zip(*(lambda c: (c[:-1], c[1:]))(courses(v0, 0., seed))):
        x = x0 + r.uniform(-.2, 0)
        while x < x1:
            l = r.uniform(lmin, lmax) * (1.25 if b - a > .18 else 1); l = min(l, x1 + .05 - x) if x + l > x1 - .1 else l; cx = x + l / 2; z = ztop(cx) + (a + b) / 2
            if z + (b - a) / 2 > zbot(cx) and r.random() > skip:
                L, C = l, cx; ok = True
                if hole is not None:
                    e = hole(z)
                    if e > 0:
                        if abs(cx) + 0 < e: ok = abs(cx) + l / 2 > e + .07
                        if ok and abs(cx) - l / 2 < e: s = np.sign(cx); o = abs(cx) + l / 2; L = o - e; C = s * (o + e) / 2; ok = L > .06
                if ok: S.append((max(L - gap, .05), depth * r.uniform(.94, 1.08), (b - a) - gap)); O.append((C, r.normal(0, .010), z)); dz = (ztop(C + .1) - ztop(C - .1)) / .2; R_.append((np.arctan(dz) + r.normal(0, .02), r.normal(0, .03)))
            x += l
    return np.array(S), np.array(O), np.array(R_)
def place(S, O, R_, M, seed=0, **k):
    """stones of wall() standing in the frame M (4x4: x along the wall, y through it, z up)"""
    a, b = R_[:, 0], R_[:, 1]; ca, sa, cb, sb = np.cos(a), np.sin(a), np.cos(b), np.sin(b); X = np.stack([ca * cb, sb, sa], 1); Z = np.stack([-sa, 0 * sa, ca], 1); Y = np.cross(Z, X); L = frame(O, X, Y, Z); return stones(S, np.asarray(M)[None] @ L, seed=seed, **k)
