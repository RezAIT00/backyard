"""C:/Python314/python.exe prev.py cars_van OUT.jpg [view ...]   quick look at one car of the kit, view = x y z tx ty tz hfov (or the standard eight)"""
import sys, time, importlib; sys.path.insert(0, "C:/Backyard/world/src/STREET/hero"); import gl, numpy as np; from PIL import Image; from base import ROOT
A = ROOT + "/assets/"; I = lambda f: Image.open(A + f)
M = dict(carpaint=("STREET/STREET_carpaint_base.png", .22, 0, 1, 1), carchrome=("STREET/STREET_oldchrome_base.png", .16, 1, 1, 1), under=("conv/tex/car_van_0_base.png", .6, 0, 1, 1.2), tyre=("STREET/STREET_tyre_base.png", .8, 0, 1, 2.1), whitewall=(None, .7, 0, 1, 1), cglass=(None, .03, 0, .22, .3), iron=(None, .5, 0, 1, 1), carrubber=(None, .6, 0, 1, .085), paper=(None, .8, 0, 1, 1), plate=(None, .42, 0, 1, 1), lampplastic=(None, .10, 0, 1, 1), carseat=("conv/tex/car_sedan60_2_base.png", .8, 0, 1, 4.5), lamp=("conv/tex/car_sedan60_1_base.png", .2, 0, 1, .7), rawwood=(None, .8, 0, 1, .5), vinyl=(None, .5, 0, 1, 1), galv=(None, .4, .5, 1, 1), leaf_dry=("STREET/STREET_leafscan_base.png", .6, 0, 1, 2.))
def batches(ms):
    D = {}
    for m in ms:
        nm = list(m.keys)
        for w in ("q", "t"):
            for P, n, uv, c, k in getattr(m, w):
                for j in np.unique(k):
                    z = k == j; ix = [[0, 1, 2], [0, 2, 3]] if w == "q" else [[0, 1, 2]]
                    for t in ix: D.setdefault(nm[j], []).append((P[z][:, t], n[z][:, t], c[z][:, t], uv[z][:, t]))
    out = []
    for k, L in D.items(): f, r, me, a, g = M.get(k, (None, .6, 0, 1, 1)); P, n, c, u = [np.concatenate([q[i] for q in L]) for i in range(4)]; out.append((P, n, c * g, u, I(f) if f else None, r, me, a)); print(k, len(P))
    return out
if __name__ == "__main__":
    t = time.time(); n_, _, lk = sys.argv[1].partition(":"); s = importlib.import_module(n_).make(**(dict(kind=lk) if lk else {})); print("made", round(time.time() - t, 1), "s", s.m.tris() + s.G.tris()); v = list(map(float, sys.argv[3:])); V = [v[i:i + 7] for i in range(0, len(v), 7)]; Y = 2.7
    V = V or [(-3.2, -3.9, 1.65, 0, -.5, .8, 52), (-3.2, 3.9, 1.65, 0, .5, .8, 52), (-2.1, -1.6, 1.62, -.8, -1.5, .75, 66), (-2.1, 1.3, 1.62, -.85, 1.2, .8, 66), (-.7, -3.75, 1.6, -.3, -2.4, .75, 62), (.5, 3.75, 1.6, .2, 2.4, .8, 62), (-1.75, -2.2, .8, -.9, -1.8, .4, 60), (-1.9, -.7, 1.6, 0, -1.2, 1.15, 62)]
    gl.draw(batches([s.m, s.G, s.L]) + [gl.ground()], V, sys.argv[2], cols=2)
