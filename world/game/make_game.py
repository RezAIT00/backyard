"""plan.py -> what the game needs to know about the walk: world/game/loop.json and the picture of the map, world/game/map.png.   python world/game/make_game.py"""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); import plan
from PIL import Image, ImageDraw, ImageFont, ImageFilter
P = np.array(plan.LOOP, float); cs = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; q = np.arange(0, cs[-1], .5); q = np.r_[q, cs[-1]]; x, y = np.interp(q, cs, P[:, 0]), np.interp(q, cs, P[:, 1]); z = plan.z(x, y)
def way(a, b):
    d = {n: float(plan.dist(plan.ROADS[k]["line"], a, b)[0]) - plan.ROADS[k]["w"] / 2 - plan.ROADS[k]["walk"] for k, n in ((plan.HOME, "Home Street"), (plan.MILL, "Mill Road"), (plan.MAIN, "Main Street"), (plan.SIDE, "Side Street"), (plan.REAR, "Back Lane"))}; p = float(plan.dist(plan.PATH, a, b)[0]) - 1.0
    if math.hypot(a - 1.2, b + 10) < 4.5: return "Home"
    k = min(d, key=d.get); return "Creek path" if p < d[k] else k
S = plan.SQUARE; places = [("Home, armchair", (-1.75, -3.45), 82), ("Back yard", (0, 2.2), 95), ("Front of the house", (1.2, -13.0), 0), ("Mill Road", (268, -35), -65), ("Main Street", (228, -263), 187), ("The square", ((S["x"][0] + S["x"][1]) / 2, S["y"][0] - 1.0), 90), ("Stone bridge", (-40, -297), 180), ("Creek path", (-196, -176), 105), ("Wooden bridge", (-229, -101), 125), ("Mill pond", (-176, 122), 120), ("Back Lane", (-85.6, 47), -90)]
def snap(n, p, w):      # onto the walk itself, looking along it (except where there is something better to look at)
    if n in ("Home, armchair", "Back yard"): return n, p, w
    i = int(np.argmin(np.hypot(np.asarray(x) - p[0], np.asarray(y) - p[1]))); k = min(i + 8, len(x) - 1); return n, (float(x[i]), float(y[i])), w if n in ("The square", "Mill pond", "Front of the house") else round(math.degrees(math.atan2(y[k] - y[i], x[k] - x[i])))
