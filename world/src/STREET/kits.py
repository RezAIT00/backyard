"""garden things made once and placed many times. Each function returns a builder: origin on the ground, front looks to -y"""
import math, random, numpy as np
from mb import *
from parts import tone, mixc, rail, post, steps, panes
WHITE, DK, GREY = (.80, .79, .75), (.06, .06, .065), (.42, .42, .41)
def _loft(m, rings, mat, col, caps=(1, 1)):
    """closed skin through rings of equal point count, bottom to top (counterclockwise from above)"""
    R = np.array(rings, float); n = R.shape[1]; c = R.mean((0, 1)); a, b = R[:-1], R[1:]; Q = np.stack([a, np.roll(a, -1, 1), np.roll(b, -1, 1), b], 2).reshape(-1, 4, 3); e = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(R[:, 0], axis=0), axis=1))])
    m.quads(Q, mat, col, out=Q.mean(1) - np.array([c[0], c[1], 0]) * [1, 1, 0] - Q.mean(1) * [0, 0, 1])
    if caps[0]: m.poly(R[0], mat, col, out=(0, 0, -1))
    if caps[1]: m.poly(R[-1], mat, col, out=(0, 0, 1))
def rr(x0, x1, y0, y1, z, r=.03, k=3): return [(cx + r * math.cos(t), cy + r * math.sin(t), z) for cx, cy, t0 in ((x1 - r, y1 - r, 0), (x0 + r, y1 - r, 90), (x0 + r, y0 + r, 180), (x1 - r, y0 + r, 270)) for t in np.radians(t0 + np.linspace(0, 90, k))]
def _skin(m, R, mat, C, top=True):
    """closed skin through rings, soft all over. C = colour per ring (K,3) or per point (K,J,3)"""
    R = np.array(R, float); K, J = R.shape[:2]; C = np.asarray(C, float); C = np.broadcast_to(C[:, None] if C.ndim == 2 else C, R.shape); dj = np.roll(R, -1, 1) - np.roll(R, 1, 1); n = np.cross(dj, np.gradient(R, axis=0)); n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-9); q = lambda X: np.stack([X[:-1], np.roll(X, -1, 1)[:-1], np.roll(X, -1, 1)[1:], X[1:]], 2).reshape(-1, 4, X.shape[-1]); s_ = np.cumsum(np.linalg.norm(R - np.roll(R, 1, 1), axis=2), 1); h_ = np.cumsum(np.r_[0, np.linalg.norm(np.diff(R, axis=0), axis=2).mean(1)])
    U = np.stack([s_, np.broadcast_to(h_[:, None], s_.shape)], -1) if not top else R[..., :2] + n[..., :2] * (R[..., 2:].max() - R[..., 2:]); m.quads(q(R), mat, q(C), q(n), q(U) if top else None)
def bin_(col=(.07, .10, .08), lid=None, open_=0., s=0):
    """wheeled bin: one moulding, soft edges; bleached and dusty on top, mud at the foot, runs of dirt under the rim"""
    m = MB(s); r = m.np; lid = np.array(lid or tone(col, .95), float); col = np.array(col, float); w = .26; mud, chalk = np.array([.21, .175, .125]), np.array([.40, .39, .355]); J = 4 * 6
    zz = np.array([.04, .047, .062, .10, .16, .24, .36, .50, .66, .80, .90, .930]); t = np.clip((zz - .10) / .83, 0, 1); ins = np.array([.022, .010, .003] + [0] * 9); B = [rr(-.213 - .047 * a + i, .213 + .047 * a - i, -.25 - .06 * a + i, .21 + .09 * a - i, z, .050, 6) for a, i, z in zip(t, ins, zz)]; f = np.clip(.62 * np.exp(-(zz - .04) / .11), 0, 1)[:, None, None] * r.uniform(.6, 1.15, (1, J, 1)); run = (r.random(J) ** 3)[None, :, None] * np.clip((zz - .35) / .55, 0, 1)[:, None, None] * .30; C = (col * (1.08 + .10 * (zz[:, None, None] - .5)) * (1 - f) + mud * f) * (1 - run) + mud * run * .6; _skin(m, B, "binplast", C, top=False); m.poly(B[0], "binplast", col * .6, out=(0, 0, -1))
    e = [(-.002, .926), (.018, .928), (.022, .934), (.022, .962), (.019, .968), (.0, .969)]; _skin(m, [rr(-w - a, w + a, -.31 - a, .30 + a, z, .052, 6) for a, z in e], "binplast", np.array([col * k for k in (.6, .8, 1.1, 1.15, 1.2, .9)]), top=False)
    for x in (-.125, 0, .125): m.beam((x, -.2545, .17), (x, -.3035, .85), .050, .016, "binplast", tuple(col * 1.05), up=(0, -1, -.07), bev=.006)
    with m.at(M=trans(0, .33, .975) @ rotx(open_)):
        E = [(.012, .0), (.0, .0), (-.0015, .006), (-.0010, .019), (.003, .0265), (.012, .033), (.026, .0415), (.044, .0515), (.064, .0600), (.088, .0660), (.118, .0695), (.155, .0715), (.200, .0728), (.245, .0733)]; hx, hy, cy = w + .025, .345, -.345; L_ = [rr(-hx + d, hx - d, cy - hy + d, cy + hy - d, z, min(.055 + .25 * d, (hx - d) * .95), 6) for d, z in E]; P = np.array(L_); fl = np.clip((np.array([z for _, z in E]) - .03) / .035, 0, 1)[:, None, None]; bl = .5 + .5 * np.sin(P[..., :1] * 13 + 1.3 + 3 * np.sin(P[..., 1:2] * 7)) * np.sin(P[..., 1:2] * 11 + .7); C = lid * (1.10 - .18 * (1 - fl)); a = fl * (.16 + .17 * bl) + .05; C = C * (1 - a) + chalk * a; _skin(m, L_, "binplast", C); m.poly(L_[-1], "binplast", C[-1].mean(0), out=(0, 0, 1)); m.poly(L_[0], "binplast", lid * .4, out=(0, 0, -1))
        for x in (-.13, .13): m.beam((x, -.585, .0700), (x, -.13, .0700), .030, .012, "binplast", tuple(lid * .84 + chalk * .20), up=(0, 0, 1), bev=.005)
        m.beam((-.095, -.704, .010), (.095, -.704, .010), .034, .017, "binplast", tuple(lid * .95), bev=.006); [m.cyl(x, -.004, -.004, .020, .011, "binplast", tuple(col), 10) for x in (-.17, .17)]
    m.tube([(-.2, .30, .935), (-.2, .385, .955), (-.185, .405, .965), (.185, .405, .965), (.2, .385, .955), (.2, .30, .935)], .0135, "binplast", tuple(col * 1.1), 10); [m.lathe([(0, 0), (.066, 0), (.070, .003), (.094, .004), (.100, .010), (.100, .040), (.094, .046), (.070, .047), (.066, .05), (0, .05)], "rubber", (.075, .07, .062), 26, x, .24, .10, axis="x") for x in (-.270, .220)]; m.tube([(-.26, .24, .10), (.26, .24, .10)], .012, "galv", n=8); o_ = r.random(2) * 3; [e_[2].__iadd__(o_) for w_ in ("q", "t") for e_ in getattr(m, w_)]; return m          # every bin another part of the scan
