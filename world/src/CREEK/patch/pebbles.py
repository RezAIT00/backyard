"""pebbles.py   every stone and every single pebble of CREEKP (export): how far is its lowest point above the ground under it? -> table, checks/CREEK/pebbles.npy (x, y, gap, size)"""
import sys, json, os, numpy as np, pg; from pg import HZ
sys.path.insert(0, pg.R + "/world/src/WORLD/inspect"); import load
E = pg.R + "/unreal/export/"; J = json.load(open(E + "CREEKP.json"))["meshes"]; A = []
for r in J:
    n = r["name"]
    if not n.startswith(("CREEKP_st", "CREEKP_pebble")): continue
    P = np.fromfile(E + "CREEKP.bin", "f4", r["nv"] * 3, offset=int(r["off"])).reshape(-1, 3); I = np.fromfile(E + "CREEKP.bin", "i4", r["nt"] * 3, offset=int(r["off"]) + r["nv"] * 12).reshape(-1, 3); c, v, vs = load.comps(P, I)
    if os.path.exists(E + n + ".inst"): M = np.fromfile(E + n + ".inst", "f4").reshape(-1, 4, 4)[:, :3].astype(float)
    else: M = np.zeros((1, 3, 4)); M[0, :, :3] = np.eye(3); M[0, :, 3] = r["at"]
    M = np.einsum("ij,njk->nik", load.S, M)
    for a, b in zip(vs[:-1], vs[1:]):
        q = v[a:b]; q = q[np.random.default_rng(1).permutation(len(q))[:160]]; X = np.einsum("nij,mj->nmi", M[:, :, :3], q) + M[:, None, :, 3]; g = X[..., 2] - HZ(X[..., 0].ravel(), X[..., 1].ravel()).reshape(X.shape[:2]); A.append(np.c_[X[..., 0].mean(1), X[..., 1].mean(1), g.min(1), np.ptp(X, axis=1).max(1), np.full(len(M), n.startswith("CREEKP_pebble")), g.max(1)])
A = np.concatenate(A); k = pg.inside(A[:, 0], A[:, 1], .8); A = A[k]; np.save(pg.R + "/checks/CREEK/pebbles.npy", A)
for w, nm in ((0, "stones"), (1, "pebbles in mats")):
    q = A[A[:, 4] == w]; print(nm, len(q), "gap mm p5/50/90/99/max", np.round(np.percentile(q[:, 2], [5, 50, 90, 99, 100]) * 1000, 1).tolist(), "above ground:", int((q[:, 2] > .002).sum()), "over 1 cm:", int((q[:, 2] > .01).sum()), "buried whole:", int((q[:, 5] < 0).sum()))
