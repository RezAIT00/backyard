"""CAFE: The Slow Spoon, no. 161.  ./bl.sh - ../../world/src/SHOPS/cafe.py"""
import sys; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; import parts as pt
S = Shop("CAFE", "cafe", 11); u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; r = S.R; F = lambda k, b=None: atlas("CAFE")[1][k]
shell(S, "cafe_tile", "plaster_cream", "ceiling", "paint_teal", left="brick_in", dado=True)
partition(S, (5.5, 11.5), (u1, 11.5), "plaster_cream", "paint_teal", door=(2.45, 3.33), back="tiles_white", trim2="paint_white"); partition(S, (5.5, v1), (5.5, 11.5), "plaster_ochre", "paint_teal", dado="paint_teal", back="tiles_white", trim2="paint_white")
# ------------------------------------------------------------------ windows
polL, wb = window_board(S, "l", .95, "oak", "paint_teal"); polR, wb = window_board(S, "r", .95, "oak", "paint_teal")
pot = lambda key, plant, u, v, w, s=1., rz=0, pk=.8: None
@pt.once
def clay(b, rr=.11, h=.19, mat="stoneware", soil=.86): b.lathe([(0, 0), (rr * .66, 0), (rr * .7, .004), (rr * .95, h * .8), (rr * 1.04, h * .82), (rr * 1.05, h), (rr * .95, h), (rr * .9, h * soil), (0, h * soil)], m(mat), seg=36, sharp=40); b.lathe([(rr * .9, h * soil), (rr * .4, h * soil + .006), (0, h * soil + .004)], m("soil"), seg=24); b.lathe([(0, .0), (rr * .95, 0), (rr * 1.05, .018), (rr * 1.0, .018), (rr * .9, .006), (0, .005)], m(mat), (0, 0, -.004), seg=36)
def plant(key, u, v, w, sc=1., rz=0, rr=.11, h=.19, mat="stoneware"): S.put(clay(rr, h, mat), (u, v, w + .004)); S.put(key, (u, v, w + h * .84), rz, sc)
plant("plant_calathea", .75, .55, wb, .95, 20, .13, .22, "ceramic_green"); plant("plant_anthurium_b", 1.55, .52, wb, .8, 130, .11, .19, "stoneware"); S.put("plant_c", (2.05, .42, wb), 40); S.put("plant_a", (2.38, .58, wb), 10, .42); plant("plant_calathea_b", 2.95, .58, wb, .9, 200, .10, .17, "ceramic")
plant("plant_anthurium_c", 9.0, .55, wb, .9, 60, .12, .2, "stoneware_blue"); S.put("plant_c", (6.72, .56, wb), 170); plant("plant_calathea_c", 8.42, .42, wb, 1., 250, .10, .17, "ceramic_dark"); S.put("plant_a", (7.12, .52, wb), 200, .5)
S.put(pt.cakestand(.15, .13, True), (7.75, .55, wb)); [S.put("croissant_a" if i % 2 else "croissant_b", (7.75 + .06 * math.cos(i * 1.6), .55 + .06 * math.sin(i * 1.6), wb + .138 + (.05 if i > 3 else 0)), i * 77) for i in range(5)]
plant("plant_pachira_s", .72, 2.05, 0, 1.15, 30, .17, .30, "ceramic_dark"); S.solid((.55, 1.88, 0), (.9, 2.22, .5))
# ------------------------------------------------------------------ counter: local x runs towards the street, front (-y) looks at the guests
UF, VC, L = 6.75, 7.0, 5.4; X = ((UF, VC, 0), -90); lo = lambda x, y, z: (UF + y, VC - x, z); b = B(); g = B()
def on(key, x, y, z, rz=0, sc=1., **k): return S.put(key, lo(x, y, z), rz - 90, sc, **k)
with b.at(*X):
    x0, xs, x1 = -L / 2, .85, L / 2      # xs = where the glass case begins
    b.box((L - .04, .56, .10), (0, .34, .05), m("paint_black"), b=.002); b.box((xs - x0, .62, .80), ((x0 + xs) / 2, .35, .50), m("paint_teal"), b=.003); b.box((x1 - xs, .62, .46), ((xs + x1) / 2, .35, .33), m("paint_teal"), b=.003)
    n = int(L / .11)
    for i in range(n):
        x = x0 + (i + .5) * L / n; h = .80 if x < xs else .46; b.box((L / n - .002, .016, h - .04), (x, .034, .12 + (h - .04) / 2), m("paint_teal"), b=.004, edge=.6, jit=.06)
    for i in range(int(.62 / .105)): [b.box((.016, .103, .74 if sx < 0 else .42), (sx * (L / 2 + .004), .09 + i * .105, .12 + (.37 if sx < 0 else .21)), m("paint_teal"), b=.004, edge=.6) for sx in (-1, 1)]
    with b.at((0, .026, .10)): b.sweep([(0, 0), (.02, 0), (.02, .09), (.012, .11), (0, .115)], [(x0, 0), (x1, 0)], m("paint_teal"))
    b.box((xs - x0 + .06, .74, .045), ((x0 + xs) / 2 - .02, .335, .9225), m("worn_top"), b=.009); b.box((x1 - xs + .02, .70, .03), ((x1 + xs) / 2, .345, .575), m("oak"), b=.004)
    b.tube([(x0 + .1, -.055, .19), (x1 - .1, -.055, .19)], .019, m("brass"), seg=16); [(b.tube([(x, -.055, .19), (x, .02, .19)], .010, m("brass"), seg=10), b.lathe([(.0, 0), (.026, 0), (.024, .006), (.011, .010)], m("brass"), (x, .026, .19), rot=(90, 0, 0), seg=20)) for x in np.linspace(x0 + .25, x1 - .25, 5)]
    # glass case
    cx, cw = (xs + x1) / 2, x1 - xs; tp = 1.32
    for x in (xs + .012, x1 - .012): [b.box((.022, .022, tp - .59), (x, y, (tp + .59) / 2), m("brass"), b=.002) for y in (.022, .668)]
    for y in (.022, .668): [b.box((cw, .022, .02), (cx, y, z), m("brass"), b=.002) for z in (.60, tp - .01)]
    b.box((cw + .05, .74, .032), (cx, .345, tp + .016), m("worn_top"), b=.007); b.box((cw - .05, .6, .012), (cx, .36, .597), m("marble"), b=.002); b.box((cw - .05, .03, .014), (cx, .06, tp - .025), m("led"), b=.002)
    for z in (.94,): [b.box((.014, .44, .008), (x, .40, z - .008), m("brass"), b=.001) for x in (xs + .06, cx, x1 - .06)]
