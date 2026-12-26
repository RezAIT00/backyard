"""on the path: planks over the wettest spot, log steps on the side tracks, prints in the mud, small stones along the edge"""
import math, numpy as np, ck, cground as g, plan, uemat
from b_things import Thing, B, G1, pa
def build():
    r = np.random.default_rng(55); WD = ck.prop("CREEK_wood_planks", "wood_planks_grey", size=1.6, tint=(.85, .8, .72), moss=.12, desat=.1); BK = ck.prop("CREEK_bark", "bark_brown_02", size=.8, tint=(.85, .8, .72), moss=.35, desat=.25); T = ck.T
    # planks over the two longest puddles: cross boards on two bearers, a little crooked
    for j, (s0, off, l) in enumerate(((139, .12, 3.3), (519, 0., 3.0))):
        x, y, h = pa(s0, off); hs = [G1(*pa(s0 + d, off)[:2]) for d in np.linspace(-l / 2, l / 2, 9)]; z = max(hs) + .055; t = Thing(f"CREEK_boardwalk{j}"); q = -l / 2; i = 0
        [t.add(BK, ck.tube([(-l / 2 - .1, sd * .34, -.06), (0, sd * .345, -.055), (l / 2 + .1, sd * .33, -.06)], [.05, .055, .048], 12), smooth=True) for sd in (-1, 1)]
        while q < l / 2: w = r.choice([.145, .17, .19]); i += 1; t.add(WD, B((w - .012, .98 + r.normal(0, .03), .034), i + 40 * j, .005, .005), T(q + w / 2, r.normal(0, .02), -.012 + r.normal(0, .003), r.normal(0, .018), 1, (r.normal(0, .008), r.normal(0, .008))), (r.uniform(.75, 1.05),) * 3); q += w + .012
        t.done(T(x, y, z, h), ue_col=0); ck.slab(f"CREEK_boardwalk{j}_walk", T(x, y, z, h), [-l / 2 - .3, -l / 2, l / 2, l / 2 + .3], [-.08, .003, .003, -.08], .98, WD)
    # steps: half logs held by pegs, only where a side track is steep
    n = 0
    for pts, w in g.TRACKS:
        P = np.array([[float(v) for v in g.path_at(s, o)[:2]] for s, o in pts]); D = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(.8, D[-1] - .2, .1); X, Y = np.interp(q, D, P[:, 0]), np.interp(q, D, P[:, 1]); Z = g.gz(X, Y); last = -9
        for i in range(3, len(q) - 3):
            sl = abs(Z[i + 3] - Z[i - 3]) / .6
            if sl > .27 and q[i] - last > .48: a = math.atan2(Y[i + 3] - Y[i - 3], X[i + 3] - X[i - 3]) + math.pi / 2; t = Thing(f"CREEK_trackstep{n}"); L = .95 + r.uniform(-.1, .15); V, F, U = ck.tube([(-L / 2, 0, 0), (0, r.normal(0, .02), .004), (L / 2, 0, 0)], [.075, .08, .07], 14); V[:, 2] = np.minimum(V[:, 2], .052 - .012 * np.exp(-(V[:, 0] / .22) ** 2)); t.add(BK, (V, F, U), smooth=True); [t.add(BK, ck.tube([(sx * L * .4, .085, -.2), (sx * L * .4, .085, .07)], [.018, .02], 8), smooth=True) for sx in (-1, 1)]; t.done(T(X[i], Y[i], Z[i] + .008, a + r.normal(0, .05), 1, (0, r.normal(0, .02))), ue_col=1); last = q[i]; n += 1
    print("BY path ok, steps", n, flush=True)
