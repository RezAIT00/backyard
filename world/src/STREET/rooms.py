"""furniture seen through the windows: cheap shared pieces (200 to 1500 triangles), placed along the walls of every room of h.roomlist"""
import math, random, zlib, numpy as np
from mb import *
from parts import tone, mixc
import lots
WOOD = [(.34, .20, .11), (.20, .11, .06), (.55, .38, .22), (.62, .60, .55)]; FAB = [(.32, .30, .26), (.12, .18, .24), (.36, .20, .13), (.20, .26, .18), (.50, .45, .37), (.26, .09, .08)]
def soft(m, x0, x1, y0, y1, z0, z1, col, r=.05, mat="cloth"):
    """cushion block with round edges"""
    m.bx(x0, x1, y0, y1, z0, z1, mat, col, min(r, (z1 - z0) * .45, (x1 - x0) * .45, (y1 - y0) * .45))
# all pieces: back at y = 0, front towards -y, middle at x = 0, floor z = 0
def sofa(c, w=1.95):
    m = MB(1); soft(m, -w / 2, w / 2, -.88, -.02, .10, .30, tone(c, .85)); soft(m, -w / 2, w / 2, -.26, -.02, .26, .84, c, .08); [soft(m, a, b, -.90, -.05, .10, .62, c, .07) for a, b in ((-w / 2 - .04, -w / 2 + .17), (w / 2 - .17, w / 2 + .04))]; n = 3 if w > 1.5 else 1; e = np.linspace(-w / 2 + .17, w / 2 - .17, n + 1)
    for a, b in zip(e, e[1:]): soft(m, a + .005, b - .005, -.90, -.24, .29, .46, tone(c, 1.06), .05); soft(m, a + .01, b - .01, -.38, -.20, .44, .86, tone(c, 1.02), .07)
    if w > 1.5: soft(m, -w / 2 + .20, -w / 2 + .60, -.50, -.36, .46, .82, tone((.62, .52, .34), 1), .06); soft(m, w / 2 - .58, w / 2 - .20, -.50, -.36, .46, .80, (.40, .17, .12), .06)
    [m.bx(x - .03, x + .03, y - .03, y + .03, 0, .11, "smooth", WOOD[1], .004) for x in (-w / 2 + .06, w / 2 - .06) for y in (-.82, -.1)]; return m
def bed(c, w=1.5, wood=WOOD[0]):
    m = MB(2); m.bx(-w / 2 - .04, w / 2 + .04, -.06, 0, 0, 1.12, "smooth", wood, .012); m.bx(-w / 2 - .03, w / 2 + .03, -2.06, -2.0, 0, .62, "smooth", wood, .012); m.bx(-w / 2, w / 2, -2.0, -.06, .22, .32, "smooth", wood, .004); soft(m, -w / 2 + .01, w / 2 - .01, -1.99, -.07, .30, .56, (.72, .70, .65), .05)
    f = lambda u, v: np.stack([(u - .5) * (w + .12), -2.02 + v * 1.45, .60 - .30 * ss(.40, .5, np.abs(u - .5)) + .014 * np.sin(v * 21 + u * 9) + .012 * np.sin(u * 17 - v * 5)], -1); m.grid(f, 20, 14, "cloth", c)
    for x in ((-w / 4, w / 4) if w > 1.2 else (0,)): m.grid(lambda u, v, x=x: np.stack([x + (u - .5) * .66, -.60 + v * .46, .57 + .15 * (np.sin(u * math.pi) * np.sin(v * math.pi)) ** .4 + .10 * v], -1), 8, 6, "cloth", (.74, .72, .68))
    return m
def shelf(wood, s=0, w=.92, H=1.95):
    m = MB(s); r = m.rng; m.boxes([(-w / 2, -w / 2 + .025, -.30, 0, 0, H), (w / 2 - .025, w / 2, -.30, 0, 0, H), (-w / 2, w / 2, -.012, 0, 0, H)] + [(-w / 2, w / 2, -.30, 0, z, z + .022) for z in np.linspace(.06, H - .022, 6)], "smooth", wood, .002)
    for z in np.linspace(.06, H - .022, 6)[:-1]:
        x = -w / 2 + .035; e = w / 2 - .04 - r.uniform(0, .3)
        while x < e:
            t = r.uniform(.022, .048); h_ = r.uniform(.19, .29); m.bx(x, x + t - .002, -.24 + r.uniform(-.02, .02), -.03, z + .022, z + .022 + h_, "paper", r.choice([(.30, .10, .07), (.10, .16, .20), (.55, .47, .33), (.16, .20, .12), (.60, .57, .50), (.35, .24, .12), (.08, .08, .09)]), .002); x += t
        if r.random() < .5: m.bx(e + .04, min(w / 2 - .04, e + .18), -.20, -.06, z + .022, z + .15, "smooth", (.5, .42, .3), .01)
    return m
