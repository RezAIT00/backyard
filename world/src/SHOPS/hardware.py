"""HARDWARE: Pike & Lathe, no. 156.  ./bl.sh - ../../world/src/SHOPS/hardware.py"""
import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; import parts as pt
S = Shop("HARDWARE", "hardware", 31); u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; r = S.R; HW = "HARDWARE"; PV = 15.2; CU = 7.244; q_, D_ = atlas(HW); DR = [k for k in D_ if k[0] == "d" and k[1:].isdigit()]
shell(S, "wood_floor_hard", "plaster_cream", "ceiling", "paint_green", swap=True, dado=True, dado_h=1.0, dado_mat="paint_sage")
partition(S, (u0, PV), (u1, PV), "plaster_cream", "paint_green", door=(11.1, 12.0), back="osb", dado="paint_sage", dado_h=1.0); polL, wb = window_board(S, "l", .95, "worn_top", "paint_green"); polR, wb = window_board(S, "r", .95, "worn_top", "paint_green")
def hang(key, p, rz=0, up=1, sc=1., tilt=0, spin=0, **o):
    """a tool flat against a wall that faces local -y; p = its middle on the wall"""
    ms = bring.get(key); d = np.array(bring.dims(ms)); L = int(d.argmax()); T = int(d.argmin()); M = 3 - L - T; A = np.zeros((3, 3)); A[2, L] = up; A[1, T] = -1; A[0, M] = 1
    if np.linalg.det(A) < 0: A[0, M] = -1
    R4 = np.eye(4); R4[:3, :3] = A; X = mat4(p, rz) @ mat4((0, -d[T] * sc / 2 - .012, 0), (0, tilt, 0)) @ Matrix(R4.tolist()) @ Matrix.Scale(sc, 4) @ Matrix.Translation((0, 0, -d[2] / 2)); return [S.obj(me, X=X, ue_col=0, **o) for me in ms]
# ------------------------------------------------------------------ the drawer wall, left
def drawerunit(vm, seed):
    b = B(); q = random.Random(seed); W = 1.8; nx, nz = 10, 10; dw, dh = .176, .152; z0 = .78
    with b.at((u0, vm, 0), 90):
        b.box((W, .42, .72), (0, -.21, .36), m("oak_dark"), b=.004); b.box((W + .02, .47, .035), (0, -.235, .7375), m("worn_top"), b=.006); b.box((W, .30, z0 + nz * dh + .05 - .755), (0, -.15, (z0 + nz * dh + .05 + .755) / 2), m("oak_dark"), b=.003)
        for i in range(3): x = (i - 1) * .59; b.box((.55, .018, .58), (x, -.428, .37), m("oak"), b=.004); b.box((.41, .006, .44), (x, -.440, .37), m("oak"), b=.003, edge=.6); b.lathe([(.0, .0), (.008, 0), (.008, .012), (.016, .02), (.012, .028), (0, .03)], m("brass"), (x + .23, -.437, .42), rot=(90, 0, 0), seg=16)
        for j in range(nz):
            for i in range(nx):
                x = (i - (nx - 1) / 2) * dw; z = z0 + (j + .5) * dh; o = q.choice([0] * 9 + [.008, .015, .03, .09]); y = -.30 - .009 - o; b.box((dw - .008, .018, dh - .008), (x, y, z), m("oak" if q.random() < .93 else "oak_dark"), b=.0035, grain="x", jit=.16)
                if o > .02: b.box((dw - .02, o + .02, dh - .03), (x, y + .009 + (o + .02) / 2, z - .006), m("pine"), b=.001)
                k = q.choice(DR); picture(b, HW, k, w=.090, loc=(x, y - .0098, z + .034), t=.0008, rot=(0, q.gauss(0, 1.2), 0)); b.box((.098, .003, .003), (x, y - .0105, z + .013), m("brass"), b=.0006); b.sheet(lambda a, e: (x + .030 * math.cos(math.pi * a), y - .010 - .018 * math.sin(math.pi * e / 2) * math.sin(math.pi * a) ** .6, z - .012 - .024 * (1 - math.cos(math.pi * e / 2))), 8, 3, m("brass"), two=.001)
        b.box((W + .04, .36, .035), (0, -.18, z0 + nz * dh + .066), m("oak_dark"), b=.006); zt = z0 + nz * dh + .084
    shade(b, lambda P: 1 - .30 * np.clip(1 - P[:, 2] / .3, 0, 1)); S.add(b, f"HARDWARE_drawers{seed}"); x = vm - W / 2 + .12
    while x < vm + W / 2 - .12:      # what never fitted anywhere else, on top
        t = q.random()
        if t < .5:
            k = f"box{q.randrange(10)}"; [S.put(pt.boxp(k, HW, w=.20, d=.15), (u0 + .17, x, zt + n * .1176), 90 + q.gauss(0, 5)) for n in range(q.randint(1, 4))]; x += .23
        elif t < .7: S.put("cardboard", (u0 + .2, x + .08, zt), 90 + q.gauss(0, 6), .75); x += .42
        elif t < .85: S.put(pt.can(f"tin{q.randrange(8)}", HW, r=.055, h=.145), (u0 + .17, x, zt), q.uniform(0, 360)); x += .14
        else: S.put(q.choice(["lantern", "oil_can", "bucket_wood"]), (u0 + .18, x + .03, zt), 90); x += .28
