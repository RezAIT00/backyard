"""GROCER: Greengage Grocers, no. 130.  ./bl.sh - ../../world/src/SHOPS/grocer.py"""
import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; import parts as pt
S = Shop("GROCER", "grocer", 41); u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; r = S.R; G = "GROCER"; PV = 13.9; CU = 7.244; q_, D_ = atlas(G); hx = mats.hexl
shell(S, "grocer_tile", "plaster_cream", "ceiling", "paint_green", right="plaster_cream", dado=True, dado_h=1.0, dado_mat="cream_new")
partition(S, (u0, PV), (u1, PV), "tiles_white", "paint_green", door=(10.1, 11.0), back="plaster_white", trim2="paint_grey"); polL, wb = window_board(S, "l", .95, "worn_top", "paint_green"); polR, wb = window_board(S, "r", .95, "worn_top", "paint_green")
PR = dict(tomato=0, apple=1, banana_bunch=2, carrot=3, potato=4, potato_b=4, yellow_onion=5, onion=5, red_onion=5, pepper_red=6, pepper_green=6, cabbage=7, savoy=7, pointed_cabbage=7, eggplant=8, lemon=9, lime=10, peach=11, peach_b=11, pear=12, pear_b=12, grapes=13, pumpkin=14, pumpkin_b=14, kabocha=14, pineapple=15, garlic=16, artichoke=17, cucumber=18, broccoli=19, broccoli_b=19, sweet_potato=20, strawberry=21, pomegranate=22, kiwi=23, zucchini=24, zucchini_b=24, tangerine=25, watermelon=26, watermelon_b=26, galia=26, ginger=27, egg=28)
LONG = {"carrot", "cucumber", "zucchini", "zucchini_b", "eggplant", "sweet_potato", "banana_bunch", "ginger", "grapes"}; UPR = {"cabbage", "savoy", "pointed_cabbage", "broccoli", "broccoli_b", "pumpkin", "pumpkin_b", "kabocha", "pineapple", "artichoke", "garlic"}
def heap(key, X, w, d, z0, layers=2, dens=1., sc=1., top=1.):
    """a crate full of one kind, laid in crossed rows; X = matrix of the crate (its floor middle), z0 = height of the first layer"""
    sc *= dict(ginger=.45, cabbage=.80, savoy=.80, banana_bunch=.92, broccoli=.92).get(key, 1); ms = bring.get(key); a, c, h = (q * sc for q in bring.dims(ms)); lay = key in LONG; up = key in UPR
    if lay: L, W_ = max(a, c, h), sorted((a, c, h))[1]; sx, sy = (W_, L) if L < d * 1.2 else (L, W_); hh = min(a, c, h)
    else: sx = sy = max(a, c); hh = h
    nx, ny = max(1, int(w / (sx * .93))), max(1, int(d / (sy * .93)))
    if key in ("cabbage", "savoy", "pointed_cabbage"): nx, ny = 3, 2
    if key == "banana_bunch": nx, ny = 4, 2
    for l in range(layers):
        for i in range(nx - (l % 2 if nx > 1 else 0)):
            for j in range(ny - (l % 2 if ny > 1 else 0)):
                if l == layers - 1 and r.random() > top: continue
                x = (i + .5 + (l % 2) * .5 - nx / 2) * w / nx + r.gauss(0, .006); y = (j + .5 + (l % 2) * .5 - ny / 2) * d / ny + r.gauss(0, .006); z = z0 + hh / 2 + l * hh * .72 + r.gauss(0, .003); k = r.uniform(.92, 1.06) * sc
                if lay: ax = int(np.argmax((a, c, h))); base = {0: (0, 0, 0), 1: (0, 0, 90), 2: (0, 90, 0)}[ax]; R3 = mat4((0, 0, 0), (r.gauss(0, 5), r.gauss(0, 5), (90 if L < d * 1.2 else 0) + r.gauss(0, 7) + (180 if r.random() < .5 else 0))) @ mat4((0, 0, 0), (r.uniform(0, 360) if ax == 0 and key in ("carrot", "cucumber", "sweet_potato") else 0, 0, 0)) @ mat4((0, 0, 0), base)
                elif up: R3 = mat4((0, 0, 0), (r.gauss(0, 9), r.gauss(0, 9), r.uniform(0, 360)))
                else: R3 = mat4((0, 0, 0), (r.gauss(0, 50), r.gauss(0, 50), r.uniform(0, 360)))
                M_ = X @ Matrix.Translation((x, y, z)) @ R3 @ Matrix.Scale(k, 4) @ Matrix.Translation((0, 0, -h / sc / 2)); [S.obj(me, X=M_, ue_col=0) for me in ms]