def dresser(wood, w=1.1, H=.82, tv=False):
    m = MB(3); m.bx(-w / 2, w / 2, -.46, 0, .06, H - .025, "smooth", wood, .004); m.bx(-w / 2 - .02, w / 2 + .02, -.48, 0, H - .025, H, "smooth", wood, .006); k = 3
    for i in range(k):
        for a, b in ((-w / 2 + .03, -.01), (.01, w / 2 - .03)): z0 = .09 + i * (H - .14) / k; m.bx(a, b, -.478, -.44, z0, z0 + (H - .14) / k - .02, "smooth", tone(wood, 1.08), .005); m.bx((a + b) / 2 - .05, (a + b) / 2 + .05, -.50, -.47, z0 + .09, z0 + .105, "brass", (.6, .5, .3), .003)
    if tv: m.bx(-.52, .52, -.27, -.22, H + .05, H + .66, "gloss", (.012, .012, .014), .008); m.bx(-.2, .2, -.34, -.14, H, H + .015, "plastic", (.03, .03, .03)); m.bx(-.04, .04, -.26, -.22, H, H + .08, "plastic", (.03, .03, .03))
    else: m.lathe([(0, 0), (.07, 0), (.10, .10), (.06, .20), (.045, .24), (.055, .26)], "gloss", (.20, .30, .34), 12, -.3, -.24, H); m.bx(.12, .42, -.14, -.10, H, H + .24, "smooth", tone(wood, .6), .006); m.bx(.15, .39, -.145, -.13, H + .03, H + .21, "paper", (.6, .56, .48))
    return m
def dining(wood):
    m = MB(4); m.bx(-.78, .78, -1.30, -.42, .71, .75, "smooth", wood, .01); [m.bx(x - .035, x + .035, y - .035, y + .035, 0, .71, "smooth", wood, .005) for x in (-.70, .70) for y in (-1.22, -.50)]; m.bx(-.70, .70, -1.23, -.49, .62, .71, "smooth", wood, .003)
    for x, y, a in ((-.38, -.36, 0), (.38, -.36, 0), (-.38, -1.36, math.pi), (.40, -1.40, math.pi + .1), (-.98, -.86, math.pi / 2)): m.merge(chair(tone(wood, .92)), trans(x, y, 0) @ rotz(a))
    m.lathe([(0, 0), (.09, 0), (.16, .05), (.17, .07), (.15, .07), (.0, .03)], "gloss", (.62, .60, .55), 16, 0, -.86, .75); [m.lathe([(.038 * math.sin(t), .04 - .038 * math.cos(t)) for t in np.linspace(0, math.pi, 7)], "gloss", c, 9, x, -.86 + y, .785) for x, y, c in ((-.05, .02, (.5, .1, .05)), (.05, .03, (.55, .32, .05)), (.0, -.05, (.35, .42, .08)))]; return m
def chair(wood):
    m = MB(5); m.bx(-.21, .21, -.21, .21, .43, .46, "smooth", wood, .006); [m.bx(x - .018, x + .018, y - .018, y + .018, 0, .43 if y < 0 else .95, "smooth", wood, .003) for x in (-.18, .18) for y in (-.18, .19)]; [m.bx(-.18, .18, .178, .196, z, z + .06, "smooth", wood, .003) for z in (.60, .74, .88)]; return m
def lamp(shade, on=0):
    m = MB(6); m.lathe([(0, 0), (.13, 0), (.13, .02), (.015, .035), (.012, 1.38)], "brass", (.45, .36, .2), 12, 0, -.2); m.lathe([(.20, 1.30), (.13, 1.58)], "cloth", shade, 18, 0, -.2, cap=False); m.lathe([(.128, 1.58), (.198, 1.30)], "cloth", shade, 18, 0, -.2, cap=False); return m
