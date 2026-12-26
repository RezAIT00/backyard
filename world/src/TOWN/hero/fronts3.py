# the three fronts and the pavement, read by store.py
def pockets(m, lay, P, col=(.36, .33, .28)):
    """old anchor holes"""
    for x, z in P: m.push(Tm(x, -.004, z, rx=90)); m.lathe([(.011, 0), (.009, .002), (.001, -.004)], "matte", (.03, .025, .02), n=10); m.pop()
def star(m, x, z, rg, mt="iblack", r=.135, y=0.):
    """cast iron tie plate"""
    a = np.arange(10) / 10 * 2 * np.pi + np.pi / 2 + rg.normal(0, .12); R_ = np.where(np.arange(10) % 2, r * .44, r); V = [(x + q * math.cos(t), y - .012, z + q * math.sin(t)) for q, t in zip(R_, a)]; V += [(x + q * 1.02 * math.cos(t), y + .012, z + q * 1.02 * math.sin(t)) for q, t in zip(R_, a)]; V.append((x, y - .042, z)); F = [(i, (i + 1) % 10, 20) for i in range(10)]; c = (.45, .4, rg.random()); m.add(V, np.array(F)[:, ::-1] if False else F, mt, col=c); m.add(V, [(i + 10, (i + 1) % 10 + 10, (i + 1) % 10, i) for i in range(10)], mt, col=c); m.push(Tm(x, y - .036, z, rx=90)); m.lathe([(.030, 0), (.030, .020), (.024, .024)], mt, c, n=6, sm=False); m.lathe([(.013, .02), (.013, .045), (.009, .048)], mt, c, n=10); m.pop()
def pipe(m, x, z0, z1, rg, mt="icream", y=-.075, r=.046, breaks=(2.1, 4.7, 6.4)):
    """rain pipe of several lengths that no longer line up"""
    zs = [z0] + [q for q in breaks if z0 < q < z1] + [z1]; px = x
    for a, b in zip(zs, zs[1:]):
        dx, dy = rg.normal(0, .005), rg.normal(0, .004); c = (np.clip(.25 + rg.normal(0, .15), 0, 1), .45, rg.random()); e = rg.normal(0, .003); m.tube([(px + dx, y + dy, a - .03), (px + e, y + dy, b)], r, mt, c, n=32, cap=False); m.lathe([(r - .001, b - .062), (r + .006, b - .055), (r + .0085, b - .050), (r + .0085, b - .004), (r + .006, b + .001), (r - .014, b + .002)], mt, c, n=32, at=(px + e, y + dy, 0), cap=False)
        m.box(px - r - .035, px + r + .035, y + r - .012, y + r + .012, (a + b) / 2, (a + b) / 2 + .03, "iblack", (.6, .6, rg.random()), b=.002); zc, xm = (a + b) / 2 + .015, px + (dx + e) / 2; m.sweep([(0, -.014), (.0035, -.014), (.0035, .014), (0, .014)], [(xm - r - .001, -.004, zc)] + [(xm - (r + .001) * math.cos(t), y + dy - (r + .001) * math.sin(t), zc) for t in np.linspace(0, math.pi, 15)] + [(xm + r + .001, -.004, zc)], "iblack", (.6, .6, .3), cap=True)
    if z0 < .3: m.tube(spl([(px, y, z0 + .02), (px, y - .01, z0 - .05), (px, y - .06, z0 - .11), (px, y - .13, z0 - .13)], 5), r * 1.02, mt, (.7, .7, .5), n=16)
def lines(m, P, r, rg, col=(.022, .022, .022), sag=.03, clips=True):
    """cable on a wall: hangs a little between clips"""
    Q = [np.array(P[0], float)]
    for a, b in zip(P, P[1:]):
        a, b = np.array(a, float), np.array(b, float); n = max(1, int(np.linalg.norm(b - a) / .8)); sg = sag * rg.uniform(.3, 1.6, n)
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            for t in np.linspace(0, 1, 7)[1:]: v = p + (q - p) * t; v = v - [0, 0, (sg[i] * 4 * t * (1 - t)) if abs(b[2] - a[2]) < .5 * abs(b[0] - a[0]) else 0]; Q.append(v)
            clips and m.box(p[0] - .012, p[0] + .012, p[1] - r - .002, p[1] + r + .004, p[2] - r - .003, p[2] + r + .003, "galv", (.35, .34, .32), b=.001)
    m.tube(Q, r, "rubber", col, n=7)
def lath_blind(m, x0, x1, zt, zb, y, rg, col=(.60, .56, .46), an=.55, broken=0):
    n = int((zt - zb) / .040); c = np.array(col)
    for i in range(n):
        z = zt - .05 - i * .040; t = rg.normal(0, .0015); dr = 0 if i > broken else rg.uniform(.0, .05); dy, dz = .022 * math.cos(an), .022 * math.sin(an); X = np.linspace(x0, x1, 9); bow = .006 * np.sin((X - x0) / (x1 - x0) * np.pi * 2) * rg.normal(0, 1); V = np.r_[np.c_[X, 0 * X + y - dy, z - dz + bow + t - dr * (X - x0) / (x1 - x0)], np.c_[X, 0 * X + y + dy, z + dz + bow + t - dr * (X - x0) / (x1 - x0)]]; m.add(V, gridf(9, 2), "satin", col=c * rg.uniform(.78, 1.02), sm=True)
    m.box(x0, x1, y - .026, y + .026, zt - .045, zt, "satin", c * .8, b=.002); m.box(x0, x1, y - .013, y + .013, zb - .02, zb, "satin", c * .8, b=.002); [m.tube([(x, y - .022, zb), (x, y - .022, zt)], .0012, "linen", (.6, .57, .5), n=4, cap=False) for x in np.linspace(x0 + .15, x1 - .15, 3)]
def ribmat(m, w, d, rg):
    """rubber door mat: frame, long ribs with open channels between, cross ribs underneath, dust from shoes in the channels and on the walked middle"""
    f_ = .026; bl = np.array((.030, .028, .026)); du = np.array((.135, .118, .095)); m.box(-w / 2 + .004, w / 2 - .004, -d / 2 + .004, d / 2 - .004, 0, .003, "rubber", bl + (du - bl) * .75, b=0)
    [m.box(*q, 0, .011, "rubber", bl * 1.1, b=.003) for q in ((-w / 2, w / 2, -d / 2, -d / 2 + f_), (-w / 2, w / 2, d / 2 - f_, d / 2), (-w / 2, -w / 2 + f_, -d / 2 + f_, d / 2 - f_), (w / 2 - f_, w / 2, -d / 2 + f_, d / 2 - f_))]
    n = int((d - 2 * f_) / .0125); p = (d - 2 * f_) / n; X = np.linspace(-w / 2 + f_, w / 2 - f_, 9)
    for i in range(n):
        y = -d / 2 + f_ + (i + .5) * p
        for x0, x1 in zip(X[:-1], X[1:]): u = math.exp(-((x0 + x1) / 2 / .24) ** 2 - ((y + .03) / .17) ** 2); m.box(x0 + .0015, x1 - .0015, y - .0031, y + .0031, .002, .0102 - .0012 * u * rg.uniform(.6, 1), "rubber", bl + (du - bl) * np.clip(.10 + .42 * u + rg.normal(0, .05), 0, .8), b=.0012)
    [m.box(x - .0022, x + .0022, -d / 2 + f_, d / 2 - f_, .002, .0072, "rubber", bl + (du - bl) * .25, b=0) for x in X[1:-1]]
def sillstones(m, W, rg, c=.55, l=1.2):
    """the row of granite the whole shopfront stands on, from pier to pier: no end of it shows"""
    n = round((W - .92) / l); w = (W - .92) / n
    for i in range(n): dz, dy = rg.normal(0, .0008), rg.normal(0, .0010); m.box(.46 + i * w + .0015, .46 + (i + 1) * w - .0015, -.004 + dy, .11, -.25, .012 + dz, "granite", np.array((1, 1, .98)) * c * rg.uniform(.86, 1.08), b=.009)
