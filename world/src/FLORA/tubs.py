"""tubs.py    finished plantings for stone tubs and half barrels, ONE mesh each, without the tub. z = 0 is the soil.
F_tub_a red zonal geraniums + ivy (stone) | F_tub_b hydrangeas + ivy (barrel) | F_tub_c tulips over pansies (stone) | F_tub_d box ball, white petunias, ivy (barrel)
Every blossom sits on its stalk, every stalk in a plant, every plant in the soil; keepout() lifts or pushes what would go through the wall of the tub (profile below = TOWN's planter()).
python tubs.py          pack quicktub (+ Q_tub0/1: the two tubs, only for looks)"""
import numpy as np, math, fl, gen, species as S
from gen import nrm, cr, UPV, grow, tubes, blades, children, leaves, leafcol, at, perp, ball, petals, twigleaves, MB
from species import V_, colr, rdir, florets, BROWN
R = np.random.default_rng
# (radius, height above the soil) of the outside, from the rim down; first the inner edge of the rim
STONE = dict(soil=.51, inn=.40, out=[(.47, .05), (.47, 0.), (.44, -.01), (.42, -.09), (.36, -.29), (.22, -.41), (.22, -.44), (.27, -.46), (.26, -.51)])
BARREL = dict(soil=.46, inn=.335, out=[(.375, .06), (.385, .0), (.398, -.03), (.414, -.12), (.420, -.18), (.410, -.24), (.400, -.26), (.375, -.38), (.342, -.46)])
def router(t, z): P = np.array(t["out"])[::-1]; return np.interp(z, P[:, 1], P[:, 0])
def wallpush(t, v, gap):
    """how each point must move to leave the wall of the tub: up, outwards or inwards, whichever is shortest"""
    top = t["out"][0][1]; rr = np.hypot(v[:, 0], v[:, 1]); ro = router(t, v[:, 2]) + gap; ri = t["inn"] - gap; D = np.zeros_like(v); bad = (v[:, 2] < top + gap) & (rr < ro) & (rr > ri); up = top + gap - v[:, 2]; o = ro - rr; i = np.where(v[:, 2] > .004, rr - ri, 9.); m = np.minimum(np.minimum(up, o), i); A_ = bad & (up <= m); B = bad & ~A_ & (o <= m); C = bad & ~A_ & ~B; h = v[:, :2] / np.maximum(rr, 1e-6)[:, None]
    D[A_, 2] = up[A_]; D[B, :2] = h[B] * o[B, None]; D[C, :2] = -h[C] * i[C, None]; return D