def side(wood, shade):
    m = MB(7); m.bx(-.24, .24, -.44, -.02, .53, .56, "smooth", wood, .005); m.bx(-.22, .22, -.42, -.04, .36, .53, "smooth", wood, .003); [m.bx(x - .018, x + .018, y - .018, y + .018, 0, .5, "smooth", wood, .003) for x in (-.20, .20) for y in (-.40, -.06)]; m.lathe([(0, 0), (.07, 0), (.10, .08), (.05, .22), (.015, .28), (.015, .34)], "gloss", (.52, .50, .45), 14, 0, -.23, .56); m.lathe([(.17, .32), (.10, .55)], "cloth", shade, 18, 0, -.23, .56, cap=False); return m
def coffee(wood):
    m = MB(8); m.bx(-.52, .52, -.28, .28, .38, .42, "smooth", wood, .008); [m.bx(x - .025, x + .025, y - .025, y + .025, 0, .38, "smooth", wood, .004) for x in (-.46, .46) for y in (-.22, .22)]; m.bx(-.46, .46, -.22, .22, .13, .15, "smooth", wood, .003); m.bx(-.32, -.08, -.12, .06, .42, .45, "paper", (.45, .2, .12), .003); m.bx(-.30, -.10, -.10, .05, .45, .47, "paper", (.6, .56, .46), .003); m.lathe([(0, 0), (.036, 0), (.042, .09), (.036, .09), (.033, .01)], "gloss", (.7, .68, .62), 12, .2, .05, .42); return m
def kitchen(front, top, w=2.4):
    m = MB(9); m.bx(-w / 2, w / 2, -.58, 0, .10, .87, "smooth", tone(front, .9), .003); m.bx(-w / 2 - .02, w / 2 + .02, -.63, 0, .87, .91, "gloss", top, .006); n = round(w / .6); e = np.linspace(-w / 2, w / 2, n + 1)
    for a, b in zip(e, e[1:]): m.bx(a + .01, b - .01, -.60, -.57, .13, .85, "smooth", front, .006); m.bx(b - .07, b - .055, -.62, -.60, .62, .76, "chrome", (.7, .7, .7), .002)
    for a, b in zip(e, e[1:]):
        if abs((a + b) / 2) > .5: m.bx(a, b, -.33, 0, 1.45, 2.12, "smooth", tone(front, .92), .003); m.bx(a + .01, b - .01, -.35, -.32, 1.46, 2.11, "smooth", front, .006)
    m.bx(-.28, .10, -.50, -.12, .905, .915, "chrome", (.6, .6, .6)); m.tube([(-.09, -.09, .91), (-.09, -.09, 1.18), (-.09, -.14, 1.24), (-.09, -.24, 1.22), (-.09, -.27, 1.16)], .011, "chrome", (.7, .7, .7), 8); m.lathe([(0, 0), (.08, 0), (.10, .08), (.085, .17), (.03, .19), (0, .19)], "gloss", (.36, .06, .04), 14, .5, -.3, .91); m.cyl(-.55, -.25, .91, 1.10, .06, "gloss", (.62, .58, .48), 12); m.cyl(-.70, -.25, .91, 1.06, .055, "gloss", (.62, .58, .48), 12); return m
def fridge(): m = MB(10); m.bx(-.36, .36, -.66, 0, .03, 1.75, "gloss", (.70, .70, .67), .02); m.bx(-.365, .365, -.70, -.66, .04, 1.18, "gloss", (.72, .72, .69), .015); m.bx(-.365, .365, -.70, -.66, 1.20, 1.75, "gloss", (.72, .72, .69), .015); [m.bx(-.32, -.295, -.745, -.71, a, b, "chrome", (.7, .7, .7), .005) for a, b in ((.75, 1.12), (1.26, 1.55))]; m.bx(-.02, .12, -.703, -.70, 1.3, 1.48, "paper", (.70, .62, .35)); m.bx(.14, .24, -.703, -.70, 1.36, 1.5, "paper", (.35, .5, .6)); return m
def picture(col, w=.62, h=.48, s=0):
    m = MB(s); f = WOOD[s % 4]; m.boxes([(-w / 2, w / 2, -.028, 0, -h / 2, -h / 2 + .035), (-w / 2, w / 2, -.028, 0, h / 2 - .035, h / 2), (-w / 2, -w / 2 + .035, -.028, 0, -h / 2, h / 2), (w / 2 - .035, w / 2, -.028, 0, -h / 2, h / 2)], "smooth", f, .004); m.quads([[(-w / 2, -.008, -h / 2), (w / 2, -.008, -h / 2), (w / 2, -.008, h / 2), (-w / 2, -.008, h / 2)]], "paper", (.74, .72, .66), out=(0, -1, 0)); a, b = w / 2 - .09, h / 2 - .08; F = lambda u, v: np.stack([(u - .5) * 2 * a, u * 0 - .010, (v - .5) * 2 * b], -1)
    X = np.linspace(0, 1, 13); U, V = np.meshgrid(X, X, indexing="ij"); P = F(U, V); Q = np.stack([P[:-1, :-1], P[1:, :-1], P[1:, 1:], P[:-1, 1:]], 2).reshape(-1, 4, 3); q = Q.reshape(-1, 3); v = q[:, 2] / b * .5 + .5; hz = .42 + .22 * fbm(np.stack([q[:, 0] * 6, q[:, 0] * 0 + s, q[:, 0] * 0], 1), 2, s); t = ss(-.03, .03, v - hz)[:, None]; C = np.array(col) * (.7 + .7 * fbm(q * 22, 2, s)[:, None]) * (1 - t) + np.array((.42, .48, .50)) * (.75 + .5 * v[:, None]) * t; m.quads(Q, "paper", C.reshape(-1, 4, 3).clip(0, 1), out=(0, -1, 0)); return m