def crate(col, s=0):
    m = MB(s); w, d = .28, .19; _loft(m, [rr(-w + .02, w - .02, -d + .02, d - .02, 0), rr(-w, w, -d, d, .30), rr(-w - .015, w + .015, -d - .015, d + .015, .30), rr(-w - .015, w + .015, -d - .015, d + .015, .325)], "plastic", col, (1, 0)); r = m.rng
    m.quads([[(-w, -d, .22), (w, -d, .22), (w, d, .22), (-w, d, .22)]], "paper", (.35, .30, .22), out=(0, 0, 1))
    for i in range(9): a = r.uniform(0, 3.14); x, y = r.uniform(-.18, .18), r.uniform(-.11, .11); c = r.choice([(.55, .43, .28), (.62, .60, .55), (.30, .38, .45), (.50, .16, .12)]); M = trans(x, y, r.uniform(.22, .33)) @ rotz(a) @ rotx(r.uniform(-.5, .5)); m.merge(_b(.11, .07, .035, "paper", c), M) if i % 2 else m.merge(_cyl(.034, .20, "plastic", c), M @ roty(1.5))
    return m
def _b(a, b, c, mat, col): m = MB(1); m.bx(-a, a, -b, b, -c, c, mat, col); return m
def _cyl(r, h, mat, col): m = MB(1); m.cyl(0, 0, -h / 2, h / 2, r, mat, col, 12); return m
def mailbox(col=(.10, .11, .12), kind=0, s=0, wood=(.62, .54, .42)):
    m = MB(s); H = 1.05; q = np.linspace(0, math.pi, 37)
    if kind == 2: m.bx(-.05, .05, -.05, .05, -.3, 1.25, "smooth", wood, .006); m.bx(-.05, .05, -.30, .20, 1.0, 1.05, "smooth", wood, .006); m.beam((0, -.22, 1.0), (0, -.04, .78), .05, .05, "smooth", wood); m.bx(-.065, .065, -.065, .065, 1.25, 1.27, "smooth", wood, .004); y0, y1, z = -.42, .06, 1.05
    else: m.bx(-.045, .045, -.045 + .02, .045 + .02, -.3, H, "rawwood" if kind == 0 else "smooth", wood, .006); m.bx(-.08, .08, -.22, .22, H, H + .022, "rawwood" if kind == 0 else "smooth", wood, .004); y0, y1, z = -.25, .23, H + .022
    R = lambda y, w, k=1.: [(w * math.cos(t), y, z + .10 + w * k * math.sin(t)) for t in q]; w = .085; ring = lambda y, w: [(w, y, z), *R(y, w), (-w, y, z)]; A_, B_ = np.array(ring(y0, w)), np.array(ring(y1, w)); mt = "galv" if kind == 0 and col[0] > .4 else "iron"
    Q = np.stack([A_[:-1], B_[:-1], B_[1:], A_[1:]], 1); n = np.zeros((len(Q), 4, 3)); [n.__setitem__((slice(None), i), (lambda p: np.stack([p[:, 0], p[:, 0] * 0, np.maximum(p[:, 2] - z - .10, 0)], 1) + 1e-6)(Q[:, i])) for i in range(4)]; n /= np.linalg.norm(n, axis=2, keepdims=True); m.quads(Q, mt, col, n=n); m.poly(B_, mt, col, out=(0, 1, 0)); V = [(y0 + .030, w + .0008, 1), (y0 + .030, w + .0045, 1), (y0 + .0285, w + .006, 1), (y0 - .009, w + .006, .92), (y0 - .0135, w + .0035, .8), (y0 - .0150, w - .001, .3), (y0 - .0150, w - .012, .1), (y0 - .0125, w - .016, .1)]; O = np.array([(0, z + .10)]); rad = np.array([(1., 0., 0.)] + [(math.cos(t), 0., math.sin(t)) for t in q] + [(-1., 0., 0.)]); RR = [np.array(ring(y, k)) for y, k, _ in V]; NN = [rad * a + np.array([0, -math.sqrt(max(0, 1 - a * a)), 0]) for *_, a in V]          # door: rolled edge, sunk panel
    for (a, na), (b, nb) in zip(zip(RR, NN), zip(RR[1:], NN[1:])): fl = np.stack([a[:-1], b[:-1], b[1:], a[1:]], 1); m.quads(fl, mt, col, n=np.stack([na[:-1], nb[:-1], nb[1:], na[1:]], 1))
    m.poly(RR[-1], mt, tone(col, .92), out=(0, -1, 0))
    m.beam((0, y0 - .02, z + .155), (0, y0 - .02, z + .185), .02, .012, "brass", (.6, .5, .3)); m.bx(w + .0014, w + .0040, y0 + .100, y0 + .125, z + .040, z + .240, "smooth", (.50, .06, .04), .0008); m.bx(w + .0014, w + .0040, y0 + .060, y0 + .1005, z + .190, z + .240, "smooth", (.50, .06, .04), .0008); m.lathe([(.0095, -.002), (.0095, .0014), (.0040, .0014)], "galv", (.5, .5, .48), 20, w, y0 + .1125, z + .058, axis="x"); m.lathe([(.0075, .0038), (.0075, .0048), (.0060, .0066), (.0030, .0076), (0, .0078)], "galv", (.55, .55, .52), 20, w, y0 + .1125, z + .058, axis="x"); m.bx(w - .001, w + .0052, y0 + .1262, y0 + .1290, z + .070, z + .082, "galv", (.5, .5, .48), .0006); return m          # flag on a rivet with a washer, against its stop