CW, CD, CH_ = .60, .40, .13
_b = B(); [_b.box((CW, .010, .052), (0, s * (CD / 2 - .005), z), m("crate"), b=.0015) for s in (-1, 1) for z in (.030, .098)]; [_b.box((.012, CD - .022, .118), (s * (CW / 2 - .006), 0, .064), m("crate"), b=.0015) for s in (-1, 1)]; [_b.box((CW - .02, CD / 5 - .008, .007), (0, (i - 2) * CD / 5, .006), m("crate"), b=.001) for i in range(5)]; [_b.box((.022, .022, .125), (sx * (CW / 2 - .023), sy * (CD / 2 - .021), .066), m("crate"), b=.002) for sx in (-1, 1) for sy in (-1, 1)]; CRATE = [_b.mesh("p_crate")]
def bed(b, X, col=(.12, .09, .05)):      # dark filling below the fruit, so that no crate floor shows
    with b.at(): b.T[-1] = np4(X); b.sheet(lambda a, e: ((a - .5) * (CW - .03), (e - .5) * (CD - .03), .045), 1, 1, m("hessian"), (0, 0, .5, .35), col=col)
def crate(b, key, X, layers=2, sc=1., top=.85, card=True):
    [S.obj(me, X=X, ue_col=0) for me in CRATE]; bed(b, X); heap(key, X, CW - .05, CD - .05, .042, layers, sc=sc, top=top)
    if card:
        b.T.append(np4(X)); picture(b, G, f"p{PR[key]}", w=.135, loc=(r.uniform(-.12, .12), -CD / 2 - .010, .085), rot=(-4, r.gauss(0, 1.5), 0), t=.003); b.T.pop()
# ------------------------------------------------------------------ the long stand of fruit and vegetables, left wall
b = B(); FA, n = 2.35, 11; FL = n * .625; vm = FA + FL / 2
T3 = ["apple", "apple", "pear", "peach", "tangerine", "tangerine", "banana_bunch", "banana_bunch", "pomegranate", "kiwi", "grapes"]; T2 = ["tomato", "tomato", "pepper_red", "pepper_green", "eggplant", "broccoli", "artichoke", "garlic", "ginger", "lemon", "lime"]; T1 = ["potato", "potato_b", "yellow_onion", "red_onion", "carrot", "sweet_potato", "cabbage", "savoy", "kabocha", "zucchini", "cucumber"]
for t, (L_, y, z) in enumerate(((T1, -1.02, .46), (T2, -.63, .74), (T3, -.25, 1.02))):
    for i, k in enumerate(L_): X = mat4((u0, vm, 0), 90) @ mat4(((i - (n - 1) / 2) * .625, y, z), (20, 0, 0)); crate(b, k, X, 2 if k not in ("cabbage", "savoy", "kabocha", "banana_bunch", "grapes") else 1, top=.8)
with b.at((u0, vm, 0), 90):
    for y, z in ((-1.23, .39), (-.84, .67), (-.45, .95)): b.box((FL + .04, .025, .10), (0, y, z), m("paint_green"), b=.004)
    nb = 60; [b.box((FL / nb - .002, .016, .34), (-FL / 2 + (i + .5) * FL / nb, -1.225, .17), m("paint_green"), b=.004, edge=.6, jit=.08) for i in range(nb)]
    for x in (-FL / 2, FL / 2): b.box((.025, .42, 1.12), (x, -.21, .56), m("paint_green"), b=.004); b.box((.025, .40, .84), (x, -.62, .42), m("paint_green"), b=.004); b.box((.025, .40, .56), (x, -1.02, .28), m("paint_green"), b=.004)
    b.box((FL, 1.2, .02), (0, -.62, .30), m("black"), b=.001) if False else None
    # mirror and striped canopy
    b.box((FL, .02, .62), (0, -.014, 1.64), m("mirror"), b=.002); [b.box((.035, .03, .66), (x, -.02, 1.64), m("paint_green"), b=.003) for x in np.linspace(-FL / 2, FL / 2, 6)]; [b.box((FL + .035, .03, .035), (0, -.02, z), m("paint_green"), b=.003) for z in (1.32, 1.96)]
    ns = 44; sw = FL / ns
    for i in range(ns):
        c = (.90, .87, .78) if i % 2 else (.05, .20, .10); x = -FL / 2 + i * sw; b.sheet(lambda a, e: (x + a * sw, -1.02 * e, 2.72 - .34 * e - .03 * math.sin(math.pi * e)), 1, 6, m("linen"), (0, 0, sw, 1.), col=c, two=.002); b.sheet(lambda a, e: (x + a * sw, -1.02 - .004 * math.sin(e * 3), 2.38 - .16 * e * (1 - .0 * a) - .035 * math.sin(math.pi * a) * e), 6, 3, m("linen"), (0, 0, sw, .2), col=c, two=.002)
    for x in np.linspace(-FL / 2 + .05, FL / 2 - .05, 4): b.tube([(x, -.01, 2.05), (x, -1.01, 2.36)], .008, m("iron"), seg=8); b.tube([(x, -.01, 2.70), (x, -1.01, 2.37)], .008, m("iron"), seg=8)
    picture(b, G, "s0", w=.95, loc=(-1.9, -1.045, 2.62), rot=(0, 0, 0), t=.02); picture(b, G, "s1", w=.95, loc=(1.4, -1.045, 2.62), t=.02)
