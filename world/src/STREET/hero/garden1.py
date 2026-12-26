"""garden of the hero house, in world coordinates (metres): patio, walk, drive, beds, fences, hose, bins, things lying about. build(put, add, text, MT, say)"""
from base import *; import kits
Zw = lambda x, y: plan.z(np.asarray(x, float), np.asarray(y, float))
P = MB(21); F = MB(22); T = MB(23); LIT = MB(24)                             # paving, fences, small things, dry leaves
DR = (-10.4, -41.2, -7.6, -29.58); PA = (-1.55, -36.0, 3.38, -33.55); WK = (-1.57, -33.55, -.62, -29.6)            # x0 y0 x1 y1
class Path:
    """point in polygon (Blender has no matplotlib)"""
    def __init__(s, q): s.q = np.asarray(q, float)
    def contains_points(s, p):
        x, y = np.asarray(p, float).T; ins = np.zeros(len(x), bool)
        for (ax, ay), (bx, by) in zip(s.q, np.roll(s.q, -1, 0)):
            c = (ay > y) != (by > y); ins ^= c & (x < (bx - ax) * (y - ay) / ((by - ay) if by != ay else 1e-12) + ax)
        return ins
def dist_poly(x, y, line):
    d = np.full(np.shape(x), 9.); 
    for (ax, ay), (bx, by) in zip(line, line[1:]): ux, uy = bx - ax, by - ay; t = np.clip(((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy + 1e-9), 0, 1); d = np.minimum(d, np.hypot(x - ax - ux * t, y - ay - uy * t))
    return d
def crackline(r, a, b, wob=.10, step=.05):
    """broken line from a to b, random walk that comes back"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(4, int(L / step)); t = np.linspace(0, 1, n); u = (b - a) / L; v = np.array([-u[1], u[0]]); w = np.cumsum(r.normal(0, 1, n)); w = w - w[0] - (w[-1] - w[0]) * t; w = w / max(1e-6, np.abs(w).max()) * wob * L ** .5 + r.normal(0, .006, n); return a + (b - a) * t[:, None] + v * w[:, None]
SLABS = []
def top(X, Y):
    """height of the finished slab under the points (nan beside every slab)"""
    X, Y = np.broadcast_arrays(np.asarray(X, float), np.asarray(Y, float)); o = np.full(X.shape, np.nan)
    for xs, ys, Z in SLABS:
        k = (X >= xs[0]) & (X <= xs[-1]) & (Y >= ys[0]) & (Y <= ys[-1])
        if not k.any(): continue
        a = np.clip((X[k] - xs[0]) / (xs[1] - xs[0]), 0, len(xs) - 1.001); b = np.clip((Y[k] - ys[0]) / (ys[1] - ys[0]), 0, len(ys) - 1.001); i, j = a.astype(int), b.astype(int); a, b = a - i, b - j; o[k] = Z[j, i] * (1 - a) * (1 - b) + Z[j, i + 1] * a * (1 - b) + Z[j + 1, i] * (1 - a) * b + Z[j + 1, i + 1] * a * b
    return o
def crack(r, line, w=(.0008, .0036), ends=(0, 0)):
    """a real crack: runs round the stones in the concrete, its width changes, one side and the other are not alike. -> line (n,2), half widths (n,2)"""
    L = np.asarray(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; n = max(6, int(d[-1] / .010)); s_ = np.linspace(0, d[-1], n); L = np.stack([np.interp(s_, d, L[:, 0]), np.interp(s_, d, L[:, 1])], 1); t = np.gradient(L, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); v = np.stack([-t[:, 1], t[:, 0]], 1); rn = lambda h, a: np.interp(s_, np.arange(0, d[-1] + 2 * h, h), r.normal(0, a, len(np.arange(0, d[-1] + 2 * h, h)))); L = L + v * (rn(.055, .0055) + rn(.024, .0032) + r.normal(0, .0012, n))[:, None]
    q = w[0] + (w[1] - w[0]) * np.clip(.42 + rn(.16, .26) + rn(.04, .15), .05, 1.3); f = np.minimum(1, np.minimum(s_ if ends[0] == 0 else 9, d[-1] - s_ if ends[1] == 0 else 9) / .22); q = q * (.12 + .88 * f); return L, np.stack([q * np.clip(1 + rn(.02, .28), .35, 1.9), q * np.clip(1 + rn(.02, .28), .35, 1.9)], 1)
def crackd(X, Y, cr):
    """distance to the nearest crack and its half width there"""
    X, Y = np.ravel(X), np.ravel(Y); D, Q = np.full(len(X), 9.), np.zeros(len(X))
    for L, q in cr:
        a, b = L[:-1], L[1:]; ba = b - a; dd = (ba * ba).sum(1) + 1e-12; k = np.nonzero((X > L[:, 0].min() - .25) & (X < L[:, 0].max() + .25) & (Y > L[:, 1].min() - .25) & (Y < L[:, 1].max() + .25))[0]
        for i in range(0, len(k), 4000):
            j = k[i:i + 4000]; w = np.stack([X[j], Y[j]], 1)[:, None] - a[None]; t = np.clip((w * ba).sum(2) / dd, 0, 1); e = np.linalg.norm(w - t[..., None] * ba, axis=2); z = e.argmin(1); g = np.arange(len(j)); tt = t[g, z]; side = (ba[z, 0] * w[g, z, 1] - ba[z, 1] * w[g, z, 0]) < 0; h = q[z, side.astype(int)] * (1 - tt) + q[z + 1, side.astype(int)] * tt; m = e[g, z] - h < D[j] - Q[j]; D[j[m]], Q[j[m]] = e[g, z][m], h[m]
    return D, Q
def tri2(V, E):
    """triangles over the points V, the lines E stay edges (Blender's own; plain Delaunay outside of Blender, for a test)"""
    try: from mathutils.geometry import delaunay_2d_cdt; from mathutils import Vector
    except ImportError: from scipy.spatial import Delaunay; return V, Delaunay(V).simplices
    o = delaunay_2d_cdt([Vector(v) for v in V.tolist()], [tuple(e) for e in E.tolist()], [], 0, 1e-6); return np.array([v[:] for v in o[0]]), np.array([f for f in o[2] if len(f) == 3])
def cracked(m, xs, ys, zf2, mat, colf, uvf, cr, skirt, deep=.017):
    """the slab with its cracks cut in: open edges, walls, earth at the bottom"""
    x0, x1, y0, y1 = xs[0], xs[-1], ys[0], ys[-1]; X, Y = [a.ravel() for a in np.meshgrid(xs, ys)]; D, Q = crackd(X, Y, cr); rim = (X < x0 + 1e-7) | (X > x1 - 1e-7) | (Y < y0 + 1e-7) | (Y > y1 - 1e-7); k = (D > Q + .016) | (rim & (D > Q + .003)); V = [np.stack([X, Y], 1)[k]]; E = []; n0 = len(V[0])
    b = V[0][rim[k]]; ib = np.nonzero(rim[k])[0]
    for ax, v in ((0, x0), (0, x1), (1, y0), (1, y1)): on = np.nonzero(np.abs(b[:, ax] - v) < 1e-7)[0]; on = on[np.argsort(b[on, 1 - ax])]; E.append(np.stack([ib[on[:-1]], ib[on[1:]]], 1))
    for c, (L, q) in enumerate(cr):
        t = np.gradient(L, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); v = np.stack([-t[:, 1], t[:, 0]], 1); IN = [L + v * q[:, :1], L - v * q[:, 1:]]; near = (L[:, 0] > x0 - .03) & (L[:, 0] < x1 + .03) & (L[:, 1] > y0 - .03) & (L[:, 1] < y1 + .03)
        if not near.any(): continue
        ii = []
        for S_ in IN: idx = np.full(len(L), -1); idx[near] = n0 + np.arange(near.sum()); V.append(S_[near]); n0 += near.sum(); ii.append(idx); g = near[:-1] & near[1:]; E.append(np.stack([idx[:-1][g], idx[1:][g]], 1))
        for e in (0, -1):
            if near[e]: E.append(np.array([[ii[0][e], ii[1][e]]]))
        for h in (.0045, .011):
            for sg, j in ((1, 0), (-1, 1)):
                s_ = L[::1 if h < .01 else 2] + sg * v[::1 if h < .01 else 2] * (q[::1 if h < .01 else 2, j:j + 1] + h); d_, q_ = crackd(s_[:, 0], s_[:, 1], cr); g = (d_ > q_ + h * .7) & (s_[:, 0] > x0 + .004) & (s_[:, 0] < x1 - .004) & (s_[:, 1] > y0 + .004) & (s_[:, 1] < y1 - .004); V.append(s_[g]); n0 += g.sum()
    V, T = tri2(np.concatenate(V), np.concatenate(E)); g = V[T].mean(1); ar = np.abs(np.cross(np.c_[V[T[:, 1]] - V[T[:, 0]], 0 * g[:, 0]], np.c_[V[T[:, 2]] - V[T[:, 0]], 0 * g[:, 0]])[:, 2]); k = (g[:, 0] > x0) & (g[:, 0] < x1) & (g[:, 1] > y0) & (g[:, 1] < y1) & (ar > 1e-10); T, g = T[k], g[k]; d, q = crackd(g[:, 0], g[:, 1], cr); hole = d < q
    X, Y = V[:, 0], V[:, 1]; d, q = crackd(X, Y, cr); far = np.maximum(d - q, 0); sp = ss(.60, .78, noise2(X * 21, Y * 21, 2, 96)); Z = zf2(X, Y) - (.0014 + .0030 * sp) * np.exp(-(far / (.0035 + .006 * sp)) ** 2); e = np.maximum(np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)), 0); C_ = colf(X, Y, e) * (1 - (.50 * np.exp(-far / .0022) + .16 * np.exp(-far / .02))[:, None] * [.92, 1., 1.1]); U = uvf(X, Y); P3 = np.stack([X, Y, Z], 1); t = T[~hole]; fn = np.cross(P3[t[:, 1]] - P3[t[:, 0]], P3[t[:, 2]] - P3[t[:, 0]]); fn *= np.where(fn[:, 2:] < 0, -1, 1); N_ = np.zeros_like(P3); [np.add.at(N_, t[:, i], fn) for i in range(3)]; N_ = N_ / np.maximum(np.linalg.norm(N_, axis=1, keepdims=True), 1e-12)
    m.quads(P3[t], mat, C_[t], N_[t], U[t], out=(0, 0, 1)); b = T[hole]
    if len(b): m.quads(P3[b] - [0, 0, deep], "crack", (.060, .050, .037), out=(0, 0, 1))
    ed = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); ow = np.tile(np.arange(len(t)), 3); so = np.sort(ed, 1); _, i0, ct = np.unique(so[:, 0] * len(V) + so[:, 1], return_index=True, return_counts=True); i0 = i0[ct == 1]; a, b, o = ed[i0, 0], ed[i0, 1], ow[i0]; md = (V[a] + V[b]) / 2; out = np.c_[md - V[t[o]].mean(1), 0 * md[:, 0]]; edge = (np.minimum(np.abs(md[:, 0] - x0), np.abs(md[:, 0] - x1)) < 1e-5) | (np.minimum(np.abs(md[:, 1] - y0), np.abs(md[:, 1] - y1)) < 1e-5)
    for sel, dp, ct_, cb in ((edge, skirt, 1.05, .55), (~edge, deep, .42, .10)):
        A_, B2 = P3[a[sel]], P3[b[sel]]
        if not len(A_): continue
        lo = np.array([0, 0, dp]); q4 = np.stack([A_, B2, B2 - lo, A_ - lo], 1); u4 = np.stack([q4[..., 0] + q4[..., 1], q4[..., 2]], -1); col = np.stack([C_[a[sel]] * ct_, C_[b[sel]] * ct_, C_[b[sel]] * cb, C_[a[sel]] * cb], 1); m.quads(q4, mat, col, uv=u4, out=out[sel])