def firewood(L=1.9, H=1.15, s=0):
    m = MB(s); r = m.rng; m.boxes([(-L / 2, L / 2, y - .045, y + .045, .02, .11) for y in (-.14, .14)] + [(x - .045, x + .045, y - .045, y + .045, 0, H + .1) for x in (-L / 2 - .05, L / 2 + .05) for y in (-.14, .14)], "rawwood", (.55, .47, .38), .005); y = 0; z = .11; row = 0
    while z < H:
        x = -L / 2 + .06 + (.05 if row % 2 else 0)
        while x < L / 2 - .05:
            d = r.uniform(.045, .075); k = r.choice((3, 5, 6, 9)); a0 = r.uniform(0, 6.3); h = r.uniform(.17, .21); t = a0 + np.arange(k) / k * 6.283; P = np.stack([x + d * np.cos(t), t * 0, z + d + d * np.sin(t)], 1); F_, K = P + [0, -h + r.uniform(-.02, .02), 0], P + [0, h, 0]; bark = tone((.30, .22, .15), r.uniform(.7, 1.3)); wood = tone(r.choice([(.62, .44, .25), (.55, .40, .26), (.48, .38, .28)]), r.uniform(.8, 1.15))
            nr = np.stack([np.cos(t), t * 0, np.sin(t)], 1); m.quads(np.stack([F_, np.roll(F_, -1, 0), np.roll(K, -1, 0), K], 1), "rawwood", [bark if i % 3 or k > 6 else wood for i in range(k)], out=nr + np.roll(nr, -1, 0)); m.poly(F_, "rawwood", wood, out=(0, -1, 0)); m.poly(K, "rawwood", wood, out=(0, 1, 0)); x += d * 1.9
        z += .108; row += 1
    m.quads([[(-L / 2 - .12, -.30, H + .10), (L / 2 + .12, -.30, H + .10), (L / 2 + .12, .30, H + .20), (-L / 2 - .12, .30, H + .20)]], "galv", (.40, .36, .33)); return m
def hoop(s=0, col=(.08, .08, .09)):
    m = MB(s); m.tube([(0, .75, -.3), (0, .75, 2.7), (0, .62, 3.0), (0, .20, 3.12), (0, .058, 3.14)], .045, "iron", col, 12); m.tube([(0, .74, 2.35), (0, .20, 2.95), (0, .058, 3.02)], .025, "iron", col, 8); m.bx(-.90, .90, .02, .06, 2.90, 3.95, "smooth", (.80, .80, .78), .012)
    for a, b, c, d in ((-.88, .88, 2.92, 2.955), (-.88, .88, 3.895, 3.93), (-.88, -.845, 2.92, 3.93), (.845, .88, 2.92, 3.93), (-.295, .295, 3.06, 3.105), (-.295, .295, 3.46, 3.505), (-.295, -.25, 3.06, 3.5), (.25, .295, 3.06, 3.5)): m.bx(a, b, .014, .021, c, d, "smooth", (.55, .10, .06), 0)
    t = np.linspace(0, 2 * math.pi, 25); c = (0, -.40, 3.05); m.tube([(.23 * math.cos(a), c[1] + .23 * math.sin(a), 3.05) for a in t], .010, "iron", (.65, .16, .05), 7, False); m.bx(-.07, .07, -.18, .02, 3.0, 3.045, "iron", (.6, .15, .05), .004); rad = lambda k: .225 - .10 * k + .03 * k * k
    for i in range(12):
        for sg in (1, -1): m.tube([(rad(k) * math.cos(i / 12 * 6.283 + sg * k * 1.05), c[1] + rad(k) * math.sin(i / 12 * 6.283 + sg * k * 1.05), 3.045 - .42 * k) for k in np.linspace(0, 1, 6)], .0035, "cloth", (.75, .74, .70), 3, False)
    return m
def ball(r=.12, col=None, s=0):
    if col is None: import real; return real.ball()
    m = MB(s); q = np.linspace(0, math.pi, 12); m.lathe([(r * math.sin(a), r - r * math.cos(a)) for a in q], "matte", col, 20); return m
