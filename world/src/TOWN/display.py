"""Shop window displays, one function per trade, and what stands in the rooms behind. Frame: x along the window, y 0 at the glass going inwards, z height. D is a small helper that remembers where it stands"""
from props import *
MD["emitprint"] = None; EMP = {}
SCALE = dict(ship=.62, h_guitar=1.0, umbrella_open=.95, elephant=.24)                    # longest side in metres where the delivered size does not suit a window
class D:
    def __init__(s, m, bm, u0, u1, z, top, rg, i, b): s.m, s.bm, s.u0, s.u1, s.z, s.top, s.rg, s.i, s.b = m, bm, u0, u1, z, top, rg, i, b; s.w = u1 - u0; s.c = (u0 + u1) / 2
    def put(s, key, x, y, rz=0., z=None, sc=None, rx=0., **k):
        if sc is None: sc = SCALE[key] / float(np.ptp(np.array(bsize(key)), axis=0).max()) if key in SCALE else 1.
        bput(key, s.bm @ s.m.T @ Tm(x, y, s.z if z is None else z, rz=rz, rx=rx, s=sc), **k)
    def xs(s, n, pad=.28): return np.linspace(s.u0 + pad, s.u1 - pad, n) if n > 1 else [s.c]
    def slots(s, step, pad=.25): return s.xs(max(1, int((s.w - 2 * pad) / step) + 1), pad)
    def wire(s, x, y, z): s.m.tube([(x, y, z), (x, y, s.top + .2)], .0015, "iron", (.2, .2, .2), n=4)
def tier(d, y0=.55, h=.18, n=2, mt="linen", col=(.42, .36, .27), pad=.12, step=.27):
    """covered steps going up towards the back. returns [(y, z)] of the step tops"""
    o = []
    for k in range(n): d.m.box(d.u0 + pad, d.u1 - pad, y0 + k * step, 1.22, d.z, d.z + h * (k + 1), mt, col, b=.012); o.append((y0 + (k + .5) * step, d.z + h * (k + 1)))
    return o
PACK = {}
def heap(R_, H_, s, seed):
    """balls of radius s shaken into a glass of radius R_ and height H_: pushed apart until none cuts another or the glass (cached)"""
    k = (round(R_, 4), round(H_, 3), round(s, 4), seed)
    if k not in PACK:
        g = RG(seed); N = int(.53 * R_ ** 2 * H_ / (4 / 3 * s ** 3)); a = g.uniform(0, 6.283, N); q = (R_ - s) * np.sqrt(g.random(N)); P = np.c_[q * np.cos(a), q * np.sin(a), g.uniform(s, H_, N)]
        for it in range(420):
            D = P[:, None] - P[None]; L = np.sqrt((D ** 2).sum(2)) + np.eye(N) * 9; o = np.clip(2 * s - L, 0, None); P = P + (D / L[..., None] * o[..., None]).sum(1) * .42; P[:, 2] -= .0003 * (it < 300); q = np.hypot(P[:, 0], P[:, 1]); e = np.minimum(1, (R_ - s) / (q + 1e-9)); P[:, :2] *= e[:, None]; P[:, 2] = np.maximum(P[:, 2], s)
        PACK[k] = P
    return PACK[k]
def _ball(n=8, L=3):
    p = np.arange(1, L + 1) * math.pi / (L + 1); b_ = np.arange(n) * 2 * math.pi / n; V = np.array([(0, 0, 1.)] + [(math.sin(u) * math.cos(v + i * .39), math.sin(u) * math.sin(v + i * .39), math.cos(u)) for i, u in enumerate(p) for v in b_] + [(0, 0, -1.)]); e = 1 + (L - 1) * n
    return V, [(0, 1 + j, 1 + (j + 1) % n) for j in range(n)] + [t for k in range(L - 1) for j in range(n) for t in ((1 + k * n + j, 1 + k * n + n + j, 1 + k * n + n + (j + 1) % n), (1 + k * n + j, 1 + k * n + n + (j + 1) % n, 1 + k * n + (j + 1) % n))] + [(e + n, e + (j + 1) % n, e + j) for j in range(n)]
BALL = _ball(10, 4); CUBE = (np.array([(x, y, z) for z in (-1, 1) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]) * .80, [t for a, b, c, d in ((0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)) for t in ((a, b, c), (a, c, d))])
def jar(m, x, y, z, r, h, col, fill=.8, balls=True, rg=None, lid=(.7, .52, .25), kind=0):
    """glass jar with sweets: kind 0 balls, 1 flat drops, 2 cubes of toffee. They lie as poured, 3 mm inside the glass"""
    m.lathe([(r * .9, z), (r, z + .015), (r, z + h * .78), (r * .7, z + h * .88), (r * .72, z + h * .92)], "glass", n=24, at=(x, y, 0), cap=False); m.lathe([(r * .76, z + h * .9), (r * .8, z + h * .92), (r * .8, z + h * .975), (r * .775, z + h * .985), (.016, z + h * .992), (.0095, z + h * 1.004), (.0085, z + h * 1.020), (.0125, z + h * 1.034), (.0150, z + h * 1.052), (.0135, z + h * 1.070), (.0080, z + h * 1.082), (.0004, z + h * 1.086)], "brass", lid, n=28, at=(x, y, 0), cap=False)
    if balls:
        rg = rg or RG(int(x * 100)); s = .0100; R_ = r - .0032; zb = z + .004; P = heap(R_, h * .74, s, int(rg.integers(3))); a = rg.uniform(0, 6.283); P = np.c_[P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a), P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a), P[:, 2]]; q = np.hypot(P[:, 0], P[:, 1]); top = h * .76 * fill + .012 * (1 - (q / R_) ** 2) + .010 * P[:, 0] / R_
        P = P[(P[:, 2] < top - s) & ((q > R_ - 2.9 * s) | (P[:, 2] > np.minimum(top, P[:, 2].max()) - 5.4 * s)) & ((P[:, 1] < .75 * R_) | (P[:, 2] > np.minimum(top, P[:, 2].max()) - 5.4 * s)) & (P[:, 2] > s * .7)]; B_, F_ = CUBE if kind == 2 else BALL; V, F, C_ = [], [], []
        for i, p in enumerate(P):
            O = np.linalg.qr(rg.normal(size=(3, 3)))[0]; O[:, 0] *= np.sign(np.linalg.det(O)); k = s * np.array((1.0, 1.0, .62) if kind == 1 else (.80, .80, .62) if kind == 2 else (.95, .95, .95)); V.append((B_ * k) @ O.T + p + (x, y, zb)); F += [[i * len(B_) + j for j in t] for t in F_]; C_.append(np.tile(np.clip(np.array(col[int(rg.integers(len(col)))]) * rg.uniform(.82, 1.08), 0, 1), (len(B_), 1)))
        m.add(np.concatenate(V), F, "gloss", col=np.concatenate(C_), sm=2 if kind != 2 else False); e = min(h * .76 * fill, P[:, 2].max() + s) - 4.6 * s; m.lathe([(.0005, z + .006), (R_ - 1.9 * s, z + .006), (R_ - 1.9 * s, z + e - .012), (.0005, z + e)], "gloss", np.array(col[0]) * .35, n=14, at=(x, y, 0))
    else: m.lathe([(r * .86, z + .012), (r * .95, z + .02), (r * .95, z + h * fill * .78)], "gloss", col[0], n=16, at=(x, y, 0))
def jarproto(cols, c, v):
    """one jar of each colour in two fillings, every other one is a copy of it"""
    return proto(f"sweets{c}{v}", lambda m: jar(m, 0, 0, 0, .07, .24, cols[c], (.66, .92)[v], rg=RG(70 + c * 2 + v), kind=(0, 1, 0, 0, 2, 1, 0)[c]))
