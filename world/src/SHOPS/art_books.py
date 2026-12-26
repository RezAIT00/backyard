"""book spines and covers -> atlases SPINES0, SPINES1, COVERS.  JSON entry: [u0,v0,u1,v1, thickness m, height m, [r,g,b] linear cover colour, style, genre]"""
from art import *; import words, sys, colorsys
H = 498
CLOTH = "#7a2f2b #2f4a3a #25344f #6b5a2e #4c2b45 #3a3a3a #8a6a3a #54707a #a08a5e #5b1f24 #1f3f3f #6f7a4a #b0a184 #405a7c #7c4a2c #2b2b33 #93402f #355e4b #c2b48e #6d6459 #8f8f86 #493323".split()
PALE = "#efe6d2 #e9dcc0 #f3efe4 #dfe3dc #e6d9d2 #d9e0e6 #f0e2b8 #ece8dd".split()
LOUD = "#d4482c #f0a92e #1f6f8b #2f8f6b #e6d24a #7a3f8f #d86a8a #17324d #e77b2f #4aa3a2 #b92f3a #f4efe2 #101418 #5b8c3a #c9a24a #355fa8".split()
SERIF = ["PlayfairDisplay[wght].ttf@700", "LibreBaskerville[wght].ttf@700", "EBGaramond[wght].ttf@600", "CormorantGaramond[wght].ttf@700", "OldStandard-Bold.ttf", "LibreCaslonText[wght].ttf@700", "Vollkorn[wght].ttf@700", "IMFeENrm28P.ttf", "GoudyBookletter1911.ttf", "CantataOne-Regular.ttf", "Cinzel[wght].ttf@700", "Spectral-Medium.ttf"]
SANS = ["Oswald[wght].ttf@500", "BebasNeue-Regular.ttf", "JosefinSans[wght].ttf@700", "WorkSans[wght].ttf@700", "Anton-Regular.ttf", "FjallaOne-Regular.ttf", "ArchivoNarrow[wght].ttf@700", "LeagueGothic[wdth].ttf@100", "BarlowCondensed-Medium.ttf", "Staatliches-Regular.ttf"]
FUN = ["AbrilFatface-Regular.ttf", "Limelight-Regular.ttf", "Righteous-Regular.ttf", "Lobster-Regular.ttf", "AlfaSlabOne-Regular.ttf", "Bevan-Regular.ttf", "Shrikhand-Regular.ttf", "DMSerifDisplay-Regular.ttf", "PoiretOne-Regular.ttf", "OleoScript-Bold.ttf", "ZillaSlab-SemiBold.ttf", "CabinSketch-Bold.ttf", "GravitasOne.ttf", "LondrinaSolid-Regular.ttf", "Arvo-Bold.ttf"]
KID = ["Chango-Regular.ttf", "LilitaOne-Regular.ttf", "TitanOne-Regular.ttf", "Fredoka[wdth,wght].ttf@100,600", "PaytoneOne-Regular.ttf", "EmilysCandy-Regular.ttf"]
lin = lambda c: [round(((x / 255) / 12.92 if x < 10 else ((x / 255 + .055) / 1.055) ** 2.4), 4) for x in c]
def lum(c): return (.3 * c[0] + .59 * c[1] + .11 * c[2]) / 255
def jit(r, c, a=14): return tuple(max(0, min(255, int(x + r.gauss(0, a)))) for x in c)
class Sp:
    """one spine drawn lying down (long side = width), turned upright at the end"""
    def __init__(s, r, mm, hm): s.r = r; s.w = H; s.h = max(20, int(H * mm / hm)); s.im = Image.new("RGB", (s.w, s.h)); s.foil = Image.new("L", (s.w, s.h), 0); s.ht = np.full((s.h, s.w), .5, np.float32); s.rough = .7
    def bg(s, c): s.c = c; s.im.paste(c, (0, 0, s.w, s.h))
    def t(s, box, body, f, col, foil=False, tr=0., al="m"):
        x0, y0, x1, y1 = box; x = {"l": x0, "m": (x0 + x1) / 2, "r": x1}[al]
        b = text(s.im, (x, (y0 + y1) / 2), body, f, None, col, al + "m", tr=tr, w=x1 - x0, h=y1 - y0)
        if foil: text(s.foil, (x, (y0 + y1) / 2), body, f, None, 255, al + "m", tr=tr, w=x1 - x0, h=y1 - y0)
        return b
    def bar(s, x0, x1, c, foil=False, y0=0, y1=None):
        ImageDraw.Draw(s.im).rectangle((x0, y0, x1, s.h if y1 is None else y1), fill=c)
        if foil: ImageDraw.Draw(s.foil).rectangle((x0, y0, x1, s.h if y1 is None else y1), fill=255)
    def orn(s, x, c, k, foil=True):
        """small ornament across the spine at x"""
        q = s.h * .28; y = s.h / 2
        for im, col in ((s.im, c),) + (((s.foil, 255),) if foil else ()):
            d = ImageDraw.Draw(im)
            if k == 0: d.polygon([(x - q, y), (x, y - q), (x + q, y), (x, y + q)], outline=col, width=2); d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=col)
            elif k == 1: [d.ellipse((x - 3 + q * math.cos(a) * .8, y - 3 + q * math.sin(a) * .8, x + 3 + q * math.cos(a) * .8, y + 3 + q * math.sin(a) * .8), fill=col) for a in np.arange(0, 6.28, .785)]
            elif k == 2: [d.arc((x - q + i * q * .5, y - q, x + q * .4 + i * q * .5, y + q), 90, 270, fill=col, width=2) for i in range(3)]
            elif k == 3: d.line((x, y - q, x, y + q), fill=col, width=2); d.line((x - q, y, x + q, y), fill=col, width=2); d.line((x - q * .6, y - q * .6, x + q * .6, y + q * .6), fill=col, width=1); d.line((x - q * .6, y + q * .6, x + q * .6, y - q * .6), fill=col, width=1)
            else: d.rectangle((x - q * .7, y - q * .7, x + q * .7, y + q * .7), outline=col, width=2); d.rectangle((x - q * .35, y - q * .35, x + q * .35, y + q * .35), fill=col)
    def done(s, kind, wear=.5, seed=0):
        a = arr(s.im); f = np.asarray(s.foil, np.float32) / 255; h, w = s.h, s.w; n = fnoise(w, h, 9, 5, seed); fine = np.random.default_rng(seed).random((h, w)).astype(np.float32); y, x = np.mgrid[0:h, 0:w]; ends = np.clip(1 - np.minimum(x, w - 1 - x) / 12, 0, 1); ro = np.full((h, w), .6, np.float32); ht = s.ht.copy()
        if kind == "cloth": wv = (np.sin(x * 2.1) * np.sin(y * 2.1)) * .5 + .5; a = a * (.88 + .16 * wv[..., None] + .06 * fine[..., None] - .03); ht += wv * .3; ro[:] = .92; f = f * np.clip(1.35 - wear * 1.1 * n, .25, 1)
        elif kind == "leather": a = a * (.8 + .3 * n + .1 * fine)[..., None]; ht += n * .35 + fine * .08; ro[:] = .48 + .2 * n; f = f * np.clip(1.5 - wear * 1.2 * n, .3, 1)
        elif kind == "jacket": a = a * (.95 + .06 * n)[..., None]; ro[:] = .4 + .2 * n
        else:      # paperback: long creases from being read
            r = s.r; cr = Image.new("L", (w, h), 0); d = ImageDraw.Draw(cr)
            for _ in range(r.choice([0, 0, 1, 2, 3, 5]) if h > 32 else 0): yy = r.uniform(.2, .8) * h; d.line([(xx, yy + r.uniform(-.8, .8)) for xx in range(0, w + 20, 14)], fill=r.randint(90, 230), width=1)
            c = np.asarray(cr, np.float32) / 255; a = a * (1 - c[..., None] * .75) + c[..., None] * .75 * np.array([.93, .9, .84]); ro[:] = .34 + .22 * n + .3 * c; ht -= c * .5
        # rubbed ends and long edges, sun-faded colour, dust
        e = np.clip(ends * (n + .35) * wear * 1.6, 0, 1)[..., None]; und = np.array([.80, .74, .62] if kind != "leather" else [.55, .38, .26]); a = a * (1 - e * .7) + und * e * .7
        ed = np.clip(1 - np.minimum(y, h - 1 - y) / 3, 0, 1) * n * wear; a = a * (1 - ed[..., None] * .5) + und * ed[..., None] * .5
        a = a.mean(-1, keepdims=True) * .14 + a * .86; fd = s.r.uniform(0, .42) * wear; g = a.mean(-1, keepdims=True); a = a * (1 - fd) + (g * .75 + np.array([.2, .185, .15])) * fd; a *= (1 - .1 * fnoise(w, h, 3, 3, seed + 5)[..., None])
        fc = np.array([.92, .72, .36]) if s.r.random() < .85 else np.array([.85, .85, .86]); fm = (f > .02)[..., None] * f[..., None]; a = a * (1 - fm) + fc * fm
        o = np.stack([np.ones((h, w)), ro * (1 - f) + .32 * f, f * .95], -1); q = lambda im: im.rotate(-90, expand=True); return q(pic(a)), q(pic(o)), q(normal(ht + f * .15, 2.2, False)) if False else normal(np.rot90(ht + f * .15, -1), 2.2, False)
