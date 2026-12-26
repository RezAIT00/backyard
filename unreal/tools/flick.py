"""where does a picture flicker although the camera only moves on? follows the motion, then looks for spots that jump back and forth"""
import sys, cv2, numpy as np
f, out = sys.argv[1:3]; c = cv2.VideoCapture(f); W, H = 960, 540; fr = []; res = []; k = 0
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def warp(a, b, img):      # img (time of b) brought to a
    fl = dis.calc(a, b, None); return cv2.remap(img, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR), np.abs(fl).max(2)
while True:
    ok, im = c.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY); fr.append(g); k += 1
    if len(fr) > 5: fr.pop(0)
    if len(fr) == 5 and k % 3 == 0:
        m = fr[2]; w = []; mv = 0
        for j in (0, 1, 3, 4): x, a = warp(m, fr[j], fr[j]); w.append(x.astype(np.float32)); mv = np.maximum(mv, a)
        s = [w[0], w[1], m.astype(np.float32), w[2], w[3]]; d = [s[i + 1] - s[i] for i in range(4)]
        z = np.minimum.reduce([np.maximum(0, -d[i] * d[i + 1]) for i in range(3)]) ** .5; z[mv > 14] = 0; z = cv2.blur(z, (7, 7)); y, x = np.unravel_index(z.argmax(), z.shape); res.append((float(z.max()), k, int(x * 2), int(y * 2)))
res.sort(reverse=True); pick = []
for r in res:
    if all(abs(r[1] - p[1]) > 25 or abs(r[2] - p[2]) + abs(r[3] - p[3]) > 160 for p in pick): pick.append(r)
    if len(pick) == 12: break
c = cv2.VideoCapture(f); rows = []
for v, k, x, y in pick:
    t = []
    for q in (k - 4, k - 3, k - 2):
        c.set(cv2.CAP_PROP_POS_FRAMES, q); ok, im = c.read(); x0, y0 = min(max(0, x - 160), 1600), min(max(0, y - 120), 840); t.append(im[y0:y0 + 240, x0:x0 + 320])
    t = np.hstack(t); cv2.putText(t, f"{k / 60:.1f}s ({x},{y}) {v:.0f}", (6, 20), 0, .6, (0, 255, 255), 2); rows.append(t); print(f"{k/60:.1f}s at {x},{y} strength {v:.1f}")
cv2.imwrite(out, np.vstack([np.hstack(rows[i:i + 2]) for i in range(0, len(rows) - 1, 2)]))
