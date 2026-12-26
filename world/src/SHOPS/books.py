"""BOOKS: Foxed Pages, no. 137.  ./bl.sh - ../../world/src/SHOPS/books.py"""
import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; import parts as pt
S = Shop("BOOKS", "bookshop", 21); u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; r = S.R; K = Books(5); T0 = time.time(); NB = 0; CU = 4.628
shell(S, "wood_floor_books", "plaster_green", "ceiling", "oak_dark", front="plaster_green", swap=True)
partition(S, (5.5, 12.8), (u1, 12.8), "plaster_green", "oak_dark", door=(.28, 1.16), back="plaster_cream", trim2="paint_cream"); partition(S, (5.5, v1), (5.5, 12.8), "plaster_green", "oak_dark", back="plaster_cream", trim2="paint_cream")
polL, wb = window_board(S, "l", .95, "oak_dark", "oak_dark"); polR, wb = window_board(S, "r", .95, "oak_dark", "oak_dark")
def cases(name, loc, rot, n, w, d, h, ns, wood="oak_dark", sign=None, fill=1., big=False, solid=True, empty=0):
    """n bookcase sections side by side, fronts towards local -y"""
    global NB; b = B(); L = n * w
    with b.at(loc, rot):
        for i in range(n):
            x = (i - (n - 1) / 2) * w
            with b.at((x, 0, 0)):
                z = shelf(b, w, d, h, ns, wood, top=False); st = (h - .08 - .022) / ns - .024
                for j, q in enumerate(z):
                    hm = st if j < ns - 1 else h - q - .03
                    if r.random() < .05 and q < 1.6 and q > .7:      # a few covers facing out
                        x_ = -w / 2 + .11; 
                        while x_ < w / 2 - .09: K.show(b, (x_, -d + .06 + r.uniform(0, .02), q + .001), r.gauss(0, 3), r.choice([k for k in K.cv[1] if k[0] == "c"]), r.uniform(6, 11)); x_ += .165; NB += 1
                    else: NB += K.row(b, -w / 2 + .024, w / 2 - .024, -d + .014 + r.uniform(0, .012), q, hm, full=r.choice([1., 1., .97, .9]) * fill)
        b.box((L + .05, d + .035, .035), (0, -d / 2 - .008, h + .0175), m(wood), b=.007); b.sweep([(0, 0), (.012, .004), (.02, .02), (.034, .034), (.034, .045), (0, .045)], [(L / 2 + .02, 0), (L / 2 + .02, -d - .02), (-L / 2 - .02, -d - .02), (-L / 2 - .02, 0)], m(wood)) if False else None
        for k, s_ in enumerate(sign or []): x = (k + .5) / len(sign) * L - L / 2; b.box((.36, .014, .092), (x, -d - .016, h - .02), m("oak_dark"), b=.003); picture(b, "BOOKSHOP", "sub_" + s_.replace("_", " "), w=.34, loc=(x, -d - .0238, h - .02))
    shade(b, lambda P: 1 - .22 * np.clip(1 - P[:, 2] / .5, 0, 1)); S.add(b, name)
    if solid: a = math.radians(rot); c = lambda x, y: (loc[0] + x * math.cos(a) - y * math.sin(a), loc[1] + x * math.sin(a) + y * math.cos(a)); p, q = c(-L / 2, -d), c(L / 2, 0); S.solid((min(p[0], q[0]), min(p[1], q[1]), 0), (max(p[0], q[0]), max(p[1], q[1]), h))
