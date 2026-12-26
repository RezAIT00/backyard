"""SHOPS modelling kit. Everything is built in the shop's own frame from TOWN's shells.json: u right, v into the building, w up from the floor (seen from the street), metres.
  S = kit.Shop("CAFE", "cafe"); m = kit.B(); m.box((w,d,h), (u,v,w), mat); S.add(m, "CAFE_counter"); S.put("croissant_a", (u,v,w), rz=30); S.solid((lo),(hi)); S.lamp(...); S.save()"""
import bpy, os, sys, math, json, random, numpy as np
from mathutils import Matrix, Vector, Euler, geometry
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/")
for p in (HERE, ROOT + "/unreal/tools", ROOT + "/world"): p in sys.path or sys.path.insert(0, p)
import uemat, bring
FONTS = ROOT + "/assets/fonts/"; WF = "C:/Windows/Fonts/"; TEX = HERE.replace("\\", "/") + "/tex/"
R = random.Random(7)
def mat4(loc=(0, 0, 0), rot=(0, 0, 0), s=1.):
    if isinstance(rot, (int, float)): rot = (0, 0, rot)
    m = Matrix.Translation(loc) @ Euler([math.radians(a) for a in rot]).to_matrix().to_4x4()
    return m @ (Matrix.Diagonal((*s, 1)) if hasattr(s, "__len__") else Matrix.Scale(s, 4))