def grocer():
    b = GR_; m = M(); bm = bmat(b); rg = RG(1301); W = b.W; T = 8.52; FZ = 4.22
    # ----- wall of the upper floor
    zs, sp = 5.03, 7.0; ops = [dict(x0=x - .51, x1=x + .51, z0=zs, z1=sp + rg.normal(0, .004), rise=.135) for x in (1.62, 4.02, 6.49, 8.99, 11.42)]; pier = [(0, .46), (W - .46, W)]
    lay = Lay(3); ring = 2 * (.1016 + J) + .006; field(lay, 0, W, FZ, 7.50, ops, bond=6, ring=ring, headfirst=2); pl = [((10.05, 5.6), (1.45, 1.0)), ((3.1, 7.3), (.7, .35)), ((.9, 4.55), (.75, .28))]                    # places where the wall was mended
    mend = lambda x, z: any(((x - c[0]) / r[0]) ** 2 + ((z - c[1]) / r[1]) ** 2 + .5 * (vn(np.array([[x, 0, z]]), 5., 9)[0] - .5) < 1 for c, r in pl[1:]) or (9.62 < x < 10.62 and 5.75 < z < 7.36 and (x + .4 * (vn(np.array([[x * 0, 0, z]]), 5., 2)[0] - .5)) > 9.55)
    for i, q in enumerate(lay.L):
        if mend(q[0], q[1]): lay.L[i] = q[:7] + ("dark" if rg.random() < .55 else "red", (.70, .52, .47))
    for q in ops: archring(lay, q, 2, y=-.003)
    q5 = ops[4]; q2 = Lay(5); field(q2, q5["x0"] + .004, q5["x1"] - .004, q5["z0"] - .02, q5["z1"] + .13, (), bond=0, y=.055); q2.L = [e for e in q2.L if e[1] < arch(q5["x0"], q5["x1"], q5["z1"], .135, np.array([e[0]]))[0] - .02]                                 # last window is bricked up
    # corbelled cornice: courses that step out, dentils, a row of pendants, parapet
    co = Lay(7); z = 7.50; k = CR; zc = lambda i: 7.50 + (i + .5) * CR
    crs(co, 0, W, zc(0), .012); crs(co, 0, W, zc(1), .034); crs(co, 0, W, zc(2), .034, l=.0956, gap=1); crs(co, 0, W, zc(2), -.004, l=BL); crs(co, 0, W, zc(3), .058)
    for r_ in range(4): crs(co, 0, W, zc(4 + r_), .024)
    for i in range(27):                                                                          # pendants
        x = .22 + i * (W - .44) / 26
        if i in (17,): continue
        for r_, (o, w_) in enumerate(((.045, .0956), (.066, .0956), (.088, .2032))): co.add(x + rg.normal(0, .002), zc(5 + r_), w_ if r_ < 2 else .1986, BH, -o, rg.normal(0, .6), head=r_ < 2)
    crs(co, 0, W, zc(8), .112); crs(co, 0, W, zc(9), .128, l=.0956); crs(co, 0, W, zc(10), .128); crs(co, 0, W, zc(11), .06)
    [crs(co, 0, W, zc(i), .0, off=.1 * (i % 2)) for i in (12, 13, 14)]; T = zc(14) + CR / 2
    # piers beside the shopfront
    pi = Lay(9); [field(pi, a, e, -.30, FZ, (), bond=6, y=-.012, headfirst=1 + i) for i, (a, e) in enumerate(pier)]
    sl = [(q["x0"] - .1, q["x1"] + .1, q["z0"] - .1) for q in ops]; stars = [(2.82, 4.72), (7.74, 4.74), (10.22, 4.70)]
    so = soil((.475, .425, .41), T, sl, [(x, z - .08, .8) for x, z in stars] + [(3.42, 4.48, .3), (9.55, 4.48, .3), (6.5, 4.46, .2)], [(.30, .17), (12.8, .10)], [(3.18, 9.86, 4.46, 4.92)], seed=11, base=-.05, k=1.35)
    tone = lambda P: (.80 + .42 * vn(P, .9, 21))[:, None] * np.ones(3); sets = dict(red=.72, soft=.15, dark=.07, worn=.06)
    lay.draw(m, sets, tone, so, depth=.115); q2.draw(m, dict(red=.5, buff=.2, soft=.3), tone, lambda P: so(P) * .85); co.draw(m, sets, tone, lambda P: so(P) * np.clip(1 - 1.2 * np.clip(.05 + P[:, 1:2], 0, .1), .7, 1), depth=.17); pi.draw(m, sets, tone, so, depth=.05)
    mc = lambda P: so(P) * np.array([.86, .93, .90]); mortar(m, 0, W, FZ - .03, 7.52, ops, col=mc, seed=3); mortar(m, q5["x0"], q5["x1"], zs - .02, 7.17, (), y=.064, col=lambda P: mc(P) * .9, seed=4, amp=1.6); mortar(m, 0, W, 7.50, T, (), y=.010, col=mc, seed=5); [mortar(m, a, e, -.3, FZ, (), y=-.005, col=mc, seed=6) for a, e in pier]
    for (x0, x1) in pier: m.box(x0 + .02, x1 - .02, -.002, .3, -.3, FZ, "mortar", (.5, .45, .4), b=0)
    for q in ops: jambs(m, q); wsill(m, q, rg)
    m.box(.03, W - .03, .10, .30, FZ - .5, FZ + .06, "lead", (.03, .03, .03), b=0); coping(m, -.03, W + .03, -.055, .30, T, rg, miss=(9,))
    # date stone
    m.box(W / 2 - .52, W / 2 + .52, -.022, .04, 7.60 + CR * 2.2, 7.60 + CR * 2.2 + .01, "limestone", (.5, .46, .38), b=.002) if False else None
    # ----- windows, no two alike
    sash(m, bm, ops[0], "pcream", rg, (2, 2), 6, .0, seed=1); drape(m, 1.15, 1.60, 7.02, 5.02, .30, RG(3), folds=6, pull=-.7); drape(m, 1.70, 2.09, 7.02, 5.00, .30, RG(4), folds=5, pull=.35); sash(m, bm, ops[1], "pcream", rg, (2, 2), 9, .0, seed=2); rollblind(m, 3.54, 4.50, 7.08, 6.06, .27, RG(6)); sash(m, bm, ops[2], "pcream", rg, (2, 1), None, .24, seed=3); rooms()[6].put(bm @ Tm(6.49, .09, zs, s=(1.02, 1, 1.08)), ue_col=0, ue_shadow=1)
    q = ops[3]; x0, x1 = q["x0"], q["x1"]; al = (.66, .66, .63)                                                                                                 # aluminium sash of the sixties in a frame of plain boards, too small for the hole
    bd(m, x0, x1, .10, .14, sp - .10, sp + .134, "ply2", rg, .5, .5) if False else m.prism([(x0 + .003, sp - .12), (x1 - .003, sp - .12)] + list(zip(np.linspace(x1 - .003, x0 + .003, 13), arch(x0, x1, q["z1"], .135, np.linspace(x1, x0, 13)) - .004)), .095, .12, "ply2", (.50, .47, .43)); [m.box(a, e, .085, .15, zs, sp - .12, "alu", al, b=.002) for a, e in ((x0 + .004, x0 + .045), (x1 - .045, x1 - .004))]; m.box(x0, x1, .085, .15, zs, zs + .035, "alu", al, b=.002); m.box(x0, x1, .085, .15, sp - .155, sp - .12, "alu", al, b=.002)
    for s, (yy, a, e) in enumerate(((.10, zs + .93, sp - .155), (.125, zs + .035, zs + .965))): [m.box(*c, yy, yy + .02, *d, "alu", al, b=.0015) for c, d in (((x0 + .045, x0 + .075), (a, e)), ((x1 - .075, x1 - .045), (a, e)), ((x0 + .075, x1 - .075), (a, a + .03)), ((x0 + .075, x1 - .075), (e - .03, e)))]; pane(m, x0 + .07, x1 - .07, a + .025, e - .025, yy + .01, "glass", seed=s + 50)
    lath_blind(m, x0 + .08, x1 - .08, sp - .16, zs + .55, .20, rg, (.40, .37, .30), broken=6); rooms()[6].put(bm @ Tm(q["x0"] + .51, .07, zs, s=(-1.02, 1, 1.05)), ue_col=0, ue_shadow=1)
    m.quad((x0 + .3, .165, zs + .06), (x1 - .22, .165, zs + .05), (x1 - .24, .172, zs + .44), (x0 + .31, .172, zs + .45), "paper", (.45, .38, .26)); m.push(Tm(6.49, 0, 0)); aircon(m, .04, zs + .05, y=.05); m.pop(); m.box(ops[2]["x0"] + .05, 6.49 - .27, .14, .155, zs + .04, zs + .45, "ply2", (.5, .47, .42), b=.001); m.box(6.49 + .35, ops[2]["x1"] - .05, .14, .155, zs + .04, zs + .45, "ply2", (.46, .43, .4), b=.001)
    # ----- things that collect on a wall
    [star(m, x, z, rg) for x, z in stars]; pockets(m, lay, [(x, z) for x in (3.42, 5.02, 6.5, 8.05, 9.55) for z in (4.53, 4.85)]); pipe(m, .27, .05, 7.72, rg, "icream", y=-.075)
    m.push(Tm(.27, -.09, 7.78)); m.lathe([(.05, -.16), (.06, -.12), (.15, .05), (.155, .16), (.14, .16)], "icream", (.4, .5, .3), n=4, a0=math.pi / 4, sm=False); m.pop()
    lines(m, [(.5, -.035, 4.42), (5.2, -.035, 4.40), (5.2, -.035, 4.405), (12.6, -.035, 4.43)], .008, rg, sag=.028); lines(m, [(.5, -.03, 4.385), (7.9, -.03, 4.37)], .006, rg, (.10, .095, .085), sag=.05); lines(m, [(7.9, -.03, 4.37), (7.9, -.025, 5.4), (7.93, -.025, 7.4)], .006, rg, (.10, .095, .085)); m.box(7.80, 8.0, -.09, 0, 4.30, 4.50, "iblack", (.5, .5, .4), b=.004); m.tube([(12.38, -.03, 4.43), (12.38, -.03, 7.62)], .0135, "galv", (.45, .45, .44), n=10); [m.box(12.35, 12.41, -.045, 0, z_, z_ + .02, "galv", (.4, .4, .38), b=.001) for z_ in (4.9, 5.9, 7.0)]
    [m.tube([(W - .55, 0, z_), (W - .55, -.12, z_ + .01)], .009, "iblack", (.6, .6, .4), n=8) or m.lathe([(.012, z_ - .01), (.030, z_ + .0), (.034, z_ + .03), (.022, z_ + .045), (.030, z_ + .06), (.012, z_ + .075)], "gloss", (.30, .16, .09), n=14, at=(W - .55, -.12, 0)) for z_ in (6.92, 7.10, 7.28)]
    for k_, z_ in enumerate((6.95, 7.13, 7.31)): t = np.linspace(0, 1, 26)[:, None]; a_, e_ = np.array([W - .55, -.12, z_]), np.array([W + 6.2, 1.1 + .1 * k_, 6.35 + .05 * k_]); q_ = a_ + (e_ - a_) * t; q_[:, 2] -= (.42 + .09 * k_) * 4 * (t * (1 - t))[:, 0]; m.tube(q_, .0065, "rubber", (.018, .018, .018), n=6)
    for k_, (x_, z_, x2, z2, s_) in enumerate(((12.05, 7.30, 14.6, 8.5, .55), (12.15, 7.12, 15.1, 8.1, .75))): t = np.linspace(0, 1, 40)[:, None]; a_, e_ = np.array([x_, -.06, z_]), np.array([x2, -17.6, z2]); q_ = a_ + (e_ - a_) * t; q_[:, 2] -= s_ * 4 * (t * (1 - t))[:, 0]; m.tube(q_, .008, "rubber", (.018, .018, .018), n=6)
    # ----- the shopfront, 1901
    S = dict(mt="pgreen", riser=.55, head=2.62, top=3.35, coat="coatg"); P = block.front_plan(b); n = 0
    fills = [{0: "ply", 4: "prism", 5: "prism", 6: "prism", 7: "painted", 8: "prism"}, {}, {}, {0: "prism", 1: "prism", 2: "vent", 3: "painted", 5: "prism"}]
    for kd, u0, v0, u1, v1 in P:
        if kd != "glass": continue
        X, l = seg((u0, v0), (u1, v1)); m.push(X); S["bare"] = (.34, .24, .24, .48)[n]; bay(m, l, S, rg, *((3, 9) if l > 4.5 else (2, 6) if l > 2 else (1, 2)), tfill=fills[n]); m.pop(); n += 1
    woodcorner(m, P, S, RG(501))
    d0, d1, vd = 6.724, 7.764, 1.37
    RECESS["grocer"] = (P[1][3] - .16, P[4][3] + .16)
    for x in (P[1][3], P[4][3]): m.push(Tm(x, .10, 0, rz=0)); m.lathe([(.062, -.05), (.062, .16), (.046, .20), (.040, .24), (.040, 2.46), (.05, 2.49), (.044, 2.52), (.062, 2.60), (.066, 2.62)], "pgreeni", (.02, .55, rg.random()), n=20); m.pop()                        # iron posts at the corners of the recess
    for i_, (a, e) in enumerate(((d0, d0 + .04), (d1 - .04, d1))): bd(m, a, e, vd - .0186, vd + .10, 0, 3.35, "pgreen", rg, .3, .35, b=.002); flakes.peel(m, (e, vd - .02, .034), (0, 0, 1), (-1, 0, 0), 2.175, .04, lambda u, v: .14 + .50 * np.exp(-u / .13) + (.42 if i_ else .16) * np.exp(-((u - 1.06) / .22) ** 2), 610 + i_, "coatg", lift=.8)
    bd(m, d0 + .04, d1 - .04, vd - .03, vd + .09, 2.21, 2.30, "pgreen", rg, .25, .5, b=.006); bd(m, d0 + .04, d1 - .04, vd - .01, vd + .06, 3.30, 3.35, "pgreen", rg); pane(m, d0 + .04, d1 - .04, 2.30, 3.30, vd + .02, "glassd", old=1., seed=77); special.text(m, "130", .23, (d0 + d1) / 2, vd + .032, 2.44, "matte", (.62, .47, .16), "Rye-Regular.ttf", .001) if False else None
    porch(m, P, d0, d1, vd, "cement", (.62, .59, .53), 41); m.box(d0 + .0, d1 - .0, vd - .06, vd + .12, -.02, .032, "pbrown", (.95, .5, .2), b=.008); sillstones(m, W, rg); m.push(Tm((d0 + d1) / 2 + .03, .82, .019, rz=2.5)); ribmat(m, .86, .56, RG(77)); m.pop()
    V0 = len(m.V); y0, y1 = .02, vd + .05; [bd(m, P[1][3] - .3 + i * .083, P[1][3] - .3 + (i + 1) * .083 - .003, y0, y1, 3.352 + rg.normal(0, .0015), 3.375, "pcream", rg, .24, .35, b=.003, grain=1) for i in range(int((P[4][3] - P[1][3] + .6) / .083))]
    for V in m.V[V0:]: V[:, 1] = np.minimum(V[:, 1], np.interp(V[:, 0], [P[1][3], d0, d1, P[4][3]], [.15, vd + .05, vd + .05, .15]))
    m.push(Tm(7.24, .72, 3.35)); m.lathe([(.05, 0), (.05, -.02), (.03, -.03), (.028, -.07)][::-1], "satin", (.55, .5, .4), n=16); m.lathe([(.0004, -.1595), (.0085, -.1580), (.0162, -.1540), (.0226, -.1475), (.0272, -.1390), (.0296, -.1290), (.0296, -.1190), (.0274, -.1090), (.0236, -.0990), (.0200, -.0890), (.0182, -.0800), (.0178, -.0690)], "emitwarm", n=30); m.pop()
    dm = M(); doorleaf(dm, d1 - d0 - .084, 2.185, "pgreend", RG(4), coat="coatg"); D_ = bm @ Tm(d0 + .042, vd, .024); build.door_obj(b, D_, dm); build.DOORS[-1]["parts"] += ["SIGNS_door_grocer"]
    # sign board of three planks over the whole width, its frame, the tin cornice above it
    zf0, zf1 = 3.40, 4.06; bd(m, .46, W - .46, -.03, .10, 3.33, 3.44, "pgreen", rg, .15, .5, b=.006); strip(m, [(0, 0), (.028, .0), (.034, .012), (.022, .03), (0, .036)], [(.46, -.03, 3.40), (W - .46, -.03, 3.40)], "pgreen", rg, .2, .5)
    for i in range(4):
        a, z_ = .46, 3.44 + i * .1555
        for e in ([4.9, 9.7, W - .46] if i % 2 else [3.2, 7.6, W - .46]): bd(m, a + .0012, e - .0012, -.088 + rg.normal(0, .0022), .0, z_ + .0016, z_ + .1555 - .0016, "pgreen", rg, .20, .25, b=.003); a = e
    m.box(.46, W - .46, -.07, .08, 3.42, 4.08, "lead", (.03, .03, .025), b=0)
    for a, e in ((.36, .50), (W - .50, W - .36)): bd(m, a, e, -.13, .0, 3.30, 4.10, "pgreen", rg, .25, .3, b=.008); slab(m, [(p * .16, 4.10 + q * .40) for p, q in SCROLL], a + .025, e - .025, "pgreen", (.3, .5, rg.random()), y=-.11)
    cp = [(0, 0), (.05, 0), (.06, .02), (.10, .035), (.15, .075), (.17, .085), (.17, .115), (.185, .125), (.20, .15), (.20, .162), (0, .20)]; V0 = len(m.V); strip(m, cp, [(.30, .02, 4.07), (.30, -.09, 4.07), (W - .30, -.09, 4.07), (W - .30, .02, 4.07)], "pgreeni", rg, .20, .5, step=.18)
    for i in range(V0, len(m.V)): V = m.V[i]; V[:, 2] += (.012 * (fb(V, 3., 4) - .5) - .022 * np.exp(-((V[:, 0] - 8.7) / .3) ** 2) * (V[:, 1] < -.2)); V[:, 1] += .020 * (fb(V, 2.2, 5) - .5) * (V[:, 1] < -.12)
    [m.box(x - .017, x + .017, -.155, -.09, 4.075, 4.10, "pgreeni", (.4, .6, rg.random()), b=.004) for x in np.arange(.62, W - .6, .088) if rg.random() > .05]
    for x_ in (2.6, 6.45, 10.4):
        g_ = M(); goose(g_, x_ + rg.normal(0, .02), -.05, 4.40 + rg.normal(0, .008), L=.62); g_.F = [(F_, U_, "iblack" if mt_ == "metal" else mt_, s_) for F_, U_, mt_, s_ in g_.F]; g_.C = [np.tile((.35, .4, rg.random()), (len(c_), 1)) if mt_ == "iblack" else c_ for c_, (_, _, mt_, _) in zip(g_.C, g_.F)]; m.merge(g_)
    # canvas over the left window only
    AW["faded"] = [(.060, .098, .066), (.30, .265, .195)]; m2 = M(); awning(m2, .47, 5.752, 3.32, "faded", .62, .32, y=-.06, seed=3, val=.19, ends=False, foot=.092)
    mats.canvas("awncloth", .47, (5.752 - .47) / 25); m2.F = [(F_, U_, "awncloth" if mt_ == "cloth" else mt_, s_) for F_, U_, mt_, s_ in m2.F]          # sun comes through the cloth, leaks and seams are on it
    for i, V in enumerate(m2.V): V[:, 2] += -.02 * np.exp(-((V[:, 0] - 4.6) / .5) ** 2) * (V[:, 1] < -.4); m2.C[i] = np.clip(m2.C[i] * (1 - .75 * np.clip(fb(V * [1, .5, .5], 1.6, 31) * 1.9 - .55, 0, 1) * np.clip((3.42 - V[:, 2]) / .5, 0, 1) - .25 * fb(V * [3, .4, .4], 3., 8))[:, None], 0, 1)
    # paper on the glass
    y = .12 + .018
    for kind, i, x, z_, w, r in (("notice", 5, 9.88, 1.29, .20, -2.), ("notice", 3, 11.42, 1.42, .20, 1.5), ("notice", 2, 4.98, 1.50, .21, 2.)): clutter_card(m, kind, i, x, z_, w, y, r, rg=rg)
    # ----- west gable above the low neighbour, with what is left of the flour advert
    gable(m, b, T)
    build.rear(m, b, bm, R(b), T); roof(m, b, b.D, R(b), b.top, T - b.top - .06)
    def f(P): P = P.copy(); s_ = np.clip((P[:, 2] - 2.75) / .7, 0, 1); P[:, 2] += -.030 * s_ * np.exp(-((P[:, 0] - 4.1) / 2.3) ** 2) - .016 * s_ * np.exp(-((P[:, 0] - 10.9) / 1.3) ** 2) + .010 * (vn(P * [1, .2, .2], .55, 61) - .5) * s_; P[:, 1] += np.clip((P[:, 2] - 4.2) / 2, 0, 1) * .026 * (vn(P * [1, 0, 1], .42, 62) - .5) * (np.abs(P[:, 1]) < .6); return P
    finish2(m2, "awning", bm, f); finish2(m, "grocer", bm, f); print("T grocer", m.tris(), f"{time.time() - T0:.0f}s", flush=True)
