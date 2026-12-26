"""tiling worn surfaces, so that nothing in the shops is one flat colour: tex/w_NAME_{base,orm,n}.png. Bases are near white (tinted by the material)"""
from art import *
import sys
from concurrent.futures import ThreadPoolExecutor
n = 1024
def scr(seed, k=220, lw=1, ln=(20, 260), ang=None):
    """tiling scratches, 0..1"""
    r = random.Random(seed); im = Image.new("L", (n, n), 0); d = ImageDraw.Draw(im)
    for _ in range(k):
        x, y, l = r.uniform(0, n), r.uniform(0, n), r.uniform(*ln); a = (r.uniform(0, math.pi) if ang is None else r.gauss(ang, .12)); b = r.uniform(-.004, .004); c = int(r.uniform(40, 255)); p = []
        for t in range(9): q = l * t / 8; aa = a + b * q; p.append((x + math.cos(aa) * q, y + math.sin(aa) * q))
        for ox in (-n, 0, n):
            for oy in (-n, 0, n): d.line([(u + ox, v + oy) for u, v in p], fill=c, width=lw)
    return np.asarray(im, np.float32) / 255
def out(name, base, rough, metal, h, k, ao=None):
    base = np.stack([base] * 3, -1) if base.ndim == 2 else base; o = np.stack([ao if ao is not None else np.ones((n, n)), np.clip(rough, .03, 1), np.broadcast_to(np.asarray(metal, np.float32), (n, n))], -1); pic(base).save(TEX + f"w_{name}_base.png"); pic(o).save(TEX + f"w_{name}_orm.png"); normal(h, k).save(TEX + f"w_{name}_n.png"); print(name)
T = tnoise
def paint():      # brushed gloss paint on wood: long soft strokes, chips to a darker undercoat
    s = T(n, 32, 5, 1, .7, 16); l = T(n, 3, 5, 2); c = np.clip((T(n, 30, 5, 3, .6) - .93) * 14, 0, 1) * np.clip((T(n, 3, 3, 4) - .5) * 6, 0, 1); b = .93 + .05 * s - .08 * l; base = np.stack([b] * 3, -1) * (1 - c[..., None]) + np.array([.66, .58, .48]) * c[..., None]; out("paint", base, .34 + .18 * l + .1 * s + .35 * c, 0, s * .25 - c * .8, 2.2)
def paintnew(): s = T(n, 32, 5, 11, .7, 16); l = T(n, 4, 5, 12); g = scr(5, 60); out("paintnew", .95 + .04 * s - .05 * l, .3 + .16 * l + .12 * s + .15 * g, 0, s * .3, 1.6)
def metal():      # bare steel, brushed along x, with fingerprints
    s = T(n, 128, 3, 21, .8, 64); l = T(n, 4, 6, 22, .6); g = scr(6, 300, 1, (20, 200)); sp = T(n, 60, 3, 23); out("metal", .86 + .1 * s - .1 * l - .05 * g, .24 + .2 * l + .1 * s + .12 * g + .05 * sp, 1, s * .3 - g * .3, 1.2)
def polished(): l = T(n, 4, 6, 31, .62); g = scr(7, 420, 1, (10, 90)); out("polished", .97 - .06 * l, .09 + .13 * l ** 2 + .1 * g, 1, l * .3 - g * .2, .5)
def brass(): l = T(n, 4, 6, 41, .62); m = T(n, 14, 5, 42, .6); d = np.clip(m * l * 1.5, 0, 1) ** 1.6; base = np.stack([.97 - .22 * d, .95 - .28 * d, .92 - .34 * d], -1); out("brass", base, .16 + .16 * l + .3 * d + .08 * scr(8, 300), 1, l * .3, .7)
def iron(): f = T(n, 90, 4, 51, .75); l = T(n, 5, 5, 52); r = np.clip((T(n, 9, 6, 53, .7) - .74) * 4, 0, 1) * .5; base = np.stack([.9 + .05 * r, .9 - .2 * r, .9 - .35 * r], -1) * (.8 + .2 * f)[..., None]; out("iron", base, .5 + .2 * f + .15 * l + .2 * r, .85 - .7 * r, f * .5, 3)
def ceramic(): l = T(n, 5, 5, 61); s = np.clip((T(n, 120, 2, 62) - .975) * 8, 0, 1) * .4; out("ceramic", np.stack([.97 - .03 * l - .35 * s, .96 - .04 * l - .4 * s, .94 - .05 * l - .45 * s], -1), .1 + .1 * l ** 2 + .1 * s, 0, T(n, 6, 3, 63), .8)
def stoneware(): l = T(n, 5, 5, 64); s = np.clip((T(n, 100, 2, 65) - .9) * 8, 0, 1); out("stoneware", np.stack([.93 - .06 * l - .4 * s, .92 - .07 * l - .45 * s, .89 - .08 * l - .5 * s], -1), .3 + .25 * l + .2 * s, 0, T(n, 40, 4, 66), 2)
def plastic(): f = T(n, 200, 2, 71); l = T(n, 5, 5, 72); g = scr(9, 260); out("plastic", .95 - .05 * l + .04 * g, .38 + .14 * l + .15 * g, 0, f * .5 - g * .3, 1.2)
def paper(): f = T(n, 100, 4, 81, .75); l = T(n, 4, 5, 82); out("paper", np.stack([.97 - .05 * l - .03 * f, .95 - .07 * l - .03 * f, .91 - .1 * l - .03 * f], -1), .86 + .08 * f, 0, f * .5 + l * .5, 1.8)
def kraft():
    f = T(n, 128, 3, 91, .8, 8); l = T(n, 4, 5, 92); sp = np.clip((T(n, 150, 2, 93, .5, 4) - .93) * 5, 0, 1) * .5; b = .92 - .08 * l - .07 * f; out("kraft", np.stack([b, b * .985 - .03 * sp, b * .96 - .08 * sp], -1) * (1 - .25 * sp[..., None]), .8 + .1 * f, 0, f * .6 + T(n, 6, 4, 94) * 1.2, 2.2)