[drawerunit(3.9 + i * 1.83, i + 1) for i in range(3)]; S.solid((u0, 2.98, 0), (u0 + .47, 8.5, 2.4))
# ------------------------------------------------------------------ counter in front of it
b = B(); CA, CB = 3.3, 8.1; L = CB - CA; CX = 2.72; CT = .955
with b.at((CX, (CA + CB) / 2, 0), 90):
    [b.box((L, .72 / 4 - .001, .042), (0, .09 + i * .18, CT - .021), m("worn_top"), b=.006) for i in range(4)]; b.box((L - .06, .60, .86), (0, .36, .47), m("paint_green"), b=.003); b.box((L - .02, .66, .09), (0, .36, .045), m("oak_dark")); n = 46; [b.box(((L - .06) / n - .002, .012, .74), (-L / 2 + .03 + (i + .5) * (L - .06) / n, .054, .50), m("paint_green"), b=.004, edge=.6, jit=.06) for i in range(n)]; b.box((L - .05, .02, .06), (0, .05, .885), m("paint_green"), b=.004); b.tube([(-L / 2 + .1, -.03, .13), (L / 2 - .1, -.03, .13)], .018, m("iron"), seg=10); [b.box((.02, .09, .02), (x, .01, .13), m("iron"), b=.003) for x in np.linspace(-L / 2 + .2, L / 2 - .2, 5)]
    b.box((1.2, .004, .02), (1.2, .035, CT + .001), m("brass"), b=.0005); [b.box((.0012, .0045, .006 + .006 * (i % 4 == 0)), (.6 + i * .0254, .035, CT + .0012), m("black"), b=.0002) for i in range(48)]      # brass yard rule let into the edge
    picture(b, HW, "n_ask", w=.30, loc=(-1.45, .040, .60)); picture(b, HW, "keys", w=.34, loc=(1.65, .040, .52))
S.solid((CX - .72, CA, 0), (CX, CB, CT)); cp = lambda x, y, z=CT: (CX - y, (CA + CB) / 2 + x, z)      # x along the counter, y in from the customer's edge
S.put("till_old", cp(-.55, .42), 0, .9); S.put("scale_balance", cp(.35, .36), 90); S.put(pt.bell(), cp(-1.05, .16), 0, solid=1, name="HARDWARE_bell"); S.put(pt.cardstand("n_bell", HW, .13), cp(-1.28, .20), 100); S.put("keys_board", (0, 0, -5), 0) if False else None
b2 = B()      # paper roll on an iron stand, string tin, pencils, nails on the scale
with b2.at(cp(1.15, .40), 90):
    b2.cyl(.085, .46, (-.23, 0, .15), m("kraft"), rot=(0, 90, 0), seg=30); [b2.box((.012, .16, .02), (s * .25, 0, .01), m("iron"), b=.003) or b2.tube([(s * .25, 0, .01), (s * .25, 0, .15)], .008, m("iron"), seg=8) for s in (-1, 1)]; b2.tube([(-.27, 0, .15), (.27, 0, .15)], .008, m("iron"), seg=8); b2.box((.50, .012, .012), (0, -.105, .055), m("iron"), b=.002); b2.sheet(lambda a, e: ((a - .5) * .45, -.085 - .03 * e - .10 * max(0, e - .3), .15 * (1 - e) ** 1.4 + .004), 3, 10, m("kraft"), (0, 0, .45, .3), two=.0004)
b2.lathe([(0, 0), (.05, 0), (.052, .01), (.04, .06), (.012, .085), (.008, .09)], m("iron"), cp(1.62, .30), seg=24); ropecoil = pt.ropecoil
with b2.at(cp(.86, .18), 0): b2.lathe([(0, 0), (.036, 0), (.038, .09), (.035, .09), (.033, .005), (0, .004)], m("tin"), seg=22); [b2.box((.007, .007, .17), (.012 * math.cos(k * 1.3), .012 * math.sin(k * 1.3), .09), m(["wood_red", "plastic_yellow", "paint_green"][k % 3]), rot=(6 * math.sin(k), 7 * math.cos(k * 2), 0), b=.001) for k in range(7)]
S.add(b, "HARDWARE_counter"); S.add(b2, "HARDWARE_counter_things"); S.put("tape", cp(.72, .30), 40); S.put("pliers", cp(-.12, .20), 0) if False else None; S.put("trowel", cp(1.95, .3), 70); S.put(pt.boxp("box0", HW, w=.18, d=.12), cp(-1.75, .30), 82); S.put(pt.boxp("box4", HW, w=.18, d=.12), cp(-1.95, .42), 100); S.put(pt.boxp("box6", HW, w=.16, d=.10), cp(-1.86, .36, CT + .106), 78); S.put("radio", (u0 + .24, 7.95, .757), 96, .8); S.put(pt.cup("stoneware_blue", .5), cp(-.02, .55), 20); S.put("stool_wood_a", (1.35, 6.9, 0), 12, 1.); S.solid((1.15, 6.7, 0), (1.55, 7.1, .44))
b = B()      # key board and notices on a post at the end of the counter
b.box((.10, .10, H), (1.05, 8.72, H / 2), m("paint_green"), b=.006); b.box((.80, .02, .62), (1.05, 8.66, 1.75), m("oak"), b=.004); 
for j in range(5):
    for i in range(12): x, z = 1.05 - .35 + i * .0636, 1.98 - j * .112; b.tube([(x, 8.648, z), (x, 8.628, z), (x, 8.624, z + .006)], .0015, m("brass"), seg=5); c = m(["brass", "steel", "steel"][(i * 7 + j) % 3]); b.lathe([(.009, -.001), (.009, .001)], c, (x, 8.632, z - .012), rot=(90, 0, 0), seg=10); b.lathe([(0, .001), (.009, .001)], c, (x, 8.632, z - .012), rot=(90, 0, 0), seg=10); b.box((.005, .002, .034), (x, 8.632, z - .036), c, b=.0004); b.box((.006, .0018, .014), (x + .004, 8.632, z - .042), c, b=.0004)