def split2(s):
    w = s.split(); b = min(range(1, len(w)), key=lambda i: abs(len(" ".join(w[:i])) - len(" ".join(w[i:])))) if len(w) > 1 else 1; return [" ".join(w[:b]), " ".join(w[b:])] if len(w) > 1 else [s]
def spine(r, t, a, g, pub, seed, st=None, dim=None, vol=None):
    sur = a.split()[-1]; st = st or r.choices(["cloth", "leather", "band", "paper", "jacket", "stack"], dict(novel=[4, 1, 2, 5, 4, 0], crime=[1, 0, 4, 6, 2, 0], scifi=[0, 0, 3, 7, 1, 0], poetry=[4, 2, 2, 1, 3, 0], history=[4, 2, 1, 2, 4, 1.5], nature=[3, .5, 1, 2, 4, 1], cook=[1.5, 0, 0, 2, 5, 1.5], travel=[4, 1, 1, 3, 3, .5], ref=[4, 3, 0, 1.5, 2, 3], child=[1, 0, 0, 3, 5, 0], art=[2, 0, 0, 1, 5, 3])[g])[0]
    mm, hm = dim or dict(cloth=(r.uniform(.018, .042), r.uniform(.185, .235)), leather=(r.uniform(.026, .052), r.uniform(.19, .25)), band=(r.uniform(.011, .024), .181), paper=(r.uniform(.012, .036), r.choice([.178, .178, .198, .198, .21])), jacket=(r.uniform(.017, .04), r.uniform(.2, .25)), stack=(r.uniform(.042, .062), r.uniform(.24, .285)))[st]
    if g in ("child", "art") and not dim: mm, hm = r.uniform(.009, .02) if g == "child" else r.uniform(.016, .036), r.uniform(.22, .30)
    s = Sp(r, mm, hm); w, h = s.w, s.h; GOLD = (232, 184, 92)
    if st == "cloth":
        c = jit(r, hexc(r.choice(CLOTH))); s.bg(c); foil = r.random() < .8; k = GOLD if foil else ((238, 228, 205) if lum(c) < .5 else (40, 32, 28)); f = r.choice(SERIF + ["Oswald[wght].ttf@500", "Limelight-Regular.ttf", "PoiretOne-Regular.ttf"]); v = r.randrange(4); T_ = t.upper() if r.random() < .45 else t; tr = .08 if T_.isupper() else 0
        if v == 0: s.bar(12, 14, k, foil); s.bar(18, 23, k, foil); s.bar(w - 24, w - 19, k, foil); s.bar(w - 15, w - 13, k, foil); s.t((36, h * .22, w * .66, h * .78), T_, f, k, foil, tr); s.t((w * .69, h * .3, w * .9, h * .7), sur, f, k, foil)
        elif v == 1: s.t((40, h * .2, w * .62, h * .8), T_, f, k, foil, tr); s.orn(w * .68, k, r.randrange(5), foil); s.t((w * .73, h * .28, w * .93, h * .72), sur.upper(), f, k, foil, .06)
        elif v == 2 and h > 44: p = mix(c, (0, 0, 0), .55) if r.random() < .6 else hexc("#7a1f1f"); s.bar(46, w * .52, p); s.bar(46, 48, k, foil); s.bar(w * .52 - 2, w * .52, k, foil); [s.t((56, h * (.12 + .4 * i), w * .5, h * (.48 + .4 * i)), q, f, k, foil) for i, q in enumerate(split2(T_)[:2])]; s.orn(w * .6, k, r.randrange(5), foil); s.t((w * .66, h * .28, w * .86, h * .72), sur, f, k, foil); s.bar(w - 26, w - 24, k, foil)
        else: s.t((30, h * .24, w * .3, h * .76), sur, f, k, foil); s.orn(w * .35, k, r.randrange(5), foil); s.t((w * .4, h * .2, w * .86, h * .8), T_, f, k, foil, tr); s.bar(w - 18, w - 16, k, foil)
        im = s.done("cloth", r.uniform(.3, 1), seed)
    elif st == "leather":
        c = jit(r, hexc(r.choice("#5a3320 #3d2417 #6b2a22 #2c3a2c #27303f #7a5230 #46301f #531d1d".split())), 8); s.bg(c); nb = r.choice([4, 5]); xs = [w * (i + .62) / (nb + .3) for i in range(nb)]; X = np.arange(w); k = GOLD
        for x in xs: b = np.clip(1 - np.abs(X - x) / 6, 0, 1); s.ht += (np.sqrt(b) * 1.6)[None]; s.bar(x - 11, x - 10, k, True); s.bar(x + 10, x + 11, k, True)
        pan = [(8, xs[0])] + list(zip(xs, xs[1:])) + [(xs[-1], w - 8)]; li = 1; l2 = 3 if nb > 4 else 2; f = r.choice(SERIF); lab = r.random() < .75
        for i, (a0, a1) in enumerate(pan):
            a0 += 13; a1 -= 13; m = (a0 + a1) / 2
            if i == li:
                if lab: s.bar(a0, a1, hexc(r.choice(["#6d1717", "#1b1512", "#20372a"])))
                q = split2(t) if len(t) > 12 else [t]; q = [z for l in q for z in (split2(l) if len(l) > 14 and h > 60 else [l])]; n = len(q); s_ = Image.new("RGB", (h, int(a1 - a0)), 0); m_ = Image.new("L", s_.size, 0); [text(m_, (h / 2, (a1 - a0) * (j + .5) / n), z.upper(), f, None, 255, "mm", w=h * .84, h=(a1 - a0) / n * .62) for j, z in enumerate(q)]; m_ = m_.rotate(90, expand=True); s.im.paste(k, (int(a0), 0), m_); s.foil.paste(m_, (int(a0), 0))
            elif i == l2: m_ = Image.new("L", (h, int(a1 - a0)), 0); text(m_, (h / 2, (a1 - a0) / 2), (f"VOL. {vol}" if vol else sur.upper()), f, None, 255, "mm", w=h * .8, h=(a1 - a0) * .3); m_ = m_.rotate(90, expand=True); s.im.paste(k, (int(a0), 0), m_); s.foil.paste(m_, (int(a0), 0))
            else: s.orn(m, k, (seed + (0 if not vol else 0)) % 5)
        im = s.done("leather", r.uniform(.4, 1), seed)
    elif st == "band":
        c = jit(r, hexc(r.choice("#2c6e8f #7f2f3f #3f7a4f #c9952f #6a4a86 #b5522f #30454f #8a8f3a".split())), 8); s.bg(c); p = (240, 232, 212); s.bar(w * .24, w * .78, p); f = r.choice(SANS + SERIF[:4]); s.t((w * .27, h * .24, w * .58, h * .76), t.upper() if r.random() < .5 else t, f, (28, 26, 24)); s.t((w * .61, h * .32, w * .76, h * .68), sur, f, (70, 60, 52)); s.t((w * .84, h * .3, w * .95, h * .7), pub.upper(), "JosefinSans[wght].ttf@600", p); s.t((w * .05, h * .28, w * .15, h * .72), str(r.randint(3, 980)), "OldStandard-Bold.ttf", p); im = s.done("paper", r.uniform(.4, 1), seed)
    elif st == "stack":
        c = jit(r, hexc(r.choice(CLOTH + LOUD[:3]))); s.bg(c); k = GOLD if r.random() < .6 else (240, 234, 218); f = r.choice(SERIF + FUN[:5] + SANS); foil = k == GOLD; q = [z for l in split2(t) for z in (split2(l) if len(l) > 13 else [l])]; m_ = Image.new("L", (h, int(w * .46)), 0); n = len(q); [text(m_, (h / 2, w * .46 * (j + .5) / n), z.upper(), f, None, 255, "mm", w=h * .84, h=min(w * .46 / n * .6, h * .36)) for j, z in enumerate(q)]; m2 = Image.new("L", (h, int(w * .16)), 0); text(m2, (h / 2, w * .08), sur, f, None, 255, "mm", w=h * .8, h=h * .2)
        for m, x in ((m_, .1), (m2, .66)): m = m.rotate(90, expand=True); s.im.paste(k, (int(w * x), 0), m); foil and s.foil.paste(m, (int(w * x), 0))
        [s.bar(w * x, w * x + 3, k, foil) for x in (.05, .07, .6, .86, .95)]; s.orn(w * .905, k, r.randrange(5), foil); im = s.done("cloth" if r.random() < .6 else "jacket", r.uniform(.3, .9), seed)
    else:
        jk = st == "jacket"; c = jit(r, hexc(r.choice(PALE + PALE + LOUD if jk else LOUD + LOUD + PALE)), 10); s.bg(c); dark = lum(c) < .52; k = r.choice([(245, 240, 228), (250, 222, 130), (255, 255, 255)]) if dark else r.choice([(30, 28, 30), (120, 28, 26), (24, 48, 74), (30, 66, 46)]); k2 = mix(k, c, .25); f = r.choice(KID if g == "child" else SERIF * 2 + FUN if jk or g == "poetry" else SANS + FUN + SERIF[:3]); T_ = t.upper() if f in SANS and r.random() < .7 else t; v = r.randrange(4); c2 = jit(r, hexc(r.choice(LOUD)), 8)
        if v == 0: s.t((22, h * .3, w * .27, h * .7), a if r.random() < .5 else sur, f, k2); s.t((w * .31, h * .17, w * .84, h * .83), T_, f, k); s.t((w * .89, h * .3, w * .97, h * .7), pub[0], "Cinzel[wght].ttf@700", k2)
        elif v == 1: s.bar(w * .7, w, c2); kk = (250, 246, 235) if lum(c2) < .55 else (28, 26, 28); s.t((20, h * .16, w * .66, h * .84), T_, f, k); s.t((w * .72, h * .3, w * .95, h * .7), sur, f, kk)
        elif v == 2 and h > 40 and " " in t: q = split2(T_); [s.t((22, h * (.12 + .4 * i), w * .6, h * (.42 + .4 * i)), z, f, k, al="l") for i, z in enumerate(q)]; s.t((w * .64, h * .32, w * .88, h * .68), a, f, k2); s.bar(w * .92, w * .925, k); s.t((w * .935, h * .3, w * .985, h * .7), str(r.randint(1, 60)), f, k2)
        else:      # small picture patch at the foot of the spine
            pt = pic(np.clip((fnoise(int(w * .16), h, 3, 3, seed)[..., None] * .7 + .45) * np.array(c2) / 255, 0, 1)); s.im.paste(pt, (int(w * .82), 0)); d = ImageDraw.Draw(s.im); d.ellipse((w * .87, h * .25, w * .87 + h * .5, h * .75), fill=k); s.t((20, h * .18, w * .56, h * .82), T_, f, k); s.t((w * .59, h * .3, w * .8, h * .7), sur, f, k2)
        im = s.done("jacket" if jk else "paper", r.uniform(.15, .9), seed)
    c = lin([int(x) for x in np.asarray(im[0]).reshape(-1, 3).mean(0) * .35 + np.array(s.c) * .65]); return im, mm, hm, c, st