# the stacks: four double rows either side of the middle aisle, with a cross aisle half way
subs = iter(["FICTION_A-F", "FICTION_G-M", "FICTION_N-S", "FICTION_T-Z", "CRIME", "POETRY", "HISTORY", "NATURE", "TRAVEL", "COOKERY", "SCIENCE_&_STARS", "ART", "BIOGRAPHY", "MUSIC", "DICTIONARIES", "UNSORTED"])
for v in (5.0, 8.6):
    for ua, ub in ((1.69, 2.29), (3.38, 3.98), (5.28, 5.88), (6.88, 7.455)):
        um = (ua + ub) / 2; vm = v + 1.35; d = (ub - ua) / 2 - .008; cases(f"BOOKS_row_{ua:.0f}_{v:.0f}a", (um - .004, vm, 0), -90, 3, .9, d, 2.32, 7, sign=[next(subs)]); cases(f"BOOKS_row_{ua:.0f}_{v:.0f}b", (um + .004, vm, 0), 90, 3, .9, d, 2.32, 7)
        b = B()      # end panels, one of them with notes
        for y, sg in ((v - .012, -1), (v + 2.712, 1)): b.box((ub - ua + .03, .024, 2.36), (um, y, 1.18), m("oak_dark"), b=.004, grain="z"); [b.box((ub - ua - .10, .008, zz), (um, y + sg * .014, zc), m("oak_dark"), b=.003, grain="z", edge=.6) for zz, zc in ((.95, .62), (.95, 1.70))]
        k = r.randrange(10); [picture(b, "BOOKSHOP", f"card{(k + j) % 10}", w=.12, loc=(um + x, v - .034, z), rot=(0, r.gauss(0, 4), 0), curl=.004) for j, (x, z) in enumerate(((-.09, 1.62), (.08, 1.55), (-.05, 1.42), (.10, 1.36)))] if v < 6 else None; S.add(b, f"BOOKS_end_{ua:.0f}_{v:.0f}")
# walls
cases("BOOKS_wall_l1", (u0, 6.2, 0), 90, 4, .95, .29, 2.95, 9, sign=["HISTORY", "NATURE"]); cases("BOOKS_wall_l2", (u0, 10.0, 0), 90, 4, .95, .29, 2.95, 9, sign=["TRAVEL", "MAPS"]); cases("BOOKS_wall_l3", (u0, 14.3, 0), 90, 4, .92, .29, 2.95, 9, sign=["RARE_&_FRAGILE"])
cases("BOOKS_wall_r1", (u1, 6.0, 0), -90, 4, .95, .29, 2.95, 9, sign=["CRIME", "COOKERY"]); cases("BOOKS_wall_r2", (u1, 9.8, 0), -90, 4, .95, .29, 2.95, 9, sign=["ART", "MUSIC"])
cases("BOOKS_back_l", (1.23, v1, 0), 0, 2, .72, .30, 2.95, 9); cases("BOOKS_back_r", (4.70, v1, 0), 0, 2, .72, .30, 2.95, 9, sign=["POETRY"]); cases("BOOKS_part", (5.5, 14.75, 0), -90, 4, .88, .28, 2.95, 9, sign=["CHILDREN", "BIOGRAPHY"]); cases("BOOKS_part_f", (7.75, 12.8, 0), 0, 2, .85, .28, 2.7, 8, sign=["DICTIONARIES"])
print("BY books", NB, round(time.time() - T0, 1), "s")
cov = [k for k in K.cv[1] if k[0] == "c"]
# ------------------------------------------------------------------ front: dollar table, till desk
b = B()
def table(b, u, v, w, d, h, rot=0, wood="worn_top", drawer=True):
    with b.at((u, v, 0), rot):
        n = 5; [b.box((w, d / n - .001, .032), (0, -d / 2 + (i + .5) * d / n, h - .016), m(wood), b=.004) for i in range(n)]; [b.box((w - .14, .022, .10), (0, s * (d / 2 - .07), h - .085), m(wood), b=.003) for s in (-1, 1)]; [b.box((.022, d - .14, .10), (s * (w / 2 - .07), 0, h - .085), m(wood), b=.003) for s in (-1, 1)]
        for x in (-1, 1):
            for y in (-1, 1): b.lathe([(.018, 0), (.026, .02), (.022, .05), (.030, .30), (.024, .40), (.034, .44), (.034, .47), (.026, .49)], m(wood), (x * (w / 2 - .07), y * (d / 2 - .07), 0), seg=20); b.box((.066, .066, h - .52), (x * (w / 2 - .07), y * (d / 2 - .07), .49 + (h - .52) / 2), m(wood), b=.003, grain="z")
