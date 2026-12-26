"""woven rugs, 1.45:1, whole rug = one picture"""
from art import *
def rug(name, P, seed, W=2048, H=1408):
    r = random.Random(seed); P = [hexc(p) for p in P]; c = 16; w, h = W // c, H // c; g = Image.new("RGB", (w, h), P[0]); d = ImageDraw.Draw(g)
    for i, (a, k) in enumerate(((0, 1), (3, 2), (5, 1), (6, 3), (13, 1), (14, 2), (16, 0))): d.rectangle((a, a, w - 1 - a, h - 1 - a), fill=P[k])
    for x in range(8, w - 8, 6): [d.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], fill=P[2] if (x // 6) % 2 else P[4]) for y in (10, h - 11)]
    for y in range(14, h - 12, 6): [d.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], fill=P[2] if (y // 6) % 2 else P[4]) for x in (10, w - 11)]
    cy = h // 2
    for cx, s in ((w // 2, 24), (w // 4 + 2, 15), (w - w // 4 - 3, 15)):
        for k, q in enumerate((s, s - 3, s - 5, s - 9, s - 11, 4, 2)):
            if q > 0: d.polygon([(cx, cy - q), (cx + q, cy), (cx, cy + q), (cx - q, cy)], fill=P[[1, 2, 3, 4, 0, 2, 1][k]])
    for _ in range(46): x, y = r.randint(20, w - 21), r.randint(20, h - 21); k = P[r.choice([1, 2, 3, 4])]; g.getpixel((x, y)) == P[0] and d.polygon([(x, y - 2), (x + 2, y), (x, y + 2), (x - 2, y)], fill=k)
    a = np.asarray(g.resize((W // 4, H // 4), Image.NEAREST), np.float32) / 255; hh, ww = a.shape[:2]; R = np.random.default_rng(seed); jx = (R.normal(0, .9, (hh, ww))).round().astype(int); jy = R.normal(0, .9, (hh, ww)).round().astype(int); yy, xx = np.mgrid[0:hh, 0:ww]; a = a[np.clip(yy + jy, 0, hh - 1), np.clip(xx + jx, 0, ww - 1)]; a = np.asarray(pic(a).resize((W, H), Image.BICUBIC), np.float32) / 255
    y, x = np.mgrid[0:H, 0:W]; tuft = (np.sin(y * 2 * math.pi / 7) * .5 + .5) * .5 + fnoise(W, H, 420, 2, seed) * .8; wear = fnoise(W, H, 4, 5, seed + 2); a = a * (.62 + .5 * tuft)[..., None] * (1.05 - .28 * wear)[..., None]; a = a * .86 + a.mean(-1, keepdims=True) * .14; a += (R.normal(0, .025, (H, W)))[..., None]; pic(a).save(TEX + name + "_base.png"); Image.new("RGB", (8, 8), (255, 242, 0)).save(TEX + name + "_orm.png"); normal(tuft, 2.4).save(TEX + name + "_n.png")
rug("rug_a", ["#7c2f28", "#e2cfa4", "#23374a", "#b27a3a", "#4f6b5a"], 3); rug("rug_b", ["#2f4450", "#dccdaa", "#8f3a2c", "#a88446", "#5d6f4e"], 8)
