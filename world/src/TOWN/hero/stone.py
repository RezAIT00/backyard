# Dressed limestone: blocks, columns, entablature, iron windows, worn granite steps. Read by fronts3.py after house.py (same names). bank() uses it; the town hall and the library take their stone from here too.
import special
LIME = np.array((.78, .755, .70)); SMAT = "ashlar"; GRAN = np.array((.80, .79, .765))
SCR2 = [(0, 0), (-1, 0), (-1, -.05)] + [(-.765 + .235 * math.cos(math.radians(a)), -.27 + .235 * math.sin(math.radians(a))) for a in range(168, 331, 18)] + [(-.49, -.47), (-.42, -.57), (-.385, -.68), (-.385, -.76)] + [(-.27 + .125 * math.cos(math.radians(a)), -.865 + .125 * math.sin(math.radians(a))) for a in range(150, 271, 20)] + [(-.12, -1.), (0, -1.)]
def console(m, x, z, d, h, w, y, col):
    """scrolled stone under a cornice: two volutes with an eye on each cheek"""
    slab(m, [(p * d, z + q * h) for p, q in SCR2], x - w / 2, x + w / 2, SMAT, tuple(col), y=y)
    for s in (-1, 1):
        for p, q, r_ in ((-.765, -.27, .150), (-.27, -.865, .075)): m.push(Tm(x + s * w / 2, y + p * d, z + q * h, ry=90 * s)); m.lathe([(r_ * d, -.002), (r_ * d, .004), (r_ * d * .82, .007), (r_ * d * .60, .003), (r_ * d * .42, .005), (.0004, .007)], SMAT, tuple(np.array(col) * .92), n=22); m.pop()
def ashlar(m, R_, rg, col, mt=None, j=.0038, b=.007, res=.10, depth=.06, chip=1., tone=.075, warp=None, nick=.16):
    """dressed blocks (x0, x1, z0, z1, out): each with its own tone and its own piece of the scan, a hair out of line, arrises eased and knocked off here and there, joints open. col(P) = what weather did to the whole surface. warp bends them (arches)"""
    for x0, x1, z0, z1, out in R_:
        a, e, c, d = x0 + j / 2, x1 - j / 2, z0 + j / 2, z1 - j / 2
        if e - a < .03 or d - c < .03: continue
        ax = lambda p, q: np.r_[p, p, p + b, np.linspace(p + min(.03, (q - p) * .3), q - min(.03, (q - p) * .3), max(2, int(round((q - p) / res)) + 1)), q - b, q, q]
        u, v = ax(a, e), ax(c, d); nx, nz = len(u), len(v); U, V = np.meshgrid(u, v); f = lambda n: np.minimum(np.arange(n), np.arange(n)[::-1]); I = np.minimum(f(nx)[None], f(nz)[:, None]).ravel(); P = np.c_[U.ravel(), np.select([I == 0, I == 1], [depth, b - out], -out), V.ravel()]; s = int(rg.integers(9999)); w = I > 0
        k = fb(P + [s * .37, 0, 0], 15., s % 97, 2); P[:, 1] += w * (rg.normal(0, .0011) + .0018 * (fb(P, 2.6, s % 89, 2) - .5) + rg.normal(0, .0009) * (P[:, 0] - (a + e) / 2) / max(e - a, .2) * 2) + chip * ((I == 2) * np.clip(k - .60, 0, 1) * .055 + (I == 1) * np.clip(k - .52, 0, 1) * .050)
        if rg.random() < nick * chip: r = rg.uniform(.02, .055); q = np.array(((a, c), (e, c), (a, d), (e, d))[int(rg.integers(4))]); P[:, 1] += w * np.clip(1 - np.hypot(P[:, 0] - q[0], P[:, 2] - q[1]) / r, 0, 1) * r * .55
        e_ = lambda n: (np.arange(n) == n - 1) * 1. - (np.arange(n) == 0); eu, ev = np.meshgrid(e_(nx), e_(nz)); dp = (depth + out - b) * (I == 0)          # the flanks fold outwards in the picture, by their own depth: else they are pulled into streaks (STORE 111)
        uv = np.c_[(P[:, 0] + eu.ravel() * dp) * (1 if s % 2 else -1) + (s % 13) * .31, (P[:, 2] + ev.ravel() * dp) * (1 if s % 3 else -1) + (s % 17) * .23]; P = warp(P) if warp else P; h = rg.normal(0, .022)
        m.add(P, gridf(nx, nz), mt or SMAT, uv=uv, col=np.clip(col(P) * np.array([1 + h, 1, 1 - h * 1.3]) * np.clip(1 + rg.normal(0, tone), .78, 1.2) * np.select([I == 0, I == 1], [.42, .74], 1.)[:, None], .005, 1), sm=True)
def courses(x0, x1, z0, z1, h, l, rg, ops=(), out=0., ring=0., odd=0):
    """rows of blocks with staggered joints, the openings left out. an op may bring its own upper end zt (then arch() fills between arch and zt)"""
    n = max(1, int(round((z1 - z0) / h))); h = (z1 - z0) / n; R_ = []
    for k in range(n):
        za, zb = z0 + k * h, z0 + (k + 1) * h; iv = [(x0, x1)]
        for q in ops:
            r = q.get("rise", 0); w = ring if r and zb > q["z1"] + .02 else 0.
            if q["z0"] < zb - .02 and q.get("zt", q["z1"]) > za + .02: iv = [p for s, t in iv for p in ((s, min(t, q["x0"] - w)), (max(s, q["x1"] + w), t)) if p[1] - p[0] > .03]
        for s, t in iv:
            c = max(1, int(round((t - s) / l))); w = (t - s) / c; o = w / 2 if (k + odd) % 2 and c > 1 else 0; X = [s] + [s + o + i * w for i in range(0 if o else 1, c)] + [t]; R_ += [(p, q, za, zb, out) for p, q in zip(X, X[1:])]
    return R_
