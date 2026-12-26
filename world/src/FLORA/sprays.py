"""Branch ends with leaves ("sprays"): the parts a tree is put together from. Origin = foot of the twig, it runs along +X at the slope of its class, +Z is up in the world,
so a tree only turns them about Z and tilts them a little, and every leaf keeps facing the light. sprays(species) -> [M], pick(...) -> index + matrices."""
import numpy as np, math, gen, fl
from gen import nrm, cr
gen.SUN[:] = 0; UP = np.array([0, 0, 1.])
CHROMA = np.array([1.12, 1.0, 1.70])      # real spring leaves (panoramas park_parking, epping_forest): shaded parts have saturation .55, ours had .82
W_BROWN = (.115, .085, .060); W_GREY = (.16, .145, .12); W_RED = (.10, .052, .035); W_GREEN = (.13, .14, .055)
# L twig length, side side-twigs per m, leaves per m, size, pet petiole, target albedo of a leaf, trans strength
S = dict(
 maple =dict(key="maple", slopes=(-.45, .15, .75), n=4, L=.62, side=11, sl=.50, per=30, size=.080, opp=True, ang=1.05, droop=.26, pet=.60, target=(.058, .098, .021), wood=W_BROWN, trans=.62, flat=.30, clump=.22, mix=1.),
 oak   =dict(key="oak", slopes=(-.4, .15, .8), n=4, L=.50, side=11, sl=.48, per=34, size=.118, opp=False, ang=.95, droop=.16, pet=.06, target=(.058, .100, .024), wood=W_GREY, trans=.50, clump=.55),
 linden=dict(key="linden", slopes=(-.45, .05, .6), n=4, L=.60, side=10, sl=.50, per=34, size=.074, opp=False, ang=1.1, droop=.42, pet=.45, target=(.066, .112, .025), wood=W_RED, trans=.70, flat=.35, mix=1.),
 birch =dict(key="birch", slopes=(-1.0, -.35, .45), n=4, L=.62, side=11, sl=.50, per=34, size=.056, opp=False, ang=.95, droop=.55, pet=.40, target=(.078, .138, .034), wood=(.09, .055, .042), trans=.72, grav=.22),
 alder =dict(key="alder", slopes=(-.35, .15, .7), n=4, L=.52, side=11, sl=.45, per=28, size=.078, opp=False, ang=1.0, droop=.22, pet=.28, target=(.048, .092, .022), wood=W_BROWN, trans=.45),
 willow=dict(key="willow", slopes=(-1.42, -1.1, -.5), n=4, L=1.25, side=3.5, sl=.45, per=36, size=.105, opp=False, ang=.55, droop=.75, pet=.08, target=(.092, .140, .046), wood=(.17, .16, .055), trans=.62, grav=.42, W=1.0, wild=.6),
 cherryl=dict(key="cherry", slopes=(-.3, .2, .8), n=4, L=.55, side=10, sl=.45, per=26, size=.088, opp=False, ang=1.0, droop=.38, pet=.28, target=(.066, .112, .026), wood=W_RED, trans=.55),
 hazel =dict(key="hazel", slopes=(-.35, .1, .7), n=4, L=.55, side=8, sl=.50, per=20, size=.095, opp=False, ang=1.15, droop=.26, pet=.14, target=(.070, .128, .030), wood=W_BROWN, trans=.66, flat=.25),
 plum  =dict(key="purp", slopes=(-.3, .2, .8), n=4, L=.48, side=10, sl=.42, per=74, size=.050, opp=False, ang=.95, droop=.25, pet=.2, target=(.062, .022, .024), wood=W_RED, trans=.55),
 apple =dict(key="apple", slopes=(-.3, .2, .8), n=4, L=.45, side=10, sl=.4, per=30, size=.074, opp=False, ang=.95, droop=.2, pet=.3, target=(.064, .102, .030), wood=W_GREY, trans=.5),
 hornb =dict(key="hornb", slopes=(-.3, .1, .7), n=4, L=.5, side=13, sl=.45, per=32, size=.068, opp=False, ang=1.05, droop=.24, pet=.12, target=(.056, .104, .024), wood=W_BROWN, trans=.6, flat=.3),
)
def leafspray(sp, v, seed=0, lod="hi"):
    o = S[sp]; r = np.random.default_rng(7000 + seed + v + 97 * sorted(S).index(sp)); sl = o["slopes"][v // o["n"]]; L = o["L"] * r.uniform(.8, 1.22); mb = gen.MB()
    P0 = gen.grow(r, np.zeros((1, 3)), np.array([[math.cos(sl), 0, math.sin(sl)]]), np.array([L]), 9, o.get("grav", .10), .10, .03); L0 = np.array([L]); w = np.array(o["wood"])
    i, u, p, d, t = gen.children(r, P0, L0, o["side"], .06, .93, .85); fl_ = o.get("flat", .55); d[:, 2] = d[:, 2] * fl_ + t[:, 2] * (1 - fl_) * .6; d = nrm(d); L1 = L * o["sl"] * (1.12 - .62 * u) * r.uniform(.45, 1.25, len(u)); P1 = gen.grow(r, p, d, L1, 6, o.get("grav", .10) * 1.3, .13, .05)
    gen.tubes(mb, P0, np.linspace(.0052, .0014, 9)[None] * (L / .55) ** .5, 5, w[None], "stem"); gen.tubes(mb, P1, np.linspace(.0024, .0010, 6)[None], 3, np.repeat((w * .8 + np.array(W_GREEN) * .2)[None], len(P1), 0), "stem")
    kw = dict(size=o["size"], opposite=o["opp"], ang=o["ang"], droop=o["droop"], lod=lod, petiole=o["pet"], fold=.22, curl=.30, wav=.05, tipnew=.35, taper=.35, col=dict(yellow=.006, brown=.0008, lum=.13 if not o.get("mix") else .22, hue=.07 if not o.get("mix") else .11), pr=.0009, pcol=(.16, .17, .06), twist=.32, flut=0.)
    if o.get("W"): kw["W"] = o["W"]
    o = dict(o, target=tuple(np.array(o["target"]) * CHROMA * (np.exp(r.normal(0, .16)) * np.array([1 + .22 * (q := r.normal(0, .6)), 1 + .05 * q, 1 - .1 * q]) if o.get("mix") else 1.))); light = np.full(len(P1), .8); u0 = o.get("clump", .10); gen.twigleaves(mb, r, o["key"], P1, L1, o["per"] / (1 - u0 * .6), o["target"], u0=u0, light=light, **kw); gen.twigleaves(mb, r, o["key"], P0, L0, o["per"] * .8, o["target"], u0=.25, light=np.full(1, .8), **kw)
    return fl.from_mb(mb, trans=o["trans"], slot=lambda n: ("vc", "stem") if n == "stem" else ("leaf", n))
def blossom(v, seed=0):
    """cherry in bloom: clusters of double pink flowers on long stalks, sitting on spurs along the twig, a few young bronze leaves"""
    r = np.random.default_rng(8800 + v + seed); sl = (-.35, .2, .8)[v // 4]; L = .55 * r.uniform(.85, 1.2); mb = gen.MB(); P0 = gen.grow(r, np.zeros((1, 3)), np.array([[math.cos(sl), 0, math.sin(sl)]]), np.array([L]), 9, .08, .12, .04); L0 = np.array([L]); w = np.array((.085, .055, .045))
    i, u, p, d, t = gen.children(r, P0, L0, 9, .08, .92, .9); L1 = L * .45 * (1.1 - .55 * u) * r.uniform(.45, 1.2, len(u)); P1 = gen.grow(r, p, d, L1, 6, .08, .14, .05); gen.tubes(mb, P0, np.linspace(.0055, .0018, 9)[None], 5, w[None], "stem"); gen.tubes(mb, P1, np.linspace(.0028, .0012, 6)[None], 4, np.repeat(w[None], len(P1), 0), "stem")
    PP, LL = [], []
    for P, Ln, per in ((P0, L0, 26), (P1, L1, 30)): j, uu, q, dd, tt = gen.children(r, P, Ln, per, .05, 1., 1.2); PP.append(q); LL.append(nrm(dd + tt * .2))
    q, dd = np.concatenate(PP), np.concatenate(LL); keep = r.random(len(q)) < .88; q, dd = q[keep], dd[keep]; k = r.integers(3, 6, len(q)); a = np.repeat(np.arange(len(q)), k); e = nrm(dd[a] + r.normal(0, .55, (len(a), 3)) - UP * .35); ln = r.uniform(.018, .038, len(a)); st = np.stack([q[a], q[a] + e * ln[:, None] * .55, q[a] + e * ln[:, None] - UP * ln[:, None] * .22], 1)
    gen.tubes(mb, st, np.full((1, 3), .0006), 3, np.repeat(np.array([[.16, .15, .06]]), len(a), 0), "stem"); c = st[:, -1]; n = nrm(e * .7 - UP * .25 + r.normal(0, .35, e.shape)); pink = np.array([.80, .50, .56]) * np.exp(r.normal(0, .07, (len(a), 1))) * np.array([1, 1, 1]) ; wh = np.array([.86, .72, .75]); f = r.beta(1.4, 2.2, len(a))[:, None]; c1 = pink * f + wh * (1 - f); size = r.uniform(.014, .019, len(a))
    bud = r.random(len(a)) < .10; import species as SP
    SP.florets(mb, r, c[~bud], n[~bud], size[~bud], c1[~bud] * np.array([.95, .72, .78]), c1[~bud], 5, rows=2, cup=.30, curl=.12); SP.florets(mb, r, c[~bud] + n[~bud] * .002, n[~bud], size[~bud] * .72, c1[~bud] * np.array([.95, .70, .76]), c1[~bud], 5, rows=1, cup=.75, curl=.2); gen.ball(mb, r, c[bud], np.full(bud.sum(), .0045), np.array([.72, .28, .38]), "petal", seg=5, ring=4, sq=(.8, .8, 1.3))
    m = r.random(len(q)) < .30; gen.leaves(mb, r, "cherry", q[m] + dd[m] * .006, nrm(dd[m] + UP * .5), nrm(UP + r.normal(0, .4, (m.sum(), 3))), r.uniform(.028, .050, m.sum()), gen.tint("cherry", (.125, .095, .032))[None] * np.exp(r.normal(0, .15, (m.sum(), 1))), lod="lo", petiole=.25, pr=.0006)
    return fl.from_mb(mb, trans=.75, slot=lambda n: ("vc", "stem") if n == "stem" else ("vc", "petal") if n == "petal" else ("leaf", n))
def needles(kind, v, seed=0):
    """flat spruce spray / pine tuft. needles are single folded slivers of true size"""
    film = kind == "sprucef"; r = np.random.default_rng(9100 + v + seed + (50 if kind == "pine" else 0)); sl = {"pine": (0., .5, 1.1)}.get(kind, (-.55, -.15, .4))[v // 4]; mb = gen.MB(); pine = kind == "pine"; L = (.34 if pine else .56) * r.uniform(.85, 1.2); P0 = gen.grow(r, np.zeros((1, 3)), np.array([[math.cos(sl), 0, math.sin(sl)]]), np.array([L]), 9, -.10 if pine else .12, .06, .05); L0 = np.array([L]); w = np.array((.15, .095, .055))
    i, u, p, d, t = gen.children(r, P0, L0, 14 if pine else 26, .10 if not pine else .3, .95, .80); d[:, 2] = d[:, 2] * (.9 if pine else .22) + t[:, 2] * .5; d = nrm(d); L1 = L * (.45 if pine else .52) * (1.1 - .75 * u) * r.uniform(.6, 1.15, len(u)); P1 = gen.grow(r, p, d, L1, 6, -.12 if pine else .16, .07, .03)
    gen.tubes(mb, P0, np.linspace(.006, .0022, 9)[None], 5, w[None], "stem"); gen.tubes(mb, P1, np.linspace(.0030, .0016, 6)[None], 3, np.repeat(w[None], len(P1), 0), "stem"); base = np.array((.050, .088, .038) if pine else (.014, .026, .017) if film else (.036, .068, .030))
    for P, Ln, per in ((P0, L0, 1), (P1, L1, 1)):
        n = np.round(Ln * (1500 if pine else 560 if film else 700) * per).astype(int) + 4; j = np.repeat(np.arange(len(P)), n); uu = r.random(len(j)) if not pine else 1 - r.random(len(j)) ** 1.4 * .75; q, tt = gen.at(P, j, np.minimum(uu, .999)); a, b = gen.perp(tt); th = r.uniform(0, 6.283, len(j)); rad = a * np.cos(th)[:, None] + b * np.sin(th)[:, None]
        if not pine: rad = nrm(rad * [1, 1, .55] + UP * .22)
        ax = nrm(tt * (.75 if pine else .62) + rad * (.70 if pine else .85) + r.normal(0, .10, rad.shape)); ln = (r.uniform(.055, .085, len(j)) if pine else r.uniform(.012, .019, len(j))) * (1 - .25 * (uu > .93)); wd = .00135 if pine else .0034 if film else .0013; s = nrm(np.cross(ax, rad + r.normal(0, .3, rad.shape))); nn = np.cross(s, ax)
        c = q + rad * .0015; mid = c + ax * ln[:, None] * .5 - (UP * ln[:, None] * .05 if pine else 0); V = np.stack([c - s * wd * .7, c + s * wd * .7, mid + s * wd + nn * 0, c + ax * ln[:, None] - (UP * ln[:, None] * .16 if pine else 0), mid - s * wd], 1); T = np.array([[0, 1, 2], [0, 2, 4], [4, 2, 3]]); new = np.clip((uu - .82) / .18, 0, 1)[:, None] * (.09 if film else .9 if not pine else .4)
        C = base * np.exp(r.normal(0, .16, (len(j), 1))) * np.exp(r.normal(0, .06, (len(j), 3))) * (1 - new) + new * np.array((.095, .150, .040)); mb.add(V.reshape(-1, 3), (T[None] + 5 * np.arange(len(j))[:, None, None]).reshape(-1, 3), np.repeat(C, 5, 0), "blade")
    return fl.from_mb(mb, trans=.10 if film else .30, slot=lambda n: ("vc", "stem") if n == "stem" else ("vc", "needle"))
def feather(v, seed=0):
    """honey locust (film f1240, f1260: a haze of tiny leaflets, sky between them): zigzag twigs, pinnate leaves of 13 to 19 cm with 9 to 13 pairs of leaflets 2 cm long"""
    r = np.random.default_rng(9700 + v + seed); sl = (-.35, .15, .7)[v // 4]; L = .58 * r.uniform(.85, 1.2); mb = gen.MB(); P0 = gen.grow(r, np.zeros((1, 3)), np.array([[math.cos(sl), 0, math.sin(sl)]]), np.array([L]), 9, .12, .14, .03); L0 = np.array([L]); w = np.array((.105, .085, .065))
    i, u, p, d, t = gen.children(r, P0, L0, 7, .10, .93, .85); d = nrm(d * [1, 1, .6] + t * .1); L1 = L * .48 * (1.1 - .6 * u) * r.uniform(.5, 1.25, len(u)); P1 = gen.grow(r, p, d, L1, 6, .16, .16, .04)
    gen.tubes(mb, P0, np.linspace(.0046, .0014, 9)[None], 5, w[None], "stem"); gen.tubes(mb, P1, np.linspace(.0022, .0010, 6)[None], 3, np.repeat(w[None], len(P1), 0), "stem")
    q, dd = [], []
    for P, Ln, per in ((P0, L0, 13), (P1, L1, 15)): j, uu, q_, d_, t_ = gen.children(r, P, Ln, per, .12, 1., 1.05); q.append(q_); dd.append(nrm(d_ * [1, 1, .55] + t_ * .25))
    q, dd = np.concatenate(q), np.concatenate(dd); n = len(q); R_ = gen.grow(r, q, dd, r.uniform(.12, .19, n), 6, .42, .05, .02); gen.tubes(mb, R_, np.linspace(.0007, .0004, 6)[None], 3, np.repeat(np.array([[.17, .20, .07]]), n, 0), "stem")
    m = r.integers(9, 14, n); j = np.repeat(np.arange(n), m * 2); k = np.concatenate([np.repeat(np.arange(a), 2) for a in m]); sd = np.tile([1., -1.], int(m.sum())); uu = np.clip(.16 + .82 * (k + .5) / m[j] + r.normal(0, .008, len(j)), 0, .999); c, tt = gen.at(R_, j, uu); side = nrm(np.cross(tt, UP)) * sd[:, None]; ax = nrm(side * .92 + tt * .42 - UP * r.uniform(-.08, .22, len(j))[:, None]); nn = nrm(UP + side * r.normal(-.18, .25, len(j))[:, None] + r.normal(0, .22, c.shape)); ln = .026 * np.exp(r.normal(0, .12, len(j))) * np.sin(np.pi * np.clip(uu * .8 + .14, 0, 1)) ** .5; keep = r.random(len(j)) < .94
    tone = np.array((.064, .108, .040)) * CHROMA * np.exp(r.normal(0, .12)); C = gen.leafcol(r, len(j), "hazel", tone, lum=.10, hue=.05, light=np.full(len(j), .85), yellow=.004, brown=.001) * np.exp(r.normal(0, .12, n))[j][:, None]
    gen.leaves(mb, r, "hazel", c[keep], ax[keep], nn[keep], ln[keep], C[keep], lod="xs", W=.58, fold=.16, curl=.15, wav=.0, twist=.18, flut=0.); return fl.from_mb(mb, trans=.72, slot=lambda n: ("vc", "stem") if n == "stem" else ("leaf", n))
def make(sp, seed=0):
    if sp == "locust": return [feather(v, seed) for v in range(12)]
    if sp in ("spruce", "pine", "sprucef"): return [needles(sp, v, seed) for v in range(12)]
    if sp == "cherry": return [blossom(v, seed) for v in range(12)]
    return [leafspray(sp, v, seed) for v in range(3 * S[sp]["n"])]
def slopes(sp): return {"spruce": (-.55, -.15, .4), "pine": (0., .5, 1.1), "cherry": (-.35, .2, .8), "sprucef": (-.55, -.15, .4), "locust": (-.35, .15, .7)}.get(sp) or S[sp]["slopes"]
def rot(a, ax):
    m = np.zeros((len(a), 3, 3)); i, j = [(1, 2), (2, 0), (0, 1)][ax]; m[:, ax, ax] = 1; m[:, i, i] = m[:, j, j] = np.cos(a); m[:, j, i] = np.sin(a); m[:, i, j] = -np.sin(a); return m
def pick(sp, D, r, size=(.82, 1.18)):
    """directions (n,3) -> prototype index (n,), rotation * scale (n,3,3)"""
    sl = np.array(slopes(sp)); n = len(D); e = np.arcsin(np.clip(D[:, 2], -1, 1)); c = np.abs(e[:, None] - sl).argmin(1); yaw = np.arctan2(D[:, 1], D[:, 0]); R = rot(yaw, 2) @ rot(-np.clip(e - sl[c], -.5, .5) * .8 + r.normal(0, .08, n), 1) @ rot(r.normal(0, .14, n), 0)
    return c * 4 + r.integers(0, 4, n), R * r.uniform(*size, n)[:, None, None]
if __name__ == "__main__":
    import time, sys
    for sp in sys.argv[1:] or list(S) + ["cherry", "spruce", "pine"]: t = time.time(); q = make(sp); print(sp, [m.nt for m in q], "size", np.round(q[4].bounds()[1] - q[4].bounds()[0], 2), f"{time.time()-t:.1f}s", flush=True)
