"""finds the limb of FLORA's T_oak_big that the rope swing hangs from -> swing.json (tree frame, film metres)"""
import sys, json, numpy as np; sys.path.insert(0, "../FLORA"); import trees
from importlib import reload
o = dict(trees.SP["oak"]); s, ov = trees.BIG["oak_big"]; keep = {}
r0 = trees.radii
def radii(P, par, *a): r, k, e = r0(P, par, *a); keep.update(P=P.copy(), par=par.copy(), r=r.copy()); return r, k, e
trees.radii = radii; w0 = trees.wood; trees.wood = lambda m, *a: 0
try: trees.tree(s, 0, ov)
except Exception as e: print("stopped after the skeleton:", type(e).__name__, e)
P, par, r = keep["P"], keep["par"], keep["r"]; d = np.hypot(P[:, 0], P[:, 1]); q = np.nonzero((P[:, 2] > 3.6) & (P[:, 2] < 6.2) & (d > 2.8) & (d < 5.5) & (r > .045))[0]
for i in q[np.argsort(-r[q])][:14]: print(np.round(P[i], 2), "dist", round(d[i], 2), "r", round(r[i], 3), "az", round(np.degrees(np.arctan2(P[i, 1], P[i, 0]))))
i = q[np.argmax(r[q] - .02 * np.abs(d[q] - 4) - .01 * np.abs(P[q, 2] - 4.8))]; print("pick", P[i], d[i], r[i]); json.dump(dict(p=P[i].tolist(), r=float(r[i]), par=P[par[i]].tolist()), open("swing.json", "w"))