S.add(b, "HARDWARE_keys"); S.solid((.65, 8.6, 0), (1.45, 8.8, 2.0))
# ------------------------------------------------------------------ pegboard and bench, right
b = B(); BA, BB_ = 3.1, 9.1; L = BB_ - BA; vm = (BA + BB_) / 2
with b.at((u1, vm, 0), -90):
    b.sheet(lambda a, e: ((a - .5) * L, -.022, .98 + e * 1.62), 1, 1, m("peg"), (0, 0, L, 1.62)); [b.box((L + .08, .03, .05), (0, -.015, z), m("paint_green"), b=.004) for z in (.97, 2.62)]; [b.box((.05, .032, 1.66), (x, -.016, 1.79), m("paint_green"), b=.004) for x in np.linspace(-L / 2, L / 2, 4)]
    [b.box((L, .60 / 5 - .002, .055), (0, -.06 - i * .12, .872), m("worn_top"), b=.006) for i in range(5)]; [b.box((.09, .09, .845), (x, y, .4225), m("oak"), b=.006, grain="z") for x in np.linspace(-L / 2 + .1, L / 2 - .1, 4) for y in (-.08, -.52)]; b.box((L - .1, .50, .03), (0, -.30, .24), m("oak"), b=.004); b.box((L - .1, .03, .12), (0, -.575, .78), m("oak"), b=.004)
S.solid((u1 - .6, BA, 0), (u1, BB_, .90)); S.add(b, "HARDWARE_bench"); pw = lambda x, z: (u1 - .024, vm - x, z)      # x to the right along the board
T = [("saw_hand", [-2.75, -2.48, -2.2], 2.18, 1.), ("hacksaw", [-1.88, -1.70], 2.22, 1.), ("hammer_cross", [-2.8, -2.66, -2.52, -2.38], 1.55, 1.), ("hammer_wood", [-2.2, -2.06, -1.92], 1.55, 1.), ("wrench_pipe", [-1.5, -1.36, -1.22], 2.25, 1.), ("wrench_adj", [-1.48, -1.36, -1.24, -1.12], 1.80, 1.), ("wrench_combi", [-1.66 + i * .085 for i in range(7)], 1.38, 1.), ("bolt_cutters", [-.86, -.62], 2.05, 1.), ("crowbar", [-.34, -.22, -.10], 2.15, 1.), ("screwdriver_a", [-.36 + i * .07 for i in range(5)], 1.62, 1.), ("screwdriver_c", [-.36 + i * .07 for i in range(5)], 1.32, 1.), ("pliers", [.20, .32, .44], 1.62, 1.), ("pliers_tg", [.20, .32, .44], 1.32, 1.), ("wrench_ratchet", [.22, .32, .42], 2.20, 1.), ("axe_a", [.78, 1.0], 2.12, 1.), ("axe_b", [1.24, 1.46], 2.12, 1.), ("hatchet", [.76, .92, 1.08], 1.48, 1.), ("trowel", [1.40, 1.54, 1.68], 1.48, 1.), ("hand_drill", [1.95, 2.18], 2.12, 1.), ("tape_roll", [2.02, 2.16, 2.30], 1.42, 1.), ("padlock_a", [2.5, 2.6, 2.7], 1.40, 1.), ("screwdriver_b", [2.45 + i * .07 for i in range(5)], 1.72, 1.), ("saw_hand", [2.52, 2.76], 2.22, 1.)]
UP = dict(); b = B()
for k, X, z, sc in T:
    for x in X: hang(k, pw(x, z + r.uniform(-.004, .004)), -90, UP.get(k, 1), sc, r.gauss(0, 1.2)); b.tube([(u1 - .022, vm - x, z + .05), (u1 - .05, vm - x, z + .05), (u1 - .056, vm - x, z + .06)], .0022, m("steel"), seg=6)
for k, x, z in (("price0", -2.6, 1.30), ("price1", -2.48, 1.80), ("price7", -1.32, 2.52), ("price13", -.22, 1.14), ("price15", 2.6, 1.22), ("n_tools", 1.9, 1.62)): picture(b, HW, k, w=.17 if k[0] == "p" else .24, loc=(u1 - .036, vm - x, z), rot=-90, curl=.004)
S.add(b, "HARDWARE_hooks"); bt = lambda x, y, z=.90: (u1 - y, vm - x, z)
S.put("vice", bt(-2.35, .42), -90); S.put("drill_press", bt(2.55, .30), -90, .85); S.put("toolbox", bt(-.2, .30), -98); S.put("blowtorch", bt(.45, .26), -60); S.put("plane", bt(-1.25, .32), -30); S.put("lantern_b", bt(1.55, .24), 0, .7); S.put("drill", bt(.85, .32), -70); S.put("hammer_cross", bt(-1.72, .36), 0) if False else None
for i, (k, sc) in enumerate((("tool_chest", .85), ("jerrycan", 1.), ("jerrycan_b", 1.), ("toolbox", 1.), ("propane", 1.), ("bucket_blue", 1.), ("toolbox", 1.))): S.put(k, bt([-2.35, -1.4, -1.0, -.45, .55, 1.05, 1.75][i], .32, .256), -90 + r.gauss(0, 6), sc)
# ------------------------------------------------------------------ goods on the gondolas
def item(k):
    """-> (what to put, width it takes, how many on top of each other, height)"""
    if k.startswith("box"): return pt.boxp(k, HW, w=.17, d=.13), .19, 3, .0999
    if k.startswith("bulb"): return pt.boxp(k, HW, w=.075, d=.075), .082, 1, .13
    if k.startswith("tin"): i = int(k[3:]); rr = (.045, .056, .036)[i % 3]; return pt.can(k, HW, r=rr, h=2 * math.pi * rr / 2.733 + .014), rr * 2 + .012, 2 if rr < .05 else 1, 2 * math.pi * rr / 2.733 + .015
    if k.startswith("paint"): return pt.paintcan(k), .186, 1, .187
    if k.startswith("sand"): return pt.boxp(k, HW, w=.20, d=.028), .225, 1, .24
    d = bring.dims(bring.get(k)); return k, max(d[0], .06) + .03, 1, d[2]
