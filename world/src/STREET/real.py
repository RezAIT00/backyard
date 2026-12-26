"""things a player bends down to: basketball with moulded channels and pebbled skin, bicycle (free model c0e5f00e, tubes and wheels made round again, three colours), crate of old newspapers.
python real.py = makes the textures and shows sizes"""
import os, sys, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); [sys.path.append(p) for p in (H, H + "/hero") if p not in sys.path]
from mb import *
tone = lambda c, k: tuple(min(1., q * k) for q in c)
ROOT = "C:/Backyard"; X = ROOT + "/assets/STREET/STREET_"; BIKE = ROOT + "/assets/conv/tex/ov_c0e5f00e1f3f47d2b19088ced9b85932_0_"; UID = "c0e5f00e1f3f47d2b19088ced9b85932"
def ball(r=.1195, s=5, n=44):
    """origin where it touches the ground"""
    import glbcar as GC; m = MB(s); g = np.linspace(-1, 1, n + 1) * math.pi / 4; a, b = np.meshgrid(g, g, indexing="ij"); A, B = .84, .70; tl = rotx(.62)[:3, :3] @ rotz(.5)[:3, :3]; nd = lambda v: v / np.linalg.norm(v, axis=-1, keepdims=True); T_ = []
    def f(d):
        x, y, z = d[..., 0], d[..., 1], d[..., 2]; h = (y / A) ** 2 + (z / B) ** 2 - 1; gr = np.stack([x * 0, 2 * y / A ** 2, 2 * z / B ** 2], -1); gr = gr - (gr * d).sum(-1, keepdims=True) * d; k = np.minimum(np.minimum(np.abs(z), np.abs(x)), np.abs(h) / np.maximum(np.linalg.norm(gr, axis=-1), .3)) * r      # metres to the next channel
        return 1 - ss(.0021, .0038, k), k
    rad = lambda d: r - .0017 * f(d)[0]
    for ax in range(3):
        for sg in (-1, 1):
            d = np.zeros(a.shape + (3,)); d[..., ax] = sg; d[..., (ax + 1) % 3] = np.tan(a) * sg; d[..., (ax + 2) % 3] = np.tan(b); d = nd(d); w = np.stack([a, b], -1) * r
            for c in ((0, 1, 2), (0, 2, 3)): T_.append([np.stack([V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]], 2).reshape(-1, 4, V.shape[-1])[:, c] for V in (d, w)])
    d, uv = [np.concatenate(v) for v in zip(*T_)]; d, _, uv = GC.tess(d * r, d, uv, lambda q: np.where(f(nd(q))[1] < .0052, .0010, .0045), 0.); d = nd(d); P = d * rad(d)[..., None]                                # small triangles only along the channels
    e = 1e-3; t1 = nd(np.cross(d, np.roll(d, 1, -1) + [.3, .1, .2])); t2 = np.cross(d, t1); g1 = (rad(nd(d + e * t1)) - rad(nd(d - e * t1))) / (2 * e * r); g2 = (rad(nd(d + e * t2)) - rad(nd(d - e * t2))) / (2 * e * r); N = nd(d - g1[..., None] * t1 - g2[..., None] * t2)
    w, k = f(d); D = d.reshape(-1, 3); o = fbm(D * 3.1, 4, 7).reshape(w.shape); o2 = fbm(D * 11, 3, 9).reshape(w.shape); c = np.array([.400, .128, .040]) * (.78 + .40 * o + .16 * o2)[..., None]; dust = (ss(.50, .78, o * .6 + o2 * .4) * .55)[..., None]; c = c * (1 - dust) + np.array([.33, .235, .15]) * dust; low = ss(-.1, -.95, (d @ tl)[..., 2])[..., None] * .35; c = c * (1 - low) + np.array([.12, .115, .045]) * low
    vd = np.linalg.norm(d - np.array([.30, .42, .857]), axis=-1) * r; w2 = np.maximum(ss(.10, .75, w), 1 - ss(.0032, .0042, vd)); c = c * (1 - w2[..., None]) + np.array([.020, .018, .017]) * (.8 + .9 * o2)[..., None] * w2[..., None]
    m.quads(P @ tl + [0, 0, r], "ballskin", c, N @ tl, uv); return m