def rug(c, w=2.3, d=1.5):
    m = MB(11); m.bx(-w / 2, w / 2, -d / 2, d / 2, .001, .012, "cloth", c, .003); m.bx(-w / 2 + .10, w / 2 - .10, -d / 2 + .10, d / 2 - .10, .010, .0135, "cloth", (.55, .47, .35), .001); m.bx(-w / 2 + .17, w / 2 - .17, -d / 2 + .17, d / 2 - .17, .010, .0150, "cloth", tone(c, 1.2), .001); return m
def plant(s=0):
    m = MB(s); r = m.rng; m.lathe([(0, 0), (.12, 0), (.16, .26), (.145, .26), (.14, .22), (0, .22)], "clay", (.55, .50, .42), 14, 0, -.25)
    for i in range(17):
        a = r.uniform(0, 6.28); L = r.uniform(.45, .85); out = r.uniform(.18, .55); w = r.uniform(.035, .06); d = np.array([math.cos(a), math.sin(a)]); n = np.array([-d[1], d[0]])
        def F(u, v, d=d, n=n, L=L, out=out, w=w): t = u; k = np.sin(np.clip(t * 1.0, 0, 1) * math.pi) ** .6 * w * (v - .5) * 2; x = (d[0] * out * t ** 1.4 + n[0] * k) * .62; y = d[1] * out * t ** 1.4 + n[1] * k - .25; y = np.where(y > -.10, -.10 + .06 * np.tanh((y + .10) / .06), y); return np.stack([x, y, .22 + L * (t - .30 * t ** 3) + np.abs(v - .5) * w * .6], -1)
        m.grid(F, 7, 2, "matte", tone((.07, .15, .05), r.uniform(.7, 1.3)))
    return m
def crib(): m = MB(12); w = (.72, .70, .64); m.boxes([(x - .02, x + .02, y - .02, y + .02, 0, 1.0) for x in (-.62, .62) for y in (-.70, -.04)] + [(-.62, .62, y - .015, y + .015, z, z + .04) for y in (-.70, -.04) for z in (.32, .92)] + [(x - .007, x + .007, y - .007, y + .007, .34, .93) for x in np.linspace(-.56, .56, 13) for y in (-.70, -.04)], "smooth", w, .003); soft(m, -.60, .60, -.68, -.06, .36, .50, (.55, .62, .60), .03); return m
def desk(wood): m = MB(13); m.bx(-.62, .62, -.62, 0, .72, .75, "smooth", wood, .005); m.bx(.22, .60, -.58, -.02, .06, .72, "smooth", wood, .004); [m.bx(-.60, -.55, y, y + .05, 0, .72, "smooth", wood, .003) for y in (-.60, -.08)]; m.bx(-.30, .22, -.24, -.20, .84, 1.16, "gloss", (.012, .012, .014), .006); m.bx(-.08, .0, -.22, -.18, .75, .86, "plastic", (.05, .05, .05)); m.bx(-.26, .16, -.46, -.32, .75, .77, "plastic", (.08, .08, .08), .004); m.merge(chair(tone(wood, .8)), trans(-.05, -.82, 0) @ rotz(math.pi + .3)); m.bx(.34, .52, -.40, -.16, .75, .86, "paper", (.6, .56, .5), .003); return m
SH = [(.78, .70, .52), (.62, .56, .46), (.70, .66, .58)]; PIC = [(.16, .20, .09), (.34, .24, .12), (.10, .20, .26), (.40, .30, .16), (.22, .10, .08), (.24, .30, .16)]
def piece(n, i):
    """name, variant -> builder"""
    f = FAB[i % len(FAB)]; w = WOOD[i % 4]
    return dict(sofa=lambda: sofa(f), arm=lambda: sofa(f, .80), bed=lambda: bed([(.45, .50, .52), (.55, .30, .22), (.60, .57, .48), (.22, .28, .34)][i % 4], 1.5, w), kid=lambda: bed([(.20, .36, .48), (.60, .42, .14), (.45, .16, .14), (.30, .45, .30)][i % 4], .95, w), shelf=lambda: shelf(w, i), dresser=lambda: dresser(w), tv=lambda: dresser(w, 1.4, .52, True), dining=lambda: dining(w), lamp=lambda: lamp(SH[i % 3]), side=lambda: side(w, SH[i % 3]), coffee=lambda: coffee(w),
        kitchen=lambda: kitchen([(.70, .69, .64), (.40, .26, .14), (.30, .38, .34), (.56, .50, .40)][i % 4], [(.12, .12, .13), (.55, .50, .42), (.40, .38, .36)][i % 3]), fridge=fridge, picture=lambda: picture(PIC[i % 6], [.62, .8, .46][i % 3], [.48, .56, .6][i % 3], i), rug=lambda: rug(FAB[(i + 2) % 6]), plant=lambda: plant(i), crib=crib, desk=lambda: desk(w))[n]()