# ---------------------------------------------------------------- front covers
def art(r, w, h, g, seed):
    """an invented cover picture"""
    P = [hexc(x) for x in r.choice(["#17324d #e77b2f #f4d58d #f4efe2 #8f2d2d", "#22333b #c6ac8f #eae0d5 #5e503f #a23b2a", "#0b3c49 #731963 #fffdfd #e5c687 #13795b", "#283618 #dda15e #fefae0 #bc6c25 #606c38", "#2b2d42 #ef233c #edf2f4 #8d99ae #f2b134", "#3d405b #e07a5f #f4f1de #81b29a #f2cc8f", "#1b1b1e #f2c14e #f78154 #4d9078 #f7f4ea", "#5f0f40 #9a031e #fb8b24 #0f4c5c #f5ebe0"]).split()]; r.shuffle(P); S = 2; W, HH = w * S, h * S; im = Image.new("RGB", (W, HH), P[0]); d = ImageDraw.Draw(im); v = dict(nature=1, travel=0, child=2, scifi=3, poetry=r.choice([1, 4]), crime=r.choice([5, 5, 6]), cook=7, art=4, history=r.choice([0, 6]), ref=4).get(g, r.randrange(8))
    if v == 0:      # layered hills, sun, boat or tower
        [d.line((0, y, W, y), fill=mix(P[1], P[2], y / HH)) for y in range(HH)]; q = W * r.uniform(.12, .2); cx, cy = W * r.uniform(.25, .75), HH * r.uniform(.2, .4); d.ellipse((cx - q, cy - q, cx + q, cy + q), fill=P[3])
        for i in range(6): y0 = HH * (.42 + i * .1); n = np.convolve(np.random.default_rng(seed + i).random(60), np.ones(9) / 9, "same"); d.polygon([(0, HH)] + [(W * j / 47, y0 - n[j + 6] * HH * .22 + HH * .1) for j in range(48)] + [(W, HH)], fill=mix(P[2], P[0], (i + 1) / 6))
        if r.random() < .5: x, y = W * .6, HH * .72; d.polygon([(x - 60, y), (x + 60, y), (x + 40, y + 30), (x - 40, y + 30)], fill=P[4]); d.polygon([(x, y - 8), (x, y - 130), (x + 60, y - 8)], fill=P[3])
    elif v == 1:      # stems and leaves
        for i in range(9):
            x = W * (i + .5) / 9 + r.uniform(-20, 20); top = HH * r.uniform(.3, .6); c = r.choice(P[1:]); d.line((x, HH, x, top), fill=c, width=7); s_ = r.uniform(30, 60); f = r.randrange(3)
            for y in np.arange(top, HH, s_ * .9):
                for sg in (-1, 1): q = Image.new("L", (160, 160), 0); ImageDraw.Draw(q).ellipse((8, 60, 78, 90), fill=255); q = q.rotate(35 if sg < 0 else 145); im.paste(c, (int(x - 80), int(y - 80)), q)
            if f: q = s_ * .9; d.ellipse((x - q, top - q, x + q, top + q), fill=r.choice(P[1:])); d.ellipse((x - q * .4, top - q * .4, x + q * .4, top + q * .4), fill=P[0])
    elif v == 2:      # friendly round animal under a big moon
        d.ellipse((W * .15, HH * .3, W * .85, HH * .3 + W * .7), fill=P[1]); x, y, q = W * .5, HH * .74, W * .2; c = P[2]; [d.ellipse((x + s_ * q * .8 - q * .4, y - q * 1.35, x + s_ * q * .8 + q * .4, y - q * .5), fill=c) for s_ in (-1, 1)]; d.ellipse((x - q, y - q, x + q, y + q), fill=c); d.ellipse((x - q * 1.25, y + q * .5, x + q * 1.25, y + q * 2.6), fill=c); [d.ellipse((x + s_ * q * .4 - 12, y - 30, x + s_ * q * .4 + 12, y - 4), fill=P[0]) for s_ in (-1, 1)]; d.ellipse((x - 24, y + 14, x + 24, y + 48), fill=P[4]); [d.ellipse((z - 5, k - 5, z + 5, k + 5), fill=P[3]) for z, k in [(r.uniform(0, W), r.uniform(0, HH * .6)) for _ in range(40)]]
    elif v == 3:      # planets
        [d.line((0, y, W, y), fill=mix(P[0], (8, 8, 20), y / HH)) for y in range(HH)]; [d.point((r.uniform(0, W), r.uniform(0, HH)), fill=(255, 255, 240)) for _ in range(900)]; q = W * .42; cx, cy = W * .62, HH * .62
        for i in range(60): t = i / 60; e = q * (1 - t); d.ellipse((cx - q + (q - e) * .5, cy - q + (q - e) * .5, cx - q + (q - e) * .5 + 2 * e, cy - q + (q - e) * .5 + 2 * e), fill=mix(P[1], P[2], t))
        [d.arc((cx - q * 1.6 - i * 6, cy - q * .4 - i * 2, cx + q * 1.6 + i * 6, cy + q * .4 + i * 2), 160, 385, fill=P[3], width=3) for i in range(7)]; d.ellipse((W * .15, HH * .36, W * .27, HH * .36 + W * .12), fill=P[4])
    elif v == 4:      # plain geometry
        n = r.choice([4, 5, 6]); c = W / n
        for i in range(n):
            for j in range(int(HH / c) + 1):
                a, b = r.sample(P, 2); x, y = i * c, j * c; d.rectangle((x, y, x + c, y + c), fill=a); k = r.randrange(4); [lambda: d.pieslice((x, y, x + 2 * c, y + 2 * c), 180, 270, fill=b), lambda: d.pieslice((x - c, y - c, x + c, y + c), 0, 90, fill=b), lambda: d.ellipse((x + c * .1, y + c * .1, x + c * .9, y + c * .9), fill=b), lambda: d.polygon([(x, y), (x + c, y), (x, y + c)], fill=b)][k]()
    elif v == 5:      # lit window in a dark street
        im.paste((16, 18, 26), (0, 0, W, HH)); q = 0
        while q < W: bw = r.uniform(.12, .24) * W; top = HH * r.uniform(.38, .6); d.rectangle((q, top, q + bw, HH), fill=mix((28, 32, 44), P[0], .15)); d.polygon([(q, top), (q + bw / 2, top - bw * .4), (q + bw, top)], fill=mix((28, 32, 44), P[0], .15)); [d.rectangle((q + bw * a, y, q + bw * a + bw * .18, y + bw * .26), fill=(250, 208, 96) if r.random() < .16 else (18, 20, 28)) for a in (.2, .6) for y in np.arange(top + bw * .2, HH - bw * .3, bw * .5)]; q += bw
        mx, my = W * r.uniform(.2, .8), HH * .3; d.ellipse((mx - 70, my - 70, mx + 70, my + 70), fill=(236, 226, 196))
    elif v == 6:      # one big object: key, umbrella, candle or keyhole
        im.paste(P[1], (0, 0, W, HH)); k = r.randrange(4); c = P[0]; x, y = W / 2, HH * .62
        if k == 0: d.ellipse((x - 130, y - 330, x + 130, y - 70), outline=c, width=44); d.rectangle((x - 22, y - 80, x + 22, y + 330), fill=c); [d.rectangle((x, y + z, x + 110, y + z + 44), fill=c) for z in (190, 280)]
        elif k == 1: d.pieslice((x - 300, y - 260, x + 300, y + 340), 180, 360, fill=c); [d.ellipse((x - 300 + i * 200, y - 10, x - 100 + i * 200, y + 90), fill=P[1]) for i in range(3)]; d.rectangle((x - 9, y, x + 9, y + 260), fill=c); d.arc((x - 9, y + 210, x + 101, y + 320), 0, 180, fill=c, width=18)
        elif k == 2: d.rectangle((x - 60, y - 60, x + 60, y + 330), fill=c); d.ellipse((x - 48, y - 270, x + 48, y - 90), fill=P[2]); d.polygon([(x - 40, y - 210), (x, y - 340), (x + 40, y - 210)], fill=P[2]); d.ellipse((x - 170, y + 300, x + 170, y + 370), fill=c)
        else: d.ellipse((x - 130, y - 260, x + 130, y), fill=c); d.polygon([(x - 60, y - 60), (x + 60, y - 60), (x + 130, y + 300), (x - 130, y + 300)], fill=c)
    else:      # bowls, jugs and steam
        im.paste(P[3], (0, 0, W, HH)); y = HH * .8; d.rectangle((0, y, W, HH), fill=P[1])
        for i in range(3): x = W * (.22 + .28 * i); q = r.uniform(90, 130); c = [P[0], P[2], P[4]][i]; (d.pieslice((x - q, y - q * 1.1, x + q, y + q * .9), 0, 180, fill=c) if r.random() < .5 else (d.rounded_rectangle((x - q * .7, y - q * 1.7, x + q * .7, y), 30, fill=c), d.arc((x + q * .4, y - q * 1.3, x + q * 1.15, y - q * .4), 270, 90, fill=c, width=16))); [d.arc((x - 26 + k * 26, y - q * 1.7 - 130 + z * 40, x + 14 + k * 26, y - q * 1.7 - 90 + z * 40), 90 if z % 2 else 270, 270 if z % 2 else 90, fill=P[1], width=7) for k in range(2) for z in range(3)]
    return im.resize((w, h), Image.LANCZOS), P
