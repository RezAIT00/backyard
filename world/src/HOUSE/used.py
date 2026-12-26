"""used.py   paints where hands, feet and water have been on the kitchen fronts and on the back door, from CC0 scans (assets/acg). Every mark is cut from another place of a scan, turned and sized anew: none is there twice.
-> assets/house/used_kitchen.png (4 rows: base back, base right, wall back, wall right) and used_door.png (left half inside, right half outside)
R = prints and grease (pulls the shine to a satin gloss), G = .5 nothing, more = grime, less = varnish rubbed thin, B = dried water and dust (dull, a little pale). Read by /Game/HOUSE/M_HouseUsed (ue_house.py)"""
import numpy as np, os, sys; from PIL import Image; from geo import T, R as ROOT
from scipy.ndimage import map_coordinates, gaussian_filter
A = ROOT + "/assets/acg/"; rng = np.random.default_rng(27); C = {}
def scan(n, kind="Opacity"):
    if n not in C: C[n] = np.asarray(Image.open(f"{A}{n}/{n}_2K-JPG_{kind}.jpg").convert("L"), np.float32) / 255; C[n] = np.clip((C[n] - np.percentile(C[n], 2)) / (np.percentile(C[n], 99.7) - np.percentile(C[n], 2) + 1e-6), 0, 1)
    return C[n]
class Face:
    """a flat front: u0, v0 = its lower left corner in metres, w, h = its size, px, py = pixels"""
    def __init__(s, u0, v0, w, h, px, py): s.u0, s.v0, s.w, s.h, s.px, s.py = u0, v0, w, h, px, py; s.R, s.G, s.B = (np.zeros((py, px), np.float32) for _ in range(3))
    def box(s, u, v, r): a, b = max(0, int((u - r - s.u0) / s.w * s.px)), min(s.px, int((u + r - s.u0) / s.w * s.px) + 1); c, d = max(0, int((s.v0 + s.h - v - r) / s.h * s.py)), min(s.py, int((s.v0 + s.h - v + r) / s.h * s.py) + 1); U, V = np.meshgrid(s.u0 + (np.arange(a, b) + .5) / s.px * s.w, s.v0 + s.h - (np.arange(c, d) + .5) / s.py * s.h); return slice(c, d), slice(a, b), U - u, V - v
    def put(s, ch, n, u, v, r, size, k=1., rot=None, w=None, kind="Opacity", at=None, squash=(1, 1), wrap=True):
        """a piece of scan n (it covers `size` metres) in a soft patch of radius r (metres) round u, v; w(du, dv) = own weight"""
        I = scan(n, kind); y, x, U, V = s.box(u, v, r)
        if not U.size: return
        a = rng.uniform(0, 2 * np.pi) if rot is None else rot; p, q = (U * np.cos(a) + V * np.sin(a)) / size, (-U * np.sin(a) + V * np.cos(a)) / size; o = rng.random(2) if at is None else at; H, W = I.shape; X, Y = (p + o[0]) * W, (o[1] - q * W / H) * H
        t = map_coordinates(I, [Y, X], order=1, mode="grid-wrap" if wrap else "constant"); f = np.clip(1 - np.hypot(U / squash[0], V / squash[1]) / r, 0, 1); f = f * f * (3 - 2 * f) if w is None else w(U, V); c = getattr(s, ch); c[y, x] = np.maximum(c[y, x], np.clip(t * f * k, 0, 1)) if k > 0 else np.minimum(c[y, x], t * f * k)
    def knob(s, u, v, side=0, use=1.):
        """side -1 / 1: the fingers land left / right of the knob, 0 = drawer: above and below"""
        for i in range(int(3 + 4 * use)): s.put("R", ["Fingerprints001", "Fingerprints003", "Fingerprints002"][rng.integers(3)], u + side * rng.uniform(.0, .045) + rng.normal() * .022, v + rng.normal() * .028 - .012, rng.uniform(.028, .060), rng.uniform(.17, .22), use * rng.uniform(.35, 1.))
        s.put("R", "Fingerprints009", u + side * .02, v - .02, .12, rng.uniform(.30, .40), .55 * use, squash=(1, 1.3)); s.put("G", "Fingerprints007", u, v - .004, rng.uniform(.026, .036), .16, .55 * use)
        if rng.random() < .55 * use: s.put("G", "Smear008", u + side * .012 + rng.normal() * .006, v - rng.uniform(.012, .024), rng.uniform(.014, .024), .22, -.8, kind="Roughness", squash=(1.5, .8))
    def drip(s, u, v, n, length, k): I = scan(n); H, W = I.shape; s.put("B", n, u, v - length / 2, length * .62, length * W / H, k, rot=rng.normal() * .012, at=(.5, .5), wrap=False, w=lambda U, V: np.ones_like(U))
    def low(s, a, b, top, n, size, k, ch="B"):
        """splashes and scuffs along the foot between u = a and b, thinner upwards"""
        c, r = (a + b) / 2, max(b - a, top) / 2 + .02; s.put(ch, n, c, s.v0 + r - .02, r, size, k, w=lambda U, V: np.clip(1 - (V + r - .02) / top, 0, 1) ** 1.6 * np.clip(((b - a) / 2 - abs(U)) / .05, 0, 1))
    def out(s): return np.dstack([np.clip(s.R, 0, 1), np.clip(.5 + .5 * s.G, 0, 1), np.clip(s.B, 0, 1)])