table(b, 2.15, 2.75, 1.7, .85, .74)
with b.at((2.15, 2.75, .74)):
    for i in range(3):      # shallow boxes with books standing spine up
        x = -.56 + i * .56; w, d, h = .50, .58, .15
        with b.at((x, .08, 0), r.gauss(0, 2)): [b.box((w, .012, h), (0, s * d / 2, h / 2 + .001), m("pine"), b=.002) for s in (-1, 1)]; [b.box((.012, d, h), (s * w / 2, 0, h / 2 + .001), m("pine"), b=.002) for s in (-1, 1)]; b.box((w, d, .008), (0, 0, .005), m("pine"), b=.001)
        for c_ in (-.12, .12):
            y = -d / 2 + .02
            while y < d / 2 - .04:
                q = K.pick(lambda v: v[4] < .035 and v[5] < .215 and v[7] in ("band", "paper", "jacket")); X_ = mat4((x + c_ - q[2][5] / 2, .08 + y, .012), 0) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1))); K.book(b, q, X_ @ mat4((0, .152, 0)) @ Matrix.Diagonal((1, -1, 1, 1)) if False else mat4((x + c_ - q[2][5] / 2, .08 + y, .012 + .15), (0, 0, 0)) @ Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, -1, 0, 0), (0, 0, 0, 1))), d=.145); y += q[2][4] + .0008
    picture(b, "BOOKSHOP", "n_1", w=.24, loc=(0, -.36, .13), rot=(-10, 0, 0)); b.box((.10, .05, .02), (0, -.34, .01), m("oak"))
S.solid((1.30, 2.33, 0), (3.0, 3.17, .78))
[K.pile(b, (u, v, 0), n, a, c) for u, v, n, a, c in ((1.45, 2.72, 11, 80, "c3"), (2.0, 2.92, 14, 95, "c9"), (2.62, 2.62, 9, 100, "c12"), (2.75, 2.95, 12, 85, "c20"))]
S.add(b, "BOOKS_dollar_table")
DU, DV = 6.35, 2.75; b = B()      # till desk, customers stand at -u
with b.at((DU, DV, 0), -90):
    L = 1.9; b.box((L, .70, .04), (0, .35, .94), m("worn_dark"), b=.009); b.box((L - .06, .62, .86), (0, .35, .49), m("oak_dark"), b=.003); b.box((L - .02, .66, .08), (0, .35, .04), m("oak_dark")); [b.box((.075, .016, .80), (x, .034, .50), m("oak_dark"), b=.003, grain="z") for x in np.linspace(-L / 2 + .07, L / 2 - .07, 4)]; [b.box((L - .06, .016, .075), (0, .034, z), m("oak_dark"), b=.003) for z in (.135, .87)]
    picture(b, "BOOKSHOP", "n_buy", w=.24, loc=(-.55, .022, .62)); b.box((.34, .24, .005), (.02, .40, .963), m("leather_green"), b=.001); q, D_ = atlas("BOOKSHOP"); led = D_["ledger"]; b.sheet(lambda a, e: (.02 + (a - .5) * .30, .40 + (e - .5) * .21, .972 + .010 * math.sin(math.pi * abs(2 * a - 1)) ** .7), 20, 4, q, tuple(led[:4])); b.sheet(lambda a, e: (.02 + (a - .5) * .305, .40 + (e - .5) * .213, .966), 2, 2, m("pages"), (0, 0, .3, .2)); b.tube([(.16, .33, .982), (.05, .37, .984)], .0035, m("ceramic_dark"), seg=8)
    picture(b, "BOOKSHOP", "n_bell", w=.13, loc=(.33, .10, .995), rot=(-14, 0, 0)); picture(b, "BOOKSHOP", "n_cat", w=.11, loc=(-.86, .022, .62), rot=(0, 3, 0))
