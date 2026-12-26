"""scanned pieces that are laid into the ground (their own soil under mine): rock clusters on the banks, stumps. Read by pbuild.py (builds them) and pplants.py (keeps plants out).
PLACED: kind, x, y, yaw, scale, radius that plants keep free"""
import numpy as np, math, pg, cground as g; from pg import at
def cr(s, u): x, y, h = g.creek_at(s, u); return float(x), float(y), float(h)
def make():
    L = [("stump", *cr(334.5, 4.6)[:2], 1.2, .85, .50), ("stump", *cr(303.8, -4.6)[:2], 4.0, 1., .55)]; rng = np.random.default_rng(21); S = pg.stones(); B = S[S[:, 3] > .28]; T = np.array(TREES())
    X, Y = np.meshgrid(np.arange(pg.X0 + 2, pg.X0 + pg.NX * pg.ST - 2, .2), np.arange(pg.Y0 + 2, pg.Y0 + pg.NY * pg.ST - 2, .2), indexing="ij"); X, Y = X.ravel(), Y.ravel(); hw = at("h", X, Y) - at("wl", X, Y); u, s = pg.plan.creek_uv(X, Y); m = (hw > .22) & (hw < .75) & (at("slope", X, Y) > .30) & (at("slope", X, Y) < 1.1) & (at("tread", X, Y) < .02) & (s > 296) & (s < 344) & (np.hypot(X - pg.BC[0], Y - pg.BC[1]) > 2.6); X, Y = X[m], Y[m]
    far = lambda x, y, A, k: A is None or not len(A) or (np.hypot(A[:, 0] - x, A[:, 1] - y) - A[:, 2]).min() > k; n = 0
    for x, y in [(-232.75, -94.00)] + [(X[i], Y[i]) for i in rng.permutation(len(X))]:      # the first covers the steep bank of fault 9
        if n >= 7: break
        if not (far(x, y, B[:, [0, 1, 3]], .55) or n == 0) or not far(x, y, T, .75) or any(math.hypot(x - q[1], y - q[2]) < 4.2 for q in L): continue
        gx, gy = float(at("gx", x, y)), float(at("gy", x, y)); L.append(("rocks", float(x), float(y), math.atan2(gy, gx) + math.pi / 2 + rng.normal(0, .25), float(rng.uniform(.62, .95)), .62)); n += 1      # long side along the bank
    return L
def TREES():
    import json; return [t[:3] for t in json.load(open(pg.R + "/checks/CREEK/ptrees.json"))]
PLACED = make()
if __name__ == "__main__":
    for q in PLACED: print(q[0], [round(v, 2) for v in q[1:]], "slope", round(float(at("slope", q[1], q[2])), 2), "over water", round(float(at("h", q[1], q[2]) - at("wl", q[1], q[2])), 2))
