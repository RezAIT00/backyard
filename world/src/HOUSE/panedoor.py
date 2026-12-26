"""panedoor.py   assets/house/door_dirt_out.png: outside dirt of the back door's glass (only R is used), 1536 x 4416 for .56 x 1.61 m. The film's soft dust stays, its perfectly round drop rings and straight tube-like runs are painted new with the brushes of pane.py. The inside picture of the film (nose prints of the dog, hands) stays"""
import numpy as np, cv2, os; here = os.path.dirname(os.path.abspath(__file__))
exec(open(here + "/pane.py", encoding="utf8").read().split("# dust: the film's soft part")[0].replace("W, H = 3072, 2144; MM = W / 907.; g = np.random.default_rng(11)", "W, H = 1536, 4416; MM = W / 560.; g = np.random.default_rng(23)")); assert (W, H) == (1536, 4416)
f = cv2.imread(R_ + "scene/backyard-pov-scene/assets/DOOR/glass_out.png")[:, :, 2]; med = cv2.medianBlur(f, 71).astype(np.float32) / 255; avg = cv2.GaussianBlur(f.astype(np.float32) / 255, (0, 0), 22); yy = np.linspace(0, 1, H, dtype=np.float32)[:, None]
s = np.clip((yy - .74) / .16, 0, 1); s = s * s * (3 - 2 * s); A = cv2.GaussianBlur(med, (0, 0), 7) * (1 - s) + avg * s                      # low down: mud thrown up by the rain, a grain of tiny spots
hatch = cv2.GaussianBlur(np.random.default_rng(4).random((H, W)).astype(np.float32), (0, 0), sigmaX=1.1, sigmaY=26); hatch = (hatch - hatch.mean()) / hatch.std(); A *= (1 + .05 * hatch) * (.84 + .30 * noise(34, 9)); dots = np.zeros((H, W), np.float32); r_ = np.random.default_rng(31); patch = np.clip(noise(260, 17, 3) * 1.9 - .35, .1, 1.3)
for sg, n_, am_ in ((.7, .020, .5), (1.1, .011, .55), (1.8, .0040, .6), (3.0, .0010, .5), (5., .00016, .4)):      # mud specks of all sizes, thicker to the bottom
    m_ = (r_.random((H, W)) < n_ * s ** 1.6 * patch) * np.clip(r_.lognormal(-.5, .6, (H, W)), .1, 1.6); dots = np.maximum(dots, cv2.GaussianBlur(m_.astype(np.float32), (0, 0), sg) * 2 * np.pi * sg * sg * am_)
A = A * (1 - .45 * s) + dots * .75
edge = np.minimum(np.arange(W), W - 1 - np.arange(W))[None] / MM; A += .10 * np.exp(-edge / 5.) * (.5 + noise(40, 12)) + .16 * np.exp(-(1 - yy) * 1610 / 9.) * (.4 + noise(30, 13))      # along the rubber
B = np.zeros((H, W), np.float32); c = noise(620, 15, 3); c = np.clip((c - .32) / .4, .06, 1) * (.55 + .9 * yy ** 2)
for i in range(4200):
    x, y = g.uniform(0, W), g.uniform(0, H)
    if g.random() > c[min(int(y), H - 1), min(int(x), W - 1)]: continue
    r = np.clip(g.lognormal(-.05, .62), .32, 3.9) * MM / 2 * 1.25; blob(B, x, y, r, g.uniform(.14, .55), g.uniform(.8, 1.4) + r * .05, g.uniform(.05, .30), i + 20000, g.uniform(.86, 1.12), g.uniform(.1, .8), g.uniform(.3, .95))
    if r > 6 and g.random() < .5: blob(B, x + g.normal(0, r * .9), y + g.normal(0, r * .9), r * g.uniform(.3, .7), g.uniform(.2, .45), 1.1, .15, i + 29000)
for i in range(13):
    x, y = g.uniform(40, W - 40), g.uniform(0, H * .7); L = g.uniform(160, 1300); w = g.uniform(1.4, 3.) * MM / 2; dx = 0.; am = g.uniform(.10, .26)
    for j in range(int(L)):
        q_ = int(y + j)
        if q_ >= H - 2: break
        dx += g.normal(0, .15) - dx * .001; cx = x + dx + 3. * np.sin(j / 67 + i) + 1.2 * np.sin(j / 25 + i * 3); ww = w * (.75 + .25 * np.sin(j / 39 + i * 2)); xs = np.arange(int(cx - ww - 4), int(cx + ww + 5)); xs = xs[(xs >= 0) & (xs < W)]; d = np.abs(xs - cx); fade = min(1, j / 40) * (.35 + .65 * (j / L)); q = am * fade * (np.exp(-.5 * ((d - ww) / .9) ** 2) * (.6 + .4 * np.sin(j / 9 + i)) + .16 * (d < ww)); B[q_, xs] = np.maximum(B[q_, xs], q)
    blob(B, x + dx, y + L, w * 1.5, am * 1.1, 1.4, .3, 27000 + i, 1.15, .9, .3)
B *= .82 + .36 * noise(9, 16, 3); o = np.clip(np.maximum(A, 0) + B * .8, 0, 1); cv2.imwrite(R_ + "assets/house/door_dirt_out.png", np.dstack([np.zeros_like(o), np.zeros_like(o), o])[:, :, :] * 255); print("mean film", round(float(f.mean() / 255), 4), "new", round(float(o.mean()), 4))
z = np.clip(np.concatenate([cv2.resize((o * 255).astype(np.uint8), (420, 1208), interpolation=cv2.INTER_AREA).astype(float) * 2, (o[2000:3208, 300:1100] * 255) * 2, (o[3208:, 300:1100] * 255) * 1.5], 1), 0, 255); cv2.imwrite(R_ + "checks/HOUSE/gd.jpg", z)
