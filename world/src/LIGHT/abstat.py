"""abstat.py FILM SETS.json [EYE.csv]   per pass of walk_ab.py: how much does the picture flicker and how dotted are its edges?
 jump  = flick.py's measure (spots that go back and forth although the motion is followed), 99.9th percentile and mean of the worst spot per frame
 dots  = energy of the finest checkerboard (2x2 +-) against the energy of ordinary fine detail (1 px steps), in per cent. A clean edge has little of it. LIGHT"""
import sys, cv2, json, numpy as np, csv
f, s = sys.argv[1:3]; S = json.load(open(s)) if s.endswith(".json") else None; c = cv2.VideoCapture(f); N = int(c.get(7)); W, H = 960, 540
if S is None: k = float(s); S = [[f"{i*k:.0f} s", i * k, (i + 1) * k] for i in range(int(N / 60 / k + .99))]
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def warp(a, b, im): fl = dis.calc(a, b, None); return cv2.remap(im, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR), np.abs(fl).max(2)
fr = []; k = 0; rows = {x[0]: [] for x in S}
while True:
    ok, im = c.read()
    if not ok: break
    t = k / 60; k += 1; g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY); fr.append(cv2.resize(g, (W, H), interpolation=cv2.INTER_AREA)); fr = fr[-5:]
    p = [x[0] for x in S if x[1] + .35 <= t < x[2]]
    if len(fr) < 5 or k % 3 or not p: continue
    G = g.astype(np.float32); d = (G[1:, 1:] - G[1:, :-1] - G[:-1, 1:] + G[:-1, :-1]) / 2; e = np.abs(d); gh = np.abs(G[1:, 1:] - G[1:, :-1]); gv = np.abs(G[1:, 1:] - G[:-1, 1:]); ed = (gh + gv) > 25
    m = fr[2]; w = []; mv = 0
    for j in (0, 1, 3, 4): x, a = warp(m, fr[j], fr[j]); w.append(x.astype(np.float32)); mv = np.maximum(mv, a)
    q = [w[0], w[1], m.astype(np.float32), w[2], w[3]]; u = [q[i + 1] - q[i] for i in range(4)]; z = np.minimum.reduce([np.maximum(0, -u[i] * u[i + 1]) for i in range(3)]) ** .5; z[mv > 14] = 0; z = cv2.blur(z, (7, 7))
    rows[p[0]].append((z.max(), np.percentile(z, 99.9), z.mean(), 100 * e[ed].sum() / max((gh + gv)[ed].sum(), 1), 100 * ed.mean(), np.median(mv)))
print(f"{'pass':12s} frames  worst spot  99.9%   mean   dots%  edges%  motion px")
for n, r in rows.items():
    if r: a = np.array(r); print(f"{n:12s} {len(r):5d}   {np.median(a[:,0]):7.1f}   {a[:,1].mean():6.2f}  {a[:,2].mean():6.3f}  {a[:,3].mean():5.1f}   {a[:,4].mean():5.1f}   {a[:,5].mean():5.1f}")