def bike(kind="red", L=1.74):
    """along y, standing on its wheels"""
    import glbcar as GC; m = MB(3); lo = []
    for nm, mt, P, N, U, I in GC.parts(f"{ROOT}/assets/other/objaverse/{UID}.glb", L, 0):
        q = P[I]; e = np.linalg.norm(q - np.roll(q, 1, 1), axis=2); thin = (e.max(1) > .07) & (e.min(1) < .0045)          # spokes stay straight, everything else gets round
        print(nm, "thin", thin.sum(), "of", len(I)); p, n, u = [np.concatenate(v) for v in zip((P[I[thin]], N[I[thin]], U[I[thin]]), GC.tess(P[I[~thin]], N[I[~thin]], U[I[~thin]], .016, .9, .12, 5))]; m.quads(p, "bike" + kind, (1, 1, 1), n, u); lo.append(p.reshape(-1, 3))
    q = np.concatenate(lo); d = np.ptp(q, axis=0); assert d[2] > .7; return (m, d)
def news(s=4, z=.0150):
    """three folded newspapers and two magazines for the bottom of a crate"""
    m = MB(s); r = np.random.default_rng(s)
    for i in range(6):
        h = float(r.uniform(.012, .022)); c = [(.56, .54, .48), (.50, .47, .39), (.60, .58, .53), (.18, .26, .34), (.42, .14, .09), (.55, .52, .45)][i]
        with m.at(float(r.normal(0, .006)), float(r.normal(0, .006)), z, float(r.normal(0, .07))):
            m.bx(-.145, .145, -.100, .100, 0, h, "paper", c, .004); [m.bx(-.1452, .143, -.1006, -.0990, h * k, h * k + .0012, "paper", tone(c, .55), 0) for k in (.3, .55, .8)]
            if i == 5:                                                          # the front page: headline, picture, columns
                R_ = lambda a, b, c_, d_, k: m.quads([[(a, c_, h + .0004), (b, c_, h + .0004), (b, d_, h + .0004), (a, d_, h + .0004)]], "paper", k, out=(0, 0, 1)); R_(-.10, .10, .066, .083, (.10, .10, .095)); R_(-.130, .130, .0600, .0608, (.16, .16, .15)); R_(-.125, -.030, -.020, .050, (.23, .22, .20)); [R_(x, x + (.040 if j % 5 else .024), y, y + .0011, (.27, .26, .24)) for x in (-.020, .030, .080) for j, y in enumerate(np.arange(.050, -.088, -.0031))]; [R_(x, x + .040, y, y + .0011, (.27, .26, .24)) for x in (-.125, -.072) for y in np.arange(-.030, -.088, -.0031)]
        z += h + .0006
    return m
