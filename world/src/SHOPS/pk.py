"""Building blocks for printed packaging: logos, food photographs, nutrition tables, barcodes, small print, print grain. Used by labels.py (plain Python, PIL)"""
from art import *
import glob, functools
FOOD, CUT = TEX + "food/", TEX + "cut/"; NF = "ArchivoNarrow[wght].ttf@700"; NR = "ArchivoNarrow[wght].ttf@500"; NB = "Anton-Regular.ttf"
C = lambda c: hexc(c) if isinstance(c, str) else tuple(c)
@functools.lru_cache(200)
def cut(name):
    f = FOOD + name + ".png"; f = f if os.path.exists(f) else CUT + name + ".png"; im = Image.open(f).convert("RGBA"); bb = im.getchannel("A").point(lambda v: 255 if v > 20 else 0).getbbox(); im = im.crop(bb); a = im.getchannel("A"); im = ImageEnhance.Contrast(ImageEnhance.Color(im.convert("RGB")).enhance(1.12)).enhance(1.10); im.putalpha(a); return im
def photo(im, name, cx, cy, w=None, h=None, shadow=.45, rot=0, flip=False):
    """a food photograph standing on the label with a soft shadow. fits w and h"""
    p = cut(name); k = min((w or 1e9) / p.width, (h or 1e9) / p.height); p = p.resize((max(2, int(p.width * k)), max(2, int(p.height * k))), Image.LANCZOS)
    if flip: p = ImageOps.mirror(p)
    if rot: p = p.rotate(rot, Image.BICUBIC, expand=True)
    x, y = int(cx - p.width / 2), int(cy - p.height / 2)
    if shadow: a = p.getchannel("A"); m = max(8, p.width // 9); s = Image.new("L", (p.width + 2 * m, p.height + 2 * m), 0); s.paste(a, (m, int(m * 1.35))); s = s.filter(ImageFilter.GaussianBlur(m / 2.6)).point(lambda v: int(v * shadow)); im.paste((18, 12, 8), (x - m, y - m), s)
    im.paste(p, (x, y), p); return (x, y, x + p.width, y + p.height)
RFALL = dict(tomatoes="toms", spaghetti="spag", soup="noodle", beans="pinto", corn="corn", peas="peas", carrots="mixed", coffee="coffee", choc="choc", cookies="cookies", crackers="cracker", cereal="rings", olives="olive", chili="chili", pineapple="pineapple", peach="peachc", popcorn="popcorn", pretzel="pretzel", bread="bread", nuts="peanut", oats="oats", pancake="pancake", noodles="noodle", salsa="salsa", pickle="pickle", chips="chips", candy="candy", rice="rice", stew="chili", salmon="tuna", sardines="tuna")
REAL = os.path.dirname(os.path.abspath(__file__)) + "/tex/real/"
def fullphoto(im, box, name, zoom=1.9, dark=1., cx=.5, cy=.42):
    """the food fills the whole box, like a macro photograph. "r:name" = real photograph tex/real/name.jpg, cut to the box"""
    if name[:2] == "r:":
        f = REAL + name[2:] + ".jpg"
        if os.path.exists(f):
            p = Image.open(f).convert("RGB"); x0, y0, x1, y1 = map(int, box); w, h = max(1, x1 - x0), max(1, y1 - y0); k = max(w / p.width, h / p.height) * max(1., zoom); q = p.resize((max(w, int(p.width * k)), max(h, int(p.height * k))), Image.LANCZOS); l, t = int((q.width - w) * cx), int((q.height - h) * cy); c = q.crop((l, t, l + w, t + h))
            a = np.asarray(c.resize((64, 64))).astype(float); lo, hi = np.percentile(a, 2), np.percentile(a, 98); c = Image.fromarray(np.clip((np.asarray(c).astype(np.float32) - lo) * (238 / max(hi - lo, 60)) + 8, 0, 255).astype(np.uint8)); im.paste(ImageEnhance.Brightness(ImageEnhance.Color(c).enhance(1.22)).enhance(dark), (x0, y0)); return
        name = RFALL.get(name[2:], "mixed")
    p = cut(name); x0, y0, x1, y1 = map(int, box); w, h = x1 - x0, y1 - y0; k = max(w / p.width, h / p.height) * zoom; q = p.resize((int(p.width * k), int(p.height * k)), Image.LANCZOS); l = int((q.width - w) * cx); t = int((q.height - h) * cy); c = q.crop((l, t, l + w, t + h)); bg_ = Image.new("RGB", (w, h), tuple(int(v * .5) for v in np.asarray(p.convert("RGB").resize((1, 1)))[0, 0])); bg_.paste(c, (0, 0), c); im.paste(ImageEnhance.Brightness(bg_).enhance(dark), (x0, y0))
def grad(w, h, c1, c2, horiz=False): t = np.linspace(0, 1, w if horiz else h, dtype=np.float32); a = np.array(C(c1), np.float32) * (1 - t[:, None]) + np.array(C(c2), np.float32) * t[:, None]; a = np.tile(a[None] if horiz else a[:, None], (h, 1, 1) if horiz else (1, w, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
def rays(w, h, c1, c2, cx=.5, cy=.5, n=18, soft=0):
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); a = np.arctan2(y - cy * h, x - cx * w); t = (np.sin(a * n) > 0) if not soft else np.sin(a * n) * .5 + .5; t = Image.fromarray((t * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)); return Image.composite(Image.new("RGB", (w, h), C(c2)), Image.new("RGB", (w, h), C(c1)), t)
def glowbg(w, h, c1, c2, cx=.5, cy=.6, r=.7): y, x = np.mgrid[0:h, 0:w].astype(np.float32); d = np.clip(np.hypot((x / w - cx) * w / max(w, h), (y / h - cy) * h / max(w, h)) / r, 0, 1)[..., None] ** 1.3; return Image.fromarray((np.array(C(c1), np.float32) * (1 - d) + np.array(C(c2), np.float32) * d).astype(np.uint8))
def swoosh(im, pts, col, line=None, lw=0):
    """area under a smooth curve (y as share of height at x = 0..1)"""
    w, h = im.size; k = 2; m = Image.new("L", (w * k, h * k), 0); xs = np.linspace(0, 1, 80); n = len(pts); Y = sum(p * math.comb(n - 1, i) * xs ** i * (1 - xs) ** (n - 1 - i) for i, p in enumerate(pts)); P = [(x * w * k, y * h * k) for x, y in zip(xs, Y)]; ImageDraw.Draw(m).polygon(P + [(w * k, h * k), (0, h * k)], fill=255); m = m.resize((w, h), Image.LANCZOS)
    if line: q = Image.new("L", (w * k, h * k), 0); ImageDraw.Draw(q).polygon([(x, y - lw * k) for x, y in P] + [(w * k, h * k), (0, h * k)], fill=255); im.paste(C(line), (0, 0), q.resize((w, h), Image.LANCZOS))
    im.paste(C(col), (0, 0), m)
def gingham(w, h, c1, c2, s): y, x = np.mgrid[0:h, 0:w]; t = (((x // s) % 2) * .5 + ((y // s) % 2) * .5)[..., None]; return Image.fromarray((np.array(C(c1)) * (1 - t) + np.array(C(c2)) * t).astype(np.uint8))
def plate(im, box, kind, fill, line=None, lw=3, r=None):
    x0, y0, x1, y1 = map(int, box); w, h = x1 - x0, y1 - y0; k = 3; m = Image.new("L", (w * k, h * k), 0); d = ImageDraw.Draw(m)
    def shape(d, i, v):
        b = (i, i, w * k - 1 - i, h * k - 1 - i)
        if kind == "oval": d.ellipse(b, fill=v)
        elif kind == "rect": d.rounded_rectangle(b, (r if r is not None else h * .18) * k, fill=v)
        elif kind == "ribbon": q = h * k * .30; d.polygon([(i, i), (w * k - i, i), (w * k - i - q, h * k / 2), (w * k - i, h * k - i), (i, h * k - i), (i + q, h * k / 2)], fill=v)
        elif kind == "shield": d.polygon([(i, i), (w * k - i, i), (w * k - i, h * k * .62), (w * k / 2, h * k - i), (i, h * k * .62)], fill=v)
        elif kind == "arch": d.pieslice((i, i, w * k - i, h * k * 1.6), 180, 360, fill=v); d.rectangle((i, h * k * .78, w * k - i, h * k - i), fill=v)
    shape(d, 0, 255); im.paste(C(line or fill), (x0, y0), m.resize((w, h), Image.LANCZOS))
    if line: m = Image.new("L", (w * k, h * k), 0); shape(ImageDraw.Draw(m), lw * k, 255); im.paste(C(fill), (x0, y0), m.resize((w, h), Image.LANCZOS))
def logo(im, cx, cy, w, h, s, f, fill="#ffffff", out=None, ow=.07, out2=None, ow2=.13, drop=None, dd=.05, g2=None, rot=0, tr=0., bend=0.):
    """brand lettering: fill (gradient to g2), one or two outlines, drop shadow, slant, arch"""
    k = 2; W, H = int(w * k * 1.35), int(h * k * 1.9); size = fit(s, f, w * k / (1 + (ow2 if out2 else ow if out else 0)), h * k / (1 + (ow2 if out2 else ow if out else 0)) , tr); L = Image.new("RGBA", (W, H), (0, 0, 0, 0)); c = (W / 2, H / 2)
    def lay(col, st=0, off=(0, 0)): t = Image.new("L", (W, H), 0); text(t, (c[0] + off[0], c[1] + off[1]), s, f, size, 255, "mm", tr=tr, stroke=st, scol=255); return t
    if drop: L.paste(C(drop) + (255,), (0, 0), lay(0, int(size * (ow2 if out2 else ow if out else 0)), (size * dd, size * dd)))
    if out2: L.paste(C(out2) + (255,), (0, 0), lay(0, int(size * ow2)))
    if out: L.paste(C(out) + (255,), (0, 0), lay(0, int(size * ow)))
    t = lay(0); y0, y1 = t.getbbox()[1::2]; G = Image.new("RGB", (W, H), C(fill))
    if g2: G.paste(grad(W, y1 - y0, fill, g2), (0, y0))
    L.paste(G, (0, 0), t)
    if bend:      # arch: shift columns
        a = np.asarray(L); x = np.linspace(-1, 1, W); o = np.zeros_like(a); sh = (bend * H * .5 * (x * x)).astype(int)
        for i in range(W): o[:, i] = np.roll(a[:, i], sh[i] - int(bend * H * .16), 0)
        L = Image.fromarray(o)
    if rot: L = L.rotate(rot, Image.BICUBIC)
    L = L.resize((W // k, H // k), Image.LANCZOS); im.paste(L.convert("RGB"), (int(cx - L.width / 2), int(cy - L.height / 2)), L.getchannel("A"))
def badge(im, cx, cy, r, lines, fill, col="#ffffff", kind="star", line=None, n=18, f=NB, rot=-8):
    k = 3; R = int(r * k); L = Image.new("RGBA", (2 * R, 2 * R), (0, 0, 0, 0)); d = ImageDraw.Draw(L)
    if kind == "star": d.polygon([(R + (R if i % 2 else R * .86) * math.cos(i * math.pi / n), R + (R if i % 2 else R * .86) * math.sin(i * math.pi / n)) for i in range(2 * n)], fill=C(fill) + (255,))
    else: d.ellipse((0, 0, 2 * R - 1, 2 * R - 1), fill=C(fill) + (255,))
    if line: d.ellipse((R * .14, R * .14, R * 1.86, R * 1.86), outline=C(line) + (255,), width=max(2, int(R * .03)))
    n_ = len(lines); hh = [l[1] if isinstance(l, tuple) else 1 for l in lines]; tot = sum(hh); y = R - R * .62
    for l, q in zip(lines, hh): s = l[0] if isinstance(l, tuple) else l; b = R * 1.24 * q / tot; t = Image.new("L", L.size, 0); text(t, (R, y + b / 2), s, f, None, 255, w=R * 1.42, h=b * .80); L.paste(C(col) + (255,), (0, 0), t); y += b
    L = L.rotate(rot, Image.BICUBIC).resize((2 * R // k, 2 * R // k), Image.LANCZOS); im.paste(L.convert("RGB"), (int(cx - r), int(cy - r)), L.getchannel("A"))
def barcode(im, box, seed=0, fg=(20, 20, 20)):
    x0, y0, x1, y1 = box; r = random.Random(seed); d = ImageDraw.Draw(im); d.rectangle(box, fill=(250, 250, 248)); w, h = x1 - x0, y1 - y0; m = w * .08; n = 95; u = (w - 2 * m) / n; bits = []
    while len(bits) < n: bits += [len(bits) and 1 - bits[-1] or 0] * r.choice((1, 1, 1, 2, 2, 3))
    k = 4; B = Image.new("L", (int((w - 2 * m) * k), 1), 255); q = B.load(); [q.__setitem__((x, 0), 0 if bits[min(n - 1, int(x / B.width * n))] else 255) for x in range(B.width)]; B = B.resize((int(w - 2 * m), int(h * .78)), Image.BOX); im.paste(fg, (int(x0 + m), int(y0 + h * .06)), ImageOps.invert(B)); text(im, ((x0 + x1) / 2, y1 - h * .085), f"0  {r.randint(10000, 99999)}  {r.randint(10000, 99999)}  {r.randint(0, 9)}", "ArchivoNarrow[wght].ttf@500", None, fg, w=w * .84, h=h * .13)
def nutrition(im, box, seed=0, serv="about 3"):
    x0, y0, x1, y1 = map(int, box); w, h = x1 - x0, y1 - y0; r = random.Random(seed); k = max(1, int(np.ceil(260 / w))); q = Image.new("RGB", (w * k, h * k), (252, 252, 250)); d = ImageDraw.Draw(q); W, H = q.size; m = W * .045; K = (16, 16, 16); d.rectangle((0, 0, W - 1, H - 1), outline=K, width=max(1, W // 90)); y = H * .02
    text(q, (W / 2, y + H * .035), "Nutrition Facts", "WorkSans[wght].ttf@900", None, K, w=W * .90, h=H * .065); y = H * .08; f = NR; s = min(H * .046, W * .078); text(q, (m, y + s * .5), f"{serv} servings per container", f, s, K, "lm"); y += s * 1.15; text(q, (m, y + s * .5), "Serving size", NF, s, K, "lm"); text(q, (W - m, y + s * .5), r.choice(("1/2 cup (130g)", "1 cup (30g)", "2 Tbsp (32g)", "28g", "1 cup (245g)")), NF, s, K, "rm"); y += s * 1.25; d.rectangle((m, y, W - m, y + H * .014), fill=K); y += H * .024
    text(q, (m, y + s), "Calories", "WorkSans[wght].ttf@900", s * 1.35, K, "lm"); text(q, (W - m, y + s), str(r.choice((90, 110, 120, 140, 150, 160, 210))), "WorkSans[wght].ttf@900", s * 1.75, K, "rm"); y += s * 2.05; d.rectangle((m, y, W - m, y + H * .008), fill=K); y += H * .012; text(q, (W - m, y + s * .45), "% Daily Value*", NF, s * .82, K, "rm"); y += s * 1.0
    for n, a, u, b in (("Total Fat", 12, "g", 1), ("  Saturated Fat", 4, "g", 0), ("  Trans Fat", 0, "g", 0), ("Cholesterol", 20, "mg", 1), ("Sodium", 480, "mg", 1), ("Total Carbohydrate", 34, "g", 1), ("  Dietary Fiber", 7, "g", 0), ("  Total Sugars", 9, "g", 0), ("Protein", 9, "g", 1), ("Vitamin D 0mcg", None, "", 0), ("Calcium", 60, "mg", 0), ("Iron", 2, "mg", 0), ("Potassium", 400, "mg", 0)):
        if y + s * 1.2 > H * .93: break
        d.line((m, y, W - m, y), fill=K, width=max(1, W // 260)); v = "" if a is None else f" {r.randint(0, a)}{u}"; text(q, (m + (s * .8 if n[0] == " " else 0), y + s * .56), n.strip() + v, NF if b else NR, s, K, "lm"); a is not None and text(q, (W - m, y + s * .56), f"{r.randint(0, 22)}%", NF, s, K, "rm"); y += s * 1.12
    d.rectangle((m, y, W - m, y + H * .010), fill=K); para(q, (m, y + H * .018, W - m, H * .995), "* The % Daily Value tells you how much a nutrient in a serving of food contributes to a daily diet.", NR, s * .66, K, 1.1); im.paste(q.resize((w, h), Image.LANCZOS), (x0, y0))
ING = "INGREDIENTS: {0}, WATER, SALT, NATURAL FLAVOR, CITRIC ACID, CALCIUM CHLORIDE. STORE IN A COOL, DRY PLACE. REFRIGERATE AFTER OPENING. DO NOT USE IF SEAL IS BROKEN. DISTRIBUTED BY {1}, HARROW VALLEY. PLEASE RECYCLE."
def small(im, box, what, who, col, size=None): b = box; s = size or max(6, (b[2] - b[0]) * .062); para(im, b, ING.format(what.upper(), who.upper()), NR, s, C(col), 1.12)
def info(im, box, seed, what, who, col, cols=1):
    """side panel: nutrition table, small print, barcode"""
    x0, y0, x1, y1 = box; w, h = x1 - x0, y1 - y0
    if h > w * 1.55: nutrition(im, (x0, y0, x1, y0 + min(h * .58, w * 1.75)), seed); y = y0 + min(h * .58, w * 1.75); small(im, (x0, y + h * .02, x1, y1 - min(h * .16, w * .5) - 2), what, who, col); barcode(im, (x0 + w * .04, y1 - min(h * .15, w * .48), x1 - w * .04, y1), seed)
    else: nutrition(im, (x0, y0, x0 + w * .50, y1), seed); small(im, (x0 + w * .54, y0, x1, y0 + h * .60), what, who, col, w * .040); barcode(im, (x0 + w * .55, y1 - h * .34, x1, y1), seed)
def printed(im, seed=0, grain=.022, blur=.45, fade=0.):
    """ink on paper: a breath of blur, grain, uneven ink, a little sun fade"""
    a = arr(im.filter(ImageFilter.GaussianBlur(blur))); h, w = a.shape[:2]; r = np.random.default_rng(seed); g = r.normal(0, grain, (h, w, 1)).astype(np.float32); l = fnoise(w, h, 6, 4, seed)[..., None]; a = a * (.972 + .05 * l) + g * (.5 + a * .5); a = a * .965 + .018
    if fade: m = a.mean(-1, keepdims=True); a = a * (1 - fade) + (m * .55 + np.array([.36, .38, .40], np.float32)) * fade
    return pic(a)
def worn(im, seed=0, amt=1., paper=(.88, .85, .80), corner=True):
    """rubbed edges and corners of a carton, a few scuffs and soft creases: the paper shows"""
    a = arr(im); h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; e = np.minimum(np.minimum(x, w - 1 - x), np.minimum(y, h - 1 - y)); n = fnoise(w, h, 90, 4, seed); n2 = fnoise(w, h, 9, 3, seed + 3); t = np.clip((n * 1.5 - .35 + n2 * .7) * 5.0 * amt - e * .9, 0, 1); r = random.Random(seed); sc_ = Image.new("L", (w, h), 0); d = ImageDraw.Draw(sc_)
    for _ in range(int(7 * amt)): p = (r.uniform(0, w), r.uniform(0, h)); q = r.gauss(0, .8); l = r.uniform(.02, .16) * max(w, h); d.line((p, (p[0] + l * math.cos(q), p[1] + l * math.sin(q))), fill=r.randint(20, 90), width=1)
    s = np.asarray(sc_.filter(ImageFilter.GaussianBlur(.6)), np.float32) / 255; t = np.maximum(t * .85, s)[..., None]; return pic(a * (1 - t) + np.array(paper, np.float32) * t)