def adirondack(col=(.40, .30, .22), s=0):
    m = MB(s); mt = "smooth"; b = lambda *a: m.bx(*a, mt, tone(col, m.rng.uniform(.92, 1.06)), .005)
    for x in (-.29, .27): b(x, x + .022, -.36, -.27, 0, .55); m.beam((x + .011, -.36, .33), (x + .011, .55, .02), .022, .11, mt, col); b(x - .05, x + .075, -.42, .28, .55, .572); m.beam((x + .011, .24, .55), (x + .011, .16, .20), .022, .06, mt, col)
    for i in range(6): y = -.36 + i * .088; z = .355 - (y + .36) * .33; m.beam((-.27, y, z), (.27, y, z), .078, .018, mt, tone(col, m.rng.uniform(.9, 1.08)), up=(0, .33, 1))
    for i in range(6): x = -.235 + i * .094; h = .82 - .05 * abs(i - 2.5) ** 1.6; m.beam((x, .10, .19), (x * 1.12, .10 + h * .42, .19 + h * .91), .084, .018, mt, tone(col, m.rng.uniform(.9, 1.08)), up=(0, -.9, .42))
    return m
def porch_swing(col=WHITE, zc=2.4, s=0):
    m = MB(s); b = lambda *a: m.bx(*a, "smooth", tone(col, m.rng.uniform(.94, 1.03)), .004); [b(-.68, .68, y, y + .055, .43, .45) for y in np.arange(-.24, .22, .065)]; [m.beam((x, .24, .46), (x, .34, .92), .055, .014, "smooth", col, up=(0, -1, 0)) for x in np.linspace(-.63, .63, 15)]; [b(-.70, .70, y, y + .03, z, z + .06) for y, z in ((-.25, .38), (.20, .38), (.325, .90))]
    for x in (-.70, .66): b(x, x + .04, -.27, .26, .39, .43); b(x, x + .05, -.27, .28, .66, .685); b(x, x + .04, -.25, -.21, .43, .66); b(x, x + .04, .20, .24, .43, .66); [m.tube([(x + .02, y, .67), (x + .02, .0, 1.25), (x + .02, 0, zc)], .006, "iron", (.040, .038, .036), 5) for y in (-.24, .22)]
    return m
def cushion(col, a=.22, s=0): m = MB(s); m.grid(lambda u, v: np.stack([(u - .5) * 2 * a, (v - .5) * 2 * a, .07 * (np.sin(u * math.pi) * np.sin(v * math.pi)) ** .45 + .05], -1), 10, 10, "cloth", col); m.grid(lambda u, v: np.stack([(u - .5) * 2 * a, (.5 - v) * 2 * a, .05 - .05 * (np.sin(u * math.pi) * np.sin(v * math.pi)) ** .45], -1), 10, 10, "cloth", col); return m
def table(col=(.45, .40, .34), s=0): m = MB(s); m.cyl(0, 0, .46, .49, .25, "smooth", col, 24); [m.beam((.05 * math.cos(a), .05 * math.sin(a), .47), (.2 * math.cos(a), .2 * math.sin(a), 0), .03, .03, "smooth", col) for a in (0.5, 2.6, 4.7)]; return m
def pot(r=.17, h=.30, col=(.50, .27, .18), s=0): m = MB(s); m.lathe([(0, .0), (r * .68, 0), (r * .92, h * .82), (r * 1.06, h * .82), (r * 1.06, h), (r * .92, h), (r * .88, h * .88), (0, h * .88)], "matte", col, 24); m.quads([[(-r * .6, -r * .6, h * .885), (r * .6, -r * .6, h * .885), (r * .6, r * .6, h * .885), (-r * .6, r * .6, h * .885)]], "soil", (.6, .55, .5), out=(0, 0, 1)); return m
def flag(cols, w=.30, h=.45, s=0):
    """small garden flag on an iron holder, plain stripes"""
    m = MB(s); m.tube([(.0, 0, -.1), (0, 0, .95), (w + .04, 0, .95)], .005, "iron", (.034, .033, .032), 6); n = len(cols)
    for i, c in enumerate(cols): z1, z0 = .93 - h * i / n, .93 - h * (i + 1) / n; F = lambda u, v, z0=z0, z1=z1: np.stack([.02 + u * w, .02 * np.sin(u * 7 + v), z0 + v * (z1 - z0)], -1); m.grid(F, 8, 3, "cloth", c)
    return m
def porch_flag(cols, s=0):
    """pole held at an angle on a porch post, hanging cloth in plain colour fields"""
    m = MB(s); d = np.array([0, -.72, .69]); m.tube([(0, 0, 0), tuple(d * 1.55)], .013, "smooth", (.75, .72, .65), 8); m.lathe([(0, 0), (.022, .01), (.03, .035), (.02, .06), (0, .068)], "brass", (.7, .55, .25), 10, 0, d[1] * 1.55, d[2] * 1.53); m.bx(-.03, .03, -.02, .02, -.05, .05, "brass", (.6, .5, .3)); n = len(cols)
    for i, c in enumerate(cols):
        a, b = i / n, (i + 1) / n
        def F(u, v, a=a, b=b): t = a + (b - a) * u; k = .50 + t * 1.0; return np.stack([.05 * np.sin(t * 9 + v * 2) * v, d[1] * k + .06 * np.sin(t * 6) * v, d[2] * k - v * (.82 + .05 * np.sin(t * 8)) - .02], -1)
        m.grid(F, 7, 12, "cloth", c)
    return m