def form(m, x, y, z, h=.62, col=(.55, .45, .33), stand=.55, mt="linen", rz=0., k=1.):
    """tailor's bust on a stand"""
    m.push(Tm(x, y, z, rz=rz) @ Tm(s=(1.25 * k, .82 * k, 1))); q = np.array([(.105, 0), (.135, .06), (.125, .16), (.098, .27), (.118, .40), (.135, .48), (.125, .55), (.06, .60), (.045, .63), (.045, .68)]); m.lathe([(r, stand + zz * h / .62) for r, zz in q], mt, col, n=24, sm=True); m.pop(); m.push(Tm(x, y, z)); m.tube([(0, 0, .02), (0, 0, stand)], .014, "mahog", (.7, .6, .5), n=8); [m.tube([(0, 0, .10), (.12 * math.cos(a), .12 * math.sin(a), .03), (.17 * math.cos(a), .17 * math.sin(a), .0)], .011, "mahog", (.7, .6, .5), n=6) for a in (0.5, 2.6, 4.7)]; m.pop()
def dress(m, x, y, z, sw, col, h=1.25, seed=0):
    """dress on a form, with folds in the skirt. sw = swatch number or None"""
    rg = RG(seed); form(m, x, y, z, stand=h - .66, col=(.6, .5, .4)); prof = [(.29, .0), (.27, .15), (.225, .35), (.16, .55), (.105, .62), (.112, .72), (.142, .86), (.150, .96), (.135, 1.05), (.075, 1.09)]; n = 96; t = np.arange(n) / n * 2 * np.pi; V, U = [], []; ph_ = rg.uniform(0, 6, 3); z0 = z + h - 1.12
    for r, zz in prof: k = max(0, 1 - zz / .6); rr = r * (1 + .11 * k * np.sin(11 * t + ph_[0] + .8 * np.sin(3 * t)) + .04 * k * np.sin(23 * t + ph_[1])); V.append(np.c_[x + 1.2 * rr * np.cos(t), y + .85 * rr * np.sin(t), np.full(n, z0 + zz)]); U.append(np.c_[t / 6.283 * 6, np.full(n, zz * 5)])
    L = len(prof); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(L - 1) for j in range(n)]; V = np.concatenate(V); c = np.array(col)
    dots = None if sw is None else ((np.sin(t * 24)[None, :] * np.sin(np.array([q[1] for q in prof]) * 60)[:, None]).ravel() > .55); m.add(V, F, "cloth", col=np.tile(c, (len(V), 1)) if dots is None else np.where(dots[:, None], .8, c), sm=True); m.add(V, [f[::-1] for f in F], "cloth", col=c * .5, sm=True); m.lathe([(.108, z0 + .60), (.113, z0 + .605), (.113, z0 + .64), (.108, z0 + .645)], "satin", c * .35, n=24, at=(0, 0, 0), cap=False) if False else None
def bolt(m, x, y, z, i, L=.9, r=.055, rx=0., rz=0., ry=0.):
    """roll of cloth, standing. swatch i wrapped round"""
    S_ = PR["swatch"][int(i) % 16]; m.push(Tm(x, y, z, rz=rz, rx=rx, ry=ry)); n = 14; t = np.linspace(0, 2 * math.pi, n + 1); s, u0, v0, u1, v1 = S_
    for k in range(3): z0, z1 = .04 + (L - .08) * k / 3, .04 + (L - .08) * (k + 1) / 3; V = np.r_[np.c_[r * np.cos(t), r * np.sin(t), np.full(n + 1, z0)], np.c_[r * np.cos(t), r * np.sin(t), np.full(n + 1, z1)]]; U = np.r_[np.c_[u0 + (u1 - u0) * t / 6.283, np.full(n + 1, v0)], np.c_[u0 + (u1 - u0) * t / 6.283, np.full(n + 1, v1)]]; m.add(V, gridf(n + 1, 2), "print" + "AB"[s], uv=U, sm=True)
    m.lathe([(.018, 0), (.018, L)], "ply", (.8, .7, .5), n=10); [m.fan([(r * math.cos(a if q else -a), r * math.sin(a if q else -a), zz) for a in t[:-1]], "cloth", (.7, .66, .58)) for q, zz in ((0, .04), (1, L - .04))]; m.pop()
def coat(d, key, x, y, sc=.95, stand=.62, col=(.62, .52, .40)):
    """coat on a bust: the collar sits on the shoulders"""
    lo, hi = bsize(key); form(d.m, x, y, d.z, stand=stand, col=(.74, .72, .66), k=.80); zt = d.z + stand + .585; c_ = [(.20, .03, .03), (.05, .08, .16), (.10, .12, .06)][int(abs(x) * 7) % 3]; d.m.quad((x - .012, y - .085, zt - .05), (x + .012, y - .085, zt - .05), (x + .032, y - .122, zt - .36), (x - .032, y - .122, zt - .36), "cloth", c_); d.m.quad((x - .016, y - .088, zt - .02), (x + .016, y - .088, zt - .02), (x + .012, y - .090, zt - .055), (x - .012, y - .090, zt - .055), "cloth", c_); d.put(key, x, y, 0, d.z + stand + .585 - hi[2] * sc, sc)
def bookrow(d, x, y, n=9): x0 = x; [d.m.box(x0 + i * .042, x0 + i * .042 + .036, y - .1, y + .1, d.z, d.z + .24 + .02 * (i % 3), "satin", [(.12, .04, .03), (.04, .08, .06), (.10, .08, .05)][i % 3], b=.004) for i in range(n)]
def folded(m, x, y, z, w, dp, n, cols, rg, h=.035):
    for k in range(n): c = np.array(cols[int(rg.integers(len(cols)))]) * rg.uniform(.85, 1.1); m.box(x - w / 2 + rg.uniform(-.006, .006), x + w / 2 + rg.uniform(-.006, .006), y - dp / 2, y + dp / 2, z + k * h, z + (k + 1) * h - .003, "cloth", np.clip(c, 0, 1), b=.012)
def tvset(m, x, y, z, k=0, w=.62, h=.5, rz=0., legs=True):
    c = ("mahog", (.9, .8, .7)) if k % 2 else ("oak", (.55, .40, .27)); m.push(Tm(x, y, z, rz=rz)); lg = .28 if legs else 0; [m.tube([(sx * w * .36, sy * .14, lg), (sx * w * .42, sy * .18, 0)], [.016, .010], "mahog", (.6, .5, .4), n=8) for sx in (-1, 1) for sy in (-1, 1)] if legs else None; m.box(-w / 2, w / 2, -.20, .22, lg, lg + h, *c, b=.025); x0, x1 = -w / 2 + .05, w / 2 - .15; z0, z1 = lg + .07, lg + h - .06; m.box(x0 - .02, x1 + .02, -.215, -.19, z0 - .02, z1 + .02, "satin", (.60, .55, .42), b=.012); q = 9; X, Z = np.meshgrid(np.linspace(x0, x1, q), np.linspace(z0, z1, q)); a, e = (X - (x0 + x1) / 2) / (x1 - x0) * 2, (Z - (z0 + z1) / 2) / (z1 - z0) * 2; Y = -.218 - .022 * (1 - a ** 2) * (1 - e ** 2); s, u0, v0, u1, v1 = PR["tv"][k % 2]; U = np.c_[(u0 + (u1 - u0) * (a + 1) / 2).ravel(), (v0 + (v1 - v0) * (e + 1) / 2).ravel()]; m.add(np.c_[X.ravel(), Y.ravel(), Z.ravel()], gridf(q, q), "emittv", uv=U, sm=True)
    for i in range(2): m.push(Tm(w / 2 - .065, -.20, lg + h * (.72 - .22 * i), rx=90)); m.lathe([(.028, 0), (.026, .018), (.001, .02)], "brass", (.7, .55, .3), n=16); m.pop()
    [m.box(w / 2 - .11, w / 2 - .02, -.206, -.19, lg + .08 + j * .02, lg + .09 + j * .02, "matte", (.05, .04, .03), b=0) for j in range(6)]; [m.tube([(0, .05, lg + h), (sx * .22, .1, lg + h + .42)], .003, "chrome", (.7, .7, .7), n=5) for sx in (-1, 1)] if k % 2 else None; m.pop()