def fill(keys, org, rz, w, zs, dep, hmax, back=True):
    """org: middle of the shelf unit's back edge, rz as for shelf(). keys: one list per shelf"""
    X = mat4(org, rz)
    for z, kk in zip(zs, keys):
        x = -w / 2 + .035; i = 0
        while kk and x < w / 2 - .05:
            k = kk[i % len(kk)] if r.random() < .8 else r.choice(kk); i += 1; g, wd, st, hh = item(k); 
            if x + wd > w / 2 - .02: break
            for row in range(2 if back else 1):
                if r.random() < .06: continue
                n = r.randint(1, st) if st > 1 else 1; 
                for t in range(n):
                    if hh * (t + 1) > hmax: break
                    p = X @ Vector((x + wd / 2 + r.gauss(0, .003), -dep + .10 + row * .16, z + .0005 + hh * t)); S.put(g, tuple(p), rz + r.gauss(0, 2.5 if isinstance(g, list) else 9))
            x += wd
            if wd > .3 and not isinstance(g, list): x += .02
TH = [[["box0", "box1", "box2"], ["box4", "box5"], ["box6", "box7", "box3"], ["box8", "box9"]], [["bucket_zinc"], ["tin0", "tin3"], ["tin1", "tin7", "tin4"], ["bulb0", "bulb1", "bulb2", "bulb3"]], [["toolbox"], ["box8", "box2"], ["tin2", "tin5"], ["bulb2", "bulb3", "bulb0"]], [["sand0", "sand2"], ["oil_tin", "tin3"], ["oil_can"], ["tin6", "tin4", "tin1"]], [["bucket_blue"], ["gloves"], ["sand0", "sand1", "sand2"], ["tape_roll"]], [["toolbox"], ["dustpan"], ["box9", "box4"], ["tin5", "tin0", "tin7"]], [["box1", "box3"], ["sand1", "sand2", "sand0"], ["tin4", "tin6"], ["box5", "box7"]], [["bucket_zinc"], ["lantern"], ["blowtorch"], ["bulb1", "bulb0"]]]
def gondola(uc, name, off):
    b = B(); GA = 4.7; n = 4; w = 1.2; d = .42; h = 1.46
    for sg, rz in ((-1, -90), (1, 90)):      # -90: shelves open towards -u
        for i in range(n):
            vc = GA + (i + .5) * w; org = (uc, vc, 0)
            with b.at(org, rz): z = shelf(b, w, d, h, 4, "worn_top", top=False, side=m("paint_green"), backmat="paint_cream")
            fill(TH[(off + i * 3 + (4 if sg > 0 else 0)) % 8], org, rz, w - .05, z, d, .30); k = r.choice(["price6", "price11", "price15", "price13", "price9", "price8"]); picture(b, HW, k, w=.11, loc=(uc + sg * (d + .002), vc + r.uniform(-.3, .3), z[2] - .011), rot=rz)
    b.box((.90, n * w + .06, .035), (uc, GA + n * w / 2, h + .0175), m("worn_top"), b=.008)
    for v, s in ((GA - .012, -1), (GA + n * w + .012, 1)): b.box((.86, .024, h), (uc, v, h / 2), m("paint_green"), b=.003, grain="z")
    S.add(b, f"HARDWARE_gondola_{name}"); S.solid((uc - .45, GA - .03, 0), (uc + .45, GA + n * w + .03, h)); return GA, GA + n * w, h
for uc, nm, off in ((4.72, "a", 0), (7.24, "b", 3), (9.76, "c", 5)): GA, GB, GH = gondola(uc, nm, off)
# on top of the gondolas
for i, (k, u, v, a, sc) in enumerate([("watering_can", 4.72, 5.1, 20, 1.2), ("watering_can", 4.72, 5.6, 200, 1.2), ("basket_weave", 4.72, 6.4, 0, 1.), ("basket_oval", 4.72, 7.1, 40, 1.), ("bucket_zinc", 4.72, 7.9, 0, 1.1), ("bucket_zinc", 4.72, 8.3, 60, 1.1), ("lantern_b", 7.24, 5.05, 0, 1.), ("lantern_b", 7.24, 5.5, 40, 1.), ("lantern", 7.24, 5.95, 0, 1.1), ("fan", 0, 0, 0, 0), ("toolbox", 7.24, 6.9, 90, 1.), ("toolbox", 7.24, 7.4, 80, 1.), ("radio_green", 7.24, 8.2, 100, 1.), ("crate_a", 9.76, 5.2, 90, 1.), ("seed_tray", 9.76, 6.0, 0, 1.2), ("seed_tray", 9.76, 6.3, 0, 1.2), ("planter", 9.76, 6.9, 0, 1.), ("planter", 9.76, 7.3, 0, 1.), ("kettle_steel", 9.76, 8.1, 30, 1.), ("bucket_wood", 9.76, 8.6, 0, .6)]): sc and S.put(k, (u, v, GH + .036), a, sc)
b = B()      # nail bins at the head of the middle gondola: by the pound
with b.at((7.24, GA - .03, 0), 0):
    b.box((.9, .03, .95), (0, -.015, .475), m("oak"), b=.004)
    for j in range(3):
        z = .30 + j * .24
        for i in range(3):
            x = (i - 1) * .29
            with b.at((x, -.16, z), (24, 0, 0)):
                b.box((.28, .30, .012), (0, 0, -.06), m("pine"), b=.002); [b.box((.012, .30, .12), (s * .134, 0, 0), m("pine"), b=.002) for s in (-1, 1)]; b.box((.28, .012, .10), (0, -.144, -.01), m("pine"), b=.002); b.box((.28, .012, .13), (0, .144, 0), m("pine"), b=.002); b.sheet(lambda a, e: ((a - .5) * .25, (e - .5) * .27, -.035 + .035 * math.sin(math.pi * a) * math.sin(math.pi * e)), 6, 6, m("iron_grey"), (0, 0, .25, .27), col=(.5, .5, .5)); LN = (.05, .075, .035)[(i + j) % 3]
                for _ in range(90): a, e = r.uniform(.08, .92), r.uniform(.08, .92); b.box((LN, .0028, .0028), ((a - .5) * .23, (e - .5) * .25, -.028 + .038 * math.sin(math.pi * a) * math.sin(math.pi * e) + r.uniform(0, .008)), m("iron_grey" if (i + j) % 2 else "steel"), rot=(0, r.uniform(-14, 14), r.uniform(0, 180)), b=.0006)
            picture(b, HW, f"box{(i + j * 3) % 8}", w=.12, loc=(x, -.312, z - .13), rot=(24, 0, 0)) if j == 0 else None
    picture(b, HW, "price6", w=.26, loc=(0, -.035, 1.02)); S.solid((7.24 - .45, GA - .36, 0), (7.24 + .45, GA, .95))
