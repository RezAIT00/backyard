"""signs.py: one picture with every road sign, street name plate and notice of WORLD -> assets/other/WORLD/signs_{base,orm,n}.png and signs.json (name -> x, y, w, h in 0..1, top left). All names invented"""
import os, json, math, random, numpy as np; from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); F = R + "/assets/fonts/"; O = R + "/assets/other/WORLD/"; S = 4096; K = 2; rnd = random.Random(4); nr = np.random.default_rng(4)
def font(n, s, w=None):
    f = ImageFont.truetype(F + n, s)
    if w:
        try: f.set_variation_by_axes([w])
        except Exception: pass
    return f
HWY = lambda s: font("BarlowCondensed-Medium.ttf", s) if False else font("Oswald[wght].ttf", s, 600)
YE, RED, WH, BK, GN, BL = (228, 160, 18), (150, 18, 20), (222, 222, 214), (22, 22, 22), (16, 84, 52), (28, 62, 120)
CELL, IMG = {}, Image.new("RGB", (S, S), (120, 122, 122)); H_ = Image.new("L", (S, S), 0); P = [8, 8, 0]
def cell(name, w, h):
    if P[0] + w + 8 > S: P[0] = 8; P[1] += P[2] + 8; P[2] = 0
    b = (P[0], P[1], w, h); P[0] += w + 8; P[2] = max(P[2], h); CELL[name] = [b[0] / S, b[1] / S, w / S, h / S]; return b