AD = {}
def adimg(n):
    if n not in AD: im = bpy.data.images.load(RT + f"/assets/town/ad_{n}.png"); W, H = im.size; a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4); a[..., :3] = np.where(a[..., :3] <= .04045, a[..., :3] / 12.92, ((a[..., :3] + .055) / 1.055) ** 2.4); AD[n] = a
    return AD[n]
def gable(m, b, T):
    X = build.SIDE["R"](b); m.push(X); D = b.D; z0 = CO.top - .25; lay = Lay(15); step = lambda x: T - .02 - .34 * np.floor(np.maximum(x - 1.6, 0) / 5.2); zr = T; o = dict(x0=12.2, x1=13.15, z0=5.3, z1=6.9, rise=.12); field(lay, .012, D, z0, zr, [o], bond=6, ring=.2286); lay.L = [e for e in lay.L if e[1] + BH / 2 < step(e[0])]; archring(lay, o, 2)
    ax, az, aw = 1.1, 4.95, 6.6; a = adimg("flour"); H_, W_ = a.shape[:2]; ah = aw * H_ / W_ * .56
    def paintleft(P): x, z = (P[:, 0] - ax) / aw, (P[:, 2] - az) / ah; i = (x > 0) & (x < 1) & (z > 0) & (z < 1); q = a[np.clip((z * H_).astype(int), 0, H_ - 1), np.clip((x * W_).astype(int), 0, W_ - 1)]; return i, q
    so = soil((.48, .42, .395), T, [(o["x0"], o["x1"], 5.2)], damp=[(D - .5, .3), (.3, .2)], seed=17, base=z0 - 3); so2 = lambda P: so(P) * np.clip(1.05 - .5 * np.clip(fb(P, .7, 40) - .35, 0, 1), .4, 1)[:, None]
    A_, B_ = Lay(16), Lay(17); A_.rg, B_.rg = lay.rg, lay.rg
    for e in lay.L: i, q = paintleft(np.array([[e[0], 0, e[1]]])); (B_ if i[0] else A_).L.append(e)
    def ink(P): i, q = paintleft(P); c = q[:, :3] * np.array([1.0, .98, .95]) * 1.0; c = c * .75 + c.mean(1, keepdims=True) * .25; return np.clip(c * (.70 + .5 * fb(P, 1.4, 44))[:, None], 0, 1) * (.75 + .25 * so2(P))
    for i, e in enumerate(B_.L): B_.L[i] = e[:7] + (str(np.random.default_rng(i).choice(["p_much", "p_some", "p_little"], p=[.42, .36, .22])), 1.)
    A_.draw(m, dict(red=.5, soft=.3, dark=.1, worn=.1), None, so2, fine=False, depth=.12); B_.draw(m, dict(p_some=1), None, ink, fine=True, depth=.03, mt="bricksp"); mortar(m, 0, D, z0, T - 1.05, [o], col=lambda P: np.where(paintleft(P)[0][:, None], .25 + .55 * ink(P), 1.) * so2(P), g=.035, seed=8); mortar(m, 0, 1.6 + 5.2, T - 1.06, T - .36, (), col=so2, g=.035, seed=9); mortar(m, 0, 1.6, T - .37, T - .02, (), col=so2, g=.035, seed=9); mortar(m, 6.8, 12.0, T - 1.06, T - .70, (), col=so2, g=.035, seed=10)
    jambs(m, o); wsill(m, o, RG(2)); sash(m, bmat(b) @ np.eye(4), o, "pcream", RG(8), (1, 1), 7, seed=30)
    m.pop(); m.push(X); x = 0; rg = RG(33)
    for a0, a1 in ((0, 1.6), (1.6, 6.8), (6.8, 12.), (12., D)): z = float(step(np.array([(a0 + a1) / 2]))[0]); coping(m, a0 - .02, a1, -.04, .30, z, rg, "limestone", col=(.50, .30, .22), l=.62)
    lines(m, [(7.9, -.02, 4.75), (12.0, -.02, 4.72)], .008, rg); m.tube([(9.2, -.05, z0), (9.2, -.05, 7.1)], .028, "galv", (.4, .4, .39), n=12); m.pop()