def slab(m, x0, y0, x1, y1, zf, mat, colf, res=.03, r=None, edge=.03, skirt=.12, chip=.012, cr=()):
    """one cast piece of concrete: fine sheet with painted-in wear, rounded and chipped edges"""
    r = r or m.np; nx, ny = max(2, round((x1 - x0) / res)), max(2, round((y1 - y0) / res)); xs, ys = np.linspace(x0, x1, nx + 1), np.linspace(y0, y1, ny + 1); X, Y = np.meshgrid(xs, ys); s = r.uniform(0, 50); e = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)); j = (noise2(X * 5 + s, Y * 5, 3) - .5); Z = zf(X, Y) + .003 * j + .0025 * (noise2(X * 1.1 + s, Y * 1.1, 2) - .5); rim = e < 1e-6; Z = Z - rim * (.012 + chip * ss(.55, .8, noise2(X * 9 + s, Y * 9, 2)))
    SLABS.append((xs, ys, Z)); u0, v0 = r.uniform(0, 9, 2); a = r.integers(4) * math.pi / 2; cr = [c for c in cr if ((c[0][:, 0] > x0) & (c[0][:, 0] < x1) & (c[0][:, 1] > y0) & (c[0][:, 1] < y1)).any()]
    if cr:
        def zf2(X, Y): j = noise2(X * 5 + s, Y * 5, 3) - .5; rm = np.minimum(np.minimum(X - x0, x1 - X), np.minimum(Y - y0, y1 - Y)) < 1e-5; return zf(X, Y) + .003 * j + .0025 * (noise2(X * 1.1 + s, Y * 1.1, 2) - .5) - rm * (.012 + chip * ss(.55, .8, noise2(X * 9 + s, Y * 9, 2)))
        return cracked(m, xs, ys, zf2, mat, colf, lambda X, Y: np.stack([math.cos(a) * X - math.sin(a) * Y + u0, math.sin(a) * X + math.cos(a) * Y + v0], -1), cr, skirt)
    G_ = np.stack([X, Y, Z], -1); C_ = colf(X, Y, e); U = np.stack([math.cos(a) * X - math.sin(a) * Y + u0, math.sin(a) * X + math.cos(a) * Y + v0], -1); extr(m, G_, mat, (1, 1, 1), C_, smooth=True, uvs=U, out=(0, 0, 1))
    for L_, k_, o in ((G_[0], C_[0], (0, -1, 0)), (G_[-1], C_[-1], (0, 1, 0)), (G_[:, 0], C_[:, 0], (-1, 0, 0)), (G_[:, -1], C_[:, -1], (1, 0, 0))): lo = L_ - [0, 0, skirt]; u = np.stack([L_[:, 0] + L_[:, 1], L_[:, 2]], 1); extr(m, np.stack([lo, L_]), mat, (1, 1, 1), np.stack([k_ * .55, k_ * 1.05]), uvs=np.stack([u - [0, skirt], u]), out=o)