def np4(m): return np.array(m, np.float64)
class B:
    """collects geometry with its own normals, metre UVs, vertex colours and materials"""
    def __init__(s): s.P, s.F, s.L, s.N, s.U, s.C, s.M, s.mats, s.n, s.T = [], [], [], [], [], [], [], [], 0, [np.eye(4)]
    # --- transform stack:  with m.at((x,y,z), rz): ...
    def at(s, loc=(0, 0, 0), rot=0, sc=1.):
        class A:
            def __enter__(q): s.T.append(s.T[-1] @ np4(mat4(loc, rot, sc)))
            def __exit__(q, *a): s.T.pop()
        return A()
    def mi(s, m):
        if m not in s.mats: s.mats.append(m)
        return s.mats.index(m)
    def raw(s, P, faces, N, U, mat, col=(1, 1, 1), X=None):
        """P points (n,3); faces list of index tuples; N, U per corner in face order; col one colour or per corner"""
        T = s.T[-1] if X is None else s.T[-1] @ X; P = np.asarray(P, float); P = P @ T[:3, :3].T + T[:3, 3]; k = np.linalg.inv(T[:3, :3]).T; N = np.asarray(N, float) @ k.T; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
        lens = [len(f) for f in faces]; idx = np.fromiter((i for f in faces for i in f), np.int64) + s.n
        if np.linalg.det(T[:3, :3]) < 0:
            o = 0; perm = []
            for l in lens: perm += list(range(o + l - 1, o - 1, -1)); o += l
            idx, N, U = idx[perm], N[perm], np.asarray(U)[perm]; col = np.asarray(col)[perm] if np.ndim(col) == 2 else col
        c = np.asarray(col, float); c = np.tile(c, (len(idx), 1)) if c.ndim == 1 else c
        s.P.append(P); s.F.append(lens); s.L.append(idx); s.N.append(N); s.U.append(np.asarray(U, float)); s.C.append(c); s.M.append(np.full(len(lens), s.mi(mat))); s.n += len(P)
    def box(s, size, loc=(0, 0, 0), mat=None, rot=0, b=.003, col=(1, 1, 1), edge=.86, grain=None, uv=None, seg=1, jit=.04, base=False, taper=None):
        """chamfered box whose edges shade round. loc = middle, or middle of the bottom with base=True. The texture's grain (mat['grain'], u or v) follows the longest side. uv = (u0,v0,u1,v1) maps the front (-v) face to a picture"""
        sx, sy, sz = (max(float(q), 1e-5) for q in size); h = np.array([sx, sy, sz]) / 2; b = min(b, h.min() * .45); P, FI = [], {}
        ax = [(0, 1, 2), (1, 2, 0), (2, 0, 1)]; faces, N, U, C = [], [], [], []; off = np.array([R.uniform(0, 7), R.uniform(0, 7)]); col = np.array(col, float) * (1 - R.random() * jit); g = (mat.get("grain") if mat else None) or "u"; lg = int(np.argmax(size)) if grain is None else "xyz".index(grain)
        for a in range(3):
            for sg in (-1, 1):
                i, j = [k for k in range(3) if k != a]
                for si in (-1, 1):
                    for sj in (-1, 1):
                        p = np.zeros(3); p[a] = sg * h[a]; p[i] = si * (h[i] - b); p[j] = sj * (h[j] - b)
                        if taper and p[2] > 0: p[0] *= taper; p[1] *= taper
                        q = [0, 0, 0]; q[a] = sg; q[i] = si; q[j] = sj; FI[(a, *q)] = len(P); P.append(p)
        P = np.array(P)
        def uvof(a, idx):
            i, j = [k for k in range(3) if k != a]; p = P[idx]
            if lg == a: u, v = p[i], p[j]
            else: u, v = (p[lg], p[i if lg == j else j])
            return (u + off[0], v + off[1]) if g == "u" else (v + off[0], u + off[1])
        def put(f, a, ns, edge_f=False):
            v = P[list(f)]; n = np.cross(v[1] - v[0], v[2] - v[0]); mid = v.mean(0)
            if np.dot(n, mid / h) < 0: f = f[::-1]; ns = ns[::-1]
            faces.append(tuple(f))
            for k, nn in zip(f, ns):
                N.append(nn); C.append(col * (edge if edge_f else 1))
                if uv is not None and a == 1 and nn[1] < -.5: U.append((uv[0] + (P[k][0] / sx + .5) * (uv[2] - uv[0]), uv[1] + (P[k][2] / sz + .5) * (uv[3] - uv[1])))
                elif uv is not None: U.append((uv[0] + .02 * (uv[2] - uv[0]), uv[1] + .02 * (uv[3] - uv[1])))
                else: U.append(uvof(a, k))
        nrm = lambda a, sg: tuple(sg if k == a else 0 for k in range(3))
        for a in range(3):
            i, j = [k for k in range(3) if k != a]
            for sg in (-1, 1):
                def c(si, sj): q = [0, 0, 0]; q[a] = sg; q[i] = si; q[j] = sj; return FI[(a, *q)]
                put([c(-1, -1), c(1, -1), c(1, 1), c(-1, 1)], a, [nrm(a, sg)] * 4)
        for a in range(3):                                                    # edges along axis a
            i, j = [k for k in range(3) if k != a]
            for si in (-1, 1):
                for sj in (-1, 1):
                    def c(f, sa): q = [0, 0, 0]; q[a] = sa; q[i] = si; q[j] = sj; return FI[(f, *q)]
                    put([c(i, -1), c(i, 1), c(j, 1), c(j, -1)], i, [nrm(i, si), nrm(i, si), nrm(j, sj), nrm(j, sj)], True)
        for sx_ in (-1, 1):
            for sy_ in (-1, 1):
                for sz_ in (-1, 1): put([FI[(0, sx_, sy_, sz_)], FI[(1, sx_, sy_, sz_)], FI[(2, sx_, sy_, sz_)]], 0, [nrm(0, sx_), nrm(1, sy_), nrm(2, sz_)], True)
        L = np.array(loc, float); L[2] += h[2] if base else 0
        s.raw(P, faces, N, U, mat, np.array(C), np4(mat4(L, rot)))
    def lathe(s, prof, mat, loc=(0, 0, 0), rot=0, seg=32, col=(1, 1, 1), uvr=None, sharp=35, a0=0, a1=360, cu=None):
        """turns a profile [(radius, height), ...] around z. Kinks above `sharp` degrees stay crisp. uvr=(u0,v0,u1,v1): picture wrapped once around"""
        p = np.array(prof, float); d = np.diff(p, axis=0); ln = np.hypot(d[:, 0], d[:, 1]); keep = ln > 1e-7; p = np.vstack([p[:1], p[1:][keep]]); d = np.diff(p, axis=0); ln = np.hypot(d[:, 0], d[:, 1]); nn = np.stack([d[:, 1], -d[:, 0]], 1) / ln[:, None]; arc = np.concatenate([[0], np.cumsum(ln)]); full = abs(a1 - a0) >= 360; an = np.radians(np.linspace(a0, a1, seg + 1)); ca, sa = np.cos(an), np.sin(an)
        P, faces, N, U = [], [], [], []; rm = max(p[:, 0].max(), 1e-4); cs = math.cos(math.radians(sharp)); o = [R.uniform(0, 5), R.uniform(0, 5)]
        for r, z in p: P += [(r * c, r * s_, z) for c, s_ in zip(ca[:seg if full else seg + 1], sa)]
        W = seg if full else seg + 1; CC = []; cc = np.array(col, float)
        for k in range(len(p) - 1):
            n0 = nn[k - 1] + nn[k] if k > 0 and nn[k - 1] @ nn[k] > cs else nn[k]; n1 = nn[k + 1] + nn[k] if k < len(p) - 2 and nn[k + 1] @ nn[k] > cs else nn[k]
            for i in range(seg):
                j = (i + 1) % W if full else i + 1; q = [(k, i, i, n0), (k, j, i + 1, n0), (k + 1, j, i + 1, n1), (k + 1, i, i, n1)]
                if p[k, 0] < 1e-6: q = [q[0], q[2], q[3]]
                elif p[k + 1, 0] < 1e-6: q = [q[0], q[1], q[2]]
                faces.append(tuple(a * W + b for a, b, _, _ in q))
                for a, _, t, n in q:
                    N.append((n[0] * ca[t], n[0] * sa[t], n[1])); f = t / seg
                    U.append((uvr[0] + f * (uvr[2] - uvr[0]), uvr[1] + (p[a, 1] - p[:, 1].min()) / max(np.ptp(p[:, 1]), 1e-6) * (uvr[3] - uvr[1])) if uvr else (f * 2 * math.pi * rm * abs(a1 - a0) / 360 + o[0], arc[a] + o[1])); CC.append(cc * (cu(p[a, 1]) if cu else 1))
        s.raw(P, faces, N, U, mat, np.array(CC), np4(mat4(loc, rot)))
    def tube(s, path, r, mat, seg=8, col=(1, 1, 1), closed=False, cap=True, loc=(0, 0, 0), rot=0):
        """round bar along points. r = one radius or one per point"""
        p = np.array(path, float); n = len(p); r = np.full(n, r, float) if np.ndim(r) == 0 else np.array(r, float); t = np.gradient(p, axis=0) if not closed else np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); up = np.array([0, 0, 1.]) if abs(t[0, 2]) < .9 else np.array([1., 0, 0]); x = np.cross(t[0], up); x /= np.linalg.norm(x); fr = []
        for k in range(n): x = x - t[k] * (x @ t[k]); x /= max(np.linalg.norm(x), 1e-9); fr.append((x.copy(), np.cross(t[k], x)))
        an = np.linspace(0, 2 * math.pi, seg + 1); P, faces, N, U = [], [], [], []; al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); o = R.uniform(0, 5); rm = r.max()
        for k in range(n): P += [p[k] + r[k] * (math.cos(a) * fr[k][0] + math.sin(a) * fr[k][1]) for a in an[:-1]]
        d = lambda k, i: math.cos(an[i]) * fr[k][0] + math.sin(an[i]) * fr[k][1]
        for k in range(n if closed else n - 1):
            k2 = (k + 1) % n
            for i in range(seg):
                j = (i + 1) % seg; faces.append((k * seg + i, k * seg + j, k2 * seg + j, k2 * seg + i)); N += [d(k, i), d(k, i + 1), d(k2, i + 1), d(k2, i)]; w = al[k2] if k2 else al[-1] + np.linalg.norm(p[0] - p[-1]); q = lambda a, i: (a + o, i / seg * 2 * math.pi * rm); U += [q(al[k], i), q(al[k], i + 1), q(w, i + 1), q(w, i)]
        if cap and not closed:
            for k, sg in ((0, -1), (n - 1, 1)):
                f = [k * seg + i for i in range(seg)]; f = f if sg > 0 else f[::-1]; faces.append(tuple(f)); N += [t[k] * sg] * seg; U += [(r[k] * math.cos(an[i]) + o, r[k] * math.sin(an[i])) for i in range(seg)]
        s.raw(P, faces, N, U, mat, col, np4(mat4(loc, rot)))
    def cyl(s, r, h, loc, mat, rot=0, seg=24, b=.002, col=(1, 1, 1), r2=None, uvr=None):
        """standing cylinder from loc up, with a small edge radius"""
        r2 = r if r2 is None else r2; b = min(b, r * .4, r2 * .4, h * .4); s.lathe([(0, 0), (r - b, 0), (r - b * .3, b * .3), (r, b), (r2, h - b), (r2 - b * .3, h - b * .3), (r2 - b, h), (0, h)], mat, loc, rot, seg, col, sharp=50, uvr=uvr)
    def prism(s, poly, h, mat, loc=(0, 0, 0), rot=0, b=.0015, col=(1, 1, 1), smooth=False, uvpic=None):
        """2D outline (x,y counter clockwise) made h thick upwards in z"""
        q = np.array(poly, float); n = len(q)
        if np.sum(q[:, 0] * np.roll(q[:, 1], -1) - np.roll(q[:, 0], -1) * q[:, 1]) < 0: q = q[::-1]
        e = np.roll(q, -1, 0) - q; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); en = np.stack([e[:, 1], -e[:, 0]], 1); vn = en + np.roll(en, 1, 0); vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-9); k = 1 / np.maximum((vn * en).sum(1), .3); inn = q - vn * (b * k)[:, None]
        rings = [(inn, 0, -1), (q, b, 0), (q, h - b, 0), (inn, h, 1)]; P = [(*a, z) for r_, z, _ in rings for a in r_]; faces, N, U = [], [], []; al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.roll(q, -1, 0) - q, axis=1))]); o = np.array([R.uniform(0, 5), R.uniform(0, 5)])
        for k_ in range(3):
            for i in range(n):
                j = (i + 1) % n; faces.append((k_ * n + i, k_ * n + j, (k_ + 1) * n + j, (k_ + 1) * n + i)); a, b_ = (vn[i], vn[j]) if smooth else (en[i], en[i]); z0, z1 = [(-1, 0), (0, 0), (0, 1)][k_]; lo = (0, 0, z0); N += [lo if z0 else (*a, 0), lo if z0 else (*b_, 0), (0, 0, 1) if z1 else (*b_, 0), (0, 0, 1) if z1 else (*a, 0)]; zz = [r_[1] for r_ in rings]; U += [(al[i] + o[0], zz[k_] + o[1]), (al[i + 1] + o[0], zz[k_] + o[1]), (al[i + 1] + o[0], zz[k_ + 1] + o[1]), (al[i] + o[0], zz[k_ + 1] + o[1])]
        tr = geometry.tessellate_polygon([[Vector((*a, 0)) for a in inn]]); lo, hi = q.min(0), q.max(0)
        for t in tr:
            a, b_, c = (inn[i] for i in t); t = t if (b_[0] - a[0]) * (c[1] - a[1]) - (b_[1] - a[1]) * (c[0] - a[0]) > 0 else t[::-1]; faces.append(tuple(3 * n + i for i in t)); N += [(0, 0, 1)] * 3; U += [tuple(uvpic[:2] + (inn[i] - lo) / (hi - lo) * (np.array(uvpic[2:]) - uvpic[:2])) if uvpic is not None else tuple(inn[i] + o) for i in t]; faces.append(tuple(i for i in t[::-1])); N += [(0, 0, -1)] * 3; U += [tuple(inn[i] + o) if uvpic is None else tuple(uvpic[:2]) for i in t[::-1]]
        s.raw(P, faces, N, U, mat, col, np4(mat4(loc, rot)))
    def sweep(s, prof, path, mat, col=(1, 1, 1), closed=False, sharp=30):
        """moulding: profile [(out, up), ...] drawn along a floor plan path [(x,y),...] at height 0 (use at()). `out` points to the right of travel"""
        p = np.array(path, float); n = len(p); seg = np.roll(p, -1, 0) - p if closed else np.diff(p, axis=0); d = seg / np.linalg.norm(seg, axis=1, keepdims=True); nr = np.stack([d[:, 1], -d[:, 0]], 1); f = np.array(prof, float); al = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(f, axis=0), axis=1))]); o = R.uniform(0, 5); fd = np.diff(f, axis=0); fn = np.stack([fd[:, 1], -fd[:, 0]], 1); fn /= np.maximum(np.linalg.norm(fn, axis=1, keepdims=True), 1e-9); cs = math.cos(math.radians(sharp)); g = mat.get("grain") or "u"
        P, faces, N, U = [], [], [], []; run = 0.
        def mitre(k):
            a = nr[(k - 1) % len(nr)] if closed or k > 0 else nr[0]; b = nr[k % len(nr)] if closed or k < n - 1 else nr[-1]; m = a + b; m /= np.linalg.norm(m); return m / max(m @ a, .3)
        for k in range(len(seg)):
            m0, m1 = mitre(k), mitre(k + 1 if not closed else (k + 1) % n); a, b = p[k], p[(k + 1) % n]; o0 = len(P); L = np.linalg.norm(seg[k])
            for (x, z) in f: P.append((*(a + m0 * x), z)); P.append((*(b + m1 * x), z))
            for i in range(len(f) - 1):
                n0 = fn[i - 1] + fn[i] if i > 0 and fn[i - 1] @ fn[i] > cs else fn[i]; n1 = fn[i + 1] + fn[i] if i < len(fn) - 1 and fn[i + 1] @ fn[i] > cs else fn[i]; faces.append((o0 + 2 * i, o0 + 2 * i + 1, o0 + 2 * i + 3, o0 + 2 * i + 2)); W = lambda q: (nr[k][0] * q[0], nr[k][1] * q[0], q[1]); N += [W(n0), W(n0), W(n1), W(n1)]
                uv = [(run, al[i]), (run + L, al[i]), (run + L, al[i + 1]), (run, al[i + 1])]; U += [(x + o, y) if g == "u" else (y, x + o) for x, y in uv]
            run += L
        s.raw(P, faces, N, U, mat, col)
    def sheet(s, fn, nx, ny, mat, uvr=(0, 0, 1, 1), col=None, two=0., loc=(0, 0, 0), rot=0):
        """bent surface: fn(a,b) with a,b in 0..1 -> x,y,z. two = thickness (adds a back)"""
        a, b = np.meshgrid(np.linspace(0, 1, nx + 1), np.linspace(0, 1, ny + 1)); P = np.array([[fn(x, y) for x, y in zip(ra, rb)] for ra, rb in zip(a, b)], float); du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(du, dv); N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-12); W = nx + 1; f = [(j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i) for j in range(ny) for i in range(nx)]; fl = np.array(f).ravel(); UV = np.stack([uvr[0] + a * (uvr[2] - uvr[0]), uvr[1] + b * (uvr[3] - uvr[1])], 2).reshape(-1, 2); c = (1, 1, 1) if col is None else col; c = np.array([c(x, y) for x, y in zip(a.ravel(), b.ravel())])[fl] if callable(c) else c
        s.raw(P.reshape(-1, 3), f, N.reshape(-1, 3)[fl], UV[fl], mat, c, np4(mat4(loc, rot)))
        if two:
            Q = P - N * two; s.rim(P, Q, uvr, a, b, mat, c.mean(0) if np.ndim(c) == 2 else c, np4(mat4(loc, rot)))
            s.raw(Q.reshape(-1, 3), [q[::-1] for q in f], -N.reshape(-1, 3)[np.array([q[::-1] for q in f]).ravel()], UV[np.array([q[::-1] for q in f]).ravel()], mat, c[::1] if np.ndim(c) < 2 else c, np4(mat4(loc, rot)))
    def rim(s, P, Q, uvr, a, b, mat, col, X):
        """closes the edge between the two sides of a sheet: P front, Q back, both (rows, columns, 3)"""
        ny, nx = P.shape[0] - 1, P.shape[1] - 1; W = [(0, i) for i in range(nx)] + [(j, nx) for j in range(ny)] + [(ny, i) for i in range(nx, 0, -1)] + [(j, 0) for j in range(ny, 0, -1)]; n = len(W); J, I = np.array(W).T; A, B_ = P[J, I], Q[J, I]; U = np.stack([uvr[0] + a[J, I] * (uvr[2] - uvr[0]), uvr[1] + b[J, I] * (uvr[3] - uvr[1])], 1); f, N_, V = [], [], []; mid = P.reshape(-1, 3).mean(0)
        for k in range(n):
            l = (k + 1) % n; q = (k, n + k, n + l, l); m_ = np.cross(B_[k] - A[k], A[l] - A[k]); m_ = m_ / max(np.linalg.norm(m_), 1e-12)
            f.append(q); N_ += [m_] * 4; V += [U[k], U[k], U[l], U[l]]
        s.raw(np.concatenate([A, B_]), f, N_, V, mat, tuple(np.asarray(col, float) * .92), X)
    def card(s, w, h, loc, mat, rot=0, uv=(0, 0, 1, 1), t=.0006, col=(1, 1, 1), curl=0., seg=6, back=None):
        """picture standing upright, facing -v (towards the street), loc = its middle. curl = metres its corners lift"""
        f = lambda a, b: ((a - .5) * w, -curl * ((2 * a - 1) ** 2 * .6 + (2 * b - 1) ** 2 * .4) ** 2, (b - .5) * h); s.sheet(f, seg if curl else 1, seg if curl else 1, mat, uv, loc=loc, rot=rot, col=col)
        if t < .0016 and back is None: return      # thin paper is one sheet: a second print a hair behind it flickers through
        t = max(t, .0016)
        s.sheet(lambda a, b: (f(1 - a, b)[0], f(1 - a, b)[1] + t, f(1 - a, b)[2]), seg if curl else 1, seg if curl else 1, back or mat, uv if back is None else (0, 0, w, h), loc=loc, rot=rot, col=col)
        n_ = seg if curl else 1; a_, b_ = np.meshgrid(np.linspace(0, 1, n_ + 1), np.linspace(0, 1, n_ + 1)); P_ = np.array([[f(x, y) for x, y in zip(p, q)] for p, q in zip(a_, b_)], float); s.rim(P_, P_ + (0, t, 0), uv, a_, b_, mat, col if not callable(col) else (1, 1, 1), np4(mat4(loc, rot)))
    def text(s, body, font, size, loc, mat, rot=0, depth=.002, align="CENTER", col=(1, 1, 1), track=1., res=5, width=None, valign="CENTER", shear=0., bev=0.):
        """real letters as mesh, upright and facing -v. size = cap-ish height in metres of the font's em. width = squeeze to at most this"""
        key = (body, font, res, track, depth / size, shear, bev / size)
        if key not in TXT:
            c = bpy.data.curves.new("t", "FONT"); c.body = body; c.font = font_(font); c.size = 1; c.align_x = "CENTER"; c.align_y = "BOTTOM_BASELINE"; c.extrude = depth / size / 2; c.bevel_depth = bev / size; c.bevel_resolution = 1; c.resolution_u = res; c.space_character = track; c.shear = shear; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
            P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", P); TXT[key] = (P.reshape(-1, 3), [tuple(p.vertices) for p in me.polygons], np.array([v.vector[:] for v in me.corner_normals]) if len(me.loops) else np.zeros((0, 3))); bpy.data.meshes.remove(me)
        P, f, N = TXT[key]
        if not len(P): return 0
        lo, hi = P.min(0), P.max(0); k = size; w = (hi[0] - lo[0]) * k
        if width and w > width: k *= width / w; w = width
        dx = {"CENTER": -(lo[0] + hi[0]) / 2, "LEFT": -lo[0], "RIGHT": -hi[0]}[align]; dy = {"CENTER": -(lo[1] + hi[1]) / 2, "BASE": 0, "TOP": -hi[1]}[valign]; Q = P + [dx, dy, 0]; X = np4(mat4(loc, rot)) @ np.array([[k, 0, 0, 0], [0, 0, -size, 0], [0, k, 0, 0], [0, 0, 0, 1.]]); fl = [i for q in f for i in q]; s.raw(Q, f, N, Q[fl][:, :2] * k, mat, col, X); return w
    def add(s, ms, loc=(0, 0, 0), rot=0, sc=1.):
        """copies existing meshes (from bring.get or another B) into this one"""
        for me in (ms if isinstance(ms, (list, tuple)) else [ms]):
            P = bring._co(me).astype(float); f = [tuple(p.vertices) for p in me.polygons]; N = np.empty(len(me.loops) * 3); me.corner_normals.foreach_get("vector", N); U = np.zeros(len(me.loops) * 2); me.uv_layers[0].uv.foreach_get("vector", U); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); st = np.cumsum([0] + [len(q) for q in f]); X = np4(mat4(loc, rot, sc)); C = np.ones((len(me.loops), 3))
            if "Col" in me.color_attributes: a = me.color_attributes["Col"]; c = np.empty(len(a.data) * 4); a.data.foreach_get("color", c); c = c.reshape(-1, 4)[:, :3]; C = c if a.domain == "CORNER" else c[np.fromiter((i for q in f for i in q), np.int64)]
            for k in np.unique(mi):
                fi = np.nonzero(mi == k)[0]; cs = np.concatenate([np.arange(st[i], st[i + 1]) for i in fi]); s.raw(P, [f[i] for i in fi], N.reshape(-1, 3)[cs], U.reshape(-1, 2)[cs], me.materials[k], C[cs], X)
    def mesh(s, name):
        me = bpy.data.meshes.new(name); P = np.concatenate(s.P); L = np.concatenate(s.L).astype(np.int32); ln = np.array([l for f in s.F for l in f], np.int32); N = np.concatenate(s.N); U = np.concatenate(s.U); C = np.concatenate(s.C); M = np.concatenate(s.M).astype(np.int32)
        me.vertices.add(len(P)); me.vertices.foreach_set("co", P.astype(np.float32).ravel()); me.loops.add(len(L)); me.loops.foreach_set("vertex_index", L); me.polygons.add(len(ln)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(ln)[:-1]]).astype(np.int32))
        for m in s.mats: me.materials.append(m)
        me.polygons.foreach_set("material_index", M); me.update(calc_edges=True); uv = me.uv_layers.new(name="UVMap"); uv.uv.foreach_set("vector", U.astype(np.float32).ravel()); a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", np.concatenate([np.clip(C, 0, 1), np.ones((len(C), 1))], 1).astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(ln), bool)); me.normals_split_custom_set(N.astype(np.float32).tolist() if len(N) < 0 else [tuple(v) for v in N]); return me