def text(d, xy, s, f, fill): d.text(xy, s, font=f, fill=fill, anchor="mm")
QQ = []
def put(name, im, wear=.5): QQ.append((name, im, wear))
def put_(name, im, wear):
    w, h = im.size; x, y, _, _ = cell(name, w, h); a = np.asarray(im.convert("RGB")).astype(float) / 255; n = np.asarray(Image.fromarray((nr.random((max(4, h // 90), max(4, w // 90))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255; m = np.asarray(Image.fromarray((nr.random((max(4, h // 14), max(4, w // 14))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255
    st = np.asarray(Image.fromarray((nr.random((3, max(4, w // 9))) * 255).astype("uint8")).resize((w, h), Image.BICUBIC)).astype(float) / 255; g = a.mean(2, keepdims=True); a = a * (1 - .18 * wear) + g * .10 * wear + .05 * wear; a *= (.84 + .20 * n)[..., None]; a = a * (1 - np.clip(st - .66, 0, 1)[..., None] * wear * .8 * np.array([.8, 1, 1.25])); c = np.clip((m * .7 + n * .5 - 1.06 + .10 * wear) * 9, 0, 1)[..., None]; a = a * (1 - c) + c * np.array([.40, .37, .34]) * (.6 + .5 * m[..., None])
    IMG.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")), (x, y)); H_.paste(Image.fromarray((c[..., 0] * 255).astype("uint8")), (x, y))
def blank(w, h, c): return Image.new("RGB", (w, h), c)
# stop
n = 640; im = blank(n, n, RED); d = ImageDraw.Draw(im); q = n * .2929; oc = lambda m: [(q + m * .4, m), (n - q - m * .4, m), (n - m, q + m * .4), (n - m, n - q - m * .4), (n - q - m * .4, n - m), (q + m * .4, n - m), (m, n - q - m * .4), (m, q + m * .4)]; d.polygon(oc(0), fill=WH); d.polygon(oc(16), fill=RED); text(d, (n / 2, n / 2 - 6), "STOP", HWY(236), WH); put("stop", im, .5)
def diamond(name, draw, wear=.5, col=YE):
    n = 640; im = blank(n, n, col); d = ImageDraw.Draw(im); c = n / 2; f = lambda m: [(c, m), (n - m, c), (c, n - m), (m, c)]; d.polygon(f(26), fill=BK); d.polygon(f(40), fill=col); draw(d, c); put(name, im, wear)
def walker(d, c):
    d.ellipse((c - 34, c - 196, c + 34, c - 128), fill=BK); d.line([(c, c - 120), (c - 6, c + 30)], fill=BK, width=64); d.line([(c - 6, c + 20), (c + 62, c + 150)], fill=BK, width=38); d.line([(c - 6, c + 20), (c - 50, c + 100), (c - 84, c + 168)], fill=BK, width=38); d.line([(c + 6, c - 100), (c + 70, c - 30), (c + 96, c + 6)], fill=BK, width=26); d.line([(c - 8, c - 100), (c - 74, c - 40), (c - 62, c + 24)], fill=BK, width=26)
diamond("walk", walker, .4); diamond("deadend", lambda d, c: (text(d, (c, c - 74), "DEAD", HWY(150), BK), text(d, (c, c + 70), "END", HWY(150), BK)), .8)
def curve(d, c): d.line([(c - 60, c + 170), (c - 60, c + 40), (c - 20, c - 20), (c + 70, c - 70), (c + 100, c - 86)], fill=BK, width=46, joint="curve"); d.polygon([(c + 60, c - 170), (c + 190, c - 130), (c + 110, c - 20)], fill=BK)
diamond("curve", curve, .6); diamond("slow", lambda d, c: (text(d, (c, c - 84), "SLOW", HWY(120), BK), text(d, (c, c + 44), "CHILDREN", HWY(92), BK)), .9)
n = 420; im = blank(n, n, (150, 16, 18)); put("red", im, .6)
def rect(name, w, h, lines, col=WH, ink=BK, wear=.5, bd=10):
    im = blank(w, h, col); d = ImageDraw.Draw(im); d.rounded_rectangle((bd, bd, w - bd, h - bd), 22, outline=ink, width=9)
    for t, y, s, *c in lines: text(d, (w / 2, y * h), t, HWY(s), c[0] if c else ink)
    put(name, im, wear)
rect("speed", 480, 600, [("SPEED", .17, 118), ("LIMIT", .36, 118), ("25", .70, 270)], wear=.6); rect("nopark", 360, 540, [("NO", .17, 120, RED), ("PARKING", .37, 84, RED), ("HERE TO", .60, 62, RED), ("CORNER", .75, 62, RED)], ink=RED, wear=.8); rect("weight", 480, 600, [("WEIGHT", .17, 104), ("LIMIT", .36, 104), ("6", .64, 190), ("TONS", .87, 84)], wear=.7); rect("park2h", 360, 540, [("2 HOUR", .20, 88, GN), ("PARKING", .42, 80, GN), ("8AM - 6PM", .64, 52, GN), ("EXCEPT SUNDAY", .80, 36, GN)], ink=GN, wear=.5)
rect("closed", 1200, 380, [("ROAD CLOSED", .5, 184)], wear=.6); rect("bus", 380, 560, [("BUS", .16, 100, WH), ("VALLEY LINE", .72, 50, WH), ("TOWN  -  LAKE", .84, 40, WH)], col=BL, ink=WH, wear=.6)
d = ImageDraw.Draw(QQ[-1][1]); x, y, w, h = 0, 0, *QQ[-1][1].size; d.rounded_rectangle((x + 90, y + 170, x + w - 90, y + 330), 24, fill=(214, 214, 206)); d.rectangle((x + 108, y + 196, x + w - 108, y + 250), fill=BL); d.ellipse((x + 118, y + 306, x + 164, y + 352), fill=(214, 214, 206)); d.ellipse((x + w - 164, y + 306, x + w - 118, y + 352), fill=(214, 214, 206))
for nm, t in (("n_linden", "LINDEN ST"), ("n_quarry", "QUARRY LN"), ("n_orchard", "ORCHARD LN"), ("n_mill", "MILL RD"), ("n_main", "MAIN ST"), ("n_linden2", "LINDEN ST")):
    im = blank(1000, 220, GN); d = ImageDraw.Draw(im); d.rectangle((8, 8, 992, 212), outline=WH, width=8); text(d, (500, 104), t, HWY(152), WH); put(nm, im, rnd.uniform(.4, .9))
im = blank(1400, 700, (238, 230, 206)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 1400, 700), fill=(232, 224, 200)); d.rectangle((22, 22, 1378, 678), outline=(30, 62, 44), width=14); d.rectangle((46, 46, 1354, 654), outline=(30, 62, 44), width=4); text(d, (700, 130), "Welcome to", font("Lobster-Regular.ttf", 110), (120, 40, 26)); text(d, (700, 300), "HARROW VALLEY", font("ZillaSlab-SemiBold.ttf", 148), (30, 62, 44)); text(d, (700, 450), "A mill town since 1843", font("LibreBaskerville-Italic[wght].ttf", 62), (60, 50, 38)); text(d, (700, 570), "Pop. 2,416", font("ZillaSlab-Regular.ttf", 64), (60, 50, 38)); put("welcome", im, .55)
im = blank(900, 1100, (214, 210, 196)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 900, 150), fill=BL); text(d, (450, 74), "VALLEY LINE   Route 4", HWY(74), WH); text(d, (450, 210), "MONDAY TO SATURDAY", HWY(50), BK)
for i in range(12):
    for j, c in enumerate(("Linden St", f"{6 + i}:{(12 + 7 * i) % 60:02d}", f"{6 + i}:{(27 + 7 * i) % 60:02d}", f"{7 + i}:{(1 + 5 * i) % 60:02d}")): d.text((50 + j * 200 + (80 if j else 0), 270 + i * 58), c, font=font("CourierPrime-Bold.ttf", 34), fill=BK)
text(d, (450, 1020), "Please have exact fare ready.", font("CourierPrime-Regular.ttf", 36), BK); put("timetable", im, .7)
for i, (t, c, ink) in enumerate((("LOST: grey cat\n'Biscuit'\ncall 0142", (226, 222, 206), BK), ("YARD SALE\nSat 9-1\n14 Quarry Ln", (232, 206, 90), BK), ("PIANO LESSONS\nMrs. Vane", (205, 220, 226), BK), ("SPRING FAIR\non the green\nMay 14", (222, 196, 170), (110, 26, 20)))):
    im = blank(340, 440, c); d = ImageDraw.Draw(im); d.multiline_text((170, 200), t, font=font("PatrickHand-Regular.ttf", 47), fill=ink, anchor="mm", align="center", spacing=14); put(f"paper{i}", im, 1.)
im = blank(1200, 300, (225, 225, 218)); d = ImageDraw.Draw(im)
for i in range(-2, 14): d.polygon([(i * 200, 300), (i * 200 + 100, 300), (i * 200 + 400, 0), (i * 200 + 300, 0)], fill=(200, 72, 16))
put("stripes", im, .8)
im = blank(600, 300, (236, 170, 20)); d = ImageDraw.Draw(im); d.rectangle((0, 0, 600, 300), fill=(20, 20, 20)); d.polygon([(60, 30), (240, 30), (400, 150), (240, 270), (60, 270), (220, 150)], fill=(228, 160, 18)); put("chevron", im, .7)
for i in range(6):
    im = blank(300, 170, (34, 34, 34)); d = ImageDraw.Draw(im); text(d, (150, 84), str(rnd.randint(11, 98) * 2 + (i % 2)), HWY(150), (214, 208, 190)); put(f"num{i}", im, .6)
im = blank(700, 420, (222, 220, 210)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 690, 410), outline=RED, width=10); text(d, (350, 110), "PRIVATE", HWY(110), RED); text(d, (350, 230), "FARM LANE", HWY(90), BK); text(d, (350, 330), "please shut the gate", font("Kalam-Bold.ttf", 54), BK); put("private", im, .9)
im = blank(460, 300, (226, 170, 20)); d = ImageDraw.Draw(im); d.rectangle((8, 8, 452, 292), outline=BK, width=7); d.rectangle((8, 8, 452, 96), fill=BK); text(d, (230, 50), "WARNING", HWY(66), (226, 170, 20)); d.polygon([(80, 270), (160, 122), (240, 270)], fill=BK); d.polygon([(168, 150), (138, 212), (160, 212), (146, 256), (186, 196), (164, 196)], fill=(226, 170, 20)); [text(d, (345, 140 + i * 42), q, HWY(38), BK) for i, q in enumerate(("Electric", "equipment", "Keep out"))]; put("volt", im, .9)
im = blank(420, 260, (222, 222, 214)); d = ImageDraw.Draw(im); d.rectangle((6, 6, 414, 254), outline=BL, width=6); text(d, (210, 54), "LETTERS", HWY(64), BL); [text(d, (210, 118 + i * 40), q, HWY(30), BK) for i, q in enumerate(("Collected 10 AM and 4 PM", "Saturday 11 AM", "Not on Sunday"))]; put("letters", im, .5)
im = blank(700, 300, (200, 72, 16)); d = ImageDraw.Draw(im); d.rectangle((10, 10, 690, 290), outline=BK, width=9); text(d, (350, 150), "ROAD WORK", HWY(122), BK); put("roadwork", im, .6)
im = blank(1000, 700, (92, 62, 38)); d = ImageDraw.Draw(im); d.rectangle((26, 26, 974, 674), outline=(222, 206, 160), width=8); text(d, (500, 130), "MILL POND PATH", font("ZillaSlab-SemiBold.ttf", 104), (222, 206, 160)); text(d, (500, 260), "Footbridge  0.2 mi", font("ZillaSlab-Regular.ttf", 66), (222, 206, 160)); text(d, (500, 350), "Mill Pond  0.4 mi", font("ZillaSlab-Regular.ttf", 66), (222, 206, 160)); text(d, (500, 440), "Orchard Lane  0.5 mi", font("ZillaSlab-Regular.ttf", 66), (222, 206, 160)); text(d, (500, 580), "Dogs on a lead, please", font("LibreBaskerville-Italic[wght].ttf", 44), (222, 206, 160)); put("trail", im, .6)
im = blank(1400, 340, (150, 168, 170)); d = ImageDraw.Draw(im); text(d, (700, 168), "HARROW VALLEY", font("ZillaSlab-SemiBold.ttf", 178), (28, 44, 62)); put("tower", im, .25)
[put_(*q) for q in sorted(QQ, key=lambda q: -q[1].size[1])]
IMG.save(O + "signs_base.png"); h = np.asarray(H_).astype(float) / 255; orm = np.stack([np.full((S, S), 1.), .38 + .30 * h + .05, np.zeros((S, S))], 2); Image.fromarray((orm * 255).astype("uint8")).resize((S // 2, S // 2)).save(O + "signs_orm.png")
b = np.asarray(H_.resize((S // 2, S // 2)).filter(ImageFilter.GaussianBlur(1))).astype(float) / 255; gy, gx = np.gradient(b); nn = np.stack([gx * 1.5, gy * 1.5, np.ones_like(b)], 2); nn /= np.linalg.norm(nn, axis=2, keepdims=True); Image.fromarray(((nn * .5 + .5) * 255).astype("uint8")).save(O + "signs_n.png"); json.dump(CELL, open(O + "signs.json", "w")); print("signs", len(CELL), "used height", P[1] + P[2])
