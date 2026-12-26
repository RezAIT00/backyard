"""at.py PATCH x y [r=.8] [z0 z1]   which things of the patch's levels stand inside a small box round a point (corners inside), for finding a free place. Quick."""
import sys, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load
P, x, y = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]); r = float(sys.argv[4]) if len(sys.argv) > 4 else .8; z0, z1 = (float(sys.argv[5]), float(sys.argv[6])) if len(sys.argv) > 6 else (-1., 11.)
W, t = load.load(P, ((x - r, y - r, z0), (x + r, y + r, z1)))
import checks as C; s = C.Scene(W, t); c = {}
for i in range(len(t.tc) if False else 0): pass
O = np.stack(np.meshgrid(np.linspace(x - r, x + r, 33), np.linspace(y - r, y + r, 33)), -1).reshape(-1, 2); O = np.c_[O, np.full(len(O), z1)]; D = np.tile([0., 0, -1], (len(O), 1)); a = np.zeros(len(O))
for k in range(8):
    d, tr, ins = t.ray(O + D * a[:, None], D, z1 - z0)
    for i in np.nonzero(np.isfinite(d))[0]: a[i] += d[i] + 1e-3; n = s.name(t.base[ins[i]] + t.tc[tr[i]]); z = z1 - a[i]; q = c.setdefault(n, [0, z, z]); q[0] += 1; q[1] = min(q[1], z); q[2] = max(q[2], z)
    a[~np.isfinite(d)] = 1e4
for n, q in sorted(c.items(), key=lambda v: -v[1][0])[:14]: print(f"{q[0]:5d} hits  z {q[1]:6.2f} .. {q[2]:6.2f}  {n}")