def voussoirs(m, q, rg, col, ring=.36, n=11, out=.022, key=.05):
    """arch of wedge stones with a keystone, and the stones that fill up to the next full course"""
    c, a, r, zs = (q["x0"] + q["x1"]) / 2, (q["x1"] - q["x0"]) / 2, q["rise"], q["z1"]; Rr = (a * a + r * r) / (2 * r); zc = zs + r - Rr; ph = math.asin(min(1, a / Rr)); Rm = Rr + ring / 2; f = lambda P: np.c_[c + P[:, 2] * np.sin(P[:, 0] / Rm), P[:, 1], zc + P[:, 2] * np.cos(P[:, 0] / Rm)]; w = 2 * ph * Rm / n
    ashlar(m, [(-ph * Rm + i * w, -ph * Rm + (i + 1) * w, Rr, Rr + ring + .05 * (i == n // 2), out + key * (i == n // 2)) for i in range(n)], rg, col, warp=f, res=.07, tone=.09); zt, Ro = q["zt"], Rr + ring
    for s in (-1, 1):
        def g(P): u = P[:, 0]; lo = zc + np.sqrt(np.maximum(Ro * Ro - u * u, 0)); lo = np.maximum(lo, zs); return np.c_[c + s * u, P[:, 1], lo + P[:, 2] / (zt - zs) * (zt - lo)]
        L = a + ring; k = M(); ashlar(k, [(0, L * .52, 0, zt - zs, 0.), (L * .52, L, 0, zt - zs, 0.)], rg, col, warp=g, res=.06)
        for i, (F, U, mt, sm) in enumerate(k.F): k.F[i] = (F[:, ::-1], U[:, ::-1], mt, sm) if s < 0 else (F, U, mt, sm)
        m.merge(k, np.eye(4))
def lining(m, q, y0, y1, col, mt=None):
    """sides, head and foot of an opening in thick stone"""
    a, b, z0, z1, r = q["x0"], q["x1"], q["z0"], q["z1"], q.get("rise", 0); mt = mt or SMAT; n = max(3, int((z1 - z0) / .12)); f = lambda P: col(P) * .92
    m.quad((a, y0, z0), (a, y1, z0), (a, y1, z1), (a, y0, z1), mt, col=f, n=(2, n)); m.quad((b, y1, z0), (b, y0, z0), (b, y0, z1), (b, y1, z1), mt, col=f, n=(2, n)); x = np.linspace(a, b, 25 if r else 8); z = arch(a, b, z1, r, x); V = np.r_[np.c_[x, 0 * x + y0, z], np.c_[x, 0 * x + y1, z]]; m.add(V, gridf(len(x), 2)[:, ::-1] if False else gridf(len(x), 2), mt, col=np.clip(f(V) * .72, 0, 1), sm=True); m.quad((a, y0, z0), (b, y0, z0), (b, y1, z0), (a, y1, z0), mt, col=f, n=(8, 2))
def ironwin(m, bm, q, rg, nx, nz, y, seed, room=None, kind="lath"):
    """steel window of a bank: frame, one casement in it, slim bars, small panes that do not all shine the same way"""
    x0, x1, z0, z1, mt = q["x0"], q["x1"], q["z0"], q["z1"], "iblack"; t = .048; up = t if not q.get("rise") else 0.
    for a, e in ((x0, x0 + t), (x1 - t, x1)): bd(m, a, e, y - .012, y + .05, z0, z1, mt, rg, .16, .4, b=.004)
    bd(m, x0 + t, x1 - t, y - .012, y + .05, z0, z0 + .06, mt, rg, .45, .6, b=.004); up and bd(m, x0 + t, x1 - t, y - .012, y + .05, z1 - t, z1, mt, rg, .16, .5, b=.004); X = np.linspace(x0 + t, x1 - t, nx + 1); Z = np.linspace(z0 + .06, z1 - up, nz + 1); k0, k1 = max(1, nz // 3), max(2, nz * 2 // 3)
    for i in range(1, nx): h = .013 if nx % 2 == 0 and i == nx // 2 else .0085; bd(m, X[i] - h, X[i] + h, y - .004 - .006 * (h > .01), y + .034, Z[0], Z[-1], mt, rg, .14, .4, b=.003)
    for i in range(1, nz): h = .015 if i in (k0, k1) else .0085; bd(m, X[0], X[-1], y - .002 - .010 * (h > .01), y + .032, Z[i] - h, Z[i] + h, mt, rg, .28 if h > .01 else .18, .5, b=.003)
    for i in range(nx):
        for k in range(nz): pane(m, X[i] + .006, X[i + 1] - .006, Z[k] + .006, Z[k + 1] - .006, y + .016, "glassd", old=.55, n=(3, 3), seed=seed * 131 + i * 17 + k, tilt=.0016)
    m.box((x0 + x1) / 2 + .015, (x0 + x1) / 2 + .03, y - .03, y - .004, Z[k0] + .10, Z[k0] + .22, "brass", (.30, .22, .10), b=.003); q2 = dict(q, rise=0.) if q.get("rise") else q; q.get("rise") and lunette(m, q, mt, rg, seed, y=y - .01); yy = M(); inroom(yy, bm, q2, rg, kind, seed); m.merge(yy, Tm(0, y - .10, 0))
    if room is not None: rooms()[room].put(bm @ m.T @ Tm((x0 + x1) / 2, y - .02, z0, s=((x1 - x0), 1, (z1 - z0 + q.get("rise", 0) * .6) / 1.9)), ue_col=0, ue_shadow=1)
def shaftf(m, x, y, z0, z1, r, rg, col, flute=24, drums=(.27, .52, .76), taper=.15):
    """fluted shaft out of drums: true half round flutes that stop short of the ends, ridges knocked off up to where hands and carts reach"""
    ph = np.array([.02, .085, .15, .24, .37, .50, .63, .76, .85, .915]); d0 = np.sqrt(np.maximum(1 - ((ph - .5) / .415) ** 2, 0)); th = np.r_[((np.arange(flute)[:, None] + ph[None]) / flute).ravel(), 1 + ph[0] / flute] * 2 * np.pi; fl = np.r_[np.tile(d0, flute), d0[0]]; J_ = [z0 + (z1 - z0) * q for q in drums]
    z = np.unique(np.round(np.r_[np.linspace(z0, z1, int((z1 - z0) / .10)), z0 + np.array([.03, .05, .075, .11]), z1 - np.array([.03, .05, .075, .11]), [q + e for q in J_ for e in (-.012, -.004, .004, .012)]], 4)); T_, Z = np.meshgrid(th, z); t = np.clip((Z - z0) / (z1 - z0), 0, 1); R0 = r * (1 - taper * t ** 1.6); e = np.minimum(Z - z0, z1 - Z); s = np.sqrt(np.clip((e - .03) / .08, 0, 1)); F_ = np.tile(fl, (len(z), 1)); jn = np.min([np.abs(Z - q) for q in J_], 0) < .005; k_ = r * 2 * np.pi / flute
    P0 = np.c_[(x + R0 * np.cos(T_)).ravel(), (y + R0 * np.sin(T_)).ravel(), Z.ravel()]; k = fb(P0, 10., int(rg.integers(99)), 2).reshape(Z.shape); R1 = R0 - k_ * .40 * F_ * s - .005 * jn - (F_ < .3) * np.clip(k - .60, 0, 1) * (.02 + .10 * np.exp(-np.maximum(Z - z0 - .9, 0) / .5)) + .0016 * (fb(P0, 2., 7, 2).reshape(Z.shape) - .5); P = np.c_[(x + R1 * np.cos(T_)).ravel(), (y + R1 * np.sin(T_)).ravel(), Z.ravel()]; dr = sum((Z > q).astype(int) for q in J_); to = np.clip(rg.normal(1, .06, len(J_) + 1), .86, 1.12)[dr]
    m.add(P, gridf(len(th), len(z)), SMAT, uv=np.c_[(T_ * r).ravel(), (Z + dr * .71).ravel()], col=np.clip(col(P) * (to * (1 - .30 * F_ * s) * (1 - .45 * jn)).ravel()[:, None], .005, 1), sm=True)
def turned(m, prof, x, y, rg, col, n=72, mt=None):
    """round moulding with dents"""
    p = np.array(prof, float); th = np.linspace(0, 2 * np.pi, n + 1); T_, i = np.meshgrid(th, np.arange(len(p))); r, z = p[i, 0], p[i, 1]; P = np.c_[(x + r * np.cos(T_)).ravel(), (y + r * np.sin(T_)).ravel(), z.ravel()]; k = fb(P, 13., int(rg.integers(99)), 2); q = 1 - np.clip(k - .62, 0, 1) * .16; P[:, 0] = x + (P[:, 0] - x) * q; P[:, 1] = y + (P[:, 1] - y) * q; al = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; m.add(P, gridf(n + 1, len(p)), mt or SMAT, uv=np.c_[T_.ravel() * p[:, 0].max(), al[i].ravel()], col=np.clip(col(P), .005, 1), sm=True)
def ionic(m, x, y, z0, z1, r, rg, col):
    """capital: necking, egg moulding, two scrolls front and back with a waisted bolster between, abacus"""
    c = lambda P: col(P) * .95; h = z1 - z0; R_, zc, f = r * .60, z0 + h * .44, r * 1.02; turned(m, [(r, z0), (r * 1.06, z0 + .02), (r * 1.06, z0 + .045), (r * 1.0, z0 + .06), (r * 1.04, z0 + h * .26), (r * 1.30, z0 + h * .52), (r * 1.33, z0 + h * .60), (r * 1.2, z0 + h * .66)], x, y, rg, c); Bv, Bf = display._ball(12, 8)
    for i in range(24): a = i * math.pi / 12; o = np.array([x + r * 1.17 * math.cos(a), y + r * 1.17 * math.sin(a), z0 + h * .40]); V = Bv * (r * .085, r * .085, h * .15) + o; m.add(V, Bf, SMAT, col=np.clip(c(V) * .93, 0, 1), sm=True)
    for s in (-1, 1):
        cx = x + s * r * 1.12
        for sy in (-1, 1):
            t = np.linspace(0, 1, 84); a = 2 * np.pi * 2.55 * t; q = R_ * (np.exp(-1.75 * t) - .10 * t); yy = y + sy * f; P = np.c_[cx + s * q * np.sin(a), np.full(84, yy) - sy * .004, zc + q * np.cos(a)]; m.tube(P, np.linspace(R_ * .13, R_ * .045, 84), SMAT, np.clip(c(np.array([[cx, yy, zc]]))[0] * 1.04, 0, 1), n=8); m.push(Tm(cx, yy, zc, rx=90 if sy < 0 else -90)); m.lathe([(R_ * 1.0, -.03), (R_ * .98, -.012), (R_ * .16, -.012), (R_ * .15, .012), (R_ * .09, .022), (.0005, .025)], SMAT, np.clip(c(np.array([[cx, yy, zc]]))[0] * .74, 0, 1), n=36, cap=False); m.pop()
        yb = np.linspace(-f + .02, f - .02, 13); m.push(Tm(cx, y, zc, rx=90)); m.lathe([(R_ * (.72 + .26 * (abs(v) / f) ** 2.2) - .03 * (abs(v) < .035), v) for v in yb], SMAT, np.clip(c(np.array([[cx, y, zc]]))[0] * .85, 0, 1), n=36, cap=False); m.pop()
    ashlar(m, [(x - r * 1.12, x + r * 1.12, zc + R_ * .30, zc + R_ * .98, -y + f - .03)], rg, c, depth=y + f - .03, chip=.5)
    for sy in (-1, 1): m.tube([(x + v * r * 1.12, y + sy * f - sy * .004, zc + R_ * 1.0 - .035 * (1 - v * v)) for v in np.linspace(-1, 1, 17)], R_ * .12, SMAT, np.clip(c(np.array([[x, y - f, zc]]))[0] * 1.04, 0, 1), n=8)
    ashlar(m, [(x - r * 1.42, x + r * 1.42, z1 - .085, z1, -y + r * 1.16)], rg, c, depth=y + r * 1.16, chip=.8, b=.012)
def entabl(m, path, k, rg, col, l=1.55, prof=special.ENT):
    """entablature of single stones: open joints, stones not all of one tone, edges of the corona nibbled; dentils apart"""
    P = np.asarray(path, float); Q, st, J_ = [P[0]], [0], set(); n0 = 0
    for a, c in zip(P, P[1:]):
        L = np.linalg.norm(c - a); d = (c - a) / L; n = max(1, int(round(L / l)))
        for i in range(n):
            s0, s1 = L * i / n, L * (i + 1) / n
            for s in np.linspace(s0, s1, max(2, int((s1 - s0) / .085)) + 1)[1:-1]: Q.append(a + d * s); st.append(n0)
            if i < n - 1: Q += [a + d * (s1 - .004), a + d * s1, a + d * (s1 + .004)]; J_.add(len(Q) - 2); st += [n0, n0, n0 + 1]
            else: Q.append(c); st.append(n0)
            n0 += i < n - 1
    p = np.array(prof, float) * k; p = np.array([p[0]] + [p[i] + (p[i + 1] - p[i]) * t for i in range(len(p) - 1) for t in np.linspace(0, 1, max(1, int(np.hypot(*(p[i + 1] - p[i])) / .10)) + 1)[1:]]); K = len(p); m.sweep([tuple(q) for q in p], [tuple(q) for q in Q], SMAT, (1, 1, 1), cap=False); W = m.V[-1]; Ti = np.linalg.inv(m.T); V = W @ Ti[:3, :3].T + Ti[:3, 3]; Qa = np.repeat(np.array(Q), K, 0); D = V - Qa; D[:, 2] = 0; o = np.linalg.norm(D, axis=1); D = D / (o[:, None] + 1e-9); jo = np.repeat([i in J_ for i in range(len(Q))], K); e = np.r_[False, (p[1:-1, 0] > p[:-2, 0] - 1e-6) & (p[1:-1, 0] >= p[2:, 0] - 1e-6), False] & (p[:, 0] > .15 * k); e = np.tile(e, len(Q)); s = np.repeat(st, K); to = np.clip(rg.normal(1, .07, n0 + 1), .84, 1.14); off = rg.normal(0, .0016, n0 + 1); nb = fb(V, 11., 31, 2)
    V = V - D * (np.minimum(o, .007) * jo + off[s] + e * np.clip(nb - .58, 0, 1) * .11)[:, None]; m.V[-1] = V @ m.T[:3, :3].T + m.T[:3, 3]; m.C[-1] = np.clip(col(V) * (to[s] * np.where(jo, .5, 1.))[:, None], .005, 1)
    for a, c in zip(P, P[1:]):
        d = c - a; L = np.linalg.norm(d); d = d / L; T = np.eye(4); no = np.array([d[1], -d[0], 0]); T[:3, 0], T[:3, 1], T[:3, 3] = d, -no, a; n = int(L / (.19 * k)); m.push(T)
        for i in range(n):
            if rg.random() < .02: continue
            x = L * (i + .5) / n; w = L / n * .27; V = np.array([[x, -.15 * k, .82 * k]]); V = V @ T[:3, :3].T + T[:3, 3]; m.box(x - w, x + w, -.15 * k + rg.normal(0, .0015), 0, .77 * k + (.02 * k if rg.random() < .05 else 0), .87 * k, SMAT, np.clip(col(V)[0] * rg.uniform(.80, 1.0), 0, 1), b=.005, uo=(rg.random(), rg.random()))
        m.pop()
def tread(m, x0, x1, y0, y1, z0, z1, rg, mt="gran", col=GRAN, wear=.010, cx=None, nose=.012, w=.45):
    """a stone of a stair: nosing rounded and hollowed where everybody walks"""
    X = np.linspace(x0, x1, max(8, int((x1 - x0) / .06))); pr = [(y1, z1), ((y0 + y1) / 2, z1), (y0 + .06, z1), (y0 + nose, z1 - .001), (y0 + .003, z1 - nose * .45), (y0, z1 - nose), (y0, (z0 + z1) / 2), (y0, z0)]; cx = (x0 + x1) / 2 if cx is None else cx; V = []
    for y, z in pr: V.append(np.c_[X, np.full(len(X), y), np.full(len(X), z)])
    V = np.concatenate(V); h = np.exp(-((V[:, 0] - cx) / w) ** 2); f = np.exp(-np.maximum(V[:, 1] - y0, 0) / .10) * (V[:, 2] > z1 - nose - .002); k = fb(V, 12., int(rg.integers(99)), 2); V[:, 2] -= wear * h * f + .003 * f * k; V[:, 1] += (f > .8) * np.clip(k - .60, 0, 1) * .06; u = V[:, 0] + rg.random() * 3; al = np.r_[0, np.cumsum(np.hypot(*np.diff(np.array(pr), axis=0).T))]
    c = np.array(col) * rg.uniform(.88, 1.08) * (1 - .30 * np.clip(fb(V, 3., 5) * 1.6 - .5, 0, 1) - .25 * (V[:, 1] > y1 - .05) + .10 * h * f)[:, None]; m.add(V, gridf(len(X), len(pr))[:, ::-1], mt, uv=np.c_[u, np.repeat(al, len(X))], col=np.clip(c, 0, 1), sm=False)
    for x, s in ((x0, 1), (x1, -1)): p = [(x, y1, z0), (x, y0, z0), (x, y0, z1 - nose), (x, y0 + nose, z1), (x, y1, z1)]; m.poly(p if s > 0 else p[::-1], mt, np.array(col) * .85)
def oakleaf(m, w, h, rg, hand=1):
    """one leaf of a bank's entrance: heavy frame, three raised panels, brass at foot and hand, all of it touched for sixty years. hinge at x = 0"""
    mt, s, y1 = "pbrown", .125, .058; bd(m, 0, s, 0, y1, 0, h, mt, rg, .20, .3); bd(m, w - s, w, 0, y1, 0, h, mt, rg, .42, .4); zs = ((0, .26), (.92, 1.06), (1.74, 1.86), (h - .14, h)); br = np.array((.42, .30, .13))
    for a, e in zs: bd(m, s, w - s, .001, y1, a, e, mt, rg, .25 if a else .55, .4 if a else .6)
    for (_, a), (e, _) in zip(zs, zs[1:]):
        bd(m, s, w - s, .022, y1 - .01, a, e, mt, rg, .2, .45); bd(m, s + .055, w - s - .055, .006, y1 - .012, a + .055, e - .055, mt, rg, .22, .3, b=.014)
        for p in ((s, s + .018, a, e), (w - s - .018, w - s, a, e), (s + .018, w - s - .018, a, a + .018), (s + .018, w - s - .018, e - .018, e)): bd(m, p[0], p[1], .008, .024, p[2], p[3], mt, rg, .25, .5, b=.006)
    m.box(.012, w - .012, -.003, .001, .015, .235, "brass", br * .72, b=.0008); [m.push(Tm(x, -.003, z, rx=90)) or m.lathe([(.006, 0), (.0055, .0015), (.0004, .0026)], "brass", br * .6, n=10) or m.pop() for x in np.linspace(.04, w - .04, 6) for z in (.035, .215)]; hx = w - s / 2
    m.box(hx - .032, hx + .032, -.004, 0, 1.02, 1.42, "brass", br * .85, b=.0015); [m.push(Tm(hx, -.004, z, rx=90)) or m.lathe([(.020, 0), (.018, .006), (.010, .010), (.009, .050)], "brass", br, n=18, cap=False) or m.pop() for z in (1.08, 1.36)]; m.tube([(hx, -.058, z) for z in np.linspace(1.045, 1.395, 9)], [.010, .012, .0125, .0135, .014, .0135, .0125, .012, .010], "brass", br * 1.35, n=16)
def plate(m, x, z, w, h, y, lines_, rg, mt="brass", col=(.095, .072, .045), ink=(.78, .60, .30), font="Cinzel[wght].ttf"):
    """cast plate on four screws: dark ground, letters and border raised and rubbed bright. lines_ = (text, size, z from the middle)"""
    m.box(x - w / 2, x + w / 2, y - .008, y, z - h / 2, z + h / 2, mt, col, b=.0025); e = .008; [m.box(*q, y - .0100, y - .007, *t, mt, ink, b=.0008) for q, t in (((x - w / 2, x + w / 2), (z - h / 2, z - h / 2 + e)), ((x - w / 2, x + w / 2), (z + h / 2 - e, z + h / 2)), ((x - w / 2, x - w / 2 + e), (z - h / 2 + e, z + h / 2 - e)), ((x + w / 2 - e, x + w / 2), (z - h / 2 + e, z + h / 2 - e)))]
    for t, s, dz in lines_: special.text(m, t, s, x, y - .0080, z + dz, "satin", (.60, .47, .24), font, .0036, width=w * .80)
    for a in (-1, 1):
        for e in (-1, 1): m.push(Tm(x + a * (w / 2 - .016), y - .008, z + e * (h / 2 - .016), rx=90)); m.lathe([(.006, 0), (.005, .002), (.0004, .003)], mt, np.array(ink) * .7, n=12); m.pop()
def bank():
    """Harrow Valley Savings: two columns between corner piers, a porch behind them, the long side to the square with arched windows"""
    b = B["bank"]; m = M(); bm = bmat(b); rg = RG(1915); W, D, H, c = b.W, b.D, 9.4, b.W / 2; pw, bk, PZ = 1.35, 1.0, .55; hc = (7.7 - PZ) / 16; Z = lambda k: PZ + k * hc; kit.DK["bank"] = (.95, .95, .72, .30); kit.HW["bank"] = (W, False); T = H + 1.1
    G = np.array((.60, .82, .66))                          # green that copper and wet leave on stone
    def weather(tops, sills=(), seed=0, foot=.55, green=(), base=PZ, k=1.):
        S_ = [soil((1, 1, 1), t, sills if i == 0 else (), (), (), seed=seed + 13 * i, k=(.62 if i == 0 else .50) * k, base=base if i == 0 else -99, low=foot) for i, t in enumerate(tops)]
        def f(P):
            g = LIME * np.ones((len(P), 3))
            for s in S_: g = g * s(P)
            pal = np.clip(fb(P * [1, 1, .35], 1.3, seed + 3) * 1.8 - .75, 0, 1)[:, None]; g = g * (1 + .16 * pal)
            for x, z, l in green: q = np.clip(runs(P, x, z, .045, l, seed), 0, 1)[:, None] * .55; g = g * (1 - q + q * G * .8)
            mo = np.clip(np.exp(-np.maximum(P[:, 2] - base, 0) / .22) * (fb(P, 3.1, seed + 9) * 2 - .55), 0, 1)[:, None] * .45; return g * (1 - mo + mo * np.array((.66, .74, .55)))
        return f
    top = lambda f, z0: (lambda P: f(P) * np.where(P[:, 2] < z0, .75, 1)[:, None])
    core = lambda x0, x1, z0, z1, ops, y, col, s=0: mortar(m, x0, x1, z0, z1, ops, y=y, g=.06, col=lambda P: col(P) * np.array((.62, .60, .56)), seed=s, amp=.4)
    # ----- front: corner piers with their inner sides, plinth
    F1 = weather((7.42,), seed=3); [ashlar(m, courses(a, e, PZ + .115, 7.38, .455, .72, rg, odd=i, out=.0), rg, F1, b=.011, nick=0) for i, (a, e) in enumerate(((0, pw), (W - pw, W)))]; [core(a, e, -.3, 7.7, (), .014, F1, i) for i, (a, e) in enumerate(((0, pw), (W - pw, W)))]
    for i, (p, q) in enumerate((((pw, 0), (pw, bk + .05)), ((W - pw, bk + .05), (W - pw, 0)))): X, l = seg(p, q); m.push(X); ashlar(m, courses(0, l, PZ + .115, 7.38, .455, .72, rg, odd=i + 1), rg, weather((7.42,), seed=21 + i), b=.011, nick=0); core(0, l, -.3, 7.7, (), .014, weather((7.7,), seed=5), 7); m.pop()
    for i, (p, q) in enumerate((((pw, 0), (pw, bk + .05)), ((W - pw, bk + .05), (W - pw, 0)))): X, l = seg(p, q); m.push(X); ashlar(m, [((.122, bk + .01) if i == 0 else (.04, l - .122)) + (PZ, PZ + .115, .045)], rg, weather((7.42,), seed=21 + i), b=.022, depth=.10, nick=0); m.pop()          # the foot stone runs on round the inner side, behind the front one (STORE 114)
    for a, e in ((0, pw), (W - pw, W)): ashlar(m, [(a - .03 * (a > 1), e + .03 * (a < 1), 7.38, 7.47, .045), (a - .05 * (a > 1), e + .05 * (a < 1), 7.47, 7.60, .075), (a - .03 * (a > 1), e + .03 * (a < 1), 7.60, 7.70, .05)], rg, F1, depth=1.08, b=.012)
    gw = weather((PZ + .4,), seed=8, base=-.05, foot=.7); gx = lambda P: gw(P) / LIME * GRAN; st = (c - 1.62, c + 1.62)
    ashlar(m, courses(0, W, -.36, PZ, .455, 1.15, rg, [dict(x0=st[0], x1=st[1], z0=-1, z1=2)], out=.065), rg, gx, mt="gran", b=.010, depth=.12); core(0, W, -.36, PZ, [dict(x0=st[0], x1=st[1], z0=-1, z1=2)], .0, F1, 3); n = 7; [ashlar(m, [(W * i / n, W * (i + 1) / n, PZ, PZ + .115, .045)], rg, F1, b=.022, depth=.12) for i in range(n) if not (st[0] - .9 < W * (i + .5) / n < st[1] + .9)]
    # ----- the wall behind the columns (the lining of an opening starts behind the 6 cm deep blocks, else two layers of stone lie on each other there)
    door = dict(x0=c - 1.02, x1=c + 1.02, z0=0., z1=Z(6), rise=0); wins = [dict(x0=c - .86, x1=c + .86, z0=Z(9), z1=Z(14), rise=0)] + [dict(x0=x - .62, x1=x + .62, z0=Z(a), z1=Z(e), rise=0) for x in (pw + 1.05, W - pw - 1.05) for a, e in ((2, 8), (10, 14))]; B2 = weather((7.7, 3.72), [(q["x0"], q["x1"], q["z0"] - .1) for q in wins], seed=11, green=[(c - 1.36, 2.2, .7), (c + 1.36, 2.2, .7)]); bmt = lambda P: B2(P) * .97
    m.push(Tm(0, bk, 0)); ashlar(m, courses(pw - .05, W - pw + .05, PZ, 7.7, hc, .92, rg, [door] + wins), rg, bmt, b=.005, j=.0032); core(pw - .05, W - pw + .05, PZ, 7.7, [door] + wins, .012, bmt, 5); K_ = ("lath", "blind", "lath", "blind", "lath")
    for i, q in enumerate(wins):
        lining(m, q, .052, .17, B2); w = .15; [ashlar(m, [(q["x0"] - w, q["x0"], q["z0"], q["z1"], .035), (q["x1"], q["x1"] + w, q["z0"], q["z1"], .035), (q["x0"] - w - .02, q["x1"] + w + .02, q["z1"], q["z1"] + .17, .045), (q["x0"] - w - .05, q["x1"] + w + .05, q["z1"] + .17, q["z1"] + .235, .095)], rg, bmt, b=.010)]; wsill(m, dict(q, x0=q["x0"] - w + .04, x1=q["x1"] + w - .04), rg, SMAT, col=tuple(LIME * .95), h=.12, out=.10); ironwin(m, bm, q, rg, 4, (5, 6, 4, 6, 4)[i], .12, 60 + i, (3, 0, None, 3, None)[i] if i else 3, K_[i])
    w = .22; ashlar(m, [(door["x0"] - w, door["x0"], PZ, door["z1"], .05), (door["x1"], door["x1"] + w, PZ, door["z1"], .05), (door["x0"] - w, door["x1"] + w, door["z1"], door["z1"] + .24, .055)], rg, bmt, b=.014); ashlar(m, [(door["x0"] - .30, door["x1"] + .30, Z(6) + .24, Z(6) + .30, .12), (door["x0"] - .36, door["x1"] + .36, Z(6) + .30, Z(6) + .40, .24), (door["x0"] - .33, door["x1"] + .33, Z(6) + .40, Z(6) + .45, .20)], rg, B2, b=.012); lining(m, dict(door, z0=PZ), .052, .24, B2)
    for s in (-1, 1): x = c + s * 1.16; console(m, x, Z(6) + .24, .20, .56, .15, -.05, LIME * .86)
    # door: frame, two leaves, a grille over them, plates beside
    zt = PZ + 2.36; mt = "pbrown"; m.push(Tm(0, .12, 0)); [bd(m, a, e, -.02, .10, PZ, Z(6), mt, rg, .3, .4, b=.006) for a, e in ((door["x0"], door["x0"] + .055), (door["x1"] - .055, door["x1"]))]; bd(m, door["x0"] + .055, door["x1"] - .055, -.03, .10, zt, zt + .075, mt, rg, .3, .5, b=.008); bd(m, door["x0"] + .055, door["x1"] - .055, -.02, .10, Z(6) - .05, Z(6), mt, rg, .2, .4, b=.006); lw = (door["x1"] - door["x0"] - .11) / 2 - .004
    for s in (1, -1): lf = M(); oakleaf(lf, lw, zt - PZ - .012, RG(77 + s)); m.merge(lf, Tm(door["x0"] + .057 if s > 0 else door["x1"] - .057, .012, PZ + .008, s=(s, 1, 1)))
    gz0, gz1, g0, g1 = zt + .075, Z(6) - .05, door["x0"] + .055, door["x1"] - .055; n = 13; pane(m, g0, g1, gz0, gz1, .05, "glassd", old=.8, seed=4); [m.box(g0 + (g1 - g0) * i / n - .005, g0 + (g1 - g0) * i / n + .005, .010, .024, gz0, gz1, "iblack", (.3, .4, .5), b=.002) for i in range(1, n)]; [m.push(Tm(g0 + (g1 - g0) * (i + .5) / n, .017, (gz0 + gz1) / 2, rx=90)) or m.lathe([(.046, -.006), (.050, 0), (.046, .006), (.036, .006), (.032, 0), (.036, -.006), (.046, -.006)], "iblack", (.35, .4, .4), n=24, cap=False) or m.pop() for i in range(n)]; m.box(g0, g1, .3, .32, PZ, Z(6), "matte", (.02, .018, .015), b=0); m.pop()
    plate(m, c - 1.55, 2.02, .30, .40, -.0, (("HARROW VALLEY", .026, .125), ("SAVINGS", .036, .075), ("MON to THUR  9 to 3", .021, .010), ("FRIDAY  9 to 6", .021, -.030), ("SATURDAY  9 to 12", .021, -.070), ("closed on holidays", .017, -.125)), rg)
    x, z = c + 1.56, 1.78; m.box(x - .19, x + .19, -.022, 0, z - .24, z + .24, "brass", (.095, .072, .045), b=.006); m.box(x - .135, x + .135, -.034, -.02, z - .165, z + .055, "brass", (.40, .30, .14), b=.006); m.tube(spl([(x - .07, -.034, z - .02), (x - .07, -.075, z - .03), (x, -.080, z - .035), (x + .07, -.075, z - .03), (x + .07, -.034, z - .02)], 5), .0085, "brass", (.55, .41, .18), n=12); special.text(m, "NIGHT DEPOSIT", .044, x, -.0220, z + .125, "satin", (.60, .47, .24), "Cinzel[wght].ttf", .0040, width=.33); m.push(Tm(x + .10, -.034, z - .12, rx=90)); m.lathe([(.014, 0), (.013, .004), (.004, .005)], "brass", (.5, .38, .17), n=16); m.pop(); m.pop()
    # floor, steps, ceiling of the porch: the floor carries, so it is a thing of its own
    fm = M(); nx = 6; [tread(fm, pw + (W - 2 * pw) * i / nx + .0015, pw + (W - 2 * pw) * (i + 1) / nx - .0015, .0, bk * .5, PZ - .20, PZ + .003 + rg.normal(0, .0008), rg, cx=c, wear=.007) for i in range(nx)]; [tread(fm, pw + (W - 2 * pw) * i / nx + .0015, pw + (W - 2 * pw) * (i + 1) / nx - .0015, bk * .5 + .003, bk + .22, PZ - .20, PZ + .003 + rg.normal(0, .0008), rg, cx=c, wear=.003) for i in range(nx)]
    for i in range(1, 4):
        z1, y0 = PZ - i * PZ / 4, -.31 * i
        for a, e in ((st[0], c + .35 * (-1) ** i), (c + .35 * (-1) ** i, st[1])): tread(fm, a + .0015, e - .0015, y0, y0 + .33, -.30, z1, rg, cx=c, wear=.013, w=.55)
    finish(fm, "bank_steps", bm, ue_col=1)
    # handrails: 1.13 m from the middle = beside the foot of the columns, whose square stone begins at 1.206 (STORE 112)
    for s in (-1, 1): x = c + s * 1.13; P = spl([(x, .10, PZ + .90), (x, -.05, PZ + .90), (x, -.93, .90), (x, -1.03, .84), (x, -1.03, .72)], 6); m.tube(P, .021, "iblack", (.55, .35, .4), n=14); [m.tube([(x, y_, z_), (x, y_, z2_)], .016, "iblack", (.35, .6, .5), n=12) for y_, z_, z2_ in ((.04, PZ, PZ + .90), (-.76, .13, .985 + .02))]; [m.lathe([(.045, z_), (.043, z_ + .010), (.022, z_ + .016)], "iblack", (.4, .7, .5), n=20, at=(x, y_, 0)) for y_, z_ in ((.04, PZ + .003), (-.76, .138))]
    m.push(Tm(0, 0, 7.695, rx=90)); cl = lambda P: LIME * (.62 - .25 * fb(P, 1.6, 4))[:, None]; k = 5; [ashlar(m, [(pw + (W - 2 * pw) * i / k, pw + (W - 2 * pw) * (i + 1) / k, -bk - .02, -.06, 0.)], rg, cl, b=.014, nick=0) for i in range(k)]; m.pop()
    # ----- columns
    for x in (c - 1.75, c + 1.75):
        ashlar(m, [(x - .40 * 1.36 + .015, x + .40 * 1.36 - .015, -.30, PZ, .110)], rg, gx, mt="gran", b=.012, depth=.10, nick=0)          # granite under the square stone, down to the ground: it hung in the air beside the steps
        cw = weather((7.3,), seed=int(x * 7), foot=.35); y = .42; r = .40; ashlar(m, [(x - r * 1.36, x + r * 1.36, PZ, PZ + .165, -y + r * 1.36)], rg, cw, depth=y + r * 1.36, b=.012); a = np.linspace(-90, 90, 9); o = PZ + .165; tor = lambda r_, z_, h_: [(r_ + h_ * math.cos(math.radians(q)), z_ + h_ + h_ * math.sin(math.radians(q))) for q in a]
        turned(m, [(r * 1.1, o)] + tor(r * 1.18, o, .052) + [(r * 1.17, o + .110), (r * 1.10, o + .128), (r * 1.08, o + .150), (r * 1.13, o + .165)] + tor(r * 1.10, o + .168, .034) + [(r * 1.06, o + .242), (r * 1.0, o + .268)], x, y, rg, cw); shaftf(m, x, y, o + .266, 7.28, r, rg, cw); ionic(m, x, y, 7.275, 7.7, r * .85, rg, weather((7.7,), seed=5, foot=0.))
    # ----- entablature and parapet round both free sides
    k = 1.35; N_ = "HARROW VALLEY SAVINGS"; xs = np.linspace(c - 3.9, c + 3.9, 17); fz = weather((7.7 + .88 * k, 7.7 + .28 * k), seed=17, foot=0., green=[(float(x), 8.27, rg.uniform(.10, .3)) for x in xs if rg.random() < .7]); entabl(m, [(0, 0, 7.7), (W, 0, 7.7), (W, D, 7.7)], k, rg, fz); m.box(.02, W - .02, .03, bk + .2, 7.71, 9.27, "mortar", (.3, .29, .26), b=0)
    special.text(m, N_, .36, c, -.052, 8.27, "matte", (.085, .075, .055), depth=.034, width=W - 1.6); pf = weather((T,), seed=31, foot=.25, base=H - .1); ashlar(m, courses(0, W, 9.26, T, .41, 1.25, rg, [dict(x0=c - 1.6, x1=c + 1.6, z0=0, z1=99)]), rg, pf); core(0, W, 9.2, T, (), .014, pf, 9)
    ashlar(m, [(c - 1.6, c - .55, 9.26, T + .20, .05), (c - .55, c + .55, 9.26, T + .20, .05), (c + .55, c + 1.6, 9.26, T + .20, .05), (c - 1.6, c, T + .20, T + .52, .05), (c, c + 1.6, T + .20, T + .52, .05)], rg, pf, depth=.30); special.text(m, "1915", .34, c, -.05, T - .33, SMAT, tuple(LIME * .42), depth=.012); coping(m, c - 1.66, c + 1.66, -.10, .34, T + .52, rg, SMAT, col=LIME * .9, l=1.1, h=.10)
    for a, e in ((-.0, c - 1.6), (c + 1.6, W + .06)): coping(m, a, e, -.075, .30, T, rg, SMAT, col=LIME * .9, l=1.2, h=.11)
    # ----- the long side
    m.push(special.PL(W, D)["R"]); X = (.45, 4.85, 8.55, 12.25, 15.95, 19.5); so = [dict(x0=x - .8, x1=x + .8, z0=Z(2), z1=Z(11), rise=.79, zt=Z(14)) for x in (3.0, 6.7, 10.4, 14.1)]; S_ = weather((7.7,), [(q["x0"] - .1, q["x1"] + .1, q["z0"] - .12) for q in so], seed=41)
    core(0, D, PZ, 7.7, so, .014, S_, 13); sp_ = [0] + [v for x in X for v in (x - .38, x + .38)] + [D]
    for a, e in zip(sp_[::2], sp_[1::2]): e - a > .06 and ashlar(m, courses(a, e, PZ, 7.7, hc, .95, rg, so, ring=.36), rg, S_, b=.006)
    for x in X: ashlar(m, courses(x - .38, x + .38, PZ + .24, 7.40, hc, .9, rg, out=.13), rg, S_, b=.010, depth=.03, nick=0); ashlar(m, [(x - .43, x + .43, PZ + .10, PZ + .24, .18), (x - .40, x + .40, 7.40, 7.47, .155), (x - .45, x + .45, 7.47, 7.60, .20), (x - .42, x + .42, 7.60, 7.70, .16)], rg, S_, b=.012, depth=.03)
    for i, q in enumerate(so): lining(m, q, .052, .24, S_); voussoirs(m, q, rg, S_); wsill(m, q, rg, SMAT, col=tuple(LIME * .95), h=.14, out=.10); ironwin(m, bm, q, rg, 4, 8, .17, 80 + i, (3, None, 0, None)[i], ("lath", "lath", "blind", "shut")[i])
    ashlar(m, courses(0, D, -.80, PZ, .45, 1.2, rg, out=.065), rg, gx, mt="gran", b=.010, depth=.12); core(0, D, -.80, PZ, (), 0, F1, 4); n = 13; ashlar(m, [(D * i / n, D * (i + 1) / n, PZ, PZ + .10, .045) for i in range(n)], rg, S_, b=.020, depth=.10); ashlar(m, courses(0, D, 9.26, T, .41, 1.3, rg), rg, pf); core(0, D, 9.2, T, (), .014, pf, 6); coping(m, -.06, D, -.075, .30, T, rg, SMAT, col=LIME * .9, l=1.25, h=.11)
    lines(m, [(4.4, -.15, 1.0), (4.4, -.15, 6.9), (4.4, -.02, 7.2)], .011, rg, (.20, .19, .17)); m.pop()
    b.top = H; nb = b.k.get("own", ""); b.k["own"] = "R"; build.rear(m, b, bm, R(b), T); roof(m, b, D, R(b, 4), b.top, T - b.top - .02); b.k["own"] = nb; special.lampion(m, c, .55, 7.68, bm, L=2.6); finish2(m, "bank", bm); print("T bank", m.tris(), f"{time.time() - T0:.0f}s", flush=True)
def balusf(m, x0, x1, z, h, y, rg, col, d=.24):
    """balustrade: rail and foot of single stones, turned balusters with dents"""
    n = max(1, round((x1 - x0) / 1.1)); X = np.linspace(x0, x1, n + 1); R_ = lambda a, e, o: [(p, q, a, e, -y + d / 2 + o) for p, q in zip(X, X[1:])]; ashlar(m, R_(z, z + .12, 0), rg, col, depth=y + d / 2, b=.010); ashlar(m, R_(z + h - .12, z + h, .03), rg, col, depth=y + d / 2 + .03, b=.018); k = max(1, int((x1 - x0) / .235)); pr = [(.062, .12), (.062, .15), (.046, .165), (.040, .20), (.058, .25), (.074, .32), (.070, .38), (.046, .48), (.036, .54), (.050, .56), (.050, .58), (.040, .60), (.058, h - .15), (.062, h - .12)]
    for i in range(k): turned(m, [(r, z + q) for r, q in pr], x0 + (x1 - x0) * (i + .5) / k, y, rg, col, n=20)
def townhall():
    """Town Hall, 1897: brick by brick, stone foot, quoins and belts, four columns, clock tower. The square looks at it from all sides but the back"""
    b = B["townhall"]; m = M(); bm = bmat(b); rg = RG(1897); W, D, H, c = b.W, b.D, 9.6, b.W / 2; P = special.PL(W, D); kit.DK["townhall"] = (.95, .95, .72, .30); kit.HW["townhall"] = (W, False); sets, tint = BRK["red2"]; STN = LIME * 1.02; E0 = H - .25
    def st(top, seed=0, sills=(), base=-1.35, foot=.5, k=.6): s = soil((1, 1, 1), top, sills, seed=seed, k=k, base=base, low=foot); return lambda P_: STN * s(P_) * (1 + .14 * np.clip(fb(P_ * [1, 1, .4], 1.3, seed + 3) * 1.8 - .75, 0, 1))[:, None]
    side = [1.95, 4.15, 6.35]; w_ = lambda x, z, h, r=0., w=1.12: dict(x0=x - w / 2, x1=x + w / 2, z0=build.snap(z), z1=build.snap(z + h), rise=r, **({} if r else dict(ring=.265, skew=.17))); lo, up = (.85, 2.66), (5.92, 2.03); xf = [q for x in side for q in (x, W - x)]; sx = (2.2, 5.4, 8.6, 11.8)
    dr = dict(x0=c - .98, x1=c + .98, z0=-.02, z1=3.14, rise=0, ring=0., door=1); OP = dict(F=[w_(x, *lo) for x in xf + [c - 2.35, c + 2.35]] + [w_(x, *up, .558) for x in xf] + [w_(x, *up, .623, 1.25) for x in (c - 2.35, c, c + 2.35)] + [dr], L=[w_(x, *q) for x in sx for q in (lo, (*up, .558))], R=[w_(x, *q) for x in sx for q in (lo, (*up, .558))], B=[w_(x, *q) for x in (2.2, 5.5, 8.8, 14.2, 17.5, 20.8) for q in (lo, (*up, .558))])
    kinds = ["blind", "lath", "none", "blind", "pair", "lath", "half", "none", "things", "blind"]; nw = 0
    for s, L_ in (("F", W), ("R", D), ("L", D), ("B", W)):
        ops = OP[s]; m.push(P[s]); far = s == "B"; sd = ord(s); sl = [(q["x0"] - .1, q["x1"] + .1, q["z0"] - .1) for q in ops if "door" not in q]; so = soil(tint, E0, sl, [(q["x0"] + .3, q["z0"] - .1, .5) for q in ops if rg.random() < .16], [(.3, .25), (L_ - .3, .22)], seed=sd % 71, k=1., base=-.1); tone = lambda Q: (.80 + .42 * vn(Q, 1.1, sd))[:, None] * np.ones(3); fs = st(E0, sd, sl)
        if far: wall(m, 0, L_, -.1, E0, "red", [dict(q, rev=.16) for q in ops], g=.2, col=so)
        else:
            lay = Lay(sd); field(lay, .30, L_ - .30, 0, E0, ops, bond=6, ring=2 * (.1016 + J) + .006); [archring(lay, q, 2, y=-.004, tone=.94) for q in ops if q["rise"]]
            mend = vn(np.array([(q[0], 0, q[1]) for q in lay.L]), .5, sd + 4)
            for i, q in enumerate(lay.L):
                if mend[i] > .80 and rg.random() < .7: lay.L[i] = q[:7] + ("dark", np.array((.82, .72, .68)) * rg.uniform(.9, 1.1))
            lay.draw(m, sets, tone, so, fine=False, depth=.115); mortar(m, 0, L_, -.02, E0, ops, col=lambda Q: so(Q) * np.array([.86, .92, .90]), seed=sd, g=.032)
        # quoins, foot, belts
        n = int((E0 - .02) / .353); [ashlar(m, [(0, a, i * .353, (i + 1) * .353, .035), (L_ - a, L_, i * .353, (i + 1) * .353, .035)], rg, fs, b=.014, depth=.06) for i in range(n) for a in ((.52, .32)[(i + (s in "LR")) % 2],)]; sk = [dict(x0=c - 4.62, x1=c + 4.62, z0=-9, z1=9)] if s == "F" else ()
        ashlar(m, courses(0, L_, -1.95, -.16, .447, .98, rg, sk, out=.05), rg, fs, b=.012, depth=.10, res=.12); core = lambda z0, z1: mortar(m, 0, L_, z0, z1, (), y=-.03, g=.08, col=lambda Q: fs(Q) * .6, seed=sd, amp=.3); core(-1.95, -.05); J2 = lambda a, e, o, b_, l=1.5: ashlar(m, courses(0, L_, a, e, 9, l, rg, out=o), rg, fs, b=b_, depth=.10); J2(-.16, .0, .085, .030); J2(5.0, 5.11, .05, .012); J2(5.11, 5.25, .085, .022); J2(5.715, 5.83, .055, .014)
        for q in ops:
            if "door" in q: continue
            jambs(m, q, col=tuple(np.array(tint) * .9)); nw += 1; half = q["rise"] > .3; wsill(m, q, rg, SMAT, col=tuple(STN)); sash(m, bm, dict(q, rise=0.) if half else q, "pcream", rg, (2, 2), int(rg.integers(10)), 0., seed=1897 + nw, flip=1 if nw % 2 else -1); half and lunette(m, q, "pcream", rg, nw); inroom(m, bm, q, rg, kinds[nw * 7 % 10], 700 + nw)
            if half: x = (q["x0"] + q["x1"]) / 2; z = q["z1"] + q["rise"]; k = M(); k.prism([(-.085, -.02), (.085, -.02), (.125, .30), (-.125, .30)], -.055, .06, SMAT, tuple(STN * rg.uniform(.82, 1.02))); m.merge(k, Tm(x, 0, z)); ashlar(m, [(q["x0"] - .24, q["x0"], q["z1"] - .16, q["z1"], .03), (q["x1"], q["x1"] + .24, q["z1"] - .16, q["z1"], .03)], rg, fs, b=.010)
            else: x = (q["x0"] + q["x1"]) / 2; stonelintel(m, q, rg, STN, rg.random() < .15, SMAT); k = M(); k.prism([(-.09, -.005), (.09, -.005), (.13, .33), (-.13, .33)], -.075, .02, SMAT, tuple(STN * rg.uniform(.85, 1.02))); m.merge(k, Tm(x, 0, q["z1"]))
        if s in "LR": star_ = [star(m, x, 5.46, rg) for x in (3.8, 7.0, 10.2)]
        m.pop()
    fe = st(E0 + .86, 21, base=-99, foot=0.); entabl(m, [(0, 0, E0), (W, 0, E0), (W, D, E0), (0, D, E0), (0, 0, E0)], 1., rg, fe, l=1.6); special.hip(m, W, D, H + .95, 4.2, over=.42)
    # ----- portico: foot, floor, steps
    py = -3.1; y0 = py - .7; x0, x1 = c - 4.6, c + 4.6; fp = st(-.05, 31); fm = M()
    for (p, q) in (((x0, 0), (x0, y0)), ((x0, y0), (x1, y0)), ((x1, y0), (x1, 0))): X, l = seg(p, q); m.push(X); ashlar(m, courses(0, l, -1.95, -.13, .455, 1.0, rg, out=0.), rg, fp, b=.012); mortar(m, 0, l, -1.95, -.05, (), y=.014, g=.08, col=lambda Q: fp(Q) * .6, seed=7, amp=.3); m.pop()
    nx, ny = 8, 4; Y = np.linspace(y0 - .04, .16, ny + 1); [tread(fm, x0 - .04 + (x1 - x0 + .08) * i / nx + .0015, x0 - .04 + (x1 - x0 + .08) * (i + 1) / nx - .0015, Y[k] + .0015, Y[k + 1] - .0015, -.13, .004 + rg.normal(0, .0009), rg, mt=SMAT, col=STN * .86, cx=c, wear=.007 if k == 0 else .002, w=1.1) for i in range(nx) for k in range(ny)]
    for i in range(1, 10):
        z1 = -.15 * i; y = y0 - .34 * i; e = np.linspace(c - 4.1, c + 4.1, 5) + np.r_[0, rg.uniform(-.35, .35, 3), 0]; [tread(fm, a + .0015, q - .0015, y - .02, y + .345, z1 - .15 - (.35 if i > 7 else .03), z1, rg, cx=c + .5 * (-1) ** i, wear=.013, w=1.0) for a, q in zip(e, e[1:])]
    finish(fm, "townhall_steps", bm, ue_col=1)
    for x in (c - 4.52, c + 4.1):
        X, l = seg((x, 0), (x, 1)) if False else (np.eye(4), 0); n = 3; ye = y0 - 3.06 - .10
        for sx_, (p, q) in enumerate((((x, y0), (x, ye)), ((x, ye), (x + .42, ye)), ((x + .42, ye), (x + .42, y0)))): X, l = seg(p, q); m.push(X); ashlar(m, courses(0, l, -1.95, -.10, .46, .95, rg), rg, fp, b=.012); mortar(m, 0, l, -1.95, -.1, (), y=.014, g=.08, col=lambda Q: fp(Q) * .6, seed=9, amp=.3); m.pop()
        Yc = np.linspace(ye - .05, y0 - .04, n + 1); [tread(m, x - .05, x + .47, a + .0015, q - .0015, -.10, .02 + rg.normal(0, .001), rg, mt=SMAT, col=STN, wear=.002) for a, q in zip(Yc, Yc[1:])]; special.globe(m, x + .21, ye + .28, .02)
    for t in (0, 1): Q = [(c, y0 + .02, .0), (c, y0 + .02, .90), (c, y0 - .10, .905), (c, y0 - 3.0, .905 - 1.32), (c, y0 - 3.12, .85 - 1.35)]; t or m.tube(spl(Q[1:], 6), .023, "brass", (.46, .35, .17), n=14)
    [m.tube([(c, y0 - q, -.15 * math.ceil(max(q - .001, 0) / .34) - .02 if q > .05 else 0.), (c, y0 - q, .905 - .455 * max(q - .10, 0))], .017, "brass", (.40, .30, .14), n=12) for q in (.03, 1.2, 2.2, 2.98)]
    # columns, beams, balcony
    cols = [c - 3.7, c - 1.35, c + 1.35, c + 3.7]; r = .31; yc = py - .15
    for i, x in enumerate(cols):
        f = st(4.5, 40 + i, base=0., foot=.35); ashlar(m, [(x - r * 1.36, x + r * 1.36, 0., .13, -yc + r * 1.36)], rg, f, depth=yc + r * 1.36, b=.012); a = np.linspace(-90, 90, 9); tor = lambda r_, z_, h_: [(r_ + h_ * math.cos(math.radians(q)), z_ + h_ + h_ * math.sin(math.radians(q))) for q in a]
        turned(m, [(r * 1.1, .13)] + tor(r * 1.18, .13, .042) + [(r * 1.16, .218), (r * 1.08, .235), (r * 1.08, .250), (r * 1.12, .262)] + tor(r * 1.10, .264, .027) + [(r * 1.05, .322), (r, .342)], x, yc, rg, f); shaftf(m, x, yc, .34, 4.42, r, rg, f, flute=20); ionic(m, x, yc, 4.415, 4.75, r * .85, rg, st(4.75, 5, base=-99, foot=0.))
        if i in (0, 3): ashlar(m, [(x - .26, x + .26, z, z + .43, .10) for z in np.arange(.20, 4.4, .43)] + [(x - .30, x + .30, 0., .20, .14), (x - .30, x + .30, 4.50, 4.75, .14)], rg, f, b=.010, depth=.02)
    x0, x1 = c - 4.25, c + 4.25; fb_ = st(4.75 + .81, 51, base=-99, foot=0.); m.box(x0 + .12, x1 - .12, py - .44, .0, 4.76, 5.65, "mortar", (.4, .38, .33), b=0); entabl(m, [(x0 + .1, 0, 4.75), (x0 + .1, py - .46, 4.75), (x1 - .1, py - .46, 4.75), (x1 - .1, 0, 4.75)], .92, rg, fb_, l=1.7); m.box(x0, x1, py - .5, 0, 5.8, 5.84, "cement", (.5, .48, .44), b=0)
    fbal = st(6.62, 61, base=5.84, foot=.4); balusf(m, x0 + .5, c - 1.6, 5.84, .78, py - .35, rg, fbal); balusf(m, c - 1.1, c + 1.1, 5.84, .78, py - .35, rg, fbal); balusf(m, c + 1.6, x1 - .5, 5.84, .78, py - .35, rg, fbal); [ashlar(m, [(x - .25, x + .25, 5.84, 6.70, -py + .60)], rg, fbal, depth=py - .10, b=.014) or ashlar(m, [(x - .29, x + .29, 6.70, 6.79, -py + .64)], rg, fbal, depth=py - .06, b=.02) for x in (x0 + .25, x1 - .25, c - 1.35, c + 1.35)]
    for x in (x0 + .25, x1 - .25): m.push(np.array([[0, -1, 0, x], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])); balusf(m, py - .1, -.1, 5.84, .78, 0., rg, fbal); m.pop(); turned(m, [(.12, 6.79), (.10, 6.85), (.24, 7.0), (.25, 7.1), (.12, 7.25), (.05, 7.35), (.002, 7.42)], x, py - .35, rg, fbal, n=32)
    special.text(m, "TOWN HALL", .34, c, py - .487, 5.10, "matte", (.085, .075, .055), depth=.034); n = int((x1 - x0 - .4) / .085); [bd(m, x0 + .2 + i * .085, x0 + .2 + (i + 1) * .085 - .003, py - .40, 0, 4.725 + rg.normal(0, .001), 4.75, "pcream", rg, .2, .35, b=.003, grain=1) for i in range(n)]; special.lampion(m, c, py / 2, 4.73, bm)
    # entrance
    w = .22; fd = st(3.55, 71, base=0.); ashlar(m, [(dr["x0"] - w, dr["x0"], 0, dr["z1"], .07), (dr["x1"], dr["x1"] + w, 0, dr["z1"], .07), (dr["x0"] - w - .03, dr["x1"] + w + .03, dr["z1"], dr["z1"] + .26, .08), (dr["x0"] - .30, dr["x1"] + .30, dr["z1"] + .26, dr["z1"] + .34, .15), (dr["x0"] - .36, dr["x1"] + .36, dr["z1"] + .34, dr["z1"] + .45, .25)], rg, fd, b=.014); lining(m, dict(dr, z0=0), 0, .26, fd); m.push(Tm(0, .13, 0)); zt = 2.42; mt = "pbrown"
    [bd(m, a, e, -.02, .10, 0, dr["z1"], mt, rg, .3, .4, b=.006) for a, e in ((dr["x0"], dr["x0"] + .055), (dr["x1"] - .055, dr["x1"]))]; bd(m, dr["x0"] + .055, dr["x1"] - .055, -.03, .10, zt, zt + .08, mt, rg, .3, .5, b=.008); bd(m, dr["x0"] + .055, dr["x1"] - .055, -.02, .10, dr["z1"] - .05, dr["z1"], mt, rg, .2, .4, b=.006); lw = (dr["x1"] - dr["x0"] - .11) / 2 - .004
    for s in (1, -1): lf = M(); oakleaf(lf, lw, zt - .016, RG(97 + s)); m.merge(lf, Tm(dr["x0"] + .057 if s > 0 else dr["x1"] - .057, .012, .010, s=(s, 1, 1)))
    gx = np.linspace(dr["x0"] + .055, dr["x1"] - .055, 5); [pane(m, p, q, zt + .08, dr["z1"] - .05, .05, "glassd", old=.9, seed=30 + i, n=(4, 4)) for i, (p, q) in enumerate(zip(gx, gx[1:]))]; [bd(m, q - .011, q + .011, .03, .08, zt + .08, dr["z1"] - .05, mt, rg, .2, .4, b=.003) for q in gx[1:-1]]; m.box(dr["x0"], dr["x1"], .3, .32, 0, dr["z1"], "matte", (.03, .026, .02), b=0); m.pop()
    plate(m, c - 1.62, 1.72, .34, .44, -.0, (("TOWN HALL", .040, .140), ("office of the clerk", .024, .085), ("MON to FRI", .024, .010), ("half past 8 to 5", .024, -.035), ("council meets the first", .020, -.105), ("Tuesday at 7", .020, -.140)), rg)
    # ----- tower: bricks up to the clock
    ty, s, z0, z1 = 4.4, 2.45, H + .9, 15.6; q = dict(x0=-.6, x1=.6, z0=12.6, z1=14.1, rise=.598)
    for a in range(4):
        m.push(Tm(c, ty, 0)); m.push(Tm(rz=90 * a)); m.push(Tm(0, -s, 0)); so = soil(tint, z1 - .3, [(-.7, .7, 12.5)], seed=80 + a, base=z0); lay = Lay(90 + a); field(lay, -s + .3, s - .3, z0, z1, [q], bond=6, ring=2 * (.1016 + J) + .006); archring(lay, q, 2, y=-.004); lay.draw(m, sets, None, so, fine=False, depth=.10); mortar(m, -s, s, z0, z1, [q], col=lambda Q: so(Q) * .9, seed=90 + a, g=.05); jambs(m, q, y1=.17, col=tuple(np.array(tint) * .9)); special.louvre(m, -.6, .6, 12.6, 14.1, .59, y=.08); ft = st(z1, 90 + a, base=-99, foot=0.); n = int((z1 - z0 - .2) / .35)
        [ashlar(m, [(-s, -s + p, z0 + i * .35, z0 + (i + 1) * .35, .035), (s - p, s, z0 + i * .35, z0 + (i + 1) * .35, .035)], rg, ft, b=.014, res=.15) for i in range(n) for p in ((.52, .32)[(i + a) % 2],)]; ashlar(m, [(-s, 0, 12.35, 12.51, .05), (0, s, 12.35, 12.51, .05)], rg, ft, b=.014); wsill(m, q, rg, SMAT, col=tuple(STN)); m.pop(); m.pop(); m.pop()
    special.tower(m, b, W, H, "red", (1, .98, .95), brick=False)
    for x in (4.4, W - 4.4):          # chimneys
        for k, (p, l) in enumerate((((x - .4, 9.6, 0), .8), ((x + .4, 9.6, 90), 1.0), ((x + .4, 10.6, 180), .8), ((x - .4, 10.6, -90), 1.0))): m.push(Tm(p[0], p[1], 0, rz=p[2])); so = soil(np.array(tint) * .85, H + 4.9, seed=60 + k, base=-9); lay = Lay(int(x) + k); field(lay, 0, l, H + 1.6, H + 4.9, (), bond=6); lay.draw(m, sets, None, so, fine=False, depth=.05); mortar(m, 0, l, H + 1.6, H + 4.9, (), col=lambda Q: so(Q) * .9, g=.06); m.pop()
        ashlar(m, [(x - .47, x + .47, H + 4.9, H + 5.08, -9.53)], rg, st(99, 3, base=-99), depth=10.67, b=.02); m.box(x - .47, x + .47, 9.53, 10.67, H + 5.03, H + 5.08, SMAT, tuple(STN * .6), b=.01)
    townflag(m, c - 8.6, -3.2, -1.5, 7.6); [pipe(m, x, -1.2, E0, rg, "icream", y=-.075, breaks=(1.2, 3.6, 6.0, 8.2)) for x in (.75, W - .75)]; finish2(m, "townhall", bm); print("T townhall", m.tris(), f"{time.time() - T0:.0f}s", flush=True)
