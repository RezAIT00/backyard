"""every stone of the hero patch, numpy only: a packed bed from boulders down to 2 cm pebbles, big ones first, small ones fill the gaps -> checks/CREEK/pstones.npz (x y z r yaw tiltx tilty flat kind-number)"""
import numpy as np, math, pg; from pg import F, at, HZ, noise, ss, g
rng = np.random.default_rng(11); P = []      # x, y, z of the stone's base, radius, yaw, tilt x, tilt y, flat, class
cell = .3; Gd = {}
def near(x, y, r, k):
    i, j = int(x // cell), int(y // cell); n = int(math.ceil((r + .9) / cell)) if r > .25 else 4
    for a in range(i - n, i + n + 1):
        for b in range(j - n, j + n + 1):
            for (X, Y, Rr) in Gd.get((a, b), ()):
                if (X - x) ** 2 + (Y - y) ** 2 < (k * (Rr + r)) ** 2: return True
    return False
def add(x, y, r, cls, sink, flat=1., tilt=.10, yaw=None, k=.86, force=False, z=None):
    if not force and near(x, y, r, k): return False
    Gd.setdefault((int(x // cell), int(y // cell)), []).append((x, y, r)); h = float(at("h", x, y)) if z is None else z; gx, gy = float(at("gx", x, y)), float(at("gy", x, y)); m = min(1., .5 / max(math.hypot(gx, gy), 1e-6)); P.append((x, y, h - sink * r * flat * 1.7, r, rng.uniform(0, 6.283) if yaw is None else yaw, gy * m + rng.normal(0, tilt), -gx * m + rng.normal(0, tilt), flat, cls)); return True
def cr(s, u): x, y, h = g.creek_at(s, u); return float(x), float(y), float(h)
# boulders by hand: creek s, across, radius (m), sink. class 0
for s, u, r, sk in [(300.5, -1.9, .62, .55), (302.6, 1.5, .48, .5), (304.6, -2.05, .40, .5), (306.4, 1.55, .33, .5), (308.0, -1.75, .70, .55), (309.1, .75, .42, .60), (311.3, -1.35, .52, .5), (312.4, 1.9, .55, .5), (313.6, -2.3, .60, .5),
                    (317.0, 1.45, .60, .5), (317.5, -1.9, .42, .5), (319.4, .35, .30, .60), (320.6, -1.45, .46, .5), (325.0, 1.3, .55, .5), (326.3, -.75, .36, .60), (327.6, -1.95, .62, .5), (330.2, .4, .34, .65), (331.6, 1.35, .44, .5), (333.6, -.95, .40, .55), (336.0, 1.5, .66, .5), (337.4, -.4, .33, .6), (341.0, 1.2, .5, .5), (296.5, .3, .36, .6), (298.2, -1.0, .42, .6)]: x, y, _ = cr(s, u); add(x, y, r, 0, sk * .75, .72, .12, force=True)
# the rock step at s 315: a ragged row of flat blocks right across, water runs between them. class 1
wu = float(pg.plan._water_s(np.array([313.8]))[0])
for u, r, top, ds in [(-2.35, .50, .30, .1), (-1.55, .46, .10, -.15), (-.95, .34, -.05, .05), (-.42, .36, .06, .22), (.12, .30, -.07, -.05), (.62, .40, .04, .12), (1.22, .36, -.03, -.12), (1.75, .46, .16, .1), (2.45, .55, .34, -.1)]: x, y, h = cr(314.72 + ds, u); add(x, y, r, 1, 0, .52, .05, yaw=h + rng.normal(0, .35) + math.pi / 2, force=True, z=wu + top - 2 * r * .52 * .62)
for u, r, top, ds in [(-1.2, .30, -.20, .55), (-.5, .26, -.26, .6), (.3, .28, -.24, .5), (.95, .30, -.18, .62), (-1.9, .34, -.05, .6), (1.6, .32, -.08, .6)]: x, y, h = cr(314.72 + ds, u); add(x, y, r, 1, 0, .6, .12, force=True, z=wu + top - 2 * r * .6 * .62)
for s0, w0 in ((302.75, None),):                     # small step at s 303
    w0 = float(pg.plan._water_s(np.array([302.]))[0])
    for u in np.arange(-2.3, 2.5, .42): x, y, h = cr(s0 + rng.normal(0, .16), u + rng.normal(0, .06)); add(x, y, rng.uniform(.20, .34), 1, 0, .55, .08, force=True, z=w0 + rng.uniform(-.08, .07) - .30)
# the bed and the bars: dart throwing by size. weight = gravel field, big ones in streets, small ones everywhere
X, Y = np.meshgrid(np.arange(pg.X0 + .5, pg.X0 + pg.NX * pg.ST - .5, .1), np.arange(pg.Y0 + .5, pg.Y0 + pg.NY * pg.ST - .5, .1), indexing="ij"); X, Y = X.ravel(), Y.ravel(); gr = at("grav", X, Y); s_ = at("s", X, Y); hw = at("h", X, Y) - at("wl", X, Y); ok = (gr > .12) & (s_ > 292) & (s_ < 347) & (np.abs(at("u", X, Y)) < 5.2)
X, Y, gr, hw = X[ok], Y[ok], gr[ok], hw[ok]; big = ss(-.35, .55, noise(X, Y, 1.9) * .8 + noise(X + 9, Y, .7) * .5); edge = np.exp(-(hw / .10) ** 2); area = len(X) * .01; print("gravel area m2", round(area, 1))
def throw(r0, r1, per_m2, w, cls, sink, flat, tilt, k):
    n = int(per_m2 * area); p = w / w.sum(); i = rng.choice(len(X), n, p=p); r = r0 * (r1 / r0) ** (rng.random(n) ** 1.7); o = np.argsort(-r); c = 0
    for j in o: c += add(X[i[j]] + rng.uniform(-.05, .05), Y[i[j]] + rng.uniform(-.05, .05), r[j], cls, rng.uniform(*sink), rng.uniform(*flat), tilt, k=k)
    print(cls, "thrown", n, "kept", c)
throw(.11, .26, 30, gr * (.10 + big) * (.6 + .8 * edge), 2, (.12, .42), (.55, .85), .13, .88)
throw(.05, .11, 130, gr * (.30 + .8 * big), 3, (.08, .36), (.50, .85), .18, .84)
throw(.024, .05, 260, gr ** 1.5 * (.5 + .5 * big), 4, (.05, .35), (.5, .85), .24, .84)
# lost stones: in the banks, along the path, in the leaves. half to three quarters buried
a = np.stack([rng.uniform(pg.X0 + 1, pg.X0 + pg.NX * pg.ST - 1, 9000), rng.uniform(pg.Y0 + 1, pg.Y0 + pg.NY * pg.ST - 1, 9000)], 1); mud, path, d, gv, tr = (at(n, a[:, 0], a[:, 1]) for n in ("mud", "path", "d", "grav", "tread")); u = np.abs(at("u", a[:, 0], a[:, 1])) - at("hwid", a[:, 0], a[:, 1]); q = np.clip(.75 * mud * (u < 2.5) + .30 * path + .22 * ((d > .6) & (d < 1.6)) + .25 * np.exp(-np.clip(u, 0, 99) / 1.2) + .008, 0, 1) * (gv < .1)
for (x, y), p, t in zip(a, q, path):
    if rng.random() < p: r = .02 * 6 ** (rng.random() ** 2.0) if t > .3 else .03 * 7 ** (rng.random() ** 1.8); add(x, y, r, 5, rng.uniform(.72, .92) if t > .3 else rng.uniform(.35, .8), rng.uniform(.5, .8), .12, k=1.0)
P = np.array(P, np.float32); np.savez(pg.R + "/checks/CREEK/pstones.npz", P=P, rim=1); c = np.bincount(P[:, 8].astype(int)); print("stones", len(P), c.tolist())