with g.at(*X):
    pane = lambda s_, l_: g.box(s_, l_, m("glass"), b=.0008); pane((cw - .05, .005, tp - .62), (cx, .024, (tp + .60) / 2)); [pane((.005, .62, tp - .62), (x, .345, (tp + .60) / 2)) for x in (xs + .012, x1 - .012)]; pane((cw - .06, .42, .007), (cx, .40, .94)); [pane((cw / 2, .004, tp - .63), (cx + sx * (cw / 4 - .02), .66 + sx * .006, (tp + .60) / 2)) for sx in (-1, 1)]
# pastries: tray, row of things, price card
def tray(x, y, z, w, d, kind="marble"):
    with b.at(*X):
        if kind == "tin": b.box((w, d, .003), (x, y, z + .002), m("tin"), b=.001); [b.box((w, .004, .012), (x, y + s * d / 2, z + .007), m("tin"), b=.001) for s in (-1, 1)]; [b.box((.004, d, .012), (x + s * w / 2, y, z + .007), m("tin"), b=.001) for s in (-1, 1)]; b.sheet(lambda a, e: (x + (a - .5) * w * .94, y + (e - .5) * d * .94, z + .005 + .0012 * math.sin(a * 11) * math.sin(e * 7)), 8, 6, m("paper"), (0, 0, w, d))
        elif kind == "board": b.box((w, d, .014), (x, y, z + .007), m("chop"), b=.004)
        else: b.box((w, d, .010), (x, y, z + .005), m("ceramic"), b=.004)
    return z + dict(tin=.006, board=.014).get(kind, .010)
def rows(keys, x, y, z, nx, ny, dx, dy, card=None, kind="tin", rz=0, jr=9, miss=.08):
    t = tray(x, y, z, nx * dx + .02, ny * dy + .02, kind)
    for i in range(nx):
        for j in range(ny):
            if r.random() < miss and j == 0: continue
            on(r.choice(keys), x + (i - (nx - 1) / 2) * dx + r.gauss(0, .003), y + (j - (ny - 1) / 2) * dy + r.gauss(0, .003), t, rz + r.gauss(0, jr), r.uniform(.95, 1.05))
    if card is not None: S.put(pt.cardstand(f"price{card}", "CAFE"), lo(x + r.uniform(-.03, .03), y - ny * dy / 2 - .03, z + .001), -90 + r.uniform(-6, 6))