places = [snap(*p) for p in places]; B = (-345, -420, 345, 262); json.dump(dict(loop=[[round(float(a), 3), round(float(b), 3), round(float(c), 3)] for a, b, c in zip(x, y, z)], way=[way(a, b) for a, b in zip(x, y)], map=B, places=[dict(name=n, pos=[round(p[0], 2), round(p[1], 2), round(float(plan.z(*p)) if n != "Home, armchair" else 0, 2)], yaw=w) for n, p, w in places]), open(os.path.join(H, "loop.json"), "w"))
# ---------- the map, drawn like a printed walking map, 3 x oversampled
K = 3; SC = 2.0; W, Ht = int((B[2] - B[0]) * SC * K), int((B[3] - B[1]) * SC * K); s = SC * K; xy = lambda a, b: ((a - B[0]) * s, (B[3] - b) * s); X, Y = np.meshgrid(np.linspace(B[0], B[2], W // 6), np.linspace(B[3], B[1], Ht // 6)); Z = plan.z(X, Y)
gy, gx = np.gradient(Z, (B[3] - B[1]) / Z.shape[0]); sh = np.clip(1 + (gx * .7 + gy * .7) * .9, .86, 1.08)[..., None]; pap = np.array([236, 230, 212.]); wood = np.array([206, 214, 182.]); f = plan.ss(-60, -120, X) * 1.0; f = np.maximum(f, plan.ss(300, 335, X) * .7); f = np.maximum(f, plan.ss(95, 150, Y) * .8); f = np.maximum(f, plan.ss(-312, -350, Y) * .8); c = (pap * (1 - f[..., None]) + wood * f[..., None]) * sh
im = Image.fromarray(np.clip(c, 0, 255).astype("uint8")).resize((W, Ht), Image.BICUBIC); D = ImageDraw.Draw(im, "RGBA")
for lv in range(-9, 14):                                                                       # contour lines, 1 m
    m = (np.diff(np.sign(Z - lv - .5), axis=0)[:, :-1] != 0) | (np.diff(np.sign(Z - lv - .5), axis=1)[:-1] != 0)
    for j, i in zip(*np.nonzero(m)): D.ellipse([i * 6, j * 6, i * 6 + 3, j * 6 + 3], fill=(150, 130, 95, 34))
def line(l, w, col): p = [xy(*a) for a in l]; D.line(p, fill=col, width=int(w * s), joint="curve"); [D.ellipse([u - w * s / 2, v - w * s / 2, u + w * s / 2, v + w * s / 2], fill=col) for u, v in p]
line(plan.CREEK, 6.5, (150, 178, 190)); (cx, cy), (rx, ry) = plan.POND["c"], plan.POND["r"]; D.ellipse([*xy(cx - rx, cy + ry), *xy(cx + rx, cy - ry)], fill=(150, 178, 190)); line([(cx + rx * -.5, cy - ry * .9), (-250, 125)], 3, (150, 178, 190))
D.rectangle([*xy(S["x"][0], S["y"][1]), *xy(S["x"][1], S["y"][0])], fill=(190, 206, 160))
for r in plan.ROADS.values(): line(r["line"], r["w"] + 2 * r["verge"] + 2 * r["walk"] + 1.2, (190, 180, 158))
for r in plan.ROADS.values(): line(r["line"], r["w"] + .6, (252, 249, 240))
rng = np.random.default_rng(4)
def house(a, b, w, d, col=(196, 178, 152)): D.rectangle([*xy(a - w / 2, b + d / 2), *xy(a + w / 2, b - d / 2)], fill=col, outline=(150, 132, 108), width=2)
for a in np.arange(-190, 205, 21.5):
    if abs(a + 90) > 14 and abs(a) > 12: house(a + rng.uniform(-1, 1), -5 + rng.uniform(-1, 1), 13, 9.5)
    if abs(a + 90) > 12: house(a, -33 + rng.uniform(-1.5, 1.5), 13, 10); house(a + 6, 65 + rng.uniform(-2, 2), 12, 9)
for a in np.arange(-10, 235, 13.0):
    n, t = [float(np.interp(a, [p[0] for p in reversed(plan.ROADS[plan.MAIN]["line"])], [p[1] for p in reversed(plan.ROADS[plan.MAIN]["line"])]))] * 2
    if not S["x"][0] - 5 < a < S["x"][1] + 5: house(a, n + 16, 12, 14, (188, 160, 138))
    house(a, n - 16, 12, 14, (188, 160, 138))
house((S["x"][0] + S["x"][1]) / 2, S["y"][1] + 9, 22, 13, (176, 140, 118)); house(0, -4.7, 16.4, 9.4, (170, 84, 60))
L = [xy(a, b) for a, b in zip(x, y)]
for i in range(0, len(L) - 6, 13): D.line(L[i:i + 8], fill=(196, 84, 40, 210), width=int(1.7 * s), joint="curve")
im = im.resize((W // K, Ht // K), Image.LANCZOS); D = ImageDraw.Draw(im); fn = lambda n, z: ImageFont.truetype(f"C:/Program Files/Epic Games/UE_5.8/Engine/Content/Slate/Fonts/Roboto-{n}.ttf", z); xy2 = lambda a, b: ((a - B[0]) * SC, (B[3] - b) * SC)
def label(t, a, b, z=21, rot=0, f="Regular", col=(84, 72, 54)):
    F = fn(f, z); w, h = [int(v) + 12 for v in D.textbbox((0, 0), t, font=F)[2:]]; g = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(g); d.text((6, 4), t, font=F, fill=(*col, 255), stroke_width=3, stroke_fill=(240, 235, 220, 230)); g = g.rotate(rot, expand=True, resample=Image.BICUBIC); u, v = xy2(a, b); im.paste(g, (int(u - g.width / 2), int(v - g.height / 2)), g)
label("Home Street", 95, -18, 22); label("Mill Road", 291, -120, 22, -81); label("Main Street", 30, -291, 22, 7); label("Side Street", -101, 18, 20, 90); label("Back Lane", 60, 51, 20); label("The square", 145, -248, 21); label("Home", 0, 12, 24, 0, "Bold", (150, 50, 25)); label("Mill pond", cx, cy, 20, 0, "Italic", (60, 100, 120)); label("creek", -172, -160, 19, 70, "Italic", (60, 100, 120)); label("wooden bridge", -274, -96, 18, 0, "Italic"); label("stone bridge", -60, -314, 18, 0, "Italic"); label("Town hall", 145, S["y"][1] + 26, 18)
im.save(os.path.join(H, "map.png")); print("loop", len(q), "points", round(cs[-1]), "m; map", im.size)