NV = dict(sofa=6, arm=6, bed=4, kid=4, shelf=4, dresser=4, tv=3, dining=3, lamp=3, side=3, coffee=3, kitchen=4, fridge=1, picture=6, rug=6, plant=2, crib=1, desk=3); WD = dict(sofa=2.1, arm=.95, bed=1.62, kid=1.05, shelf=.95, dresser=1.16, tv=1.46, dining=2.3, lamp=.42, side=.52, kitchen=2.45, fridge=.78, plant=.6, crib=1.3, desk=1.3); DP = dict(sofa=.95, arm=.95, bed=2.1, kid=2.1, shelf=.32, dresser=.52, tv=.52, dining=1.75, lamp=.42, side=.48, kitchen=.68, fridge=.74, plant=.5, crib=.75, desk=1.2)
SET = dict(living=["sofa", "tv", "lamp", "shelf", "arm", "plant", "side"], dining=["dining", "dresser", "shelf", "plant"], kitchen=["kitchen", "fridge", "dining"], bedroom=["bed", "dresser", "side", "lamp"], kids=["kid", "shelf", "desk", "dresser"], study=["desk", "shelf", "arm", "lamp", "shelf"], nursery=["crib", "arm", "dresser", "lamp"])
# Rooms whose furniture comes from HOUSE's area ROOMS: house id -> True (all rooms) or a set of numbers in h.roomlist. Entered only after HOUSE's mail "ROOMS imported", else the room stands empty.
# Walls, floor, ceiling, curtains and blinds stay here, only the STREET_r_* pieces are left out. All other rooms keep exactly the pieces they have.
ROOMS_BY_HOUSE = {}
def furnish(h, l, add):
    """add(name, variant, M local to the house)"""
    r = random.Random(zlib.crc32(l["id"].encode()) + 91); n = 0; up = 0; first = True
    zs = sorted({round(q["zf"], 1) for q in h.roomlist})
    for i, q in enumerate(h.roomlist):
        h.room = i; a, b, c, d = q["r"]; zf, zc = q["zf"], q["zc"]
        if min(b - a, d - c) < 1.5 or zc - zf < 1.9: continue
        lo = zf < zs[0] + 1.6 and zf < 2.2; k = q["kind"] if q["kind"] in SET else (("living" if q["front"] and first else r.choice(("dining", "study", "living"))) if q["front"] and lo else r.choice(("kitchen", "dining", "study")) if lo else r.choice(("bedroom", "bedroom", "kids", "study", "nursery"))); first = first and not (lo and q["front"]); used = []; r0 = q.get("ops", {})
        # walls: name -> (point on the wall for s along it, length, turn, has windows). pieces face into the room
        Wl = dict(N=(lambda s: (a + s, d), b - a, 0.), S=(lambda s: (b - s, c), b - a, math.pi), E=(lambda s: (b, d - s), d - c, -math.pi / 2), W=(lambda s: (a, c + s), d - c, math.pi / 2)); inn = [w for w in "NEWS" if not q["ext"][w]]; ext = [w for w in "EWNS" if q["ext"][w]]; r.shuffle(inn); inn.sort(key=lambda w: 0 if (w == "N" and q["ext"]["S"]) or (w == "S" and q["ext"]["N"]) else 1); free = {w: [(.06, Wl[w][1] - .06)] for w in "NSEW"}; box = []
        def tryput(nm, walls):
            w_, dp = WD[nm], DP[nm]
            for wl in walls:
                P, L, t = Wl[wl]; other = (d - c) if wl in "NS" else (b - a)
                if dp > other - .5: continue
                for (s0, s1) in sorted(free[wl], key=lambda f: f[0] - f[1]):
                    if s1 - s0 < w_ + .06: continue
                    for _ in range(5):
                        s = r.uniform(s0 + w_ / 2 + .02, s1 - w_ / 2 - .02); x, y = P(s); u = np.array([math.cos(t), math.sin(t)]); v = np.array([-math.sin(t), math.cos(t)]); cs = [np.array([x, y]) + u * e * w_ / 2 - v * g for e in (-1, 1) for g in (.0, dp)]; X0, X1, Y0, Y1 = min(p[0] for p in cs), max(p[0] for p in cs), min(p[1] for p in cs), max(p[1] for p in cs)
                        if X0 < a - .02 or X1 > b + .02 or Y0 < c - .02 or Y1 > d + .02 or any(X0 < B[1] - .02 and X1 > B[0] + .02 and Y0 < B[3] - .02 and Y1 > B[2] + .02 for B in box): continue
                        box.append((X0, X1, Y0, Y1)); add(nm, r.randrange(NV[nm]), trans(x - v[0] * .02, y - v[1] * .02, zf) @ rotz(t)); return wl, s
            return None
        for nm in SET[k]:
            g = tryput(nm, inn if nm in ("shelf", "tv", "fridge", "kitchen", "bed", "kid") else inn + ext if nm not in ("dining",) else inn)
            if g: n += 1
            if g and nm == "sofa":
                P, L, t = Wl[g[0]]; x, y = P(g[1]); v = np.array([-math.sin(t), math.cos(t)])
                if ((d - c) if g[0] in "NS" else (b - a)) > 2.6: add("rug", r.randrange(6), trans(x - v[0] * 1.45, y - v[1] * 1.45, zf) @ rotz(t)); add("coffee", r.randrange(3), trans(x - v[0] * 1.42, y - v[1] * 1.42, zf) @ rotz(t)); box.append((x - v[0] * 1.42 - .6, x - v[0] * 1.42 + .6, y - v[1] * 1.42 - .6, y - v[1] * 1.42 + .6)); n += 2
        for wl in inn[:2]:                                       # pictures at eye height
            if k == "kitchen": break
            P, L, t = Wl[wl]
            for s in ([L / 2] if L < 3 else [L * .3, L * .68]):
                if r.random() < .75 and not (wl in "NS" and abs(s - L / 2) < .2 and L > 3): x, y = P(s); add("picture", r.randrange(6), trans(x, y, zf + 1.62) @ rotz(t)); n += 1
    return n