z1, z2 = .604, .945; rows(["croissant_a", "croissant_b", "croissant_c"], xs + .30, .38, z1, 3, 3, .165, .10, 0, "tin", 0, 14); rows(["eclair"], xs + .80, .38, z1, 4, 2, .072, .16, 5, "marble", 90, 3); rows(["cinroll"], xs + 1.20, .38, z1, 3, 3, .105, .105, 6, "tin", 0, 60); rows(["raisin_bun"], xs + 1.60, .38, z1, 2, 3, .115, .115, 13, "board", 0, 50)
rows(["muffin_blue"], xs + .24, .42, z2, 3, 3, .10, .10, 2, "marble", 0, 90); rows(["muffin_choc"], xs + .58, .42, z2, 3, 3, .10, .10, 3, "marble", 0, 90); rows(["rasp_tart"], xs + .95, .42, z2, 3, 3, .10, .10, 4, "board", 0, 90); rows(["lemon_tart"], xs + 1.30, .42, z2, 3, 3, .10, .10, 10, "board", 0, 90); rows(["cupcake", "cupcake_b"], xs + 1.63, .42, z2, 2, 3, .10, .10, None, "marble", 0, 90)
# on top of the case
zt = 1.353; S.put(pt.cakestand(.16, .11), lo(xs + .30, .36, zt)); on("cherry_pie", xs + .30, .36, zt + .114, 15); S.put(pt.cakestand(.15, .08, True), lo(xs + .75, .40, zt)); on("cake_choc", xs + .75, .40, zt + .083, 0, .95); on("basket_bread", xs + 1.52, .37, zt, 10, .8); S.put(pt.cardstand("price7", "CAFE"), lo(xs + .30, .13, zt), -90); S.put(pt.cardstand("price9", "CAFE"), lo(xs + .76, .13, zt), -84); S.put(pt.cardstand("price12", "CAFE"), lo(xs + 1.22, .15, zt), -96)
S.put(pt.jar(.24, .075, "oats", "wood_pale", .02), lo(xs + 1.13, .40, zt)); [on("cookie_a", xs + 1.13 + r.gauss(0, .008), .40 + r.gauss(0, .008), zt + .008 + i * .019, i * 50) for i in range(9)]
# on the counter: espresso machine, grinders, till, bell, cups
zc = .945; S.put(pt.espresso("enamel_green"), lo(-1.15, .40, zc), 90); S.put(pt.grinder("plastic_black"), lo(-1.72, .42, zc), 90); S.put(pt.grinder("enamel_cream"), lo(-1.95, .42, zc), 90)
cs, ss = pt.cup("ceramic"), pt.saucer("ceramic")
for i in range(8):
    for j in range(4): S.put(cs, lo(-1.15 - .33 + i * .094, .27 + j * .092, zc + .487), r.uniform(0, 360)); (r.random() < .6 and i % 3) and S.put(cs, lo(-1.15 - .33 + i * .094, .27 + j * .092, zc + .487 + .052), r.uniform(0, 360))