def poster(m, kind, i, x, y, z, w, rz=0., frame=None): h = w * asp(kind, i); m.push(Tm(x, y, z, rz=rz)); (m.box(-w / 2 - .025, w / 2 + .025, .0, .018, -.025, h + .025, *frame, b=.005)) if frame else m.box(-w / 2, w / 2, .0005, .003, 0, h, "matte", (.7, .68, .6), b=0); printq(m, kind, i, (-w / 2, -.001, 0), (w / 2, -.001, 0), (w / 2, -.001, h), (-w / 2, -.001, h)); m.pop(); return h
def neon(m, s, x, y, z, size, mt="emitred", font="Pacifico-Regular.ttf"): import special; special.text(m, s, size, x, y, z, mt, (1, 1, 1), font, .010); m.box(x - size * len(s) * .22, x + size * len(s) * .22, y + .03, y + .035, z + size * .3, z + size * .32, "iron", (.05, .05, .05), b=0)
def camera(m, x, y, z, rz=0., k=0): m.push(Tm(x, y, z, rz=rz)); m.box(-.07, .07, -.025, .025, 0, .075, "rubber", (.03, .03, .03), b=.008); m.box(-.07, .07, -.024, .024, .062, .088, "chrome", (.7, .7, .7), b=.006); m.box(-.022, .022, -.02, .02, .088, .108, "chrome", (.7, .7, .7), b=.004); m.push(Tm(0, -.025, .040, rx=90)); m.lathe([(.032, 0), (.032, .02), (.028, .022), (.028, .05 + .03 * (k % 2)), (.020, .05 + .03 * (k % 2)), (.001, .035)], "satin", (.05, .05, .05), n=20); m.pop(); m.pop()
def tripod(m, x, y, z, h=1.1): [m.tube([(x, y, z + h), (x + .28 * math.cos(a), y + .28 * math.sin(a), z)], .012, "oak", (.6, .42, .26), n=6) for a in (.4, 2.5, 4.6)]; m.box(x - .05, x + .05, y - .05, y + .05, z + h, z + h + .02, "brass", (.7, .52, .25))
def shoe(m, x, y, z, c, rz=0., boot=False):
    """leather shoe from rings along its length"""
    for s in (-1, 1):
        m.push(Tm(x, y, z, rz=rz) @ Tm(s * .055, 0, 0, rz=s * 4)); t = np.linspace(0, 1, 13); V = []; wd = np.interp(t, [0, .12, .35, .6, .85, 1], [.018, .032, .029, .043, .036, .008]); hh = np.interp(t, [0, .1, .3, .42, .6, .85, 1], [.05, .085 if not boot else .16, .085 if not boot else .165, .072, .055, .045, .02]); n = 12; a = np.linspace(0, 2 * math.pi, n + 1)[:-1]
        for q, w, h in zip(t, wd, hh): V.append(np.c_[w * np.cos(a), np.full(n, .14 - .28 * q), .012 + h * .5 + h * .5 * np.sin(a) * np.where(np.sin(a) < 0, 1, 1)])
        V = np.concatenate(V); F = [(i * n + j, (i + 1) * n + j, (i + 1) * n + (j + 1) % n, i * n + (j + 1) % n) for i in range(12) for j in range(n)]; m.add(V, F, "gloss", col=np.where((V[:, 1:2] > .02) & (V[:, 2:3] > .075), np.array(c) * .15, np.array(c)), sm=True); V_ = np.concatenate([np.c_[max(w - .004, .002) * np.cos(a), np.full(n, .14 - .28 * q), .014 + h * .5 + (h * .5 - .004) * np.sin(a)] for q, w, h in zip(t, wd, hh)]); m.add(V_, [f[::-1] for f in F], "gloss", col=np.array(c) * .3); m.prism([], 0, 0, "matte") if False else None; o = np.r_[np.c_[wd * 1.05, .14 - .28 * t], np.c_[-wd[::-1] * 1.05, (.14 - .28 * t)[::-1]]]; m.poly([(p[0], p[1], .013) for p in o], "matte", (.05, .03, .02)); m.sweep([(0, 0), (.002, 0), (.002, .013), (0, .013)], [(p[0], p[1], 0) for p in o], "matte", (.09, .05, .03), closed=True, cap=False); m.box(-.026, .026, .075, .14, -.018, .001, "matte", (.04, .03, .02), b=.004); m.pop()
def bucketflowers(d, x, y, z, k, cs, size=.42, n=5):
    d.put("bucket_zinc" if k % 2 else "jug_clay" if k % 3 == 0 else "bucket_zinc", x, y, k * 40, z); import build as B_; h = .24
    for i in range(n): a = d.rg.random() * 6.28; r = .07 * d.rg.random(); B_.pot_free(d.m, x + r * math.cos(a), y + r * math.sin(a), z + h, d.rg, cs, size=size, n=12)
