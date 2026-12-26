"""dirt, algae, bleach and streaks, painted into Col. Works on the finished builders of one house (local coordinates)"""
import numpy as np, math
from mb import fbm, ss
SUN = np.array([-math.sin(math.radians(32)) * math.cos(math.radians(35)), math.cos(math.radians(32)) * math.cos(math.radians(35)), math.sin(math.radians(35))])
WOOD = {"paint", "smooth", "rawpaint", "rawwood", "vinyl"}; MAS = {"brick", "brick_red", "brick_old", "brick_buff", "brick_dark", "stucco", "stone", "concrete", "clay"}; ROOF = {"granule", "slate"}; BRICK = {"brick", "brick_red", "brick_old", "brick_buff", "brick_dark"}; INSIDE = {"plaster", "floorwood", "cloth", "glass", "dark", "brass", "gloss", "paper", "coir"}
def shader(h, strength=1.):
    a = math.radians(h.l["rz"]); Ri = np.array([[math.cos(a), math.sin(a), 0], [-math.sin(a), math.cos(a), 0], [0, 0, 1]]); sun = Ri @ SUN; ox, oy = h.l["x"], h.l["y"]; w = h.l.get("wear", 1.) * strength; seed = np.array([ox * .37, oy * .53, 0]); sills = [(np.linalg.inv(M), x0, x1, z) for M, x0, x1, z in h.sills]
    def fn(P, N, key):
        n = len(P); f = np.ones((n, 3)); ku, ki = np.unique(key.astype(str), return_inverse=True); isin = lambda S: np.array([k in S for k in ku])[ki]; wd, ms, rf, no = isin(WOOD), isin(MAS), isin(ROOF), isin(INSIDE); bk = isin(BRICK).astype(float)       # brick drinks the water: more and higher dirt than on paint
        g = P[:, 2] - _ground(h, P); lit = N @ sun; shade = ss(.05, -.45, lit); big = fbm(P * .55 + seed, 3, 5); fine = fbm(P * 3.1 + seed, 2, 9); up = ss(.5, .9, N[:, 2]); down = ss(-.5, -.9, N[:, 2]); wall = wd | ms
        d = ss(.75, .0, (g + (fine - .5) * .5) / (1 + .35 * bk)) * (.42 + .20 * bk) * w * wall; f *= 1 - d[:, None] * np.array([.75, .85, 1.0])                    # rain splash above the soil
        al = (shade * ss(3.4, .2, g + (big - .5) * 2.6) * ss(.42, .70, big) * .42 + shade * .05) * wall * w; f *= 1 - al[:, None] * np.array([1.0, .62, 1.05])          # green film on the shaded side
        bl = ss(.2, .8, lit) * wd * (.05 + .06 * big); f = f * (1 + bl[:, None] * np.array([.9, 1., 1.1])); f *= (1 - (.10 + .09 * bk) * w * (ss(.35, .75, big)) * wall)[:, None]; f *= (1 - up * .22 * wall * (.4 + fine) * w)[:, None] * (1 - down * .10 * wall)[:, None]
        for Mi, x0, x1, z in sills:                                                      # run-off under the window sills, strongest at both ends
            q = P[wall] @ Mi[:3, :3].T + Mi[:3, 3]; m = (np.abs(q[:, 1]) < .06) & (q[:, 0] > x0 - .2) & (q[:, 0] < x1 + .2) & (q[:, 2] < z + .01) & (q[:, 2] > z - 1.6)
            if not m.any(): continue
            q = q[m]; e = np.minimum(np.abs(q[:, 0] - x0), np.abs(q[:, 0] - x1)); s = (np.exp(-(e / .16) ** 2) * .30 + .09) * ss(z - 1.5, z - .05, q[:, 2]) * w; i = np.flatnonzero(wall)[m]; s = s * (1 + bk[i] * (.15 + .8 * fine[i])); f[i] *= 1 - s[:, None] * (np.array([.8, .85, 1.]) * (1 - bk[i][:, None]) + np.array([.95, .93, .90]) * bk[i][:, None])   # grey on brick
        if rf.any():                                                                     # roofs: lichen and black streaks, more on the shaded slope, moss low down
            sl = np.maximum(0, .55 - lit); st = fbm(np.stack([P[:, 0] * 1.4, P[:, 1] * 1.4, P[:, 2] * .25], 1) + seed, 3, 21); r = rf * (ss(.48, .75, st) * (.18 + .35 * sl) * w); f *= 1 - r[:, None] * np.array([1., .92, .95]); ms_ = rf * ss(.60, .82, fbm(P * 2.2 + seed, 3, 31)) * sl * .9 * w; f = f * (1 - ms_[:, None]) + ms_[:, None] * np.array([.75, 1.15, .45])
        f[no] = 1; return f
    return fn
def _ground(h, P):
    k = getattr(h, "_gr", None)
    if k is None:
        xs, ys = np.linspace(-14, 14, 29), np.linspace(-8, 20, 29); X, Y = np.meshgrid(xs, ys); h._gr = k = np.asarray(h.gz(X.ravel(), Y.ravel())).reshape(29, 29)
    u = np.clip(P[:, 0] + 14, 0, 27.999); v = np.clip(P[:, 1] + 8, 0, 27.999); i, j = u.astype(int), v.astype(int); a, b = u - i, v - j; return (k[j, i] * (1 - a) + k[j, i + 1] * a) * (1 - b) + (k[j + 1, i] * (1 - a) + k[j + 1, i + 1] * a) * b
def apply(h):
    fn = shader(h); [m.shade(fn) for m in (h.B, h.W, h.R)]