TXT, FT = {}, {}
def font_(f):
    if f not in FT: p = f if ":" in f else (FONTS + f if os.path.exists(FONTS + f) else WF + f); FT[f] = bpy.data.fonts.load(p)
    return FT[f]
def shade(m, fn):
    """multiplies the vertex colours of builder m by fn(points n,3) -> n or n,3. For dirt by height, wear by place"""
    P = np.concatenate(m.P); o = 0
    for i, L in enumerate(m.L): k = fn(P[L]); m.C[i] = m.C[i] * (k[:, None] if k.ndim == 1 else k)
def noise(P, f=1., s=0):
    x, y, z = P[:, 0] * f + s, P[:, 1] * f + s * 1.7, P[:, 2] * f - s; return (np.sin(x * 2.1 + np.sin(y * 1.7 + z)) + np.sin(y * 2.9 + np.sin(z * 2.3 + x * 1.3)) + np.sin(z * 2.5 + np.sin(x * 3.1 + y)) + .5 * np.sin(x * 7.1 + np.sin(y * 6.3)) + .5 * np.sin(z * 8.3 + np.sin(x * 5.9 + y * 4)) + 4) / 8
def HERE_BOX(a): return os.path.join(os.path.dirname(os.path.abspath(__file__)), "tex", a + "_boxes.json")
MERGE = {"SH_alu": ("SH_chrome", (1, 1, 1)), "SH_wood_red": ("SH_oak_dark", (.95, .45, .28)), "SH_g_tube_old": ("SH_g_tube", (.64, .53, .47)), "SH_knit2": ("SH_bookcloth", (.09, .12, .16)), "SH_g_mat": ("SH_bookcloth", (.05, .05, .05)), "SH_kraft": ("SH_paper", (.69, .50, .32)), "SH_rope": ("SH_paper", (.60, .48, .32)), "SH_pages": ("SH_paper", (1, 1, 1)), "SH_rubber": ("SH_black", (1, 1, 1)), "SH_hessian": ("SH_bookcloth", (.50, .39, .25)), "SH_zinc": ("SH_steel", (.95, .97, 1)), "SH_ceramic_x": ("SH_pk_gloss", (.97, .96, .92)), "SH_iron_grey_x": ("SH_steel", (.52, .52, .53)), "SH_ceiling": ("SH_plaster_white", (.95, .95, .95))}
def merge(objs):
    """fewer materials: things you see small take a neighbour material, their colour goes into the vertex colours"""
    use = {q.name: q for o in objs for q in o.data.materials if q}; n = set()
    for me in {o.data for o in objs}:
        for i, q in enumerate(me.materials):
            if not q or q.name not in MERGE or MERGE[q.name][0] not in use: continue
            t, k = MERGE[q.name]; ix = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", ix); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); a = me.color_attributes.get("Col")
            if a is not None: c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get("color", c); c = c.reshape(-1, 4); c[np.repeat(ix == i, lt), :3] *= np.float32(k); a.data.foreach_set("color", c.ravel())
            j = next((j for j, z in enumerate(me.materials) if z and z.name == t), None)
            if j is None: me.materials[i] = use[t]
            else: ix[ix == i] = j; me.polygons.foreach_set("material_index", ix)
            n.add(q.name)
    print("BY merged materials", sorted(n))