S.add(b, "HARDWARE_nailbins")
# ------------------------------------------------------------------ paint along the back wall
b = B(); PA = 5.05; w = 1.12; n = 5; ks = [f"paint{i}" for i in range(12)]
for i in range(n):
    org = (PA + (i + .5) * w, PV - .006, 0)
    with b.at(org, 0): z = shelf(b, w, .30, 2.52, 6, "worn_top", side=m("paint_green"), backmat="paint_cream")
    for j, zz in enumerate(z):
        for x in range(5):
            k = ks[(i * 2 + (x > 2) + j * 5) % 12]
            for t in range(1 if r.random() < .25 or j == 5 else 2): S.put(pt.paintcan(k), (org[0] - w / 2 + .125 + x * .2175, PV - .19 + r.gauss(0, .004), zz + .0005 + t * .1865), r.gauss(0, 16) + r.choice([0, 180]))
S.solid((PA, PV - .32, 0), (PA + n * w, PV, 2.5)); MU, MV = 7.4, 12.6; MW = 2.5
with b.at((MU, MV, 0), 0):
    b.box((MW, .66, .045), (0, .33, .90), m("worn_top"), b=.008); b.box((MW - .08, .58, .87), (0, .33, .435), m("paint_sage"), b=.004); [b.box((.05, .012, .80), (x, .036, .44), m("paint_green"), b=.003) for x in np.linspace(-MW / 2 + .08, MW / 2 - .08, 5)]; r2 = random.Random(8)
    for _ in range(70): x, y, q = r2.uniform(-MW / 2 + .05, MW / 2 - .05), r2.uniform(.04, .60), r2.uniform(.004, .022); b.lathe([(q, 0), (q * .9, .0008), (0, .001)], m("enamel_white"), (x, y, .9226), seg=10, col=mats.hexl(r2.choice(["#3f6f78", "#8c2f26", "#e2a52f", "#2f5a41", "#9dbccc", "#eee6d2", "#5a3148"])))
S.solid((MU - MW / 2, MV, 0), (MU + MW / 2, MV + .66, .92)); S.add(b, "HARDWARE_paint"); S.put("paint_can_open", (6.75, 12.88, .923), 30); S.put("paint_can_open", (7.1, 13.02, .923), 170, .96); S.put(pt.paintcan("paint4"), (6.42, 13.02, .923), 0); S.put(pt.paintcan("paint7"), (8.4, 12.95, .923), 20); S.put(pt.paintcan("paint7"), (8.4, 12.95, 1.1095), -30)
b = B(); b.card(.52, .52 / D_["swatch"][4], (7.75, 12.98, .923 + .33), q_, uv=tuple(D_["swatch"][:4]), rot=(-14, 0, -8), t=.004); b.box((.3, .16, .012), (7.75, 13.03, .929), m("oak")); [b.box((.022, .003, .26), (6.98 + r.gauss(0, .1), 12.80 + r.gauss(0, .04), .925), m("wood_pale"), rot=(90, 0, r.uniform(0, 180)), b=.0008) for _ in range(5)]
with b.at((8.05, 12.90, .923), 0):
    b.lathe([(0, 0), (.045, 0), (.047, .12), (.044, .12), (.042, .004), (0, .004)], m("tin"), seg=24)
    for k in range(6): a = k * 1.05; X = (.02 * math.cos(a), .02 * math.sin(a), .10); rt = (10 * math.sin(a), 10 * math.cos(a), 0); b.box((.032, .009, .12), X, m(["wood_red", "wood_pale", "paint_green"][k % 3]), rot=rt, b=.003); b.box((.040, .011, .028), (X[0] * 1.9, X[1] * 1.9, .175), m("brass"), rot=rt, b=.002); b.box((.040, .012, .055), (X[0] * 2.4, X[1] * 2.4, .216), m("oats"), rot=rt, b=.003)
S.add(b, "HARDWARE_mix")
for lv, nn in enumerate((4, 3, 2, 1)):      # pyramid of tins at the end of the aisle
    for i in range(nn):
        for j in range(2 if lv < 3 else 1): S.put(pt.paintcan(ks[(lv * 3 + 1) % 12]), (10.05 + (i - (nn - 1) / 2) * .19, 12.65 + j * .19, lv * .186), r.uniform(-20, 20))
S.solid((9.66, 12.55, 0), (10.44, 12.95, .7))
# ------------------------------------------------------------------ rope and chain, left at the back
b = B(); RA, RB = 9.7, 13.9
with b.at((u0, (RA + RB) / 2, 0), 90):
    L = RB - RA; [b.box((.08, .5, .08), (x, -.25, z), m("oak"), b=.004) for x in (-L / 2, 0, L / 2) for z in (.04, 2.06)]; [b.box((.08, .08, 2.1), (x, y, 1.05), m("oak"), b=.005, grain="z") for x in (-L / 2, 0, L / 2) for y in (-.05, -.46)]
    for jz, z in enumerate((.46, 1.07, 1.68)):
        b.tube([(-L / 2, -.30, z), (L / 2, -.30, z)], .012, m("iron"), seg=10)
        for i in range(6):
            x = -L / 2 + .42 + i * .655; R0 = r.uniform(.14, .205); mt = ["hessian", "linen", "hessian", "rope_blue", "steel", "hessian"][(i + jz * 2) % 6]; t = (.008, .011, .006)[(i + jz) % 3]; W = .34
            with b.at((x - W / 2, -.30, z), (0, 90, 0)):
                for zz in (0, W): b.cyl(.24, .014, (0, 0, zz - .007), m("wood_pale"), seg=32, b=.002)
                nt = int((W - .02) / (2 * t)); pr = []
                for k in range(nt): c = .012 + (k + .5) * (W - .024) / nt; pr += [(R0 + t * math.sin(a), c - t * math.cos(a)) for a in np.linspace(0.12, math.pi - .12, 5)]
                b.lathe(pr, m(mt), seg=28, sharp=80)
            y = -.30 - R0; b.tube([(x + .05, y, z), (x + .05, y - .02, z - .14), (x + .06, y - .012, z - .30 - r.uniform(0, .1))], t, m(mt), seg=8)
