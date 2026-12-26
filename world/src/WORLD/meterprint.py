"""meterprint.py: everything printed on the parking meters -> assets/other/WORLD/meter_{base,orm,n}.png + meter.json (name -> x, y, w, h in 0..1, top left). All wording invented, no maker"""
import os, json, math, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); F = R + "/assets/fonts/"; O = R + "/assets/other/WORLD/"; S = 2048; nr = np.random.default_rng(9)
def font(n, s, w=None):
    f = ImageFont.truetype(F + n, s)
    if w: f.set_variation_by_axes([w])
    return f
HW = lambda s: font("Oswald[wght].ttf", s, 600); SM = lambda s: font("ArchivoNarrow[wght].ttf", s, 600); NUM = lambda s: font("BarlowCondensed-Medium.ttf", s)
BK, RED, CREAM, GRN = (26, 26, 25), (158, 26, 22), (226, 220, 200), (30, 78, 58)
CELL, P = {}, [8, 8, 0]; B = Image.new("RGB", (S, S), (120, 120, 120)); RO = Image.new("L", (S, S), 110); ME = Image.new("L", (S, S), 0); HT = Image.new("L", (S, S), 128)
def soft(w, h, n, k=1.): return np.asarray(Image.fromarray((nr.random((max(3, int(h / n / k)), max(3, int(w / n)))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255
def put(name, im, metal=None, rough=.45, wear=.5, relief=None):
    """metal: L mask of bare metal. wear: sun, scratches, grime in the corners"""
    w, h = im.size
    if P[0] + w + 8 > S: P[0] = 8; P[1] += P[2] + 8; P[2] = 0
    x, y = P[0], P[1]; P[0] += w + 8; P[2] = max(P[2], h); assert P[1] + h < S, name; CELL[name] = [x / S, y / S, w / S, h / S]; a = np.asarray(im).astype(float) / 255; n1, n2, n3 = soft(w, h, 130), soft(w, h, 22), soft(w, h, 5); st = soft(w, h, 7, 14)
    g = a.mean(2, keepdims=True); a = a * (1 - .15 * wear) + g * .11 * wear + .03 * wear; a *= (.86 + .20 * n1)[..., None]; X, Y = np.meshgrid(np.linspace(-1, 1, w), np.linspace(-1, 1, h)); e = np.clip((np.maximum(np.abs(X), np.abs(Y)) - .80) / .2 + (n2 - .5) * .9, 0, 1) * wear; a = a * (1 - .55 * e[..., None] * np.array([.8, .95, 1.1])); a = a * (1 - (np.clip(st - .70, 0, 1) * wear)[..., None] * np.array([.8, 1., 1.2]))
    chip = np.clip((n2 * .62 + n3 * .38 - .90 + .075 * wear + .10 * e) * 14, 0, 1) * (wear > .35); a = a * (1 - chip[..., None]) + np.array([.23, .17, .13]) * chip[..., None]; sc = Image.new("L", (w, h), 0); d = ImageDraw.Draw(sc)
    for _ in range(int(26 * wear)): q = nr.random(2) * (w, h); t = nr.normal(.2, .5); l = nr.uniform(20, 130); d.line([tuple(q), (q[0] + l * math.cos(t), q[1] + l * math.sin(t))], fill=int(nr.uniform(60, 170)), width=1)
    s_ = np.asarray(sc).astype(float)[..., None] / 255; a = a * (1 - s_ * .5) + .62 * s_ * .5; m = np.zeros((h, w)) if metal is None else np.asarray(metal).astype(float) / 255; m = np.clip(m * (1 - chip) - .5 * e * m, 0, 1); r = rough + .22 * e + .20 * chip + (n1 - .5) * .14 + (n3 - .5) * .06
    B.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")), (x, y)); RO.paste(Image.fromarray((np.clip(r, .05, 1) * 255).astype("uint8")), (x, y)); ME.paste(Image.fromarray((m * 255).astype("uint8")), (x, y)); hh = np.full((h, w), 128.) if relief is None else np.asarray(relief.filter(ImageFilter.GaussianBlur(1.2))).astype(float); HT.paste(Image.fromarray(np.clip(hh - chip * 26 - s_[..., 0] * 14, 0, 255).astype("uint8")), (x, y))
def T(d, xy, s, f, c, a="mm"): d.text(xy, s, font=f, fill=c, anchor=a)
# the dial: half round card, 0 .. 2 hours, 116 x 78 mm = 9 px a mm. Centre of the circle 7 mm over the lower edge
W, H = 1044, 702; im = Image.new("RGB", (W, H), CREAM); d = ImageDraw.Draw(im); cx, cy = W / 2, H - 120; r1 = 430
for r, c in ((496, (206, 200, 180)), (488, CREAM)): d.pieslice((cx - r, cy - r, cx + r, cy + r), 180, 360, fill=c)
ang = lambda m: math.radians(168 - 156 * m / 120)
d.arc((cx - r1, cy - r1, cx + r1, cy + r1), -168, -12, fill=BK, width=6)
for m in range(0, 121, 2):
    a = ang(m); l = 62 if m % 30 == 0 else 40 if m % 10 == 0 else 22; q = lambda r: (cx + r * math.cos(a), cy - r * math.sin(a)); d.line([q(r1), q(r1 - l)], fill=BK, width=9 if m % 30 == 0 else 5 if m % 10 == 0 else 3)
for m, s in ((0, "0"), (30, "30"), (60, "1"), (90, "1½"), (120, "2")): a = ang(m); T(d, (cx + (r1 - 112) * math.cos(a), cy - (r1 - 112) * math.sin(a)), s, HW(86), BK)
T(d, (cx - 175, cy - 130), "MINUTES", SM(44), BK); T(d, (cx + 175, cy - 130), "HOURS", SM(44), BK); T(d, (cx, cy + 62), "TIME REMAINING", HW(56), RED); put("dial", im, None, .55, .30)
im = Image.new("RGB", (560, 330), RED); d = ImageDraw.Draw(im); T(d, (280, 150), "EXPIRED", HW(130), CREAM); put("flag", im, None, .5, .25)
# instruction plate 62 x 70 mm, etched zinc, black print
def steel(w, h): n = np.asarray(Image.fromarray((nr.random((h, 6)) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255; k = (.60 + .10 * n + .05 * soft(w, h, 160))[..., None]; return Image.fromarray((np.clip(k * np.array([1.02, 1., .95]), 0, 1) * 255).astype("uint8"))
W, H = 682, 770; im = steel(W, H); d = ImageDraw.Draw(im); me = Image.new("L", (W, H), 225); dm = ImageDraw.Draw(me); re = Image.new("L", (W, H), 128); dr = ImageDraw.Draw(re)
def both(f):
    f(d, BK); f(dm, 0); f(dr, 104)
both(lambda d, c: d.rounded_rectangle((22, 22, W - 22, H - 22), 34, outline=c, width=8)); both(lambda d, c: d.rectangle((52, 60, W - 52, 200), fill=c)); T(d, (W / 2, 126), "2 HOUR PARKING", HW(82), (196, 192, 180)); T(dm, (W / 2, 126), "2 HOUR PARKING", HW(82), 225)
for y, s, f in ((262, "8 AM TO 6 PM", HW(72)), (336, "EXCEPT SUNDAYS AND HOLIDAYS", SM(40)), (436, "5¢ ......... 30 MINUTES", SM(56)), (506, "10¢ ............. 1 HOUR", SM(56)), (576, "25¢ ........... 2 HOURS", SM(56)), (668, "INSERT COIN · TURN HANDLE", SM(48))): both(lambda d, c: T(d, (W / 2, y), s, f, c))
both(lambda d, c: d.line([(70, 382), (W - 70, 382)], fill=c, width=4)); both(lambda d, c: d.line([(70, 624), (W - 70, 624)], fill=c, width=4)); put("plate", im, me, .36, .6, re)
W, H = 682, 270; im = steel(W, H); d = ImageDraw.Draw(im); me = Image.new("L", (W, H), 225); dm = ImageDraw.Draw(me); re = Image.new("L", (W, H), 128); dr = ImageDraw.Draw(re)
for x, s in ((130, "5¢"), (341, "10¢"), (552, "25¢")): both(lambda d, c: T(d, (x, 212), s, HW(66), c))
put("coins", im, me, .34, .7, re)
for i, s in enumerate(("1147", "1152", "1160")):
    W, H = 420, 150; im = steel(W, H); d = ImageDraw.Draw(im); me = Image.new("L", (W, H), 225); dm = ImageDraw.Draw(me); re = Image.new("L", (W, H), 128); dr = ImageDraw.Draw(re); both(lambda d, c: T(d, (W / 2, H / 2 - 4), s, font("CourierPrime-Bold.ttf", 138), c)); put(f"no{i}", im, me, .4, .8, re)
W, H = 560, 470; im = Image.new("RGB", (W, H), (214, 170, 40)); d = ImageDraw.Draw(im); d.rectangle((14, 14, W - 14, H - 14), outline=BK, width=8); T(d, (W / 2, 92), "METER ZONE", HW(92), BK); T(d, (W / 2, 190), "OUT OF ORDER? CALL", SM(48), BK); T(d, (W / 2, 278), "555-0134", HW(112), BK); T(d, (W / 2, 390), "NO PARKING 2 TO 6 AM", SM(52), RED); put("tel", im, None, .6, 1.)
W, H = 330, 330; im = Image.new("RGB", (W, H), GRN); d = ImageDraw.Draw(im); d.ellipse((12, 12, W - 12, H - 12), fill=CREAM); T(d, (W / 2, 122), "HARVEST", HW(66), GRN); T(d, (W / 2, 204), "FAIR", HW(78), RED); put("stick", im, None, .7, 1.4)
h = np.asarray(HT).astype(float) / 255; dy, dx = np.gradient(h); k = 7.; n = np.stack([-dx * k, -dy * k, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).astype("uint8")).save(O + "meter_n.png"); B.save(O + "meter_base.png"); Image.merge("RGB", (Image.new("L", (S, S), 255), RO, ME)).save(O + "meter_orm.png"); json.dump(CELL, open(O + "meter.json", "w")); B.resize((1000, 1000), Image.LANCZOS).save(R + "/checks/WORLD/meterprint.jpg"); print("meter print", CELL.keys())
