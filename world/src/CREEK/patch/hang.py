"""hang.py   stones of CREEKP (export) that do not sit in the ground: g = height of the under side (lowest third of the points) above the ground below it, in parts of the stone's height -> table of the worst, checks/CREEK/hang.npy"""
import sys, json, os, numpy as np, pg; from pg import HZ
sys.path.insert(0, pg.R + "/world/src/WORLD/inspect"); import load
E = pg.R + "/unreal/export/"; J = json.load(open(E + "CREEKP.json"))["meshes"]; A = []; N = []
for r in J:
    n = r["name"]
    if not n.startswith("CREEKP_st"): continue
    P = np.fromfile(E + "CREEKP.bin", "f4", r["nv"] * 3, offset=int(r["off"])).reshape(-1, 3); q = P[np.random.default_rng(1).permutation(len(P))[:240]]
    M = np.fromfile(E + n + ".inst", "f4").reshape(-1, 4, 4)[:, :3].astype(float) if os.path.exists(E + n + ".inst") else np.concatenate([np.eye(3), np.array(r["at"], float)[:, None]], 1)[None]
    M = np.einsum("ij,njk->nik", load.S, M); X = np.einsum("nij,mj->nmi", M[:, :, :3], q) + M[:, None, :, 3]; g = X[..., 2] - HZ(X[..., 0].ravel(), X[..., 1].ravel()).reshape(X.shape[:2]); o = np.argsort(X[..., 2], 1)[:, :80]; h = np.ptp(X[..., 2], axis=1); lo = np.take_along_axis(g, o, 1); A.append(np.c_[X[..., 0].mean(1), X[..., 1].mean(1), X[..., 2].mean(1), h, np.median(lo, 1) / h, lo.min(1), np.percentile(lo, 90, axis=1) / h]); N += [(n, r["mat"] if "mat" in r else "")] * len(M)
A = np.concatenate(A); k = pg.inside(A[:, 0], A[:, 1], .8); A = A[k]; N = [n for n, q in zip(N, k) if q]; np.save(pg.R + "/checks/CREEK/hang.npy", A); print(len(A), "stones, underside above ground / height, percentiles 5 50 90 95 99 99.9:", np.percentile(A[:, 4], [5, 50, 90, 95, 99, 99.9]).round(2)); [print(">", t, int((A[:, 4] > t).sum())) for t in (.15, .3, .5, .8)]
for i in np.argsort(-A[:, 4])[:16]: print(N[i][0], A[i].round(3))
print("near fault 10:"); [print(N[i][0], A[i].round(3)) for i in np.where(np.hypot(A[:, 0] + 240., A[:, 1] + 88.4) < .45)[0]]
