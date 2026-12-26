"""leaves.py   (venv python) cuts scanned dead leaves, twigs and crumbs (Megascans surfaces with a mask, 2 x 2 m on 2048 px) into single flat shapes with their real outline.
-> assets/ms/_made/WORLD/leaf0|1_{b,n,orm}.png (colour drawn out past the edge) and hero/leaves.npz: P (m, middle at 0), U, I, start of each piece, kind (0 leaf 1 twig 2 crumb), length. hgeo.py bends them and lays them down (fall())."""
import cv2, numpy as np, os, glob; from scipy.spatial import Delaunay; from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
cv2.setNumThreads(1); H = os.path.dirname(os.path.abspath(__file__)); R = os.path.abspath(H + "/../../../../").replace("\\", "/"); MS = R + "/assets/ms/"; O = MS + "_made/WORLD/"; rng = np.random.default_rng(4); OUT = []
def inside(P, Q):
    a, b = P[None], np.roll(P, -1, 0)[None]; x, y = Q[:, None, 0], Q[:, None, 1]; c = (a[..., 1] > y) != (b[..., 1] > y); d = np.where(b[..., 1] == a[..., 1], 1, b[..., 1] - a[..., 1]); return ((c & (x < (b[..., 0] - a[..., 0]) * (y - a[..., 1]) / d + a[..., 0])).sum(1) % 2).astype(bool)
for k, d in enumerate(("dead_leaves_sk4lzhn_2k", "dead_leaves_sk4namn_2k")):
    rd = lambda q, m=1: cv2.imread(glob.glob(f"{MS}{d}/*_{q}.jpg")[0], m); c, o, n, ro, ao = rd("BaseColor"), rd("Opacity", 0), rd("Normal"), rd("Roughness", 0), rd("AO", 0); S = o.shape[0]; m = (o > 110).astype(np.uint8); nl, lab, st, ce = cv2.connectedComponentsWithStats(m, connectivity=4); cnt = [0, 0, 0]
    for i in range(1, nl):
        x, y, w, h, a = st[i]
        if a < 40 or x < 2 or y < 2 or x + w > S - 2 or y + h > S - 2: continue
        q = (lab[y - 1:y + h + 1, x - 1:x + w + 1] == i).astype(np.uint8); C, _ = cv2.findContours(q, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE); C = max(C, key=len); (_, (rw, rh), _) = cv2.minAreaRect(C); l, b = max(rw, rh), max(min(rw, rh), 1); hull = cv2.contourArea(cv2.convexHull(C)); sol = cv2.contourArea(C) / max(hull, 1)
        if l > 190 or cv2.contourArea(C) < 25: continue
        kind = 1 if l / b > 4.2 and l > 22 else 2 if l < 30 else 0
        if kind == 0 and (sol < .42 or a > 14000): continue                     # several leaves that lie on each other
        P = cv2.approxPolyDP(C, .9 if kind == 0 else .8, True)[:, 0].astype(float)
        if len(P) < 4: continue
        inner = np.zeros((0, 2))
        if kind == 0: g = max(9., l / 9); gx, gy = np.meshgrid(np.arange(0, w + 2, g), np.arange(0, h + 2, g)); g_ = np.c_[gx.ravel(), gy.ravel()] + rng.uniform(-.2, .2, (gx.size, 2)) * g; dt = cv2.distanceTransform(q, cv2.DIST_L2, 3); k_ = inside(P, g_); g_ = g_[k_]; inner = g_[dt[g_[:, 1].astype(int).clip(0, h + 1), g_[:, 0].astype(int).clip(0, w + 1)] > g * .45]
        if kind == 1:                                                            # a twig is round: points along its middle, as high as it is thick
            yx_ = np.stack(np.nonzero(q), 1)[:, ::-1].astype(float); c0 = yx_.mean(0); e_ = np.linalg.svd(yx_ - c0, full_matrices=False)[2]; t_ = (yx_ - c0) @ e_[0]; bn = np.floor((t_ - t_.min()) / max(6., l / 9)).astype(int); inner = np.stack([yx_[bn == j].mean(0) for j in range(1, bn.max()) if (bn == j).sum() > 3] or [c0]); inner = inner[inside(P, inner)]
        dt = cv2.distanceTransform(q, cv2.DIST_L2, 3); V = np.concatenate([P, inner]); up = np.r_[np.zeros(len(P)), dt[inner[:, 1].astype(int).clip(0, h + 1), inner[:, 0].astype(int).clip(0, w + 1)] * 1.5 * 2. / S if kind == 1 else np.zeros(len(inner))]; T = Delaunay(V).simplices; T = T[inside(P, V[T].mean(1))]; e = V[T]; a_, b_ = e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]; A = a_[:, 0] * b_[:, 1] - a_[:, 1] * b_[:, 0]; T, A = T[abs(A) > .5], A[abs(A) > .5]; T = np.where((A > 0)[:, None], T[:, ::-1], T)      # picture y goes down: front is up after the turn
        if len(T) < 2 or abs(abs(A).sum() / 2 - cv2.contourArea(P.astype(np.float32))) > .12 * a + 6: continue
        nb = connected_components(coo_matrix((np.ones(3 * len(T)), (T.ravel(), T[:, [1, 2, 0]].ravel())), (len(V), len(V))), directed=False)[1]; T = T[nb[T[:, 0]] == np.bincount(nb[T[:, 0]]).argmax()]      # only the biggest part, no loose splinters
        used, T = np.unique(T, return_inverse=True); V = V[used]; up = up[used]; T = T.reshape(-1, 3); X = V + [x - 1, y - 1] + .5; mid = (V.min(0) + V.max(0)) / 2; ax = np.linalg.svd(V - V.mean(0), full_matrices=False)[2][0]; Q = (V - mid) * [1, -1] * 2. / S; ax = ax * [1, -1]; Q = Q @ np.array([[ax[0], -ax[1]], [ax[1], ax[0]]])      # long axis along x, metres
        OUT.append((np.c_[Q, up], np.c_[X[:, 0] / S, 1 - X[:, 1] / S], T, kind, l * 2. / S, k)); cnt[kind] += 1
    bad = cv2.erode(m, np.ones((3, 3), np.uint8)) == 0; _, L = cv2.distanceTransformWithLabels(bad.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); yx = np.zeros((L.max() + 1, 2), int); g = np.nonzero(~bad); yx[L[g]] = np.stack(g, 1); f = yx[L]; s = lambda im: im[f[..., 0], f[..., 1]]
    n = s(n).copy(); n[..., 1] = 255 - n[..., 1]; cv2.imwrite(f"{O}leaf{k}_b.png", s(c)); cv2.imwrite(f"{O}leaf{k}_n.png", n); g = s(ro); cv2.imwrite(f"{O}leaf{k}_orm.png", np.dstack([0 * g, g, s(ao)])); print(d, "leaves, twigs, crumbs", cnt, "mean colour RGB", c[m > 0].mean(0)[::-1].round())