def dime():
    b = DI; m = M(); bm = bmat(b); rg = RG(136); W = b.W; FZ = 4.30; T0_ = 7.52
    ops = [dict(x0=x - .78, x1=x + .78, z0=5.10, z1=6.86, rise=0) for x in (1.95, 5.10, 8.32, 11.46)]; lay = Lay(23); field(lay, 0, W, FZ, 8.36, ops, bond=6, ring=0.); lay.L = [e for e in lay.L if not (T0_ - .0 < e[1] < 8.12 and e[0] < 0)]
    for q in ops: pass
    flake = lambda x, z: .55 * ex(np.array([8.3 - z]), .5)[0] + .55 * ex(np.array([z - FZ]), .28)[0] + 1.0 * math.exp(-((x - 13.05) / .55) ** 2) + .75 * math.exp(-((x - 6.7) / .35) ** 2) * (z < 5.4) + 1.15 * (vn(np.array([[x, 0, z]]), .8, 71)[0] - .42) + .5 * (vn(np.array([[x, 0, z]]), 4., 72)[0] - .5)
    def pick(e, r):
        f = flake(e[0], e[1]) + r.normal(0, .13); return e[:7] + ("p_little" if f > .86 else "p_some" if f > .56 else "p_much", 1.)
    lay.L = [pick(e, lay.rg) for e in lay.L]; so = soil((.66, .635, .59), 7.6, [(q["x0"] - .12, q["x1"] + .12, 5.0) for q in ops], [(q["x0"] + .1, 4.98, .5) for q in ops[1:3]], [(13.1, .16)], seed=31, k=1.05, base=FZ, low=.25); drawp(lay, m, so, depth=.11); mortar(m, 0, W, FZ - .03, 8.36, ops, y=.0045, col=lambda P: so(P) * (1.12 - .5 * np.clip(fb(P, .8, 71) * 1.6 - .5, 0, 1))[:, None], seed=12, amp=.6)
    pi = Lay(25); [field(pi, a, e, -.30, FZ, (), bond=6, y=-.012) for a, e in ((0, .46), (W - .46, W))]; pi.L = [pick(e, pi.rg) for e in pi.L]; sp = soil((.66, .635, .59), 7.6, seed=32, base=-.05, low=.8); drawp(pi, m, sp, depth=.05); [mortar(m, a, e, -.3, FZ, (), y=-.006, col=lambda P: sp(P) * np.where(np.array([flake(x, z) for x, z in zip(P[:, 0], P[:, 2])]) + .5 * (vn(P, 9., 77) - .5) < .62, 1.30, .92)[:, None], seed=13) for a, e in ((0, .46), (W - .46, W))]; [m.box(a, e, .0, .3, -.3, FZ, "mortar", (.4, .36, .3), b=0) for a, e in ((.02, .44), (W - .44, W - .02))]
    for i, q in enumerate(ops):
        jambs(m, q, col=(.56, .54, .49)); wsill(m, q, rg, col=(.56, .54, .49)); a, e = q["x0"] - .20, q["x1"] + .20; n_ = (a, e) if i != 1 else None                   # stone lintels, one cracked
        for a_, e_, r_ in ([(a, e, 0.)] if i != 1 else [(a, a + 1.05, -.5), (a + 1.056, e, .7)]): m.push(Tm((a_ + e_) / 2, 0, 6.865 + .13, ry=r_)); m.box(-(e_ - a_) / 2, (e_ - a_) / 2, -.022, .10, -.13, .13, "limestone", np.array((.55, .53, .48)) * rg.uniform(.85, 1.08), b=.008); m.pop()
        xm = (q["x0"] + q["x1"]) / 2
        if i in (0, 1, 3):
            bd(m, xm - .06, xm + .06, .085, .20, 5.10, 6.86, "pwhite", rg, .2, .3)
            for s in (-1, 1): q_ = dict(x0=xm + s * .42 - .36, x1=xm + s * .42 + .36, z0=5.10, z1=6.86, rise=0); sash(m, bm, q_, "pwhite", rg, (1, 1), None, .16 if (i, s) == (3, 1) else 0., seed=i * 4 + s + 90)
            rooms()[(9, 6, 0, 6)[i]].put(bm @ Tm(xm, .09, 5.10, s=(1.56, 1, .93)), ue_col=0, ue_shadow=1); (rollblind(m, xm - .74, xm - .06, 6.84, 5.92, .30, RG(41)), rollblind(m, xm + .06, xm + .74, 6.84, 6.30, .30, RG(42), (.36, .33, .25))) if i == 0 else (lath_blind(m, xm - .72, xm - .07, 6.82, 5.95, .30, RG(43), (.42, .40, .34), broken=3), lath_blind(m, xm + .07, xm + .72, 6.82, 5.60, .30, RG(44), (.42, .40, .34))) if i == 1 else (drape(m, xm - .76, xm - .20, 6.84, 5.08, .32, RG(45), (.30, .31, .27), 6, -.5), drape(m, xm + .10, xm + .76, 6.84, 5.10, .32, RG(46), (.30, .31, .27), 7, .2))
        else:                                                                                                    # glass blocks
            m.quad((q["x0"], .12, 5.10), (q["x1"], .12, 5.10), (q["x1"], .12, 6.86), (q["x0"], .12, 6.86), "mortar", (.5, .48, .42))
            for ix in range(8):
                for iz in range(9): x_, z_ = q["x0"] + .005 + ix * .1937, 5.105 + iz * .1945; m.box(x_ + .005, x_ + .1887, .085, .13, z_ + .005, z_ + .1895, "gloss", np.array((.165, .185, .175)) * rg.uniform(.5, 1.3), b=.012)
    # tin cornice, painted many times, rust where the paint let go
    z = T0_; pr = [(0, 0), (.03, 0), (.035, .05), (.02, .07), (.02, .30), (.05, .33), (.06, .36), (.12, .37), (.22, .43), (.27, .50), (.30, .51), (.30, .56), (.33, .58), (.35, .62), (.35, .635), (0, .70)]; V0 = len(m.V); strip(m, pr, [(-.0, .02, z), (-.0, -.02, z), (W, -.02, z), (W, .02, z)], "icream", rg, .34, .45, step=.22)
    for i in range(V0, len(m.V)): V = m.V[i]; V[:, 2] += .016 * (fb(V, 1.8, 14) - .5) - .035 * np.exp(-((V[:, 0] - 9.9) / .35) ** 2) * (V[:, 1] < -.2); V[:, 1] += .022 * (fb(V, 2.4, 15) - .5) * (V[:, 1] < -.1)
    for i, x in enumerate(np.linspace(.35, W - .35, 14)):
        if i == 9: continue
        slab(m, [(p * .20, z + .40 + q * .34) for p, q in SCROLL], x - .055, x + .055, "icream", (.35, .5, rg.random()), y=-.03)
    xs = np.linspace(.35, W - .35, 14); [m.box(a + .16, e - .16, -.034, 0, z + .12, z + .26, "icream", (.28, .4, rg.random()), b=.010) for a, e in zip(xs, xs[1:])]; coping(m, 0, W, .0, .30, 8.36, rg, col=(.5, .44, .36), l=.7)
    pipe(m, W - .28, 3.1, 7.45, rg, "icream", breaks=(4.6, 6.3)); lines(m, [(.3, -.03, 4.52), (6.6, -.03, 4.47), (13.0, -.03, 4.50)], .008, rg, sag=.04)
    # ----- shopfront of 1957: thin aluminium, tiles below, enamel board above
    P = block.front_plan(b); al = (.52, .52, .50); S = dict(riser=.42, head=2.66, top=3.35); n = 0; tile = Lay(1)
    def abay(l, k):
        m.box(0, l, -.05, .06, -.35, .06, "granite", (.62, .61, .58), b=.01); nx = int(round(l / .1085)); px_ = l / nx
        for ix in range(nx):
            for iz in range(3):
                if rg.random() < .035: continue
                c = np.array((.050, .092, .074) if rg.random() > .06 else (.075, .11, .085)) * rg.uniform(.75, 1.2); j_ = rg.normal(0, .0009, 2); m.push(Tm((ix + .5) * px_, -.040 + j_[0], .064 + (iz + .5) * .1185, rz=rg.normal(0, .4), rx=rg.normal(0, .4))); m.box(-px_ / 2 + .0015, px_ / 2 - .0015, 0, .012, -.0577, .0577, "gloss", c * (1 - .5 * (iz == 0) * rg.random()), b=.0025); m.pop()
        m.box(0, l, -.031, .06, .05, .42, "cement", (.42, .42, .41), b=0); m.box(-.005, l + .005, -.062, .09, .42, .465, "alu", al, b=.003); np_ = max(1, round(l / 1.75))
        for i in range(np_ + 1): x = l * i / np_; m.box(max(0, x - .022), min(l, x + .022), -.028, .05, .465, 2.66, "alu", np.array(al) * rg.uniform(.85, 1.05), b=.003)
        m.box(0, l, -.03, .06, 2.62, 2.70, "alu", al, b=.003); m.box(0, l, -.012, .04, .465, .495, "alu", np.array(al) * .8, b=.002)
        for i in range(np_): pane(m, l * i / np_ + .012, l * (i + 1) / np_ - .012, .48, 2.64, .010 + rg.normal(0, .001), "glass", n=(8, 6), seed=int(rg.integers(9999)), tilt=.003)
        for i in range(max(1, round(l / 1.2))): q = max(1, round(l / 1.2)); a, e = l * i / q, l * (i + 1) / q; bd(m, a + .002, e - .002, -.004, .03, 2.70, 3.36, "icream", rg, .16 + .2 * rg.random(), .35, b=.003, j=.002); [m.push(Tm(a + u * (e - a), -.005, zz, rx=90)) or m.lathe([(.008, 0), (.006, .003), (.001, .004)], "alu", (.4, .38, .35), n=10) or m.pop() for u in (.04, .96) for zz in (2.76, 3.04, 3.31)]
    for kd, u0, v0, u1, v1 in P:
        if kd == "glass": X, l = seg((u0, v0), (u1, v1)); m.push(X); abay(l, n); m.pop(); n += 1
    corners(m, P, [(-.35, .06, .0505, "granite", (.62, .61, .58)), (.06, .42, .0405, "gloss", (.050, .092, .074)), (.42, .465, .0625, "alu", al), (.465, 2.62, .0285, "alu", al), (2.62, 2.70, .0305, "alu", al), (2.70, 3.36, .0045, "icream", (.2, .35, .5))])
    d = next(q for q in P if q[0] == "door"); d0, d1, vd = d[1], d[3], d[2]; [m.box(a, e, vd - .03, vd + .06, 0, 3.36, "alu", al, b=.003) for a, e in ((d0, d0 + .045), (d1 - .045, d1))]; m.box(d0, d1, vd - .03, vd + .06, 2.12, 2.19, "alu", al, b=.003); pane(m, d0 + .04, d1 - .04, 2.19, 3.33, vd + .01, "glass", seed=8); [m.box(x_ - .034, x_ + .034, vd - .030, vd + .055, -.02, 3.357, "alu", np.array(al) * .92, b=.004) for x_ in (d0 - .022, d1 + .022)]                    # closes the slit between door frame and side window
    [m.box(*q, "alu", np.array(al) * .95, b=.004) for q in ((d0 + .05, d0 + .13, vd, vd + .045, .02, 2.11), (d1 - .13, d1 - .05, vd, vd + .045, .02, 2.11), (d0 + .13, d1 - .13, vd, vd + .045, .02, .24), (d0 + .13, d1 - .13, vd, vd + .045, 2.0, 2.11))]; pane(m, d0 + .12, d1 - .12, .23, 2.01, vd + .02, "glass", seed=9); m.tube(spl([(d0 + .09, vd + .003, 1.18), (d0 + .09, vd - .05, 1.15), (d0 + .09, vd - .05, 1.0), (d0 + .09, vd + .003, .97)], 4), .010, "chrome", (.5, .5, .48), n=10); [m.push(Tm(d0 + .09, vd + .0005, z_, rx=90)) or m.lathe([(.019, 0), (.019, .003), (.016, .006), (.010, .007)], "chrome", (.46, .46, .44), n=24) or m.pop() for z_ in (1.18, .97)]; m.box(d0 + .13, d1 - .13, vd - .012, vd - .002, 1.02, 1.09, "alu", (.5, .5, .48), b=.002)
    clutter_card(m, "notice", 6, (d0 + d1) / 2 + .1, 1.55, .20, vd + .02, 2., rg=rg); porch(m, P, d0, d1, vd, "terrazzo", (.50, .47, .42), 43); soffit(m, P, d0, d1, vd, 3.36, (.55, .51, .42)); sillstones(m, W, rg)
    zf = 3.785; m.box(.46, W - .46, -.02, .10, 3.354, 4.24, "lead", (.03, .03, .03), b=0); q = 8
    for i in range(q): a, e = .47 + (W - .94) * i / q, .47 + (W - .94) * (i + 1) / q; bd(m, a + .0015, e - .0015, -.082 + rg.normal(0, .003), -.02, 3.46, 4.11, "ired", rg, .10 + .16 * rg.random(), .22, b=.006); [m.push(Tm(a + u * (e - a), -.084, zz, rx=90)) or m.lathe([(.010, 0), (.007, .004), (.001, .005)], "alu", (.42, .36, .30), n=10) or m.pop() for u in (.035, .965) for zz in (3.50, 4.07)]
    for z0, z1, o_ in ((3.38, 3.455, .11), (4.115, 4.19, .13)): m.box(.42, W - .42, -o_, .0, z0, z1, "alu", al, b=.010); m.box(.42, W - .42, -o_ - .008, -o_ + .002, z0 + .026, z0 + .042, "alu", np.array(al) * .55, b=.002)
    m.push(Tm(0, 0, 4.19)); m.quad((.40, -.15, 0), (W - .40, -.15, 0), (W - .40, .04, .06), (.40, .04, .06), "galv", (.35, .34, .32), n=(20, 1)); m.pop()
    S2 = build.style(b); S2.update(riser=.42, top=3.30, head=2.66); display.W["dime"] = dimewin; display.RM.setdefault("dime", display.RM.get("dime")) if "dime" in display.RM else None; inside.shop(m, b, bm, S2, P); [clutter_card(m, k_, i_, x, z_, w, .12 + .016, r, rg=rg) for k_, i_, x, z_, w, r in (("notice", 1, 1.2, 1.9, .27, 1.), ("notice", 9, 1.52, 1.86, .22, -2.), ("card", 11, 4.6, .95, .3, .5), ("notice", 7, 12.3, 2.1, .25, 2.))]
    nbk = b.k.get("own", ""); b.k["own"] = nbk + "R"; build.rear(m, b, bm, R(b), 8.36); b.k["own"] = nbk; roof(m, b, b.D, R(b), b.top, 8.36 - b.top - .06)
    def f(P): P = P.copy(); s_ = np.clip((P[:, 2] - 2.9) / .8, 0, 1); P[:, 2] += -.018 * s_ * np.exp(-((P[:, 0] - 3.4) / 2.) ** 2) + .012 * (vn(P * [1, .2, .2], .5, 65) - .5) * s_; P[:, 1] += np.clip((P[:, 2] - 4.2) / 2, 0, 1) * .022 * (vn(P * [1, 0, 1], .42, 66) - .5) * (np.abs(P[:, 1]) < .6); return P
    finish2(m, "dime", bm, f); print("T dime", m.tris(), f"{time.time() - T0:.0f}s", flush=True)