def build(HS, MT, put):
    K = {}; n = 0; c = {}
    for id, h in HS.items():
        l = lots.L[id]
        if l.get("reno"): continue
        H = trans(l["x"], l["y"], h.z0) @ rotz(math.radians(l["rz"]))
        def add(nm, i, M):
            c[nm] = c.get(nm, 0) + 1; out = ROOMS_BY_HOUSE.get(id, ())
            if out is True or h.room in out: return
            if (nm, i) not in K: K[nm, i] = piece(nm, i).mesh(f"room_{nm}_{i}", MT)
            put(f"STREET_r_{nm}{i}_{id}_{c[nm]}", K[nm, i], H @ M, ue_col=0, ue_shadow=0)
        if h.roomlist: n += furnish(h, l, add)
    return n, len(K), c
if __name__ == "__main__":
    import pickle, os, time; H_ = os.path.dirname(os.path.abspath(__file__)); T = [0]; MB.mesh = lambda s, name, mats: (T.__setitem__(0, T[0] + s.tris()), print(name, s.tris(), end="  "))[1]; t = time.time()
    HS = {i: pickle.load(open(f"{H_}/cache/{i}.pkl", "rb")) for i in lots.L if lots.L[i]["kind"] != "playground"}; print(); print(build(HS, None, lambda *a, **k: None), "unique tris", T, time.time() - t); print("rooms", sum(len(h.roomlist or []) for h in HS.values()))
