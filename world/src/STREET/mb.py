"""Fast mesh builder. Everything is collected as numpy quads / triangles with explicit normals, metre UVs and a colour (Col), then written to one Blender mesh.
Frames: with m.at(x, y, z, rz): ...  everything inside is in that local frame. Convention for all detail parts: front looks along local -Y, +X right, Z up."""
import numpy as np, math, random, contextlib
A = lambda *a: np.array(a, float)
def rotz(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[:2, :2] = [[c, -s], [s, c]]; return M
def rotx(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[1:3, 1:3] = [[c, -s], [s, c]]; return M
def roty(a): c, s = math.cos(a), math.sin(a); M = np.eye(4); M[0, 0] = c; M[0, 2] = s; M[2, 0] = -s; M[2, 2] = c; return M
def trans(x, y, z): M = np.eye(4); M[:3, 3] = (x, y, z); return M
def scale(x, y=None, z=None): return np.diag([x, x if y is None else y, x if z is None else z, 1.])
def hashn(i, j, k, s=0):
    h = (i.astype(np.int64) * 374761393 + j.astype(np.int64) * 668265263 + k.astype(np.int64) * 2147483647 + s * 1274126177) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffffff) / 0xffffff
def vnoise(p, s=0):
    """value noise 0..1 at points p (N,3)"""
    f = np.floor(p); u = p - f; u = u * u * (3 - 2 * u); i, j, k = f[..., 0], f[..., 1], f[..., 2]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + hashn(i + a, j + b, k + c, s) * np.abs(1 - a - u[..., 0]) * np.abs(1 - b - u[..., 1]) * np.abs(1 - c - u[..., 2])
    return r
def fbm(p, o=3, s=0): return sum(vnoise(p * 2 ** i + 17.3 * i, s + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
# bevelled box: 24 corner points = 8 corners x 3 face axes
_C = np.array([[x, y, z] for z in (-1, 1) for y in (-1, 1) for x in (-1, 1)], float); _I = lambda x, y, z: (x > 0) + 2 * (y > 0) + 4 * (z > 0)
_F, _FN, _E, _EN, _K, _KN = [], [], [], [], [], []
for ax in range(3):
    b, c = (ax + 1) % 3, (ax + 2) % 3
    for s in (-1, 1):
        q = []
        for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1)): p = [0, 0, 0]; p[ax], p[b], p[c] = s, u, v; q.append(_I(*p) * 3 + ax)
        n = np.zeros(3); n[ax] = s; _F.append(q if s > 0 else q[::-1]); _FN.append(n)
    for s in (-1, 1):                                                       # edges running along ax, between faces b and c
        for t in (-1, 1):
            p = [0, 0, 0]; p[b], p[c] = s, t; p[ax] = -1; i = _I(*p); p[ax] = 1; j = _I(*p); nb = np.zeros(3); nb[b] = s; nc = np.zeros(3); nc[c] = t; q = [i * 3 + b, j * 3 + b, j * 3 + c, i * 3 + c]; n = [nb, nb, nc, nc]
            if s * t > 0: q, n = q[::-1], n[::-1]
            _E.append(q); _EN.append(n)
for i, p in enumerate(_C): q = [i * 3, i * 3 + 1, i * 3 + 2]; n = [A(p[0], 0, 0), A(0, p[1], 0), A(0, 0, p[2])]; f = p.prod() > 0; _K.append(q if f else q[::-1]); _KN.append(n if f else n[::-1])
_F, _FN, _E, _EN, _K, _KN = map(np.array, (_F, _FN, _E, _EN, _K, _KN)); _SG = np.repeat(_C, 3, 0); _INS = np.ones((24, 3)); _INS[np.arange(24), np.tile(np.arange(3), 8)] = 0
class MB:
    def __init__(s, seed=0): s.q, s.t, s.keys = [], [], {}; s.M = np.eye(4); s.rng = random.Random(seed); s.np = np.random.default_rng(seed); s.bev = .004
    @contextlib.contextmanager
    def at(s, x=0., y=0., z=0., rz=0., M=None):
        o = s.M; s.M = s.M @ (trans(x, y, z) @ rotz(rz) if M is None else M)
        try: yield s
        finally: s.M = o
    def _k(s, mat): return s.keys.setdefault(mat, len(s.keys))
    def quads(s, P, mat, col=(1, 1, 1), n=None, uv=None, out=None, uvo=None, _t=False):
        """P (N,4,3). col (3,), (N,3) or (N,4,3). n None = flat, or (N,3) / (N,4,3). out = direction the faces must look at. uv None = metre box projection (along = grain direction via uvo)"""
        P = np.asarray(P, float); P = P[None] if P.ndim == 2 else P; K = P.shape[1]; N_ = len(P)
        if N_ == 0: return
        fl = np.cross(P[:, 2] - P[:, 0], P[:, -1] - P[:, 1] if K == 4 else P[:, 1] - P[:, 0]); fl *= 1 if K == 4 else -1; ln = np.linalg.norm(fl, axis=1, keepdims=True); fl = fl / np.maximum(ln, 1e-12)
        if uv is None: uv = s.box(P, fl, uvo)
        uv = np.asarray(uv, float); uv = np.broadcast_to(uv, (N_, K, 2)).copy() if uv.ndim == 2 else uv
        col = np.asarray(col, float); col = np.broadcast_to(col if col.ndim == 3 else (col[:, None] if col.ndim == 2 else col), (N_, K, 3)).copy()
        nn = np.broadcast_to(fl[:, None], (N_, K, 3)) if n is None else np.broadcast_to(np.asarray(n, float) if np.ndim(n) == 3 else np.asarray(n, float).reshape(-1, 1, 3), (N_, K, 3))
        if out is not None: ref = np.broadcast_to(np.asarray(out, float), (N_, 3)); f = (fl * ref).sum(1) < 0
        else: f = (fl * nn.mean(1)).sum(1) < 0 if n is not None else np.zeros(N_, bool)
        if f.any():
            P, uv, col, nn = P.copy(), uv.copy(), col.copy(), nn.copy(); P[f] = P[f][:, ::-1]; uv[f] = uv[f][:, ::-1]; col[f] = col[f][:, ::-1]; nn[f] = nn[f][:, ::-1] * (-1 if n is None else 1)
        R = s.M[:3, :3]; P = P @ R.T + s.M[:3, 3]; nn = nn @ R.T
        if abs(np.linalg.det(R) - 1) > 1e-6: nn = nn / np.linalg.norm(nn, axis=2, keepdims=True)
        if np.linalg.det(R) < 0: P, uv, col, nn = P[:, ::-1], uv[:, ::-1], col[:, ::-1], nn[:, ::-1]
        (s.t if K == 3 else s.q).append((P, nn, uv, col, np.full(N_, s._k(mat), np.int32)))
    @staticmethod
    def box(P, fl, along=None):
        ax = np.abs(fl).argmax(1); u = np.where((ax == 0)[:, None], P[..., 1], P[..., 0]); v = np.where((ax == 2)[:, None], P[..., 1], P[..., 2])
        if along is not None:                                                # texture U runs along this axis
            a = {"x": 0, "y": 1, "z": 2}.get(along, along); o = [i for i in range(3) if i != a]; u = np.where((ax == a)[:, None], P[..., o[0]], P[..., a]); v = np.where((ax != o[1])[:, None], P[..., o[1]], P[..., o[0]])
        return np.stack([u, v], -1)
    def poly(s, pts, mat, col=(1, 1, 1), out=None, n=None, uv=None):
        p = np.asarray(pts, float); uv = None if uv is None else np.asarray(uv, float)
        for i in range(1, len(p) - 1, 2):
            j = [0, i, i + 1, i + 2] if i + 2 < len(p) else [0, i, i + 1]; s.quads(p[j][None], mat, col, n, None if uv is None else uv[j][None], out)
    def boxes(s, B, mat, col=(1, 1, 1), bev=None, along=None, jit=True, skip=""):
        """B (N,6): x0 x1 y0 y1 z0 z1. grain runs along the longest side unless told"""
        B = np.asarray(B, float).reshape(-1, 6); b = s.bev if bev is None else bev; N_ = len(B); c = (B[:, ::2] + B[:, 1::2]) / 2; h = np.abs(B[:, 1::2] - B[:, ::2]) / 2; b = np.minimum(b, h.min(1) * .45)[:, None, None]
        V = c[:, None] + _SG[None] * (h[:, None] - _INS[None] * b); col = np.asarray(col, float); col = np.broadcast_to(col, (N_, 3)); L = h.argmax(1) if along is None else np.full(N_, {"x": 0, "y": 1, "z": 2}[along]); off = s.np.uniform(0, 7, (N_, 2)) if jit else np.zeros((N_, 2))
        def put(F, Nm, K):
            for a in range(3):
                m = L == a
                if not m.any(): continue
                P = V[m][:, F]; n1, f = P.shape[:2]; P = P.reshape(-1, K, 3); nn = np.broadcast_to(Nm[None], (n1,) + Nm.shape).reshape(-1, K, 3); fl = nn.mean(1); fl = fl + 1e-3 * np.eye(3)[(a + 1) % 3]; o = [i for i in range(3) if i != a]; ax = np.abs(fl).argmax(1); u = np.where((ax == a)[:, None], P[..., o[0]], P[..., a]); v = np.where((ax != o[1])[:, None], P[..., o[1]], P[..., o[0]]); uv = np.stack([u, v], -1) + np.repeat(off[m], f, 0)[:, None]
                s.quads(P, mat, np.repeat(col[m], f, 0), nn, uv)
        k = [i for i in range(6) if "WESNBT"[i] not in skip]; put(_F[k], np.repeat(_FN[k][:, None], 4, 1), 4)
        if (b > 1e-5).any(): put(_E, _EN, 4); put(_K, _KN, 3)
    def bricks(s, B, mat, col, faces, bev=.003, size=1.):
        """whole bricks: every box takes its picture from one brick of the scanned wall (faces = brickfaces.json, metres of the tile), long side along long side, never a joint. size = metres of the tile: the exporter turns v round before the material scales it (1 - v), so in Blender the picture sits 1 - size too high, in Unreal it is right"""
        B = np.asarray(B, float).reshape(-1, 6); N_ = len(B); c = (B[:, ::2] + B[:, 1::2]) / 2; h = np.abs(B[:, 1::2] - B[:, ::2]) / 2; b = np.minimum(bev, h.min(1) * .45)[:, None, None]; V = c[:, None] + _SG[None] * (h[:, None] - _INS[None] * b); col = np.broadcast_to(np.asarray(col, float), (N_, 3)); q = np.asarray(faces, float)[s.np.integers(0, len(faces), N_)] + [0, 1 - size, 0, 1 - size]; fc = (q[:, :2] + q[:, 2:]) / 2; fh = (q[:, 2:] - q[:, :2]) / 2; sg = s.np.choice([-1., 1.], (N_, 2)); i = np.arange(N_)
        for F, Nm, K in ((_F, np.repeat(_FN[:, None], 4, 1), 4), (_E, _EN, 4), (_K, _KN, 3)):
            for f, nm in zip(F, Nm):
                a = int(np.abs(nm.mean(0) + 1e-3 * np.array([0, 1, 2.])).argmax()); o = [j for j in range(3) if j != a]; P = V[:, f]; big = np.where(h[:, o[0]] >= h[:, o[1]], o[0], o[1]); small = np.where(big == o[0], o[1], o[0]); d = P - c[:, None]; uv = np.stack([fc[:, None, 0] + sg[:, None, 0] * d[i[:, None], np.arange(K)[None], big[:, None]] * np.minimum(1, fh[:, 0] / h[i, big])[:, None], fc[:, None, 1] + sg[:, None, 1] * d[i[:, None], np.arange(K)[None], small[:, None]] * np.minimum(1, fh[:, 1] / h[i, small])[:, None]], -1); s.quads(P, mat, col, np.broadcast_to(nm[None], P.shape), uv)
    def bx(s, x0, x1, y0, y1, z0, z1, mat, col=(1, 1, 1), bev=None, along=None, skip=""): s.boxes([(x0, x1, y0, y1, z0, z1)], mat, col, bev, along, True, skip)
    def beam(s, p, q, w, h, mat, col=(1, 1, 1), up=(0, 0, 1), bev=None, ext=0.):
        """box from p to q, width w (sideways), height h (towards up), centred on the line"""
        p, q, up = A(*p), A(*q), A(*up); d = q - p; L = np.linalg.norm(d); x = d / L; y = np.cross(up, x); y = y / np.linalg.norm(y) if np.linalg.norm(y) > 1e-6 else A(0, 1, 0); z = np.cross(x, y); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = x, y, z, p
        with s.at(M=M): s.bx(-ext, L + ext, -w / 2, w / 2, -h / 2, h / 2, mat, col, bev, "x")
    def sweep(s, prof, path, mat, col=(1, 1, 1), caps=True, closed=False, up=(0, 0, 1), smooth=False):
        """profile (n,2) = (sideways right of travel, up) swept along a polyline with mitred corners. closed = profile is a ring"""
        prof = np.asarray(prof, float); path = np.asarray(path, float); up = A(*up); d = np.diff(path, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); rg = []; ds = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(path, axis=0), axis=1))])
        for i, p in enumerate(path):
            a, b = d[max(i - 1, 0)], d[min(i, len(d) - 1)]; ra, rb = np.cross(a, up), np.cross(b, up); ra /= np.linalg.norm(ra); rb /= np.linalg.norm(rb); r = ra + rb; r /= np.linalg.norm(r); k = 1 / max(.35, r @ ra); t = a + b; t /= np.linalg.norm(t); u = np.cross(r, t); rg.append(p + prof[:, :1] * r * k + prof[:, 1:] * u)
        rg = np.array(rg); n = len(prof); idx = [(j, (j + 1) % n) for j in range(n if closed else n - 1)]; pl = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(np.concatenate([prof, prof[:1]]), axis=0), axis=1))]); Q, U = [], []
        for i in range(len(path) - 1):
            for j, k in idx: Q.append([rg[i, j], rg[i + 1, j], rg[i + 1, k], rg[i, k]]); U.append([(ds[i], pl[j]), (ds[i + 1], pl[j]), (ds[i + 1], pl[j + 1]), (ds[i], pl[j + 1])])
        nn = None
        if smooth:
            e = np.diff(np.concatenate([prof, prof[:1]]) if closed else prof, axis=0); en = np.stack([-e[:, 1], e[:, 0]], 1); en /= np.linalg.norm(en, axis=1, keepdims=True)
        s.quads(Q, mat, col, nn, U)
        if caps and len(prof) > 2:
            for g, o in ((rg[0], -d[0]), (rg[-1], d[-1])): s.poly(g, mat, col, out=o)
    def lathe(s, prof, mat, col=(1, 1, 1), n=14, x=0., y=0., z=0., cap=True, a0=0., a1=2 * math.pi, axis="z"):
        """profile [(r, z)...] turned round the z axis at x, y"""
        p = np.asarray(prof, float); a = np.linspace(a0, a1, n + 1); c, sn = np.cos(a), np.sin(a); e = np.diff(p, axis=0); en = np.stack([e[:, 1], -e[:, 0]], 1); en /= np.maximum(np.linalg.norm(en, axis=1, keepdims=True), 1e-9); vn = np.zeros_like(p); vn[:-1] += en; vn[1:] += en
        sharp = np.zeros(len(p), bool); sharp[1:-1] = (en[:-1] * en[1:]).sum(1) < .75; vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); Q, NN, U = [], [], []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(e, axis=1))])
        for j in range(len(e)):
            na, nb = (en[j] if sharp[j] else vn[j]), (en[j] if sharp[j + 1] else vn[j + 1]); ra, rb = p[j], p[j + 1]; R = max(ra[0], rb[0], .01)
            f = lambda r, i: np.stack([r[0] * c[i], r[0] * sn[i], np.full(len(i), r[1])], 1); g = lambda q, i: np.stack([q[0] * c[i], q[0] * sn[i], np.full(len(i), q[1])], 1); i = np.arange(n); k = i + 1
            Q.append(np.stack([f(ra, i), f(ra, k), f(rb, k), f(rb, i)], 1)); NN.append(np.stack([g(na, i), g(na, k), g(nb, k), g(nb, i)], 1)); U.append(np.stack([np.stack([a[i] * R, np.full(n, L[j])], 1), np.stack([a[k] * R, np.full(n, L[j])], 1), np.stack([a[k] * R, np.full(n, L[j + 1])], 1), np.stack([a[i] * R, np.full(n, L[j + 1])], 1)], 1))
        M = trans(x, y, z) @ {"z": np.eye(4), "x": roty(math.pi / 2), "y": rotx(-math.pi / 2), "-y": rotx(math.pi / 2), "-x": roty(-math.pi / 2)}[axis]
        with s.at(M=M): s.quads(np.concatenate(Q), mat, col, np.concatenate(NN), np.concatenate(U))
    def cyl(s, x, y, z0, z1, r, mat, col=(1, 1, 1), n=14, r1=None, axis="z"): r1 = r if r1 is None else r1; h = z1 - z0; b = min(.003, r * .3); s.lathe([(0, 0), (r - b, 0), (r, b), (r1, h - b), (r1 - b, h), (0, h)], mat, col, n, x, y, z0, axis=axis)
    def tube(s, pts, r, mat, col=(1, 1, 1), n=7, caps=True):
        P = np.asarray(pts, float); r = np.broadcast_to(np.asarray(r, float), len(P)); d = np.zeros_like(P); d[1:-1] = P[2:] - P[:-2]; d[0], d[-1] = P[1] - P[0], P[-1] - P[-2]; d /= np.linalg.norm(d, axis=1, keepdims=True); u = np.cross(d[0], [0, 0, 1.] if abs(d[0][2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); rg, nr = [], []; a = np.linspace(0, 2 * math.pi, n + 1); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for i in range(len(P)): u = u - d[i] * (u @ d[i]); u /= np.linalg.norm(u); v = np.cross(d[i], u); q = np.cos(a)[:, None] * u + np.sin(a)[:, None] * v; nr.append(q); rg.append(P[i] + q * r[i])
        rg, nr = np.array(rg), np.array(nr); Q = np.stack([rg[:-1, :-1], rg[:-1, 1:], rg[1:, 1:], rg[1:, :-1]], 2).reshape(-1, 4, 3); N_ = np.stack([nr[:-1, :-1], nr[:-1, 1:], nr[1:, 1:], nr[1:, :-1]], 2).reshape(-1, 4, 3); A0 = np.broadcast_to(a * float(r.mean()), (len(P), n + 1)); B0 = np.broadcast_to(L[:, None], (len(P), n + 1)); uu = np.stack([B0, A0], -1); U = np.stack([uu[:-1, :-1], uu[:-1, 1:], uu[1:, 1:], uu[1:, :-1]], 2).reshape(-1, 4, 2); s.quads(Q, mat, col, N_, U)
        if caps: s.poly(rg[0][:-1], mat, col, out=-d[0]); s.poly(rg[-1][:-1], mat, col, out=d[-1])
    def grid(s, F, nu, nv, mat, col=(1, 1, 1), uv=None, smooth=True):
        """F(u (n,), v (n,)) -> (n,3), u, v in 0..1"""
        u, v = np.meshgrid(np.linspace(0, 1, nu + 1), np.linspace(0, 1, nv + 1)); P = F(u.ravel(), v.ravel()).reshape(nv + 1, nu + 1, 3); du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); n = np.cross(du, dv); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); c = lambda X: np.stack([X[:-1, :-1], X[:-1, 1:], X[1:, 1:], X[1:, :-1]], 2).reshape(-1, 4, X.shape[-1])
        L = np.linalg.norm(np.diff(P, axis=1), axis=2).mean(0); K = np.linalg.norm(np.diff(P, axis=0), axis=2).mean(1); U = np.stack(np.meshgrid(np.concatenate([[0], np.cumsum(L)]), np.concatenate([[0], np.cumsum(K)])), -1); s.quads(c(P), mat, col, c(n) if smooth else None, c(U))
    def merge(s, o, M=None):
        """add another builder's content, moved by M"""
        inv = {v: k for k, v in o.keys.items()}; M = s.M if M is None else s.M @ M; R = M[:3, :3]; Rn = R / np.cbrt(abs(np.linalg.det(R)))
        for src, dst in ((o.q, s.q), (o.t, s.t)):
            for P, n, uv, c, k in src: mp = np.array([s._k(inv[i]) if i in inv else 0 for i in range(len(inv))]); dst.append((P @ R.T + M[:3, 3], n @ Rn.T, uv, c, mp[k].astype(np.int32)))
    def cat(s):
        g = lambda L, K: [np.concatenate(x) for x in zip(*L)] if L else [np.zeros((0, K, 3)), np.zeros((0, K, 3)), np.zeros((0, K, 2)), np.zeros((0, K, 3)), np.zeros(0, np.int32)]; return g(s.q, 4), g(s.t, 3)
    def tris(s): return sum(len(x[0]) * 2 for x in s.q) + sum(len(x[0]) for x in s.t)
    def shade(s, fn):
        """fn(P (n,3), N (n,3), key (n,) names) -> (n,3) factor on the colour, run once over all corners"""
        inv = np.array(list(s.keys), object)
        for w in ("q", "t"):
            if not getattr(s, w): continue
            P, n, uv, c, k = (np.concatenate(x) for x in zip(*getattr(s, w))); K = P.shape[1]; f = fn(P.reshape(-1, 3), n.reshape(-1, 3), np.repeat(inv[k], K)); setattr(s, w, [(P, n, uv, np.clip(c * f.reshape(c.shape), 0, 1), k)])
    def pack(s): s.q, s.t = [[tuple(np.concatenate(x).astype(np.float32 if i < 4 else np.int32) for i, x in enumerate(zip(*L)))] if L else [] for L in (s.q, s.t)]; return s
    def split(s, key="glass"):
        """takes the faces of one material out into a builder of their own. Glass must never share a mesh with walls: Unreal then draws the WHOLE mesh without Nanite, from the stand-in with 5 % of the triangles (screws become splinters, round pins get four sides)"""
        g = MB(); i = s.keys.get(key)
        if i is None: return g
        old = list(s.keys); g.keys = {key: 0}; s.keys = {k: j for j, k in enumerate(q for q in old if q != key)}; new = np.array([s.keys.get(k, -1) for k in old])
        for L, G in ((s.q, g.q), (s.t, g.t)):
            for a, r in enumerate(L):
                on = r[4] == i
                if on.any(): G.append(tuple(v[on] for v in r[:4]) + (np.zeros(int(on.sum()), r[4].dtype),))
                L[a] = tuple(v[~on] for v in r[:4]) + (new[r[4][~on]].astype(r[4].dtype),)
            L[:] = [r for r in L if len(r[0])]
        return g
    def mesh(s, name, mats):
        import bpy
        (P, n, uv, c, k), (P3, n3, uv3, c3, k3) = s.cat(); v = np.concatenate([P.reshape(-1, 3), P3.reshape(-1, 3)]).astype(np.float32); nv, n4 = len(v), len(P); me = bpy.data.meshes.new(name); me.vertices.add(nv); me.vertices.foreach_set("co", v.ravel()); me.loops.add(nv); me.loops.foreach_set("vertex_index", np.arange(nv, dtype=np.int32)); nf = n4 + len(P3); me.polygons.add(nf); me.polygons.foreach_set("loop_start", np.concatenate([np.arange(n4) * 4, n4 * 4 + np.arange(len(P3)) * 3]).astype(np.int32))
        me.polygons.foreach_set("material_index", np.concatenate([k, k3]).astype(np.int32)); [me.materials.append(mats[q]) for q in s.keys]; me.update(calc_edges=True); u = me.uv_layers.new(name="UVMap", do_init=False); u.uv.foreach_set("vector", np.concatenate([uv.reshape(-1, 2), uv3.reshape(-1, 2)]).astype(np.float32).ravel())
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); cc = np.concatenate([c.reshape(-1, 3), c3.reshape(-1, 3)]); a.data.foreach_set("color", np.concatenate([cc, np.ones((nv, 1))], 1).astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(nf, bool))
        N_ = np.concatenate([n.reshape(-1, 3), n3.reshape(-1, 3)]); N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-9); me.normals_split_custom_set(N_.astype(np.float32)); me.update(); return me