def chalk(): l = T(n, 3, 6, 101, .62); w = T(n, 5, 5, 102, .6, 4); g = scr(10, 120, 2, (80, 500)); b = .055 + .045 * l + .05 * np.clip(w - .45, 0, 1) + .02 * g; out("chalk", np.stack([b, b * 1.05, b * 1.02], -1), .78 + .12 * l, 0, T(n, 128, 3, 103), .8)
def pages():      # edge of a closed book: fine sheets along x (v = across the sheets)
    r = np.random.default_rng(5); q = r.random((n, 1)) * .7 + .3 * r.random((n // 8, 1)).repeat(8, 0); q = np.repeat(q, n, 1).astype(np.float32); l = T(n, 4, 5, 112, .6, 2); b = .80 + .17 * q - .1 * l; out("pages", np.stack([b, b * .945 - .02 * l, b * .84 - .05 * l], -1), np.full((n, n), .93), 0, q, 1.6)
def rope():      # laid rope: diagonal strands, u along the rope, v around (v 0..1 once around)
    y, x = np.mgrid[0:n, 0:n] / n; a = (x * 8 + y * 3) % 1; s = np.sin(a * math.pi) ** .6; f = np.sin((x * 8 * 9 - y * 30) * 2 * math.pi + T(n, 40, 3, 121) * 5) * .5 + .5; b = (.45 + .5 * s) * (.82 + .2 * f); out("rope", np.stack([b, b * .97, b * .9], -1), np.full((n, n), .92), 0, s * 1.6 + f * .25, 10)
def wood():      # end grain and dowels: plain pale wood
    s = T(n, 60, 4, 131, .7, 24); l = T(n, 6, 5, 132, .6, 6); b = .9 - .16 * s * l - .08 * l; out("wood", np.stack([b, b * .96, b * .88], -1), .55 + .2 * s, 0, s, 1.4)
def fabric():
    y, x = np.mgrid[0:n, 0:n] / n; a = np.sin(x * 2 * math.pi * 96) * .5 + .5; b = np.sin(y * 2 * math.pi * 96) * .5 + .5; ck = ((np.floor(x * 192) + np.floor(y * 192)) % 2); h = np.where(ck > 0, a, b) * (.7 + .3 * T(n, 96, 2, 141)); l = T(n, 4, 5, 142); out("fabric", .78 + .2 * h - .1 * l, np.full((n, n), .95), 0, h, 3)
def leather(): v = T(n, 64, 3, 151, .6); c = 1 - np.abs(T(n, 26, 4, 152, .6) - .5) * 5; c = np.clip(c, 0, 1); l = T(n, 4, 5, 153); out("leather", .92 - .14 * c - .14 * l + .05 * v, .42 + .2 * l + .15 * c, 0, v * .5 - c * .7, 3)
def beans():      # roasted coffee beans, tiling
    r = np.random.default_rng(3); y, x = np.mgrid[0:n, 0:n]; H = np.zeros((n, n), np.float32); C = np.zeros((n, n, 3), np.float32)
    for k in range(900):
        cx, cy, a = r.random() * n, r.random() * n, r.random() * 3.14; lx, ly = 44 + 8 * r.random(), 30 + 6 * r.random(); X = (np.arange(-60, 60) + int(cx)) % n; Y = (np.arange(-60, 60) + int(cy)) % n; dx, dy = np.meshgrid(np.arange(-60, 60), np.arange(-60, 60)); u = dx * math.cos(a) + dy * math.sin(a); v = -dx * math.sin(a) + dy * math.cos(a); q = 1 - (u / lx) ** 2 - (v / ly) ** 2; h = np.sqrt(np.clip(q, 0, 1)) * .6 + k / 900 * .5; sl = np.exp(-((v + 5 * np.sin(u * .07)) / 3) ** 2) * (r.random() > .4); I = np.ix_(Y, X); on = (q > 0) & (h > H[I]); c = np.array([.20, .105, .055]) * (.6 + .6 * r.random()); H[I] = np.where(on, h - sl * .15, H[I]); C[I] = np.where(on[..., None], (c * (.45 + .6 * np.sqrt(np.clip(q, 0, 1)))[..., None]) * (1 - .6 * sl[..., None]), C[I])
    out("beans", C, np.full((n, n), .38), 0, H, 26)
def crazed():     # old wall paint and plaster, hand smoothed
    l = T(n, 3, 6, 161, .6); s = T(n, 18, 5, 162, .6, 3); out("wall", .95 - .05 * l - .02 * s, .72 + .14 * l, 0, l * 2 + s * .7, 2.2)
J = [paint, paintnew, metal, polished, brass, iron, ceramic, stoneware, plastic, paper, kraft, chalk, pages, rope, wood, fabric, leather, beans, crazed]
if __name__ == "__main__":
    J = [j for j in J if len(sys.argv) < 2 or j.__name__ in sys.argv[1:]]
    with ThreadPoolExecutor(6) as ex: [f.result() for f in [ex.submit(j) for j in J]]