def kettle(col=(.05, .05, .06), s=0):
    m = MB(s); q = np.linspace(0, math.pi / 2, 9); R = .285; m.lathe([(R * math.sin(a), .80 - R * .85 * math.cos(a)) for a in q], "iron", col, 28); m.lathe([(R * 1.02 * math.cos(a), .81 + R * .72 * math.sin(a)) for a in q], "iron", col, 28); m.tube([(-.05, 0, 1.01), (-.05, 0, 1.06), (.05, 0, 1.06), (.05, 0, 1.01)], .011, "rawwood", (.4, .28, .18), 7); [m.beam((.17 * math.cos(a), .17 * math.sin(a), .60), (.30 * math.cos(a), .30 * math.sin(a), .0), .022, .022, "galv") for a in (.5, 2.6, 4.7)]; m.cyl(0, 0, .36, .375, .19, "galv", (.6, .6, .6), 20); [m.lathe([(0, 0), (.07, 0), (.08, .01), (.08, .03), (0, .035)], "rubber", (.05, .05, .05), 14, .27 * math.cos(a), .27 * math.sin(a), .08, axis="x") for a in (.5, 2.6)]; return m
def birdhouse(col=(.45, .36, .25), s=0): m = MB(s); m.bx(-.03, .03, -.03, .03, -.3, 1.75, "rawwood", (.6, .53, .44)); m.bx(-.08, .08, -.09, .08, 1.75, 1.98, "smooth", col, .004); [m.beam((-.13 * sg * 0, -.13, 2.075), (0, -.13, 2.075), .01, .01, "smooth", col) for sg in ()]; [m.quads([[(0, -.13, 2.074 - d), (sg * .13, -.13, 1.936 - d), (sg * .13, .11, 1.936 - d), (0, .11, 2.074 - d)]], "rawwood", (.35, .28, .22), out=(sg * o_, 0, o_)) for sg in (-1, 1) for d, o_ in ((0, 1), (.006, -1))]; m.poly([(-.08, -.09, 1.98), (.08, -.09, 1.98), (0, -.09, 2.065)], "smooth", col, out=(0, -1, 0)); m.poly([(-.08, .08, 1.98), (.08, .08, 1.98), (0, .08, 2.065)], "smooth", col, out=(0, 1, 0)); m.lathe([(0, 0), (.018, 0)], "dark", (.03, .03, .03), 14, 0, -.0915, 1.90, axis="-y"); m.tube([(0, -.09, 1.86), (0, -.13, 1.86)], .005, "rawwood", n=5); return m
def birdbath(s=0): m = MB(s); m.lathe([(0, -.05), (.19, -.05), (.19, .05), (.11, .09), (.07, .20), (.065, .45), (.10, .60), (.27, .70), (.29, .76), (.26, .76), (.20, .72), (0, .70)], "concrete", (.85, .83, .78), 32); m.lathe([(0, .735), (.235, .735)], "glass", (.8, .9, .9), 24); return m
def trampoline(s=0):
    m = MB(s); t = np.linspace(0, 6.283, 41); R = 1.5; m.tube([(R * math.cos(a), R * math.sin(a), .72) for a in t], .022, "galv", n=8, caps=False); m.lathe([(0, .70), (1.18, .715)], "cloth", (.03, .03, .03), 40); m.lathe([(1.19, .725), (1.52, .735), (1.53, .70)], "plastic", (.05, .10, .20), 40)
    for i in range(6): a = i / 6 * 6.283; x, y = R * math.cos(a), R * math.sin(a); m.tube([(x, y, .72), (x, y, .02)], .02, "galv", n=8); m.tube([(x * 1.03, y * 1.03, .1), (x * 1.03, y * 1.03, 2.25)], .017, "matte", (.08, .16, .28), 8)
    m.tube([(R * 1.03 * math.cos(a), R * 1.03 * math.sin(a), 2.24) for a in t], .010, "matte", (.08, .16, .28), 6, False)
    for z in np.arange(.8, 2.24, .12): m.tube([(R * 1.0 * math.cos(a), R * 1.0 * math.sin(a), z) for a in t], .0022, "rubber", (.06, .06, .06), 3, False)
    [m.tube([(R * math.cos(a), R * math.sin(a), .74), (R * math.cos(a), R * math.sin(a), 2.24)], .0022, "rubber", (.06, .06, .06), 3, False) for a in np.linspace(0, 6.283, 73)]; return m
def clothesline(s=0):
    m = MB(s); r = m.rng
    for x in (-2.3, 2.3): m.bx(x - .045, x + .045, -.045, .045, -.4, 1.95, "rawwood", (.55, .50, .44)); m.bx(x - .035, x + .035, -.6, .6, 1.86, 1.95, "rawwood", (.55, .50, .44))
    for y in (-.5, 0, .5): m.tube([(x, y, 1.93 - .10 * (1 - (x / 2.3) ** 2)) for x in np.linspace(-2.3, 2.3, 9)], .003, "cloth", (.8, .8, .78), 4)
    x = -2.0
    while x < 1.6:
        w, h = r.uniform(.35, 1.2), r.uniform(.5, 1.05); c = r.choice([(.78, .77, .74), (.35, .45, .58), (.70, .62, .50), (.62, .30, .28), (.72, .74, .66)]); y = r.choice((-.5, 0, .5)); ph = r.uniform(0, 6); m.grid(lambda u, v: np.stack([x + u * w, y + (1 - v) * .05 * np.sin(u * w * 9 + ph + v), 1.93 - .10 * (1 - ((x + u * w) / 2.3) ** 2) - (1 - v) * h], -1), 14, 7, "cloth", c); x += w + r.uniform(.03, .25)
    return m