def ribbon(m, line, zf=None, w=(.0015, .005), mat="crack", col=(.075, .062, .045), dz=.0006):
    """crack: a dark line that lies on the finished slab itself (0.6 mm), cut off where the slab ends"""
    L = np.asarray(line, float); d = np.r_[0, np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))]; s_ = np.linspace(0, d[-1], max(len(L), int(d[-1] / .012) + 2)); L = np.stack([np.interp(s_, d, L[:, 0]), np.interp(s_, d, L[:, 1])], 1); r = m.np; t = np.gradient(L, axis=0); t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9); n = np.stack([-t[:, 1], t[:, 0]], 1); k = max(2, len(L) // 5); q = np.interp(np.arange(len(L)), np.linspace(0, len(L) - 1, k), r.uniform(*w, k)) * r.uniform(.75, 1.25, len(L)); q[0] = q[-1] = .0004
    a, b = L + n * q[:, None], L - n * q[:, None] * r.uniform(.7, 1.2, (len(L), 1)); za, zb = top(a[:, 0], a[:, 1]) + dz, top(b[:, 0], b[:, 1]) + dz; ok = np.isfinite(za) & np.isfinite(zb); i = 0
    while i < len(L):
        if not ok[i]: i += 1; continue
        j = i
        while j + 1 < len(L) and ok[j + 1]: j += 1
        if j - i > 1: extr(m, np.stack([np.c_[a, za][i:j + 1], np.c_[b, zb][i:j + 1]]), mat, col, out=(0, 0, 1))
        i = j + 1
STAIN = []
def spots(X, Y, L):
    """multiplies stains: (x, y, rx, ry, strength, rgb, raggedness)"""
    f = np.ones(X.shape + (3,))
    for x, y, rx, ry, a, c, g in L:
        k = (np.abs(X - x) < rx * 2.2) & (np.abs(Y - y) < ry * 2.2)
        if not k.any(): continue
        d = np.hypot((X[k] - x) / rx, (Y[k] - y) / ry) + (noise2(X[k] * 7 + x * 9, Y[k] * 7 + y * 5, 3) - .5) * g; f[k] *= 1 - (ss(1.05, .35, d) * a)[:, None] * (1 - np.asarray(c))
    return f
def paving():
    r = np.random.default_rng(8)
    # ---- drive: four cast slabs, old, exposed grain, oil where the engine stands, tyre lanes, a patch
    x0, y0, x1, y1 = DR; js = [y1, -32.55, -35.6, -38.5, y0]; cx = (x0 + x1) / 2; tilt = [(.000, .0), (-.006, .004), (.008, -.003), (-.004, .006)]; oil = [(cx + .08, -35.15, .25, .34, .90, (.13, .12, .11), .9), (cx - .10, -34.85, .10, .08, .75, (.18, .16, .14), .8), (cx + .20, -34.72, .05, .05, .7, (.2, .18, .16), .6), (cx + .02, -36.35, .30, .42, .70, (.24, .22, .20), 1.1), (cx - .35, -33.1, .07, .10, .55, (.25, .22, .2), .7), (cx + .5, -31.4, .05, .06, .5, (.28, .26, .24), .7), (cx - .05, -39.4, .16, .22, .5, (.30, .27, .24), 1.), (-10.1, -36.2, .30, .55, .40, (.58, .42, .28), 1.2), (-7.9, -30.6, .5, .8, .22, (.62, .62, .50), 1.3), (-10.15, -31.6, .4, 1.1, .28, (.55, .58, .44), 1.3)] + [(cx + r.normal(0, .25), -35 + r.normal(0, .5), .018, .018, .7, (.2, .18, .16), .4) for _ in range(22)]
    CR = [crackline(r, (x0, -33.9), (x1, -34.45), .10), crackline(r, (cx + .35, -34.2), (cx + .75, -35.6), .07), crackline(r, (x0 + .5, js[2]), (cx - .3, -38.5), .10), crackline(r, (cx - .55, -36.9), (x0, -37.6), .05), crackline(r, (x1, -30.7), (cx + .55, js[1]), .08), crackline(r, (cx + .9, -31.25), (cx + .35, -30.9), .05), crackline(r, (x0, -40.1), (x1, -39.7), .09), crackline(r, (x1 - .55, js[2]), (x1, -36.3), .04)]
    rc = np.random.default_rng(88); CX = [crack(rc, c) for c in CR]; CX += [crack(rc, crackline(rc, c[q], c[q] + rc.normal(0, .16, 2), .03, .03), (.0005, .0016)) for c, _ in list(CX) for q in rc.integers(4, len(c) - 5, 2)]
    def zd(X, Y):
        z = Zw(X, Y) + .009 + .022 * ss(-29.6, -31.5, Y); i = np.clip(np.searchsorted([-q for q in js[1:]], -np.asarray(Y)), 0, 3); a = np.array(tilt)[i]; return z + a[..., 0] * (np.asarray(X) - cx) / 1.4 + a[..., 1]
    def cd(X, Y, e):
        n = noise2(X * .9, Y * .9, 3, 71); n2 = noise2(X * 6, Y * 6, 3, 72); lane = np.exp(-(np.minimum(np.abs(X - cx - .72), np.abs(X - cx + .72)) / .17) ** 2); ln = noise2(X * 9, Y * .8, 2, 73); i = np.clip(np.searchsorted([-q for q in js[1:]], -Y), 0, 3); base = np.array([(.55, .62, .69), (.47, .53, .59), (.535, .60, .66), (.44, .495, .55)])[i]; f = base * (1.12 - .34 * ss(.3, .75, n)[..., None] * [.8, .95, 1.1]) * (1 - .10 * (n2 - .5))[..., None]; f = f * (1 - (lane * (.20 + .26 * ln))[..., None]); mid = np.exp(-((X - cx) / .30) ** 2); f = f * (1 - (mid * .30 * (.4 + n))[..., None] * [.8, 1, 1.2]); ed = ss(.22, .0, e + (n2 - .5) * .16); f = f * (1 - ed[..., None] * np.array([.50, .47, .46])); dc = np.min([dist_poly(X, Y, c) for c in CR], axis=0); f = f * (1 - (np.exp(-dc / .035) * .34)[..., None]); return np.clip(f * spots(X, Y, oil), 0, 1)
    for a, b in zip(js, js[1:]): slab(P, x0 + r.uniform(0, .015), b + .008, x1 - r.uniform(0, .015), a - .008, zd, "drive", cd, .03, r, cr=CX)
    gx_, gy_ = np.meshgrid(np.linspace(x0 + .02, x1 - .02, 9), np.linspace(js[-1] + .03, js[0] - .03, 60)); extr(P, np.stack([gx_, gy_, zd(gx_, gy_) - .040], -1), "crack", (.10, .085, .06), out=(0, 0, 1)); STAIN.append(zd)      # earth seen in the joints, always 4 cm under the slabs
    # ---- patio, once painted oxide red, worn grey on the way to the door
    a0, b0, a1, b1 = PA; zp = lambda X, Y: Zw(X, Y) * 0 + ZG + .068 - .010 * (OY - np.asarray(Y)) * -1 * .0 - .006 * (np.asarray(Y) - OY); gx = [a0, .30, 1.85, a1]; gy = [b0, -34.78, b1]; CP = [crackline(r, (.95, -36), (1.85, -34.78), .09), crackline(r, (a0, -35.3), (.3, -34.4), .06), crackline(r, (2.2, -33.55), (3.38, -34.6), .08)]
    way = [(-1.1, -33.55), (-1.12, -34.3), (-1.25, -35.2), (-1.36, -36)]; sts = [(.9, -35.5, .09, .07, .4, (.35, .3, .25), .7), (2.6, -34.2, .16, .16, .35, (.55, .5, .4), 1.), (3.05, -35.72, .15, .15, .5, (.42, .40, .32), .3), (-.75, -35.72, .14, .14, .42, (.45, .42, .34), .3), (1.9, -33.8, .3, .2, .3, (.6, .62, .48), 1.2), (.35, -34.35, .11, .10, .38, (.42, .36, .28), .5), (-.55, -34.0, .05, .05, .5, (.35, .32, .28), .4), (1.05, -34.05, .42, .16, .22, (.55, .55, .50), 1.4), (2.45, -35.2, .035, .035, .55, (.38, .24, .15), .3), (2.62, -35.12, .03, .03, .5, (.38, .24, .15), .3), (3.05, -34.4, .235, .235, .40, (.5, .46, .38), .18)]
    def cp(X, Y, e):
        """red porch paint of long ago: whole only by the wall and under the bench, elsewhere flaked off in crisp islands, pigment left in the pores, concrete polished grey-tan on the way to the door, algae towards the grass"""
        n, n2, n3, n4 = noise2(X * 1.1, Y * 1.1, 3, 81), noise2(X * 5, Y * 5, 3, 82), noise2(X * 19, Y * 19, 3, 83), noise2(X * 60, Y * 60, 2, 85); big = noise2(X * .55 + 3, Y * .55, 2, 84); dw = dist_poly(X, Y, way); walk = np.exp(-(dw / .46) ** 2); d_ = Y - OY; q = .46 * n + .30 * n2 + .20 * n3 + .06 * n4 - .30 * walk + .16 * ss(.55, .05, d_) - .13 * ss(.7, 2.3, d_) - .10 * ss(.10, .0, e) + .10 * np.exp(-((X - 1.62) / .7) ** 2 - ((d_ - .30) / .35) ** 2)
        paint = ss(.468, .492, q); pig = ss(.36, .47, q) * (.40 + .5 * n4); chalk = ss(.30, .70, .6 * big + .4 * n2)[..., None]; red = (np.array([.300, .150, .112]) * (1 - chalk) + np.array([.430, .270, .215]) * chalk) * (.86 + .28 * n3)[..., None]; con = np.array([.545, .530, .490]) * (.74 + .34 * n2 + .20 * (n4 - .5))[..., None]; con = con * (1 - ss(.50, .72, n)[..., None] * .22 * np.array([.8, .9, 1.1])); con = con * (1 - pig[..., None] * np.array([.18, .48, .56])); rim = ss(.440, .468, q) * (1 - paint); con = con * (1 - .20 * rim[..., None]); f = con * (1 - paint[..., None]) + red * paint[..., None]
        f = f * (1 - ss(.62, .80, n4 * .5 + n3 * .5)[..., None] * .35); f = f * (1 + .10 * walk[..., None] * np.array([1, .97, .88])); alg = ss(.55, .0, 2.45 - d_ + (n2 - .5) * .7) * .42 + ss(.09, .0, e + (n2 - .5) * .10) * .50; f = f * (1 - np.clip(alg, 0, .75)[..., None] * np.array([.62, .52, .72])); drip = np.exp(-((d_ - .37 - .03 * n2) / .045) ** 2) * (.18 + .30 * n3); f = f * (1 - drip[..., None] * [.8, .9, 1.]); splash = ss(.20, .0, d_ + (n3 - .5) * .15) * .35; f = f * (1 - splash[..., None] * [.45, .55, .7]); dc = np.min([dist_poly(X, Y, c) for c in CP], axis=0); f = f * (1 - (np.exp(-dc / .022) * .42)[..., None]); return np.clip(f * spots(X, Y, sts), 0, 1)
    dzs = {}; PX = [crack(rc, c) for c in CP]
    for i in range(3):
        for j in range(2): d = r.normal(0, .004); sx, sy = r.normal(0, .004, 2); dzs[i, j] = (d, sx, sy); slab(P, gx[i] + .006, gy[j] + .006, gx[i + 1] - .006, gy[j + 1] - .006, lambda X, Y, d=d, sx=sx, sy=sy: zp(X, Y) + d + sx * (X - .9) + sy * (Y + 34.8), "patio", cp, .0125, r, cr=PX)
    def zpa(X, Y): i = np.clip(np.searchsorted(gx[1:3], X), 0, 2); j = (np.asarray(Y) > gy[1]).astype(int); q = np.array([[dzs[a, b] for b in range(2)] for a in range(3)])[i, j]; return zp(X, Y) + q[..., 0] + q[..., 1] * (X - .9) + q[..., 2] * (Y + 34.8)
    P.bx(a0 + .02, a1 - .02, b0, b1 - .02, ZG - .1, ZG + .022, "crack", (.10, .085, .06), 0)
    # ---- walk to the pavement: five flags of cast concrete, each settled on its own
    x0, y0, x1, y1 = WK; e_ = np.linspace(y0, y1, 6)
    def cw(X, Y, e): n = noise2(X * 1.3, Y * 1.3, 3, 91); n2 = noise2(X * 7, Y * 7, 3, 92); mid = np.exp(-((X - (x0 + x1) / 2) / .20) ** 2); f = np.array([.64, .615, .55]) * (1.10 - .30 * ss(.3, .75, n))[..., None]; f = f * (1 + .10 * mid[..., None]); return np.clip(f * (1 - (ss(.16, 0, e + (n2 - .5) * .14) * .42)[..., None] * [.85, .85, 1.1]), 0, 1)
    WX = [crack(rc, crackline(rc, (x0 - .02, q + .20), (x1 + .02, q + .42), .05), (.0012, .0042), ends=(1, 1)) for q in (e_[1], e_[3])] + [crack(rc, crackline(rc, (x0 + .62, e_[1] + .33), (x0 + .86, e_[1] + .02), .06), (.0006, .0020), ends=(0, 1))]
    for a, b in zip(e_, e_[1:]): d, sx, sy = r.normal(0, .006), r.normal(0, .008), r.normal(0, .010); m_ = (a + b) / 2; slab(P, x0 + r.uniform(0, .02), a + .009, x1 - r.uniform(0, .02), b - .009, lambda X, Y, d=d, sx=sx, sy=sy, m_=m_: Zw(X, Y) + .020 + d * .7 + sx * (X + 1.1) + sy * (Y - m_) + .035 * ss(-32.6, -33.6, Y), "patio", cw, .026, r, cr=WX)
    return zd, zpa
def shoulder(m, a, b, zf, side, w=.17):
    """strip of bare earth between slab and lawn: leans on the slab edge, runs out under the grass. side = unit vector away from the slab"""
    a, b, o = np.array(a, float), np.array(b, float), np.array(side, float); n = max(6, int(np.linalg.norm(b - a) / .05)); t = np.linspace(0, 1, n)[:, None]; L = a + (b - a) * t; k = noise2(L[:, 0] * 3 + o[0], L[:, 1] * 3, 3, 33); k2 = noise2(L[:, 0] * 11, L[:, 1] * 11 + o[1], 2, 34); R_ = []; C_ = []
    for q, (f, up) in enumerate(((-.035, 0), (.012, .3), (.05, .55), (.55, .9), (1.25, 1.))):
        p = L + o * (np.maximum(w * f, -.01 if q else -.03)[..., None] if np.ndim(f) else (w * f * (.6 + .9 * k))[:, None]); z1 = zf(L[:, 0] - o[0] * .03, L[:, 1] - o[1] * .03) - .004 - .020 * k; z2 = Zw(p[:, 0], p[:, 1]) - .004; z = z1 * (1 - up) + z2 * up + .012 * (k2 - .5) * (q > 0) - (.02 if q == 4 else 0); R_.append(np.c_[p, z]); C_.append(np.array([.36, .42, .44]) * (.62 + .5 * k2)[:, None] * (1 - .25 * k[:, None]))
    extr(m, np.array(R_), "soil", (1, 1, 1), np.array(C_), smooth=True, uvs=np.array(R_)[..., :2], out=(0, 0, 1))
def bed(m, poly, h=.07, res=.045):
    """planted bed: heaped bark mulch, crumbs over the edge"""
    q = np.array(poly, float); lo, hi = q.min(0) - .1, q.max(0) + .1; nx, ny = [max(4, int(v / res)) for v in hi - lo]; X, Y = np.meshgrid(np.linspace(lo[0], hi[0], nx), np.linspace(lo[1], hi[1], ny)); ins = Path(q).contains_points(np.stack([X.ravel(), Y.ravel()], 1)).reshape(X.shape); d = dist_poly(X, Y, list(map(tuple, q)) + [tuple(q[0])]) * np.where(ins, 1, -1); d = d + (noise2(X * 5, Y * 5, 3, 5) - .5) * .16; Z = Zw(X, Y) - .035 + (h + .02) * ss(-.02, .22, d) + .035 * (noise2(X * 9, Y * 9, 3, 6) - .5) * ss(-.05, .1, d); C_ = np.array([.85, .80, .75]) * (.72 + .55 * noise2(X * 2.2, Y * 2.2, 3, 7))[..., None]; Q = np.stack([X, Y, Z], -1); c4 = lambda V: np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, V.shape[-1]); du, dv = np.gradient(Q, axis=1), np.gradient(Q, axis=0); n = np.cross(du, dv); n /= np.linalg.norm(n, axis=2, keepdims=True); k = c4(d[..., None])[..., 0].max(1) > -.03; m.quads(c4(Q)[k], "mulch", c4(C_)[k], c4(n)[k], c4(Q[..., :2])[k])
    r = m.np; n_ = int((hi - lo).prod() * 420); p = r.uniform(lo, hi, (n_, 2)); dd = dist_poly(p[:, 0], p[:, 1], list(map(tuple, q)) + [tuple(q[0])]) * np.where(Path(q).contains_points(p), 1, -1); p = p[(dd > -.16) & (dd < .30) | (r.random(n_) < .35) & (dd > 0)]; z = Zw(p[:, 0], p[:, 1]) - .015 + (h + .01) * ss(-.02, .22, dist_poly(p[:, 0], p[:, 1], list(map(tuple, q)) + [tuple(q[0])]) * np.where(Path(q).contains_points(p), 1, -1)); B = []
    ix = np.clip(((p - lo) / (hi - lo) * [nx - 1, ny - 1]), 0, [nx - 1.001, ny - 1.001]); i0 = ix.astype(int); f_ = ix - i0; zb = sum(Z[i0[:, 1] + b, i0[:, 0] + a] * (f_[:, 0] if a else 1 - f_[:, 0]) * (f_[:, 1] if b else 1 - f_[:, 1]) for a in (0, 1) for b in (0, 1)); z = np.maximum(zb, Zw(p[:, 0], p[:, 1])) - .003       # chips lie on the heap
    for (x, y), zz in zip(p, z):                                                    # loose bark chips
        L, w = r.lognormal(-4.55, .42), r.uniform(.003, .0075)
        with m.at(M=trans(x, y, zz + .006) @ rotz(r.uniform(0, 6.3)) @ rotx(r.normal(0, .5)) @ roty(r.normal(0, .35))): m.bx(-L, L, -w, w, -.002, .002, "rawwood", np.array([.125, .080, .052]) * r.uniform(.45, 1.5), .001, "x")