def roll(s=5, L=.310, r=.0320, band=.115):
    """rolled newspaper along x from 0 to L, thickest radius r: one sheet wound up (loose outer edge, layers seen at both ends), printed columns, rubber band"""
    m = MB(s); g = np.random.default_rng(s); c = np.array([.60, .585, .53]); T = np.linspace(0, 2 * math.pi, 57); X = np.r_[0, .004, np.linspace(.02, L - .02, 9), L - .004, L]; ph = g.uniform(0, 6, 3)
    def R(t, x): return r * (1 - .042 * t / (2 * math.pi)) * (1 - .012 * (1 + math.sin(ph[0])) * np.sin(t + ph[1]) ** 2) - .0008 * np.exp(-((x - band) / .012) ** 2)
    P = lambda t, x, k=1., d=0.: np.stack([x + 0 * t, (R(t, x) * k + d) * np.cos(t), (R(t, x) * k + d) * np.sin(t)], -1); N = lambda t: np.stack([0 * t, np.cos(t), np.sin(t)], -1)
    K = 1 - np.arange(11) * .078; D = np.r_[0, g.uniform(.0002, .0030, 10)]                                      # the layers at the ends
    for x0, sg in ((0., 1.), (L, -1.)):
        q = lambda k, d: P(T, x0 + sg * d, k)
        for i in range(10): a, b, e, f = q(K[i], D[i]), q(K[i] - .060, D[i]), q(K[i] - .060, D[i] + .006), q(K[i + 1], D[i] + .006); [m.quads(np.stack([u[:-1], u[1:], v[1:], v[:-1]], 1), "paper", k, out=o) for u, v, k, o in ((a, b, c * g.uniform(.86, 1.02), (-sg, 0, 0)), (e, f, c * .22, (-sg, 0, 0)), (b, e, c * .45, -N((T[1:] + T[:-1]) / 2)))]; h = q(K[i + 1], D[i + 1]); m.quads(np.stack([f[:-1], f[1:], h[1:], h[:-1]], 1), "paper", c * .5, out=N((T[1:] + T[:-1]) / 2))
        a, b = q(K[10], D[10]), q(K[10], .03); m.quads(np.stack([a[:-1], a[1:], b[1:], b[:-1]], 1), "paper", c * .35, out=-N((T[1:] + T[:-1]) / 2)); m.poly(b[:-1], "paper", c * .08, out=(-sg, 0, 0))
    # the print is part of the sheet itself (cells of it are coloured), nothing lies on top: strips .25 mm above it broke into teeth in Unreal
    w = (L - .030 - 3 * .006) / 4; col = [.015 + i * (w + .006) for i in range(4)]
    K_ = [(.015, L - .015, .30, .33, (.10, .10, .10)), (.030, L - .060, .42, .66, (.09, .09, .085)), (col[1], col[2] + w, .86, 1.95, (.24, .235, .22)), (col[1] + .012, col[1] + .050, 1.0, 1.62, (.40, .39, .36)), (col[2] + .010, col[2] + .034, 1.15, 1.95, (.13, .13, .12))]
    for i, x in enumerate(col):
        for j, t in enumerate(np.arange(.86, 6.0, .092)):
            if i in (1, 2) and t < 2.02: continue
            K_.append((x, x + w * (g.choice([.38, .55, .70]) if j % 7 == 6 else g.choice([.965, .985, 1.])), t, t + .036, (.30, .29, .27)))
    uq = lambda v, e: (lambda q: q[np.r_[True, np.diff(q) > e]])(np.sort(np.concatenate([np.ravel(a) for a in v]))); X2 = uq([X, [k[0] for k in K_], [k[1] for k in K_], band + np.linspace(-.012, .012, 9)], 2e-4); T2 = uq([T, [k[2] for k in K_], [k[3] for k in K_]], 1e-3); T2[-1] = T[-1]
    xc, tc = (X2[1:] + X2[:-1]) / 2, (T2[1:] + T2[:-1]) / 2; CC = np.broadcast_to(c, (len(xc), len(tc), 3)).copy()
    for x0, x1, t0, t1, k in K_: CC[np.ix_((xc > x0) & (xc < x1), (tc > t0) & (tc < t1))] = k
    for a, b, q in zip(X2, X2[1:], CC): m.quads(np.stack([P(T2[:-1], a), P(T2[1:], a), P(T2[1:], b), P(T2[:-1], b)], 1), "paper", q, np.stack([N(T2[:-1]), N(T2[1:]), N(T2[1:]), N(T2[:-1])], 1), out=N(tc)); m.quads([[P(T[-1], a), P(T[0], a), P(T[0], b), P(T[-1], b)]], "paper", c * .9, out=(0, 0, -1))
    z = np.linspace(0, 2 * math.pi, 57); o = [(band - .0032, .0002), (band - .0028, .0014), (band + .0028, .0014), (band + .0032, .0002)]
    for (a, da), (b, db) in zip(o, o[1:]): m.quads(np.stack([P(z[:-1], a, 1., da), P(z[1:], a, 1., da), P(z[1:], b, 1., db), P(z[:-1], b, 1., db)], 1), "rubber", (.42, .13, .06), np.stack([N(z[:-1]), N(z[1:]), N(z[1:]), N(z[:-1])], 1), out=N((z[1:] + z[:-1]) / 2))
    return m