S.solid((DU, DV - .95, 0), (DU + .7, DV + .95, .96)); L2 = lambda x, y, z: (DU + y, DV - x, z)
S.put("till_old", L2(.62, .42, .96), -90, .88); S.put(pt.bell(), L2(.36, .17, .96), 0, solid=1, name="BOOKS_bell"); S.put("lamp_desk", L2(-.10, .60, .96), 200) ; S.put(pt.cup("stoneware_blue", .6), L2(-.28, .30, .96), 60); S.put("spectacles", L2(.05, .24, .985), -110); S.put("magnifier", L2(-.28, .50, .96), 20)
K.pile(b, L2(-.62, .33, .96), 8, -85, "c15"); K.pile(b, L2(-.86, .40, .96), 5, -95); S.add(b, "BOOKS_desk"); S.put("chair_green", (DU + 1.25, DV + .1, 0), -80)
S.put("cabinet_paint", (0, 0, -9)) if False else None; S.put("side_table", (8.35, 2.0, 0), -90); sh = bring.dims(bring.get("side_table"))[2]; S.put("gramophone", (8.35, 2.0, sh), -70, .9); S.solid((8.05, 1.7, 0), (u1, 2.3, sh)); S.put("globe_floor", (3.35, 1.55, 0), 0, 1.6) if False else None
b = B(); S.put(pt.frame("chart", "BOOKSHOP", 1.35, "wood_red", .035), (u1 - .004, 3.0, 1.95), -90); [S.put(pt.frame(f"plate{i}", "BOOKSHOP", .34, "paint_black", .018), (u0 + .004, 1.45 + i * .46, 1.75 + .02 * (i % 2)), 90) for i in range(4)]; S.put(pt.clock(.16, "oak_dark"), (6.9, 12.796, 2.72)) if False else None
with b.at((4.30, 1.37 + .10, 1.45), 180): pass
picture(b, "BOOKSHOP", "sub_OFFICE", w=.26, loc=(6.22, 12.784, 2.32)); picture(b, "BOOKSHOP", "n_ladder", w=.15, loc=(u0 + .315, 12.75, 1.62), rot=90); picture(b, "BOOKSHOP", "n_chair", w=.17, loc=(3.9, v1 - .32, 1.35)) if False else None; S.add(b, "BOOKS_notes"); S.put(pt.doorbell(), (CU - .3, 1.37 + .115, 2.36), 180)
# ------------------------------------------------------------------ windows
b = B(); 
for u, v, n, a, c in ((1.0, .62, 7, -10, "c6"), (2.75, .60, 5, 12, "c22"), (6.75, .62, 8, 8, "c30"), (8.1, .55, 6, -14, "c1")): K.pile(b, (u, v, wb), n, a, c)
x = [(u, v) for u, v in ((.62, .42), (1.42, .40), (1.66, .44), (1.90, .40), (2.14, .44), (2.40, .38), (3.05, .42), (6.42, .42), (7.22, .40), (7.46, .44), (7.70, .40), (8.48, .42))]; ks = r.sample(cov, len(x)); [K.show(b, (u, v, wb), r.gauss(0, 9), k, 14) for (u, v), k in zip(x, ks)]
picture(b, "BOOKSHOP", "p_ghost", w=.30, loc=(3.05, .72, wb + .22), rot=(-8, 0, 0)); S.add(b, "BOOKS_window"); S.put("globe", (1.95, .68, wb), 40); S.put("plant_c", (.45, .75, wb), 0); S.put("cat_statue", (7.45, .72, wb), 10, .5) if False else None; S.put("chess", (7.55, .68, wb), 20, .62); S.put("candle", (6.45, .74, wb)); S.put("plant_c", (8.5, .75, wb), 90)
# ------------------------------------------------------------------ piles on the floor, out of the way
b = B(); P_ = [(3.22, 4.86, 10, 5, "c2"), (6.02, 4.84, 13, -8, "c8"), (1.52, 4.86, 8, 12, None), (2.98, 8.42, 9, 0, "c11"), (6.06, 11.46, 12, 180, None), (3.25, 11.48, 14, 175, "c17"), (7.62, 4.84, 11, 4, "c25"), (.62, 4.12, 16, 88, None), (.62, 3.86, 9, 95, "c28"), (8.42, 4.02, 12, -92, None), (5.05, 11.9, 15, -80, "c5"), (5.1, 12.25, 8, -100, None), (.9, 16.1, 10, 40, "c19"), (4.95, 12.65, 11, -90, "c18"), (7.0, 12.36, 13, 3, None), (8.3, 12.34, 9, -5, "c14")]
for u, v, n, a, c in P_: K.pile(b, (u, v, .001), n, a, c); S.solid((u - .11, v - .09, 0), (u + .11, v + .09, n * .028))
S.add(b, "BOOKS_piles")
# ------------------------------------------------------------------ reading corner by the rear window
ru = S.J["rear_window"]["u"]; b = B(); q = m("rug_b"); b.sheet(lambda a, e: (2.75 + (a - .5) * 2.7, 14.2 + (e - .5) * 1.9, .006 + .002 * math.sin(a * 8) * math.sin(e * 5)), 12, 10, q, (0, 0, 1, 1)); S.add(b, "BOOKS_rug"); b = B()
b.box((1.62, .56, .045), (ru, v1 - .28, .46), m("worn_top"), b=.008); b.box((1.56, .03, .40), (ru, v1 - .52, .23), m("oak_dark"), b=.003); [b.box((.03, .52, .42), (ru + s * .77, v1 - .27, .22), m("oak_dark"), b=.003) for s in (-1, 1)]; S.solid((ru - .82, v1 - .57, 0), (ru + .82, v1, .5)); [b.box((.70, .02, .30), (ru + s * .38, v1 - .54, .23), m("oak_dark"), b=.004, edge=.65) for s in (-1, 1)]
S.put(pt.cushion(1.52, .50, .08, "leather_red"), (ru, v1 - .28, .482)); S.put("cat_sleep_a", (ru + .42, v1 - .29, .555), 15, 1.15); S.put("pillow_a", (ru - .56, v1 - .20, .55), 12, .6)
S.put("sofa_old", (1.32, 13.55, 0), 90) if False else S.put("armchair", (1.45, 14.55, 0), -55 + 0, 1.05); S.solid((1.05, 14.15, 0), (1.85, 14.95, .5)); S.put("side_table_tall", (1.0, 13.6, 0), 0, .8); sz = bring.dims(bring.get("side_table_tall"))[2] * .8; S.solid((.85, 13.45, 0), (1.15, 13.75, sz)); S.put("lamp_cloth", (1.0, 13.6, sz), 30, .9)
S.put("rocking", (4.15, 14.7, 0), 60); S.solid((3.8, 14.35, 0), (4.5, 15.05, .5)); S.put("table_coffee_round", (2.75, 14.25, 0), 0, .78); ch = bring.dims(bring.get("table_coffee_round"))[2] * .78; S.solid((2.4, 13.9, 0), (3.1, 14.6, ch))
q, D_ = atlas("BOOKSHOP"); op = D_["open_a"]      # the open book
with b.at((2.72, 14.18, ch), 200): b.sheet(lambda a, e: ((a - .5) * .29, (e - .5) * .205, .010 + .016 * math.sin(math.pi * min(1, abs(2 * a - 1) * 1.05)) ** .6 * (1 - .35 * abs(2 * a - 1))), 36, 6, q, tuple(op[:4])); b.sheet(lambda a, e: ((a - .5) * .292, (e - .5) * .207, .009 + .012 * (1 - abs(2 * a - 1)) * 0), 2, 2, m("pages"), (0, 0, .3, .2)); b.box((.302, .216, .003), (0, 0, .0015), m("leather_red"), b=.001); [b.box((.0015, .205, .012), (s * .1455, 0, .008), m("pages"), b=.0002) for s in (-1, 1)]; b.box((.006, .24, .0006), (.03, -.01, .0275), m("plastic_red"), rot=(3, 0, 4), b=.0001)
S.put(pt.saucer("ceramic_blue"), (2.98, 14.36, ch)); S.put(pt.cup("ceramic_blue", .7), (2.98, 14.36, ch + .0045), 30); K.pile(b, (2.52, 14.42, ch), 4, 30, "c10"); K.pile(b, (1.02, 13.42, 0), 5, 20)
# rolling ladder against the left wall shelves
with b.at((u0 + .31, 12.95, 0), 90):
    a = 13.; ln = 2.72; tl = lambda x, t: (x, -.02 - (ln * t) * 0 - .60 * (1 - t), ln * t); [b.tube([tl(x, 0), tl(x, 1.02)], .018, m("oak"), seg=8) if False else b.box((.03, .055, ln * 1.04), (x, -.32, ln / 2), m("oak"), rot=(-math.degrees(math.atan2(.60, ln)), 0, 0), b=.004) for x in (-.21, .21)]
    for i in range(9): t = (i + .7) / 9.2; p = tl(0, t); b.box((.40, .075, .022), (0, p[1] + .0, p[2]), m("oak"), b=.004)
    b.tube([(-1.75, -.02, 2.66), (1.75, -.02, 2.66)], .012, m("brass"), seg=12); [b.lathe([(0, 0), (.02, 0), (.02, .01), (.012, .02), (0, .02)], m("brass"), (x, .0, 2.66), rot=(90, 0, 0), seg=14) for x in (-1.7, 0, 1.7)]; [b.tube([(x, -.01, 2.66 + .012), (x, -.05, 2.69), (x, -.05, 2.60)], .006, m("brass"), seg=8) for x in (-.21, .21)]; [b.cyl(.035, .02, (x - .01, -.62, .035), m("rubber"), rot=(0, 90, 0), seg=20) for x in (-.21, .21)]