def cover(r, t, a, g, pub, seed):
    w, h = 498, 700; im, P = art(r, w, h, g, seed); d = ImageDraw.Draw(im); f = r.choice(KID if g == "child" else SERIF + FUN if r.random() < .7 else SANS); v = r.randrange(3); bgc = P[0]; k = (250, 246, 234)
    if v == 0: c = r.choice([P[2], P[4], (244, 238, 222)]); q = (24, 22, 24) if lum(c) > .5 else k; d.rectangle((0, 0, w, h * .34), fill=c); y0, y1 = h * .05, h * .24; ya = h * .295; ka = q; bgc = c
    elif v == 1: d.rectangle((0, h * .02, w, h * .02 + 5), fill=k); d.rectangle((40, h * .07, w - 40, h * .36), fill=(246, 240, 226)); d.rectangle((48, h * .07 + 8, w - 48, h * .36 - 8), outline=(40, 34, 30), width=2); q = (36, 30, 28); y0, y1 = h * .1, h * .27; ya = h * .315; ka = q
    else: y0, y1 = h * .05, h * .28; ya = h * .93; q = ka = k; ov = Image.new("L", (w, h)); ov.putdata([int(150 * max(0, 1 - y / (h * .42)) + 170 * max(0, (y - h * .84) / (h * .16))) for y in range(h) for _ in range(w)]) if False else None; m = np.zeros((h, w), np.float32); yy = np.arange(h)[:, None]; m += np.clip(1 - yy / (h * .45), 0, 1) * .62 + np.clip((yy - h * .82) / (h * .18), 0, 1) * .7; im = pic(arr(im) * (1 - m[..., None])); d = ImageDraw.Draw(im)
    L = split2(t) if len(t) > 11 else [t]; L = [z for l in L for z in (split2(l) if len(l) > 15 else [l])]; n = len(L); [text(im, (w / 2, y0 + (y1 - y0) * (i + .5) / n), z, f, None, q, "mm", w=w * .78, h=(y1 - y0) / n * .74) for i, z in enumerate(L)]; text(im, (w / 2, ya), a, r.choice(SERIF[:4] + SANS[:3]), 30, ka, "mm", w=w * .7)
    im = aged(im, r.uniform(.2, .75), seed); mm = r.uniform(.016, .034); sp = Sp(r, mm, .21); sp.w = h; sp.h = max(24, int(h * mm / .21)); sp.im = Image.new("RGB", (sp.w, sp.h)); sp.foil = Image.new("L", (sp.w, sp.h), 0); sp.ht = np.full((sp.h, sp.w), .5, np.float32); sp.bg(bgc); kk = (250, 246, 234) if lum(bgc) < .55 else (28, 26, 28); sp.t((24, sp.h * .18, h * .6, sp.h * .82), t, f, kk); sp.t((h * .65, sp.h * .3, h * .94, sp.h * .7), a.split()[-1], f, kk); return im, sp.done("jacket", .5, seed), mm, lin(bgc)