def dimetest():
    """only the two show windows and the room behind, half a minute: store.py dimetest out=HS_T"""
    b = DI; m = M(); bm = bmat(b); P = block.front_plan(b); S2 = build.style(b); S2.update(riser=.42, top=3.30, head=2.66); display.W["dime"] = dimewin; inside.shop(m, b, bm, S2, P); finish(m, "dimetest", bm)
def cobbler():
    display.W["shoes"] = shoewin
    b = CO; m = M(); bm = bmat(b); rg = RG(126); W = b.W; FZ = 3.42; T = 4.72; mid = (2.35, W - 2.35); TT = lambda x: T + .407 * ((x > mid[0]) & (x < mid[1]))
    lay = Lay(33); field(lay, 0, W, FZ + .21, T + .407, [dict(x0=2.75, x1=W - 2.75, z0=4.02, z1=4.56, rise=0)], bond=0); lay.L = [e for e in lay.L if e[1] + BH / 2 < TT(np.array([e[0]]))[0] + .001]; n = int((W - .9) / CR); [lay.add(.45 + (i + .5) * (W - .9) / n, FZ + .105, BL, (W - .9) / n - J, -.006, 90.) for i in range(n)]                                                   # soldier course over the window
    pi = Lay(35); [field(pi, a, e, -.30, FZ + .21, (), bond=6, y=-.012) for a, e in ((0, .45), (W - .45, W))]
    for x0, x1, z_ in ((2.75, W - 2.75, 3.985), (2.75, W - 2.75, 4.60)): n = int((x1 - x0 + .2) / .1062); [lay.add(x0 - .1 + (i + .5) * (x1 - x0 + .2) / n, z_, .0956, BH, -.016, head=True, kind="buff") for i in range(n)]
    so = soil((.50, .45, .43), T + .2, [(2.7, W - 2.7, 3.95)], [(3.1, 3.92, .25), (5.4, 3.92, .3)], [(.15, .2), (W - .1, .22)], seed=51, base=-.05, k=1.1); sets = dict(dark=.55, red=.30, worn=.10, clinker=.05); tone = lambda P: (.8 + .45 * vn(P, 1.2, 22))[:, None] * np.ones(3); lay.draw(m, sets, tone, so, depth=.09); pi.draw(m, sets, tone, so, depth=.05); mc = lambda P: so(P) * np.array([.74, .78, .76]); o = [dict(x0=2.75, x1=W - 2.75, z0=4.02, z1=4.56, rise=0)]; mortar(m, 0, W, FZ, T - .01, o, col=mc, seed=21); mortar(m, *mid, T - .02, T + .40, (), col=mc, seed=22); [mortar(m, a, e, -.3, FZ + .2, (), y=-.005, col=mc, seed=23) for a, e in ((0, .45), (W - .45, W))]; [m.box(a, e, 0, .3, -.3, FZ, "mortar", (.4, .36, .3), b=0) for a, e in ((.02, .43), (W - .43, W - .02))]
    m.quad((2.76, .030, 4.02), (W - 2.76, .030, 4.02), (W - 2.76, .030, 4.565), (2.76, .030, 4.565), "limestone", n=(60, 12), col=lambda P: np.array((.50, .45, .36)) * (1.1 - .75 * fb(P, 2.2, 5) - .4 * runs(P, 3.4, 4.58, .2, .4) - .3 * runs(P, 5.2, 4.58, .12, .5))[:, None]); special.text(m, "SHOE  REPAIR", .30, W / 2, .024, 4.17, "matte", (.10, .045, .03), "Oswald[wght].ttf", .003); m.box(.3, W - .3, .03, .3, FZ - .1, FZ + .22, "lead", (.03, .03, .03), b=0); m.box(.02, W - .02, .09, .3, FZ, T - .02, "mortar", (.4, .36, .3), b=0); m.box(*mid, .09, .3, T - .03, T + .39, "mortar", (.4, .36, .3), b=0)
    for x0, x1, z_ in ((-.03, mid[0] - .02, T), (mid[0] - .04, mid[1] + .04, T + .407), (mid[1] + .02, W + .03, T)): coping(m, x0, x1, -.05, .30, z_, rg, l=.8, h=.085, col=(.56, .52, .44))
    S = dict(mt="pbrown", riser=.62, head=2.46, top=3.18, coat="coatb", bare=.38); P = block.front_plan(b); n = 0; fl_ = [{1: "painted", 2: "ply"}, {}, {}, {0: "painted"}]
    for kd, u0, v0, u1, v1 in P:
        if kd != "glass": continue
        X, l = seg((u0, v0), (u1, v1)); m.push(X); bay(m, l, S, rg, *((1, 4) if l > 1.7 else (1, 2)), tfill=fl_[n]); m.pop(); n += 1
    woodcorner(m, P, S, RG(502))
    d = next(q for q in P if q[0] == "door"); d0, d1, vd = d[1], d[3], d[2]; [bd(m, a, e, vd - .02, vd + .10, 0, 3.18, "pbrown", rg, .3, .35, b=.006) for a, e in ((d0, d0 + .04), (d1 - .04, d1))]; bd(m, d0 + .04, d1 - .04, vd - .03, vd + .09, 2.16, 2.25, "pbrown", rg, .25, .5, b=.006); pane(m, d0 + .04, d1 - .04, 2.25, 3.14, vd + .02, "glassd", old=1., seed=78); dm = M(); doorleaf(dm, d1 - d0 - .084, 2.14, "pbrown", RG(14)); clutter_card(dm, "card", 5, .47, 1.62, .20, .022, 1.); m.merge(dm, Tm(d0 + .042, vd, .012)); lath_blind(m, d0 + .15, d1 - .15, 2.0, .95, vd + .09, rg, (.52, .47, .36))
    porch(m, P, d0, d1, vd, "cement", (.50, .47, .42), 45); sillstones(m, W, rg, .45); soffit(m, P, d0, d1, vd, 3.18, (.42, .38, .30)); bd(m, .45, W - .45, -.05, .10, 3.174, FZ + .01, "pbrown", rg, .2, .5, b=.008); strip(m, [(0, 0), (.03, 0), (.05, .03), (.06, .035), (.06, .055), (0, .07)], [(.45, -.05, FZ - .08), (W - .45, -.05, FZ - .08)], "pbrown", rg, .3, .6)
    l_ = P[1]; lath_blind(m, l_[1] + .06, l_[3] - .06, 2.42, 1.22, .25, rg, (.50, .45, .34), .9, broken=9); special.text(m, "SOLES  &  HEELS", .125, (l_[1] + l_[3]) / 2, .1325, 1.86, "matte", (.44, .31, .10), "Rye-Regular.ttf", .0006); special.text(m, "while you wait", .10, (l_[1] + l_[3]) / 2, .1325, 1.70, "matte", (.44, .31, .10), "Lobster-Regular.ttf", .0006); r_ = P[5]; [clutter_card(m, k_, i_, r_[1] + x, z_, w, .137, rz, rg=rg) for k_, i_, x, z_, w, rz in (("notice", 4, .35, 1.7, .27, 1.), ("notice", 0, 1.35, 1.55, .24, -2.5), ("card", 5, 1.0, .95, .24, 0.))]
    S2 = build.style(b); S2.update(riser=.62, top=3.12, head=2.46, c=np.array((.16, .09, .06))); inside.shop(m, b, bm, S2, P)
    X = build.SIDE["R"](b); m.push(X); q = Lay(37); field(q, .012, b.D, -.5, 4.42, (), bond=6); sg = soil((.54, .46, .43), 4.4, damp=[(9.6, .5)], rust=[(4.4, 3.2, 1.)], seed=52, base=-.2); q.draw(m, dict(red=.4, soft=.35, dark=.15, worn=.1), tone, sg, fine=False, depth=.05); mortar(m, 0, b.D, -.5, 4.42, (), col=lambda P: sg(P) * .95, g=.04, seed=24); coping(m, 0, b.D, -.04, .28, 4.43, rg, col=(.42, .22, .15), l=.62); pipe(m, 9.6, .05, 4.3, rg, "icream", y=-.052); m.box(4.2, 4.6, -.10, 0, 2.6, 3.0, "iblack", (.5, .5, .5), b=.006); lines(m, [(4.4, -.03, 3.0), (4.4, -.03, 4.4)], .010, rg); m.pop()
    build.rear(m, b, bm, R(b), 4.4); roof(m, b, b.D, R(b, 3), 3.95, T - 4.0); m.tube([(6.9, 1.2, 3.9), (6.9, 1.2, 6.4), (6.9, 1.08, 6.5), (6.9, .98, 6.42)], .024, "galv", (.42, .42, .40), n=10)
    finish2(m, "cobbler", bm, lambda P: np.c_[P[:, 0], P[:, 1], P[:, 2] - .022 * np.clip((P[:, 2] - 2.6) / .6, 0, 1) * np.exp(-((P[:, 0] - 5.9) / 1.4) ** 2)]); print("T cobbler", m.tris(), f"{time.time() - T0:.0f}s", flush=True)