for x, y, k in ((-2.25, .15, 14), (-2.25, .32, 9), (-2.44, .2, 11)): [S.put(ss, lo(x + r.gauss(0, .001), y, zc + i * .0065), r.uniform(0, 360)) for i in range(k)]
S.put(pt.milkjug(1.25), lo(-.62, .5, zc), 140); S.put(pt.milkjug(.9), lo(-.55, .35, zc), 200); on("till_old", .02, .42, zc, 0, .82); S.put(pt.bell(), lo(.42, .16, zc), 0, 1, solo=1, name="CAFE_bell"); S.put(pt.napkins(), lo(.60, .30, zc), -90); S.put(pt.sugar(), lo(-.36, .12, zc)); S.put(pt.sugar(), lo(-.28, .15, zc), 40)
with b.at(*X): picture(b, "CAFE", "order", w=.21, loc=(.62, .10, zc + .075), rot=(-14, 0, 0)); b.box((.06, .03, .012), (.62, .112, zc + .006), m("wood_pale")); picture(b, "CAFE", "tips", w=.075, loc=(.27, .068, zc + .055)); [b.box((.22, .15, .0008), (-2.45 + i * .002, .52, zc + .0008 + i * .0009), m("paper"), rot=r.uniform(-4, 4), b=.0001) for i in range(12)]
S.put(pt.jar(.115, .042, "", "", 0) if False else pt.glassw(.10, .038, 0), lo(.27, .11, zc)); S.put(pt.glassw(.10, .036, 0), lo(-.18, .5, zc))
S.add(b, "CAFE_counter"); S.add(g, "CAFE_counter_glass"); S.solid((UF - .04, VC - L / 2, 0), (UF + .72, VC + L / 2, .97)); S.solid((UF, VC - L / 2, .9), (UF + .7, VC - xs, 1.36)); S.solid((UF + .1, VC + .7, .9), (UF + .7, VC + 2.05, 1.5))
# ------------------------------------------------------------------ back counter, tiles, shelves, chalk boards (local: x towards the street, y=0 is the wall face, room at -y)
b = B(); XB = ((u1, 7.4, 0), -90); lb = lambda x, y, z: (u1 + y, 7.4 - x, z); LB = 7.0
with b.at(*XB):
    grid(b, (-LB / 2, -.013, .92), (LB, 0, 0), (0, 0, 1.55), 20, 6, (0, -1, 0), m("tiles_white"), col=lambda P: 1 - .10 * noise(P, 1.3)); b.box((LB, .02, .03), (0, -.012, 2.485), m("paint_teal"), b=.004); b.box((LB, .58, .10), (0, -.29, .05), m("paint_black"))
    b.box((LB, .60, .04), (0, -.30, .90), m("worn_top"), b=.008); b.box((LB, .54, .78), (0, -.27, .49), m("cream_new"), b=.002); nn = 12
    for i in range(nn):
        x = -LB / 2 + (i + .5) * LB / nn; w = LB / nn - .014
        if i in (3, 8): [(b.box((w, .02, .235), (x, -.55, .115 + .125 + k * .25), m("cream_new"), b=.004), b.lathe([(0, 0), (.006, 0), (.006, .014), (.014, .02), (.012, .028), (0, .030)], m("brass"), (x, -.56, .24 + k * .25), rot=(90, 0, 0), seg=18)) for k in range(3)]
        else: b.box((w, .02, .74), (x, -.55, .49), m("cream_new"), b=.004); b.box((w - .12, .006, .62), (x, -.5605, .49), m("cream_new"), b=.003, edge=.7); b.lathe([(0, 0), (.006, 0), (.006, .014), (.014, .02), (.012, .028), (0, .030)], m("brass"), (x + (w / 2 - .035) * (1 if i % 2 else -1), -.56, .62), rot=(90, 0, 0), seg=18)
    for z in (1.42, 1.86):
        b.box((LB - .4, .24, .034), (0, -.12, z - .017), m("oak"), b=.006)
        for x in np.linspace(-LB / 2 + .45, LB / 2 - .45, 8): b.tube([(x, -.004, z - .20), (x, -.03, z - .20), (x, -.20, z - .045), (x, -.215, z - .036)], .006, m("iron"), seg=8); b.box((.022, .008, .24), (x, -.004, z - .12), m("iron")); b.box((.022, .20, .006), (x, -.11, z - .038), m("iron"))
    for i, k in enumerate(("menu_b", "menu_a", "menu_c")): pass
    # sink and tap
    b.box((.56, .40, .006), (-1.6, -.30, .9215), m("steel"), b=.002); b.box((.48, .33, .004), (-1.6, -.30, .9235), m("iron_grey"), b=.001); b.tube([(-1.6, -.08, .92), (-1.6, -.08, 1.20), (-1.6, -.10, 1.27), (-1.6, -.17, 1.30), (-1.6, -.24, 1.27), (-1.6, -.25, 1.21)], .010, m("chrome"), seg=12); [b.tube([(-1.6 + s * .07, -.08, .92), (-1.6 + s * .07, -.08, .97), (-1.6 + s * .10, -.09, .985)], .007, m("chrome"), seg=10) for s in (-1, 1)]
bd = B()
for i, k in enumerate(("menu_a", "menu_b", "menu_c")):      # tilted boards over the shelves
    with bd.at(lb(1.35 - i * 1.02, -.16, 2.96), (-0, 0, -90)):
        with bd.at(rot=(9, 0, 0)): w, h = picture(bd, "CAFE", k, h=1.10, t=.012); [bd.box((.035, .028, h + .07), (s * (w / 2 + .0175), .004, 0), m("oak_dark"), b=.004) for s in (-1, 1)]; [bd.box((w + .07, .028, .035), (0, .004, s * (h / 2 + .0175)), m("oak_dark"), b=.004) for s in (-1, 1)]; [bd.tube([(s * w * .35, .01, h / 2 + .02), (s * w * .35, .06, h / 2 + .30)], .002, m("iron"), seg=5) for s in (-1, 1)]