z = lambda j, t=float: np.concatenate([np.asarray(q[j], t).reshape(len(q[j]), -1) for q in OUT]); np.savez_compressed(H + "/leaves.npz", P=z(0), U=z(1), I=z(2, int), ps=np.r_[0, np.cumsum([len(q[0]) for q in OUT])], ts=np.r_[0, np.cumsum([len(q[2]) for q in OUT])], kind=[q[3] for q in OUT], len=[q[4] for q in OUT], pic=[q[5] for q in OUT])
print(len(OUT), "shapes, triangles each", np.median([len(q[2]) for q in OUT]), "at most", max(len(q[2]) for q in OUT), "length mm", np.percentile([q[4] * 1e3 for q in OUT if q[3] == 0], [5, 50, 95]).round())
if os.environ.get("SHOW"):                                                    # sheet of the shapes to look at
    B = [cv2.imread(f"{O}leaf{k}_b.png") for k in (0, 1)]; sh = np.full((900, 1500, 3), 150, np.uint8); pick = [i for i, q in enumerate(OUT) if q[3] == 0][:60] + [i for i, q in enumerate(OUT) if q[3]][:60]
    for j, i in enumerate(pick):
        Q, U, T, *_ , k = OUT[i]; cx, cy = 60 + 100 * (j % 15), 60 + 110 * (j // 15)
        for t in T:
            a = (Q[t][:, :2] * [620, -620] + [cx, cy]).astype(np.float32); u = (np.c_[U[t][:, 0], 1 - U[t][:, 1]] * 2048).astype(np.float32); x0, y0 = np.floor(a.min(0)).astype(int); x1, y1 = np.ceil(a.max(0)).astype(int) + 1; M = cv2.getAffineTransform(u, a - np.float32([x0, y0])); p = cv2.warpAffine(B[k], M, (int(x1 - x0), int(y1 - y0)), flags=1, borderMode=1); mk = np.zeros(p.shape[:2], np.uint8); cv2.fillConvexPoly(mk, np.round(a - [x0, y0]).astype(np.int32), 1); s = sh[y0:y1, x0:x1]; p = p[:s.shape[0], :s.shape[1]]; s[mk[:s.shape[0], :s.shape[1]] > 0] = p[mk[:s.shape[0], :s.shape[1]] > 0]
    cv2.imwrite(R + "/checks/WORLD/hero/leafcut.jpg", sh)
