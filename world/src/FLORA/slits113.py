"""slits113.py [write]     STORE 113, second step: the two thin slits left. A lawn edge (G_rim) is loose blades and covers less than its rectangle: only squares count here"""
import sys, json, numpy as np, cv2; import strip113 as S, foot
from strip113 import *
X_ = [(m, M) for lv, m, X in layers() if m[0] == "G" and foot.SIZE(m) for M in X]; c = cover(X_); soil = np.isin(n, [k for k, s in enumerate(nm) if s.startswith("WORLD_ground")]); yy, xx = np.mgrid[j0:j1, i0:i1]; X, Y = x0 + (xx + .5) * st, y0 + (yy + .5) * st
new = []; r = np.random.default_rng(7)      # places measured in checks/FLORA/ue/s113/near.png
for p in np.array([(116.74, -273.11), (116.94, -273.09), (117.10, -273.02), (118.70, -273.04), (118.93, -273.01), (119.16, -272.98)]):
    M = np.eye(4); t = AN + r.integers(0, 4) * np.pi / 2; M[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]; M[:3, :3] *= 1.03; j, i = int((p[1] - y0) / st), int((p[0] - x0) / st); M[:3, 3] = (*p, float(np.nanmedian(Z[j - 4:j + 5, i - 4:i + 5])) - .004)
    assert not ((cover([("G_mown_q0", M)]) > 0) & ~soil).any(), "outside the lawn"; new.append((f"G_mown_q{r.integers(0, 2)}", M)); print(new[-1][0], M[:3, 3].round(3))
if "write" in sys.argv:
    D = f"{foot.OUT}/plant/FL_TOWN"; F = np.diag([1., -1, 1, 1]); J = json.load(open(D + "/plants.json")); w = dict(np.load(D + "/raw.npz")); by = {}; [by.setdefault(m, []).append(M) for m, M in new]
    for m, L in by.items():
        L = np.array(L); f = f"{D}/{m}.inst"; Q = F @ L @ F; Q[:, :3, 3] *= 100; open(f, "ab").write(Q.astype("f4").tobytes()); e = [p for p in J["plants"] if p["mesh"] == m][0]; e["n"] = len(foot.inst(f)); w["m_" + m] = np.concatenate([w["m_" + m], L]); print("written", m, e["n"])
    json.dump(J, open(D + "/plants.json", "w")); np.savez(D + "/raw.npz", **w)
