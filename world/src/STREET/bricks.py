"""C:/Python314/python.exe bricks.py   finds whole brick faces in the scanned wall pictures -> brickfaces.json: material key -> [x0, y0, x1, y1] in metres of the tile (y up). Sills, arches and chimney tops take their bricks from there"""
import cv2, numpy as np, json, os, sys; R = "C:/Backyard/"; H = os.path.dirname(os.path.abspath(__file__)); out = {}; S = []
for key, id, size in (("brick_red", "red_brick", 1.5), ("brick_old", "red_bricks_04", 3.1), ("brick_buff", "yellow_brick", 2.), ("brick_dark", "brick_wall_001", 1.07)):
    d = cv2.imread(f"{R}assets/ph/{id}/{id}_Displacement_2k.png", cv2.IMREAD_UNCHANGED).astype(np.float32); d = d if d.ndim == 2 else d[..., 0]; col = cv2.imread(f"{R}assets/ph/{id}/{id}_Diffuse_2k.jpg"); n = d.shape[0]; pm = n / size                      # pixels per metre
    d = cv2.GaussianBlur(d, (0, 0), 2); d = (d - np.percentile(d, 1)) / (np.percentile(d, 99) - np.percentile(d, 1)); big = cv2.GaussianBlur(d, (0, 0), .09 * pm); m = (d > big - .02).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((9, 9), np.uint8)); _, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=4); L = []
    for i, (x, y, w, h, a) in enumerate(st[1:], 1):
        if not (.13 * pm < w < .30 * pm and .040 * pm < h < .10 * pm) or a < .70 * w * h or x < 4 or y < 4 or x + w > n - 4 or y + h > n - 4: continue
        q = (lab[y:y + h, x:x + w] == i); r0, r1 = [np.nonzero(q.mean(1) > .85)[0][j] for j in (0, -1)] if (q.mean(1) > .85).any() else (0, 0); c0, c1 = [np.nonzero(q.mean(0) > .85)[0][j] for j in (0, -1)] if (q.mean(0) > .85).any() else (0, 0)
        if (c1 - c0) < .13 * pm or (r1 - r0) < .040 * pm: continue
        L.append([(x + c0) / pm, (n - y - r1) / pm, (x + c1) / pm, (n - y - r0) / pm]); cv2.rectangle(col, (x + c0, y + r0), (x + c1, y + r1), (0, 255, 0), 3)
    out[key] = np.round(L, 4).tolist(); w = np.array(L); print(key, len(L), "faces, mean size", (w[:, 2:] - w[:, :2]).mean(0).round(3) if len(L) else "", "min", (w[:, 2:] - w[:, :2]).min(0).round(3) if len(L) else ""); S.append(cv2.resize(col, (900, 900), interpolation=cv2.INTER_AREA))
json.dump(out, open(H + "/brickfaces.json", "w")); cv2.imwrite(R + "checks/STREET/cars/f6.jpg", np.vstack([np.hstack(S[:2]), np.hstack(S[2:])]))
