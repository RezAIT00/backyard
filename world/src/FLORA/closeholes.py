"""closeholes.py HOME [write]     true holes in the lawn: open soil that no square of any planting covers, with grass all round. Squares are drawn with their real outline (foot.Cover rounds up and missed HOME 97). write = puts quarter squares into raw.npz and .inst of the planting around the hole"""
import sys, glob, os, re, numpy as np, cv2, foot
from scipy import ndimage as nd
P = sys.argv[1]; q = np.load(f"{foot.OUT}/ground_{P}.npz"); x0, y0, st = float(q["x0"]) - .0125, float(q["y0"]) - .0125, float(q["st"]); Z, N = q["z"], q["n"]; nm = [str(n) for n in q["names"]]; soil = np.array([bool(re.search(r"WORLD_ground|^LAWN_|verge|_ground", n)) for n in nm] + [False])[N] & np.isfinite(Z)
cov = np.zeros(Z.shape, np.uint8); own = {}
for f in glob.glob(foot.OUT + "/plant/FL_*/G_*.inst"):
    lv = os.path.basename(os.path.dirname(f)); m = os.path.basename(f)[:-5]; a = foot.SIZE(m)
    if "Test" in lv: continue
    X = foot.inst(f); p = X[:, :2, 3]; k = (p[:, 0] > x0 - 1) & (p[:, 0] < x0 + st * Z.shape[1] + 1) & (p[:, 1] > y0 - 1) & (p[:, 1] < y0 + st * Z.shape[0] + 1); X = X[k]
    if not len(X): continue
    own.setdefault(lv, []).append(X[:, :2, 3]); w, d = (a, a) if a else (.40, .22)      # edge strips: 40 x 22 cm of real blades
    c = np.array([[-w, -d], [w, -d], [w, d], [-w, d]]) / 2; R = X[:, :2, :2]; C = np.einsum("nij,kj->nki", R, c) + X[:, None, :2, 3]; [cv2.fillConvexPoly(cov, np.round((v - [x0, y0]) / st).astype(np.int32), 1) for v in C]
free = np.zeros(Z.shape, np.uint8)      # left open on purpose: tree pits and other fixed places, the foot of every trunk, big leafy plants that shade the soil
for f in glob.glob(foot.OUT + "/plant/FL_*/raw.npz"):
    if "Test" in f or "FLPLOT" in f: continue
    w_ = np.load(f); [cv2.circle(free, (int((v[0] - x0) / st), int((v[1] - y0) / st)), int((v[2] + .08) / st), 1, -1) for v in w_["fixed"] if len(w_["fixed"])]; [cv2.circle(free, (int((v[0] - x0) / st), int((v[1] - y0) / st)), int(.42 / st), 1, -1) for v in w_["T"] if len(w_["T"]) and abs(v[0]) < 200 and abs(v[1]) < 200]
for f in glob.glob(foot.OUT + "/plant/FL_*/[BHFT]_*.inst"):
    if "FLPLOT" in f: continue
    for v in foot.inst(f)[:, :3, 3]:
        if x0 < v[0] < x0 + st * Z.shape[1] and y0 < v[1] < y0 + st * Z.shape[0]: cv2.circle(free, (int((v[0] - x0) / st), int((v[1] - y0) / st)), int(.38 / st), 1, -1)
bare = soil & (cov == 0) & (free == 0); bare = nd.binary_opening(bare, np.ones((4, 4))); lab, n = nd.label(bare); ob = nd.find_objects(lab); out = []
for k, s in enumerate(ob):
    j0, j1, i0, i1 = max(0, s[0].start - 6), s[0].stop + 6, max(0, s[1].start - 6), s[1].stop + 6; B = lab[j0:j1, i0:i1] == k + 1; A = B.sum() * st * st
    if not .012 < A < .5: continue
    ring = nd.binary_dilation(B, iterations=5) & ~nd.binary_dilation(B, iterations=1); g = cov[j0:j1, i0:i1][ring].mean()
    if g < .86: continue      # beside paving or a bed: a worn edge, no hole
    j, i = np.nonzero(B); out.append((A, x0 + (i0 + i.mean() + .5) * st, y0 + (j0 + j.mean() + .5) * st, j + j0, i + i0, g))
print(P, "holes with grass all round:", len(out), " bare soil in them", round(sum(o[0] for o in out), 2), "m2"); [print(f"  {A:.3f} m2 at {x:.2f} {y:.2f}  grass round it {g:.2f}") for A, x, y, _, _, g in sorted(out, key=lambda o: -o[0])[:25]]
if "write" in sys.argv:
    from scipy.spatial import cKDTree; T = {k: cKDTree(np.concatenate(v)) for k, v in own.items()}; r = np.random.default_rng(97); add = {}
    for A, x, y, j, i, _ in out:
        lv = min(T, key=lambda k: T[k].query((x, y))[0]); u = np.c_[x0 + (i + .5) * st, y0 + (j + .5) * st]
        while len(u):      # a quarter square over the thickest part of what is still bare
            c = u[np.argmin(np.abs(u - u.mean(0)).max(1))]; t = r.integers(0, 4) * np.pi / 2; M = np.eye(4); M[:2, :2] = [[np.cos(t), -np.sin(t)], [np.sin(t), np.cos(t)]]; M[:3, :3] *= 1.03; jj, ii = int((c[1] - y0) / st), int((c[0] - x0) / st); M[:3, 3] = (*c, float(np.nanmedian(Z[max(0, jj - 4):jj + 5, max(0, ii - 4):ii + 5])) - .004); add.setdefault((lv, f"G_mown_q{r.integers(0, 2)}"), []).append(M); u = u[np.abs(u - c).max(1) > .125]
    import json; F = np.diag([1., -1, 1, 1])
    for (lv, m), L in add.items():
        L = np.array(L); D = f"{foot.OUT}/plant/{lv}"; f = f"{D}/{m}.inst"; old = foot.inst(f) if os.path.exists(f) else np.zeros((0, 4, 4)); X = F @ np.concatenate([old, L]) @ F; X[:, :3, 3] *= 100; X.astype("f4").tofile(f)
        J = json.load(open(D + "/plants.json")); e = [p for p in J["plants"] if p["mesh"] == m]; e[0].update(n=len(X)) if e else J["plants"].append(dict(mesh=m, file=m, n=len(X))); json.dump(J, open(D + "/plants.json", "w"))
        w = dict(np.load(D + "/raw.npz")); w["m_" + m] = np.concatenate([w["m_" + m], L]) if "m_" + m in w else L; np.savez(D + "/raw.npz", **w); print(lv, m, "+", len(L))
