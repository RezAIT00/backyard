"""kit for parked cars that hold up at 1 m (numpy only, so gl.py can show it without Blender). Local frame as in car1.py: nose to -y, up +z, tyres on z = 0, right-hand (passenger) side is -x.
Car(seed, wheels, R, paint, ...): .paint() skin with gaps, dust, mud, rust, dents; cut() saws real door, bonnet and boot gaps into a one-piece body; wheel() tyre with tread, ribs, load and cover; lens() ribbed lamp glass; plate(), wiper(), aerial()"""
from base import *; import glbcar as GC
nrm = GC.nrm; q4 = lambda a, b: np.stack([a[:, 0], a[:, 1], b[:, 1], b[:, 0]], 1); DUST, RUST = np.array([.40, .345, .265]), np.array([.17, .075, .032]); PI2 = 2 * math.pi
def rounded(pts, r=.05, n=7):
    """closed outline (k,2) or (k,3: own radius) with round corners -> dense points"""
    P = np.asarray([q[:2] for q in pts], float); rr = [q[2] if len(q) > 2 else r for q in pts]; out = []
    for i in range(len(P)):
        a, b, c = P[i - 1], P[i], P[(i + 1) % len(P)]; la, lc = np.linalg.norm(a - b), np.linalg.norm(c - b); q = min(rr[i], la * .49, lc * .49); s, e = b + (a - b) / la * q, b + (c - b) / lc * q; t = np.linspace(0, 1, n)[:, None]; out.append((1 - t) ** 2 * s + 2 * t * (1 - t) * b + t * t * e)
    return np.concatenate(out)
def sdist(q, L):
    """distance of the points q (...,2) to the closed line L, minus inside"""
    s = q.shape[:-1]; q = q.reshape(-1, 2); a, b = L, np.roll(L, -1, 0); d = b - a; dd = np.maximum((d * d).sum(1), 1e-12); out = np.empty(len(q))
    for i in range(0, len(q), 20000):
        w = q[i:i + 20000, None] - a[None]; t = np.clip((w * d).sum(2) / dd, 0, 1); e = w - t[..., None] * d; m = np.sqrt((e * e).sum(2).min(1)); y = q[i:i + 20000, 1, None]; x = q[i:i + 20000, 0, None]; c = (a[:, 1] > y) != (b[:, 1] > y); xi = a[:, 0] + (y - a[:, 1]) * d[:, 0] / np.where(np.abs(d[:, 1]) < 1e-12, 1e-12, d[:, 1]); ins = (c & (x < xi)).sum(1) % 2 == 1; out[i:i + 20000] = np.where(ins, -m, m)
    return out.reshape(s)
def clip(p, n, u, f):
    """the part of the triangles where f (T,3) > 0"""
    s = f > 0; k = s.sum(1); out = [[x[k == 3]] for x in (p, n, u)]
    for w in (1, 2):
        z = np.nonzero(k == w)[0]
        if not len(z): continue
        one = np.argmax(s[z], 1) if w == 1 else np.argmin(s[z], 1); ix = (np.arange(3)[None] + one[:, None]) % 3; X = [x[z[:, None], ix] for x in (p, n, u)]; F = f[z[:, None], ix]; ta, tb = [(F[:, 0] / (F[:, 0] - F[:, j]))[:, None] for j in (1, 2)]
        for o, x in zip(out, X):
            a, b = x[:, 0] + (x[:, 1] - x[:, 0]) * ta, x[:, 0] + (x[:, 2] - x[:, 0]) * tb
            if w == 1: o.append(np.stack([x[:, 0], a, b], 1))
            else: o += [np.stack([a, x[:, 1], x[:, 2]], 1), np.stack([a, x[:, 2], b], 1)]
    p, n, u = [np.concatenate(o) for o in out]; ar = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1); k = ar > 1e-10; return p[k], nrm(n[k]), u[k]
def cut(p, n, u, loops, g=.0022, L=.034):
    """loops = [(name, outline (k,2), axes (1,2) side view / (0,1) from above, sel(middle (T,3), normal) -> which triangles it may touch)]. Returns [(name, p, n, u)] with a gap of 2 g between the pieces; the rest is called body"""
    def Lf(m):
        d = np.full(m.shape[:-1], 9.)
        for _, O, ax, sel in loops: q = m[..., list(ax)]; lo, hi = O.min(0) - .06, O.max(0) + .06; k = ((q > lo) & (q < hi)).all(-1); d[k] = np.minimum(d[k], np.abs(sdist(q[k], O)))
        return np.clip(.008 + (d - .008) * .6, .008, L)
    p, n, u = GC.tess(p, n, u, Lf, rounds=9, hold=True); out = []
    for name, O, ax, sel in loops:
        k = sel(p.mean(1), nrm(n.mean(1))); f = np.full(p.shape[:2], 1.); f[k] = sdist(p[k][..., list(ax)], O); i = clip(p, n, u, -f - g); p, n, u = clip(p, n, u, f - g); out.append((name, *i))
    return out + [("body", p, n, u)]