S.solid((u0, RA - .04, 0), (u0 + .56, RB + .04, 2.1))
for i in range(6): ropecoil(b, (u0 + .54, RA + .35 + i * .68, 2.02), r.uniform(.13, .19), (.007, .010, .012)[i % 3], 7, ["rope", "rope_white", "rope_blue"][i % 3], rot=90) if i % 2 else None
picture(b, HW, "price2", w=.26, loc=(u0 + .56, RA + 2.1, 1.38), rot=90); picture(b, HW, "n_rope", w=.32, loc=(u0 + .515, RA + .02, 1.9), rot=90); picture(b, HW, "price10", w=.2, loc=(u0 + .56, RA + 3.4, .80), rot=90); S.add(b, "HARDWARE_rope")
for u, v, a, k, sc in ((1.35, 14.55, 10, "barrel", .85), (2.25, 14.6, 200, "trash_can", 1.), (3.05, 14.65, 180, "trash_can", 1.), (3.95, 14.75, 0, "bucket_wood_b", 1.)): S.put(k, (u, v, 0), a, sc); S.solid((u - .33, v - .32, 0), (u + .33, v + .32, .75))
S.put("ladder_b", (4.55, 14.35, 0), 90, 1.) if False else None; hang("hose", (3.05, PV - .002, 1.75), 0, 1, .9); hang("hose", (3.75, PV - .002, 1.75), 0, 1, .9); hang("hose", (2.35, PV - .002, 1.75), 0, 1, .9)
# ------------------------------------------------------------------ garden corner, right at the back
b = B(); GV0, GV1 = 9.9, 14.9
with b.at((u1, (GV0 + GV1) / 2, 0), -90): b.box((GV1 - GV0, .03, .09), (0, -.015, 1.62), m("oak"), b=.004); b.box((GV1 - GV0, .03, .09), (0, -.015, 1.0), m("oak"), b=.004)
for i, k in enumerate(["spade", "spade", "spade", "shovel_a", "shovel_a", "shovel_b", "shovel_b", "sledge", "axe_c", "spade", "shovel_a"]): hang(k, (u1 - .03, 10.12 + i * .30, 1.28 if k != "axe_c" else 1.5), -90, 1, 1.05, r.gauss(0, 1.4)); b.lathe([(.006, 0), (.006, .05), (0, .052)], m("iron"), (u1 - .03, 10.12 + i * .30, 1.66), rot=(0, -90, 0), seg=8)
for i, (key, lay) in enumerate((("sack1", 4), ("sack0", 5), ("sack3", 3), ("sack2", 4))):
    for k in range(lay): S.put(pt.sack(key, HW, lie=True), (12.98 + r.gauss(0, .012), 10.5 + i * .72, .003 + k * .142), 90 + r.gauss(0, 3) + 180 * (k % 2))
    S.solid((12.68, 10.5 + i * .72 - .30, 0), (13.3, 10.5 + i * .72 + .30, lay * .145))
for v, k, a, sc in ((13.55, "watering_can", 100, 1.1), (13.95, "watering_can", 80, 1.1), (14.35, "bucket_zinc", 0, 1.2), (14.7, "bucket_zinc", 40, 1.2)): S.put(k, (13.25, v, 0), a, sc)
S.add(b, "HARDWARE_garden"); b = B()      # seed stand: turning wire rack
SU, SV = 11.5, 11.2
with b.at((SU, SV, 0), 18):
    b.lathe([(0, 0), (.24, 0), (.24, .02), (.05, .03), (.018, .05), (.018, 1.62), (.03, 1.64), (0, 1.66)], m("paint_green"), seg=28); 
    for s in range(4):
        with b.at((0, 0, 0), s * 90):
            for j in range(5):
                z = .32 + j * .255; b.tube([(-.17, -.20, z), (.17, -.20, z), (.17, -.165, z), (-.17, -.165, z)], .0025, m("steel"), seg=5, closed=True); b.tube([(-.17, -.20, z + .06), (.17, -.20, z + .06)], .0025, m("steel"), seg=5); [b.tube([(x, -.20, z), (x, -.20, z + .06)], .002, m("steel"), seg=5) for x in (-.17, -.057, .057, .17)]
                for i in range(3): k = f"seed{(s * 5 + j * 3 + i) % 12}"; [picture(b, HW, k, w=.092, loc=((i - 1) * .113, -.176 - c * .006, z + .07), rot=(-7 + r.gauss(0, 1.5), r.gauss(0, 2), 0), t=.002) for c in range(2)]
    with b.at((0, -.02, 1.74), 0): picture(b, HW, "price14", w=.24, loc=(0, 0, 0))