def textures():
    from PIL import Image; rg = np.random.default_rng(2); S = 512; G = 26; p = (np.stack(np.meshgrid(np.arange(G), np.arange(G), indexing="ij"), -1) + .5 + rg.uniform(-.27, .27, (G, G, 2))) * S / G; p[1::2, :, 1] += S / G / 2                                      # skin: 26 x 26 pebbles on 6 cm
    y, x = np.meshgrid(np.arange(S) + .5, np.arange(S) + .5, indexing="ij"); d1 = np.full((S, S), 1e9)
    for cy, cx in p.reshape(-1, 2): dy = np.abs(y - cy); dx = np.abs(x - cx % S); d1 = np.minimum(d1, np.hypot(np.minimum(dy, S - dy), np.minimum(dx, S - dx)))
    h = np.sqrt(np.clip(1 - (d1 / (S / G * .56)) ** 2, 0, 1)); k = 5.5; gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * k * .5; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * k * .5; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    sv = lambda a, nm: Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(X + nm); sv(n * .5 + .5, "ballskin_dx.png"); g = .66 + .34 * h; sv(np.stack([g] * 3, -1), "ballskin_base.png"); sv(np.stack([.55 + .45 * h, .72 - .14 * h, h * 0], -1), "ballskin_orm.png")
    a = np.asarray(Image.open(BIKE + "base.png").convert("RGB")).astype(float) / 255; r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]; w = ss(.10, .28, r_ - np.maximum(g_, b_))[..., None]; gr = a.mean(-1, keepdims=True)
    sv(a * (1 - w) + w * np.stack([g_ * .9 + .02, r_ * .34 + .05, r_ * .52 + .06], -1), "bikeblue_base.png"); sv(a * (1 - w) + w * np.stack([r_ * .13 + g_ * .6, r_ * .30 + .03, r_ * .20 + .03], -1), "bikegreen_base.png"); sv(a * (1 - w) + w * np.stack([r_ * .66, g_ * .9, b_ * .9], -1), "bikered_base.png")
def mats(MT, U):
    MT["ballskin"] = U.tile("STREET_ball_skin", files=dict(base=X + "ballskin_base.png", orm=X + "ballskin_orm.png", n=X + "ballskin_dx.png"), size=.06, var=.02)
    for k in ("red", "blue", "green"): MT["bike" + k] = U.tile("STREET_bike_" + k, files=dict(base=X + f"bike{k}_base.png", orm=BIKE + "orm.png", n=BIKE + "n.png"), size=1., var=.03)
if __name__ == "__main__":
    textures(); b, d = bike(); print("ball", ball().tris(), "bike", b.tris(), d, "news", news().tris())
    import gl; from PIL import Image
    M = dict(ballskin=(X + "ballskin_base.png", .6), bikered=(X + "bikered_base.png", .4), bikeblue=(X + "bikeblue_base.png", .4), bikegreen=(X + "bikegreen_base.png", .4), paper=(None, .9)); B = []
    def put(m, T):
        nm = list(m.keys)
        for w in ("q", "t"):
            for P, n, uv, c, k in getattr(m, w):
                for j in np.unique(k):
                    for t in ([0, 1, 2], [0, 2, 3])[:2 if w == "q" else 1]: z = k == j; f, r = M[nm[j]]; B.append((P[z][:, t] @ T[:3, :3].T + T[:3, 3], n[z][:, t] @ T[:3, :3].T, c[z][:, t], uv[z][:, t] * (1 / .06 if "ball" in nm[j] else 1), Image.open(f) if f else None, r, 0, 1))
    put(ball(), trans(0, 0, 0)); put(b, trans(3, 0, 0)); put(bike("blue")[0], trans(4.5, 0, 0)); put(bike("green")[0], trans(6, 0, 0)); put(news(), trans(-1.5, 0, 0))
    gl.draw(B + [gl.ground(12)], [(.25, -.42, .48, 0, 0, .12, 36), (-.1, -.05, .55, 0, 0, .12, 36), (1.2, .1, 1.1, 3, 0, .5, 52), (2.2, .1, .9, 3, 0, .35, 50), (3.6, -1.6, 1.4, 5, 0, .5, 58), (-1.9, -.5, .5, -1.5, 0, .05, 45)], ROOT + "/checks/STREET/cars/real.jpg", cols=2)