S.solid((u0 + .3, 12.72, 0), (u0 + .95, 13.18, 1.0)); S.add(b, "BOOKS_corner")
# ------------------------------------------------------------------ office behind the partition
b = B(); table(b, 7.6, 16.2, 1.5, .7, .75, 0, "pine"); S.solid((6.85, 15.85, 0), (8.35, v1, .76)); K.pile(b, (7.0, 16.2, .75), 12, 4, "c4"); K.pile(b, (7.3, 16.25, .75), 7, -9); K.pile(b, (8.2, 16.2, .75), 15, 14); S.put("radio", (7.8, 16.35, .75), 5, .8); S.put("lamp_oil", (7.62, 16.1, .75)) if False else None; [S.put("cardboard", (8.35, 13.4 + i * .52, 0), 90 + r.gauss(0, 5)) for i in range(4)]; [S.put("cardboard", (8.36, 13.42 + i * .54, .34), 90 + r.gauss(0, 7)) for i in range(3)]; S.solid((8.05, 13.05, 0), (u1, 15.3, .7)); S.put("suitcase_b", (5.85, 16.35, 0), 0, .9); S.put("chair_school", (7.6, 15.5, 0), 170); [K.pile(b, (5.75, 14.6 + i * .3, 0), r.randint(8, 18), 90) for i in range(4)]; S.solid((5.6, 14.45, 0), (5.9, 15.65, .5)); S.add(b, "BOOKS_office")
# ------------------------------------------------------------------ beams and lamps
b = B(); [b.box((u1 - u0, .16, .17), ((u0 + u1) / 2, v, H - .085), m("oak_dark"), b=.01) for v in (4.75, 8.15, 11.55)]; b.box((.14, v1 - v0 - 1.4, .13), (CU, (v0 + v1 + 1.4) / 2, H - .065), m("oak_dark"), b=.01); S.add(b, "BOOKS_beams"); b = B()
for v in (3.1, 6.35, 9.95): pendant(S, b, CU, v, 2.42, H - .13, "enamel_cream", .20, "flat")
for u, v in ((1.15, 6.35), (1.15, 9.95), (2.83, 8.15), (6.38, 8.15), (7.95, 6.35), (7.95, 9.95)): pendant(S, b, u, v, 2.52, H - (.17 if abs(v - 8.15) < .1 else 0), "enamel_green", .15)
pendant(S, b, 7.3, 14.9, 2.3, H, "enamel_white", .17); pendant(S, b, 6.9, 2.75, 1.95, H, "brass", .15, "cone"); S.add(b, "BOOKS_lamps", ue_shadow=0)
S.lamp((5.6, 2.9, 2.2), 1300, 2600, 6, radius=.12); S.lamp((CU, 6.35, 2.38), 1300, 2600, 5.5, radius=.12); S.lamp((CU, 9.95, 2.38), 1300, 2600, 5.5, radius=.12); S.lamp((1.9, 8.15, 2.45), 1300, 2600, 6, radius=.12); S.lamp((7.2, 8.15, 2.45), 1300, 2600, 6, radius=.12); S.lamp((1.1, 13.65, 1.55), 700, 2500, 4.5, radius=.1)
f = S.film; S.things += [dict(type="look", parts=["BOOKS_bell"], text="A brass bell. The card says: ring for attention, or cough politely.", hold=.3), dict(type="read", at=f((2.72, 14.18, ch + .03)), text="A SLOW TRAIN TO ELLERY\nChapter seven, in which a clock is carried\n\n" + "The road to Ellery runs beside the river for as long as it can bear to, and then, at the third mill, it turns away uphill without so much as a goodbye. I was carrying the clock. It had stopped at the bottom of the lane, out of sympathy I think, and for the rest of that long afternoon it was exactly ten past four.", prompt="Read a page"), dict(type="read", at=f((ru + .42, v1 - .3, .7)), text="A cat, deeply asleep. The card on the desk says he is not for sale, and not to ask him.", prompt="Look at the cat"), dict(type="read", at=f((u1 - .05, 3.0, 1.95)), text="A new chart of the Lantern Coast, corrected by E. Pemberley, and twice by weather.", prompt="Look at the chart", reach=2.5)]
print("BY total", NB, "books", round(time.time() - T0, 1), "s"); S.save()