# ================================================================ windows
W = {}
def win(*n): return lambda f: [W.__setitem__(k, f) for k in n]
@win("toys")
def _(d):
    T_ = tier(d, .60, .26, 2, "satin", (.10, .24, .38)); rg = d.rg; k = d.i * 9
    for (y, z) in T_:
        for x in d.slots(.33): s = rg.uniform(.20, .27); pbox(d.m, "box", k, x, y - .09, z, s, .10, s, rg.uniform(-9, 9)); k += 1
    for j, x in enumerate(d.slots(.42, .35)):
        q = (j + d.i) % 5; m = d.m; y = .33
        if q == 0: r = .11; m.lathe([(r * math.sin(a), d.z + r - r * math.cos(a)) for a in np.linspace(.02, math.pi - .02, 15)], "gloss", np.array([[.55, .04, .03] if i % 4 < 2 else [.8, .76, .6] for i in range(15)]), n=24, at=(x, y, 0))
        elif q == 1:                                                       # little engine and two waggons
            for w_, (dx, c) in enumerate(((-.16, (.40, .03, .02)), (.0, (.04, .16, .30)), (.14, (.55, .36, .04)))): m.box(x + dx - .055, x + dx + .055, y - .03, y + .03, d.z + .02, d.z + .055, "gloss", c, b=.004); [m.push(Tm(x + dx + sx * .032, y + sy * .034, d.z + .017, rx=90)) or (m.lathe([(.016, -.004), (.016, .004)], "gloss", (.03, .03, .03), n=12), m.pop()) for sx in (-1, 1) for sy in (-1, 1)]; (w_ == 0 and (m.push(Tm(x + dx - .05, y, d.z + .075, ry=90)) or (m.lathe([(.024, 0), (.024, .075)], "gloss", (.03, .10, .05), n=14), m.pop()), m.lathe([(.008, d.z + .09), (.013, d.z + .13)], "gloss", (.03, .03, .03), n=10, at=(x + dx - .035, y, 0)), m.box(x + dx + .02, x + dx + .055, y - .03, y + .03, d.z + .055, d.z + .12, "gloss", c, b=.003)))
        elif q == 2: [m.box(x - .09 + (i % 3) * .062 - .028 + (i // 3) * .03, x - .09 + (i % 3) * .062 + .028 + (i // 3) * .03, y - .028, y + .028, d.z + (i // 3) * .057, d.z + (i // 3) * .057 + .055, "satin", [(.6, .08, .05), (.05, .2, .4), (.65, .45, .06), (.06, .3, .12)][i % 4], b=.004) for i in range(5)]
        elif q == 3: d.put("elephant", x, y, rg.uniform(120, 200))
        else: m.lathe([(.004, d.z), (.03, d.z + .03), (.08, d.z + .075), (.085, d.z + .09), (.05, d.z + .12), (.012, d.z + .13), (.008, d.z + .19)], "gloss", np.array([(.8, .7, .3), (.6, .05, .04), (.8, .7, .3), (.05, .2, .4), (.6, .05, .04), (.8, .7, .3), (.6, .05, .04)]), n=24, at=(x, y, 0))
    if d.i % 2: d.put("ship", d.c, .8, 80, d.top - .62); d.wire(d.c, .8, d.top - .3)
    else: x, z = d.c - .1, d.top - .75; d.m.add([(x, .8, z), (x + .22, .78, z + .32), (x, .82, z + .62), (x - .22, .78, z + .32)], [(0, 1, 3), (1, 2, 3), (3, 1, 0), (3, 2, 1)], "cloth", col=np.array([(.6, .05, .04), (.65, .45, .06), (.05, .2, .4), (.65, .45, .06)])); d.wire(x, .8, z + .6)
@win("florist")
def _(d):
    cs = [(.62, .05, .06), (.75, .30, .45), (.80, .72, .60), (.62, .40, .05), (.42, .14, .45)]; T_ = tier(d, .62, .22, 2, "planks", (.6, .5, .4))
    for j, x in enumerate(d.slots(.36, .24)): bucketflowers(d, x, .32, d.z, j, cs[(j + d.i) % 5], .30, 4)
    for j, x in enumerate(d.slots(.42, .3)): (y, z) = T_[j % 2]; (bucketflowers(d, x, y, z, j + 1, cs[(j * 2 + 1) % 5], .40, 5) if j % 3 else d.put(["plant_a", "plant_b", "plant_c"][j // 3 % 3], x, y, j * 77, z))
    d.put("plant_pachira", d.u1 - .3, 1.0, 0, d.z + .2); d.put("basket_oval", d.c, .30, 20)
@win("radio")
def _(d):
    for j, x in enumerate(d.slots(.85, .5)): tvset(d.m, x, .72, d.z, j + d.i, rz=(j % 2 * 2 - 1) * 6)
    for j, x in enumerate(d.slots(.85, .92)):
        if x < d.u1 - .35: d.m.box(x - .2, x + .2, .3, .6, d.z, d.z + .16, "satin", (.62, .22, .05), b=.008); d.put(["radio", "radio_green", "telephone", "grand_radio"][(j + d.i) % 4], x, .45, 0, d.z + .16)
    card(d.m, "card", 5, d.u0 + .25, .22, d.z, .24); neon(d.m, "Radio", d.c, .24, d.top - .52, .26, "emitamber")
@win("tailor")
def _(d):
    n = d.slots(.78, .42); cl = [(.05, .055, .07), (.12, .10, .085), (.16, .13, .10), (.04, .06, .05)]
    for j, x in enumerate(n): coat(d, ["coat_black", "coat_brown", "coat_tan"][(j + d.i) % 3], x, .62)
    for j, x in enumerate(d.slots(.78, .80)): x < d.u1 - .3 and (d.m.box(x - .16, x + .16, .36, .62, d.z, d.z + .22, "mahog", (.8, .7, .6), b=.006), folded(d.m, x, .49, d.z + .22, .26, .20, 4, cl, d.rg), shoe(d.m, x, .27, d.z + .018, [(.05, .03, .02), (.14, .05, .02)][j % 2], 12))
    [bolt(d.m, d.u0 + .16 + k * .13, 1.12, d.z, 1 + 4 * k, .95, rx=-4) for k in range(3)]; card(d.m, "card", 12, d.c, .24, d.z, .26)
@win("barber")
def _(d):
    m = d.m; m.box(d.u0 + .1, d.u1 - .1, .28, .75, d.z, d.z + .12, "marble", (.95, .94, .9), b=.01)
    for j, x in enumerate(d.slots(.17, .2)): r = d.rg.uniform(.024, .036); h = d.rg.uniform(.13, .24); c = [(.05, .22, .12), (.50, .26, .06), (.10, .14, .35), (.62, .56, .42), (.35, .05, .04)][j % 5]; m.lathe([(r, d.z + .12), (r, d.z + .12 + h * .66), (r * .35, d.z + .12 + h * .8), (r * .35, d.z + .12 + h * .92), (r * .45, d.z + .12 + h * .92), (r * .45, d.z + .12 + h)], "gloss", c, n=14, at=(x, .42 + .12 * (j % 2), 0))
    card(m, "card", 4, d.c - .3 * d.w / 2, .22, d.z, .30); d.put("plant_calathea" if d.i else "plant_b", d.u1 - .3, .62, 0, d.z + .12); [poster(m, "photo", 2 + 4 * k, x, 1.2, d.z + .75, .24, 0, ("mahog", (.7, .6, .5))) for k, x in enumerate(d.xs(3, .4))]
@win("laundry")
def _(d): [card(d.m, "card", 7, d.c, .22, d.z, .34)] ; d.put("plant_calathea", d.u1 - .35, .5); [d.put("h_basket" if False else "basket_sea", d.u0 + .4 + .5 * k, .6, k * 50) for k in range(2)]; folded(d.m, d.c + .5, .55, d.z, .34, .28, 7, [(.7, .68, .62), (.45, .55, .62), (.62, .42, .40)], d.rg)
@win("shoes")
def _(d):
    T_ = [(.32, d.z)] + tier(d, .5, .17, 3, "linen", (.30, .08, .06), step=.24); cl = [(.10, .035, .015), (.02, .018, .018), (.22, .10, .04), (.30, .035, .025), (.05, .07, .14), (.55, .48, .36)]
    for r, (y, z) in enumerate(T_): [shoe(d.m, x + (r % 2) * .1, y, z + .018, cl[(j * 2 + r) % 6], d.rg.uniform(-25, 25), boot=(j + r) % 3 == 0) for j, x in enumerate(d.slots(.33, .26)) if x < d.u1 - .25]
    card(d.m, "card", 5, d.u1 - .28, .24, d.z, .2)
@win("antiques")
def _(d):
    A_ = [("clock_grand", .30, .95, 0, 1), ("armchair", .95, .75, 18, 1), ("side_table_tall", 1.55, .55, 0, 1), ("gramophone", 1.55, .55, 200, 1), ("bust", 2.15, .45, 170, 1), ("globe_floor", 2.5, .85, 0, 1), ("vase_brass", 1.2, .28, 0, 1), ("typewriter", .55, .32, 8, 1)] if d.i == 0 else [("rocking", .5, .75, 200, 1), ("clock_mantel", 1.1, .35, 0, 1), ("suitcase_a", 1.6, .45, 20, 1), ("lamp_oil", 1.6, .45, 0, 1), ("mirror", 1.55, 1.12, 0, 1), ("telephone", 2.0, .35, 0, 1), ("jug", 2.35, .38, 0, 1), ("table_round_b", 2.45, .85, 0, 1), ("chess", 2.45, .85, 20, 1)]; k = (d.w - .25) / 2.75; H_ = {"gramophone": "side_table_tall", "chess": "table_round_b", "lamp_oil": "suitcase_a"}
    for key, x, y, rz, s in A_:
        if d.u0 + x * k > d.u1 - .2: continue
        z = d.z + (float(bsize(H_[key])[1][2]) if key in H_ else 0); d.put(key, d.u0 + x * k, y, rz, z)
    d.put("chandelier", d.c, .75, 0, d.top - .95) if d.i == 0 else None; [d.put(f, x, 1.2, 0, d.z + 1.05) for f, x in (("frame_d", d.u0 + .7), ("frame_c", d.u1 - .7))]
@win("music")
def _(d):
    if d.i == 0: d.put("piano_upright", d.c, .95, 0); d.put("gramophone", d.u0 + .35, .4, 190); [poster(d.m, "record", 3 + k, d.c - .3 + .3 * k, .28, d.z, .26) if False else card(d.m, "record", 3 + k, d.c - .3 + .3 * k, .26, d.z, .26) for k in range(3)]
    else:
        for k, x in enumerate(d.slots(.55, .4)): d.put("h_guitar", x, .60, 0, d.z + .02 + (k % 2) * .25); (k % 2) and d.wire(x, .6, d.z + 1.2)
    m = d.m; x = d.u1 - .38; z = d.z; m.lathe([(.20, z), (.205, z + .02), (.20, z + .03), (.20, z + .14), (.205, z + .15), (.20, z + .17)], "gloss", np.array([(.6, .6, .6), (.6, .6, .6), (.40, .03, .025), (.40, .03, .025), (.6, .6, .6), (.6, .6, .6)]), n=28, at=(x, .42, 0), cap=False); m.fan([(x + .2 * math.cos(a), .42 + .2 * math.sin(a), z + .166) for a in np.linspace(0, 6.283, 29)[:-1]], "matte", (.78, .75, .68)); [m.tube([(x - .15, .35 + .05 * s, z + .18), (x + .15, .45 + .05 * s, z + .19)], [.008, .005], "oak", (.8, .65, .45), n=6) for s in (0, 1)]; neon(m, "Halfstep", d.c, .24, d.top - .55, .24, "emitblue") if d.i else None
@win("bakery")
def _(d):
    T_ = tier(d, .52, .16, 3, "wood", (.62, .58, .48), step=.25); K = ["loaf_a", "loaf_b", "bun", "croissant_a", "cinroll", "loaf_c", "bagel", "muffin_blue"]; s_ = dict(loaf_a=.29, loaf_b=.32, loaf_c=.26, bun=.15, croissant_a=.18, cinroll=.13, bagel=.14, muffin_blue=.12)
    for r, (y, z) in enumerate(T_):
        x = d.u0 + .3; j = 0
        while x < d.u1 - .3:
            k = K[(r * 3 + j // 4 + d.i * 2) % 8]; d.put(k, x, y + d.rg.uniform(-.02, .02), d.rg.uniform(-20, 20) + (90 if k[:4] == "loaf" else 0), z + .012); x += s_[k] * (.78 if k[:4] == "loaf" else 1.); j += 1
    m = d.m
    for j, x in enumerate(d.slots(.42, .32)): h = [.10, .18, .07][j % 3]; m.lathe([(.07, d.z), (.065, d.z + .01), (.012, d.z + .02), (.012, d.z + h), (.14, d.z + h + .008), (.145, d.z + h + .02), (.13, d.z + h + .012)], "gloss", (.80, .78, .72), n=28, at=(x, .30, 0), cap=False); d.put(["cake_choc", "cherry_pie", "straw_cake"][(j + d.i) % 3], x, .30, j * 40, d.z + h + .016)
    card(m, "card", 9, d.u1 - .22, .20, d.z, .2)
@win("clothes")
def _(d):
    cs = [(.45, .05, .06), (.05, .16, .24), (.62, .45, .10), (.10, .24, .16), (.55, .28, .30)]
    for j, x in enumerate(d.slots(.72, .42)): dress(d.m, x, .62, d.z, None if j % 2 else 2, cs[(j + 2 * d.i) % 5], 1.32 + .1 * (j % 2), j + d.i * 5)
    d.put("umbrella_open", d.u1 - .55, .95, 30, d.z + .02); d.put("suitcase_b", d.u0 + .35, .30, 14); [folded(d.m, d.c + .35 * k, .28, d.z, .22, .18, 3 + k, cs, d.rg) for k in range(2)]
    for j, x in enumerate(d.xs(2, .5)): z = d.z + .28; d.m.tube([(x, 1.05, d.z), (x, 1.05, z)], .01, "brass", (.7, .5, .25), n=6); d.m.lathe([(.17, z), (.175, z + .008), (.09, z + .015), (.088, z + .09), (.075, z + .11), (.001, z + .115)], "linen", [(.55, .45, .28), (.12, .06, .05)][j], n=26, at=(x, 1.05, 0), cap=False)
@win("newspaper")
def _(d):
    [poster(d.m, "news", k + d.i * 2, x, 1.18, d.z + .62, .42, 0) for k, x in enumerate(d.slots(.62, .4))]; d.put("typewriter", d.c, .55, 6); d.m.push(Tm(d.u0 + .5, .5, d.z, rz=15)), paperstack(d.m, RG(61 + d.i), 9, d.i), d.m.pop(); d.put("camera", d.u1 - .55, .38, 20); d.put("lamp_desk", d.u1 - .4, .85, 200); d.put("globe", d.u0 + .3, .95, 0) if d.i else None; [card(d.m, "news", k, d.c + .5 + .3 * k, .27, d.z, .24, 14) for k in range(2) if d.c + .5 + .3 * k < d.u1 - .2]
@win("pharmacy")
def _(d):
    m = d.m; T_ = tier(d, .62, .20, 2, "wood", (.74, .72, .64)); k = d.i * 8
    for (y, z) in T_:
        for x in d.slots(.16, .2): w = d.rg.uniform(.08, .11); pbox(m, "label", k, x, y - .05, z, w, .06, w * 1.44, d.rg.uniform(-8, 8)); k += 1
    for j, (x, c) in enumerate(zip(d.xs(3, .42), ((.02, .22, .10), (.45, .02, .02), (.02, .08, .35)))): z = d.z; m.lathe([(.07, z), (.07, z + .015), (.02, z + .03), (.02, z + .08), (.06, z + .11), (.115, z + .20), (.12, z + .27), (.08, z + .35), (.03, z + .40), (.03, z + .46), (.045, z + .47)], "glass", n=22, at=(x, .32, 0), cap=False); m.lathe([(.05, z + .115), (.108, z + .20), (.112, z + .27), (.075, z + .34)], "gloss", c, n=22, at=(x, .32, 0)); m.lathe([(.02, z + .46), (.035, z + .50), (.02, z + .56), (.001, z + .60)], "glass", n=14, at=(x, .32, 0), cap=False)
    d.put("scale_balance", d.c + .35 * d.w / 2, .42, 0) if d.w > 2 else None; neon(m, "Rx", d.c, .24, d.top - .50, .32, "emitgreen", "PlayfairDisplay[wght].ttf")
@win("bikes")
def _(d): bikeproto(d.i).put(d.bm @ d.m.T @ Tm(d.c, .55, d.z, rz=0)); bikeproto(3 - d.i).put(d.bm @ d.m.T @ Tm(d.c + .1, 1.0, d.z + .95, rz=180)); [d.wire(d.c + s * .5, 1.0, d.z + 1.4) for s in (-1, 1)]; d.put("tool_chest", d.u0 + .35, .9, 0) if d.i else None; card(d.m, "chalk", 5, d.u1 - .25, .22, d.z, .24); [d.m.push(Tm(d.u0 + .14 + .05 * k, 1.12, d.z + .33, ry=80)) or (d.m.lathe([(.29, -.02), (.33, -.02), (.34, 0), (.33, .02), (.29, .02)], "rubber", (.03, .03, .03), n=30, cap=False), d.m.pop()) for k in range(3)]
@win("vacant")
def _(d):
    m = d.m; x = d.u0; k = 0                                                 # papered from inside, one corner has come loose
    while x < d.u1 - .02:
        w = min(.80, d.u1 - x); z1 = d.top - .75 + .04 * (k % 2); q = 7; X, Z = np.meshgrid(np.linspace(0, w + .03, q), np.linspace(0, 1, 9)); loose = (k == 1) * np.clip((X / w - .3) * (Z - .55) * 5, 0, 1); V = np.c_[(x + X - .15 * loose).ravel(), (.045 + .012 * k % .03 + .18 * loose).ravel(), (d.z + (z1 - d.z) * Z - .45 * loose).ravel()]; m.add(V, gridf(q, 9), "linen", col=np.array((.50, .36, .22)) * (1.05 - .3 * vn(V, 3, k))[:, None], sm=True); m.add(V + [0, .002, 0], gridf(q, 9)[:, ::-1], "linen", col=(.3, .22, .14), sm=True); x += w; k += 1
    [poster(m, "notice", 3 * i + d.i, d.u0 + .5 + i * .42, .035, d.z + .5 + .1 * i, .22) for i in range(2)]; d.i == 0 and d.put("ladder_b", d.c, 1.0, 20, 0.)
@win("fabric")
def _(d):
    n = d.slots(.135, .18); [bolt(d.m, x, 1.05 + .06 * (j % 2), d.z, j + d.i * 5, d.rg.uniform(.85, 1.15), rx=-3) for j, x in enumerate(n)]; [bolt(d.m, d.c - .45, .5 + .13 * k, d.z + .06 + (.09 if k == 1 else 0), 2 + k * 3 + d.i, .85, ry=90) for k in range(3)]
    dress(d.m, d.u1 - .45, .6, d.z, 2, [(.08, .22, .24), (.48, .12, .20)][d.i % 2], 1.3, d.i); m = d.m; x, y, z = d.u0 + .38, .45, d.z
    for r in range(3):
        for i in range(5 - r): c = np.clip(d.rg.random(3) * .6 + .05, 0, 1); m.lathe([(.022, 0), (.022, .006), (.018, .008), (.018, .040), (.022, .042), (.022, .048)], "cloth", c, n=12, at=(x - .10 + (i + r / 2) * .048, .28, z + r * .049))
    m.box(x - .2, x + .2, y - .09, y + .09, z, z + .05, "mahog", (.8, .6, .5), b=.006); m.box(x - .16, x + .16, y - .03, y + .03, z + .05, z + .07, "gloss", (.02, .02, .02), b=.008); m.box(x + .09, x + .15, y - .03, y + .03, z + .07, z + .25, "gloss", (.02, .02, .02), b=.02); m.box(x - .16, x + .15, y - .028, y + .028, z + .20, z + .27, "gloss", (.02, .02, .02), b=.024); m.tube([(x - .13, y, z + .21), (x - .13, y, z + .08)], .006, "chrome", (.7, .7, .7), n=6); m.push(Tm(x + .17, y, z + .20, ry=90)); m.lathe([(.065, 0), (.07, .008), (.065, .016)], "chrome", (.6, .6, .6), n=22); m.pop()
@win("tavern")
def _(d):
    m = d.m; K = ["wine_bor", "wine_bur", "wine_als", "wine_cha"]; [d.put(K[(j + d.i) % 4], x, .28 + .05 * (j % 2), j * 60) for j, x in enumerate(d.slots(.22, .22))]; m.tube([(d.u0 + .02, .13, d.z + .72), (d.u1 - .02, .13, d.z + .72)], .009, "brass", (.7, .5, .25), n=8); curtain(m, d.u0 + .03, d.u1 - .03, d.z + .10, d.z + .72, .15, (.32, .05, .04), folds=max(5, int(d.w * 7)), amp=.022, seed=d.i); neon(m, ["Pie & Pint", "Cold Cider"][d.i % 2], d.c, .20, d.top - .80, .20 if d.w > 1.8 else .13, ["emitamber", "emitred"][d.i % 2])
@win("travel")
def _(d): [poster(d.m, "travel", k + d.i * 3, x, 1.15, d.z + .45, .62, 0, ("oak", (.6, .5, .4))) for k, x in enumerate(d.slots(.85, .45))]; d.put("ship", d.c, .50, 80); d.put("suitcase_a", d.u0 + .38, .45, 15); d.put("suitcase_b", d.u0 + .40, .46, 8, d.z + float(bsize("suitcase_a")[1][2])); d.put("globe", d.u1 - .35, .42, 30)
@win("records")
def _(d):
    k = d.i * 12
    for r in range(3):
        z = d.z + .55 + r * .36; d.m.tube([(d.u0 + .1, 1.0, z), (d.u1 - .1, 1.0, z)], .003, "chrome", (.6, .6, .6), n=4)
        for x in d.slots(.36, .28): poster(d.m, "record", k, x, .99, z - .002, .30); k += 1
    d.put("suitcase_player", d.c, .5, 12); d.put("gramophone", d.u1 - .38, .55, 200) if d.i else None; cr = proto("crate1", crate, .52, .38, .16, (.72, .56, .38), 1); cr.put(d.bm @ d.m.T @ Tm(d.u0 + .42, .45, d.z)); [d.m.push(Tm(d.u0 + .22 + .04 * j, .45, d.z + .03, rz=90, rx=-7)) or (poster(d.m, "record", 20 + j, 0, 0, 0, .30), d.m.pop()) for j in range(9)]
    neon(d.m, "Side B", d.c, .22, d.top - .5, .26, "emitred") if d.i == 0 else None
@win("optician")
def _(d):
    poster(d.m, "eye", 0, d.c, 1.1, d.z + .75, .62, 0, ("satin", (.7, .7, .66)))
    for j, x in enumerate(d.slots(.30, .28)): h = [.12, .26, .18][j % 3]; d.m.lathe([(.055, d.z), (.055, d.z + h)], "satin", (.62, .66, .62), n=20, at=(x, .42 + .14 * (j % 2), 0)); d.put("spectacles", x, .42 + .14 * (j % 2), d.rg.uniform(-15, 15), d.z + h)
    d.put("plant_calathea", d.u1 - .35, .85); card(d.m, "card", 13, d.u0 + .3, .24, d.z, .26)
@win("kitchen")
def _(d):
    T_ = tier(d, .58, .24, 2, "wood", (.62, .60, .50)); m = d.m; K = ["pot_enamel", "kettle_steel", "jug", "moka", "kettle_e", "bowl_b", "grinder_hand", "jug_clay"]; cs = [(.42, .04, .03), (.05, .16, .30), (.74, .70, .60), (.06, .22, .13), (.62, .42, .06)]
    for r, (y, z) in enumerate([(.33, d.z)] + T_):
        for j, x in enumerate(d.slots(.30, .25)):
            if (j + r) % 2: d.put(K[(j + 3 * r + d.i) % 8], x, y, d.rg.uniform(-30, 30), z)
            else: c = np.array(cs[(j + r) % 5]); R_, h = d.rg.uniform(.075, .11), d.rg.uniform(.08, .15); m.lathe([(R_ * .9, z), (R_, z + .012), (R_, z + h), (R_ * 1.05, z + h + .004), (R_ * 1.02, z + h + .012), (R_ * .5, z + h + .035), (.012, z + h + .04), (.018, z + h + .06), (.001, z + h + .066)], "gloss", c, n=24, at=(x, y, 0), cap=False); [m.tube([(x + s * R_, y - .02, z + h * .8), (x + s * (R_ + .025), y, z + h * .8), (x + s * R_, y + .02, z + h * .8)], .006, "gloss", (.03, .03, .03), n=6) for s in (-1, 1)]
    for j, x in enumerate(d.slots(.26, .35)): z = d.top - .55; d.wire(x, .75, z + .25); r = .10 + .02 * (j % 3); m.push(Tm(x, .75, z, rx=90)); m.lathe([(r * .85, .0), (r, .04)], "brass", (.70, .36, .18), n=24, cap=False); m.fan([(r * .85 * math.cos(a), r * .85 * math.sin(a), 0) for a in np.linspace(0, 6.283, 25)[:-1]], "brass", (.72, .38, .2)); m.pop(); m.box(x - .01, x + .01, .72, .73, z + r, z + .26, "iron", (.1, .1, .1))
@win("insurance")
def _(d):
    m = d.m; n = int((d.top - d.z - .9) / .045); [m.push(Tm(d.c, .16, d.top - .1 - k * .045, rx=78)) or (m.box(-d.w / 2 + .03, d.w / 2 - .03, -.025, .025, -.001, .001, "satin", (.66, .62, .52), b=0), m.pop()) for k in range(n)]; m.box(d.c - d.w / 2 + .03, d.c + d.w / 2 - .03, .172, .174, d.top - .1 - (n - 1) * .045 - .02, d.top - .08, "satin", (.60, .565, .475), b=0)          # blind closed, a sheet behind it: open slats are finer than a pixel from 45 m and flickered (STORE 115)
    [m.tube([(d.u0 + q, .16, d.top), (d.u0 + q, .16, d.top - .1 - n * .045)], .002, "linen", (.7, .66, .55), n=4) for q in (.3, d.w - .3)]; d.put("plant_pachira", d.u0 + .4, .6); d.put("plant_calathea", d.u1 - .4, .7); d.put("typewriter", d.c + .2, .6, 185); d.put("globe", d.c + 1.4, .5, 0); d.put("books_ency", d.c - 1.9, .6, 180); d.put("scale_balance", d.c - 1.1, .55, 0); [card(m, k, i, d.c + q, .30, d.z, w) for k, i, q, w in (("photo", 5, -.45, .36), ("photo", 8, .75, .30), ("card", 8, 2.2, .30), ("travel", 4, -2.6, .34))]; bookrow(d, d.c + 1.8, .85)
@win("furniture")
def _(d):
    m = d.m; m.box(d.u0 + .1, d.u1 - .1, .22, 1.2, d.z, d.z + .008, "cloth", (.28, .06, .05), b=0); m.box(d.u0 + .2, d.u1 - .2, .32, 1.1, d.z + .008, d.z + .010, "cloth", (.50, .40, .24), b=0)
    if d.i == 0: d.put("armchair_mid", d.u0 + .7, .72, 20); d.put("side_table", d.u0 + 1.3, .55, 0); d.put("lamp_ball", d.u0 + 1.3, .55, 0, d.z + float(bsize("side_table")[1][2])); d.put("cabinet_vintage", d.u1 - .75, .95, 0) if d.w > 2.6 else None
    else: d.put("sofa_old", d.c, .82, 0); d.put("table_coffee", d.c, .36, 0) if False else d.put("throw_pillows", d.c - .5, .75, 0, d.z + .42)
    [d.put(f, x, 1.2, 0, d.z + 1.15) for f, x in (("frame_c", d.u0 + .8), ("frame_d", d.u1 - .8))]
@win("camera")
def _(d):
    T_ = tier(d, .55, .17, 2, "satin", (.62, .58, .48)); m = d.m
    for r, (y, z) in enumerate([(.32, d.z)] + T_): [camera(m, x, y, z, d.rg.uniform(-25, 25), j + r) if (j + r) % 3 else d.put("camera", x, y, d.rg.uniform(-20, 20), z) for j, x in enumerate(d.slots(.28, .25))]
    [poster(m, "photo", 4 * d.i + k, x, 1.2, d.z + .85, .40 if k % 2 else .30, 0, ("satin", (.03, .03, .03))) for k, x in enumerate(d.slots(.5, .4))]; tripod(m, d.u1 - .4, .9, d.z, 1.15); camera(m, d.u1 - .4, .9, d.z + 1.17, 10, 1); d.put("binoculars", d.u0 + .3, .24, 30)
@win("sweets")
def _(d):
    P_ = [[(.62, .05, .06), (.75, .70, .62)], [(.10, .35, .12), (.65, .60, .15)], [(.62, .30, .04), (.65, .50, .08)], [(.65, .28, .40), (.75, .68, .62)], [(.14, .06, .03)], [(.08, .20, .45), (.72, .70, .66)], [(.55, .07, .30), (.60, .50, .06), (.06, .30, .20)]]; T_ = tier(d, .50, .20, 3, "wood", (.62, .38, .36), step=.25); k = d.i
    for r, (y, z) in enumerate(T_): [jarproto(P_, (j + r * 2 + k) % 7, int(d.rg.integers(2))).put(d.bm @ d.m.T @ Tm(x, y, z, rz=d.rg.uniform(-32, 32))) for j, x in enumerate(d.slots(.19, .24))]
    for j, x in enumerate(d.slots(.24, .3)): (pbox(d.m, "label", (3, 8, 0, 5, 11, 2)[(j // 2) % 6], x, .30, d.z, .12, .05, .17, d.rg.uniform(-10, 10)) if j % 2 else d.m.push(Tm(x, .3, d.z)) or (d.m.lathe([(.04, 0), (.05, .09)], "gloss", (.7, .66, .6), n=16), [d.m.tube([(0, 0, .06), (.05 * math.cos(a), .05 * math.sin(a), .22)], .0025, "matte", (.8, .78, .7), n=4) or d.m.lathe([(.001, .20), (.022, .215), (.028, .235), (.022, .255), (.001, .27)], "gloss", [(.6, .04, .05), (.62, .45, .05), (.08, .3, .12), (.08, .15, .4)][q % 4], n=10, at=(.052 * math.cos(a), .052 * math.sin(a), 0)) for q, a in enumerate(np.arange(0, 6.2, 1.05))], d.m.pop()))
@win("dime")
def _(d):
    T_ = tier(d, .60, .24, 2, "satin", (.62, .55, .40)); k = d.i * 7
    for r, (y, z) in enumerate(T_):
        for x in d.slots(.26, .22): s = d.rg.uniform(.15, .22); pbox(d.m, "box" if d.rg.random() < .55 else "label", k * 3, x, y - .08, z, s, .09, s * (1 if d.rg.random() < .5 else 1.3), d.rg.uniform(-8, 8)); k += 1
    for j, (key, rz) in enumerate((("bucket_blue", 0), ("radio_green", 10), ("h_alarm" if False else "kettle_steel", 30), ("basket_weave", 0), ("lamp_cloth", 0), ("globe", 0), ("mug_orange", 40), ("watering_can", 200))): x = d.u0 + .3 + j * .42; x < d.u1 - .25 and d.put(key, x, .33, rz)
    d.put("umbrella_open", d.c, .95, 0, d.top - .75, rx=170); [card(d.m, "card", q, d.u0 + .5 + 1.1 * i, .21, d.z, .20) for i, q in enumerate((1, 6)) if d.u0 + .5 + 1.1 * i < d.u1 - .2]
@win("workwear")
def _(d):
    n = d.slots(.85, .45); cl = [(.05, .09, .18), (.30, .20, .10), (.12, .14, .10), (.36, .07, .05)]
    for j, x in enumerate(n): coat(d, ["coat_brown", "coat_black"][(j + d.i) % 2], x, .70)
    [folded(d.m, x, .42, d.z, .30, .24, 6, cl, d.rg, .04) for x in d.slots(.85, .87) if x < d.u1 - .25]; d.put("rubber_boots", d.u0 + .32, .3, 10); d.put("boots", d.c, .3, -10); d.put("gloves", d.u1 - .35, .3, 30); d.put("toolbox", d.u1 - .4, .98, 0); card(d.m, "card", 6, d.c + .35, .22, d.z, .22)
@win("printer")
def _(d):
    m = d.m; [poster(m, "film" if k % 2 else "travel", k + d.i * 2, x, 1.2, d.z + .6, .44) for k, x in enumerate(d.slots(.55, .35))]; x = d.c; y = .62; z = d.z; ir = (.04, .045, .045)
    m.box(x - .22, x + .22, y - .16, y + .16, z, z + .10, "iron", ir, b=.01); m.box(x - .17, x + .17, y + .02, y + .10, z + .1, z + .62, "iron", ir, b=.01); m.push(Tm(x, y - .02, z + .28, rx=20)); m.box(-.17, .17, -.03, .0, 0, .30, "iron", (.35, .33, .3), b=.006); m.pop(); m.lathe([(.12, z + .66), (.12, z + .68)], "galv", (.5, .5, .5), n=24, at=(x, y + .02, 0)); m.push(Tm(x + .26, y + .05, z + .36, ry=90)); m.lathe([(.20, 0), (.22, 0), (.22, .025), (.20, .025)], "iron", (.30, .03, .025), n=36, cap=False); [m.push(Tm(rz=60 * a)) or (m.box(-.012, .012, 0, .205, .006, .02, "iron", (.30, .03, .025)), m.pop()) for a in range(6)]; m.pop()
    [card(m, k, i, q, .28, d.z, .20) for k, i, q in (("card", 0, d.u0 + .3), ("notice", 6, d.u0 + .62), ("card", 10, d.u1 - .3))]; m.box(d.u0 + .15, d.u0 + .62, .5, .82, d.z, d.z + .22, "oak", (.5, .38, .26), b=.006); [m.box(d.u0 + .18 + .055 * i, d.u0 + .225 + .055 * i, .50, .79, d.z + .22, d.z + .235, "mahog", (.6, .5, .4), b=.002) for i in range(8)]
@win("hotel")
def _(d): m = d.m; [curtain(m, *q, .15, d.top - .12, .16, (.34, .05, .05), folds=5, amp=.03, gather=(g, 1.2)) for q, g in (((d.u0 + .02, d.u0 + .55), -1), ((d.u1 - .55, d.u1 - .02), 1))]; d.put("plant_pachira", d.c, .55, 0, d.z); card(m, "card", 0, d.u0 + .75, .25, d.z, .26) if d.w > 1.8 else None
# ================================================================ rooms behind
RM = {}
def room(*n): return lambda f: [RM.__setitem__(k, f) for k in n]
@room("barber")
def _(m, bm, xa, xb, Dp, H, rg):
    for x in np.linspace(xa + 1.5, xb - 1.5, 3):
        m.push(Tm(x, 3.3, 0, rz=180)); m.lathe([(.27, 0), (.27, .03), (.08, .06), (.07, .42)], "chrome", (.7, .7, .7), n=24); m.box(-.27, .27, -.25, .25, .42, .56, "gloss", (.32, .03, .025), b=.05); m.push(Tm(0, .24, .52, rx=-12)); m.box(-.25, .25, -.05, .07, 0, .62, "gloss", (.32, .03, .025), b=.05); m.box(-.12, .12, -.04, .04, .66, .80, "gloss", (.32, .03, .025), b=.04); m.pop(); [m.box(s * .30 - .035, s * .30 + .035, -.2, .25, .70, .76, "gloss", (.78, .76, .70), b=.02) or m.box(s * .30 - .02, s * .30 + .02, .05, .15, .5, .72, "chrome", (.7, .7, .7)) for s in (-1, 1)]; m.box(-.2, .2, -.62, -.40, .16, .19, "chrome", (.6, .6, .6)); m.tube([(0, -.2, .45), (0, -.5, .18)], .02, "chrome", (.7, .7, .7), n=8); m.pop()
        m.box(x - .5, x + .5, Dp - .06, Dp - .03, 1.05, 2.1, "chrome", (.8, .82, .82), b=.005); m.box(x - .55, x + .55, Dp - .4, Dp - .02, .8, .86, "marble", (.95, .95, .95))
@room("laundry")
def _(m, bm, xa, xb, Dp, H, rg):
    for k, x in enumerate(np.arange(xa + .5, xb - .4, .74)):
        y = 4.6; m.box(x - .34, x + .34, y, y + .7, .0, 1.05, "gloss", (.78, .79, .77), b=.02); m.box(x - .34, x + .34, y + .1, y + .7, 1.05, 1.25, "gloss", (.05, .20, .24), b=.015); m.push(Tm(x, y, .56, rx=90)); m.lathe([(.23, 0), (.23, .03), (.18, .045), (.17, .02)], "chrome", (.75, .75, .75), n=28, cap=False); m.lathe([(.17, .018), (.10, .045), (.001, .055)], "glass", n=24, cap=False); m.fan([(.17 * math.cos(a), .17 * math.sin(a), .008) for a in np.linspace(0, 6.283, 25)[:-1]], "matte", [(.35, .12, .10), (.03, .03, .035), (.10, .18, .30), (.45, .42, .36)][k % 4]); m.pop(); m.box(x + .15, x + .28, y - .008, y, .92, 1.0, "chrome", (.6, .6, .6))
    for k in range(5): x = xa + 1.4 + k * .62; bput("chair_school", bm @ Tm(x, 2.3, 0, rz=180))
    m.box(xb - 2.4, xb - .8, 2.2, 3., .82, .86, "gloss", (.7, .55, .3), b=.01); [m.box(q, q + .04, 2.25, 2.95, 0, .82, "galv", (.6, .6, .6)) for q in (xb - 2.3, xb - .94)]
@room("tavern")
def _(m, bm, xa, xb, Dp, H, rg):
    m.box(xa + .4, xb - .4, 4.6, 5.2, 0, 1.05, "mahog", (.9, .75, .65), b=.01); m.box(xa + .35, xb - .35, 4.5, 5.25, 1.05, 1.10, "oak", (.40, .25, .15), b=.012); [bput("stool_bar", bm @ Tm(x, 4.1, 0, rz=x * 50)) for x in np.arange(xa + .9, xb - .8, .75)]
    for z in (1.4, 1.75, 2.1): m.box(xa + .6, xb - .6, Dp - .25, Dp - .02, z - .03, z, "mahog", (.8, .7, .6)); [m.lathe([(.034, z), (.034, z + .17), (.012, z + .22), (.012, z + .28)], "gloss", [(.03, .10, .04), (.30, .12, .03), (.04, .04, .05), (.5, .42, .25)][int(rg.integers(4))], n=10, at=(x, Dp - .14, 0)) for x in np.arange(xa + .7, xb - .65, .10) if rg.random() < .85]
@room("hotel")
def _(m, bm, xa, xb, Dp, H, rg):
    m.box(xb - 3.4, xb - .8, 4.8, 5.4, 0, 1.08, "mahog", (.9, .75, .65), b=.01); m.box(xb - 3.5, xb - .7, 4.7, 5.45, 1.08, 1.13, "marble", (.9, .88, .84), b=.01); bput("bell_brass", bm @ Tm(xb - 2, 4.9, 1.13)); [m.box(xb - 3.2 + i * .28, xb - 2.97 + i * .28, Dp - .12, Dp - .02, 1.5 + j * .2, 1.67 + j * .2, "mahog", (.6, .5, .4)) for i in range(8) for j in range(4)]; bput("armchair", bm @ Tm(xa + 1.5, 2.4, 0, rz=150)); bput("armchair", bm @ Tm(xa + 3.2, 2.6, 0, rz=215)); bput("table_round_b", bm @ Tm(xa + 2.35, 2.1, 0)); m.box(xa + .6, xa + 4, 1.3, 3.6, .002, .012, "cloth", (.26, .05, .05), b=0)
def furnish(trade, m, bm, xa, xb, Dp, H, rg): RM[trade](m, bm, xa, xb, Dp, H, rg) if trade in RM else None
