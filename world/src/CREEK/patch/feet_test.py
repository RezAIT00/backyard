"""do the scanned feet close with the ground? Open edges of every foot (not the ring inside the trunk) measured against the drawn ground: above it = one could look in. The same for the ring at the top: it must lie inside the trunk.   WORLD_py feet_test.py"""
import sys, os, json, time, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import pfeet as pf, pg; t0 = time.time(); J = json.load(open(pf.DST + "plants.json")); bad = []; n = 0
for r in J["plants"]:
    if r["mesh"] not in pf.SCAN: continue
    X = np.fromfile(pf.DST + r["file"] + ".inst", "f4").reshape(-1, 4, 4).astype(float); X = pf.Y @ X @ pf.Y; X[:, :3, 3] *= .01; e = pf.path_near(X[:, 0, 3], X[:, 1, 3])
    for M, d in zip(X, e):
        if d > 9 or not pg.inside(M[0, 3:4], M[1, 3:4], 1.5)[0]: continue
        V, T, N, U, C, slot, k, _ = pf.one(r["mesh"], M, 1 if d < 2.6 else 2 if d < 7 else 3); n += 1; _, w = np.unique(np.round(V, 4), axis=0, return_inverse=True); w = w.ravel(); t = w[T]; E = np.sort(np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]), 1); E = E[E[:, 0] != E[:, 1]]; u, c = np.unique(E, axis=0, return_counts=True); b = np.unique(u[c == 1]); P = np.zeros((w.max() + 1, 3)); P[w] = V; P = P[b]; h = P[:, 2] - pg.HZ(P[:, 0], P[:, 1]); low = P[:, 2] < V[:, 2].max() - .12; up = h[low]; over = up > .004
        if over.any(): bad.append((float(up.max()), int(over.sum()), int(low.sum()), r["mesh"], k, *M[:2, 3].round(2), round(float(d), 1)))
bad.sort(reverse=True); print(n, "feet near path and creek,", len(bad), "with open edges above the ground", f"{time.time()-t0:.0f}s"); [print("  %.3f m  %d of %d points" % b[:3], *b[3:]) for b in bad[:14]]