def fr(b, u, off, rz=0., dz=.004):
    """on the pavement in front of a building: u along it, off metres before the wall. front looks to the street"""
    p = b.xy(u, -off); return Tm(p[0], p[1], G(*p) + dz, rz=math.degrees(b.rot) + rz)
def hydrant(m, rg):
    c = (.42, .4, .3); m.lathe([(.145, 0), (.145, .03), (.10, .035), (.098, .05), (.135, .052), (.135, .075), (.088, .08), (.082, .12), (.080, .42), (.098, .43), (.10, .47), (.108, .475), (.108, .50), (.100, .505), (.095, .56), (.075, .60), (.045, .63), (.03, .635)], "iyel", c, n=36); m.lathe([(.024, .63), (.022, .68), (.016, .682)], "iyel", c, n=5, sm=False)
    for a, r, l in ((0, .052, .085), (180, .052, .085), (-90, .070, .095)): m.push(Tm(0, 0, .37 if r < .06 else .35, rz=a) @ Tm(ry=90)); m.lathe([(r * .8, .05), (r * .8, l), (r * 1.12, l + .002), (r * 1.15, l + .045), (r, l + .055), (r * .35, l + .058), (r * .30, l + .085), (r * .28, l + .086)], "iyel", c, n=24); m.pop()
    [m.push(Tm(.118 * math.cos(t), .118 * math.sin(t), .075)) or m.lathe([(.013, 0), (.013, .011), (.006, .012), (.006, .02)], "iyel", (.8, .6, .4), n=6, sm=False) or m.pop() for t in np.arange(8) * math.pi / 4 + .2]; m.tube([(.13, .0, .30), (.16, .02, .22), (.13, .02, .12), (.10, .02, .09)], .004, "iron", (.3, .25, .2), n=6)