S.add(b, "HARDWARE_seeds"); S.solid((SU - .24, SV - .24, 0), (SU + .24, SV + .24, 1.6)); S.put("bucket_wood", (11.9, 9.95, 0), 0) if False else None
b = B()      # barrel full of handles and brooms
S.put("barrel", (11.55, 9.9, 0), 0, .72); S.solid((11.28, 9.63, 0), (11.82, 10.17, .65)); [b.tube([(11.55 + .11 * math.cos(a), 9.9 + .11 * math.sin(a), .25), (11.55 + .24 * math.cos(a + .2), 9.9 + .24 * math.sin(a + .2), 1.25 + r.uniform(0, .3))], .014, m("wood_pale"), seg=10) for a in np.arange(0, 6.2, .62)]; S.add(b, "HARDWARE_handles"); S.put("broom", (10.9, PV - .30, 0), 0); S.put("brush_deck", (10.6, 14.6, 0), 0) if False else None
# ------------------------------------------------------------------ stove corner by the window, left
b = B(); SU, SV = 1.0, 2.05; ir = m("iron")
b.lathe([(.30, .012), (.30, .03), (.0, .03)], m("slate"), (SU, SV, 0), seg=40); [b.tube([(SU + .13 * math.cos(a), SV + .13 * math.sin(a), .16), (SU + .19 * math.cos(a), SV + .19 * math.sin(a), .10), (SU + .20 * math.cos(a), SV + .20 * math.sin(a), .03)], [.018, .014, .020], ir, seg=8) for a in np.radians([45, 135, 225, 315])]
b.lathe([(0, .14), (.15, .14), (.19, .17), (.20, .21), (.16, .25), (.17, .30), (.225, .42), (.235, .50), (.21, .62), (.16, .72), (.155, .75), (.20, .77), (.205, .79), (.19, .80), (.06, .81), (0, .81)], ir, (SU, SV, 0), seg=40, sharp=50); b.tube([(SU, SV, .80), (SU, SV, 2.35), (SU - .05, SV, 2.62), (SU - .30, SV, 2.80), (SU - .72, SV, 2.85)], .062, ir, seg=20); [b.lathe([(.062, -.02), (.070, -.012), (.070, .012), (.062, .02)], ir, (SU, SV, z), seg=24) for z in (.84, 1.4, 1.96)]
with b.at((SU, SV, 0), 60): b.box((.17, .02, .15), (0, -.222, .47), ir, b=.012); b.box((.10, .006, .06), (0, -.234, .47), m("bulb_soft"), b=.004); b.tube([(.085, -.235, .44), (.085, -.26, .46), (.085, -.235, .50)], .005, m("brass"), seg=8); b.box((.15, .02, .06), (0, -.19, .215), ir, b=.008)
S.solid((SU - .26, SV - .26, 0), (SU + .26, SV + .26, .85)); S.put("kettle_steel", (SU + .02, SV - .02, .81), 200); S.put("chair_school", (2.05, 1.72, 0), 115); S.put("chair_paint_a", (1.85, 2.62, 0), 70) if False else None; S.put("bucket_wood", (.62, 2.72, 0), 20, .8); [b.cyl(r.uniform(.03, .05), .34, (.62 + r.gauss(0, .07), 2.72 + r.gauss(0, .06), .12), m("crate"), rot=(r.gauss(0, 9), r.gauss(0, 9), 0), seg=10) for _ in range(5)]; picture(b, HW, "calendar", w=.34, loc=(u0 + .012, 2.62, 1.75), rot=90, curl=.006); picture(b, HW, "nails", w=.48, loc=(u1 - .012, 2.45, 1.75), rot=-90, curl=.004); picture(b, HW, "sharp", w=.40, loc=(u1 - .012, 1.72, 1.70), rot=-90, curl=.004); picture(b, HW, "n_work", w=.30, loc=(11.05, PV - .012, 1.75)); S.add(b, "HARDWARE_stove"); S.put(pt.clock(.17, "oak_dark"), (10.95, PV - .002, 2.65))
# ------------------------------------------------------------------ windows
for k, u, v, a, sc in (("lantern_b", 1.0, .55, 20, 1.), ("watering_can", 1.65, .50, 60, 1.3), ("bucket_zinc", 2.3, .60, 0, 1.2), ("tool_chest", 3.7, .56, 4, .8), ("lantern", 4.45, .45, 0, 1.2), ("radio_green", 5.0, .60, -10, 1.), ("toolbox", 9.3, .55, -8, 1.1), ("vice", 10.0, .56, 30, 1.), ("lantern_b", 10.6, .5, 0, 1.), ("drill_press", 11.4, .52, 10, .8), ("jerrycan", 12.15, .60, 15, 1.), ("watering_can", 12.8, .50, 120, 1.3)): S.put(k, (u, v, wb), a, sc)
[S.put(pt.paintcan(ks[i]), (2.75 + i * .19 - (.57 if i > 2 else 0) + (.095 if i > 2 else 0), .62, wb + (.186 if i > 2 else 0)), r.uniform(-15, 15)) for i in (0, 1, 2, 3, 4)]
b = B(); [pt.pcard(b, HW, k, (u, .36, wb), r.gauss(0, 6), .15) for k, u in (("price9", 1.2), ("price3", 3.0), ("price15", 4.2), ("price0", 9.65), ("price7", 10.9), ("price12", 12.45))]; S.add(b, "HARDWARE_window_cards"); S.put(pt.doorbell(), (CU - .3, 1.37 + .115, 2.36), 180)
# ------------------------------------------------------------------ beams, things hanging, lamps
b = B(); [b.box((u1 - u0, .18, .20), ((u0 + u1) / 2, v, H - .10), m("oak_dark"), b=.012) for v in (4.3, 8.0, 11.7)]; 
hk = lambda u, v, z: b.tube([(u, v, H - .20), (u, v, z + .02), (u + .012, v, z), (u, v, z - .012), (u - .012, v, z)], .0028, m("iron"), seg=6)
for u, k, sc, dz in ((2.0, "bucket_zinc", 1.2, .36), (2.75, "lantern_b", 1., .53), (3.45, "watering_can", 1.2, .26), (4.9, "basket_oval", 1.1, .30), (5.7, "bucket_zinc", 1.2, .36), (8.6, "lantern", 1.3, .38), (9.3, "basket_weave", 1., .30), (10.3, "bucket_zinc", 1.2, .36), (11.1, "lantern_b", 1., .53), (11.9, "basket_oval", 1.1, .30)): z = H - .20 - r.uniform(.12, .28); hk(u, 4.3, z); S.put(k, (u, 4.3, z - dz), r.uniform(0, 360), sc)
for i, u in enumerate((3.2, 5.9, 8.5, 11.2)): ropecoil(b, (u, 7.91, H - .16), .17, .011, 7, ["rope", "rope_white"][i % 2])
S.add(b, "HARDWARE_beams"); b = B()
for u, v in ((2.35, 4.5), (2.35, 6.9), (5.98, 6.3), (8.5, 6.3), (11.9, 4.8), (11.9, 7.4), (3.4, 11.9), (7.4, 12.95), (11.2, 12.4)): pendant(S, b, u, v, 2.55, H, "enamel_green", .20)
pendant(S, b, 5.6, 17.5, 2.45, H, "enamel_white", .19); S.add(b, "HARDWARE_lamps", ue_shadow=0); fz = H - bring.dims(bring.get("fan"))[2]; S.put("fan", (CU, 9.9, fz), 20)
S.lamp((2.5, 5.7, 2.45), 1600, 3000, 6.5, radius=.12); S.lamp((7.24, 6.3, 2.5), 1600, 3000, 6.5, radius=.12); S.lamp((11.9, 6.1, 2.5), 1600, 3000, 6.5, radius=.12); S.lamp((3.4, 11.9, 2.5), 1400, 3000, 6, radius=.12); S.lamp((9.0, 12.6, 2.5), 1600, 3000, 7, radius=.12); S.lamp((6.8, 17.5, 2.45), 1200, 3000, 7, radius=.12)
# ------------------------------------------------------------------ workshop behind
b = B(); 
with b.at((6.4, v1, 0), 0):
    b.box((3.6, .75, .07), (0, -.375, .865), m("worn_top"), b=.008); [b.box((.1, .1, .83), (x, y, .415), m("pine"), b=.005, grain="z") for x in (-1.7, 0, 1.7) for y in (-.08, -.67)]; b.box((3.4, .6, .03), (0, -.37, .25), m("pine")); b.sheet(lambda a, e: ((a - .5) * 3.4, -.02, 1.05 + e * 1.3), 1, 1, m("peg"), (0, 0, 3.4, 1.3))