# ---------------------------------------------------------------- fence of old grey boards
def boards(m, a, b, h=1.62, gate=None, back=False, lean=.0):
    """board fence from a to b (world xy), posts and rails on the far side, each board cut from another plank of the scan"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); ang = math.atan2(b[1] - a[1], b[0] - a[0]); r = m.np; g = lambda s: Zw(a[0] + math.cos(ang) * s, a[1] + math.sin(ang) * s); x = 0.; gc = lambda: np.array([.95, .90, .82]) * r.uniform(.62, 1.05) * np.array([r.uniform(.97, 1.06), 1, r.uniform(.92, 1.02)])
    with m.at(M=trans(a[0], a[1], 0) @ rotz(ang)):
        while x < L - .05:
            w = min(r.normal(.139, .003), L - x); z0 = float(g(x + w / 2)) + r.uniform(.02, .07); H = h + r.normal(0, .010) - (r.uniform(.03, .2) if r.random() < .03 else 0); c = gc(); pk = int(r.integers(5)); v0 = r.uniform(0, 5); wr = r.normal(0, .006); K = 7; zz = np.linspace(0, 1, K); bow = r.normal(0, .008) * np.sin(zz * math.pi) + r.normal(0, .004) * zz; tl = r.normal(0, .004); ex = .032; cut = [(0, 0), (w, 0), (w, H - ex), (w - ex, H), (ex, H), (0, H - ex)]
            xl, xr = 0 * zz + tl * zz, w - .004 + 0 * zz + tl * zz; Zs = z0 + zz * (H - ex); U = lambda q: (pk + .05 + .90 * q) / 5
            y0 = -.010 + bow; fr = np.array([np.stack([xl + x, y0 + wr, Zs], 1), np.stack([(xl + xr) / 2 + x, y0 - abs(wr) * .3, Zs], 1), np.stack([xr + x, y0 - wr, Zs], 1)]); vv = zz * (H - ex) + v0
            for s, o in ((0., (0, -1, 0)), (.018, (0, 1, 0))): extr(m, fr + [0, s, 0], "plank", c, smooth=True, uvs=np.array([np.stack([np.full(K, U(q)), vv], 1) for q in (0, .5, 1)]), out=o)
            for X_, o in ((fr[0], (-1, 0, 0)), (fr[2], (1, 0, 0))): extr(m, np.stack([X_, X_ + [0, .018, 0]]), "plank", c * .7, uvs=np.array([np.stack([np.full(K, U(q)), vv], 1) for q in (0, .1)]), out=o)
            t0, t1 = fr[0][-1], fr[2][-1]; q = [t0, t1, t1 + [-ex, 0, ex], t0 + [ex, 0, ex]]; uq = [(U(0), vv[-1]), (U(1), vv[-1]), (U(.77), vv[-1] + ex), (U(.23), vv[-1] + ex)]; m.quads([q], "plank", c, uv=[uq], out=(0, -1, 0)); m.quads([[p + A(0, .018, 0) for p in q]], "plank", c, uv=[uq], out=(0, 1, 0)); m.quads([[q[3], q[2], q[2] + A(0, .018, 0), q[3] + A(0, .018, 0)], [q[2], q[1], q[1] + A(0, .018, 0), q[2] + A(0, .018, 0)], [q[0], q[3], q[3] + A(0, .018, 0), q[0] + A(0, .018, 0)]], "plank", c * 1.05, uv=[uq] * 3, out=[(0, 0, 1), (1, 0, 1), (-1, 0, 1)])
            for zr in (.30, 1.18): [screw(m, x + w * f, float(y0[3]) - .0005, z0 + zr + r.normal(0, .006), .0045, "iron", (.30, .16, .09)) for f in (.28, .72)] if r.random() < .93 else 0
            x += w + r.uniform(.001, .010)
        n = max(1, round(L / 2.35))
        for i in range(n + 1): s = L * i / n; z = float(g(s)); m.bx(s - .045, s + .045, .055, .145, z - .3, z + h - .02 + r.uniform(-.03, .08), "rawwood", (.200, .182, .152), .006, "z")
        for i in range(n):
            for zr in (.33, 1.21): s0, s1 = L * i / n, L * (i + 1) / n; m.beam((s0, .034, float(g(s0)) + zr), (s1, .034, float(g(s1)) + zr + r.normal(0, .008)), .044, .085, "rawwood", tone((.205, .187, .157), r.uniform(.75, 1.1)))
def fences():
    boards(F, (-5.42, -41.0), (-7.42, -41.0)); boards(F, (-10.62, -40.9), (-12.85, -40.9)); boards(F, (10.85, -38.2), (3.42, -38.2)); boards(F, (-12.85, -33.6), (-12.85, -50.5)); boards(F, (10.85, -50.5), (10.85, -38.2)); boards(F, (-12.85, -50.5), (10.85, -50.5))
    # double gate across the drive, one leaf standing open
    a = math.radians(-68); boards(F, (-7.50, -41.05), (-7.50 + -1.52 * math.cos(a), -41.05 + 1.52 * math.sin(a)), 1.50); boards(F, (-10.52, -41.0), (-9.02, -41.12), 1.50)
# ---------------------------------------------------------------- hose, bins, lines
def spline(p, n):
    """smooth line through the points (Catmull-Rom), n steps per piece"""
    p = np.array(p, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); t = np.linspace(0, 1, n, endpoint=False)[:, None]; o = [.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t ** 2 + (3 * b - a - 3 * c + d) * t ** 3) for a, b, c, d in zip(p, p[1:], p[2:], p[3:])]; return np.vstack(o + [p[-2:-1]])
def hose():
    r = random.Random(3); g = (.030, .092, .055); p0 = wld(W2 + .124, 1.46); pts = [tuple(v) for v in spline([(p0[0], p0[1], ZG + .442), (p0[0], p0[1], ZG + .405), (p0[0] - .012, p0[1] + .008, ZG + .32), (p0[0] - .045, p0[1] + .03, ZG + .16), (p0[0] - .10, p0[1] + .10, ZG + .035)], 8)]; way = [(-5.62, -37.1), (-5.95, -36.6), (-6.35, -36.75), (-6.55, -36.25), (-6.2, -35.8), (-5.9, -35.0), (-6.1, -34.2), (-5.6, -33.4), (-4.9, -33.2), (-4.0, -33.45), (-3.1, -33.1), (-2.6, -32.4), (-2.75, -31.7), (-2.3, -31.2)]
    q = spline(way, 15); z = Zw(q[:, 0], q[:, 1]) + .018 + .012 * (noise2(q[:, 0] * 6, q[:, 1] * 6, 2) - .3); T.tube(pts + [tuple(v) for v in np.c_[q, z]], .0098, "hose", g, 9)
    c = np.array([-6.35, -37.55]); t_ = np.linspace(0, 6.28 * 5.3, 260); R_ = .26 + .035 * np.sin(t_ * 1.7) + .02 * np.sin(t_ * .37); L_ = np.c_[c[0] + R_ * np.cos(t_), c[1] + R_ * .88 * np.sin(t_), Zw(c[0], c[1]) + .016 + .0030 * t_ + .008 * np.sin(t_ * 2.3)]; T.tube(L_, .0098, "hose", g, 9)
    e = q[-1]; d = np.array([.25, .97]); T.tube([(e[0], e[1], float(z[-1])), (e[0] + d[0] * .04, e[1] + d[1] * .04, float(z[-1]))], .0125, "oldbrass", (.7, .55, .3), 10); X, Y = e + d * .13; Z0 = float(Zw(X, Y))                    # small ring sprinkler
    T.tube([(X + .085 * math.cos(t), Y + .085 * math.sin(t), Z0 + .035) for t in np.linspace(0, 6.283, 26)], .010, "enamel", (.45, .10, .06), 8); T.tube([(e[0] + d[0] * .03, e[1] + d[1] * .03, Z0 + .03), (X, Y, Z0 + .035)], .009, "enamel", (.45, .10, .06), 8); [T.tube([(X, Y, Z0 + .035), (X + .15 * math.cos(t), Y + .15 * math.sin(t), Z0 + .005)], .004, "galv", (.4, .4, .38), 6) for t in (.6, 2.7, 4.8)]
# the lawn chair
def lawnchair(M, add, say, name="lawnchair"):
    """folding lawn chair of the fifties: bent aluminium tube, woven plastic webbing, sagging, one strap torn. x across, sitter looks to -y"""
    m = MB(41); r = np.random.default_rng(12); AL = (.70, .71, .72); R = .0125
    def bend(p, q=.055, k=7):
        p = [np.array(a, float) for a in p]; o = [p[0]]
        for a, b, c in zip(p, p[1:], p[2:]): u, v = (a - b) / np.linalg.norm(a - b), (c - b) / np.linalg.norm(c - b); o += [(1 - t) ** 2 * (b + u * q) + 2 * t * (1 - t) * b + t * t * (b + v * q) for t in np.linspace(0, 1, k)]
        return o + [p[-1]]
    seat = lambda y: .385 - (y + .20) * .115; back = lambda t: (.205 + .20 * t, .345 + .53 * t)             # height of the seat plane, line of the back
    def strap(P, col, w):
        """P (K, 7, 3) = middle of the band: woven plastic, 1.2 mm thick, closed on all sides"""
        K, V = P.shape[:2]; v = np.linspace(-1, 1, V); n = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-12); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, V // 2], axis=0), axis=1))]
        f = fbm(P.reshape(-1, 3) * 16, 3, 5).reshape(K, V); line = 1 - .20 * (np.abs(np.abs(v) - .62) < .12); c = np.asarray(col) * ((.80 + .36 * f) * line)[..., None]; c = c * (1 - .22 * ss(.55, .8, f)[..., None] * [.6, .8, 1.]); q4 = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], 2).reshape(-1, 4, A.shape[-1]); uv = np.stack(np.broadcast_arrays(L[:, None], v[None] * w / 2), -1); h = .0006
        for sg in (1, -1): m.quads(q4(P + n * h * sg), "cloth", q4(c) * (1 if sg > 0 else .9), q4(n * sg), q4(uv))
        for e in (0, V - 1): A = P[:, e]; N = n[:, e]; o = np.cross(N, np.gradient(A, axis=0)); o *= np.sign((o * (A - P[:, V // 2])).sum(1, keepdims=True)); m.quads(np.stack([A[:-1] + N[:-1] * h, A[1:] + N[1:] * h, A[1:] - N[1:] * h, A[:-1] - N[:-1] * h], 1), "cloth", np.asarray(col) * .8, out=o[:-1])
        for e, k in ((0, 1), (K - 1, K - 2)): A = P[e]; N = n[e]; m.quads(np.stack([A[:-1] + N[:-1] * h, A[1:] + N[1:] * h, A[1:] - N[1:] * h, A[:-1] - N[:-1] * h], 1), "cloth", np.asarray(col) * .8, out=A[0] - P[k][0])
    def web(org, e1, e2, n, ax, by, la, lb, depth, torn=None, w=.054, A_=.0017, Rw=.0150):
        """a woven sheet between four tubes: a from -ax to ax along e1, b from by[0] to by[1] along e2. Every band follows the sag over its whole width, goes over and under with room for its thickness, and lies round the tube at both ends"""
        org, e1, e2, n = (np.asarray(q, float) for q in (org, e1, e2, n)); bm, bh = (by[0] + by[1]) / 2, (by[1] - by[0]) / 2; pa, pb = la[1] - la[0], lb[1] - lb[0]; sq = lambda c: np.tanh(3.5 * c) / math.tanh(3.5); v = np.linspace(-1, 1, 7); PT = lambda a, b, z: org + e1 * np.asarray(a)[..., None] + e2 * np.asarray(b)[..., None] + n * np.asarray(z)[..., None]
        lift = lambda a, b: Rw - depth * np.clip(1 - (a / ax) ** 2, 0, 1) ** 1.5 * np.clip(1 - ((b - bm) / bh) ** 2, 0, 1) ** 1.5
        th = np.linspace(0, math.pi * .97, 13)[1:]; aw = np.r_[Rw * np.sin(th), Rw * math.sin(th[-1]) - np.array([.008, .017, .026])]; zw = np.r_[Rw * np.cos(th), np.full(3, Rw * math.cos(th[-1])) + [0, .0004, .0012]]           # round the tube and back underneath
        def band(c, lo, hi, wave, along, col, fall=None):
            t = np.linspace(lo, hi, 72); z = wave(t) * ss(.003, .022, np.minimum(np.abs(t - lo) if fall is None or fall > 0 else 1., np.abs(hi - t) if fall is None or fall < 0 else 1.)); T_ = [(t, z, True)]
            tt = np.r_[lo - aw[::-1], t, hi + aw]; zz = np.r_[zw[::-1] - Rw, z, zw - Rw]
            if fall is not None:                                                 # torn: the free end bends down through the gap
                ph = np.linspace(0, 1.45, 10)[1:]; da = np.r_[.016 * np.sin(ph), .016 * math.sin(1.45) + np.arange(1, 5) * .0075 * math.cos(1.45)]; dz = -np.r_[.016 * (1 - np.cos(ph)), .016 * (1 - math.cos(1.45)) + np.arange(1, 5) * .0075 * math.sin(1.45)]
                tt = np.r_[lo - aw[::-1], t, hi + da] if fall > 0 else np.r_[(lo - da)[::-1], t, hi + aw]; zz = np.r_[zw[::-1] - Rw, z, z[-1] + dz] if fall > 0 else np.r_[(z[0] + dz)[::-1], z, zw - Rw]
            ac = c + v[None] * w / 2 + 0 * tt[:, None]; tc = tt[:, None] + 0 * v[None]; a, b = (ac, tc) if along == "b" else (tc, ac); strap(PT(a, b, lift(a, b) + zz[:, None] - .0003 * v[None] ** 4), col, w)
        for i, x in enumerate(la): band(x + r.normal(0, .0015), by[0], by[1], lambda t: (-1) ** i * A_ * sq(np.cos(math.pi * (t - lb[0]) / pb)), "b", WH_)
        for j, y in enumerate(lb):
            wv = lambda t: -(-1) ** j * A_ * sq(np.cos(math.pi * (t - la[0]) / pa)); c = y + r.normal(0, .0015)
            if j == torn: band(c, -ax, -.031, wv, "a", GR, 1); band(c, .030, ax, wv, "a", GR, -1)
            else: band(c, -ax, ax, wv, "a", GR)
    GR, WH_ = (.075, .175, .110), (.60, .585, .50); X = .262
    with m.at(M=M):
        T_ = lambda p, q=.055, c=AL: m.tube(bend(p, q), R, "galv", c, 14)
        T_([(-X, .235, seat(.235)), (-X, -.215, seat(-.215)), (X, -.215, seat(-.215)), (X, .235, seat(.235))]); m.tube([(-X, .215, seat(.215)), (X, .215, seat(.215))], R * .9, "galv", AL, 12)
        b0, b1 = back(-.12), back(1.); T_([(-X + .004, *b0), (-X + .004, *b1), (X - .004, *b1), (X - .004, *b0)], .045); q0 = back(.07); m.tube([(-X, *q0), (X, *q0)], R * .9, "galv", AL, 12)
        def leg(x, y0, y1):                                                          # the tube goes on 2 cm past its rivet, so the rivet sits in the tube and not at its end
            p, q = np.array([y0, seat(y0)]), np.array([y1, .013]); u = (p - q) / np.linalg.norm(p - q) * .020; T_([(-x, *(p + u)), (-x, *q), (x, *q), (x, *(p + u))])
        leg(.281, .15, -.27); leg(.294, -.13, .37)
        for s_ in (-1, 1):
            m.tube([(s_ * .2824, -.2023, seat(-.205) - .018), (s_ * .290, -.235, .585)], R * .85, "galv", AL, 12); yb, zb = back(.52); m.bx(s_ * .294 - .024, s_ * .294 + .024, -.275, yb + .02, .587, .606, "smooth", (.60, .59, .54), .008); m.tube([(s_ * .272, yb, zb), (s_ * .300, yb, .59)], .006, "galv", AL, 8)
            for y, z, xa, xb in ((.0370, .2555, .272, .3062), (.15, seat(.15), .262, .2932), (-.13, seat(-.13), .262, .3062), (-.205, seat(-.205), .262, .2952)):      # rivets: from tube to tube, the head lies on the outer one
                m.tube([(s_ * xa, y, z), (s_ * xb, y, z)], .0032, "galv", (.55, .55, .55), 10); m.lathe([(.0072, 0), (.0068, .0016), (.004, .0030), (0, .0034)], "galv", (.55, .55, .55), 14, s_ * xb, y, z, axis="x" if s_ > 0 else "-x")
                if xb > .3 and xa < .27: m.tube([(s_ * .272, y, z), (s_ * .284, y, z)], .0062, "galv", (.62, .62, .62), 12)
        lx = [-.186, -.062, .062, .186]; k_ = math.hypot(1, .115); e2 = np.array([0, 1, -.115]) / k_; web((0, 0, seat(0)), (1, 0, 0), e2, (0, .115 / k_, 1 / k_), X, (-.215 * k_, .215 * k_), lx, [q * k_ for q in (-.150, -.076, -.002, .072, .146)], .030, torn=1)
        d = np.array(back(1.)) - np.array(back(0.)); H = np.linalg.norm(d); d = d / H; web((0, *back(0.)), (1, 0, 0), (0, *d), (0, -d[1], d[0]), X - .004, (.07 * H, H), lx, [.0925 + .083 * k for k in range(6)], .022)
    say("lawn chair", m.tris()); add(name, m, ue_col=1)
CANR = lambda d: float(min(d[0], d[1])) / 2 * .955 + .001      # the painted number sits on the ribs of the bin
def leaves(zd, zpa):
    r = LIT.np; from mathutils.bvhtree import BVHTree; from mathutils import Vector; V = np.concatenate([q[0].reshape(-1, 3) for q in P.q + P.t]); k = 0; F_ = []
    for q in P.q + P.t: n, c = q[0].shape[:2]; F_ += (np.arange(n * c).reshape(n, c) + k).tolist(); k += n * c
    T_ = BVHTree.FromPolygons(V.tolist(), F_)
    def GR(x, y):
        """what a leaf lies on: paving, earth and mulch where they are, else the mown grass, 1 cm over the soil"""
        o = Zw(x, y) + .010
        for i, (a, b) in enumerate(zip(x, y)):
            h = T_.ray_cast(Vector((a, b, 3.)), Vector((0, 0, -1)))[0]
            if h is not None and h.z > o[i] - .030: o[i] = h.z
        return o
    def on(n, fx, fy, zf, size=(.03, .07), flat=.4): x, y = fx(n), fy(n); litter(LIT, np.stack([x, y, zf(x, y) + .004], 1), size, flat=flat, ground=GR)
    U = r.uniform; on(46, lambda n: U(-1.5, 3.3, n), lambda n: -36 + .03 + r.exponential(.09, n), zpa); on(30, lambda n: U(-1.5, 3.3, n), lambda n: U(-35.9, -33.6, n), zpa); on(60, lambda n: DR[0] + r.exponential(.09, n) + .02, lambda n: U(-41, -30, n), zd); on(50, lambda n: DR[2] - r.exponential(.09, n) - .02, lambda n: U(-41, -30, n), zd); on(50, lambda n: U(DR[0], DR[2], n), lambda n: U(-41, -30, n), zd)
    on(120, lambda n: U(-10.3, -7.6, n), lambda n: -41 + r.exponential(.25, n), zd); zl = lambda x, y: Zw(x, y) + .035; on(260, lambda n: U(-12.6, 10.6, n), lambda n: U(-36, -29.8, n), zl, (.035, .08), .45); on(140, lambda n: r.normal(-4.6, 1.6, n), lambda n: r.normal(-32, 1.3, n), zl, (.03, .07), .45); on(90, lambda n: -5.45 - r.exponential(.18, n), lambda n: U(-43, -36, n), lambda x, y: Zw(x, y) + .01, (.035, .08), .7)
def build(put, add, text, MT, say):
    import bpy, bring, uemat as U; from mathutils import Matrix
    MT["plank"] = U.tile("STREET_grey_fence_plank", "wood_planks_grey", size=1., tint=(2.3, 2.15, 1.95), var=.0); MT["soil"] = U.tile("STREET_dry_soil", "brown_mud_leaves_01", size=1.3, tint=(1.0, .95, .88), var=.0); MT["hose"] = U.flat("STREET_garden_hose_rubber", (1, 1, 1), .38, 0., 0.)
    global ZD; zd, zpa = paving(); ZD = zd; bed(P, [(-5.42, -36.02), (-1.62, -36.02), (-1.66, -35.35), (-2.3, -35.12), (-3.3, -35.18), (-4.3, -35.02), (-5.2, -35.12), (-5.62, -35.45)]); bed(P, [(-4.6 + .62 * math.cos(t) * (1 + .08 * math.sin(3 * t)), -31.6 + .55 * math.sin(t)) for t in np.arange(0, 6.28, .35)], .05); [shoulder(P, (x, -41.1), (x, -29.62), zd, (sd, 0)) for x, sd in ((DR[0], -1), (DR[2], 1))]; zk = lambda X, Y: Zw(X, Y) + .020 + .035 * ss(-32.6, -33.6, np.asarray(Y)); shoulder(P, (PA[2], -36), (PA[2], PA[3]), zpa, (1, 0)); shoulder(P, (WK[2], PA[3]), (PA[2], PA[3]), zpa, (0, 1)); [shoulder(P, (x, PA[3]), (x, -29.62), zk, (sd, 0), .12) for x, sd in ((WK[0], -1), (WK[2], 1))]
    fences(); hose(); leaves(zd, zpa)
    # the ball, a rolled newspaper, meter side things
    import real; T.merge(real.ball(), trans(-3.35, -32.55, float(Zw(-3.35, -32.55)) - .001))
    T.merge(real.roll(7, .335), trans(-1.95, -30.5, float(Zw(-1.95, -30.5)) + .033) @ rotz(.7) @ trans(-.17, 0, 0) @ rotx(2.2))
    [P.lathe([(0, .004), (r_ * .6, .007), (r_, 0)], "soil", (.8, .75, .7), 24, x_, y_, z_) for x_, y_, r_, z_ in ((-1. - __import__("house1").DX - __import__("house1").DW / 2 - .26, -35.70, .132, -.275 + .235), (3.06, -34.4, .155, -.283 + .28))]
    text(F, []); add("paving", P, ue_col=1); add("fence", F, ue_col=1); add("bits", T, ue_col=0); add("leaves", LIT, ue_col=0)
    def dims(ms): p = np.concatenate([(lambda a: (me.vertices.foreach_get("co", a), a.reshape(-1, 3))[1])(np.empty(len(me.vertices) * 3, np.float32)) for me in ms]); return p.min(0), p.max(0)
    def prop(key, x, y, rz=0., size=None, dz=0., z=None, tint=None, pre=None, name=None, col=0, tilt=None, k=1.):
        ms = bring.get(key); lo, hi = dims(ms); f = size / float((hi - lo).max()) if size else k; Z0 = float(Zw(x, y)) if z is None else z; M = trans(x, y, Z0 + dz) @ rotz(rz) @ (np.eye(4) if tilt is None else tilt) @ scale(f) @ (np.eye(4) if pre is None else pre) @ trans(-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])
        if tilt is not None: pts = np.concatenate([(lambda a: (me.vertices.foreach_get("co", a), a.reshape(-1, 3))[1])(np.empty(len(me.vertices) * 3, np.float32)) for me in ms]); M = trans(0, 0, Z0 + dz - float((pts @ M[2, :3] + M[2, 3]).min())) @ M
        for i, me in enumerate(ms):
            LAST.append((me, M))
            if tint is not None:
                me = me.copy(); c = me.color_attributes.get("Col") or me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); c.data.foreach_set("color", np.tile(np.array([*tint, 1], np.float32), len(me.loops))); 
                for k in range(len(me.materials)): q = me.materials[k].copy(); q.name = "STREET_tinted_" + key.split(":")[1][:16] + str(k); me.materials[k] = q
            put(f"HH_S5_{name or key.split(':')[1][:20]}_{i}", me, M, ue_col=col)
        return hi - lo
    from house1 import DX as DX_, DW as DW_; POTX = -1. - DX_ - DW_ / 2 - .26; LAST = []
    def onto(x, y, n):
        """height of the highest surface of the last n props at x, y"""
        from mathutils.bvhtree import BVHTree; from mathutils import Vector; z = -9.
        for me, M in LAST[-n:]: v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; h = BVHTree.FromPolygons(v.tolist(), [tuple(p.vertices) for p in me.polygons]).ray_cast(Vector((x, y, 3)), Vector((0, 0, -1)))[0]; z = max(z, h.z if h else -9.)
        return z
    zp = float(zpa(np.array(1.5), np.array(-35.6))); pz = lambda x, y: float(zpa(np.array(x), np.array(y)))
    prop("ph:painted_wooden_bench", 1.62, -35.70, math.pi - .02, z=pz(1.7, -35.6), col=1, k=.72); nb = len(bring.get("ph:painted_wooden_bench")); s1, s2 = onto(1.86, -35.62, nb), onto(1.40, -35.62, nb); say("bench seat", round(s1 - zp, 2), round(s2 - zp, 2)); prop("ph:garden_gloves_01", 1.86, -35.62, 2.2, z=s1, tint=(.62, .50, .46)); prop("ph:seeding_tray_01", 1.40, -35.62, .12, z=s2); prop("ph:folding_wooden_stool", 2.85, -35.5, .4, z=pz(2.8, -35.5)); prop("ph:watering_can_metal_01", .62, -35.62, 2.4, z=pz(.6, -35.6)); prop("ph:planter_pot_clay", POTX, -35.70, .3, .34, z=pz(POTX, -35.7), name="pot_a"); prop("ph:planter_pot_clay", 3.06, -34.4, 1.9, .40, z=pz(3.0, -34.4), name="pot_b"); prop("ph:planter_pot_clay", .30, -35.76, 2.9, .25, z=pz(.3, -35.7), name="pot_c"); prop("ph:planter_pot_clay", .315, -35.75, 1.9, .25, z=pz(.3, -35.7), dz=.045, name="pot_d"); prop("ph:planter_pot_clay", .30, -35.755, .9, .25, z=pz(.3, -35.7), dz=.09, name="pot_e"); prop("ph:wooden_broom", 3.26, -35.8008, .15, z=pz(3.26, -35.8), tilt=rotx(.12)); prop("ph:potted_plant_04", 2.85, -35.5, .4, z=pz(2.8, -35.5) + .44); prop("ph:rubber_boots", .02, -35.70, 2.95, None, z=pz(0, -35.7), tint=(.10, .15, .09)) if False else None
    d = prop("ph:metal_trash_can", -6.35, -39.2, 1.62, col=1); NB = MB(26); say("can", np.round(d, 3))
    from mathutils.bvhtree import BVHTree; from mathutils import Vector; TR_ = [BVHTree.FromPolygons((np.array([q.co[:] for q in me.vertices]) @ M[:3, :3].T + M[:3, 3]).tolist(), [tuple(q.vertices) for q in me.polygons]) for me, M in LAST[-len(bring.get("ph:metal_trash_can")):]]
    BX, BY = -6.35 + math.cos(1.62) * .565, -39.2 + math.sin(1.62) * .565; z0 = float(Zw(-6.35, -39.2)) + .40        # the model is a pair of bins: the number is on the one nearer the street
    for i, (c, q, z_) in enumerate((("1", -.27, .004), ("5", .02, -.006), ("5", .36, .002))):                # house number brushed on the bin, each digit on the outer ribs
        a = math.pi / 2 - .12 + q; v = np.array([math.cos(a), math.sin(a), 0]); w = np.array([-v[1], v[0], 0]); rr = [.6 - h[3] for s_ in (-.03, 0, .03) for dz in (-.05, 0, .05) for t in TR_ for h in [t.ray_cast(Vector(np.array([BX, BY, z0 + dz]) + v * .6 + w * s_), Vector(-v))] if h[0]]; R_ = max(rr) if rr else .25; say("bin number radius", round(R_, 3)); text(NB, [(trans(BX, BY, z0) @ rotz(math.pi - .12 + q) @ rotx(.02 * (i - 1)) @ trans(0, -R_ + .0004, 0) @ np.diag([1, .12, 1, 1]), c, 0, 0, z_, .150, (.40, .395, .36), "smooth")], shear=0.)
    add("cannumber", NB, ue_col=0); prop("ph:wooden_ladder", -6.15, -43.0, 1.2, col=1); prop("ph:trashbag", -6.75, -40.35, .8); prop("ph:cardboard_box_01", -6.1, -40.45, 1.35); prop("ph:wooden_crate_01", -5.85, -38.35, 1.6, tint=(.30, .36, .37))
    lawnchair(trans(1.75, -31.95, float(Zw(1.75, -31.95)) - .008) @ rotz(math.pi - .42) @ rotx(.012) @ roty(-.02), add, say); prop("ov:c0e5f00e1f3f47d2b19088ced9b85932", 4.35, -38.05 + .32, 0., 1.74, dz=-.02, tilt=rotx(-.13), pre=rotz(math.pi / 2)) 
    say("garden done")