def build(which):
    if which < 2:
        r = random.Random(50 + which); A = Atlas(f"SPINES{which}", 4096, pad=4); B = words.books(900, 10 + which); i = 0
        while True:
            t, a, g, p = B[i % 900]
            try:
                if r.random() < .035:      # a matching set
                    seed = r.randrange(9999); st = r.choice(["leather", "leather", "cloth"]); dim = (r.uniform(.028, .04), r.uniform(.2, .24)); n = r.choice([3, 4, 5]); tt = r.choice(["Complete Works", "Collected Letters", "Universal Gazetteer", "Lives of the Clockmakers", "Annals of the Coast", "The Gentle Reader"])
                    for v in range(n): im, mm, hm, c, st = spine(random.Random(seed), tt, a, "ref", p, seed, "leather", dim, ["I", "II", "III", "IV", "V"][v]); A.put(f"set{i}_{v}", *im); A.R[f"set{i}_{v}"][4:] = [mm, hm, c, "leather", "set"]
                else: im, mm, hm, c, st = spine(r, t, a, g, p, i * 7 + which); A.put(f"b{i}", *im); A.R[f"b{i}"][4:] = [mm, hm, c, st, g]
            except RuntimeError: break
            i += 1
        A.save()
    else:
        r = random.Random(99); A = Atlas("COVERS", 4096, pad=4); L = [b for b in words.books(290, 77) if b[2] != "ref"]; i = 0
        while True:
            t, a, g, p = L[i]
            try: im, sp, mm, c = cover(r, t, a, g, p, i * 13); A.put(f"s{i}", *sp); A.put(f"c{i}", im, (255, 120, 0)); A.R[f"s{i}"][4:] = [mm, .21, c, "jacket", g]
            except RuntimeError: break
            i += 1
        A.R = {k: v for k, v in A.R.items() if k[0] == "c" or "c" + k[1:] in A.R}; A.save()
if __name__ == "__main__": build(int(sys.argv[1]))