S.add(bd, "CAFE_menus")
S.solid((u1 - .60, 7.4 - LB / 2, 0), (u1, 7.4 + LB / 2, .93)); S.solid((u1 - .25, 7.4 - LB / 2, 1.38), (u1, 7.4 + LB / 2, 1.9))
fl = ["beans", "flour", "sugar", "oats", "tea", "cocoa", "beans", "pasta"]; x = -LB / 2 + .32; i = 0
while x < LB / 2 - .3:      # jars, tins, bags, cups on the two shelves
    q = r.random()
    if q < .45: h = r.choice([.19, .23, .27]); S.put(pt.jar(h, .058, fl[i % 8], ["wood_pale", "wood_red", "tin"][i % 3], [.55, .8, .92, .7][i % 4]), lb(x, -.115 + r.gauss(0, .006), 1.42), r.uniform(0, 360)); (i % 2 == 0) and picture(b, "CAFE", f"jar{i % 8}", w=.062, loc=lb(x, -.176, 1.42 + h * .42), rot=-90, curl=0); x += .15
    elif q < .7: [S.put(cs, lb(x + (k % 2) * .095, -.10, 1.42 + (k // 2) * .052), r.uniform(0, 360)) for k in range(r.choice([4, 6]))]; x += .23
    elif q < .85: S.put(pt.milkjug(r.choice([.9, 1.1, 1.3])), lb(x, -.11, 1.42), r.uniform(0, 360)); x += .13
    else: on_ = "moka" if q < .93 else "jug"; S.put(on_, lb(x + .03, -.115, 1.42), r.uniform(0, 360), .95); x += .21
    i += 1
x = -LB / 2 + .32; i = 0
while x < LB / 2 - .3:
    q = r.random()
    if q < .42: [S.put(pt.bag(f"bag{(i + k) % 4}"), lb(x + k * .104, -.115 + r.gauss(0, .004), 1.86), -90 + r.uniform(-7, 7)) for k in range(4)]; x += .44
    elif q < .8: [S.put(pt.tealid(f"tea{(i + k) % 6}"), lb(x + k * .112, -.115, 1.86), r.uniform(-20, 20) - 90) for k in range(4)]; x += .47
    elif q < .9: S.put("plant_c", lb(x + .05, -.115, 1.86), r.uniform(0, 360), .9); x += .24
    else: S.put("kettle_steel", lb(x + .08, -.12, 1.86), r.uniform(0, 360), .9); x += .30
    i += 1
S.put("kettle_e", lb(2.9, -.30, .92), 30); S.put("cutting_board", lb(2.35, -.32, .92), 0); S.put("loaf_cut", lb(2.38, -.32, .955), 100); S.put("loaf_a", lb(1.95, -.25, .92), 100) if False else None; S.put("tea_pot", lb(1.55, -.24, .92), 60); S.put("tea_pot", lb(1.28, -.26, .92), 200); [S.put(cs, lb(.95 - (k % 4) * .095, -.20 - (k // 4) * .095, .92 + z * .052), r.uniform(0, 360)) for k in range(8) for z in range(r.choice([1, 2, 3]))]; [S.put(pt.plate(), lb(.35, -.22, .92 + k * .006), k * 37) for k in range(16)]; [S.put(pt.plate("ceramic", .08), lb(.10, -.20, .92 + k * .006), k * 37) for k in range(11)]; [S.put(pt.glassw(.12, .034, 0), lb(-.25 - (k % 6) * .08, -.12 - (k // 6) * .08, .92)) for k in range(18)]; S.put("basket_oval", lb(-2.35, -.3, .92), 20, .8); [S.put(k, lb(-2.35 + d, -.3 + e, .945), a) for k, d, e, a in (("lemon", .07, 0, 10), ("lemon", -.02, .05, 80), ("lemon", -.06, -.05, 160), ("tangerine", .03, -.07, 0), ("lime", -.10, .02, 0))]; S.put("salt", lb(-2.75, -.2, .92)); S.put("jug_clay", lb(-3.1, -.25, .92), 30); S.put("radio_green", lb(-2.95, -.115, 1.86), -70, .9) if False else None
S.add(b, "CAFE_backbar")
# ------------------------------------------------------------------ guests' side: bench along the brick wall, tables, chairs
b = B(); BV0, BV1 = 3.0, 9.4; ym = (BV0 + BV1) / 2; bl = BV1 - BV0
with b.at((u0, ym, 0), 90):      # local: x towards the back, y=0 the wall, -y the room
    b.box((bl, .42, .055), (0, -.27, .40), m("worn_top"), b=.008); b.box((bl, .02, .30), (0, -.44, .22), m("paint_teal")); [b.box((.05, .42, .38), (x, -.27, .19), m("paint_teal"), b=.004) for x in np.linspace(-bl / 2 + .03, bl / 2 - .03, 7)]; n = int(bl / .10)
    for i in range(n): b.box((bl / n - .002, .018, .48), (-bl / 2 + (i + .5) * bl / n, -.055, .70), m("worn_top"), b=.004, edge=.6, grain="z")
    b.box((bl + .02, .075, .03), (0, -.045, .955), m("worn_top"), b=.008)
S.solid((u0, BV0, 0), (u0 + .48, BV1, .45)); S.solid((u0, BV0, .4), (u0 + .08, BV1, .97))
for k, v in enumerate(np.arange(BV0 + .4, BV1 - .2, .72)): S.put(pt.cushion(.44, .40, .075, ["leather_green", "cush_a", "leather_red", "cush_b"][k % 4]), (u0 + .27, v + r.gauss(0, .04), .428), 90 + r.gauss(0, 5))
S.put("pillow_a", (u0 + .20, 3.35, .44), 75, .62); S.put("pillow_b", (u0 + .20, 8.9, .44), 100, .62)
def lay(u, v, z, kind, rz=0):
    """what stands on a table"""
    X_ = lambda x, y: (u + x * math.cos(math.radians(rz)) - y * math.sin(math.radians(rz)), v + x * math.sin(math.radians(rz)) + y * math.cos(math.radians(rz)), z)
    if kind in ("coffee", "two"): S.put(ss, X_(.10, -.10), 0); S.put(pt.cup("ceramic", .45), (*X_(.10, -.10)[:2], z + .0045), rz + 200); S.put(pt.spoon(), (*X_(.145, -.135)[:2], z + .008), rz + 30)
    if kind == "two": S.put(ss, X_(-.13, .12)); S.put(pt.cup("ceramic", .8), (*X_(-.13, .12)[:2], z + .0045), rz + 20); S.put(pt.plate("ceramic", .09), X_(-.02, -.02)); S.put("croissant_b", (*X_(-.02, -.02)[:2], z + .007), 40)
    if kind == "clear": S.put("vase_c", X_(0, 0), 0, .36); 
    S.put(pt.sugar(), X_(-.03, .21), 0, .85); S.put("salt", X_(.05, .22), 0, .8)
TB = [(1.20, 3.75, "two"), (1.20, 5.55, "clear"), (1.20, 7.35, "coffee"), (1.20, 8.80, "clear")]
for i, (u, v, k) in enumerate(TB): S.put(pt.bistro(.32, .745, ["marble", "worn_dark"][i % 2]), (u, v, 0), 20 * i); lay(u, v, .745, k, 40 * i); S.solid((u - .24, v - .24, 0), (u + .24, v + .24, .75))
for u, v, rz, k in ((1.98, 3.72, 90, "chair_paint_a"), (2.0, 5.62, 78, "chair_dining"), (1.95, 7.3, 98, "chair_paint_b"), (1.98, 8.86, 85, "chair_school")): S.put(k, (u, v, 0), rz + CH.get(k, 0) if (CH := dict(chair_paint_a=0, chair_dining=0, chair_paint_b=0, chair_school=0, chair_green=0)) else 0); S.solid((u - .2, v - .2, 0), (u + .2, v + .2, .5))
for u, v, tk, zt_, ch in ((3.95, 4.7, "table_round_a", None, (("chair_green", 0, -.72, 180), ("chair_dining", .1, .74, 5))), (3.85, 7.9, "table_round_b", None, (("chair_paint_b", -.70, .1, -90), ("chair_school", .72, -.1, 95), ("chair_paint_a", .05, .75, 0)))):
    S.put(tk, (u, v, 0), 25); zt_ = bring.dims(bring.get(tk))[2]; lay(u, v, zt_, "coffee" if v < 6 else "clear", 120); S.solid((u - .36, v - .36, 0), (u + .36, v + .36, zt_)); [(S.put(k, (u + x, v + y, 0), rz), S.solid((u + x - .2, v + y - .2, 0), (u + x + .2, v + y + .2, .5))) for k, x, y, rz in ch]
# window table: half a coffee, the paper, an eaten croissant
u, v = 7.75, 2.05; S.put(pt.bistro(.34, .745, "marble"), (u, v, 0), 0); S.solid((u - .26, v - .26, 0), (u + .26, v + .26, .75)); z = .745; S.put(pt.newspaper(.29), (u - .13, v + .02, z), 78); S.put(ss, (u + .10, v - .16, z)); S.put(pt.cup("ceramic", .42), (u + .10, v - .16, z + .0045), 160); S.put(pt.spoon(), (u + .155, v - .17, z + .010), 70); S.put(pt.plate("ceramic", .088), (u + .17, v + .10, z)); S.put(pt.crumbs(), (u + .17, v + .10, z)); S.put("croissant_c", (u + .185, v + .115, z + .007), 30, .62); S.put("spectacles", (u - .02, v - .22, z), 25)
for k, x, y, rz in (("chair_paint_b", -.72, .05, -90), ("chair_dining", .74, .10, 100)): S.put(k, (u + x, v + y, 0), rz); S.solid((u + x - .2, v + y - .2, 0), (u + x + .2, v + y + .2, .5))
S.put("table_round_b", (2.1, 2.05, 0), 0) if False else S.put(pt.bistro(.32, .745, "marble"), (2.25, 2.05, 0)); S.solid((2.0, 1.8, 0), (2.5, 2.3, .75)); lay(2.25, 2.05, .745, "clear", 10); S.put(pt.cardstand("reserved", "CAFE", .10), (2.20, 1.92, .745), 10)
for k, x, y, rz in (("chair_school", -.70, .05, -95), ("chair_green", .74, .08, 95)): S.put(k, (2.25 + x, 2.05 + y, 0), rz); S.solid((2.25 + x - .2, 2.05 + y - .2, 0), (2.25 + x + .2, 2.05 + y + .2, .5))
S.put("coat_stand", (8.98, 3.15, 0), 0); S.solid((8.85, 3.0, 0), (9.1, 3.3, 1.8)); S.put("umbrella_open", (8.75, 3.7, .0), 40, .8) if False else None
S.add(b, "CAFE_bench")
# ------------------------------------------------------------------ on the walls
b = B()
for k, v, w, ww in (("print0", 3.75, 1.72, .46), ("poster_slow", 4.75, 1.80, .52), ("print3", 5.75, 1.70, .44), ("poster_band", 6.80, 1.80, .52), ("print2", 7.80, 1.70, .46), ("print4", 8.75, 1.76, .42)): S.put(pt.frame(k, "CAFE", ww, ["wood_red", "paint_black", "gold"][int(v * 4) % 3]), (u0 + .004, v, w), 90)
S.put(pt.clock(.19), (5.5 + .9, 11.496, 2.62)); S.put("mirror", (5.5 + .9, 11.47, 1.35), 0, .8) if False else None
with b.at((7.0, 11.49, 1.55)):      # notice board
    b.box((1.15, .012, .85), (0, 0, 0), m("cork"), b=.002); [b.box((.03, .024, .91), (s * .59, -.004, 0), m("oak_dark"), b=.004) for s in (-1, 1)]; [b.box((1.21, .024, .03), (0, -.004, s * .44), m("oak_dark"), b=.004) for s in (-1, 1)]
    for i, (x, z, a) in enumerate(((-.42, .16, 3), (-.18, .18, -4), (.07, .15, 2), (.30, .19, -2), (.46, -.10, 5), (-.40, -.20, -3), (-.13, -.18, 4), (.12, -.21, -5), (.31, -.22, 2))): w, h = picture(b, "CAFE", f"flyer{i}", w=.175 + .02 * (i % 3), loc=(x, -.0085, z), rot=(0, a, 0), curl=.012); b.lathe([(0, 0), (.005, 0), (.0055, .004), (.003, .009), (0, .010)], m(["plastic_red", "plastic_blue", "plastic_yellow"][i % 3]), (x, -.0105, z + h / 2 - .012), rot=(90, 0, 0), seg=12)
picture(b, "CAFE", "staff", w=.26, loc=(8.39, 11.484, 2.32)); S.put(pt.switch(), (5.65 + 2.12, 11.494, 1.2)); S.put(pt.socket(), (6.1, 11.494, .32)); S.put(pt.radiator(1.0, .62), (u0 + .0, 10.4, 0), 90) ; S.solid((u0, 9.85, 0), (u0 + .17, 10.98, .65))
S.put(pt.doorbell(), (4.83 - .3, 1.37 + .115, 2.36), 180) ; S.add(b, "CAFE_walls_deco")
# ------------------------------------------------------------------ back nook by the sunny rear window: piano, armchairs, record player, rug
rug_uv = None; b = B(); q = m("rug"); b.sheet(lambda a, e: (2.75 + (a - .5) * 2.5, 13.55 + (e - .5) * 1.75, .006 + .002 * math.sin(a * 9) * math.sin(e * 5)), 12, 10, q, (0, 0, 1, 1)); S.add(b, "CAFE_rug")
S.put("armchair", (1.35, 14.35, 0), -40); S.solid((.95, 13.95, 0), (1.75, 14.75, .5)); S.put("armchair_mid", (4.35, 14.45, 0), 40); S.solid((4.0, 14.1, 0), (4.7, 14.8, .5)); S.put("table_coffee_round", (2.85, 13.9, 0), 0, .9); S.solid((2.5, 13.55, 0), (3.2, 14.25, .42)); zc2 = bring.dims(bring.get("table_coffee_round"))[2] * .9; S.put("tea_pot", (2.95, 14.0, zc2), 30); S.put("tea_cup_only", (2.68, 13.82, zc2), 100); S.put("tea_plate", (2.72, 14.06, zc2), 0); S.put("chess", (0, 0, -9)) if False else None
S.put("piano_upright", (5.5 - .33, 13.2, 0), -90); S.solid((4.82, 12.4, 0), (5.5, 14.0, 1.25)); S.put("stool_wood_a", (4.35, 13.2, 0), 0); S.solid((4.2, 13.05, 0), (4.5, 13.35, .45)); S.put("lamp_cloth", (5.30, 12.75, 1.25), 0, .8); S.put("vase_a", (5.3, 13.7, 1.25), 0, .8); plant("plant_pachira", .85, 15.1, 0, 1., 0, .2, .34, "stoneware")
S.solid((.65, 14.9, 0), (1.05, 15.3, .5)); S.put("console", (.55, 12.4, 0), 90); hz = bring.dims(bring.get("console"))[2]; S.solid((u0, 11.8, 0), (.85, 13.0, hz)); S.put("gramophone", (.62, 12.55, hz), 60, .85); S.put("candle", (.55, 11.95, hz), 0); S.put(pt.frame("print1", "CAFE", .55, "gold"), (u0 + .004, 13.9, 1.75), 90)
# ------------------------------------------------------------------ kitchen behind the door
b = B(); XK = ((5.6, 14.0, 0), 90)
with b.at((7.48, v1, 0), 0):
    b.box((3.0, .60, .04), (.35, -.32, .90), m("steel"), b=.004); [b.box((.04, .04, .88), (x, y, .44), m("steel"), b=.004) for x in (-1.1, .35, 1.8) for y in (-.06, -.58)]; b.box((2.95, .55, .02), (.35, -.32, .25), m("steel"), b=.003); b.box((3.0, .28, .03), (.35, -.15, 1.55), m("steel"), b=.003); b.box((3.0, .28, .03), (.35, -.15, 1.95), m("steel"), b=.003)
S.add(b, "CAFE_kitchen"); S.solid((6.3, v1 - .64, 0), (u1, v1, .92)); kz = v1 - .15
for i in range(9): S.put(pt.jar(.23, .058, fl[i % 8], "tin", .8), (6.5 + i * .13, kz, 1.565)); S.put("pot_enamel", (6.7, v1 - .3, .92), 0); S.put("pot_enamel", (7.15, v1 - .33, .92), 90, .8); S.put("bowl_a", (7.9, v1 - .3, .92)); S.put("loaf_b", (8.6, v1 - .33, .92), 10); S.put("loaf_tin", (8.95, v1 - .3, .92), 95); S.put("basket_weave", (6.9, v1 - .3, .26), 0); S.put("cardboard", (8.1, v1 - .33, .26), 10); [S.put("crate_b", (8.7, v1 - .3, .26 + k * .3), 0) for k in range(1)]; [S.put(pt.bag(f"bag{i % 4}"), (8.0 + i * .11, kz, 1.965), 0) for i in range(8)]; [S.put(pt.plate(), (6.6, kz, 1.965 + k * .006)) for k in range(20)]; [S.put(pt.plate(), (6.9, kz, 1.965 + k * .006)) for k in range(14)]
S.put("wicker_a", (6.0, 12.3, 0), 0); S.put("cement", (0, 0, -9)) if False else None; S.put("bucket_zinc", (6.0, 14.6, 0)); S.put("brush_deck", (5.72, 14.2, 0), 90)
# ------------------------------------------------------------------ lamps
b = B()
for v in (5.2, 6.9, 8.6): pendant(S, b, 6.95, v, 2.12, H, "enamel_green", .18)
for v in (3.75, 5.55, 7.35, 8.80): pendant(S, b, 1.20, v, 1.98, H, "brass", .15, "cone")
for u, v in ((3.95, 4.7), (3.85, 7.9)): pendant(S, b, u, v, 2.05, H, "enamel_cream", .22, "flat")
with b.at((7.7, 13.6, H - .12)): b.box((1.25, .12, .05), (0, 0, .09), m("enamel_white")); b.cyl(.013, 1.18, (-.59, 0, .04), m("tube"), rot=(0, 90, 0), seg=12)
S.add(b, "CAFE_lamps", ue_shadow=0); S.put("fan", (4.2, 6.3, H - .52), 20) if False else None
S.lamp((6.9, 6.0, 2.05), 1500, 2700, 6, radius=.12); S.lamp((6.9, 8.6, 2.05), 1100, 2700, 5, radius=.12); S.lamp((1.35, 4.7, 1.95), 900, 2600, 5, radius=.12); S.lamp((1.6, 8.0, 1.95), 1000, 2600, 5, radius=.12); S.lamp((4.9, 12.75, 1.75), 500, 2500, 4, radius=.1); S.lamp((7.7, 13.6, 3.4), 2000, 3600, 6, type="rect", size=[1.2, .12])
# ------------------------------------------------------------------ things to do
f = S.film; S.things += [dict(type="look", parts=["CAFE_bell"], text="A brass counter bell. It has been polished by a thousand impatient fingers.", hold=.3), dict(type="read", at=f((7.62, 2.07, .75)), text="THE VALLEY CLARION\n\nBandstand to be green again. The winning shade was found under eleven layers of paint by a retired decorator with a pocket knife.\n\nClock starts by itself. It is four minutes slow. The manager has asked the public not to interfere.", prompt="Read the paper"), dict(type="read", at=f((9.2, 6.4, 2.6)), text="Coffee, tea and other comforts.\n\nToday's soup: leek & potato\nToday's cake: cherry pie\nToday's weather: look outside", prompt="Read the menu", reach=4)]
S.save()