def keepout(mb, t, gap=.004):
    """nothing inside the wall of the tub: every point leaves it the shortest way, once. a face that then still cuts the wall (it lies across the edge of the rim) goes, and with it the whole leaf when that was more than a sixth of it. never push repeatedly: that pulled leaves out into spikes"""
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    W_ = np.array([[.5, .5, 0], [0, .5, .5], [.5, 0, .5], [1/3, 1/3, 1/3]]); base = 0; gone = 0; whole = 0; far = 0.
    for k in range(len(mb.V)):
        v0 = mb.V[k]; T = mb.T[k] - base; base += len(v0); v = v0 + wallpush(t, v0, gap); low = (np.hypot(v[:, 0], v[:, 1]) < t["inn"]) & (v[:, 2] < -.03); v[low, 2] = -.03; E = lambda q: np.linalg.norm(q[T] - q[T[:, [1, 2, 0]]], axis=2).max(1)
        h = (np.linalg.norm(wallpush(t, np.einsum("wk,tkc->twc", W_, v[T]).reshape(-1, 3), 0.), axis=1).reshape(len(T), 4) > .0015).any(1) | (E(v) > E(v0) + .012); mb.V[k] = v
        if h.any():
            n, lab = connected_components(coo_matrix((np.ones(2 * len(T)), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(len(v), len(v))), directed=False); c = lab[T[:, 0]]; out_ = np.bincount(c, h, n) > np.bincount(c, minlength=n) / 6; whole += out_.sum(); h |= out_[c]; mb.T[k] = mb.T[k][~h]; mb.M[k] = mb.M[k][~h]; mb.S[k] = mb.S[k][~h]; gone += h.sum()
        if (~h).any(): far = max(far, float((E(v) - E(v0))[~h].max()))
    print("tub: faces in the wall taken out", int(gone), "whole pieces", int(whole), "longest pull left %.1f mm" % (far * 1000))
HUB = np.array([(100, 115), (300, 125), (500, 118), (99, 315), (300, 315), (497, 318), (98, 510), (301, 520)]) / 600.      # where the veins of the nine photographed leaves meet
def roundleaves(mb, r, p, d, n, size, C, zone=.55, flex=0., ph=0.):
    """leaf of a zonal geranium: nearly a circle with a notch at the stalk, seven soft lobes with small round teeth, pleated along the veins, a dark horseshoe in the middle. p = where the stalk meets the leaf, d = towards the tip"""
    N = len(p); d = nrm(d - n * (d * n).sum(1)[:, None]); s = cr(d, n); K, J = 8, 57; th = np.linspace(-math.pi + .16, math.pi - .16, J); f = np.linspace(0, 1, K) ** .9
    lob = np.abs(np.cos(th * 3.5)); teeth = np.abs(np.sin(th * 14)); size = np.broadcast_to(size, (N,)); v = r.integers(0, len(HUB), N); a = r.uniform(0, .5, N)
    rim = (1 - .085 * (1 - lob) ** 1.5)[None] * (1 + .035 * (teeth - .5))[None] * (1 - .16 * np.clip((np.abs(th) - 2.2) / .8, 0, 1) ** 2)[None] * (1 + r.normal(0, .035, (N, 1)) + .05 * np.sin(th[None] * 2 + r.uniform(0, 6.3, (N, 1))))
    q = f[None, :, None] * rim[:, None]; x, y = q * np.sin(th)[None, None], q * np.cos(th)[None, None]; k1, k2, k3 = r.uniform(.05, .32, (N, 1, 1)), r.uniform(-.30, .25, (N, 1, 1)), r.uniform(0, 6.3, (N, 1, 1))
    z = k1 * q ** 2 - .32 * k1 * q ** 4 + k2 * y * np.abs(y) * .5 + .055 * q * (lob[None, None] - .5) + .07 * q ** 3 * np.sin(3 * th[None, None] + k3) + .012 * q ** 2 * np.sin(th[None, None] * 28)
    X = p[:, None, None] + size[:, None, None, None] * (x[..., None] * s[:, None, None] + y[..., None] * d[:, None, None] + z[..., None] * n[:, None, None])
    ca, sa = np.cos(a)[:, None, None], np.sin(a)[:, None, None]; sc = .122; U = np.stack([HUB[v, 0][:, None, None] + sc * (x * ca - y * sa), 1 - HUB[v, 1][:, None, None] + sc * (x * sa + y * ca)], -1)
    ring = np.exp(-((q - .56 - .05 * lob[None, None]) / .115) ** 2) * np.clip((2.75 - np.abs(th)) / .5, 0, 1)[None, None] * np.broadcast_to(zone, (N,))[:, None, None]; c = C[:, None, None] * (1 - ring[..., None] * [.45, .62, .35]) * (1 + .16 * np.clip(q - .75, 0, 1) * 4)[..., None]
    i = (np.arange(K - 1)[:, None] * J + np.arange(J - 1)[None]).ravel(); T = np.concatenate([np.stack([i, i + 1, i + J + 1], 1), np.stack([i, i + J + 1, i + J], 1)])[:, ::-1]; T = (T[None] + (np.arange(N) * K * J)[:, None, None]).reshape(-1, 3); g = lambda w: np.repeat(np.broadcast_to(w, (N,)), K * J); mb.add(X.reshape(-1, 3), T, c.reshape(-1, 3), "gera", U.reshape(-1, 2), True, g(flex), g(ph))
def geranium(mb, r, c, lean, H=.20, heads=4, col=(.50, .017, .016), size=.034):
    """one zonal geranium: jointed fleshy stems, leaves on long stalks that turn to the light, round heads of 25 to 45 blossoms high above them"""
    n = 5; az = np.arange(n) * 2.399 + r.uniform(0, 6.3); d = nrm(np.stack([np.cos(az), np.sin(az), 0 * az], 1) * r.uniform(.25, .75, (n, 1)) + lean + UPV); L = H * r.uniform(.62, 1.05, n); P = grow(r, c + d * [.02, .02, 0] + V_(0, 0, -.02), d, L, 9, -.04, .05); tubes(mb, P, np.linspace(.0052, .0034, 9)[None] * (1 + .12 * (np.arange(9) % 2))[None], 7, colr(r, n, V_(.17, .20, .085), .1), "stem")
    m = 9; i = np.repeat(np.arange(n), m); u = np.tile(np.linspace(.22, .99, m), n); q, t = at(P, i, np.minimum(u, .999)); a, b = perp(t); w = (np.tile(np.arange(m), n) * 2.6 + az[i] + r.normal(0, .3, len(i)))[:, None]; rad = a * np.cos(w) + b * np.sin(w); lp = np.interp(u, [.2, .8, 1.], [.085, .060, .022]) * r.uniform(.75, 1.25, len(i)); sz = np.interp(u, [.2, .75, 1.], [1.08, .95, .42]) * size * r.uniform(.8, 1.2, len(i))
    e1 = q + nrm(rad * .8 + t * .5 + lean * .2) * (lp * .55)[:, None]; e2 = e1 + nrm(rad * .75 + UPV * .75) * (lp * .5)[:, None]; e2[:, 2] = np.maximum(e2[:, 2], .018); tubes(mb, np.stack([q, e1, e2], 1), np.array([[.0014, .0011, .0011]]), 5, colr(r, len(i), V_(.17, .22, .08), .1), "stem"); nn = nrm(UPV * 1.0 + rad * .55 + r.normal(0, .22, rad.shape))
    light = np.clip(.45 + e2[:, 2] / H * .55, 0, 1); C = leafcol(r, len(i), "gera", (.062, .118, .028), lum=.13, hue=.05, light=light, yellow=.012, brown=.0); roundleaves(mb, r, e2, rad + UPV * -.1 + r.normal(0, .25, rad.shape), nn, sz, C, r.uniform(.25, .85, len(i)))
    k = heads; i = r.permutation(n)[:k] if k <= n else r.integers(0, n, k); p0, t0 = at(P, i, r.uniform(.72, .95, k)); d = nrm(UPV * 1.25 + lean * .5 + nrm(p0 - c) * .35 + r.normal(0, .16, (k, 3))); L = r.uniform(.105, .175, k); Q = grow(r, p0, d, L, 9, .05, .025); tubes(mb, Q, np.linspace(.0019, .0016, 9)[None], 6, colr(r, k, V_(.17, .19, .075), .1), "stem"); hue = V_(*col) * np.exp(r.normal(0, .05))
    for j in range(k):
        age = r.random(); m = int(r.integers(26, 44) * (.55 if age < .18 else 1)); g = nrm(r.normal(size=(m * 3, 3))); ax = nrm(Q[j, -1] - Q[j, -2]); g = g[(g @ ax) > -.45]; keep = []      # spread evenly over the ball
        for q_ in g:
            if all(q_ @ x < .885 for x in keep): keep.append(q_)
            if len(keep) == m: break
        u = nrm(np.array(keep) + ax * .15); m = len(u); rr = np.where(r.random(m) < .3, r.uniform(.021, .027, m), r.uniform(.028, .037, m)) * (.7 if age < .18 else 1.); e = Q[j, -1] + u * rr[:, None]; tubes(mb, np.stack([np.repeat(Q[j, -1][None], m, 0), Q[j, -1] + nrm(u + ax * .5) * (rr * .5)[:, None], e], 1), np.array([[.0007, .0006, .0009]]), 4, colr(r, m, V_(.20, .10, .045), .1), "stem")
        bud = (r.random(m) < (.75 if age < .18 else .12)) | ((u @ ax) < -.25); gone = ~bud & (r.random(m) < (.35 if age > .85 else .03)); op = ~bud & ~gone; ball(mb, r, e[bud], r.uniform(.0024, .0036, bud.sum()), np.where(r.random((bud.sum(), 1)) < .5, V_(.12, .16, .05), hue * .8), "petal", seg=6, ring=4, sq=(1, 1, 1.7), axis=u[bud])
        zygo(mb, r, e[op], nrm(u[op] + r.normal(0, .30, (op.sum(), 3))), ax, r.uniform(.0145, .0185, op.sum()), hue * np.exp(r.normal(0, .17, (op.sum(), 1))) * (1 + r.normal(0, .10, (op.sum(), 1)) * [0, 1, 1.6]).clip(.5, 2))
def zygo(mb, r, p, n, up, L, col):
    """geranium blossom: five broad petals that overlap, two of them up, three down, paler foot with dark lines, short stamens"""
    N = len(p); b = up - n * (n @ up)[:, None] + r.normal(0, .25, (N, 3)); b = nrm(b - n * (b * n).sum(1)[:, None]); a = cr(b, n); base = np.array([.62, -.62, 1.95, -1.95, math.pi]); K, J = 5, 5; v = np.linspace(0, 1, K); w = np.sin(np.clip(v * .80 + .12, 0, 1) * math.pi) ** .55 * np.interp(v, [0, .25, 1], [.45, .8, 1.]); uu = np.linspace(-1, 1, J)
    for q in range(5):
        th = base[q] + r.normal(0, .09, N); rd = a * np.sin(th)[:, None] + b * np.cos(th)[:, None]; sd = cr(n, rd); l = L * (.90 if q < 2 else 1.05) * r.uniform(.93, 1.07, N); wd = l * (.80 if q < 2 else .95); cup = r.normal(.30, .10, N); bend = r.uniform(.2, .7, N); vv = v[None, :, None]; ang = cup[:, None, None] - bend[:, None, None] * vv ** 1.6; xx = uu[None, None] * w[None, :, None] * .5; y = vv * (1 - .10 * np.abs(uu)[None, None] ** 2.5 * vv)
        X = p[:, None, None] + rd[:, None, None] * ((np.cos(ang) * y + .03) * l[:, None, None])[..., None] + n[:, None, None] * ((np.sin(ang) * y - .22 * xx ** 2 + .05 * vv ** 2 * np.sin(uu * 5 + q + th[:, None, None]) + .012 * (q % 3)) * l[:, None, None])[..., None] + sd[:, None, None] * (xx * wd[:, None, None])[..., None]
        fade = np.clip(1 - vv / .22, 0, 1)[..., None]; vein = (.86 + .14 * (np.arange(J) % 2))[None, None, :, None]; c = np.broadcast_to(col, (N, 3))[:, None, None] * vein * (1 + .15 * vv[..., None]) * (1 - .25 * fade) + fade * V_(.10, .03, .03) * 1.; c = np.broadcast_to(c, (N, K, J, 3)); i = (np.arange(K - 1)[:, None] * J + np.arange(J - 1)[None]).ravel(); T = np.concatenate([np.stack([i, i + 1, i + J + 1], 1), np.stack([i, i + J + 1, i + J], 1)]); T = (T[None] + (np.arange(N) * K * J)[:, None, None]).reshape(-1, 3); mb.add(X.reshape(-1, 3), T, c.reshape(-1, 3), "petal")
    j = np.repeat(np.arange(N), 5); g = nrm(n[j] + r.normal(0, .25, (len(j), 3))); tubes(mb, np.stack([p[j], p[j] + g * (L[j] * .32)[:, None]], 1), np.full((1, 2), .00035), 3, np.broadcast_to(np.asarray(col)[j] if np.ndim(col) == 2 else col, (len(j), 3)) * 1.1, "petal"); ball(mb, r, p[j] + g * (L[j] * .32)[:, None], np.full(len(j), .0007), V_(.50, .22, .06), "petal", seg=4, ring=2)
FACE = dict(yellow=((.74, .47, .012), (.74, .47, .012), (.075, .008, .012)), blue=((.075, .055, .36), (.10, .085, .44), (.018, .006, .045)), white=((.74, .73, .69), (.74, .73, .69), (.12, .030, .22)), wine=((.16, .010, .025), (.22, .016, .030), (.020, .003, .008)), apricot=((.66, .27, .06), (.70, .36, .10), (.12, .02, .015)))
def pansies(mb, r, p, face, size, kinds, tall=.10):
    """p = feet, face = direction the flowers look to. five overlapping petals with a painted face: two plain ones behind, three with a dark blotch that runs out in lines, yellow eye"""
    N = len(p); lean = nrm(np.asarray(face) * .5 + UPV + r.normal(0, .22, (N, 3))); H = tall * r.uniform(.65, 1.2, N); P = grow(r, p, lean, H, 8, .0, .05); f = nrm(np.asarray(face) * 1. + UPV * r.uniform(.25, .9, (N, 1)) + r.normal(0, .28, (N, 3))); e = P[:, -1] + nrm(UPV * .6 + f) * .010; tubes(mb, np.concatenate([P, (P[:, -1] + UPV * .007)[:, None], e[:, None]], 1), np.r_[np.linspace(.0013, .0010, 8), .0010, .0012][None], 5, colr(r, N, V_(.15, .22, .07), .1), "stem")
    up = nrm(UPV - f * f[:, 2:3]); a = cr(up, f); kk = r.integers(0, len(kinds), N); C0, C1, CB = [np.array([FACE[kinds[k]][j] for k in kk]) for j in range(3)]; t_ = np.exp(r.normal(0, .10, (N, 1))); C0, C1 = C0 * t_, C1 * t_; K, J = 11, 11; v = np.linspace(0, 1, K); uu = np.linspace(-1, 1, J); i = (np.arange(K - 1)[:, None] * J + np.arange(J - 1)[None]).ravel(); T0 = np.concatenate([np.stack([i, i + 1, i + J + 1], 1), np.stack([i, i + J + 1, i + J], 1)])
    size = np.broadcast_to(size, (N,)) * r.uniform(.82, 1.15, N)
    for q, (th, ln, half, off, blot) in enumerate(((.50, .92, 1.02, -.10, 0), (-.50, .92, 1.02, -.07, 0), (1.72, .86, .92, .02, 1), (-1.72, .86, .92, .04, 1), (math.pi, .95, 1.18, .07, 1.15))):      # behind to front
        t = th + r.normal(0, .06, N); ph = r.uniform(0, 6.3, (N, 1, 1)); vv, u2 = v[None, :, None], uu[None, None]; fan = t[:, None, None] + u2 * half * np.interp(v, [0, .3, 1], [.55, .92, .88])[None, :, None] * .62; ruf = .035 * np.sin(u2 * 9 + ph) + .02 * np.sin(u2 * 17 + 2 * ph); edge = 1 - .16 * np.abs(u2) ** 3 - (.10 * np.exp(-(u2 / .16) ** 2) if q == 4 else 0.); rr = vv * (edge + ruf * .6) * ln
        lift = off * .16 + vv ** 2 * (.10 + ruf * 1.7) - .13 * vv ** 4 + .02 * np.sin(u2 * 3 + ph) * vv; X = e[:, None, None] + size[:, None, None, None] * ((a[:, None, None] * np.sin(fan)[..., None] + up[:, None, None] * np.cos(fan)[..., None]) * rr[..., None] + f[:, None, None] * np.broadcast_to(lift, rr.shape)[..., None])
        base = C0 if q < 2 else C1; edge_ = np.clip((vv - .70) / .3, 0, 1)[..., None]; c = base[:, None, None] * (1 + .16 * edge_) * (1 - .10 * np.abs(np.sin(u2 * 14 + ph))[..., None] * (1 - edge_))
        if blot: reach = (.50 + .17 * np.abs(np.sin(u2 * 11 + ph)) - .20 * np.abs(u2) ** 2) * blot * np.where(r.random((N, 1, 1)) < .82, 1, .45); b = 1 / (1 + np.exp((vv - reach) / .035)); c = c * (1 - b[..., None]) + CB[:, None, None] * b[..., None]; y = np.clip(1 - vv / (.20 if q == 4 else .12), 0, 1)[..., None] ** .5; c = c * (1 - y) + V_(.72, .42, .015) * y
        c = np.broadcast_to(c, (N, K, J, 3)); mb.add(X.reshape(-1, 3), (T0[None] + (np.arange(N) * K * J)[:, None, None]).reshape(-1, 3), c.reshape(-1, 3), "petal")
    b = e - f * .003; j = np.repeat(np.arange(N), 5); th = np.tile(np.arange(5) * 1.2566, N); az = a[j] * np.cos(th)[:, None] + up[j] * np.sin(th)[:, None]; petals(mb, r, b[j], -f[j], az, .010, .005, V_(.08, .14, .035), V_(.09, .16, .045), cup=-.3, curl=.2, rows=2)
def smallleaves(mb, r, p, d, size, target=(.052, .108, .024)):
    """scalloped, blunt leaves of pansies and petunias with a rib"""
    N = len(p); size = np.broadcast_to(size, (N,)); n = nrm(UPV * .8 + d * .2 + r.normal(0, .3, (N, 3))); d = nrm(d - n * (d * n).sum(1)[:, None]); s = cr(d, n); K, J = 9, 5; v = np.linspace(0, 1, K); w = np.sin(np.clip(v * .86 + .09, 0, 1) * math.pi) ** .8 * (.27 + .02 * (np.arange(K) % 2)); w[-1] = .03; u = np.linspace(-1, 1, J); cu = r.uniform(.1, .8, (N, 1, 1)); x = u[None, None] * w[None, :, None]; y = np.sin(cu * v[None, :, None]) / cu; z = -(1 - np.cos(cu * v[None, :, None])) / cu + .35 * np.abs(x) - .03 * np.exp(-(u[None, None] / .3) ** 2) + .02 * np.sin(v[None, :, None] * 9 + cu * 20) * np.abs(u[None, None])
    X = p[:, None, None] + size[:, None, None, None] * (s[:, None, None] * np.broadcast_to(x, (N, K, J))[..., None] + d[:, None, None] * np.broadcast_to(y, (N, K, J))[..., None] + n[:, None, None] * np.broadcast_to(z, (N, K, J))[..., None]); c = colr(r, N, V_(*target), .16, .05); c = c[:, None, None] * (1 + .35 * np.exp(-(u / .22) ** 2))[None, None, :, None] * (1 - .12 * (np.arange(K) % 2))[None, :, None, None]
    i = (np.arange(K - 1)[:, None] * J + np.arange(J - 1)[None]).ravel(); T = np.concatenate([np.stack([i, i + 1, i + J + 1], 1), np.stack([i, i + J + 1, i + J], 1)])[:, ::-1]; mb.add(X.reshape(-1, 3), (T[None] + (np.arange(N) * K * J)[:, None, None]).reshape(-1, 3), np.broadcast_to(c, (N, K, J, 3)).reshape(-1, 3), "blade")
def mound(r, n, R0, dz=.0):
    """n points spread evenly in a circle, golden angle"""
    k = np.arange(n) + .5; q = np.sqrt(k / n) * R0; a = k * 2.39996 + r.uniform(0, 6.3); return np.stack([q * np.cos(a), q * np.sin(a), np.full(n, dz)], 1)
def pansybed(mb, r, t, n, kinds, hole=0., tall=.10):
    p = mound(r, n, t["inn"] - .035); p = p[np.hypot(p[:, 0], p[:, 1]) > hole]; p[:, :2] += r.normal(0, .012, (len(p), 2)); m = 15; i = np.repeat(np.arange(len(p)), m); az = r.uniform(0, 6.3, len(i)); d = np.stack([np.cos(az), np.sin(az), r.uniform(.3, 1.5, len(i))], 1); d = nrm(d); L = r.uniform(.03, .085, len(i)) * tall / .10; q = p[i] + d * L[:, None]; tubes(mb, np.stack([p[i] - UPV * .01, p[i] + nrm(d + UPV * .6) * (L * .5)[:, None], q], 1), np.array([[.0014, .0010, .0008]]), 4, V_(.12, .19, .055), "stem"); smallleaves(mb, r, q, nrm(d * [1, 1, .4]), r.uniform(.028, .046, len(i)))
    j = np.repeat(np.arange(len(p)), 3); j = j[r.random(len(j)) < .80]; sun = np.array([-.35, -.55, .0]); out = p[j] * [1, 1, 0]; pansies(mb, r, p[j] + r.normal(0, .016, (len(j), 3)) * [1, 1, 0], nrm(sun + out * 2.2), .029, kinds, tall)
def ivy(mb, r, t, n, a0=0., a1=6.283, hang=(.10, .36)):
    """shoots that start in the soil, cross the rim and hang down outside, leaves turned outwards"""
    top = t["out"][0][1]; az = a0 + (np.arange(n) + r.uniform(.2, .8, n)) / n * (a1 - a0); hg = r.uniform(*hang, n)
    for a, h in zip(az, hg):
        s = np.linspace(0, 1, 26); zz = top + .012 - h * s; wa = a + np.cumsum(r.normal(0, .020, 26)) + r.normal(0, .25) * s ** 1.3 * h * 2; inn = [(t["inn"] - .055, -.015), (t["inn"] - .035, top * .7), (t["inn"] - .012, top + .008), ((t["inn"] + t["out"][0][0]) / 2, top + .014)]; rr = router(t, np.minimum(zz, top)) + .010 + .010 * np.abs(np.sin(s * 9 + a)) + .05 * s ** 2 * h; q = [(x * math.cos(wa[0]), x * math.sin(wa[0]), z) for x, z in inn] + [(x * math.cos(w), x * math.sin(w), z) for x, w, z in zip(rr, wa, zz)]; P = np.array(q)[None]; L = np.array([np.linalg.norm(np.diff(P[0], axis=0), axis=1).sum()]); tubes(mb, P, np.linspace(.0021, .0009, P.shape[1])[None], 5, colr(r, 1, V_(.14, .12, .06), .15), "stem", 0., a)
        m = int(L[0] / .021); u = np.linspace(.03, .995, m); c, tt = at(P, np.zeros(m, int), np.minimum(u, .999)); out = nrm(c * [1, 1, 0]); sd = cr(out, UPV) * np.where(np.arange(m) % 2, 1, -1)[:, None]; over = (c[:, 2] > top - .01)[:, None]; pet = r.uniform(.010, .026, m)[:, None]; d = nrm(np.where(over, tt * .4 + sd * .9 + UPV * .15, sd * .7 - UPV * .75 + r.normal(0, .15, (m, 3)))); e = c + nrm(np.where(over, UPV * .9 + sd * .4, out * .85 + sd * .55 + UPV * .15)) * pet; nn = nrm(np.where(over, UPV * 1. + out * .5, out * 1. + UPV * .50) + r.normal(0, .20, (m, 3))); tubes(mb, np.stack([c, e], 1), np.full((1, 2), .0007), 4, colr(r, m, V_(.20, .13, .06), .15), "stem")
        sz = np.interp(u, [0, .75, 1], [.044, .036, .014]) * r.uniform(.75, 1.2, m); young = np.clip((u - .8) / .2, 0, 1)[:, None]; C = leafcol(r, m, "ivy", (.036, .070, .024), lum=.16, hue=.05, yellow=.02, brown=.0) * (1 + young * [.9, .75, .3]); leaves(mb, r, "ivy", e, d, nn, sz, C, lod="hi", fold=.10, curl=.25, wav=.05, twist=.15)
def petunias(mb, r, t, n, col, throat, trail=.10):
    """a mound that spills a little over the rim: sticky soft stems with leaves, funnels all over the outside"""
    from small import trumpet
    a = np.arange(n) * 2.39996 + r.uniform(0, 6.3); q = t["inn"] - .05 - .10 * r.random(n); p = np.stack([q * np.cos(a), q * np.sin(a), 0 * a - .01], 1); hd = np.stack([np.cos(a), np.sin(a), 0 * a], 1); d = nrm(hd * r.uniform(-.2, .75, (n, 1)) + UPV + r.normal(0, .15, (n, 3))); L = r.uniform(.12, .24, n); P = grow(r, p, d, L, 10, .30, .05); tubes(mb, P, np.linspace(.0019, .0011, 10)[None], 5, colr(r, n, V_(.13, .20, .06), .1), "stem"); i, u, c, dd, _ = children(r, P, L, 70, .12, 1., .9); smallleaves(mb, r, c, nrm(dd + UPV * .25), r.uniform(.022, .040, len(i)), (.060, .120, .030))
    i, u, c, dd, _ = children(r, P, L, 19, .45, 1., .75); d = nrm(dd * .7 + UPV * .55 + hd[i] * .45); e = c + d * r.uniform(.018, .034, (len(i), 1)); tubes(mb, np.stack([c, (c + e) / 2 + UPV * .003, e], 1), np.array([[.0008, .0007, .0010]]), 4, V_(.13, .20, .06), "stem"); bud = r.random(len(i)) < .10; trumpet(mb, r, e, d, r.uniform(.026, .033, len(i)), colr(r, len(i), V_(*col), .05, .02), V_(*throat), bud=bud, stamens=0); j = np.repeat(np.arange(len(i)), 5); x, y = perp(d); th = np.tile(np.arange(5) * 1.2566, len(i)); az = x[j] * np.cos(th)[:, None] + y[j] * np.sin(th)[:, None]; petals(mb, r, e[j], d[j], az, .012, .0045, V_(.07, .14, .035), V_(.08, .15, .04), cup=1.0, curl=-.5, rows=2)
def out(mb):
    from small import out as o
    return o(mb)
def fullhead(m, V, T, N, U, C, key, gain, trans, s):
    """the scan's hydrangea heads are one open shell of loose florets: two more shells inside, turned and a little darker, and a green stalk from the stem to every fourth floret"""
    import ms; from PIL import Image; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; from scipy.spatial import cKDTree
    im = np.asarray(Image.open(f"{ms.R}/flora/tex/FL_{key}_col.jpg").convert("RGB"), float) / 255; h, w = im.shape[:2]; c = im[np.clip(((1 - U[:, 1] % 1) * h).astype(int), 0, h - 1), np.clip((U[:, 0] % 1 * w).astype(int), 0, w - 1)]; ft = (c[T, 2] > c[T, 1] * 1.05).all(1); r = R(len(V))
    if ft.sum() < 200: return
    X = V[T[ft]].mean(1); q = cKDTree(X).query_pairs(.030 * s, output_type="ndarray"); lab = connected_components(coo_matrix((np.ones(len(q)), (q[:, 0], q[:, 1])), shape=(len(X),) * 2), directed=False)[1]; G = V[np.unique(T[~ft])]
    for k in np.unique(lab):
        f = np.nonzero(ft)[0][lab == k]
        if len(f) < 150: continue
        P = X[lab == k]; A = np.c_[2 * P, np.ones(len(P))]; o = np.linalg.lstsq(A, (P * P).sum(1), rcond=None)[0][:3]; rad = np.median(np.linalg.norm(P - o, axis=1)); ax = nrm(P.mean(0) - o)
        if rad > .16 * s: o = P.mean(0) - ax * .05 * s; rad = np.median(np.linalg.norm(P - o, axis=1))
        i, t = np.unique(T[f], return_inverse=True); t = t.reshape(-1, 3); K = np.array([[0, -ax[2], ax[1]], [ax[2], 0, -ax[0]], [-ax[1], ax[0], 0]])
        for g, sc, dk in ((1.15, .90, .88), (2.6, .79, .72)): Rm = np.eye(3) + math.sin(g) * K + (1 - math.cos(g)) * K @ K; m.add((V[i] - o) @ Rm.T * sc + o, t, C[i, :3] * gain * dk, ("leaf", key), U[i], N[i] @ Rm.T, C[i, 3] * 0 + trans)
        if np.ptp(P, 0)[:2].max() > .27 * s: continue      # several heads grown together: full already, no stalks to be seen
        n = np.hypot(*(G - o)[:, :2].T) < .035 * s; n &= np.abs((G - o)[:, 2]) < rad; b = G[n][G[n][:, 2].argmax()] if n.any() else o - ax * rad * .3; b = b if np.linalg.norm(b - o) < .8 * rad else o - ax * rad * .2
        e = P[r.permutation(len(P))[:min(110, len(P) // 6)]]; b = b[None] + 0 * e; mid = b + (e - b) * .55 + ax * (.12 * rad); mb = MB(); tubes(mb, np.stack([b, mid, e - nrm(e - b) * .002], 1), np.array([[.0011, .0008, .0006]]) * s / .7, 4, V_(.17, .25, .085), "stem"); z = out(mb)
        for V2, T2, N2, U2, C2, S2 in z.p: m.add(V2, T2 - T2.min(), C2[:, :3], ("vc", "stem"), None, N2, C2[:, 3])
def scans(m, key, L, gain, trans=.5, px=46.):
    """scanned plants into mesh m. L = (variant, x, y, turn, size, sink)"""
    import ms
    for v, x, y, a, s, dz in L:
        q = ms.get(key, v, px, 1.); c, d = math.cos(a), math.sin(a); Q = np.array([[c, d, 0], [-d, c, 0], [0, 0, 1.]])
        for V, T, N, U, C, Sx in q.p: m.add(V @ Q * s + [x, y, dz], T - T.min(), C[:, :3] * gain, ("leaf", key), U, nrm(N @ Q), C[:, 3] * 0 + trans)
        if key == "mshyd": [fullhead(m, V @ Q * s + [x, y, dz], T - T.min(), nrm(N @ Q), U, C, key, gain, trans, s) for V, T, N, U, C, Sx in q.p]
    return m
def a(s=701):
    r = R(s); mb = MB(); t = STONE; P = [(0, 0, 0), *[(.125 * math.cos(q), .125 * math.sin(q), 0) for q in np.arange(4) * 1.5708 + .5], *[(.235 * math.cos(q), .235 * math.sin(q), 0) for q in np.arange(6) * 1.0472 + r.uniform(0, 1)], *[(.345 * math.cos(q), .345 * math.sin(q), 0) for q in np.arange(8) * .7854 + r.uniform(0, 1)]]
    for k, (x, y, z) in enumerate(P): g = 0 if k == 0 else 1 if k < 5 else 2 if k < 11 else 3; c = V_(x + r.normal(0, .012), y + r.normal(0, .012), 0); geranium(mb, r, c, nrm(c + 1e-6) * (0, .16, .40, .85)[g], H=(.22, r.uniform(.17, .21), r.uniform(.16, .20), r.uniform(.11, .15))[g], heads=int((4, r.integers(1, 3), r.integers(2, 5), r.integers(1, 3))[g]))
    ivy(mb, r, t, 13); keepout(mb, t); return out(mb)
def b(s=711):
    r = R(s); mb = MB(); t = BARREL; ivy(mb, r, t, 11, hang=(.08, .30)); m = out((keepout(mb, t), mb)[1]); return scans(m, "mshyd", [("E", -.11, .05, .3, .74, -.01), ("F", .12, .07, 2.2, .60, -.01), ("E", .02, -.14, 4.0, .66, -.015), ("G", .05, .0, 1.0, .95, 0.), ("F", -.17, -.15, 5.1, .52, -.02), ("E", .20, -.13, 2.9, .50, -.02), ("F", -.05, .21, .9, .55, -.02)], 1.)
def c(s=721):
    from small import tulip
    r = R(s); mb = MB(); t = STONE; pansybed(mb, r, t, 62, ("yellow", "blue", "white", "blue"), tall=.085);
    for k, p in enumerate(mound(r, 6, .23)):
        q = tulip(s + k, (.62, .035, .022) if k % 3 else (.70, .22, .02), n=5, area=.11); i0 = len(mb.V)
        for V, T, C, M_, U, Sm in zip(q.V, q.T, q.C, q.M, q.U, q.S): T_ = T - T.min(); mb.add(V * [1, 1, .92] + p, T_, C, q.mats[M_[0]], U)
    ivy(mb, r, t, 8, hang=(.06, .22)); keepout(mb, t); return out(mb)
def d(s=731):
    r = R(s); mb = MB(); t = BARREL; petunias(mb, r, t, 60, (.80, .79, .75), (.55, .62, .22)); ivy(mb, r, t, 9, hang=(.08, .28)); keepout(mb, t); from small import boxball; return out(mb).merge(out(boxball(s)))
TAB = dict(F_tub_a=a, F_tub_b=b, F_tub_c=c, F_tub_d=d)
def pot(t, k):
    """only for looks"""
    m = fl.M(); P = [(t["inn"] - .01, -.04), (t["inn"], t["out"][0][1])] + t["out"]; n = 64; th = np.arange(n + 1) / n * 6.28318; V = np.array([(q * math.cos(x), q * math.sin(x), z) for q, z in P for x in th]); i = (np.arange(len(P) - 1)[:, None] * (n + 1) + np.arange(n)[None]).ravel(); T = np.concatenate([np.stack([i, i + n + 2, i + 1], 1), np.stack([i, i + n + 1, i + n + 2], 1)]); m.add(V, T[:, ::-1] if 0 else T, (.40, .38, .34) if k == 0 else (.20, .13, .08), ("vc", "stone"), None, None, 0.); g = np.linspace(-t["inn"], t["inn"], 90); X, Y = np.meshgrid(g, g); r = R(3); Z = -.012 + .010 * np.sin(X * 60) * np.sin(Y * 53) + r.normal(0, .003, X.shape); i = (np.arange(89)[:, None] * 90 + np.arange(89)[None]).ravel(); T = np.concatenate([np.stack([i, i + 1, i + 91], 1), np.stack([i, i + 91, i + 90], 1)]); V = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1); T = T[(np.hypot(V[T][:, :, 0], V[T][:, :, 1]) < t["inn"]).all(1)]; m.add(V, T, V_(.040, .028, .018) * np.exp(r.normal(0, .25, (len(V), 1))), ("vc", "stone"), None, None, 0.); return m
if __name__ == "__main__":
    import sys; want = [x for x in sys.argv[1:] if x in "abcd"] or list("abcd"); o = {f"F_tub_{x}": TAB[f"F_tub_{x}"]() for x in want}; [print(k, v.nt, [x.round(2).tolist() for x in v.bounds()]) for k, v in o.items()]; fl.write(([x[5:] for x in sys.argv if x.startswith("pack=")] or ["quicktub"])[0], o, {k: dict(fallback=.08) for k in o}); any(x.startswith("pack=") for x in sys.argv) or fl.write("quickpot", dict(Q_tub0=pot(STONE, 0), Q_tub1=pot(BARREL, 1)))