def sale(txt=0, s=0):
    m = MB(s); m.bx(-.05, .05, -.05, .05, -.4, 1.75, "smooth", WHITE, .006); m.bx(.05, .85, -.035, .035, 1.52, 1.60, "smooth", WHITE, .006); m.bx(.14, .80, -.012, .012, .98, 1.44, "smooth", (.10, .22, .20), .003); [m.tube([(x, 0, 1.44), (x, 0, 1.52)], .004, "iron", n=5) for x in (.2, .74)]; m.txt = [("FOR SALE", .47, -.014, 1.27, .095, (.8, .78, .7)), ("BY OWNER", .47, -.014, 1.10, .055, (.8, .78, .7))]; return m
def bench(col=(.36, .26, .17), s=0):
    m = MB(s)
    for x in (-.72, .72): m.bx(x - .025, x + .025, -.24, .24, .0, .04, "iron", (.034, .033, .032)); m.bx(x - .025, x + .025, -.22, -.17, 0, .43, "iron", (.034, .033, .032)); m.beam((x, .20, 0), (x, .31, .86), .05, .05, "iron", (.034, .033, .032)); m.bx(x - .025, x + .025, -.24, .24, .39, .43, "iron", (.034, .033, .032)); m.bx(x - .03, x + .03, -.26, .22, .62, .65, "iron", (.034, .033, .032))
    [m.bx(-.85, .85, y, y + .085, .43, .465, "rawwood", tone(col, m.rng.uniform(1.4, 1.7)), .005) for y in (-.25, -.145, -.04, .065)]; [m.beam((-.85, .235 + (z - .43) * .13, z), (.85, .235 + (z - .43) * .13, z), .03, .085, "rawwood", tone(col, m.rng.uniform(1.4, 1.7))) for z in (.56, .68, .80)]; return m
def swingset(s=0):
    m = MB(s); c = (.10, .22, .32); z = 2.35
    for x in (-2.2, 2.2): [m.tube([(x, 0, z), (x * 1.06, sg * 1.15, -.1)], .038, "matte", c, 12) for sg in (-1, 1)]; m.tube([(x * 1.03, -.62, 1.1), (x * 1.03, .62, 1.1)], .022, "matte", c, 8)
    m.tube([(-2.35, 0, z), (2.35, 0, z)], .042, "matte", c, 12)
    for i, (x, a) in enumerate(((-1.35, .06), (-.35, -.03), (.95, .02))):
        L = 1.85
        with m.at(M=trans(x, 0, z) @ rotx(a)):
            [m.tube([(q, 0, -.03), (q, 0, -L)], .0055, "galv", (.6, .6, .6), 5) for q in (-.23, .23)]; m.grid(lambda u, v: np.stack([(u - .5) * .48, (v - .5) * .16, -L - .05 * np.sin(u * math.pi)], -1), 10, 3, "rubber", (.05, .05, .055)); m.grid(lambda u, v: np.stack([(u - .5) * .48, (.5 - v) * .16, -L - .012 - .05 * np.sin(u * math.pi)], -1), 10, 3, "rubber", (.05, .05, .055))
    return m
def slide(s=0):
    m = MB(s); c = (.52, .10, .06); y = lambda t: -2.6 * t; z = lambda t: 1.75 * (1 - ss(0, .92, np.asarray(t))) + .28 * ss(.0, 1, np.asarray(t)); T = np.linspace(0, 1, 26); P = [(0, float(y(t)), float(z(t))) for t in T]; m.sweep([(-.24, .16), (-.25, .16), (-.25, -.01), (.25, -.01), (.25, .16), (.24, .16), (.24, .0), (-.24, .0)], P, "galv", (.75, .75, .75), closed=True, smooth=False); [m.tube([(x, float(y(t)), float(z(t)) + .165) for t in T], .017, "matte", c, 8) for x in (-.245, .245)]
    [m.tube([(x, .72, -.1), (x, .10, 1.72), (x, .10, 2.45), (x, -.35, 2.40), (x, -.5, 1.78)], .019, "matte", c, 8) for x in (-.25, .25)]; [m.bx(-.25, .25, .72 - .62 * k - .06, .72 - .62 * k + .06, k * 1.8 - .02, k * 1.8 + .01, "galv", (.6, .6, .6), .003) for k in np.arange(.08, 1, .125)]; m.bx(-.27, .27, -.05, .45, 1.72, 1.75, "galv", (.6, .6, .6)); [m.tube([(x, -1.4, .95), (x, -1.4, -.1)], .018, "matte", c, 8) for x in (-.22, .22)]; return m
def seesaw(s=0):
    m = MB(s); m.tube([(-.25, 0, -.1), (-.25, 0, .5), (.25, 0, .5), (.25, 0, -.1)], .03, "matte", (.10, .22, .32), 10)
    with m.at(M=trans(0, 0, .56) @ rotx(.17)): m.bx(-.13, .13, -1.75, 1.75, -.025, .025, "smooth", (.55, .42, .10), .008); [(m.tube([(-.16, y, .02), (-.16, y, .28), (.16, y, .28), (.16, y, .02)], .012, "matte", (.10, .22, .32), 7)) for y in (-1.25, 1.25)]
    return m
