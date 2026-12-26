"""look.py STORE|HOME x y [w=1.0] [yaw=0] [pitch=55]: a piece of the pavement from geo_PATCH.npz drawn in seconds (shape and vertex colours only, low sun) -> checks/WORLD/hero/look.jpg. For edges, joints and loose bits, before an import"""
import sys, os, math, numpy as np, cv2; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + "/.."); import peek
a = sys.argv; kv = dict(q.split("=") for q in a if "=" in q); x, y = float(a[2]), float(a[3]); w = float(kv.get("w", 1.)); Z = np.load(f"{H}/geo_{a[1]}.npz", allow_pickle=True); S, N, C = [], [], []
for n in sorted({k.rsplit("|", 1)[0] for k in Z.files}):
    P, I, nn, c = Z[n + "|P"], Z[n + "|I"], Z[n + "|N"].reshape(-1, 3, 3), Z[n + "|C"]; t = P[I]; m = t.mean(1); k = (np.abs(m[:, 0] - x) < w) & (np.abs(m[:, 1] - y) < w)
    if not k.any(): continue
    b = (.20, .15, .10) if "soil" in n else (.10, .10, .10) if "road" in n or "lip" in n else (.42, .40, .36); col = np.broadcast_to(b, (k.sum(), 3, 3)).copy(); S.append(t[k]); N.append(nn[k])
    if "loose" in n and len(c): col = c.reshape(len(I), 3, -1)[k][..., :3].copy()
    C.append(col); print(n, int(k.sum()))
P, N, C = np.concatenate(S), np.concatenate(N), np.concatenate(C); ya, pi = math.radians(float(kv.get("yaw", 20))), math.radians(float(kv.get("pitch", 55))); W, Hh = 1500, 1000; o = np.full((Hh, W, 3), .4); zb = np.zeros((Hh, W)); fw = np.array([math.sin(ya) * math.cos(pi), math.cos(ya) * math.cos(pi), -math.sin(pi)]); r = np.array([math.cos(ya), -math.sin(ya), 0]); u = np.cross(r, fw); at = np.array([x, y, float(np.median(P[..., 2]))]); q = P - (at - fw * w * 1.25); d = q @ fw; F = Hh / 2 / math.tan(math.radians(22)); ok = d.min(1) > .05
s = np.stack([W / 2 + q @ r / np.maximum(d, .01) * F, Hh / 2 - q @ u / np.maximum(d, .01) * F], -1); peek.ras(s[ok], 1 / d[ok], np.zeros((int(ok.sum()), 3, 2)), C[ok].astype(float), N[ok].astype(float), np.full(int(ok.sum()), -1), zb, o, np.zeros((1, 4, 4, 3)), 4, W, Hh); cv2.imwrite(H + "/../../../../checks/WORLD/hero/look.jpg", (np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[:, :, ::-1], [1, 92])