def small(n, lo_, hi_):
    t, c, _ = T(n); L = np.full((c.max() + 1, 3), 1e9); H = -L; np.minimum.at(L, c, t.min(1)); np.maximum.at(H, c, t.max(1)); d = H - L; m = ((d > lo_) & (d < hi_)).all(1); return (L[m] + H[m]) / 2
for n in ("Smear008",): scan(n, "Roughness")
KB, KW = small("KITCHEN_base_cabinets", .022, .05), small("KITCHEN_wall_cabinets", .022, .05); print("knobs", len(KB), len(KW)); assert len(KB) > 15 and len(KW) > 8
F = [Face(1.70, 0, 3.2, .875, 4096, 1024), Face(.70, 0, 3.2, .875, 4096, 1024), Face(1.70, 1.44, 3.2, .80, 4096, 1024), Face(.10, 1.44, 4.6, .80, 4096, 1024)]
for K, f0 in ((KB, 0), (KW, 2)):
    for x, y, z in K:
        back = y > (-.83 if f0 == 0 else -.55) and x < (3.70 if f0 == 0 else 3.9); f, u = (F[f0], x) if back else (F[f0 + 1], -y); near = np.exp(-((x - 2.95) ** 2 + (y + .75) ** 2) / 1.2); drawer = (z > .70 or (z < .60 and x < 2.0)) and f0 == 0
        f.knob(u, z, 0 if drawer else (1 if rng.random() < .5 else -1), .45 + .55 * near if f0 == 0 else .35 + .3 * near)
b, r, wb, wr = F
for u, n, l, k in ((2.70, "Leaking010B", .34, .8), (2.93, "Leaking011B", .52, .9), (3.02, "Leaking006", .22, .55), (3.17, "Leaking011A", .40, .8), (3.36, "Leaking010C", .27, .6), (2.41, "Leaking010A", .30, .7)): b.drip(u + rng.normal() * .01, .905 - rng.uniform(0, .015), n, l, k * .8)
b.put("B", "Leaking001", 3.04, .80, .48, 1.05, .55, rot=0, at=(.31, .42), w=lambda U, V: np.clip((V + .10) / .12, 0, 1) * np.clip((.42 - abs(U)) / .1, 0, 1)); r.drip(2.32, .90, "Leaking010C", .36, .6); r.drip(2.21, .90, "Leaking011C", .24, .45)
b.low(1.78, 3.80, .34, "SurfaceImperfections009", .62, .75); r.low(.76, 1.31, .30, "SurfaceImperfections012", .55, .8); r.low(2.09, 3.70, .28, "SurfaceImperfections012", .71, .6); b.low(2.2, 3.6, .24, "Scratches002", .50, .5, "R"); r.low(2.1, 3.5, .20, "Scratches003", .45, .5, "R")
r.put("R", "SurfaceImperfections012", 1.22, .62, .30, .42, .8, squash=(.5, 1)); r.put("R", "SurfaceImperfections009", 2.17, .60, .30, .40, .8, squash=(.5, 1)); wr.put("R", "SurfaceImperfections002", 1.70, 1.95, .55, .60, .6)      # grease beside and over the stove
O = np.concatenate([f.out() for f in F]); Image.fromarray((O * 255 + .5).astype(np.uint8)).save(ROOT + "/assets/house/used_kitchen.png")
# the back door: latch side at x -.455, lever z .96, bolt z 1.1
di, do = Face(-.46, 0, .92, 2.05, 1024, 2048), Face(-.46, 0, .92, 2.05, 1024, 2048)
for d, k in ((di, 1.), (do, .8)):
    for i in range(9): d.put("R", ["Fingerprints001", "Fingerprints002", "Fingerprints003"][i % 3], -.385 + rng.normal() * .028, rng.uniform(.86, 1.26), rng.uniform(.03, .07), rng.uniform(.17, .22), k * rng.uniform(.4, 1))
    d.put("R", "Fingerprints009", -.38, 1.10, .28, .36, .6 * k, squash=(.35, 1)); d.put("G", "Fingerprints009", -.425, 1.02, .26, .33, .6 * k, squash=(.16, 1)); d.put("G", "Smear008", -.44, .99, .10, .25, -.5 * k, kind="Roughness", squash=(.16, 1)); d.put("G", "Fingerprints008", -.36, .955, .06, .2, .45 * k)
di.low(-.45, .45, .21, "Scratches002", .42, .9, "R"); di.put("G", "Scratches003", -.10, .13, .17, .30, .9, rot=1.45, squash=(1, .6)); di.put("G", "Scratches002", .16, .14, .15, .26, -.8, rot=1.7, squash=(1, .6))        # the dog wants out
do.low(-.45, .45, .62, "SurfaceImperfections009", .55, .9); do.low(-.45, .45, .25, "SurfaceImperfections012", .47, .8, "G")          # rain throws up dirt from the slab
O = np.concatenate([di.out(), do.out()], 1); Image.fromarray((O * 255 + .5).astype(np.uint8)).save(ROOT + "/assets/house/used_door.png")
for n in ("kitchen", "door"): im = Image.open(f"{ROOT}/assets/house/used_{n}.png"); im.resize((im.width // 2, im.height // 2), 3).save(f"{ROOT}/checks/HOUSE/used_{n}.jpg", quality=88)