def spring_horse(s=0): m = MB(s); m.tube([(.10 * math.cos(t), .10 * math.sin(t), t / 40 + .02) for t in np.linspace(0, 12 * 1.7, 70)], .012, "matte", (.1, .1, .1), 6); P = [(-.42, .55), (-.36, .92), (-.22, 1.00), (-.10, .88), (-.02, .74), (.22, .72), (.42, .86), (.46, .70), (.36, .50), (-.30, .48)]; [m.poly([(sx * .022, y, z) for y, z in P], "smooth", (.12, .28, .16), out=(sx, 0, 0)) for sx in (-1, 1)]; Q = P + P[:1]; m.quads([[(-.022, *a), (.022, *a), (.022, *b), (-.022, *b)] for a, b in zip(Q, Q[1:])], "smooth", (.10, .22, .13)); m.bx(-.14, .14, -.02, .24, .72, .75, "smooth", (.5, .4, .1), .008); m.tube([(-.18, -.12, .88), (.18, -.12, .88)], .012, "matte", (.1, .1, .1), 7); m.tube([(-.18, 0, .52), (.18, 0, .52)], .012, "matte", (.1, .1, .1), 7); return m
def climber(s=0):
    """low wooden tower with roof, ramp and ladder"""
    m = MB(s); w = (.66, .55, .40); [m.bx(x - .05, x + .05, y - .05, y + .05, -.3, 2.75, "rawwood", w, .008) for x in (-.7, .7) for y in (-.7, .7)]; [m.bx(-.75, .75, y, y + .125, 1.20, 1.235, "rawwood", tone(w, m.rng.uniform(.88, 1.08)), .005) for y in np.arange(-.75, .7, .136)]
    for (a, b) in (((-.7, .7), (.7, .7)), ((-.7, -.7), (-.7, .7))): rail(m, (*a, 1.24), (*b, 1.24), w, .8, "sq", .12, mat="rawwood")
    [m.quads([[(-1.0, sg * 1.0, 2.62), (1.0, sg * 1.0, 2.62), (1.0, 0, 3.25), (-1.0, 0, 3.25)]], "smooth", (.42, .12, .08), out=(0, sg, 1)) for sg in (-1, 1)]; [m.quads([[(-1.0, sg * 1.0, 2.60), (1.0, sg * 1.0, 2.60), (1.0, 0, 3.23), (-1.0, 0, 3.23)]], "rawwood", w, out=(0, -sg, -1)) for sg in (-1, 1)]; [m.beam((-1.45 * k - .7 * (1 - k) - .0, -.35, 1.2 * (1 - k)), (-1.45 * k - .7 * (1 - k), .35, 1.2 * (1 - k)), .09, .035, "rawwood", w) for k in np.linspace(.08, .95, 7)]; [m.beam((-.7, y, 1.2), (-1.5, y, -.05), .04, .09, "rawwood", w) for y in (-.36, .36)]; return m
def scaffold(L=10.2, H=5.6, D=.95, s=0):
    """steel tube scaffold along a wall (local x), boards, guard rails, ladder, sheet at one end"""
    m = MB(s); g = (.62, .62, .60); n = round(L / 2.05); X = np.linspace(-L / 2, L / 2, n + 1); lv = [z for z in (2.0, 4.0) if z < H] ; r = m.rng; t = lambda *p: m.tube(list(p), .0242, "galv", g, 9)
    for x in X:
        for y in (-D, -.12): t((x, y, .05), (x, y, H + (0 if y > -.5 else .9))); m.bx(x - .075, x + .075, y - .075, y + .075, .03, .045, "galv", g, .002); m.bx(x - .20, x + .20, y - .11, y + .11, 0, .035, "rawwood", (.55, .45, .33), .003); [m.cyl(x, y + sg * .03, z - .03, z + .03, .034, "galv", (.45, .44, .42), 8) for z in lv for sg in (0,)]
        [t((x, -D - .12, z - .05), (x, .04, z - .05)) for z in lv + [.25]]
    for z in lv: t((X[0] - .15, -D, z - .10), (X[-1] + .15, -D, z - .10)); t((X[0] - .15, -.12, z - .10), (X[-1] + .15, -.12, z - .10)); [t((X[0] - .15, -D - .03, z + q), (X[-1] + .15, -D - .03, z + q)) for q in (.5, 1.0)]; [m.bx(X[0] - .2 + r.uniform(-.1, .1) , X[-1] + .2 + r.uniform(-.1, .1), y, y + .222, z, z + .038, "rawwood", tone((.66, .55, .40), r.uniform(.82, 1.08)), .004) for y in np.arange(-D + .02, -.16, .23)]; m.bx(X[0], X[-1], -D - .01, -D + .028, z + .04, z + .19, "rawwood", (.62, .52, .38), .004)
    t((X[0], -D - .05, .1), (X[1], -D - .05, 2.0)); t((X[1], -D - .05, 2.0), (X[2], -D - .05, 4.0)); x = X[-2] + .4; [m.beam((x + a, -D + .15 + .0, .0), (x + a, -.28, 2.95), .025, .06, "galv", (.7, .7, .7)) for a in (0, .38)]; [m.tube([(x, -D + .15 + (D - .43) * k, 2.95 * k), (x + .38, -D + .15 + (D - .43) * k, 2.95 * k)], .014, "galv", (.7, .7, .7), 6) for k in np.arange(.08, 1, .092)]
    xs0, xs1 = X[0] - .05, X[2]; m.grid(lambda u, v: np.stack([xs0 + u * (xs1 - xs0), -D - .06 - .05 * np.sin(u * 19 + v * 2) * (.4 + np.sin(v * math.pi)) - .03 * np.sin(u * 47), 2.1 + v * (H - 1.4)], -1), 40, 16, "cloth", (.36, .42, .36)); return m