S.solid((4.6, v1 - .75, 0), (8.2, v1, .9)); [hang(k, (4.95 + i * .27, v1 - .022, 1.75 if i % 2 else 1.9), 0, 1, 1., r.gauss(0, 2)) for i, k in enumerate(["saw_hand", "hammer_wood", "wrench_pipe", "hacksaw", "hammer_cross", "axe_a", "saw_hand", "bolt_cutters", "pliers", "wrench_adj", "crowbar"])]; S.put("vice", (5.1, v1 - .42, .90), 0); S.put("plane", (6.1, v1 - .4, .90), 20); S.put("tool_cart", (3.2, 18.9, 0), 0, .9); S.solid((2.6, 18.5, 0), (3.8, 19.3, .85)); S.put("shelf_steel", (1.0, 17.3, 0), 90); S.solid((.7, 16.7, 0), (1.3, 17.9, 2.1)); S.put("hand_truck", (12.9, 16.1, 0), -90)
for i in range(16): x = 8.9 + i * .115 + r.gauss(0, .02); hh = r.uniform(2.3, 3.4); b.box((.09, .035, hh), (x, v1 - .22 + r.gauss(0, .03), hh / 2 - .01), m(r.choice(["pine", "pine", "wood_pale", "oak"])), rot=(-5 + r.gauss(0, .6), r.gauss(0, 1), 0), b=.002, grain="z")
S.solid((8.8, v1 - .45, 0), (10.8, v1, 2.2))
for v in (16.9, 17.8):      # saw horses with a board half cut
    b.box((.07, .75, .07), (6.0 + (v - 16.9) * 0, v - .0, .70), m("pine"), b=.003) if False else None
for x in (5.6, 7.2): b.box((.08, .80, .08), (x, 17.2, .68), m("pine"), b=.004); [b.box((.05, .05, .72), (x + sx * .10, 17.2 + sy * .32, .33), m("pine"), rot=(sy * 7, sx * -14, 0), b=.003, grain="z") for sx in (-1, 1) for sy in (-1, 1)]
b.box((2.6, .24, .03), (6.4, 17.1, .735), m("wood_pale"), b=.002); b.box((2.2, .20, .03), (6.5, 17.38, .735), m("pine"), b=.002); S.solid((5.1, 16.95, 0), (7.7, 17.5, .75)); S.put("saw_hand", (6.7, 17.12, .75), 100)
for _ in range(260): b.sheet((lambda x, y, t, k: (lambda a, e: (x + math.cos(t) * (a - .5) * .02 + math.sin(t) * .012 * math.sin(e * k), y + math.sin(t) * (a - .5) * .02 - math.cos(t) * .012 * math.sin(e * k), .004 + .010 * (1 - math.cos(e * k)))))(6.6 + r.gauss(0, .45), 17.0 + r.gauss(0, .35), r.uniform(0, 6.3), r.uniform(3, 7)), 1, 6, m("wood_pale"), (0, 0, .02, .1), two=.0006)
S.add(b, "HARDWARE_workshop")
f = S.film; S.things += [dict(type="look", parts=["HARDWARE_bell"], text="A shop bell, rubbed bright by impatient palms.", hold=.3), dict(type="read", at=f((u1 - .05, vm - 1.9, 1.62)), text="BORROWED TOOLS\ncome home by Friday.\n\n(Otis, this means you.)", prompt="Read the note"), dict(type="read", at=f((u0 + .32, 5.7, 1.6)), text="Three hundred little drawers. Cup hooks. Sash lifts. Left-over keys. String, short. One of them only says DO NOT OPEN, and it has been opened a great deal.", prompt="Look at the drawers"), dict(type="read", at=f((7.75, 12.95, 1.25)), text="HARROW & FINCH\nSixty honest colors. Bring us a leaf, a button or a bit of old wall and we will match it, more or less.", prompt="Look at the colors")]
S.save()
