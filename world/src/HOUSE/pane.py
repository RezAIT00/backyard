"""pane.py   assets/house/pane_dirt.png: dirt of the windows, 3072 x 2144 for .907 x .63 m (0.3 mm a pixel). R dust, G smears and finger marks, B dried drops and runs. Same strengths as the film's picture (its soft dust and smears are kept); its drops were perfect rings, its specks plus signs, its finger marks pills"""
import numpy as np, cv2
R_ = "C:/Backyard/"; W, H = 3072, 2144; MM = W / 907.; g = np.random.default_rng(11)
f = cv2.imread(R_ + "scene/backyard-pov-scene/assets/SHELL/glass_dirt.png")[:, :, ::-1].astype(np.float32) / 255; f = cv2.resize(f, (W, H), interpolation=cv2.INTER_AREA)
def noise(cell, seed, oct=4):
    r = np.random.default_rng(seed); a = np.zeros((H, W), np.float32); k = 1.
    for _ in range(oct): h, w = int(H / cell) + 3, int(W / cell) + 3; a += k * cv2.resize(r.random((h, w)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); k *= .55; cell = max(cell / 2, 1.5)
    a -= a.min(); return a / a.max()
def blob(im, x, y, r, amp, rim, fill, seed, squash=1., low=.5, broken=.6):
    """dried drop: wobbly outline, rim heavier at the lower edge and broken in places, a hint of film inside"""
    q = np.random.default_rng(seed); n = int(r * 1.7) + 4; x0, y0 = int(x), int(y)
    if x0 < n or y0 < n or x0 >= W - n or y0 >= H - n: return
    Y, X = np.mgrid[-n:n + 1, -n:n + 1].astype(np.float32); X = (X - (x - x0)) * squash; Y = Y - (y - y0); d = np.hypot(X, Y); t = np.arctan2(Y, X); o = 1. + sum(q.normal(0, .13 / k) * np.cos(k * t + q.uniform(0, 6.28)) for k in (2, 3, 4, 5, 7)); s = d / np.maximum(o * r, .5); w = max(rim, .9) / r
    ring = np.exp(-.5 * ((s - 1 + w) / w) ** 2) * (1 + low * np.sin(t)) * np.clip(1 - broken * (.5 + .5 * np.cos(t * q.integers(1, 4) + q.uniform(0, 6.28)) + .35 * np.cos(5 * t + q.uniform(0, 6.28))), 0, 1); a = amp * (np.clip(ring, 0, 1.3) + fill * np.clip((1.02 - s) / .1, 0, 1)); z = im[y0 - n:y0 + n + 1, x0 - n:x0 + n + 1]; np.maximum(z, a, out=z)
# dust: the film's soft part, specks and fibres
R = cv2.GaussianBlur(cv2.medianBlur((f[:, :, 0] * 255).astype(np.uint8), 41).astype(np.float32) / 255, (0, 0), 9); R *= .86 + .28 * noise(26, 1); R *= .93 + .14 * noise(5, 2, 2); S = np.zeros((H, W), np.float32); c = noise(420, 3)
for i in range(5200):
    x, y = g.uniform(8, W - 8), g.uniform(8, H - 8)
    if g.random() > .25 + .75 * c[int(y), int(x)]: continue
    r = min(g.lognormal(-.15, .5), 3.2); n = int(r * 2.5) + 2; x0, y0 = int(x), int(y); Y, X = np.mgrid[-n:n + 1, -n:n + 1]; a = g.uniform(0, 3.14); u, v = X * np.cos(a) + Y * np.sin(a), -X * np.sin(a) + Y * np.cos(a); q = g.uniform(.15, .75) * np.exp(-.5 * ((u / r) ** 2 + (v / (r * g.uniform(.45, 1))) ** 2)); z = S[y0 - n:y0 + n + 1, x0 - n:x0 + n + 1]
    if z.shape == q.shape: np.maximum(z, q, out=z)
B4 = np.zeros((H * 2, W * 2), np.uint8)
for i in range(26):
    p = np.array([g.uniform(60, W - 60), g.uniform(60, H - 60)]); a = g.uniform(0, 6.28); k = g.normal(0, .035); L = [p]
    for j in range(int(g.uniform(12, 34))): a += k + g.normal(0, .06); p = p + np.array([np.cos(a), np.sin(a)]) * 1.1; L.append(p)
    cv2.polylines(B4, [np.round(np.array(L) * 2 * 16).astype(np.int32)], False, int(g.uniform(55, 120)), 1, cv2.LINE_AA, 4)
R = np.clip(np.maximum(R, S) + cv2.resize(B4, (W, H), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, 0, 1)
# smears: the film's clouds, broken up by wiping; two groups of real finger marks
G = cv2.GaussianBlur(cv2.medianBlur((f[:, :, 1] * 255).astype(np.uint8), 61).astype(np.float32) / 255, (0, 0), 12); st = cv2.resize(g.random((H // 3, 60)).astype(np.float32), (W, H), interpolation=cv2.INTER_CUBIC); M = cv2.getRotationMatrix2D((W / 2, H / 2), 24, 1.35); st = cv2.warpAffine(st, M, (W, H), borderMode=cv2.BORDER_REFLECT); G *= .45 + .9 * np.clip(st, 0, 1)
F_ = cv2.imread(R_ + "assets/acg/Fingerprints003/Fingerprints003_2K-JPG_Opacity.jpg", 0).astype(np.float32) / 255; F_ = cv2.resize(F_, (410, 410), interpolation=cv2.INTER_AREA)      # a finger tip = 16 mm
for x, y, a, sx, sy, k in ((1450, 1930, 12, 95, 60, .75), (2360, 1240, -31, 60, 80, .5)):
    q = np.zeros((H, W), np.float32); m = cv2.warpAffine(F_, cv2.getRotationMatrix2D((205, 205), a, 1), (410, 410)); q[y - 205:y + 205, x - 205:x + 205] = m; Y, X = np.mgrid[0:H, 0:W]; G = np.maximum(G, k * q * np.exp(-.5 * (((X - x) / sx) ** 2 + ((Y - y) / sy) ** 2)))
# drops outside: clusters where rain hit, many small ones, few big ones
B = np.zeros((H, W), np.float32); c = noise(700, 5, 3); c = np.clip((c - .3) / .45, .08, 1)
for i in range(2600):
    x, y = g.uniform(0, W), g.uniform(0, H)
    if g.random() > c[min(int(y), H - 1), min(int(x), W - 1)]: continue
    r = np.clip(g.lognormal(.05, .62), .32, 4.2) * MM / 2 * 1.25; blob(B, x, y, r, g.uniform(.16, .62), g.uniform(.8, 1.5) + r * .05, g.uniform(.05, .32), i, g.uniform(.86, 1.12), g.uniform(.1, .8), g.uniform(.3, .95))
    if r > 7 and g.random() < .5: blob(B, x + g.normal(0, r * .9), y + g.normal(0, r * .9), r * g.uniform(.3, .7), g.uniform(.2, .5), 1.1, .15, i + 9000)
for i in range(11):                                                              # runs: a drop that slid down, clear in the middle, both rims dried, ends in a heavier foot
    x, y = g.uniform(60, W - 60), g.uniform(0, H * .55); L = g.uniform(140, 900); w = g.uniform(1.6, 3.4) * MM / 2; dx = 0.; am = g.uniform(.10, .27)
    for j in range(int(L)):
        yy = int(y + j)
        if yy >= H - 2: break
        dx += g.normal(0, .16) - dx * .001; cx = x + dx + 3.4 * np.sin(j / 61 + i) + 1.3 * np.sin(j / 23 + i * 3); ww = w * (.75 + .25 * np.sin(j / 37 + i * 2)); xs = np.arange(int(cx - ww - 4), int(cx + ww + 5)); xs = xs[(xs >= 0) & (xs < W)]; d = np.abs(xs - cx); fade = min(1, j / 40) * (.35 + .65 * (j / L)); q = am * fade * (np.exp(-.5 * ((d - ww) / .9) ** 2) * (.6 + .4 * np.sin(j / 9 + i)) + .16 * (d < ww)); B[yy, xs] = np.maximum(B[yy, xs], q)
    blob(B, x + dx, y + L, w * 1.5, am * 1.1, 1.4, .3, 7000 + i, 1.15, .9, .3)
B *= .82 + .36 * noise(9, 6, 3)
if __name__ == "__main__":
    import os
    o = np.clip(np.stack([B, G, R], 2), 0, 1); cv2.imwrite(R_ + "assets/house/pane_dirt.png", (o * 255 + .5).astype(np.uint8)); print("mean new", R.mean().round(4), G.mean().round(4), B.mean().round(4), "film", f.reshape(-1, 3).mean(0).round(4))
    v = np.zeros((1080, 1920, 3), np.float32) + (.10, .12, .10); z = o[300:1380, 500:2420]; a = np.clip(z[:, :, 2] * .055 + z[:, :, 1] * .05 + z[:, :, 0] * .09 + .0025, 0, .65)[:, :, None]; v = v * (1 - a) + a * np.array((2.2, 2.5, 2.7)); cv2.imwrite(R_ + "checks/HOUSE/pane.jpg", (np.clip(v, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8), [1, 92])
