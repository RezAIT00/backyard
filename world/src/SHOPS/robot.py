"""robot.py: floor plan of the shop with its collision boxes, way widths and a tour for the walking robot.
python robot.py -> checks/SHOPS/plan.png, robot.json (film metres). Then MAP=/Game/Maps/Test_HERO_STORE WALKPATH=robot.json ./walk.sh check"""
import json, os, heapq
import numpy as np
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)); B = json.load(open(D + "/tex/GROCER_boxes.json")); J = json.load(open(D + "/../TOWN/shells.json", encoding="utf-8"))["grocer"]; W = np.array(J["matrix_uvw_to_film"])
S = 50; U, V = 13.1, 12.0; nu, nv = int(U * S), int(V * S); solid = np.zeros((nv, nu), bool)
def rc(a, c, e, f): solid[max(0, int(c * S)):max(0, int(f * S)), max(0, int(a * S)):max(0, int(e * S))] = True
[rc(l[0], l[1], h[0], h[1]) for l, h in B]
PV = 10.2
for r in ((0, 0, .3, V), (12.78, 0, U, V), (0, 0, 5.774, .24), (8.714, 0, U, .24), (0, PV, 9.36, PV + .11), (10.26, PV, U, PV + .11), (0, 11.4, U, V)): rc(*r)
for a, b in (((5.774, .12), (6.724, 1.37)), ((7.764, 1.37), (8.714, .12))):      # slanted glass beside the door
    for t in np.linspace(0, 1, 80): x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t; rc(x - .04, y - .04, x + .04, y + .04)
# distance to the next solid thing (exact enough: grow in steps of 1 cell with a disk)
ys, xs = np.nonzero(solid & ~(np.roll(solid, 1, 0) & np.roll(solid, -1, 0) & np.roll(solid, 1, 1) & np.roll(solid, -1, 1))); d = np.full((nv // 2, nu // 2), 9., np.float32); K = 40; oy, ox = np.mgrid[-K:K + 1, -K:K + 1]; disk = (np.hypot(oy, ox) * 2 / S).astype(np.float32); e = {(int(y) // 2, int(x) // 2) for y, x in zip(ys, xs)}
for y, x in e: y0, y1, x0, x1 = max(0, y - K), min(d.shape[0], y + K + 1), max(0, x - K), min(d.shape[1], x + K + 1); np.minimum(d[y0:y1, x0:x1], disk[y0 - y + K:y1 - y + K, x0 - x + K:x1 - x + K], out=d[y0:y1, x0:x1])
d[solid[::2, ::2][:d.shape[0], :d.shape[1]]] = 0
STOPS = [(7.24, -1.0), (7.24, 2.0), (7.24, 4.0), (7.24, 9.0), (9.2, 9.0), (9.2, 4.6), (9.4, 2.2), (7.24, 2.3), (5.3, 2.3), (5.3, 8.8), (3.35, 8.8), (3.35, 2.4), (1.95, 2.3), (1.9, 6.2), (3.35, 6.5), (3.35, 9.0), (9.4, 9.05), (9.4, 9.5), (10.9, 9.5), (11.3, 5.6), (11.3, 8.6), (9.81, 9.6), (9.81, 10.4), (9.81, 9.6), (9.4, 9.05), (7.24, 9.0), (7.24, .3)]
def way(a, b):
    f = lambda p: (int(round(p[1] * S / 2)), int(round(p[0] * S / 2))); s, g = f(a), f(b); best = {s: 0}; prev = {}; h = [(0, s)]
    while h:
        c, p = heapq.heappop(h)
        if p == g: break
        if c > best[p]: continue
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                q = (p[0] + dy, p[1] + dx)
                if (dy or dx) and 0 <= q[0] < d.shape[0] and 0 <= q[1] < d.shape[1] and d[q] > .24:
                    n = c + (dy * dy + dx * dx) ** .5 * (1 + 4 * max(0, .6 - d[q]))
                    if n < best.get(q, 1e9): best[q] = n; prev[q] = p; heapq.heappush(h, (n, q))
    if g not in best: print("NO WAY", a, "->", b); return []
    o = [g]
    while o[-1] != s: o.append(prev[o[-1]])
    return [(x * 2 / S, y * 2 / S) for y, x in o[::-1]]
STOPS[0] = (7.24, .3); P = []; w = {}
for a, b in zip(STOPS, STOPS[1:]):
    r = way(a, b); P += r[::8] + r[-1:]
    if r: k = min(r, key=lambda p: d[int(p[1] * S / 2), int(p[0] * S / 2)]); w[a, b] = 2 * d[int(k[1] * S / 2), int(k[0] * S / 2)]; print(f"{a} -> {b}: narrowest {w[a, b]:.2f} m at u {k[0]:.2f} v {k[1]:.2f}")
P = [(7.24, -1.2)] + P + [(7.24, -1.2)]; F = [[round(float(x), 3) for x in (W @ np.array([u, v, 0, 1]))[:3]] for u, v in P]; json.dump({"path": F}, open(D + "/robot.json", "w"))
im = np.zeros((nv, nu, 3), np.uint8); im[...] = 235; dd = np.zeros((nv, nu), np.float32); q = np.kron(d, np.ones((2, 2), np.float32)); dd[:q.shape[0], :q.shape[1]] = q; im[dd < .4] = (255, 200, 150); im[dd < .24] = (240, 130, 110); im[solid] = (70, 70, 75); I = Image.fromarray(im[::-1].copy()).resize((nu * 2, nv * 2)); g = ImageDraw.Draw(I); g.line([(u * S * 2, (V - v) * S * 2) for u, v in P], fill=(30, 90, 220), width=3); I.save(D + "/../../../checks/SHOPS/plan.png"); print(len(F), "points")