S.solid((u0, vm - FL / 2 - .02, 0), (u0 + 1.24, vm + FL / 2 + .02, 1.2)); S.add(b, "GROCER_stand")
# ------------------------------------------------------------------ two islands
b = B()
def island(uc, vc, w, d, h=.72):
    with b.at((uc, vc, 0)):
        b.box((w, d, .035), (0, 0, h - .0175), m("worn_top"), b=.006); [b.box((.075, .075, h - .035), (sx * (w / 2 - .07), sy * (d / 2 - .07), (h - .035) / 2), m("paint_green"), b=.004, grain="z") for sx in (-1, 1) for sy in (-1, 1)]; b.box((w - .12, d - .12, .025), (0, 0, .20), m("worn_top"), b=.004); [b.box((w - .1, .02, .10), (0, s * (d / 2 - .06), h - .09), m("paint_green"), b=.003) for s in (-1, 1)]; [b.box((.02, d - .1, .10), (s * (w / 2 - .06), 0, h - .09), m("paint_green"), b=.003) for s in (-1, 1)]
    S.solid((uc - w / 2, vc - d / 2, 0), (uc + w / 2, vc + d / 2, h))
IU = 4.15; island(IU, 4.5, 1.3, 2.1); island(IU, 8.0, 1.3, 2.1)
for (vc, L_) in ((4.5, ["strawberry", "peach_b", "tangerine", "apple", "pineapple", "pear_b"]), (8.0, ["galia", "lemon", "tomato", "cucumber", "carrot", "broccoli_b"])):
    for i, k in enumerate(L_): sx = -1 if i % 2 == 0 else 1; crate(b, k, mat4((IU + sx * .33, vc - .66 + (i // 2) * .66, .725), (0, 0, -90 if sx < 0 else 90)) @ mat4((0, 0, .055), (9, 0, 0)), 2 if k not in ("pineapple", "galia", "broccoli_b") else 1)
for vc, k in ((4.5, "pumpkin"), (8.0, "watermelon")):
    for i in range(7): S.put([k, k + "_b"][i % 2] if k != "pumpkin" or i % 3 else "kabocha", (IU + r.uniform(-.40, .40), vc - .75 + i * .25, .215), r.uniform(0, 360), r.uniform(.8, .95))
for i in range(9): S.put("pumpkin" if i % 3 else "pumpkin_b", (2.75 + (i % 3) * .36 + r.gauss(0, .03), 10.1 + (i // 3) * .36 + r.gauss(0, .03), 0), r.uniform(0, 360), r.uniform(.9, 1.15))
S.put("pumpkin", (3.0, 10.35, .24), 40, 1.); S.solid((2.55, 9.9, 0), (3.7, 11.0, .3)); S.add(b, "GROCER_islands")
# ------------------------------------------------------------------ packed goods
def gd(k):
    """-> mesh, width, stack, height, rows deep"""
    if k[:3] == "can": return pt.can(k), .081, 2, .1022, 3
    if k[:3] == "jar": i = int(k[3:]); return pt.jarl(k, ["#8f1420", "#e07a30", "#f0cc3a", "#c98114", "#6f7f2a", "#d8cfae", "#d86a14", "#6a3a1c", "#b88a1e", "#3a1640"][i], lid=["#8c2a22", "#23523a", "#c9a24a"][i % 3]), .091, 1, .116, 2
    if k[:3] == "box": return pt.boxp(k, G, w=.185, d=.062), .194, 1, .258, 3
    if k[:3] == "bag": return pt.bag(k, G, w=.15, h=.195, d=.09), .165, 1, .215, 2
    if k[:5] == "crisp": return pt.crisps(k), .172, 1, .235, 2
    if k[:6] == "bottle": i = int(k[6:]); return pt.bottle(k, ["#d9a43a", "#e8861c", "#4a1838", "#ece6b0", "#a9a12c", "#b9822c", "#a3170f", "#d9c48a"][i], cap=["#d8b04a", "#8c2a22", "#23523a"][i % 3]), .088, 1, .272, 2
    if k[:4] == "milk": return pt.carton(k), .101, 1, .235, 3
    if k[:5] == "dairy": return pt.boxp(k, G, w=.13, d=.085, lie=True), .138, 3, .0722, 2
def shelfrow(ks, org, rz, w, z, dep, hmax, deep=None, run=None):
    X = mat4(org, rz); x = -w / 2 + .012; i = 0; left = 0
    while True:
        if left <= 0: k = ks[i % len(ks)]; i += 1; left = run or r.randint(2, 4)
        g, wd, st, hh, rows = gd(k); left -= 1
        if x + wd > w / 2: break
        for row in range(min(rows, deep or 9)):
            if row == 0 and r.random() < .10: continue
            dd = dict(can=.080, jar=.088, box=.066, bag=.10, bot=.086, mil=.10, dai=.092, cri=.07)[k[:3]]; y = -dep + .012 + dd / 2 + row * dd
            if y > -.03: break
            for t in range(st if row else r.randint(max(1, st - 1), st)):
                if hh * (t + 1) > hmax: break
                S.put(g, tuple(X @ Vector((x + wd / 2 + r.gauss(0, .0015), y + r.gauss(0, .002), z + .0004 + hh * t))), rz + r.gauss(0, 2.2))
        x += wd
rk = lambda p, n: [f"{p}{i}" for i in r.sample(range(n), n)]
b = B()      # gondolas in the middle
def gondola(uc, GA, n, w, name, th):
    d, h = .38, 1.56
    for sg, rz in ((-1, -90), (1, 90)):
        for i in range(n):
            org = (uc, GA + (i + .5) * w, 0)
            with b.at(org, rz): z = shelf(b, w, d, h, 4, "worn_top", top=False, side=m("paint_green"), backmat="paint_cream")
            for j, zz in enumerate(z): shelfrow(th[(i + j * 2 + (3 if sg > 0 else 0)) % len(th)], org, rz, w - .05, zz, d, .32)
    b.box((d * 2 + .06, n * w + .06, .035), (uc, GA + n * w / 2, h + .0175), m("worn_top"), b=.008); [b.box((d * 2 + .02, .024, h), (uc, v, h / 2), m("paint_green"), b=.003, grain="z") for v in (GA - .012, GA + n * w + .012)]; S.solid((uc - d - .03, GA - .03, 0), (uc + d + .03, GA + n * w + .03, h)); S.add(b, f"GROCER_gondola_{name}") if False else None
TH = [rk("can", 14), rk("box", 10), rk("jar", 10), rk("can", 14), rk("bag", 5), rk("bottle", 8), rk("box", 10), rk("crisp", 4)]
gondola(6.55, 8.7, 3, 1.15, "a", TH); gondola(8.55, 8.7, 3, 1.15, "b", TH[3:] + TH[:3])
for u in (6.55, 8.55):      # pyramids of cans at the heads
    k = "can0" if u < 7 else "can1"
    b.box((.72, .34, .42), (u, 8.48, .21), m("crate"), b=.004)
    for lv in range(5): [S.put(pt.can(k if (lv + i) % 5 else "can8"), (u + (i - (6 - lv) / 2) * .083, 8.44 + j * .083, .42 + lv * .1022), r.gauss(0, 8)) for i in range(7 - lv) for j in range(2 if lv < 4 else 1)]
    S.solid((u - .36, 8.30, 0), (u + .36, 8.66, .9))
picture(b, G, "s7", w=.62, loc=(6.55, 8.682, 1.30), t=.01); picture(b, G, "s2", w=.62, loc=(8.55, 8.682, 1.30), t=.01)
# ------------------------------------------------------------------ counter and the wall of shelves behind it, right
CX, CA, CB = 10.0, 2.7, 6.9; L = CB - CA; CT = .96
with b.at((CX, (CA + CB) / 2, 0), -90):
    b.box((L, .72, .045), (0, .33, CT - .0225), m("marble"), b=.008); b.box((L - .05, .62, .87), (0, .34, .47), m("paint_green"), b=.003); b.box((L, .64, .09), (0, .34, .045), m("oak_dark")); [b.box((.07, .014, .76), (x, .024, .50), m("paint_green"), b=.004) for x in np.linspace(-L / 2 + .06, L / 2 - .06, 7)]; [b.box((L - .05, .014, .07), (0, .024, z), m("paint_green"), b=.004) for z in (.14, .87)]
    [b.box((L / 6 - .15, .006, .56), (-L / 2 + .06 + (i + .5) * (L - .12) / 6, .024, .505), m("cream_new"), b=.003, edge=.7) for i in range(6)]
S.solid((CX - .03, CA, 0), (CX + .70, CB, CT)); cp = lambda x, y, z=CT: (CX + y, (CA + CB) / 2 - x, z)
S.put("till_old", cp(.45, .40), -90, .9); S.put("scale_balance", cp(-.35, .34), -90, 1.05); S.put(pt.bell(), cp(1.0, .14), 0, solid=1, name="GROCER_bell"); S.put(pt.cardstand("bell", G, .12), cp(1.22, .18), -80); S.put(pt.cardstand("credit", G, .15), cp(-.98, .14), -96)
[S.put(pt.bag("paperbag", G, w=.17, h=.27, d=.10), cp(-1.35 - i * .0, .30 + i * .13), -90 + r.gauss(0, 6)) for i in range(2)]; [b.box((.20, .30, .0015), cp(1.62, .36, CT + .001 + i * .0016), m("kraft"), rot=(0, 0, r.gauss(0, 2)), b=.0002) for i in range(18)] if False else [b.sheet(lambda a, e, i=i, t=r.gauss(0, 5): ((lambda x, y: (CX + .36 + x * math.cos(t / 57) - y * math.sin(t / 57), (CA + CB) / 2 - 1.62 + x * math.sin(t / 57) + y * math.cos(t / 57), CT + .001 + i * .0009 + .004 * (abs(2 * a - 1) ** 3) * (i > 9)))((a - .5) * .30, (e - .5) * .22)), 4, 2, m("paper"), (0, 0, .3, .22), two=.0004) for i in range(12)]; S.put("basket_oval", cp(-1.75, .36), -80, 1.)
for i in range(16): S.put("egg", cp(-1.75 + r.uniform(-.10, .10), .36 + r.uniform(-.07, .07), CT + .06 + (i > 9) * .03), r.uniform(0, 360))
SW = [("#d8203a", "#f0f0ea"), ("#f0a020", "#e85818"), ("#3a8a3a", "#a8d060"), ("#7a3a8a", "#e0a0d0"), ("#3a1a10", "#c08040"), ("#e8e0c0", "#e05070")]
def sweets(i):
    c = SW[i]; J = B(); R_ = random.Random(i); rr, h = .062, .17; J.lathe([(0, 0), (rr * .94, 0), (rr, .008), (rr, h * .86), (rr * .80, h * .97), (rr * .80, h), (rr * .77, h), (rr * .77, h * .96), (rr * .965, h * .855), (rr * .965, .010), (0, .006)], m("glass_jar"), seg=30); J.lathe([(rr * .86, h - .002), (rr * .86, h + .016), (rr * .3, h + .03), (.012, h + .034), (.016, h + .05), (0, h + .055)], m("oak"), seg=28); s = .0095
    for _ in range(150): a, q = R_.uniform(0, 6.283), rr * .86 * R_.uniform(.55, 1) ** .5; J.lathe([(0, -s), (s * .7, -s * .7), (s, 0), (s * .7, s * .7), (0, s)], m("plastic_white"), (q * math.cos(a), q * math.sin(a), .016 + R_.uniform(0, h * .66)), rot=(R_.uniform(0, 90), R_.uniform(0, 90), 0), seg=8, sharp=80, col=hx(R_.choice(c)))
    return [x.mesh(f"p_sweets{i}{j}") for j, x in enumerate(pt.split(J))]
SWT = [sweets(i) for i in range(6)]; [S.put(SWT[i], cp(-.05 + (i - 2.5) * .15 - .82 + .82, .60), r.uniform(0, 360)) if False else S.put(SWT[i], (CX + .56, CA + .25 + i * .155, CT), r.uniform(0, 360)) for i in range(6)]
WA = 2.5; w = 1.0; n = 5      # wall shelves
for i in range(n):
    org = (u1 - .004, WA + (i + .5) * w, 0)
    with b.at(org, -90): z = shelf(b, w, .32, 2.62, 7, "worn_top", side=m("paint_green"), backmat="paint_cream")
    for j, zz in enumerate(z):
        t = (["can", "bag", "box", "jar", "bottle", "jar", "can"], ["bag", "box", "bottle", "can", "jar", "can", "box"])[i % 2][j]
        if i == 2 and j in (3, 4): [S.put(SWT[(k + j) % 6], (u1 - .19, org[1] - .40 + k * .16, zz), r.uniform(0, 360)) for k in range(6)]; continue
        shelfrow(rk(t, dict(can=14, bag=5, box=10, jar=10, bottle=8)[t]), org, -90, w - .05, zz, .32, .31, deep=2)
S.solid((u1 - .34, WA, 0), (u1, WA + n * w, 2.6)); picture(b, G, "s5", w=.9, loc=(u1 - .33, WA + 2.5, 2.80), rot=-90, t=.012)
# ------------------------------------------------------------------ fridges along the back wall
FW, FD, FH = 1.02, .72, 2.12
def fridge(i, uc):
    st, wh, ch = m("enamel_white"), m("plastic_white"), m("chrome")
    with b.at((uc, PV - .01, 0), 0):
        b.box((FW, .05, FH), (0, -.025, FH / 2), st, b=.004); [b.box((.05, FD, FH), (s * (FW / 2 - .025), -FD / 2, FH / 2), st, b=.006) for s in (-1, 1)]; b.box((FW, FD, .10), (0, -FD / 2, FH - .05), st, b=.006); b.box((FW, FD - .04, .24), (0, -FD / 2 + .02, .12), m("plastic_black"), b=.004); b.box((FW - .1, FD - .08, .02), (0, -FD / 2, .25), wh, b=.002); b.box((FW + .002, FD + .02, .20), (0, -FD / 2 - .01, FH + .10), m("paint_green"), b=.008)
        [b.box((.012, .02, FH - .42), (s * (FW / 2 - .062), -FD + .085, .28 + (FH - .42) / 2), m("fridge"), b=.002) for s in (-1, 1)]; Z = [.27, .66, 1.05, 1.44, 1.77]
        for z in Z[1:]: b.box((FW - .104, FD - .16, .012), (0, -FD / 2 + .02, z - .006), m("steel"), b=.002)
        for s in (-1, 1):      # two glass doors
            x = s * (FW / 4 - .004); dw = FW / 2 - .012; [b.box((.035, .035, FH - .36), (x + t * (dw / 2 - .0175), -FD - .012, .26 + (FH - .36) / 2), ch, b=.004) for t in (-1, 1)]; [b.box((dw, .035, .035), (x, -FD - .012, z), ch, b=.004) for z in (.2775, FH - .1175)]; b.tube([(-s * -.035 * 1, -FD - .030, .95), (s * .035, -FD - .062, .97), (s * .035, -FD - .062, 1.35), (s * .035, -FD - .030, 1.37)], .008, ch, seg=8); gl.box((dw - .06, .006, FH - .43), (x, -FD - .012, .26 + (FH - .36) / 2), m("glass"), b=.001)
    for j, z in enumerate(Z):
        t = [["milk", "milk", "dairy", "dairy", "bottle"], ["bottle", "milk", "bottle", "dairy", "dairy"], ["bottle", "bottle", "milk", "milk", "dairy"], ["milk", "bottle", "dairy", "bottle", "dairy"]][i % 4][j]; shelfrow([f"{t}{k}" for k in (r.sample(range(4), 4) if t == "milk" else r.sample(range(6), 6) if t == "dairy" else [0, 1, 2, 3, 7])], (uc, PV - .10, 0), 0, FW - .11, z, FD - .18, .28)
gl = B(); [fridge(i, 5.4 + i * (FW + .012)) for i in range(4)]; S.solid((5.4 - FW / 2, PV - FD - .05, 0), (5.4 + 3.5 * FW + .04, PV, 2.3)); S.add(gl, "GROCER_fridge_glass", ue_shadow=0); picture(b, G, "s3", w=.95, loc=(6.95, PV - .02, 2.62), t=.012)
# ------------------------------------------------------------------ bread
BU = 3.55
with b.at((BU, PV - .01, 0), 0): z = shelf(b, 1.5, .48, 1.95, 4, "oak", nose=None)
for j, zz in enumerate(z):
    ks = [["loaf_tin", "loaf_tin"], ["loaf_a", "loaf_b"], ["loaf_c", "loaf_a"], ["bun", "bagel"]][j]; x = -.66
    while x < .62: k = r.choice(ks); d = bring.dims(bring.get(k)); [S.put(k, (BU + x + d[0] / 2, PV - .36 + row * .22 + r.gauss(0, .006), zz), r.gauss(0, 12)) for row in range(2)]; x += d[0] + .02
S.solid((BU - .77, PV - .5, 0), (BU + .77, PV, 1.95)); picture(b, G, "s4", w=.8, loc=(BU, PV - .02, 2.28), t=.012); S.put("basket_bread", (2.35, PV - .35, 0), 0, 1.1); [S.put("baguette" if i % 2 else "baguette_b", (2.35 + .12 * math.cos(i * 1.1), PV - .35 + .12 * math.sin(i * 1.1), .28), (0, 82 + r.gauss(0, 4), i * 63)) for i in range(7)]; S.solid((2.05, PV - .65, 0), (2.65, PV - .05, .6)); picture(b, G, "p29", w=.16, loc=(BU, PV - .505, z[1] - .01), t=.002)
def household():
    """right wall behind the counter: brooms, buckets, washing powder; an island of baskets and jam"""
    for i in range(2):
        org = (u1 - .004, 11.55 + i * 1.05, 0)
        with b.at(org, -90): z = shelf(b, 1.05, .36, 2.0, 5, "worn_top", side=m("paint_green"), backmat="cream_new")
        for j, zz in enumerate(z): shelfrow([["box5"], ["bag0", "bag1"], ["box5", "box9"], ["bag2", "bag3", "bag4"], ["jar8", "jar3", "jar1"]][(j + i) % 5], org, -90, 1.0, zz, .36, .33)
    S.solid((u1 - .38, 11.0, 0), (u1, 13.15, 2.0)); picture(b, G, "s6", w=.8, loc=(u1 - .02, 12.08, 2.24), rot=-90, t=.012); uc, vc = 10.75, 9.9; island(uc, vc, 1.0, 1.7)
    for i, (k, sc) in enumerate((("basket_weave", .95), ("basket_oval", 1.), ("basket_rattan", 1.1))): S.put(k, (uc, vc - .55 + i * .55, .7205), 90, sc)
    [S.put("egg", (uc + r.uniform(-.12, .12), vc - .55 + r.uniform(-.12, .12), .80 + .03 * (i > 22)), (r.gauss(0, 30), r.gauss(0, 30), r.uniform(0, 360))) for i in range(34)]; [S.put(["bun", "bagel"][i % 2], (uc + r.uniform(-.08, .08), vc + r.uniform(-.12, .12), .77 + i * .006), r.uniform(0, 360)) for i in range(10)]; [S.put("cookie_a", (uc + r.uniform(-.06, .06), vc + .55 + r.uniform(-.12, .12), .77 + i * .005), (r.gauss(0, 14), r.gauss(0, 14), r.uniform(0, 360))) for i in range(18)]
    picture(b, G, "p28", w=.15, loc=(uc - .505, vc - .55, .66), rot=-90, t=.003); [S.put(pt.sack("bag0", G, w=.40, h=.52, d=.17), (uc - .22 + (i % 2) * .42, vc - .5 + (i // 2) * .5, .215), -90 + r.gauss(0, 8)) for i in range(0)]; [S.put(k, (uc, vc - .5 + i * .5, .215), r.uniform(0, 360), sc) for i, (k, sc) in enumerate((("crate_c", 1.), ("basket_bread", .85), ("crate_a", 1.)))]
# ------------------------------------------------------------------ by the door: baskets, flowers, posters
for i in range(6): S.put("basket_rattan", (9.25, 1.95, i * .055), 90 + r.gauss(0, 3), 1.05)
S.solid((9.05, 1.7, 0), (9.45, 2.2, .5))
for (u, v, k, sc) in ((5.2, 1.75, "plant_calathea", .8), (4.75, 1.55, "plant_anthurium_b", .8), (4.3, 1.8, "plant_anthurium", .8), (3.85, 1.55, "plant_calathea_b", .8)):
    try: S.put("bucket_zinc", (u, v, 0), r.uniform(0, 360), 1.15); S.put(k, (u, v, .14), r.uniform(0, 360), sc)
    except Exception as e: print("BY no", k, e)
S.solid((3.65, 1.35, 0), (5.4, 2.0, .4)); [S.put(pt.frame(k, G, .46, "wood_red", .022), (u0 + .004, v, 1.82), 90) for k, v in (("eat", 10.2), ("orch", 11.4))]; S.put(pt.frame("jam", G, .46, "wood_red", .022), (u1 - .004, 8.6, 1.75), -90); picture(b, G, "private", w=.26, loc=(9.98, PV - .012, 1.70), curl=.003); picture(b, G, "squeeze", w=.24, loc=(IU - .66, 4.5, .60), rot=-90, curl=.003); picture(b, G, "eggs", w=.22, loc=cp(-1.75, .02, .62), rot=-90, curl=.003); S.put(pt.clock(.17, "paint_green"), (9.45 + .0, PV - .002, 2.62)); S.put(pt.doorbell(), (CU - .3, 1.37 + .115, 2.36), 180)
S.put("crate_a", (12.2, 8.3, 0), 90); S.put("crate_b", (12.2, 8.95, 0), 88); S.put("crate_a", (12.22, 8.6, .235), 92); S.put("cabinet_paint", (12.42, 10.4, 0), -90, .9); household(); S.solid((12.0, 8.0, 0), (u1, 9.3, .5)); S.solid((12.1, 9.85, 0), (u1, 10.95, 1.1)); [S.put(pt.jarl(f"jar{i % 10}", ["#8f1420", "#e07a30", "#f0cc3a", "#c98114"][i % 4]), (12.3 + (i % 2) * .1, 10.0 + i * .1, 1.063), r.uniform(-30, 30)) for i in range(8)]
# ------------------------------------------------------------------ windows
for i, (k, u) in enumerate((("apple", 1.15), ("tangerine", 1.85), ("lemon", 2.55), ("pear", 3.9), ("tomato", 4.6), ("peach", 5.25))): crate(b, k, mat4((u, .56, wb + .06), (16, 0, 0)), 2)
for u, k in ((9.7, "can3"), (11.3, "can11")):
    for lv in range(5): [S.put(pt.can(k if (i + lv) % 4 else "can5"), (u + (i - (5 - lv) / 2) * .083, .55 + j * .083, wb + lv * .1022), r.gauss(0, 8)) for i in range(6 - lv) for j in range(2 if lv < 3 else 1)]
[S.put(gd(f"box{i}")[0], (10.35 + i * .20 - (.6 if i > 2 else 0), .52 + (.10 if i > 2 else 0), wb + (.0 if i < 3 else .0)), r.gauss(0, 5)) for i in range(5)]; S.put("pumpkin", (12.0, .5, wb), 0, 1.2); S.put("pumpkin_b", (12.4, .62, wb), 60, 1.2); S.put("pineapple", (9.05, .62, wb), 0, 1.); S.put("pineapple", (9.25, .50, wb), 0, .95); S.add(b, "GROCER_fittings")
# ------------------------------------------------------------------ garlic strings, lamps
b = B()
for i, u in enumerate((10.3, 10.75, 11.2)):
    v = 7.25; b.tube([(u, v, H), (u, v, 1.75)], .004, m("rope"), seg=6); [S.put("garlic" if i != 1 else "red_onion", (u + .045 * math.cos(k * 2.2), v + .045 * math.sin(k * 2.2), 1.75 + k * .052), (r.gauss(0, 30), r.gauss(0, 30), k * 50), .95) for k in range(14)]
for u, v in ((2.3, 4.2), (2.3, 7.3), (IU + .1, 6.25), (7.244, 4.4), (7.55, 10.4), (4.0, 11.6), (10.35, 3.7), (10.35, 5.9)): pendant(S, b, u, v, 2.62 if u > 3 else 2.75, H, "enamel_white", .19)
pendant(S, b, 6.5, 15.8, 2.5, H, "enamel_white", .17); S.add(b, "GROCER_lamps", ue_shadow=0)
S.lamp((2.45, 5.8, 2.2), 1700, 3500, 6.5, radius=.12); S.lamp((7.0, 5.0, 2.6), 2100, 3500, 7, radius=.12); S.lamp((10.8, 4.8, 2.5), 1500, 3400, 5.5, radius=.12); S.lamp((7.55, 10.4, 2.6), 1500, 3500, 6, radius=.12); S.lamp((3.8, 11.4, 2.5), 1400, 3500, 6, radius=.12); S.lamp((6.8, 15.8, 2.5), 1000, 3300, 7, radius=.12)
# ------------------------------------------------------------------ store room
b = B(); [S.put("cardboard", (.75 + (i % 3) * .55, 17.35 - (i // 9) * .5, ((i // 3) % 3) * .34), r.gauss(0, 5)) for i in range(18)]; S.solid((.4, 16.5, 0), (2.2, v1, 1.1)); S.put("shelf_steel", (5.0, 17.42, 0), 0); S.put("shelf_steel", (6.2, 17.42, 0), 0); S.solid((4.4, 17.1, 0), (6.8, v1, 2.1)); S.put("hand_truck", (8.4, 17.2, 0), 180); [S.put("crate_c", (3.0 + (i % 2) * .56, 17.35, (i // 2) * .25), r.gauss(0, 3)) for i in range(8)]; S.solid((2.7, 17.1, 0), (3.9, v1, 1.)); S.put("broom", (9.3, 17.4, 0), 0)
f = S.film; S.things += [dict(type="look", parts=["GROCER_bell"], text="The counter bell. Someone will come, once the cans are straight.", hold=.3), dict(type="read", at=f(cp(-.98, .14, 1.1)), text="NO CREDIT\nexcept Mrs. Quill\n(and she knows it)", prompt="Read the card"), dict(type="read", at=f((IU - .68, 4.5, .62)), text="PLEASE DO NOT squeeze the peaches.\n\nThey have been squeezed.", prompt="Read the notice"), dict(type="read", at=f((u0 + .05, 10.2, 1.82)), text="EAT YOUR GREENS\nYour mother was right.", prompt="Look at the poster", reach=2.2)]
S.save()