def chalkboard(mw):
    """the scanned board with something written on it: rays find the black face of each leaf"""
    from mathutils.bvhtree import BVHTree; from mathutils import Vector
    bput("ph:standing_chalkboard_01", mw); L = get("ph:standing_chalkboard_01"); T_ = [BVHTree.FromPolygons([v.co[:] for v in me.vertices], [p.vertices[:] for p in me.polygons]) for me in L]; m = M()
    def hit(x, z, s):
        h = [q[0].y for q in (t.ray_cast(Vector((x, -s * 2., z)), Vector((0, s, 0))) for t in T_) if q[0]]; return (min(h) if s > 0 else max(h)) if h else None
    for s in (1, -1):
        y0, y1 = hit(.05, .62, s), hit(.05, 1.12, s); k = (y1 - y0) / .5; y = lambda z: y0 + k * (z - .62); ok = lambda x, z: (lambda h: h is not None and abs(h - y(z)) < .004)(hit(x, z, s))
        ex_ = lambda x, z, dx, dz: next((n - 1 for n in range(1, 400) if not ok(x + n * dx, z + n * dz)), 399)      # how far the black face reaches before the frame starts
        xr, xl, zt, zb = .05 + .003 * ex_(.05, .9, .003, 0) - .004, .05 - .003 * ex_(.05, .9, -.003, 0) + .004, .9 + .003 * ex_(.05, .9, 0, .003) - .004, .9 - .003 * ex_(.05, .9, 0, -.003) + .004; print("BOARD", s, *(round(float(v), 3) for v in (y0, k, xl, xr, zb, zt)))
        a, b = (xl, xr) if s > 0 else (xr, xl); u = 0. if s > 0 else .5; q = y(zb) - s * .0025, y(zt) - s * .0025
        m.add(np.array([(a, q[0], zb), (b, q[0], zb), (b, q[1], zt), (a, q[1], zt)]), np.array([[0, 1, 2, 3]]), "shopboard", uv=np.array([(u + .002, .002), (u + .498, .002), (u + .498, .998), (u + .002, .998)]), col=np.ones((4, 3)), sm=False)
    finish(m, "chalk", mw)