def resmooth(p, deg=38):
    """fresh normals from the shape: soft across everything flatter than deg"""
    f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); fn = nrm(f); k = GC.key(p).reshape(-1, 3); iv = np.unique(k, axis=0, return_inverse=True)[1].ravel(); G_ = {}; [G_.setdefault(a, []).append(i // 3) for i, a in enumerate(iv.tolist())]; c = math.cos(math.radians(deg)); o = np.empty((len(iv), 3))
    for i, a in enumerate(iv.tolist()): t = np.array(G_[a]); g = t[fn[t] @ fn[i // 3] > c]; o[i] = f[g].sum(0) if len(g) else fn[i // 3]
    return nrm(o).reshape(p.shape)
def comps(p):
    if not len(p): return []
    """triangle lists of the pieces that hang together"""
    return GC.loose(p.reshape(-1, 3), np.arange(len(p) * 3).reshape(-1, 3))
def roundout(p, t):
    """t = p cut finer: a disc with corners (outline of p, seen along its own axis) becomes round"""
    q = p.reshape(-1, 3); c = (q.min(0) + q.max(0)) / 2; w = np.linalg.svd(q - q.mean(0), full_matrices=False)[2]; a, b = (q - c) @ w[0], (q - c) @ w[1]; r = np.hypot(a, b); R = r.max(); o = r > .955 * R
    if o.sum() < 8: return t
    th = np.unique(np.arctan2(b[o], a[o]).round(3)); th = th[np.r_[True, np.diff(th) > .06]]
    if len(th) < 6 or np.diff(np.r_[th, th[0] + PI2]).max() > 1.2: return t
    e = t - c; A, B = e @ w[0], e @ w[1]; f = np.arctan2(B, A); tt = np.r_[th[-1] - PI2, th, th[0] + PI2]; i = np.clip(np.searchsorted(tt, f) - 1, 0, len(tt) - 2); half = (tt[i + 1] - tt[i]) / 2; k = np.cos(f - tt[i] - half) / np.cos(half); k = 1 + (np.clip(k, 1, 1.3) - 1) * ss(.25, .9, np.hypot(A, B) / R)
    return c + (A * k)[..., None] * w[0] + (B * k)[..., None] * w[1] + ((e @ w[2])[..., None]) * w[2]
def boxuv(p, n): a = np.abs(n.mean(1)); ax = a.argmax(1); u = np.where((ax == 0)[:, None], p[..., 1], p[..., 0]); v = np.where((ax == 2)[:, None], p[..., 1], p[..., 2]); return np.stack([u + .31 * ax[:, None], v], -1)
def c4(V): return np.stack([V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]], 2).reshape(-1, 4, V.shape[-1])
def ray(p, o, ax):
    """where the line through o along axis ax meets the triangles p"""
    i, j = [k for k in range(3) if k != ax]; a, b, d = p[:, 0], p[:, 1], p[:, 2]; D = (b[:, j] - d[:, j]) * (a[:, i] - d[:, i]) + (d[:, i] - b[:, i]) * (a[:, j] - d[:, j]); D = np.where(abs(D) < 1e-12, 1e-12, D)
    l = ((b[:, j] - d[:, j]) * (o[i] - d[:, i]) + (d[:, i] - b[:, i]) * (o[j] - d[:, j])) / D; m = ((d[:, j] - a[:, j]) * (o[i] - d[:, i]) + (a[:, i] - d[:, i]) * (o[j] - d[:, j])) / D; k = (l >= -1e-6) & (m >= -1e-6) & (l + m <= 1 + 1e-6); return (l * a[:, ax] + m * b[:, ax] + (1 - l - m) * d[:, ax])[k]
class Car:
    def __init__(s, seed, WH, R, paint, two=None, dust=1., mud=1., rust=1., arch=.40, wave=.004, xside=.7):
        s.m, s.G, s.L = MB(seed), MB(seed + 1), MB(seed + 2); s.r = np.random.default_rng(seed); s.WH, s.R, s.PAINT, s.two = WH, R, np.array(paint, float), two; s.kd, s.km, s.kr, s.arch, s.wave, s.xs, s.seed = dust, mud, rust, arch, wave, xside, seed; s.dents, s.chips, s.fine, s.top, s.ws = [], [], [], [], None; s.lips = np.zeros((0, 3)); s.dz = np.zeros(4); s.beltz = 9.
    def lip(s, p):
        """remembers the open edges round the wheels: there dust and rust sit"""
        E = GC.rim(p, np.zeros_like(p) + [0, 0, 1.])[0]
        if not len(E): return
        L = np.linalg.norm(E[:, 1] - E[:, 0], axis=1); e = np.concatenate([E[:, 0] + (E[:, 1] - E[:, 0]) * t for t in np.linspace(0, 1, 9)]); k = np.zeros(len(e), bool)
        for wx, wy in s.WH: d = np.hypot(e[:, 1] - wy, e[:, 2] - s.R); k |= (d < s.R + .13) & (d > s.R - .05) & (np.sign(e[:, 0]) == np.sign(wx)) & (np.abs(e[:, 0]) > s.xs) & (e[:, 2] > .24)
        s.lips = np.concatenate([s.lips, e[k]])
    def lipd(s, q):
        """distance to those edges (far away: .3)"""
        o = np.full(len(q), .3, np.float32)
        if not len(s.lips): return o
        L = s.lips.astype(np.float32); L = L[np.unique((L / .008).astype(int), axis=0, return_index=True)[1]]; m = np.zeros(len(q), bool)
        for wx, wy in s.WH: m |= (np.hypot(q[:, 1] - wy, q[:, 2] - s.R) < s.R + .25) & (np.sign(q[:, 0]) == np.sign(wx))
        i = np.nonzero(m)[0]
        for a in range(0, len(i), 4000): j = i[a:a + 4000]; o[j] = np.minimum(.3, np.sqrt(((q[j, None].astype(np.float32) - L[None]) ** 2).sum(2).min(1)))
        return o
    def grime(s, p, n):
        """0..1 dust, mud, rust at the points"""
        x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = p.reshape(-1, 3) + s.seed * 3.7; big = fbm(q * 2.1, 3, 5).reshape(x.shape); fine = fbm(q * 13, 3, 6).reshape(x.shape); vf = fbm(q * 55, 2, 7).reshape(x.shape); run = fbm(q * [9, 26, 1.3], 2, 8).reshape(x.shape); up = ss(.35, .95, n[..., 2]); du = .08 + up * (.22 + .42 * big) + .10 * (fine - .5); side = 1 - up
        du = du + side * (ss(1.05, .35, z) * (.10 + .30 * big) + .12 * run * ss(.4, 1., z)); mud = ss(.66, .27, z + (big - .5) * .26 + (vf - .5) * .14 + (fine - .5) * .10) * .80; ru = ss(.60, .70, .55 * big + .30 * fine + .25 * vf - .9 * ss(.24, .50, z) + .06) * (z < .52)
        for wx, wy in s.WH:
            b = y - wy; k = np.exp(-((b - .46) / .26) ** 2) * ss(.85, .30, z + .25 * (fine - .5)) * (np.sign(x) == np.sign(wx)); mud = np.maximum(mud, k * .85)
        d = s.lipd(p.reshape(-1, 3)).reshape(x.shape); du = du + np.exp(-(d / .05) ** 2) * .20; ru = np.maximum(ru, ss(.50, .60, .5 * fine + .42 * vf + .25 * big - 7. * d))
        return np.clip(du * s.kd, 0, .8), np.clip(mud * s.km, 0, .9), np.clip(ru * s.kr, 0, 1)
    def col(s, p, n, base=None, dn=None):
        dn = n if dn is None else dn; du, mud, ru = s.grime(p, dn); fade = ss(.5, 1., dn[..., 2])[..., None]; c = (s.PAINT if s.two is None else s.two(p, n)) if base is None else np.asarray(base, float); c = np.broadcast_to(c, p.shape) * (1 + .20 * fade * min(s.kd, 1.2)); h = np.zeros(p.shape[:-1]); raw = np.zeros(p.shape[:-1])
        for f in s.chips: a, b = f(p); h = np.maximum(h, a); raw = np.maximum(raw, b)
        c = c * (1 - du[..., None] * .62) + DUST * du[..., None] * .62; c = c * (1 - h[..., None]) + np.array([.30, .285, .265]) * h[..., None]; c = c * (1 - mud[..., None]) + DUST * .62 * mud[..., None]; ru = np.maximum(ru, raw)[..., None]; return np.clip(c * (1 - ru) + RUST * ru, 0, 1)
    def bend(s, p, n):
        """dents push the sheet in, and old sheet is never quite flat: the light on it wobbles"""
        for c, d, ax, rad, deep, pw in s.dents:
            c, d = np.array(c, float), nrm(np.array(d, float)); ax = [nrm(np.array(a, float)) for a in ax]; h = lambda q: deep * np.exp(-(sum((((q - c) @ a) / r_) ** 2 for a, r_ in zip(ax, rad))) ** pw) * ss(.30, .10, np.abs((q - c) @ d)); e = 2e-3; h0 = h(p); g = sum(((h(p + a * e) - h(p - a * e)) / (2 * e))[..., None] * a for a in ax); k = ((n @ -d) > .1)[..., None]; p = p + d * h0[..., None] * k; n = nrm(n + g * k * np.sign((n @ -d))[..., None] * 1.0)
        if s.wave:
            q = p.reshape(-1, 3) * 3.1 + s.seed; e = .05; f0 = fbm(q, 2, 21); g = np.stack([fbm(q + np.eye(3)[i] * e, 2, 21) - f0 for i in range(3)], 1) / e; n = nrm(n + s.wave * 3.1 * g.reshape(p.shape))
        return p, n
    def belt(s, e, down):
        """edges of a loose panel that stay where the model has them: the top of a door skin, it ends under the chrome of the window sill. down: how far the inside of the panel lies below the edge"""
        return (down < -.5) & (e[:, 2] > s.beltz)
    def tuck(s, deep=.0125):
        """the dark strips behind the gaps lie 12.5 mm inwards from the side of the car. Where a door bends over towards the roof, sideways is no longer inwards and the strip came out in front of the paint (dark tab at the top of the door gap): there it goes down along the real surface of the body as well. Call it last"""
        nm = list(s.m.keys); C_, F_ = [], []
        for P, n, uv, c, k in s.m.q + s.m.t: j = k == nm.index("carpaint"); P, n = P[j], n[j]; f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); C_.append(P.mean(1)); F_.append(f * np.where((f * n.mean(1)).sum(1) < 0, -1, 1)[:, None])
        C_, F_ = np.concatenate(C_), np.concatenate(F_); moved = 0; far = 0.
        for i, T_ in getattr(s, "strips", []):
            P, N = s.m.q[i][0], s.m.q[i][1]; w = ((C_ > P.reshape(-1, 3).min(0) - .05) & (C_ < P.reshape(-1, 3).max(0) + .05)).all(1); tc, tf = C_[w], F_[w]
            assert len(P) == len(T_); A_ = nrm(N[0].mean(0)); al = nrm(P[:, 1] - P[:, 0])[:, None] * .003; P[:, (0, 3)] -= al; P[:, (1, 2)] += al                 # neighbours overlap, no light through the bends
            for a in range(len(P)):
                mid = P[a].mean(0)
                for v in P[a]:                                                       # by place, not by piece: neighbours go down by the same amount
                    r2 = ((tc - v) ** 2).sum(1); q = r2 < .05 ** 2
                    if not q.any(): continue
                    nl = nrm((tf[q] * np.exp(-r2[q] / .016 ** 2)[:, None]).sum(0) + 1e-15); push = deep * 1.2 * max(0., 1 - abs(float(nl @ A_))); under = float((v - mid) @ T_[a]) > 0; v -= nl * push; v += nrm(T_[a] - nl * float(T_[a] @ nl)) * (push * under);      # and as much further in under the door, else one looks past it at the seat
                    moved += push > .0012; far = max(far, push)
        print("dark strips laid deeper:", moved, "at most mm", round(far * 1000, 1))
    def loose(s, p, n, u, g, flange, mat, base):
        """a door, bonnet or lid: everything near its outline moves inwards by g, seen square on, so the gap is even also where the model has folded edges. Open edges without a fold get a rounded lip and a flange; behind the gap lies a dark strip"""
        m, rd = s.m, .0022; ar = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); w = (nrm(n.mean(1)) * np.linalg.norm(ar, axis=1)[:, None]).sum(0); ax = int(np.abs(w).argmax()); A_ = np.zeros(3); A_[ax] = np.sign(w[ax]); o = [i for i in range(3) if i != ax]; E, En, Et, _ = GC.rim(p, n)
        if not len(E): return p, n, u, None
        fc = np.abs(nrm(ar)[:, ax]) > .25; q = p[fc][..., o]; lo, hi = q.min(1), q.max(1)
        def covered(z):
            r = np.zeros(len(z), bool)
            for i in range(len(z)):
                k = (lo[:, 0] <= z[i, 0]) & (hi[:, 0] >= z[i, 0]) & (lo[:, 1] <= z[i, 1]) & (hi[:, 1] >= z[i, 1])
                if k.any(): t = q[k] - z[i]; c = np.stack([t[:, j, 0] * t[:, (j + 1) % 3, 1] - t[:, j, 1] * t[:, (j + 1) % 3, 0] for j in range(3)], 1); r[i] = ((c >= 0).all(1) | (c <= 0).all(1)).any()
            return r
        e2 = E[..., o]; d = e2[:, 1] - e2[:, 0]; L = np.linalg.norm(d, axis=1); ok = L > 1e-4; nn = np.stack([-d[:, 1], d[:, 0]], 1) / np.maximum(L, 1e-9)[:, None]; md = e2.mean(1); ca, cb = covered(md + nn * .012), covered(md - nn * .012); nn = np.where(ca[:, None], nn, -nn); ok &= ca != cb; be = s.belt(E.mean(1), nn[:, list(o).index(2)] if 2 in o else 0 * L); ok &= ~be; fold = np.abs(Et.mean(1)[:, ax]) > .25; sg = np.round(nn[:, 0] * 2) * 8 + np.round(nn[:, 1] * 2); fold = np.array([np.average(fold[(sg == v) & ok], weights=L[(sg == v) & ok]) > .4 if ((sg == v) & ok).any() else False for v in sg])      # one answer for each side of the panel
        if not ok.any(): return p, n, u, None
        e2, nn, dd, fo = e2[ok], nn[ok], d[ok], fold[ok]; nn_ok = nn; ll = np.maximum((dd * dd).sum(1), 1e-12); mv = np.where(fo, g, g + rd)
        def field(P):
            z = P.reshape(-1, 3)[:, o]; dist, ix = np.empty(len(z)), np.empty(len(z), int)
            for i in range(0, len(z), 4000): v = z[i:i + 4000, None] - e2[None, :, 0]; t = np.clip((v * dd).sum(2) / ll, 0, 1); r = v - t[..., None] * dd; h = (r * r).sum(2); ix[i:i + 4000] = h.argmin(1); dist[i:i + 4000] = np.sqrt(h.min(1))
            return dist, ix
        k_ = GC.key(p).reshape(-1, 3); uq, i0, iv = np.unique(k_, axis=0, return_index=True, return_inverse=True); iv = iv.ravel(); P = p.reshape(-1, 3)[i0].copy(); dist, ix = field(P); sm = nn[ix]
        wt = ss(.045, .004, dist) * mv[ix]; P[:, o[0]] += sm[:, 0] * wt; P[:, o[1]] += sm[:, 1] * wt; near = dist < .007; top_ = P[:, ax] * A_[ax]; p = P[iv].reshape(p.shape); inner = near[iv].reshape(p.shape[:2]) & (np.abs(n[..., ax]) < .55) & ((n[..., o] * -sm[iv].reshape(p.shape[:2] + (2,))).sum(-1) > .5) & (n[..., 2] < .5); ft = nrm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])); inner = (inner.sum(1) >= 2) & near[iv].reshape(p.shape[:2]).all(1) & (np.abs(ft[:, ax]) < .60); shade = np.where(inner[:, None], .22, 1.) * np.ones(3)      # whole faces of the turned-in edge, nothing bleeds out on the panel
        E2 = np.stack([P[iv].reshape(p.shape)[_[0], _[1]], P[iv].reshape(p.shape)[_[0], (_[1] + 1) % 3]], 1)[ok]; En = En[ok]; T3 = np.zeros((len(E2), 2, 3)); T3[..., o[0]], T3[..., o[1]] = nn[:, None, 0], nn[:, None, 1]; f = ~fo
        if f.any():
            a0, t = E2[f], T3[f]; a1 = a0 - t * rd - A_ * rd; a2 = a1 - A_ * flange; b_ = En[f]; ce = s.col(a0, b_, base) * .9; m.quads(q4(a0, a1), mat, q4(ce, ce * .7), q4(b_, nrm(A_ - t))); m.quads(q4(a1, a2), mat, q4(ce * .30, ce * .04), q4(-t, -t))
        z = E2.reshape(-1, 3); h = np.empty(len(z)); C2 = P[near] if near.any() else P; ct = C2[:, ax] * A_[ax]
        for i in range(0, len(z), 2000): v = ((z[i:i + 2000, None][..., o] - C2[None][..., o]) ** 2).sum(2) < .010 ** 2; h[i:i + 2000] = np.where(v, ct[None], -9.).max(1)
        ek = GC.key(E); es = {tuple(v): j for j, w_ in enumerate(ek[ok]) for v in w_}; gp = [(j, es[tuple(ek[j, 0])], es[tuple(ek[j, 1])]) for j in np.where(~ok & ~be & (L < .05))[0] if tuple(ek[j, 0]) in es and tuple(ek[j, 1]) in es]      # short pieces in a bend that belong to neither side: without them light shines through the gap
        if gp:
            j_, l_, r_ = np.array(gp).T; Eg = np.stack([P[iv].reshape(p.shape)[_[0], _[1]], P[iv].reshape(p.shape)[_[0], (_[1] + 1) % 3]], 1)[j_]; ng = nrm(nn_ok[l_] + nn_ok[r_] + 1e-9); Tg = np.zeros((len(Eg), 2, 3)); Tg[..., o[0]], Tg[..., o[1]] = ng[:, None, 0], ng[:, None, 1]; hz = h.reshape(-1, 2); hg = np.minimum(hz[l_].min(1), hz[r_].min(1))[:, None] * np.ones(2); E2, T3, fo, h = np.concatenate([E2, Eg]), np.concatenate([T3, Tg]), np.concatenate([fo, fo[l_]]), np.concatenate([h, hg.ravel()]); z = E2.reshape(-1, 3); print("bends filled", len(gp))
        bk = E2.copy(); bk[..., ax] = A_[ax] * (np.where(h > -5, h, z[:, ax] * A_[ax]).reshape(-1, 2) - .0125); out_ = np.where(fo, g, g + rd)[:, None, None] + .0015; m.quads(q4(bk + T3 * .003, bk - T3 * out_), "iron", (.010, .010, .010), np.broadcast_to(A_, (len(bk), 4, 3))); s.strips = getattr(s, "strips", []) + [(len(m.q) - 1, T3[:, 0])]; return p, n, u, shade
    def fineness(s, L):
        """smaller triangles where a dent or a scratch needs them. fine = [(low corner, high corner, length)]"""
        def f(m):
            o = np.full(m.shape[:-1], float(L))
            for a, b, l in s.fine: o = np.where(((m > np.array(a) - .02) & (m < np.array(b) + .02)).all(-1), l, o)
            return o
        return f
    def paint(s, p, n, u, mat="carpaint", panel=0., seam=None, base=None, L=.034, flange=.014, top=True, tess=True, gasket=None, bare=None):
        """panel > 0: loose panel, its edge is pulled back by that much. seam(points) -> bool: edges that are gaps already cut by cut(). u with 5 numbers: uv and the soft normal that the dust goes by"""
        m = s.m; ar = np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1); k = ar > 1e-10; p, n, u = p[k], nrm(n[k]), u[k]
        if tess: p, n, u = GC.tess(p, n, u, s.fineness(L) if s.fine else L, hold=True)
        s.lip(p); p, n = s.bend(p, n); shade = None
        if panel > 0: p, n, u, shade = s.loose(p, n, u, panel, flange, mat, base)
        E, En, Et, _ = GC.rim(p, n) if panel <= 0 else (np.zeros((0, 2, 3)),) * 4; rd = .0024
        if len(E):
            is_ = np.zeros(len(E), bool) if seam is None or panel > 0 else seam(E.mean(1)); a_, b_, t_ = E[is_], En[is_], Et[is_]
            if len(a_):
                k_ = GC.key(a_).reshape(-1, 3); uq, ix = np.unique(k_, axis=0, return_index=True); hs = lambda k: k[..., 0] * 4000003 + k[..., 1] * 2003 + k[..., 2]; so = np.argsort(hs(uq)); hv = hs(uq)[so]; pk = hs(GC.key(p)); pos = np.clip(np.searchsorted(hv, pk), 0, len(hv) - 1); on = hv[pos] == pk; T_ = t_.reshape(-1, 3)[ix][so]; g = panel; p = p + np.where(on[..., None], T_[pos] * (g + rd), 0)
                a0 = a_ + t_ * (g + rd); a1 = a_ + t_ * g - b_ * rd; a2 = a1 - b_ * flange + t_ * .001; ce = s.col(a_, b_, base) * .9; nb = nrm(b_ - t_); m.quads(q4(a0, a1), mat, q4(ce, ce), q4(b_, nb)); m.quads(q4(a1, a2), mat, q4(ce * .35, ce * .05), q4(-t_, -t_)); w, dp = (.0050, .0100) if panel > 0 else (.0050, .0027)
                m.quads(q4(a_ + t_ * (g + .0006) - b_ * dp, a_ - t_ * w - b_ * dp), "iron", (.012, .012, .012), q4(b_, b_))
            a_, b_, t_ = E[~is_], En[~is_], Et[~is_]
            if gasket is not None and len(a_):                                   # rubber round the panes
                k = gasket(a_.mean(1)); e_, f_, h_ = a_[k], b_[k], t_[k]; w = [(e_ + h_ * o + f_ * z) for o, z in ((.0155, .0005), (.0125, .0042), (-.004, .0048), (-.012, -.002))]; d_ = [h_ + f_ * .6, f_ + h_ * .3, f_ - h_ * .4, f_ - h_]
                for i in range(3): m.quads(q4(w[i], w[i + 1]), "carrubber", (.62, .60, .56), q4(nrm(d_[i]), nrm(d_[i + 1])))
            if bare is not None and len(a_): k = ~bare(a_.mean(1)); a_, b_, t_ = a_[k], b_[k], t_[k]      # edges that get no turned-in flange (it would come out on the other side)
            if len(a_) and flange: c0 = np.broadcast_to((s.PAINT if base is None else np.asarray(base, float)) * .30, a_.shape); m.quads(q4(a_, a_ - b_ * flange), mat, q4(c0, c0 * .15), q4(-t_, -t_))
        c_ = s.col(p, n, base, nrm(u[..., 2:5]) if u.shape[-1] == 5 else None); m.quads(p, mat, c_ if shade is None else c_ * shade[..., None], n, boxuv(p, n))
        if top: k = n[..., 2] > .85; s.top.append(p[k])
    def solid(s, p, n, u, mat, col=(1, 1, 1), L=.03, uv="box", dirt=1.):
        """chrome, rubber, plastic: with mud from below"""
        p, n, u = GC.tess(p, n, u, L); p, n = s.bend(p, n) if s.dents else (p, n); du, mud, ru = s.grime(p, n); c = np.broadcast_to(np.asarray(col, float), p.shape) * (1 - dirt * (.10 * du + .38 * mud)[..., None] * np.array([1, 1.12, 1.35])) + DUST * .10 * dirt * (mud + .5 * du)[..., None] * (np.max(col) < .3); s.m.quads(p, mat, np.clip(c, 0, 1), n, boxuv(p, n) if uv == "box" else u)
    def even(s, p, n):
        """a curved pane bends light evenly: the normals of the coarse model give power lines with kinks in the reflection. One smooth surface through them, front and back of the pane apart. Returns the normals"""
        n = n.copy(); d = n.reshape(-1, 3); c = p.reshape(-1, 3); f = d[:, 1] < 0
        for k in (f, ~f):
            if k.sum() < 60: continue
            q = c[k]; x = (q[:, 0] - q[:, 0].mean()) / max(np.ptp(q[:, 0]) / 2, 1e-6); z = (q[:, 2] - q[:, 2].mean()) / max(np.ptp(q[:, 2]) / 2, 1e-6); B = np.stack([x ** i * z ** j for i in range(7) for j in range(3)], 1); w = np.linalg.lstsq(B, d[k], rcond=None)[0]; e = nrm(B @ w); g = np.degrees(np.arccos(np.clip((e * nrm(d[k])).sum(1), -1, 1))); print("pane evened", int(k.sum()), "normals turned by deg, mean", round(float(g.mean()), 2), "most", round(float(g.max()), 2), "" if g.max() < 10 else "left as it is"); d[k] = e if g.max() < 10 else d[k]      # a pane with edge faces does not fit one surface
        return n
    def glass(s, p, n, u, screen=False):
        p, n, u = GC.tess(p, n, u, .035 if screen else .10); n = s.even(p, n) if screen else n; q = p.reshape(-1, 3); a, b = q.min(0), q.max(0); ax = 0 if (b - a)[0] > (b - a)[1] else 1; s.G.quads(p, "cglass", (1, 1, 1), n, np.stack([(p[..., ax] - a[ax]) / (b - a)[ax], (p[..., 2] - a[2]) / max((b - a)[2], .05)], -1)); s.ws = GC.tess(p, n, u, .03)[0].reshape(-1, 3) if screen else s.ws
    # ---- wheels
    def rev(s, rho, y, mat, col, F, out, uv=None):
        """grid turned round the axle: rho, y, col (K profile, T angles). F = frame, front along local -y"""
        K, T = rho.shape; t = np.linspace(0, PI2, T); P = np.stack([rho * np.cos(t), y, rho * np.sin(t)], -1); dt = np.empty_like(P); dt[:, 1:-1] = P[:, 2:] - P[:, :-2]; dt[:, 0] = dt[:, -1] = P[:, 1] - P[:, -2]; n = nrm(np.cross(dt, np.gradient(P, axis=0)) + 1e-12); ref = out(P); sg = np.sign((n * ref).sum(-1).mean()); n = n * sg; U = np.stack([np.broadcast_to(t * .30, rho.shape), np.concatenate([[0], np.cumsum(np.hypot(np.diff(rho.mean(1)), np.diff(y.mean(1))))])[:, None] + 0 * rho], -1) if uv is None else uv
        Q, N_, C_, U_ = c4(P), c4(n), c4(np.broadcast_to(col, P.shape)), c4(U); R = F[:3, :3]; Q = Q @ R.T + F[:3, 3]; N_ = N_ @ R.T; s.m.quads(s.flat(Q, F), mat, np.clip(C_, 0, 1), N_, U_)
    def flat(s, Q, F):
        """the weight of the car: the tyre stands on a flat patch and bulges out above it"""
        ax = -F[:3, 1]; low = ss(.12, .0, Q[..., 2]) * (np.linalg.norm(Q - F[:3, 3], axis=-1) > s.R * .62); side = (Q - F[:3, 3]) @ ax; Q = Q + ax * (np.sign(side) * low * .013)[..., None]; Q[..., 2] = np.where(Q[..., 2] < .018, .018 + (Q[..., 2] - .018) * .02, Q[..., 2]); Q[..., 2] += s.dz[np.argmin([np.hypot(F[0, 3] - a, F[1, 3] - b) for a, b in s.WH])]; return Q
    def wheel(s, i, W=.20, rim=.182, style="cap", steer=0., paint=(.5, .5, .48), white=0., nt=145):
        wx, wy = s.WH[i]; sx = 1 if wx > 0 else -1; F = trans(wx, wy, s.R) @ rotz(sx * math.pi / 2 + steer) @ roty(s.r.uniform(0, 6)); t = np.linspace(0, PI2, nt)[None]; R = s.R; r = s.r; w2 = W / 2; front = wy < 0
        pr = np.array([(rim - .004, -w2 * .72), (rim + .010, -w2 * .80), (rim + .030, -w2 * .97), ((rim + R) / 2, -w2 * 1.05), (R - .035, -w2 * 1.00), (R - .012, -w2 * .90), (R - .001, -w2 * .74), (R + .001, -w2 * .60)])
        for _ in range(3): a = pr[:-1] * .75 + pr[1:] * .25; b = pr[:-1] * .25 + pr[1:] * .75; pr = np.concatenate([pr[:1], np.stack([a, b], 1).reshape(-1, 2), pr[-1:]])
        k = np.r_[True, np.linalg.norm(np.diff(pr, axis=0), axis=1) > 1e-6]; pr = pr[k]; rh = pr[:, :1] + 0 * t; y = pr[:, 1:] + 0 * t; rib = .0009 * np.exp(-((rh - rim - .022) / .0022) ** 2) + .0010 * np.exp(-((rh - R + .040) / .0025) ** 2) + .0007 * np.exp(-((rh - R + .048) / .0018) ** 2); y = y - rib
        blk = np.sin(t * 58) > .35; sh = ss(R - .022, R - .006, rh); rh = rh - .0028 * sh * blk; q = np.stack([rh * np.cos(t), rh * np.sin(t), y], -1).reshape(-1, 3); d = fbm(q * 34 + i, 3, 9).reshape(rh.shape) * .6 + .4 * fbm(q * 6 + i, 2, 10).reshape(rh.shape); c = .46 * (1.02 + .34 * d + .5 * np.exp(-((rh - rim - .012) / .012) ** 2))[..., None] * np.array([1.03, 1.00, .95]) * (1 - .35 * sh * blk)[..., None]
        side = lambda P: np.stack([P[..., 0], P[..., 1] * 0 - .4, P[..., 2]], -1); bands = [(0, len(pr) - 1, "tyre", c)]
        if white:                                                               # white wall: a raised ring of its own
            mid_ = (rim + R) / 2 + .004; ro = np.array([mid_ - white - .0012, mid_ - white, mid_, mid_ + white, mid_ + white + .0012]); oy = np.interp(ro, pr[:np.argmax(pr[:, 0]) + 1, 0], pr[:np.argmax(pr[:, 0]) + 1, 1]) - np.array([-.001, .0014, .0015, .0014, -.001]); rw = ro[:, None] + 0 * t; dw = fbm(np.stack([rw * np.cos(t) * 26, rw * np.sin(t) * 26, 0 * rw + i], -1).reshape(-1, 3), 3, 19).reshape(rw.shape); s.rev(rw, oy[:, None] + 0 * t, "whitewall", np.array([.60, .56, .48]) * (.55 + .55 * dw)[..., None], F, side)
        s.rev(rh, y, "tyre", c, F, side)
        yy = np.linspace(-w2 * .60, w2 * .60, 41); gv = sum(np.exp(-((yy - o * w2) / .0036) ** 4) for o in (-.36, -.12, .12, .36)); st = (np.sin(t * 58 + np.sign(yy)[:, None] * .8) > .35) * (np.abs(yy) > .40 * w2)[:, None]; s.rev(R + .001 - .0065 * np.clip(gv, 0, 1)[:, None] - .005 * st, yy[:, None] + 0 * t, "tyre", (np.array([.70, .68, .65]) * (1 - .55 * np.clip(gv, 0, 1))[:, None, None] * (1 - .4 * st)[..., None]), F, lambda P: P * [1, 0, 1])
        bk = pr[::6][::-1]; s.rev(bk[:, :1] + 0 * t[:, ::8], -bk[:, 1:] + 0 * t[:, ::8], "tyre", (.40, .39, .36), F, lambda P: np.stack([P[..., 0], P[..., 1] * 0 + .4, P[..., 2]], -1))
        bd = lambda rh, k=1.: 1 - np.clip(.55 * (1.15 if front else .75) * k * (.45 + .75 * fbm(np.stack([rh * np.cos(t) * 30, rh * np.sin(t) * 30, 0 * rh + i], -1).reshape(-1, 3), 3, 4).reshape(rh.shape)), 0, .85)[..., None] * np.array([.75, .92, 1.08])
        rr = np.r_[np.linspace(rim + .008, rim - .004, 6), np.linspace(rim - .005, rim - .016, 5), np.linspace(rim - .018, .088, 34), np.linspace(.085, .02, 5)][:, None] + 0 * t; fl = -w2 * .80
        if style in ("cap", "bare"):                                                      # stamped steel wheel, slots, plain domed cap
            y = np.interp(rr[:, 0], [.02, .088, .100, .120, .135, .150, rim - .022, rim - .014, rim - .006, rim + .002, rim + .008], [fl + .012, fl + .012, fl + .018, fl + .010, fl + .013, fl + .030, fl + .036, fl + .020, fl + .003, fl, fl + .008])[:, None] + 0 * t; ns = 8; an = (t * ns / PI2 + .5) % 1 - .5; h = ss(1.25, .8, np.hypot(an * PI2 / ns * .138 / .021, (rr - .138) / .0095)); y = y + .030 * h; c = np.array(paint) * bd(rr) * (1 - .96 * ss(.35, .8, h))[..., None]; ru = ss(.72, .84, fbm(np.stack([rr * np.cos(t) * 60, rr * np.sin(t) * 60, 0 * rr + i], -1).reshape(-1, 3), 4, 14).reshape(rr.shape) + .20 * ss(rim - .008, rim + .002, rr) + .16 * h) * s.kr; c = c * (1 - ru[..., None]) + RUST * ru[..., None]; s.rev(rr, y, "carpaint", c, F, lambda P: 0 * P + [0, -1, 0])
            if style == "bare":                                                  # cover lost years ago: hub, five nuts
                q = np.array([(.092, .012), (.088, .004), (.060, .000), (.036, -.002), (.034, -.026), (.030, -.030), (.0004, -.031)]); s.rev(q[:, :1] + 0 * t[:, ::3], fl + .012 + q[:, 1:] + 0 * t[:, ::3], "iron", np.array([.16, .10, .07]) * np.ones((len(q), len(t[0, ::3]), 1)), F, lambda P: 0 * P + [0, -1, 0])
                with s.m.at(M=F): [s.m.lathe([(0, .020), (.005, .020), (.0098, .012), (.0100, 0)], "galv", (.42, .34, .27), 6, .058 * math.cos(a), fl + .012, .058 * math.sin(a), axis="-y") for a in np.arange(5) * PI2 / 5]
            else: q = np.array([(.092, .010), (.091, .000), (.088, -.010), (.080, -.018), (.074, -.021), (.071, -.020), (.066, -.024), (.050, -.029), (.030, -.0315), (.012, -.0325), (.0004, -.0326)]); s.rev(q[:, :1] + 0 * t[:, ::3], fl + .010 + q[:, 1:] + 0 * t[:, ::3], "carchrome", (np.array([.86, .84, .80]) * (1 - .35 * ss(.05, .092, q[:, 0]))[:, None])[:, None] * np.ones((1, len(t[0, ::3]), 1)), F, lambda P: 0 * P + [0, -1, 0])
        else:                                                                    # full cover: turbine fins between two polished rings
            rr = np.r_[np.linspace(rim + .008, rim - .012, 8), np.linspace(rim - .013, .062, 40), np.linspace(.060, .0004, 14)][:, None] + 0 * t; y = np.interp(rr[:, 0], [0, .03, .050, .056, .062, .070, .135, rim - .020, rim - .013, rim - .006, rim + .002, rim + .008], [fl - .016, fl - .015, fl - .011, fl - .004, fl - .002, fl + .004, fl + .004, fl + .010, fl + .002, fl - .003, fl - .001, fl + .008])[:, None] + 0 * t; zn = ss(.064, .072, rr) * ss(rim - .016, rim - .024, rr); an = (t * 32 / PI2) % 1; f = np.where(an < .7, an / .7, (1 - an) / .3); y = y - zn * .0085 * f; c = np.array([.84, .82, .78]) * bd(rr, .55) * (1 - .70 * zn * (f < .18))[..., None]; s.rev(rr, y, "carchrome", c, F, lambda P: 0 * P + [0, -1, 0])
        dr = np.linspace(rim, .03, 5)[:, None] + 0 * t[:, ::8]; s.rev(dr, 0 * dr + .01, "iron", (.05, .042, .035), F, lambda P: 0 * P + [0, -1, 0]); a = r.uniform(0, 6)
        with s.m.at(M=F): s.m.tube([((rim - .026) * math.cos(a), fl + .046, (rim - .026) * math.sin(a)), ((rim - .034) * math.cos(a), fl - .008, (rim - .034) * math.sin(a))], .0042, "carrubber", (.5, .5, .5), 7)
        return F
    def axle(s, i=0, r=.030):
        """front axle and the two spring towers up to the wing: body, frame and wheels hang together"""
        (xa, wy), (xb, _) = s.WH[i], s.WH[i + 2]; s.m.tube([(xa * .86, wy, s.R), (xb * .86, wy, s.R)], r, "iron", (.05, .042, .035), 12)
        for sx in (-1, 1): p = s.near(sx * abs(xa) * .84, wy); s.m.tube([(sx * abs(xa) * .70, wy + .03, s.R - .01), (sx * abs(xa) * .72, float(p[1]), float(p[2]) - .10)], r, "iron", (.05, .042, .035), 10)
    # ---- lamps
    def lens(s, F, w, h, kind="head", ring=True, depth=.006, r=.012, bars=0):
        """ribbed glass w x h, middle at the origin of F, front along -y. head: clear flutes over a silver bowl. red, amber, clear: plastic with prisms"""
        nx, nz = max(9, int(w / .0014) | 1), max(7, int(h / (.0035 if kind == "head" else .0016)) | 1); X, Z = np.meshgrid(np.linspace(-w / 2, w / 2, nx), np.linspace(-h / 2, h / 2, nz), indexing="ij"); ex = np.minimum(w / 2 - np.abs(X), h / 2 - np.abs(Z)); a, b = X / (w / 2), Z / (h / 2)
        if kind == "head":
            fl = np.sin(X / .0078 * PI2); mid = np.abs(b) < .42; sl = np.where(mid, .34, .18); N_ = np.stack([-a * .62 + sl * fl, -np.ones_like(X), -b * .62 + .22 * np.sin(Z / .011 * PI2) * ~mid], -1); P = np.stack([X, depth + .0006 * np.cos(X / .0078 * PI2), Z], -1); c = np.array([.80, .81, .80]) * ((1 - .42 * ss(.007, 0, ex)) * (1 - .10 * (fl > .3)) * np.where(np.abs(np.abs(b) - .42) < .03, .72, 1) * (1 - .45 * np.exp(-(a / .16) ** 2 - (b / .3) ** 2)))[..., None]; mt = "carchrome"
        with s.m.at(M=F):
            if kind == "head": s.m.quads(c4(P), "carchrome", c4(np.clip(c, 0, 1)), c4(nrm(N_)), c4(np.stack([X, Z], -1) / .3 + .5))
            else:                                                                    # plastic with small pyramids on its back, one by one
                nx, nz = max(2, round(w / .0054)), max(2, round(h / .0054)); gx, gz = np.linspace(-w / 2, w / 2, nx + 1), np.linspace(-h / 2, h / 2, nz + 1); cx, cz = [q.ravel() for q in np.meshgrid((gx[1:] + gx[:-1]) / 2, (gz[1:] + gz[:-1]) / 2, indexing="ij")]; dx, dz = w / nx / 2, h / nz / 2; tn = np.array(dict(red=(.42, .010, .012), amber=(.55, .13, .010), clear=(.55, .55, .53))[kind]); ed = np.minimum(w / 2 - np.abs(cx), h / 2 - np.abs(cz)); hot = np.exp(-((cx / h * 2) ** 2 + (cz / h * 2) ** 2) * .9) if not bars else .25; k = (.50 + .45 * hot) * (1 - .45 * ss(.010, 0, ed)); mid = np.stack([cx, 0 * cx + .0024, cz], 1)
                if bars: g = np.abs((cx / w * bars + .5) % 1 - .5) < .0042 * bars / w; k = np.where(g, .06, k)
                C_ = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]])
                for j in range(4): a_, b_ = C_[j], C_[(j + 1) % 4]; A_, B_ = [np.stack([cx + q[0] * dx, 0 * cx + .0034, cz + q[1] * dz], 1) for q in (a_, b_)]; o_ = (a_ + b_) / 2; nn = nrm(np.array([o_[0] * .55, -1, o_[1] * .55])); f = (1.25, .95, .70, 1.0)[j]; s.m.quads(np.stack([A_, B_, mid], 1), "lampplastic", np.stack([tn * (k * f * .55)[:, None], tn * (k * f * .55)[:, None], tn * (k * f)[:, None]], 1), np.broadcast_to(nn, (len(cx), 3)), np.stack([A_, B_, mid], 1)[..., [0, 2]] / .3 + .5)
        o = rounded([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], r, 5); q = np.r_[o, o[:1]]; e = lambda k, y: np.stack([q[:, 0] * (1 + 2 * k / w), 0 * q[:, 0] + y, q[:, 1] * (1 + 2 * k / h)], 1)
        with s.G.at(M=F): m_ = np.array([[0, -.0045, 0]]); a_, b_ = e(-.004, -.0035), e(0, .0); cc = np.repeat(m_, len(a_) - 1, 0); s.G.quads(np.stack([cc, a_[:-1], a_[1:]], 1), "cglass", (1, 1, 1), (0, -1, 0), np.stack([cc, a_[:-1], a_[1:]], 1)[..., [0, 2]] / .3 + .5); nn = nrm(np.stack([q[:, 0] / w, 0 * q[:, 0] - .35, q[:, 1] / h], 1)); s.G.quads(np.stack([a_[:-1], a_[1:], b_[1:], b_[:-1]], 1), "cglass", (1, 1, 1), np.stack([nn[:-1], nn[1:], nn[1:], nn[:-1]], 1), np.zeros((len(a_) - 1, 4, 2)) + .5)
        if kind != "head" and not ring: a_, b_ = e(-.0010, .0002), e(-.0010, .018); nn = nrm(np.stack([q[:, 0] / w, 0 * q[:, 0], q[:, 1] / h], 1)); R_, t_ = F[:3, :3], F[:3, 3]; s.m.quads(np.stack([a_[:-1], a_[1:], b_[1:], b_[:-1]], 1) @ R_.T + t_, "iron", (.045, .040, .036), np.stack([nn[:-1], nn[1:], nn[1:], nn[:-1]], 1) @ R_.T)        # plastic lamps: sides of the housing back to the body
        if ring:
            with s.m.at(M=F):
                pf = [(0, .007), (0, -.001), (.0022, -.0040), (.0055, -.0042), (.0078, -.0012), (.0080, .007)]
                for (k0, y0), (k1, y1) in zip(pf[:-1], pf[1:]): A_, B_ = e(k0, y0), e(k1, y1); nn = nrm(np.stack([q[:, 0] / w * (y0 - y1) * -2, 0 * q[:, 0] - abs(k1 - k0) - 1e-4, q[:, 1] / h * (y0 - y1) * -2], 1)) if k1 != k0 else nrm(np.stack([-q[:, 0], 0 * q[:, 0], -q[:, 1]], 1)); s.m.quads(np.stack([A_[:-1], A_[1:], B_[1:], B_[:-1]], 1), "carchrome" if ring is True else ring, (.8, .8, .78) if ring is True else (.10, .10, .10), np.stack([nn[:-1], nn[1:], nn[1:], nn[:-1]], 1))
    def roundhead(s, lx, y, z, r=.0715):
        """sealed beam lamp of the car1 kind: domed glass, flutes, bowl, chrome ring"""
        with s.G.at(lx, y, z): th = np.linspace(0, PI2, 57); R_ = np.linspace(0, r, 6); X = np.array([[(q * math.cos(t), -.020 * (1 - (q / r) ** 2), q * math.sin(t)) for t in th] for q in R_]); n_ = nrm(np.array([[(q * math.cos(t) * 7.8, -1, q * math.sin(t) * 7.8) for t in th] for q in R_])); s.G.quads(c4(X), "cglass", (1, 1, 1), c4(n_), c4(X[..., [0, 2]] / .15 + .5))
        nx, nz = 153, 27; u_ = np.linspace(-1, 1, nx); v_ = np.linspace(-1, 1, nz); k = r - .001; Xl = np.broadcast_to(k * u_[:, None], (nx, nz)); Zl = k * np.sqrt(np.clip(1 - u_ ** 2, 0, 1))[:, None] * v_[None]; rr = np.hypot(Xl, Zl) / k; fl = np.sin(Xl / .0078 * PI2); mid = np.abs(Zl) < .030; sl = np.where(mid, .34, .18); Nl = nrm(np.stack([-Xl * 7.6 + sl * fl, -np.ones_like(Xl), -Zl * 9.5 + .22 * np.sin(Zl / .011 * PI2) * ~mid], -1)); Pl = np.stack([Xl, .0060 + .0006 * np.cos(Xl / .0078 * PI2), Zl], -1); cl = np.array([.80, .81, .80]) * ((1 - .30 * ss(.80, 1., rr)) * (1 - .10 * (fl > .3)) * np.where(np.abs(np.abs(Zl) - .030) < .0016, .72, 1) * (1 - .45 * np.exp(-(rr / .16) ** 2)))[..., None]
        with s.m.at(lx, y, z): s.m.quads(c4(Pl), "carchrome", c4(cl), c4(Nl), c4(Pl[..., [0, 2]] / .3 + .5))
        s.m.lathe([(r - .0015, 0), (r - .0015, .004), (r + .002, .0062), (r + .006, .003), (r + .006, 0)], "carchrome", (.8, .8, .8), 56, lx, y + .002, z, axis="-y")
    def lampat(s, p, n, kind, grow=0., off=.001, **k):
        """puts a lens where the triangles p of the old lamp are"""
        nn = nrm(n.mean((0, 1))); y = -nn; x = nrm(np.cross(y, [0, 0, 1.])); z = np.cross(x, y); q = p.reshape(-1, 3); c = q.mean(0); a, b = (q - c) @ x, (q - c) @ z; d = ((q - c) @ nn).max(); F = np.eye(4); F[:3, 0], F[:3, 1], F[:3, 2] = x, y, z; F[:3, 3] = c + x * (a.min() + a.max()) / 2 + z * (b.min() + b.max()) / 2 + nn * (d + off); s.lens(F, np.ptp(a) + grow, np.ptp(b) + grow, kind, **k); return F
    # ---- small things
    def seal(s, p, n, w=.021, col=(.36, .35, .335), N=220):
        """rubber round a fixed window: runs along the smoothed edge of the glass triangles p, lies on the sheet outside and on the glass inside. It goes to the glass builder, which throws no sun shadow (a hard shadow of a 1 cm lip falls in saw teeth on the paint)"""
        E, En = GC.rim(p, n)[:2]; mid = E.reshape(-1, 3).mean(0); nn = nrm(n.mean((0, 1))); ex = nrm(np.cross([0, 0, 1.], nn)); ez = np.cross(nn, ex); q = E.mean(1) - mid; L = E[np.argsort(np.arctan2(q @ ez, q @ ex))]; M = En[np.argsort(np.arctan2(q @ ez, q @ ex))]
        for i in range(len(L)):                                                      # every edge in the same direction
            a = L[i] - mid
            if np.arctan2(a[1] @ ez, a[1] @ ex) % PI2 != np.arctan2(a[0] @ ez, a[0] @ ex) % PI2 and ((np.arctan2(a[1] @ ez, a[1] @ ex) - np.arctan2(a[0] @ ez, a[0] @ ex) + math.pi) % PI2 - math.pi) < 0: L[i], M[i] = L[i][::-1].copy(), M[i][::-1].copy()
        P, Q = L[:, 0], M[:, 0]; P, Q = np.r_[P, P[:1]], np.r_[Q, Q[:1]]; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; t = np.linspace(0, l[-1], N + 1)[:-1]; P, Q = [np.stack([np.interp(t, l, X[:, j]) for j in range(3)], 1) for X in (P, Q)]; h = l[-1] / N; g = np.exp(-(np.arange(-12, 13) * h / .022) ** 2 / 2); g /= g.sum(); sm = lambda X: sum(np.roll(X, k - 12, 0) * v for k, v in enumerate(g)); P, Q = sm(P), nrm(sm(Q)); T = nrm(np.roll(P, -1, 0) - np.roll(P, 1, 0)); S_ = nrm(np.cross(T, Q)); S_ *= np.sign((S_ * (P - mid)).sum(1).mean())
        pf = np.array([(w, -.006), (w + .001, .0005), (w - .002, .0052), (w * .55, .0076), (0., .0080), (-.0065, .0062), (-.0095, .0024), (-.0095, -.010), (0, -.014), (w, -.006)]); V = P[None] + S_[None] * pf[:, None, :1] + Q[None] * pf[:, None, 1:]; V = np.concatenate([V, V[:, :1]], 1); nv = nrm(np.cross(np.gradient(V, axis=1), np.gradient(V, axis=0))); r_ = V - (P[None] + Q[None] * -.003)[:, list(range(N)) + [0]]; nv *= np.sign((nv * r_).sum(-1).mean()); f = fbm(V.reshape(-1, 3) * 24, 3, 12).reshape(V.shape[:2]); s.G.quads(c4(V), "carrubber", c4(np.array(col) * (.72 + .5 * f)[..., None] + np.array([.10, .085, .06]) * ss(.5, .8, f)[..., None]), c4(nv)); return P
    def lock(s, F, r=.0105):
        """door lock on the skin, F looks to -y: ring, turned face, dark keyhole"""
        with s.m.at(M=F):
            s.m.lathe([(r + .0026, -.003), (r + .0026, .0012), (r + .0016, .0030), (r + .0002, .0036), (r - .0008, .0030), (r - .0010, .0018)], "carchrome", (.82, .80, .76), 36, axis="-y"); s.m.lathe([(r - .0009, .0016), (r * .66, .0022), (r * .62, .0016), (0, .0016)], "carchrome", (.66, .64, .60), 36, axis="-y")
            s.m.bx(-.0009, .0009, -.0019, -.0010, -.0046, .0040, "iron", (.02, .02, .02), 0); s.m.lathe([(0, .0010), (.0019, .0010), (.0019, .0019), (0, .0019)], "iron", (.02, .02, .02), 16, 0, 0, .0022, axis="-y")
    def wsy(s, x, z): d = ((s.ws[:, 0] - x) ** 2 + (s.ws[:, 2] - z) ** 2); i = np.argsort(d)[:5]; w = 1 / (d[i] + 1e-5); return float((s.ws[i, 1] * w).sum() / w.sum())
    def wipers(s, P, X, lift=.040):
        """P = lower edge of the glass (seal()). X = [(x0, x1, pivot x)]: blade .040 over the rubber, arm from a spindle in the panel below"""
        b = P[np.abs(P[:, 2] - P[:, 2].min()) < .12]; b = b[b[:, 2] < s.ws[:, 2].mean()]; b = b[np.argsort(b[:, 0])]; zb = lambda x: float(np.interp(x, b[:, 0], b[:, 2])); wy = lambda x, z, d: s.wsy(x, z) - d
        for x0, x1, px in X:
            xs = np.linspace(x0, x1, 15); zz = [zb(x) + lift + .012 * math.sin(3.14 * i / 14) for i, x in enumerate(xs)]; q = [(x, wy(x, z, .0072), z) for x, z in zip(xs, zz)]; s.G.tube(q, .0030, "carrubber", (.45, .45, .45), 8); s.G.tube([(a[0], a[1] - .0052, a[2] + .0015) for a in q[1:-1]], .0021, "carrubber", (1.6, 1.6, 1.6), 6); mid = q[8]
            f = s.near(px, float(np.interp(px, b[:, 0], b[:, 1])) - .045); f = f + [0, 0, .002]; s.G.lathe([(0, .020), (.006, .020), (.0095, .016), (.0105, 0)], "carrubber", (1.5, 1.5, 1.5), 16, *f); a = f + [0, .004, .017]; m_ = np.array([mid[0], mid[1] - .010, mid[2] + .002]); s.G.tube([tuple(a), tuple(a + (m_ - a) * .35 + [0, -.010, .010]), tuple(a + (m_ - a) * .75 + [0, -.008, .006]), tuple(m_)], [.0052, .0048, .0038, .0032], "carrubber", (1.5, 1.5, 1.5), 10); s.G.bx(m_[0] - .012, m_[0] + .012, m_[1] - .0035, m_[1] + .0075, m_[2] - .0045, m_[2] + .0045, "carrubber", (1.4, 1.4, 1.4), .0012)
    def wiper(s, x0, x1, z, piv, bow=.012):
        q = [(x, s.wsy(x, zz) - .012, zz) for x, zz in zip(np.linspace(x0, x1, 9), z + bow * np.sin(np.linspace(0, 3.14, 9)))]; s.m.tube(q, .0036, "carrubber", (.5, .5, .5), 6); s.m.tube([(a[0], a[1] - .006, a[2] + .003) for a in q[1:-1]], .0022, "iron", (.12, .12, .12), 5); mid = q[4]; px, pz = piv; s.m.tube([(px, s.wsy(px, pz) - .014, pz), ((px + mid[0]) / 2, (s.wsy(px, pz) + mid[1]) / 2 - .020, (pz + mid[2]) / 2 + .004), (mid[0], mid[1] - .009, mid[2] + .004)], .0040, "iron", (.12, .12, .12), 6); s.m.lathe([(0, .018), (.010, .016), (.012, 0)], "iron", (.12, .12, .12), 10, px, s.wsy(px, pz) - .020, pz)
    def near(s, x, y): TP = s.TP; return TP[np.argmin((TP[:, 0] - x) ** 2 + (TP[:, 1] - y) ** 2)]
    def aerial(s, x, y, h=.80): a = s.near(x, y); s.m.lathe([(0, .012), (.008, .010), (.013, 0)], "carchrome", (.8, .8, .8), 12, *a); s.m.tube([tuple(a + [0, 0, .005]), tuple(a + [.004, .05, .4 * h]), tuple(a + [.02, .16, h])], .0016, "carchrome", (.8, .8, .8), 6)
    def plate(s, text, y, z, back, bend, big, small, ink=(.045, .06, .13), ground=(.62, .59, .49), x=0.):
        M = trans(x, y, z) @ rotz(math.pi if back else 0) @ rotx(-bend) @ roty(s.r.uniform(-.02, .02)); W_, H_ = .1524, .0762; X, Z = np.meshgrid(np.linspace(-W_, W_, 25), np.linspace(-H_, H_, 13)); e = np.minimum(W_ - abs(X), H_ - abs(Z)); Y = -.0018 * ss(.012, .006, e) * ss(.002, .006, e) + .0016 * np.sin(X * 14 + s.seed) * (Z / H_) ** 2; dirt = noise2(X * 9 + s.seed, Z * 9, 3, 17); c = np.array(ground) * (1 - (.30 * dirt + .25 * ss(.02, 0, e)) * s.kd)[..., None]
        with s.m.at(M=M):
            extr(s.m, np.stack([X, Y, Z], -1), "plate", (1, 1, 1), c, smooth=True, out=(0, -1, 0)); s.m.bx(-W_ + .010, W_ - .010, .0048, .0062, -H_ + .010, H_ - .010, "iron", (.05, .046, .042), 0); s.m.boxes([(q - .012, q + .012, .0060, .034, h - .010, h + .010) for q in (-.089, .089) for h in (-.045, .050)], "iron", (.045, .04, .036), .001); wy = lambda q, h: .0016 * math.sin(q * 14 + s.seed) * (h / H_) ** 2          # frame on four short holders that end in the bumper
            [screw(s.m, q, wy(q, .062) - .0004, .062, .006, "galv", (.45, .40, .34)) for q in (-.089, .089)]
            if text: text(s.m, [(np.diag([min(.66, .255 / (len(big) * .0622)), .17, 1., 1.]), big, 0, -.001, -.001, .066, ink, "plate"), (np.diag([.8, .13, 1, 1.]), small, 0, -.002, -.0555, .0145, ink, "plate")], shear=0.)
    def ends(s): s.TP = np.concatenate([q for q in s.top if len(q)])
    def under(s, p):
        """height of the body under x, y close to the point p, from its real triangles"""
        if getattr(s, "_tri", None) is None or s._tri[1] != (len(s.m.q), len(s.m.t)): s._tri = (np.concatenate([e[0][:, i].reshape(-1, 3, 3) for e in s.m.q for i in ([0, 1, 2], [0, 2, 3])] + [e[0].reshape(-1, 3, 3) for e in s.m.t]), (len(s.m.q), len(s.m.t)))
        A_ = s._tri[0]; k = (np.abs(A_ - p).max(2) < .12).any(1); A_ = A_[k]; a, b, c = A_[:, 0], A_[:, 1], A_[:, 2]; d = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1]); o = np.abs(d) > 1e-10; a, b, c, d = a[o], b[o], c[o], d[o]
        def f(x, y):
            x, y = np.asarray(x)[:, None], np.asarray(y)[:, None]; l = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / d; m = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / d; z = l * a[:, 2] + m * b[:, 2] + (1 - l - m) * c[:, 2]; z = np.where((l > -1e-5) & (m > -1e-5) & (l + m < 1 + 1e-5) & (np.abs(z - p[2]) < .05), z, -9).max(1); return np.where(z < -8, p[2] - .03, z)
        return f
    def lay(s, P, size, flat):
        for p in np.asarray(P, float).reshape(-1, 3): litter(s.L, [p], size, flat=flat, ground=s.under(p))
    def leaves(s, n=14, size=(.02, .045)): an = s.TP; an = an[an[:, 2] > .6]; s.lay(an[s.r.integers(0, len(an), n)], size, .22)
_T = {}
def tex(k):
    """texture as array (rows from the bottom), without Blender"""
    if k not in _T:
        try: from PIL import Image; rd = lambda f: np.asarray(Image.open(f).convert("RGB"), np.float32)[::-1] / 255
        except ImportError:
            import bpy
            def rd(f): I_ = bpy.data.images.load(f, check_existing=True); a = np.empty(I_.size[0] * I_.size[1] * 4, np.float32); I_.pixels.foreach_get(a); return a.reshape(I_.size[1], I_.size[0], 4)[..., :3]
        _T[k] = {q: rd(f"{ROOT}/assets/conv/tex/{k}_{q}.png") for q in ("base", "orm")}
    return _T[k]
def look(img, uv): h, w = img.shape[:2]; return img[np.clip((uv[..., 1] % 1 * h).astype(int), 0, h - 1), np.clip((uv[..., 0] % 1 * w).astype(int), 0, w - 1)]