def skip(s=0):
    """builder's skip full of old boards and plaster"""
    m = MB(s); c = (.50, .33, .05); a, b, H = 1.75, .85, 1.15; P0 = [(-a + .45, -b, .12), (a - .45, -b, .12), (a - .45, b, .12), (-a + .45, b, .12)]; P1 = [(-a, -b, H), (a, -b, H), (a, b, H), (-a, b, H)]; _loft(m, [P0, P1], "matte", c, (1, 0)); Q0 = [(x * .985, y * .97, z + .03) for x, y, z in P0]; Q1 = [(x * .985, y * .97, z) for x, y, z in P1]; [m.quads([[Q0[i], Q0[(i + 1) % 4], Q1[(i + 1) % 4], Q1[i]]], "matte", tone(c, .7), out=(-Q1[i][0] - Q1[(i + 1) % 4][0], -Q1[i][1] - Q1[(i + 1) % 4][1], 0)) for i in range(4)]; [m.beam(P1[i], P1[(i + 1) % 4], .07, .07, "matte", c, ext=.03) for i in range(4)]; [m.beam((x, sg * (b + .03), .15), (x, sg * (b + .03), H - .03), .08, .06, "matte", tone(c, .9)) for x in (-.7, 0, .7) for sg in (-1, 1)]; [m.cyl(x, sg * b, .62, .62 + .16, .05, "iron", (.040, .038, .036), 10, axis="y") for x in (-1.0, 1.0) for sg in (1,)]
    r = m.rng; m.grid(lambda u, v: np.stack([(u - .5) * 2 * a * .95, (v - .5) * 2 * b * .95, .78 + .22 * fbm(np.stack([u * 5, v * 3, u * 0], -1).reshape(-1, 3), 3).reshape(np.shape(u)) + .12 * np.sin(u * math.pi) * np.sin(v * math.pi)], -1), 20, 12, "concrete", (.8, .76, .68))
    for i in range(34): L = r.uniform(.5, 1.9); M = trans(r.uniform(-.9, .9), r.uniform(-.5, .5), r.uniform(.98, 1.25)) @ rotz(r.uniform(-.9, .9)) @ roty(r.uniform(-.28, .28)); q = MB(i); q.bx(-L / 2, L / 2, -.05, .05, -.012, .012, r.choice(("rawwood", "smooth")), tone(r.choice([(.55, .48, .38), (.62, .60, .52), (.35, .40, .34)]), r.uniform(.8, 1.1)), .002); m.merge(q, M)
    return m
def timber(s=0):
    m = MB(s); r = m.rng; [m.bx(-1.5 + r.uniform(-.06, .06), 1.5 + r.uniform(-.06, .06), y, y + .09, z, z + .042, "rawwood", tone((.86, .68, .45), r.uniform(.85, 1.08)), .003) for z in np.arange(.09, .40, .045) for y in np.arange(-.40, .32, .095)]; [m.bx(x - .045, x + .045, -.42, .40, 0, .09, "rawwood", (.6, .5, .38), .004) for x in (-1.0, 0, 1.0)]; return m
def barrow(s=0):
    m = MB(s); c = (.10, .22, .15); A_ = [(-.22, -.30, .30), (.22, -.30, .30), (.26, .28, .30), (-.26, .28, .30)]; B_ = [(-.32, -.52, .60), (.32, -.52, .60), (.34, .42, .60), (-.34, .42, .60)]; _loft(m, [A_, B_], "matte", c, (1, 0)); m.quads([[tuple(np.array(p) * [.97, .97, 1]) for p in q] for q in ([A_[i], A_[(i + 1) % 4], B_[(i + 1) % 4], B_[i]] for i in range(4))], "matte", tone(c, .8), out=[(0, 1, 0), (-1, 0, 0), (0, -1, 0), (1, 0, 0)]); [m.tube([(x * .4, -.72, .19), (x, -.25, .28), (x, .35, .28), (x * 1.05, .95, .52)], .016, "galv", n=8) for x in (-.24, .24)]; [m.tube([(x, .30, .28), (x, .36, .0), (x, .10, .0), (x, .05, .28)], .014, "galv", n=7) for x in (-.24, .24)]; m.lathe([(0, 0), (.12, 0), (.19, .01), (.195, .045), (.19, .08), (.12, .09), (0, .09)], "rubber", (.05, .05, .05), 22, -.045, -.72, .195, axis="x"); m.quads([[(-.25, -.36, .44), (.25, -.36, .44), (.28, .33, .44), (-.28, .33, .44)]], "soil", (.6, .55, .5), out=(0, 0, 1)); return m
def boxes(s=0):
    m = MB(s); m.merge(_b(.16, .11, .09, "paper", (.58, .44, .28)), trans(0, 0, .09) @ rotz(.2)); m.merge(_b(.10, .075, .05, "paper", (.62, .50, .34)), trans(.03, .01, .23) @ rotz(-.3)); return m
def planterbox(s=0): m = MB(s); w = (.60, .50, .38); [m.bx(-.9, .9, y, y + .03, z, z + .135, "rawwood", tone(w, m.rng.uniform(.85, 1.1)), .004) for z in (-.02, .125, .27) for y in (-.45, .42)]; [m.bx(x, x + .03, -.42, .42, z, z + .135, "rawwood", tone(w, m.rng.uniform(.85, 1.1)), .004) for z in (-.02, .125, .27) for x in (-.9, .87)]; m.grid(lambda u, v: np.stack([(u - .5) * 1.74, (v - .5) * .84, .35 + .05 * fbm(np.stack([u * 9, v * 5, u * 0], -1).reshape(-1, 3), 2).reshape(np.shape(u))], -1), 18, 9, "soil"); return m
if __name__ == "__main__":
    for n, f in list(globals().items()):
        if callable(f) and getattr(f, "__module__", "") == "__main__" and n not in ("_loft", "rr", "_b", "_cyl", "ball", "cushion", "crate", "flag", "porch_flag"): m = f(); print(n, m.tris())
    print(crate((.1, .2, .4)).tris(), flag([WHITE, DK]).tris(), porch_flag([WHITE, DK]).tris(), ball().tris(), cushion(DK).tris())
