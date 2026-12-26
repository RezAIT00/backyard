"""python flash.py film.mp4 sheet.jpg [from to]   places that look different for ONE to THREE frames only and then go back (flick.py finds edges that crawl all the time, this finds single flashes). Follows the motion. GAME"""
import sys, cv2, numpy as np
f, out = sys.argv[1:3]; A, B = (float(x) for x in sys.argv[3:5]) if len(sys.argv) > 4 else (0, 1e9); c = cv2.VideoCapture(f); W, H = 960, 540; fr = []; res = []; k = int(A * 60); c.set(cv2.CAP_PROP_POS_FRAMES, k); cv2.setNumThreads(4)
dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); gx, gy = np.meshgrid(np.arange(W, dtype=np.float32), np.arange(H, dtype=np.float32))
def warp(a, b): fl = dis.calc(a, b, None); return cv2.remap(b, gx + fl[..., 0], gy + fl[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE).astype(np.float32), np.abs(fl).max(2)
while k < B * 60:
    ok, im = c.read()
    if not ok: break
    fr.append(cv2.cvtColor(cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)); k += 1
    if len(fr) > 7: fr.pop(0)
    if len(fr) < 7: continue
    for a, m, b in ((2, 3, 4), (1, 3, 5)):      # one frame; two or three frames
        M = fr[m].astype(np.float32); p, u = warp(fr[m], fr[a]); n, v = warp(fr[m], fr[b]); d1, d2 = M - p, M - n; s = np.where(d1 * d2 > 0, np.minimum(abs(d1), abs(d2)), 0) - .7 * abs(p - n); s[np.maximum(u, v) > 20] = 0; s = cv2.blur(np.maximum(s, 0), (13, 13)); s[:8] = s[-8:] = 0; s[:, :8] = s[:, -8:] = 0
        y, x = np.unravel_index(s.argmax(), s.shape); res.append((float(s.max()), k - 4, int(x * 2), int(y * 2), b - a - 1))
res.sort(reverse=True); pick = []
for r in res:
    if all(abs(r[1] - q[1]) > 12 or abs(r[2] - q[2]) + abs(r[3] - q[3]) > 200 for q in pick): pick.append(r)
    if len(pick) == 14: break
c = cv2.VideoCapture(f); rows = []
for v, k, x, y, n in pick:
    t = []
    for q in (k - 2, k - 1, k, k + 1, k + 2):
        c.set(cv2.CAP_PROP_POS_FRAMES, q); ok, im = c.read(); im = im if ok else np.zeros((1080, 1920, 3), np.uint8); x0, y0 = min(max(0, x - 120), im.shape[1] - 240), min(max(0, y - 90), im.shape[0] - 180); t.append(im[y0:y0 + 180, x0:x0 + 240])
    t = np.hstack(t); cv2.putText(t, f"{k / 60:.2f}s ({x},{y}) {v:.0f}", (6, 18), 0, .55, (0, 255, 255), 2); rows.append(t); print(f"{k/60:.2f}s at {x},{y} strength {v:.1f}")
if rows: cv2.imwrite(out, np.vstack([np.hstack((rows + rows[-1:])[i:i + 2]) for i in range(0, len(rows), 2)]))
s = np.array([r[0] for r in res]); print(f"{k and len(s)//2} frames, typical {np.median(s):.1f}, 99 % {np.percentile(s, 99):.1f}")