def bike(mw, lean=-8.):
    """the town bicycle (bicycle.py) leaning on the brick pier between the two shops. mw: point .40 m before the wall, x along it, y into it"""
    b = bicycle(RG(77)); V = np.concatenate(b.V); T1 = Tm(-.52, 0, 0); P = np.c_[V, np.ones(len(V))] @ (Tm(rx=lean) @ T1).T; low = P[:, 2].min(); off = float((P[:, 1] + np.where((P[:, 2] > .50) & (P[:, 2] < .74), .10, .012)).max()); print("BIKE", np.round(np.ptp(P[:, :3], axis=0), 2), "from the wall", round(off, 3), "tris", b.tris(), flush=True); m = M(); m.merge(b, Tm(0, .40 - off, -low - .002, rx=lean) @ T1); finish(m, "bicycle", mw)
def biketest(): bike(fr(GR_, 12.93, .40, 0.))
def walk():
    """few things, used and put down where somebody needed them"""
    m = M(); rg = RG(9); hydrant(m, rg); finish(m, "hydrant", fr(GR_, 13.4, 3.05, 200)); put = lambda k, mw, **a: bput(k, mw, **a)
    put("ph:painted_wooden_bench", fr(GR_, 10.6, .48, 1.5)); import square; square.INTER.clear(); q = fr(GR_, 10.6, .48, 1.5); square.sit("grocerbench", q[0, 3], q[1, 3], math.degrees(math.atan2(q[1, 0], q[0, 0]))); json.dump(dict(things=square.INTER), open(RT + "/world/interact/HS_TOWN.json", "w"), indent=1); put("ph:metal_trash_can", fr(CO, 8.05, .46, 40)); put("ph:cardboard_box_01", fr(GR_, 5.05, .40, 14)); put("ph:wooden_crate_02", fr(GR_, 4.35, .38, -5)); put("ph:wooden_crate_02", fr(GR_, 4.40, .36, 7) @ Tm(0, 0, .0)) if False else None
    m = M(); z_ = paperstack(m, RG(230), 17, 0); m.push(Tm(.012, -.008, z_ + .0034, rz=-13)); paperstack(m, RG(231), 8, 2); m.pop(); finish(m, "papers0", fr(GR_, 8.30, .30, 24))          # one on top of the other: beside it a weed grows out of the crack
    put("ph:folding_wooden_stool", fr(CO, 5.45, .42, -24)); bike(fr(GR_, 12.93, .40, 0.)); chalkboard(fr(GR_, 5.7, 2.62, 54))
    for i, (b, x, y, rz, mt, page, title, seed) in enumerate(((GR_, 9.75, 2.72, 177, "inavy", 0, 0, 3), (GR_, 10.34, 2.69, 184, "imaroon", 2, 2, 8), (CO, 7.52, 2.74, 179, "igreen", 3, 1, 12))): m = M(); newsrack(m, RG(seed), mt, page, title, "FREE" if i == 2 else "25¢"); finish(m, f"news{i}", fr(b, x, y, rz))
    from square import on; from mathutils import Matrix          # the same three boxes once more on the north pavement
    for i in range(3):
        for o in [o for o in bpy.data.objects if o.name.startswith(f"{AREA}_news{i}")]: c = o.copy(); c.name = o.name.replace("news", "newsN"); COL["c"].objects.link(c); c.matrix_world = Matrix((on(105.6 + (i * 2 % 3) * .575, "N", 6.35, 180 + (3, -4, 2)[i]) @ np.linalg.inv(np.array(fr(*((GR_, 9.75, 2.72, 177), (GR_, 10.34, 2.69, 184), (CO, 7.52, 2.74, 179))[i]))) @ np.array(o.matrix_world)).tolist())
    m = M(); letterbox(m, RG(21)); finish(m, "letterbox", fr(CO, 6.36, 2.66, 181))
    put("ph:hand_truck", fr(GR_, 3.45, .36, 0)); put("ph:cardboard_box_01", fr(GR_, 3.45, .62, 8) @ Tm(0, 0, .03))
def lot():
    """the car park beside the shoe repair shop: places.carpark, but its low walls are laid brick by brick"""
    import places; f = places.M.box; ends = []
    def box(s, x0, x1, y0, y1, z0, z1, mt, *a, **k):
        if mt == "red" and abs(y0 - .10) < 1e-6: ends.append((x0, x1, z1)); return f(s, x0 + .03, x1 - .03, .13, .35, z0, z1, "mortar", (.42, .38, .31), b=0)
        if mt == "stone" and abs(y0 - .06) < 1e-6: return
        return f(s, x0, x1, y0, y1, z0, z1, mt, *a, **k)
    places.M.box = box
    try: places.carpark()
    finally: places.M.box = f
    b = places.lot("carpark", *block.CARPARK["x"], block.CARPARK["side"], 24); m = M(); rg = RG(71); sets = dict(red=.55, soft=.22, dark=.13, worn=.10)
    for i, (x0, x1, zt) in enumerate(ends):
        so = soil((.52, .45, .42), zt + 2, damp=[((x0 + x1) / 2, 1.2)], seed=61 + i, base=zt - .62, k=1.2)
        for x, y, rz, L in ((x0, .10, 0, x1 - x0), (x1, .38, 180, x1 - x0), (x1, .10, 90, .28), (x0, .38, -90, .28)):
            m.push(Tm(x, y, 0, rz=rz)); q = Lay(81 + i); field(q, 0, L, zt - .95, zt, (), bond=6); q.draw(m, sets, None, so, fine=True, depth=.05); mortar(m, 0, L, zt - .95, zt, (), col=lambda P: so(P) * .9, seed=31 + i); m.pop()
        m.push(Tm(0, .10, 0)); coping(m, x0 - .04, x1 + .04, -.045, .325, zt, rg, col=(.52, .48, .40), l=.62, h=.075); m.pop()
    finish(m, "lotwall", bmat(b)); print("T lot", m.tris(), ends)
def main():
    global AREA
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; ALL = ["grocer", "dime", "cobbler", "walk", "lot"]; ids = [a for a in av if "=" not in a] or ALL; AREA = next((a[5:] for a in av if a.startswith("area=")), AREA); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; area(AREA); bpy.context.scene["dens"] = 640; build.DOORS.clear()
    for i in ids: house(i) if i in SP else globals()[i]()
    k = dict(a[:a.index("=")].split("=") + [a[a.index("=") + 1:]] for a in av if "=" in a); out = k.get("out", AREA)
    if (ids == ALL or AREA != "HS_TOWN") and out == AREA: json.dump(dict(doors=build.DOORS), open(RT + f"/world/doors/{AREA}.json", "w"), indent=1); json.dump(dict(lights=kit.LAMPS), open(RT + f"/world/lights/{AREA}.json", "w"))
    bpy.ops.wm.save_as_mainfile(filepath=RT + f"/world/blend/{out}.blend", compress=False); print(f"T saved {out} objects {len(bpy.data.objects)} {time.time() - T0:.0f}s", flush=True)
    if "look" in k:
        import cyc; C_ = json.load(open(os.path.dirname(os.path.abspath(__file__)) + "/cams.json")); ground(); link("GROCER", lambda n: True); link("TOWN", lambda n: n.startswith(("TOWN_bank", "TOWN_bookshop", "TOWN_toys", "TOWN_cinema", "TOWN_florist")));  cyc.shoot({n: C_[n] for n in k["look"].split(",")}, RT + "/checks/TOWN/hs_", int(k.get("s", 48)), int(k.get("w", 1600)), int(k.get("h", 900)))
def link(f, want):
    with bpy.data.libraries.load(RT + f"/world/blend/{f}.blend", link=True) as (a, b): b.objects = [n for n in a.objects if want(n)]
    [bpy.context.scene.collection.objects.link(o) for o in b.objects if o and o.type == "MESH" and not o.get("ue_hidden") and not "door" in o.name.lower()]; print("linked", f, len(b.objects))
def ground():
    """stand-in for WORLD's street, only in the test pictures"""
    c = COL["c"]; m = M(); X = np.arange(84, 156, 1.5); O = [(-9.2, 0), (-5.32, 0), (-5.3, -.15), (0, -.02), (5.3, -.15), (5.32, 0), (8.62, .02)]; V = []
    for x in X:
        for o, dz in O: p = block.edge(x, "N" if o > 0 else "S", abs(o)); V.append((p[0], p[1], G(*p) + (dz if abs(o) < 5.31 else 0)))
    V = np.array(V); F = gridf(len(O), len(X)); s = np.tile(np.arange(len(O) - 1), len(X) - 1); m.add(V, F[(s >= 2) & (s < 4)][:, ::-1], "tar", col=(.75, .73, .7)); m.add(V, F[(s < 2) | (s >= 4)][:, ::-1], "concrete", col=(.55, .53, .49)); finish(m, "ground")
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/house.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/stone.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/civic.py", encoding="utf-8").read())
exec(open(os.path.dirname(os.path.abspath(__file__)) + "/row.py", encoding="utf-8").read())
main()
