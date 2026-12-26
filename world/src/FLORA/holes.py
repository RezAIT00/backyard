"""holes.py HOME   bare soil between grass and paving: every cell of 12.5 cm of open ground with grass within 35 cm and none on it -> list and checks/FLORA/holes_HOME.png"""
import sys, glob, os, numpy as np, foot, cv2, collections
from scipy import ndimage as nd
P = sys.argv[1]; q = np.load(f"{foot.OUT}/ground_{P}.npz"); x0, y0, st = float(q["x0"]), float(q["y0"]), float(q["st"]); Z = q["z"]; nm = [str(n) for n in q["names"]]
import re; lawn = np.array([bool(re.search(r"WORLD_ground|^LAWN_|verge|_ground", n)) for n in nm] + [False]); L = lawn[q["n"]] & np.isfinite(Z)
B = (x0, x0 + st * Z.shape[1], y0, y0 + st * Z.shape[0]); C = foot.Cover(*B); own = {}
for f in glob.glob(foot.OUT + "/plant/FL_*/G_*.inst"):
    m = os.path.basename(f)[:-5]; a = foot.SIZE(m) or (.4 if "rim" in m else 0); X = foot.inst(f)
    if not a or "Test" in f: continue
    k = (X[:, 0, 3] > B[0] - 1) & (X[:, 0, 3] < B[1] + 1) & (X[:, 1, 3] > B[2] - 1) & (X[:, 1, 3] < B[3] + 1); X = X[k]
    if not len(X): continue
    i, x, y = C.cells(X, a, 3); g = (x > B[0]) & (x < B[1]) & (y > B[2]) & (y < B[3]); C.c.ravel()[i[g]] = True
h, w = C.c.shape; r = round(foot.RC / st); S = L[:h * r, :w * r]; S = S[:h * r // r * r]; S = np.pad(S, ((0, h * r - S.shape[0]), (0, w * r - S.shape[1]))).reshape(h, r, w, r).mean((1, 3)) > .8
near = nd.binary_dilation(C.c, iterations=3); hole = S & ~C.c & near; lab, n = nd.label(hole); sz = nd.sum(hole, lab, range(1, n + 1)); o = np.argsort(-sz); print(P, "grass", round(C.c.sum() * foot.RC ** 2), "m2, bare cells beside grass", round(hole.sum() * foot.RC ** 2, 1), "m2 in", n, "places")
for k in o[:22]: j, i = np.nonzero(lab == k + 1); print(f"{sz[k] * foot.RC ** 2:5.2f} m2 at {B[0] + (i.mean() + .5) * foot.RC:7.2f} {B[2] + (j.mean() + .5) * foot.RC:7.2f}")
I = np.zeros((h, w, 3), np.uint8); I[S] = (60, 90, 120); I[C.c] = (40, 130, 40); I[hole] = (40, 40, 255); cv2.imwrite(f"C:/Backyard/checks/FLORA/holes_{P}.png", cv2.resize(I[::-1], None, fx=5, fy=5, interpolation=cv2.INTER_NEAREST))
if "why" in sys.argv:
    F = foot.Ground(); own = collections.defaultdict(list)
    for f in glob.glob(foot.OUT + "/plant/FL_*/G_*.inst"): own[f.replace("\\", "/").split("/")[-2]].append(foot.inst(f)[:, :2, 3])
    from scipy.spatial import cKDTree; T = {k: cKDTree(np.concatenate(v)) for k, v in own.items()}; bl, _ = nd.label(S & ~C.c, np.ones((3, 3))); bs = np.bincount(bl.ravel()); small = [k for k in o if sz[k] <= 26][:400:40]
    for k in small: j, i = [int(v[0]) for v in np.nonzero(lab == k + 1)]; x, y = B[0] + (i + .5) * foot.RC, B[2] + (j + .5) * foot.RC; print(f"{x:.2f} {y:.2f} cells {int(sz[k])} bare piece {bs[bl[j, i]]} ground {F.name(x, y)}", sorted([(round(float(t.query((x, y))[0]), 2), n) for n, t in T.items()])[:3])
