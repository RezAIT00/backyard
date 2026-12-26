"""printed wall map of the walk (from world/plan.py) for the hall, and its paper texture. python art.py -> assets/house/map.png"""
import sys, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = "C:/Backyard/"; sys.path.insert(0, R + "world"); import plan as P
W, H = 1600, 1200; x0, x1, y1 = -340, 390, 205; k = W / (x1 - x0); y0 = y1 - H / k; X, Y = np.meshgrid(np.linspace(x0, x1, W), np.linspace(y1, y0, H)); rng = np.random.default_rng(4)
z = np.asarray(P.base(X, Y), float); rgb = np.ones((H, W, 3)) * (.905, .875, .775); wood = P.ss(-60, -110, X + 18 * np.sin(Y / 31)) * .9; n = np.asarray(P.noise(X, Y, 9)) * .5 + .5
def mix(m, c): rgb[:] = rgb * (1 - m[..., None]) + np.array(c) * m[..., None]
mix(wood * .55, (.62, .70, .50)); mix(wood * (n > .62) * .35, (.42, .54, .36)); g = np.hypot(*np.gradient(z)); f = np.abs((z / .5 + .5) % 1 - .5) * .5; mix(np.clip(1 - f / np.maximum(g * 1.1, 1e-4), 0, 1) * .42, (.66, .45, .28))
px = lambda l: [((x - x0) * k, (y1 - y) * k) for x, y in l]; S = 2; im = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype("uint8")).resize((W * S, H * S), Image.BICUBIC); d = ImageDraw.Draw(im); up = lambda l: [(a * S, b * S) for a, b in px(l)]
def line(l, w, c): q = up(l); d.line(q, fill=c, width=int(w * k * S), joint="curve"); [d.ellipse((a - w * k * S / 2, b - w * k * S / 2, a + w * k * S / 2, b + w * k * S / 2), fill=c) for a, b in (q[0], q[-1])]
line(P.CREEK, 6, (86, 138, 160)); c, r = P.POND["c"], P.POND["r"]; a, b = up([(c[0] - r[0], c[1] + r[1]), (c[0] + r[0], c[1] - r[1])]); d.ellipse((*a, *b), fill=(118, 166, 184), outline=(70, 118, 140), width=5); line(P.OUTLET, 3, (86, 138, 160))
for r in P.ROADS.values(): line(r["line"], r["w"] + 5, (92, 78, 62))
for r in P.ROADS.values(): line(r["line"], r["w"] + 2, (246, 236, 208))
q = up(P.PATH)
for i in range(0, len(q) - 2, 4): d.line(q[i:i + 3], fill=(120, 62, 40), width=5)
u = np.random.default_rng(9)
for n_, r in P.ROADS.items():
    L = P.length(r["line"])
    for s in np.arange(14, L - 14, 22):
        for sd in (-1, 1):
            if u.random() < .2: continue
            p = P.at(n_, s, sd * (r["w"] / 2 + 17 + u.uniform(-1, 2)))[:2]; a, b = up([p])[0]; w = u.uniform(5, 7) * k * S * .8; h = w * .72; d.rectangle((a - w, b - h, a + w, b + h), fill=(168, 92, 70) if abs(p[0]) > 12 or abs(p[1] + 5) > 12 else (52, 74, 92))
a, b = up([(0, -4.7)])[0]; d.ellipse((a - 40, b - 40, a + 40, b + 40), outline=(170, 40, 30), width=7); F = lambda s: ImageFont.truetype("C:/Windows/Fonts/georgiai.ttf", s)
for t, p, s in (("Mill Pond", (P.POND["c"][0] - 24, P.POND["c"][1] + 30), 52), ("the creek", (-334, 40), 46), ("Old Wood", (-160, -70), 60), ("the Green", (124, -214), 46), ("home", (-10, 34), 44)): d.text(up([p])[0], t, font=F(s), fill=(60, 48, 38))
d.rectangle((28, 28, W * S - 28, H * S - 28), outline=(92, 78, 62), width=8); d.rectangle((44, 44, W * S - 44, H * S - 44), outline=(92, 78, 62), width=2); im = im.resize((W, H), Image.LANCZOS); a = np.asarray(im, float) / 255; m = 70; p = np.ones((H + 2 * m, W + 2 * m, 3)) * (.925, .90, .82); p[m:-m, m:-m] = a
h, w = p.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; e = np.minimum.reduce([xx, yy, w - xx, h - yy]) / 220.; p *= (1 - .10 * np.exp(-e * 2.2))[..., None] * (1, .985, .95); p += rng.normal(0, .010, (h, w, 1)); 
for fx in (.25, .5, .75): p *= (1 - .06 * np.exp(-((xx / w - fx) / .0016) ** 2))[..., None]
p *= (1 - .06 * np.exp(-((yy / h - .5) / .002) ** 2))[..., None]; Image.fromarray((np.clip(p, 0, 1) * 255).astype("uint8")).resize((2048, 1536), Image.LANCZOS).save(R + "assets/house/map.png"); print("map", w / h)
