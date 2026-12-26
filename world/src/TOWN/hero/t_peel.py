"""test boards of the flaking paint:  ./bl.sh - ../../world/src/TOWN/hero/t_peel.py  -> checks/TOWN/pl_*.jpg"""
import sys, time; sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]
from props import *; import kit, cyc, hmats as mats; from hmats import *
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; area("PL"); import peel as pl; t0 = time.time()
mats.paint("pgreen", (.014, .036, .024), old=(.30, .25, .15), keep=.09, chalk=.16, gloss=.60, scan=True); pl.coat("coatg", (.014, .036, .024), (.30, .25, .15)); m = M(); X = np.array([1., 0, 0])
def prof(p0, p1, L, x0, wear, seed, **k): p0, p1 = np.array([0, *p0]), np.array([0, *p1]); H = np.linalg.norm(p1 - p0); print(pl.peel(m, p0 + X * x0, X, (p1 - p0) / H, L, H, wear, seed, **k), round(time.time() - t0, 1), "s", flush=True)
prof((-.092, .55), (-.092, .572), 1.2, 0, lambda u, v: .30 + .5 * pl.ss(v, .010, .022), 3); prof((-.092, .572), (-.02, .605), 1.2, 0, lambda u, v: .42 + .30 * np.exp(-v / .012) - .25 * pl.ss(v, .05, .08), 4)
m.box(0, 1.2, -.0195, .10, .56, .640, "pgreen", (.4, .4, .3), b=.004); m.box(0, 1.2, -.02, .05, .0, .55, "pgreen", (.25, .4, .7), b=.004); m.box(.15, 1.05, -.032, .0, .12, .43, "pgreen", (.2, .4, .4), b=.006)
print(pl.peel(m, (1.30, -.03, .3), (0, 0, 1), (1, 0, 0), .9, .108, lambda u, v: .12 + .6 * np.exp(-((u - .42) / .16) ** 2 - ((v - .06) / .045) ** 2), 9) if False else pl.peel(m, (1.408, -.03, .3), (0, 0, 1), (-1, 0, 0), .9, .108, lambda u, v: .10 + .62 * np.exp(-((u - .42) / .16) ** 2 - ((v - .05) / .045) ** 2), 9)); m.box(1.30, 1.408, -.0295, .02, .3, 1.2, "pgreen", (.2, .3, .1), b=.001)
fs = m.F; m.F = [f for f in fs if f[2] in pl.PEEL]; print("peel tris", m.tris()); m.F = fs; S_ = Tm(0, 0, 0, rz=180); finish(m, "t", S_); f_ = lambda x, y, z: (S_ @ [x, y, z, 1])[:3].tolist()
cyc.shoot({k: dict(pos=f_(*a), to=f_(*b), fov=c) for k, a, b, c in (("eye", (.75, -.62, 1.25), (.62, -.05, .55), 62), ("low", (.30, -.34, .74), (.52, -.06, .58), 46), ("macro", (.70, -.24, .70), (.76, -.06, .585), 40), ("post", (1.25, -.55, .95), (1.35, 0, .74), 42))}, RT + "/checks/TOWN/pl_", 48, 1280, 720)