class Shop:
    def __init__(s, area, shell=None, seed=1):
        [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; s.A = area; s.col = bpy.data.collections.new(area); bpy.context.scene.collection.children.link(s.col); s.R = random.Random(seed); s.boxes = []; s.lamps = []; s.things = []; s.n = 0; s.pack = 1; s.seen = set(); s.J = json.load(open(ROOT + "/world/src/TOWN/shells.json"))[shell] if shell else None; s.W = Matrix(s.J["matrix_uvw_to_film"]) if shell else Matrix.Identity(4)
        if shell: I = s.J["interior"]; s.u0, s.u1 = I["u"]; s.v0, s.v1 = I["v"]; s.H = I["w"][1]
    def film(s, p): return [round(float(x), 4) for x in s.W @ Vector(p)]
    def obj(s, me, loc=(0, 0, 0), rot=0, sc=1., name=None, X=None, **o):
        s.n += 1; ob = bpy.data.objects.new(name or (f"{s.A}_{me.name}_{s.n}" if me.name in s.seen else f"{s.A}_{me.name}"), me); s.seen.add(me.name); s.col.objects.link(ob); ob.matrix_world = s.W @ (mat4(loc, rot, sc) if X is None else X)
        for k, v in o.items(): ob[k] = v
        return ob
    def add(s, b, name, loc=(0, 0, 0), rot=0, col=0, **o):
        """builder -> one object. Collision off unless col=1"""
        return s.obj(b.mesh(name), loc, rot, name=name, ue_col=col, **o)
    def put(s, key, loc, rot=0, sc=1., **o):
        """a model of models.py, or a list of meshes, standing on loc. Same key = instances"""
        ms = bring.get(key) if isinstance(key, str) else key; return [s.obj(m, loc, rot, sc, ue_col=0, **o) for m in (ms if isinstance(ms, (list, tuple)) else [ms])]
    def solid(s, lo, hi, rot=0): s.boxes.append((lo, hi, rot))
    def lamp(s, pos, lumens, kelvin=2700, reach=5, type="point", dir=(0, 0, -1), **k):
        """boost: a real 1300 lm lamp is .004 on screen at 2.5 m under the film's inside exposure (2^.8); eyes adapt, so x 24 = a comfortable .1 to .2"""
        k.setdefault("boost", 24)
        w = s.W.to_3x3(); s.lamps.append(dict(type=type, pos=s.film(pos), dir=[round(x, 4) for x in w @ Vector(dir)], lumens=lumens, kelvin=kelvin, reach=reach, **k))
    def save(s):
        A = s.A
        json.dump([list(map(list, b[:2])) for b in s.boxes], open(HERE_BOX(s.A), "w"))      # boxes.json for robot.py
        if s.boxes:
            m = B(); g = uemat.flat("SHOPS_collider", (.5, .5, .5))
            for lo, hi, rot in s.boxes: c = [(a + b) / 2 for a, b in zip(lo, hi)]; m.box([b - a for a, b in zip(lo, hi)], c, g, rot=rot, b=.0005)
            o = s.add(m, A + "_COLLIDER", col=1, ue_hidden=1, ue_shadow=0); o.hide_render = False
        os.makedirs(ROOT + "/world/lights", exist_ok=True)
        if s.lamps: json.dump(dict(lights=s.lamps), open(f"{ROOT}/world/lights/{A}.json", "w"), indent=1)
        if s.things: json.dump(dict(things=s.things), open(f"{ROOT}/world/interact/{A}.json", "w"), indent=1)
        merge([o for o in s.col.objects if o.type == "MESH"])
        if s.pack: import pack; pack.run(A, sorted({o.data for o in s.col.objects}, key=lambda m: m.name))
        for c in (bpy.data.meshes, bpy.data.materials, bpy.data.images): [c.remove(x) for x in list(c) if x.users == 0]
        nt = sum(len(m.loops) - 2 * len(m.polygons) for m in {o.data for o in s.col.objects}); bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/world/blend/{A}.blend"); print("BY saved", A, "objects", len(s.col.objects), "meshes", len({o.data.name for o in s.col.objects}), "unique tris", nt, "placed tris", sum(len(o.data.loops) - 2 * len(o.data.polygons) for o in s.col.objects), "materials", len([m for m in bpy.data.materials if m.users]), "lamps", len(s.lamps), "boxes", len(s.boxes)); print("BY materials", " ".join(sorted(m.name for m in bpy.data.materials if m.users)))
