# One front for any house of the row, at the level of the grocer's: read by street.py after store.py's kit. What makes a house itself stands in SP.
#   house("lawyer")  ->  brick by brick wall, arches or lintels, sashes no two alike, tin cornice, wooden shopfront with flakes, doors, window display, back and roof
mats.paint("pivory", (.42, .345, .230), old=(.16, .20, .16), keep=.11, chalk=.07, gloss=.60, foot_h=.12, scan=True); mats.paint("iivory", (.40, .335, .235), old=(.13, .18, .15), under="metal", keep=.07, chalk=.12); mats.paint("pblack", (.020, .021, .022), old=(.26, .10, .07), keep=.09, chalk=.13, gloss=.58, scan=True); mats.paint("pnavy", (.022, .036, .068), old=(.33, .30, .22), keep=.10, chalk=.16, gloss=.60, scan=True); mats.paint("pox", (.115, .020, .018), old=(.30, .27, .19), keep=.09, chalk=.17, gloss=.60, scan=True)
mats.paint("psage", (.130, .175, .120), old=(.42, .38, .28), keep=.11, chalk=.18, gloss=.62, scan=True); mats.paint("pteal", (.020, .072, .080), old=(.38, .35, .26), keep=.09, chalk=.17, gloss=.60, scan=True); mats.paint("isage", (.150, .185, .135), old=(.40, .36, .27), under="metal", keep=.07, chalk=.24); mats.paint("iox", (.120, .024, .020), old=(.36, .31, .22), under="metal", keep=.06, chalk=.22)
for k_, t_, o_ in (("coatc", (.425, .355, .245), (.15, .18, .145)), ("coatk", (.0255, .0265, .0275), (.24, .10, .07)), ("coatn", (.0270, .0405, .0720), (.30, .275, .205)), ("coato", (.115, .018, .016), (.32, .28, .20))): flakes.coat(k_, t_, o_)
kit.PEEL = flakes.PEEL
BRK = dict(red2=(dict(red=.66, dark=.20, worn=.05, clinker=.09), (.500, .395, .370)), red=(dict(red=.74, soft=.08, dark=.10, worn=.08), (.545, .435, .400)), orange=(dict(soft=.52, red=.36, worn=.12), (.600, .490, .410)), brown=(dict(dark=.55, red=.30, worn=.10, clinker=.05), (.50, .45, .43)), buff=(dict(buff=.9, soft=.1), (.72, .66, .56)), buff2=(dict(buff=1.), (.66, .62, .55)))
# paint = joinery of the shop, coat = its flakes, win = sashes above, tin = cornice, sides = which free side wall gets bricks of its own
SP = dict(
    lawyer=dict(paint="pivory", coat="coatc", bare=(.30, .22, .20, .38), win="pbrown", tin="iivory", flat="pox", riser=.55, seed=142, pipe=(.24, .05, 10.6), wires=True, fills=[{0: "prism", 1: "prism", 2: "prism", 4: "prism", 5: "ply"}, {}, {}, {0: "prism", 2: "prism", 3: "prism", 4: "painted", 5: "prism"}], cards=(("notice", 4, 1.10, 1.45, .21, -1.5), ("card", 6, 9.55, 1.02, .22, 1.), ("notice", 8, 9.62, 1.52, .20, 2.))),
    camera=dict(paint="pblack", coat="coatk", bare=(.26, .20), win="pwhite", tin="iblack", riser=.55, seed=146, pipe=(.24, .05, 7.2), fills=[{1: "painted", 3: "vent"}, {}], cards=(("notice", 1, .95, 1.50, .21, 1.), ("card", 3, 6.7, 1.0, .22, -1.))),
    bookshop=dict(paint="pgreend", coat="coatg", bare=(.34, .24, .22, .30), win="pcream", tin="igreen", riser=.55, seed=137, pipe=(8.86, .05, 7.3), wires=True, floor="cement", fills=[{1: "painted", 4: "prism"}, {}, {}, {0: "prism", 3: "ply"}], cards=()),
    toys=dict(paint="pox", coat="coato", bare=(.28, .22, .22, .36), win="pcream", tin="iivory", flat="pteal", riser=.55, seed=133, pipe=None, wires=True, fire="L", ads=dict(L=(("flour", 9.6, 4.9, 6.2),)), sidewin=dict(L=((1, 13.6), (2, 13.6), (3, 13.6), (1, 16.4), (2, 16.4))) if False else dict(L=((1, 13.6), (2, 13.6), (1, 16.2), (2, 16.2))), fills=[{0: "prism", 3: "painted"}, {}, {}, {1: "prism", 2: "prism", 4: "vent"}], cards=(("notice", 2, .95, 1.45, .20, -1.5), ("card", 5, 8.5, 1.0, .20, 1.))),
    workwear=dict(paint="pnavy", coat="coatn", bare=(.36, .26, .26, .32), win="pcream", tin="iox", riser=.55, seed=116, pipe=None, wires=True, ads=dict(L=(("tonic", 1.9, 3.5, 7.4), ("overalls", 11.0, 5.1, 4.9))), sidewin=dict(L=((1, 16.6), (2, 16.6))), fills=[{0: "ply", 2: "painted"}, {}, {}, {1: "prism", 3: "ply"}], cards=(("notice", 2, 1.05, 1.5, .22, 1.), ("card", 10, 8.9, 1.05, .22, 2.))),
)
def openings(b):
    """same places and sizes as build.upper gives, so that signs and flower boxes of others still fit"""
    W, st = b.W, b.k["style"]; F = np.cumsum((0,) + tuple(b.floors)); out = []
    for i in range(1, len(b.floors)):
        f = b.floors[i]; top = i == len(b.floors) - 1; n = max(2, int(round(W / 2.45))) if W > 6.5 else 2; ww = 1.02 if W / n > 2.1 else .92; z0 = build.snap(F[i] + (.70 if f > 3.4 else .63)); wh = build.snap(min(2.03, f - 1.42)); rise, li = 0., (1, 1)
        if st == "ital": rise, li = .17, (2, 2)
        elif st == "roman": rise = ww / 2 - .001 if top else 0.; wh = build.snap(wh - (.35 if top else 0))
        elif st == "corbel": rise, li = (.10 if top else 0.), (2, 1)
        m0 = W / n * .52 if n > 2 else W * .27
        for j, x in enumerate(np.linspace(m0, W - m0, n)): out.append(dict(x0=x - ww / 2, x1=x + ww / 2, z0=z0, z1=z0 + wh, rise=rise, fl=i, j=j, li=li, **({} if rise else dict(ring=.265, skew=.17))))
    return out
def stonelintel(m, q, rg, col, crack=False, mt="limestone"):
    a, e = q["x0"] - .165, q["x1"] + .165
    for a_, e_, r_ in ([(a, a + .8, -.45), (a + .805, e, .6)] if crack else [(a, e, rg.normal(0, .12))]): m.push(Tm((a_ + e_) / 2, 0, q["z1"] + .1325, ry=r_)); m.box(-(e_ - a_) / 2, (e_ - a_) / 2, -.024 + rg.normal(0, .002), .10, -.1285, .1285, mt, np.array(col) * rg.uniform(.84, 1.08), b=.009); m.pop()
def lunette(m, q, mt, rg, seed, y=.105):
    """half round light above a window: frame of bent wood, three bars, a small hub"""
    c, w, z = (q["x0"] + q["x1"]) / 2, (q["x1"] - q["x0"]) / 2, q["z1"]; ro, ri = w - .003, w - .058; A = np.linspace(0, np.pi, 19); P = lambda r, a: (c + r * math.cos(a), z + r * math.sin(a) * (q["rise"] / w))
    for a, e in zip(A, A[1:]): m.prism([P(ri, a), P(ro, a), P(ro, e), P(ri, e)], y, y + .06, mt, (.20 + .3 * math.sin((a + e) / 2) ** 6, .3, .3 + .1 * (a > 1.5)))
    bd(m, q["x0"] + .003, q["x1"] - .003, y - .006, y + .07, z - .012, z + .040, mt, rg, .45, .4, b=.006)
    for a in (np.pi / 4, np.pi / 2, 3 * np.pi / 4): t = np.array([-math.sin(a), math.cos(a)]) * .010; p0, p1 = np.array(P(.15, a)), np.array(P(ri + .004, a)); m.prism([tuple(p0 - t), tuple(p1 - t), tuple(p1 + t), tuple(p0 + t)][::-1] if False else [tuple(p0 - t), tuple(p1 - t), tuple(p1 + t), tuple(p0 + t)], y + .012, y + .045, mt, (.2, .25, rg.random()))
    for a, e in zip(A[::3], A[3::3]): m.prism([P(.145, a), P(.170, a), P(.170, e), P(.145, e)], y + .012, y + .045, mt, (.2, .3, .5))
    R_ = [P(ri + .004, a) for a in np.linspace(0, np.pi, 25)]; V = np.array([(x, y + .028 + .0012 * math.sin(x * 9 + seed), z_) for x, z_ in R_]); uv = np.c_[(V[:, 0] - c + w) / (2 * w), (V[:, 2] - z) / w]; m.add(np.r_[V, [[c, y + .028, z]]], [(i, i + 1, 25) for i in range(24)][::1], "glassd", uv=np.r_[uv, [[.5, 0]]], sm=True)
def inroom(m, bm, q, rg, k, seed):
    """what hangs behind a window: nobody has the same curtains"""
    x0, x1, z0, z1 = q["x0"], q["x1"], q["z0"], q["z1"] + (.4 * q["rise"] if q["rise"] > .3 else 0); xm = (x0 + x1) / 2; r = RG(seed); pal = [(.33, .30, .245), (.30, .31, .27), (.36, .27, .20), (.24, .28, .30), (.40, .37, .30)]; c = pal[int(r.integers(5))]
    if k == "blind": rollblind(m, x0 + .06, x1 - .06, z1 - .06, z0 + (z1 - z0) * r.uniform(.35, .75), .27, r, (.40, .35, .245) if r.random() < .6 else (.36, .34, .27))
    elif k == "lath": lath_blind(m, x0 + .06, x1 - .06, z1 - .06, z0 + (z1 - z0) * r.uniform(.25, .6), .28, r, (.42, .40, .33), r.uniform(.2, .9), broken=int(r.integers(0, 6)))
    elif k == "pair": drape(m, x0 + .02, xm - .10, z1 - .04, z0 + .01, .30, r, c, 5, -r.uniform(.3, .8)); drape(m, xm + .10, x1 - .02, z1 - .04, z0 + .01, .30, r, c, 5, r.uniform(.3, .8))
    elif k == "shut": drape(m, x0 + .02, xm + .02, z1 - .04, z0 + .01, .30, r, c, 6, 0.); drape(m, xm - .01, x1 - .02, z1 - .04, z0 + .01, .31, r, c, 6, 0.)
    elif k == "half": zc = z0 + (z1 - z0) * .5; m.tube([(x0 + .05, .27, zc), (x1 - .05, .27, zc)], .005, "brass", (.3, .22, .1), n=6); drape(m, x0 + .05, x1 - .05, zc, z0 + .05, .27, r, (.46, .43, .35), 9, 0., .016)
    elif k == "one": drape(m, x0 + .02, xm - .05, z1 - .04, z0 + .01, .30, r, c, 5, -.6)
    elif k == "things": m.box(x0 + .1, x0 + .42, .26, .46, z0 + .04, z0 + .30, "matte", (.38, .28, .17), b=.004); m.box(x0 + .16, x0 + .50, .25, .48, z0 + .301, z0 + .47, "matte", (.42, .33, .21), b=.004); m.lathe([(.06, z0 + .04), (.10, z0 + .12), (.09, z0 + .22), (.04, z0 + .28), (.05, z0 + .31)], "gloss", (.12, .20, .22), n=20, at=(x1 - .25, .32, 0))
def tincornice(m, W, z, mt, rg, k=1., n=None, ret=(True, True), dent=True, seed=0):
    """pressed tin on boards: profile, scrolls, dentils, bent and mended"""
    pr = [(p * k, q * k) for p, q in ((0, 0), (.03, 0), (.035, .05), (.02, .07), (.02, .30), (.05, .33), (.06, .36), (.12, .37), (.22, .43), (.27, .50), (.30, .51), (.30, .56), (.33, .58), (.35, .62), (.35, .635), (0, .70))]; V0 = len(m.V); a, e = ([(0., .34, z)] if ret[0] else []) + [(0., .02, z)] * (not ret[0]) + [(0., -.02, z)], [(W, -.02, z)] + ([(W, .34, z)] if ret[1] else [(W, .02, z)]); strip(m, pr, a + e, mt, rg, .30, .45, step=.22)
    x1 = rg.uniform(.3, .7) * W
    for i in range(V0, len(m.V)): V = m.V[i]; V[:, 2] += .016 * (fb(V, 1.8, seed) - .5) - .03 * np.exp(-((V[:, 0] - x1) / .35) ** 2) * (V[:, 1] < -.2); V[:, 1] += .020 * (fb(V, 2.4, seed + 1) - .5) * (V[:, 1] < -.1)
    n = n or max(4, int(round(W / 1.05))); xs = np.linspace(.22, W - .22, n); gone = int(rg.integers(n))
    for i, x in enumerate(xs):
        if i != gone or i in (0, n - 1): slab(m, [(p * .20 * k, z + (.40 + q * .34) * k) for p, q in SCROLL], x - .055, x + .055, mt, (.35, .5, rg.random()), y=-.03)
    for a, e in zip(xs, xs[1:]):
        m.box(a + .13, e - .13, -.034, 0, z + .12 * k, z + .26 * k, mt, (.28, .4, rg.random()), b=.010)
        if dent: q = max(2, int((e - a - .16) / .105)); [m.box(a + .08 + (e - a - .16) * (j + .5) / q - .026, a + .08 + (e - a - .16) * (j + .5) / q + .026, -.115 * k, -.02, z + .335 * k, z + .372 * k, mt, (.3, .55, rg.random()), b=.003) for j in range(q) if rg.random() > .04]
def flatleaf(m, w, h, mt, rg, no=None):
    """door to the flats: four sunk panels, a light with a net curtain, letter flap, knob worn bright"""
    s, y0, y1 = .112, 0, .045; bd(m, 0, s, y0, y1, 0, h, mt, rg, .24, .3); bd(m, w - s, w, y0, y1, 0, h, mt, rg, .5, .45); c = w / 2; zs = (0, .235, .80, .98, 1.86, h - .115, h)
    for a, e, wr in ((0, .235, .6), (.80, .98, .45), (h - .115, h, .16)): bd(m, s, w - s, y0 + .001, y1 - .001, a, e, mt, rg, wr, .45)
    bd(m, c - .045, c + .045, y0 + .001, y1 - .001, .235, .80, mt, rg, .3, .4)
    for a, e in ((s, c - .045), (c + .045, w - s)): bd(m, a, e, y0 + .016, y1 - .016, .235, .80, mt, rg, .3, .45); bd(m, a + .035, e - .035, y0 + .008, y1 - .008, .27, .765, mt, rg, .26, .35, b=.010)
    pane(m, s, w - s, .98, h - .115, .024, "glassh", old=.6, n=(4, 6), seed=int(rg.integers(999)), flip=False); putty(m, s, w - s, .98, h - .115, .024, mt, rg, .012); drape(m, s + .01, w - s - .01, h - .13, 1.0, .062, rg, (.52, .49, .42), 9, 0., .012)
    br = np.array((.40, .29, .13)); m.box(c - .125, c + .125, -.004, 0, .855, .905, "brass", br * .8, b=.001); m.box(c - .10, c + .10, -.007, -.003, .863, .897, "brass", br * .55, b=.001); hx = w - s / 2; m.box(hx - .024, hx + .024, -.003, 0, .93, 1.12, "brass", br, b=.001); m.push(Tm(hx, -.003, 1.055, rx=90)); m.lathe([(.013, 0), (.011, .018), (.016, .026), (.027, .036), (.030, .048), (.026, .058), (.012, .064), (.0004, .065)], "brass", br * 1.3, n=24); m.pop(); m.push(Tm(hx, -.003, .97, rx=90)); m.lathe([(.007, 0), (.006, .002), (.001, .0021)], "matte", (.02, .02, .02), n=12); m.pop()
def sideboards(m, l, S, rg):
    """closed return of an entrance: panelled boards"""
    mt, zr, zc = S["mt"], S["riser"], S["top"]; bd(m, 0, l, -.012, .06, -.35, .115, mt, rg, .5, .7, b=.005); bd(m, 0, l, .004, .05, .115, zc, mt, rg, .16, .3)
    if l < .3: return
    for a, e in ((0, .085), (l - .085, l)): bd(m, a, e, -.012, .02, .115, zc, mt, rg, .22, .35)
    for a, e in ((.115, .20), (zr - .02, zr + .07), (1.62, 1.71), (zc - .12, zc)): bd(m, .085, l - .085, -.010, .02, a, e, mt, rg, .3, .4)
    for a, e in ((.20, zr - .02), (zr + .07, 1.62), (1.71, zc - .12)): bd(m, .125, l - .125, -.004, .02, a + .04, e - .04, mt, rg, .16, .35, b=.010)
def recess(P):
    """plan of the entrance as porch() and soffit() read it: everything between the slanting windows counts as the door"""
    i = [k for k, q in enumerate(P) if q[0] in ("door", "flat", "post")]; a, e = P[i[0]], P[i[-1]]; q = [P[i[0] - 1], ("door", a[1], a[2], e[3], e[4]), P[i[-1] + 1]]; return q, a[1], e[3], a[2]
def frontdoor(m, b, q, S, sp, rg, k, bm, bell=None):
    """frame, transom light and leaf of one door of the shopfront. the first is the shop's, a flat door leads upstairs"""
    kd, d0, vd, d1, _ = q; mt, top = S["mt"], S["top"]; h = 2.16
    for i_, (a, e) in enumerate(((d0, d0 + .04), (d1 - .04, d1))):
        bd(m, a, e, vd - .0186, vd + .10, 0, top, mt, rg, .3, .35, b=.002)
        if kd == "door" and sp.get("coat"): flakes.peel(m, (e, vd - .02, .034), (0, 0, 1), (-1, 0, 0), h - .02, .04, lambda u, v: .14 + .46 * np.exp(-u / .13) + (.40 if i_ else .14) * np.exp(-((u - 1.06) / .22) ** 2), sp["seed"] * 7 + i_, sp["coat"], lift=.8)
    bd(m, d0 + .04, d1 - .04, vd - .03, vd + .09, h + .025, h + .115, mt, rg, .25, .5, b=.006); bd(m, d0 + .04, d1 - .04, vd - .01, vd + .06, top - .05, top, mt, rg); pane(m, d0 + .04, d1 - .04, h + .115, top - .05, vd + .02, "glassd", old=1., seed=sp["seed"] + k); m.box(d0, d1, vd - .06, vd + .12, -.02, .030, "pbrown", (.95, .5, .2), b=.008)
    dm = M(); (doorleaf(dm, d1 - d0 - .084, h, mt, RG(sp["seed"]), coat=sp.get("coat")) if kd == "door" else flatleaf(dm, d1 - d0 - .084, h, sp.get("flat", mt), RG(sp["seed"] + 1))); D_ = Tm(d0 + .042, vd, .022); open_ = kd == "door" and b.id in block.SHOPS4; build.door_obj(b, bm @ m.T @ D_, dm, (bm @ m.T @ D_ @ Tm(0, .044, 0), d1 - d0 - .084, h)) if open_ else m.merge(dm, D_)
    if bell: x, y = bell; m.box(x - .035, x + .035, y - .008, y + .006, 1.28, 1.50, "brass", (.34, .25, .12), b=.003); [m.push(Tm(x, y - .008, z, rx=90)) or m.lathe([(.011, 0), (.010, .004), (.006, .006), (.0004, .006)], "satin", (.62, .58, .50), n=14) or m.pop() for z in (1.32, 1.37, 1.42)]; m.box(x - .024, x + .024, y - .0092, y - .007, 1.445, 1.485, "paper", (.60, .55, .42), b=0)
def signboard(m, b, S, z0, z1, rg, y=-.092):
    """boards the painter wrote on, their frame, consoles at the ends, a tin hood over it"""
    mt, W = S["mt"], b.W; bd(m, .46, W - .46, -.03, .10, S["top"] - .015, z0 + .035, mt, rg, .15, .5, b=.006); strip(m, [(0, 0), (.028, 0), (.034, .012), (.022, .03), (0, .036)], [(.46, -.03, z0), (W - .46, -.03, z0)], mt, rg, .2, .5); n = max(2, round((z1 - z0) / .17)); h = (z1 - z0 - .06) / n; m.box(.46, W - .46, -.07, .08, z0 + .02, z1 + .02, "lead", (.03, .03, .025), b=0)
    for i in range(n):
        a, z = .46, z0 + .04 + i * h
        for e in ([W * .38, W * .74, W - .46] if i % 2 else [W * .27, W * .60, W - .46]): bd(m, a + .0012, e - .0012, y + rg.normal(0, .0018), 0, z + .0012, z + h - .0012, mt, rg, .20, .25, b=.003); a = e
    for a, e in ((.36, .50), (W - .50, W - .36)): bd(m, a, e, -.13, 0, z0 - .10, z1 + .04, mt, rg, .25, .3, b=.008); slab(m, [(p * .16, z1 + .04 + q * .40) for p, q in SCROLL], a + .025, e - .025, mt, (.3, .5, rg.random()), y=-.11)
    z = z1 + .01; cp = [(0, 0), (.05, 0), (.06, .02), (.10, .035), (.15, .075), (.17, .085), (.17, .115), (.185, .125), (.20, .15), (.20, .162), (0, .20)]; V0 = len(m.V); strip(m, cp, [(.30, .02, z), (.30, -.09, z), (W - .30, -.09, z), (W - .30, .02, z)], S["tin"], rg, .20, .5, step=.18); x1 = rg.uniform(.25, .75) * W
    for i in range(V0, len(m.V)): V = m.V[i]; V[:, 2] += .012 * (fb(V, 3., 4) - .5) - .020 * np.exp(-((V[:, 0] - x1) / .3) ** 2) * (V[:, 1] < -.2); V[:, 1] += .018 * (fb(V, 2.2, 5) - .5) * (V[:, 1] < -.12)
    [m.box(x - .017, x + .017, -.155, -.09, z + .005, z + .03, S["tin"], (.4, .6, rg.random()), b=.004) for x in np.arange(.62, W - .6, .088) if rg.random() > .05]
def house(id):
    b = B[id]; sp = SP[id]; kit.DK[id] = sp.get("dens", (.95, .95, .72, .30)); m = M(); bm = bmat(b); rg = RG(sp["seed"] * 11); W, st = b.W, b.k["style"]; S = dict(mt=sp["paint"], tin=sp["tin"], riser=sp["riser"], head=2.62, top=round(min(3.35, b.floors[0] - .80), 2), coat=sp.get("coat")); P = block.front_plan(b); up = b.k.get("up"); xa, xb = P[0][3], P[-1][1]
    zf0, zf1 = S["top"] + .05, b.floors[0] - .20; FZ = b.floors[0]; zc = b.top - .30; T = b.top + .66; STN = np.array((.55, .525, .485)) * rg.uniform(.88, 1.06); hw = kit.HW; hw[id] = (W, False)
    sets, tint = BRK[b.k["brick"]]; ops = openings(b); lay = Lay(sp["seed"]); field(lay, 0, W, FZ, T - .03, ops, bond=6 if W > 9 else 7, ring=2 * (.1016 + J) + .006, headfirst=2); mend = [(rg.uniform(.5, W - .5), rg.uniform(FZ + .4, T - 1), rg.uniform(.5, 1.3), rg.uniform(.25, .7)) for _ in range(3)]
    for i, q in enumerate(lay.L):
        if any(((q[0] - x) / a) ** 2 + ((q[1] - z) / h) ** 2 + .6 * (rg.random() - .5) < 1 for x, z, a, h in mend): lay.L[i] = q[:7] + ("dark" if rg.random() < .5 and "buff" not in sets else list(sets)[0], np.array((.80, .70, .66)) * rg.uniform(.9, 1.1))
    [archring(lay, q, 2, y=-.004, tone=.94) for q in ops if q["rise"]]
    sills = [(q["x0"] - .10, q["x1"] + .10, q["z0"] - .10) for q in ops]; so = soil(tint, T, sills, [(q["x0"] + rg.uniform(0, .9), q["z0"] - .10, rg.uniform(.3, .8)) for q in ops if rg.random() < .28] + ([(W / 2 + s * 1.25, z - .3, 1.) for s in (-1, 1) for z in np.cumsum(b.floors)[:-1] + .35] if b.k.get("fire") == "front" else []), [(.2, .22), (W - .15, .2)], seed=sp["seed"] % 97, k=1.02, base=-.05); tone = lambda Q: (.80 + .42 * vn(Q, 1.1, sp["seed"]))[:, None] * np.ones(3); mc = lambda Q: so(Q) * np.array([.86, .92, .90])
    lay.draw(m, sets, tone, so, fine=False, depth=.115); mortar(m, 0, W, FZ - .03, T, ops, col=mc, seed=sp["seed"], g=.026)
    # brick piers beside the shop window; a wide one holds the door to the flats
    dw = None; pr = [(0, xa), (xb, W)]
    if up in ("L", "R"): x0 = .47 if up == "L" else W - 1.43; dw = dict(x0=x0, x1=x0 + .96, z0=-.6, z1=2.72, rise=0, ring=.265, skew=.10)
    pi = Lay(sp["seed"] + 2); [field(pi, a, e, -.30, FZ, [dw] if dw and a < dw["x0"] < e else (), bond=6, y=-.012) for a, e in pr]; pi.draw(m, sets, tone, so, depth=.09); [mortar(m, a, e, -.3, FZ, [dw] if dw and a < dw["x0"] < e else (), y=-.005, col=mc, seed=sp["seed"] + 3) for a, e in pr]
    for a, e in pr:
        if dw and a < dw["x0"] < e: [m.box(p + .02, q - .02, -.002, .3, -.3, FZ, "mortar", (.5, .45, .4), b=0) for p, q in ((a, dw["x0"]), (dw["x1"], e))]; m.box(dw["x0"] - .02, dw["x1"] + .02, .02, .3, 2.98, FZ, "mortar", (.5, .45, .4), b=0)
        else: m.box(a + .02, e - .02, -.002, .3, -.3, FZ, "mortar", (.5, .45, .4), b=0)
    m.box(.03, W - .03, .10, .30, FZ - .5, FZ + .06, "lead", (.03, .03, .03), b=0); m.box(.02, W - .02, .30, .34, FZ, T - .02, "mortar", (.4, .36, .3), b=0) if False else None
    # stone: belts at sill height or single sills, lintels, the coping
    for f_ in sorted({q["fl"] for q in ops}):
        Q = [q for q in ops if q["fl"] == f_]
        if st in ("roman", "corbel"): coping(m, -.004, W + .004, -.050, .12, Q[0]["z0"] - .105, rg, h=.105, col=STN, l=1.25)
        else: [wsill(m, q, rg, col=tuple(STN * 1.04)) for q in Q]
        if Q[0]["rise"] > .3: [m.box(q["x0"] + s * 0 - .13 if s < 0 else q["x1"] - .13 + .0, q["x0"] if s < 0 else q["x1"] + .13, -.030, .05, q["z1"] - .13, q["z1"] - .004, "limestone", STN * rg.uniform(.85, 1.05), b=.008) if s < 0 else m.box(q["x1"], q["x1"] + .13, -.030, .05, q["z1"] - .13, q["z1"] - .004, "limestone", STN * rg.uniform(.85, 1.05), b=.008) for q in Q for s in (-1, 1)]
    kinds = ["blind", "pair", "none", "lath", "shut", "half", "one", "things", "blind", "pair"]; order = rg.permutation(10); op_ = int(rg.integers(len(ops))); cr = int(rg.integers(len(ops)))
    for i, q in enumerate(ops):
        jambs(m, q, col=tuple(np.array(tint) * .9)); q["rise"] or stonelintel(m, q, rg, STN, i == cr); half = q["rise"] > .3; q2 = dict(q, rise=0.) if half else q; k = kinds[order[i % 10]]; sash(m, bm, q2, sp["win"], rg, q["li"], int(rg.integers(10)), .22 if i == op_ else 0., seed=sp["seed"] + i, flip=1 if rg.random() < .5 else -1); half and lunette(m, q, sp["win"], rg, i); inroom(m, bm, q, rg, k, sp["seed"] * 3 + i)
    if st in ("roman", "ital"): tincornice(m, W, zc, sp["tin"], rg, 1., ret=(b.nb[0] < zc, b.nb[1] < zc), dent=st == "roman", seed=sp["seed"])
    else:
        co = Lay(sp["seed"] + 5); [crs(co, 0, W, zc + (i + .5) * CR, o, l=l_, gap=g) for i, (o, l_, g) in enumerate(((.012, BL, 0), (.034, BL, 0), (.034, .0956, 1), (.058, BL, 0), (.058, BL, 0), (.075, .0956, 1), (.09, BL, 0)))]; co.draw(m, sets, tone, so, depth=.17)
    coping(m, -.03 * (b.nb[0] < T), W + .03 * (b.nb[1] < T), -.055, .30, T, rg, col=STN * .95, miss=(int(rg.integers(2, 6)),))
    # ----- the shopfront
    n = 0; q3, d0, d1, vd = recess(P); kit.RECESS[id] = (min(q3[0][1], q3[1][1]) - .16, max(q3[2][3], q3[1][3]) + .16)
    for kd, u0, v0, u1, v1 in P:
        if kd in ("pier", "door", "flat"): continue
        X, l = seg((u0, v0), (u1, v1)); m.push(X)
        if kd == "glass": S["bare"] = sp["bare"][n]; bay(m, l, S, rg, *((4, 8) if l > 4.5 else (3, 6) if l > 2.7 else (2, 4) if l > 1.7 else (1, 2)), tfill=sp["fills"][n]); n += 1
        elif kd == "side": sideboards(m, l, S, rg)
        else: bd(m, 0, l, -.045, .08, 0, S["top"], S["mt"], rg, .2, .3, b=.005); bd(m, -.015, l + .015, -.062, .04, 0, .22, S["mt"], rg, .5, .6, b=.006); bd(m, .07, l - .07, -.052, .02, .32, 1.15, S["mt"], rg, .2, .4, b=.009); bd(m, .07, l - .07, -.052, .02, 1.24, 2.12, S["mt"], rg, .16, .3, b=.009); bd(m, -.012, l + .012, -.060, .04, 2.18, 2.29, S["mt"], rg, .2, .4, b=.006)
        m.pop()
    woodcorner(m, P, S, RG(sp["seed"] + 9)); j = 0
    for q in P:
        if q[0] in ("door", "flat"): frontdoor(m, b, q, S, sp, rg, j, bm, next(((p[1] + p[3]) / 2, p[2] - .052) for p in P if p[0] == "post") if q[0] == "flat" else None); j += 1
    pm = M(); porch(pm, q3, d0, d1, vd, sp.get("floor", "cement"), (.60, .57, .50), sp["seed"]); finish(pm, id + "_porch", bm, ue_col=1);          # an object of its own: as part of the big mesh such a floor did not carry (GAME, 25 Dec)
    xf = [q for q in P if q[0] == "door"][0]; m.push(Tm((xf[1] + xf[3]) / 2, vd - .55, .019, rz=rg.normal(0, 2))); ribmat(m, .84, .52, RG(sp["seed"] + 4)); m.pop()
    V0 = len(m.V); x0, x1 = q3[0][1] - .06, q3[2][3] + .06; [bd(m, x0 + i * .083, x0 + (i + 1) * .083 - .003, .02, vd + .05, S["top"] + .002 + rg.normal(0, .0012), S["top"] + .025, "pcream", rg, .22, .35, b=.003, grain=1) for i in range(int((x1 - x0) / .083))]          # ceiling of the entrance: beaded boards
    for V in m.V[V0:]: V[:, 1] = np.minimum(V[:, 1], np.interp(V[:, 0], [q3[0][1], d0, d1, q3[2][3]], [.15, vd + .05, vd + .05, .15]))
    n_ = max(4, round((xb - xa) / 1.2)); w_ = (xb - xa) / n_; [m.box(xa + i * w_ + .0015, xa + (i + 1) * w_ - .0015, -.004 + rg.normal(0, .001), .11, -.25, .012 + rg.normal(0, .0008), "granite", np.array((1, 1, .98)) * .5 * rg.uniform(.86, 1.08), b=.009) for i in range(n_)]
    signboard(m, b, S, zf0, zf1, rg)
    if dw:                          # the door to the flats, in the brick
        x0, x1 = dw["x0"], dw["x1"]; stonelintel(m, dw, rg, STN); [m.box(*q, -.02, .34, -.3, 2.72, "mortar", tuple(np.array(tint) * .7), b=0) for q in ((x0 - .012, x0 - .001), (x1 + .001, x1 + .012))]; m.box(x0 - .02, x1 + .02, -.05, .30, -.28, .012, "granite", (.55, .55, .53), b=.01); frontdoor(m, b, ("flat", x0 + .0, .16, x1, .16), dict(S, top=2.72), sp, rg, 5, bm, (x0 - .14, -.013))
    S2 = build.style(b); S2.update(riser=S["riser"], top=S["top"] - .04, head=S["head"]); (build.closedset if id in block.SHOPS4 else lambda *a: inside.shop(m, a[0], a[1], S2, P))(b, bm, P, S2); [clutter_card(m, k_, i_, x, z_, w, .137, r, rg=rg) for k_, i_, x, z_, w, r in sp["cards"]]
    # ----- what collects on a wall
    if b.k.get("fire") == "front": F = np.cumsum(b.floors); facade_fire(m, W / 2 - 1.3, [z + .35 for z in F[:-1]], rg)
    if sp.get("fire"): X_ = build.SIDE[sp["fire"]](b); m.push(X_); facade_fire(m, b.D * .45, [z + .35 for z in np.cumsum(b.floors)[:-1]], rg); m.pop()          # iron stairs in the alley
    if sp.get("pipe"): x, a, e = sp["pipe"]; pipe(m, x, a, e, rg, "icream", y=-.075, breaks=tuple(np.arange(a + 2.1, e, 2.35)))
    lines(m, [(.5, -.035, FZ + .20), (W * .55, -.035, FZ + .17), (W - .35, -.035, FZ + .21)], .008, rg, sag=.03); sp.get("wires") and lines(m, [(W - .6, -.03, FZ + .19), (W - .6, -.025, FZ + 2.6), (W - .58, -.025, zc - .1)], .006, rg, (.10, .095, .085)); star_z = FZ + .02 + b.floors[1] - .25; [star(m, x, star_z, rg) for x in np.linspace(W * .14, W * .86, 4)] if len(b.floors) > 2 else None
    for s, side in enumerate("LR"):          # free side walls: bricks as on the front as far down as the neighbour's roof
        if b.nb[s] < T - .3 and side in sp.get("sides", "LR"): sidewall(m, b, side, (b.nb[s] - .2 if b.nb[s] else -.9), T, sets, tint, sp, rg)
    nbk = b.k.get("own", ""); b.k["own"] = "".join(c for s, c in enumerate("LR") if b.nb[s] < T - .3 and c in sp.get("sides", "LR")) or nbk; build.rear(m, b, bm, R(b), T); roof(m, b, b.D, R(b, 4), b.top, T - b.top - .06); b.k["own"] = nbk
    x1, x2, a1, a2 = W * rg.uniform(.2, .4), W * rg.uniform(.6, .85), rg.uniform(.010, .024), rg.uniform(.006, .016)
    def f(Q): Q = Q.copy(); s_ = np.clip((Q[:, 2] - 2.75) / .7, 0, 1); Q[:, 2] += -a1 * s_ * np.exp(-((Q[:, 0] - x1) / 2.) ** 2) - a2 * s_ * np.exp(-((Q[:, 0] - x2) / 1.3) ** 2) + .010 * (vn(Q * [1, .2, .2], .55, sp["seed"]) - .5) * s_; Q[:, 1] += np.clip((Q[:, 2] - 4.2) / 2, 0, 1) * .024 * (vn(Q * [1, 0, 1], .42, sp["seed"] + 1) - .5) * (np.abs(Q[:, 1]) < .6); return Q
    if sp.get("awn"): shopawning(id, b, bm, S, sp, rg)
    finish2(m, id, bm, f); print("T", id, m.tris(), f"{time.time() - T0:.0f}s", flush=True)
def shopfloor(m, d, col): m.quad((d.u0, .16, d.z + .002), (d.u1, .16, d.z + .002), (d.u1, 1.28, d.z + .002), (d.u0, 1.28, d.z + .002), "paper", col)
def standcard(m, i, x, y, z, w, rg):
    """price card on a wire foot"""
    m.lathe([(.0005, z + .0045), (.017, z + .0040), (.0195, z + .0022), (.0195, z)], "chrome", (.55, .53, .48), n=20, at=(x, y + .006, 0)); m.tube([(x, y + .006, z + .003), (x, y + .006, z + .074)], .0014, "chrome", (.55, .53, .48), n=8); m.box(x - .009, x + .009, y - .0045, y + .0085, z + .056, z + .064, "chrome", (.55, .53, .48), b=.001); card(m, "price", i, x, y, z + .058, w, lean=rg.uniform(9, 15), rz=rg.uniform(-3, 3))
LOLLY = display._ball(30, 15)
def lollies(m, x, y, z, rg, n=9, pal=((.50, .03, .035), (.55, .36, .04), (.05, .22, .09), (.05, .11, .34), (.52, .15, .24))):
    """boiled sweets on sticks, twisted in two colours, standing in a glass of sugar"""
    m.lathe([(.034, z), (.036, z + .004), (.042, z + .115), (.0435, z + .116)], "glass", n=28, at=(x, y, 0), cap=False); m.lathe([(.0005, z + .003), (.033, z + .003), (.038, z + .070), (.0005, z + .073)], "matte", (.72, .70, .66), n=24, at=(x, y, 0)); B_, F_ = LOLLY; a0 = rg.uniform(0, 6)
    for i in range(n):
        a, t = a0 + i * 2.4, .06 + .42 * math.sqrt((i + .3) / n); dr = np.array([math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)]); f0 = np.array([x, y, z + .05]) + dr * [.02, .02, 0]; L = .155 + .02 * rg.random(); e = f0 + dr * L; m.tube([f0, e], .0019, "matte", (.74, .72, .66), n=8); O = np.linalg.qr(np.c_[dr, rg.normal(size=(3, 2))])[0]; O[:, 0] = dr; q = np.arctan2(B_[:, 1], B_[:, 0]) * 3 + B_[:, 2] * 4.5; c = np.where((np.sin(q) > .15)[:, None], np.array(pal[i % len(pal)]), np.array((.66, .62, .54))); m.add((B_[:, [2, 0, 1]] * (.0175, .0185, .0185)) @ O.T + e + dr * .012, F_, "gloss", col=c, sm=True)
def cakestand(m, x, y, z, rg, k=0):
    """glass stand with a small pyramid of fudge, or of coconut ice"""
    m.lathe([(.055, z), (.056, z + .004), (.020, z + .012), (.011, z + .030), (.014, z + .058), (.010, z + .078), (.030, z + .092), (.120, z + .097), (.126, z + .104), (.127, z + .110), (.120, z + .103), (.0005, z + .0995)], "glass", n=44, at=(x, y, 0), cap=False); a = .031; pal = (((.30, .165, .070), (.26, .14, .06), (.33, .19, .085)), ((.62, .56, .50), (.60, .30, .31), (.64, .58, .52)))[k]
    for r in range(4):
        n = 5 - r
        for i in range(n):
            for j in range(n): (i in (0, n - 1) or j in (0, n - 1) or r == 3) and (m.push(Tm(x + (i - (n - 1) / 2) * a + rg.normal(0, .0010), y + (j - (n - 1) / 2) * a + rg.normal(0, .0010), z + .1035 + r * .0235, rz=rg.normal(0, 5))), m.box(-.0142, .0142, -.0142, .0142, 0, .023, "satin", np.array(pal[int(rg.integers(3))]) * rg.uniform(.88, 1.1), b=.0024), m.pop())
def wheels(m, x, y, z, rg):
    """liquorice wheels on a tin tray"""
    m.box(x - .15, x + .15, y - .10, y + .10, z, z + .004, "chrome", (.50, .49, .46), b=.0015); [m.box(*q, z + .003, z + .016, "chrome", (.50, .49, .46), b=.001) for q in ((x - .15, x + .15, y - .10, y - .097), (x - .15, x + .15, y + .097, y + .10), (x - .15, x - .147, y - .097, y + .097), (x + .147, x + .15, y - .097, y + .097))]
    for r in range(2):
        for i in range(4 - r):
            for j in range(3 - r): cx, cy, zz = x + (i - (3 - r) / 2) * .066, y + (j - (2 - r) / 2) * .060, z + .0125 + r * .0135; t = np.linspace(0, 2 * np.pi * 3.6, 74); q = .006 + .0215 * t / t[-1]; a = rg.uniform(0, 6); m.tube(np.c_[cx + q * np.cos(t + a), cy + q * np.sin(t + a), np.full(len(t), zz)], .0032, "satin", (.022, .019, .018), n=8); m.lathe([(.0005, zz + .004), (.005, zz + .002), (.005, zz - .004)], "gloss", ((.55, .14, .22), (.55, .40, .05), (.10, .22, .42))[(i + j) % 3], n=12, at=(cx, cy, 0))
def sweetwin(d):
    """Marrow's: two steps under one cloth, eight jars on each, in front three small groups and a card. Nothing else"""
    rg = RG(142 + d.i); m, z = d.m, d.z; P_ = [[(.50, .035, .04), (.66, .62, .54)], [(.08, .28, .10), (.55, .50, .12)], [(.52, .24, .03), (.56, .42, .06)], [(.54, .22, .32), (.66, .60, .54)], [(.12, .05, .025)], [(.07, .17, .38), (.62, .60, .56)], [(.46, .05, .25), (.52, .43, .05), (.05, .25, .17)]]
    shopfloor(m, d, (.40, .33, .25)); stepcloth(m, d.u0 + .05, d.u1 - .05, [(.56, .15), (.86, .33)], z, ((.42, .37, .29), (.33, .10, .09))[d.i % 2]); n = int((d.w - .36) / .325) + 1
    for r, (y, h, k_) in enumerate(((.71, .1502, .92), (1.05, .3302, 1.12))): [display.jarproto(P_, (j * 2 + r * 3 + d.i) % 7, int(rg.integers(2))).put(d.bm @ m.T @ Tm(x + rg.normal(0, .008), y + rg.normal(0, .008), z + h, rz=rg.uniform(-32, 32), s=k_)) for j, x in enumerate(np.linspace(d.u0 + .22 + .08 * r, d.u1 - .22 - .08 * r, n - r))]
    x = lambda f: d.u0 + d.w * f; f = (lambda q: q) if d.i % 2 == 0 else (lambda q: 1 - q); cakestand(m, x(f(.17)), .37, z + .002, rg, d.i % 2); standcard(m, 2 + d.i, x(f(.30)), .27, z + .002, .11, rg); lollies(m, x(f(.47)), .36, z + .002, rg); lollies(m, x(f(.53)), .30, z + .002, rg, 7); wheels(m, x(f(.74)), .35, z + .002, rg); [pbox(m, "label", (3, 8, 3)[q], x(f(.905)) + (q % 2) * .02, .30 + .06 * (q == 1), z + .002 + (.052 if q == 2 else 0), .12, .05, .17 if q < 2 else .05, rg.uniform(-9, 9)) for q in range(2)]
def camwin(d):
    """Lumen: cameras singly on a grey cloth with air between them, a row of framed photographs on wires, one tripod"""
    rg = RG(146 + d.i); m, z = d.m, d.z; shopfloor(m, d, (.17, .165, .155)); stepcloth(m, d.u0 + .05, d.u1 - .05, [(.60, .14), (.90, .30)], z, (.20, .195, .18)); n = max(2, int(d.w / 1.15)); X = np.linspace(d.u0 + .55, d.u1 - .75, n)
    for j, x in enumerate(X):
        d.put("camera", x + rg.normal(0, .02), .75, rg.uniform(-28, 28), z + .1402); standcard(m, 3 + j, x + .20, .70, z + .1402, .085, rg)
        k = j % 3; y, zz = 1.06, z + .3002
        if k == 0: [pbox(m, "label", 5, x + dx, y, zz + dz, .17, .13, .11, rg.uniform(-4, 4)) for dx, dz in ((-.09, 0), (.09, 0), (0, .111))]; d.put("camera", x, y + .06, 14, zz + .2215)
        elif k == 1: d.put("camera", x - .16, y, -20, zz); d.put("camera", x + .18, y + .02, 24, zz)
        else: [m.lathe([(r_ * .96, zz + h0), (r_, zz + h0 + .004), (r_, zz + h1 - .004), (r_ * .94, zz + h1)], "satin" if q % 2 else "matte", (.03, .03, .032), n=36, at=(x + dx, y, 0)) for dx, L in ((-.13, ((.034, 0, .05), (.031, .05, .085), (.036, .085, .112))), (.02, ((.040, 0, .07), (.036, .07, .12), (.042, .12, .17))), (.15, ((.030, 0, .035), (.033, .035, .055)))) for q, (r_, h0, h1) in enumerate(L)]
    d.put("binoculars", X[0] + .42, .36, 28, z + .002); d.put("camera", X[-1] - .30, .36, -16, z + .002); standcard(m, 1, X[0] + .16, .33, z + .002, .11, rg); [pbox(m, "label", 9, X[len(X) // 2] + q * .075, .36 + .02 * (q % 2), z + .002, .062, .062, .062, rg.uniform(-14, 14)) for q in (-1, 0, 1)]
    for k, x in enumerate(np.linspace(d.u0 + .55, d.u1 - 1.25, max(2, int(d.w / 1.3)))): w = (.44, .34, .48, .38)[k % 4]; display.poster(m, "photo", 4 * d.i + k * 3, x, 1.2, z + .86, w, 0, ("satin", (.03, .03, .03))); [m.tube([(x + s_ * w * .42, 1.21, z + .86 + w * .55), (x + s_ * w * .42, 1.21, d.top + .2)], .0010, "iron", (.2, .2, .2), n=5) for s_ in (-1, 1)]
    display.tripod(m, d.u1 - .42, 1.02, z, 1.15); d.put("camera", d.u1 - .42, 1.02, 12, z + 1.155)
def denim(m, x, y, z, n, rg, w=.34, dp=.27, tab=True):
    """pile of folded trousers: every pair a double fold with a round front, the leather patch on some, none exactly on the other"""
    zz = z
    for k in range(n):
        h = rg.uniform(.030, .038); c = np.array(((.030, .048, .090), (.036, .058, .110), (.024, .034, .060), (.12, .085, .045))[int(rg.choice(4, p=(.4, .3, .2, .1)))]) * rg.uniform(.85, 1.15); m.push(Tm(x + rg.normal(0, .005), y + rg.normal(0, .005), zz, rz=rg.normal(0, 1.3)))
        for q in range(2): t = np.linspace(-90, 90, 7); r = h / 4 - .0006; o = h / 2 * q + h / 4; pr = [(-dp / 2 + r - r * math.cos(math.radians(a)), o + r * math.sin(math.radians(a))) for a in t]; slab(m, pr + [(dp / 2, o + r * .9), (dp / 2, o - r * .9)], -w / 2 + .004 * q, w / 2 - .003 * q, "cloth", tuple(c * (1 - .12 * q)))
        if tab and rg.random() < .6: m.box(w / 2 - .095, w / 2 - .035, -dp / 2 - .0022, -dp / 2 + .004, h * .30, h * .95, "satin", (.33, .19, .085), b=.0008)
        m.pop(); zz += h
    return zz
def workwin(d):
    """Tarrant: two jackets on busts, three piles of denim on a covered step, one pair of boots on a crate, a card. Air between"""
    rg = RG(116 + d.i); m, z = d.m, d.z; shopfloor(m, d, (.30, .24, .17)); L = d.w; f = (lambda q: d.u0 + L * q) if d.i % 2 == 0 else (lambda q: d.u1 - L * q)
    for j, q in enumerate((.20, .62) if L > 2.4 else (.3,)): coat(d, ("coat_brown", "coat_black")[(j + d.i) % 2], f(q), .86)
    a, e = sorted((f(.33), f(.50))); a, e = min(a, f(.415) - .24), max(e, f(.415) + .24); m.box(a, e, .50, .98, z + .002, z + .26, "oak", (.34, .24, .15), b=.006); [m.box(a - .001, e + .001, .4985, .50, z + .002 + h, z + .006 + h, "matte", (.03, .02, .015), b=0) for h in (.085, .17)]; denim(m, (a + e) / 2, .72, z + .261, 5 + d.i % 2, rg); y0 = .40
    denim(m, f(.80), .62, z + .002, 7, rg); L > 2.4 and denim(m, f(.80) + (.36 if d.i % 2 else -.36) * 0 + (.38 if d.i % 2 == 0 and f(.80) + .38 + .2 < d.u1 else -.38), .66, z + .002, 4, rg)
    lo, hi = bsize("boots"); w = float(hi[0] - lo[0]); x = min(max(f(.10), d.u0 + w / 2 + .10), d.u1 - w / 2 - .10); d.put("boots", x, y0 + .02, -12 if d.i % 2 else 12); x = f(.60); d.put("gloves", x, .38, 24); standcard(m, 4 + d.i, f(.30), .34, z + .002, .12, rg)
def toytrain(m, cx, cy, z, a, b, rg, n=4):
    """tin engine and waggons on an oval of tinplate track"""
    N = 72; t = np.linspace(0, 2 * np.pi, N + 1)[:-1]; P = lambda q, o=0.: np.c_[cx + (a + o) * np.cos(q), cy + (b + o) * np.sin(q)]; [m.tube(np.c_[P(t, o), np.full(N, z + .0085)], .0016, "chrome", (.46, .45, .42), n=6, closed=True) for o in (-.0175, .0175)]
    for q in t[::2]: p = P(np.array([q]))[0]; g = math.degrees(math.atan2(b * math.cos(q), -a * math.sin(q))); m.push(Tm(p[0], p[1], z, rz=g)); m.box(-.004, .004, -.028, .028, .001, .007, "chrome", (.10, .095, .085), b=.0008); m.pop()
    q = rg.uniform(3.7, 4.0)
    for k in range(n):
        p = P(np.array([q]))[0]; g = math.degrees(math.atan2(b * math.cos(q), -a * math.sin(q))); c = ((.34, .022, .018), (.030, .075, .16), (.42, .27, .035), (.035, .12, .055))[k]; m.push(Tm(p[0], p[1], z + .010, rz=g)); [m.push(Tm(x, y, .012, rx=90)) or m.lathe([(.0115, -.002), (.0125, -.001), (.0125, .001), (.0115, .002), (.004, .003)], "gloss", (.05, .045, .04) if k else (.30, .03, .02), n=18) or m.pop() for x in ((-.035, 0, .035) if k == 0 else (-.028, .028)) for y in (-.0175, .0175)]; m.box(-.052, .052, -.020, .020, .013, .020, "gloss", (.02, .02, .02), b=.002)
        if k == 0: m.push(Tm(-.012, 0, .040, ry=90)); m.lathe([(.0005, .062), (.017, .060), (.019, .056), (.019, -.012)], "gloss", c, n=28); [m.lathe([(.0194, x), (.0199, x + .001), (.0194, x + .002)], "brass", (.55, .42, .18), n=28, cap=False) for x in (.012, .036)]; m.pop(); m.box(-.050, -.018, -.0215, .0215, .020, .072, "gloss", c, b=.003); m.box(-.054, -.014, -.025, .025, .072, .076, "gloss", (.02, .02, .02), b=.002); m.lathe([(.006, .056), (.0055, .074), (.0085, .083), (.0085, .086)], "gloss", (.02, .02, .02), n=18, at=(.036, 0, 0)); m.lathe([(.007, .055), (.0075, .062), (.0005, .068)], "brass", (.6, .46, .2), n=16, at=(.010, 0, 0))
        elif k == 1: m.box(-.048, .048, -.021, .021, .020, .048, "gloss", c, b=.002); m.box(-.045, .045, -.018, .018, .044, .0485, "matte", (.02, .018, .016), b=.001)
        else: m.box(-.048, .048, -.021, .021, .020, .058, "gloss", c, b=.002); m.box(-.050, .050, -.024, .024, .058, .062, "gloss", (.40, .37, .30), b=.002); [m.box(x - .009, x + .009, -.0214, .0214, .036, .050, "gloss", (.55, .50, .34), b=.0005) for x in (-.03, 0, .03)]
        m.pop(); q -= .115 / math.hypot(a * math.sin(q), b * math.cos(q))
def toywin(d):
    """Pinwheel: a tin railway going round, a tower of letter blocks, a few big things apart. Nothing in rows"""
    from toys import block as tb, rocket, ball, lorry, top_
    rg = RG(133 + d.i); m, z = d.m, d.z; shopfloor(m, d, (.13, .17, .20) if d.i % 2 == 0 else (.33, .27, .19)); stepcloth(m, d.u0 + .05, d.u1 - .05, [(.92, .24)], z, (.20, .035, .030) if d.i % 2 else (.055, .10, .15)); f = (lambda q: d.u0 + d.w * q) if d.i % 2 == 0 else (lambda q: d.u1 - d.w * q); zz = z + .2402; L = d.w; P_ = ((.34, .022, .018), (.030, .075, .16), (.42, .27, .035), (.035, .12, .055))
    if L > 1.8: x = f(.34); a = min(.58, L * .27); toytrain(m, x, .52, z + .002, a, .21, rg); r = 0; [tb(m, x - .09 + (i - (3 - k) / 2) * .056, .52, z + .003 + k * .0525, .052, float(rg.uniform(-9, 9)), P_[(i + k) % 4]) for k in range(4) for i in range(4 - k)]
    else: x = f(.5); [tb(m, x + (i - (3 - k) / 2) * .066, .50, z + .003 + k * .0625, .062, float(rg.uniform(-8, 8)), P_[(i + k) % 4]) for k in range(4) for i in range(4 - k)]
    ball(m, f(.80), .50, .115, np.array([P_[0] if i % 10 < 5 else (.60, .56, .46) for i in range(25)]), z=z + .002); L > 1.8 and ball(m, f(.90), .34, .055, P_[1], z=z + .002); top_(m, f(.70), .32, z + .002, .075, P_[2], P_[0], 40); standcard(m, 2 + d.i, f(.62), .27, z + .002, .11, rg)
    rocket(m, f(.18), 1.08, zz, .40, P_[d.i % 2]); d.put("elephant", f(.42), 1.06, 160 if d.i % 2 else 200, zz)
    if L > 1.8: m.push(Tm(f(.68), 1.08, zz, rz=14)); lorry(m, 7 if d.i % 2 else 0, rg); m.pop(); d.put("ship", f(.88), 1.06, 78, zz)
    x, y, h = f(.55), 1.0, d.top - .78; K = [(x, y, h), (x + .23, y - .015, h + .36), (x, y + .02, h + .62), (x - .23, y - .015, h + .36)]; m.add(K, [(0, 1, 3), (1, 2, 3), (3, 1, 0), (3, 2, 1)], "cloth", col=np.array([P_[0], P_[2], P_[1], P_[2]])); m.tube([K[0], K[2]], .003, "oak", (.4, .3, .2), n=6); m.tube([K[3], K[1]], .003, "oak", (.4, .3, .2), n=6); q = np.linspace(0, 1, 14); m.tube(np.c_[x + .07 * np.sin(q * 9) * q, np.full(14, y), h - .42 * q], .0016, "cloth", (.5, .46, .36), n=5); [m.box(x + .07 * math.sin(e * 9) * e - .028, x + .07 * math.sin(e * 9) * e + .028, y - .001, y + .001, h - .42 * e - .007, h - .42 * e + .007, "cloth", P_[i], b=0) for i, e in enumerate((.35, .62, .9))]; d.wire(x, y, h + .6)
from display import coat, bsize
display.W["sweets"], display.W["camera"], display.W["workwear"], display.W["toys"] = sweetwin, camwin, workwin, toywin
def facade_fire(m, xs, zs, rg):
    """the iron stairs of facade.py, but every bar with its own rust and the balconies a little out of level"""
    g = M(); fire_escape(g, xs, zs); r = RG(5)
    for i, c in enumerate(g.C): g.C[i] = np.tile(np.array(((.055, .052, .048), (.085, .058, .042), (.12, .062, .036))[int(r.choice(3, p=(.62, .26, .12)))]) * r.uniform(.8, 1.25), (len(c), 1))
    for i, V in enumerate(g.V): V[:, 2] += .010 * np.sin(V[:, 0] * 1.3) * (V[:, 1] < -.3)
    m.merge(g)
def sidewall(m, b, side, z0, T, sets, tint, sp, rg):
    """free side of a house: the same bricks as in front, old painted adverts brick by brick, a few windows, a rain pipe. x runs along SIDE[side]: at L the street is at x = D, at R at x = 0"""
    X = build.SIDE[side](b); m.push(X); D = b.D; fr = (lambda y: y) if side == "R" else (lambda y: D - y); F = np.cumsum((0,) + tuple(b.floors)); ads = []; r = RG(sp["seed"] + 40)
    for n, x, z, w in sp.get("ads", {}).get(side, ()): i = adimg(n); ads.append((i, x, z, w, w * i.shape[0] / i.shape[1]))
    ops = [dict(x0=fr(y) - .47, x1=fr(y) + .47, z0=build.snap(F[i] + .8), z1=build.snap(F[i] + .8) + 1.61, rise=.10) for i, y in sp.get("sidewin", {}).get(side, ())]; lay = Lay(sp["seed"] + 20); field(lay, .012, D, z0, T - .02, ops, bond=6, ring=2 * (.1016 + J) + .006); [archring(lay, q, 2) for q in ops]
    def ad(P):
        """colour of the paint and how much of it is left"""
        c, k = np.ones((len(P), 3)), np.zeros(len(P))
        for i, x, z, w, h in ads:
            u, v = (P[:, 0] - x) / w, (P[:, 2] - z) / h; I = (u > 0) & (u < 1) & (v > 0) & (v < 1); H_, W_ = i.shape[:2]; q = i[np.clip((v * H_).astype(int), 0, H_ - 1), np.clip((u * W_).astype(int), 0, W_ - 1)]; g = q[:, :3] * .72 + q[:, :3].mean(1, keepdims=True) * .28; c = np.where(I[:, None], g, c); k = np.where(I, q[:, 3], k)
        return c, k
    so = soil(np.array(tint) * .84, T, [(q["x0"] - .1, q["x1"] + .1, q["z0"] - .1) for q in ops], damp=[(D - .5, .3), (.3, .2), (D * .4, .25)], seed=sp["seed"] % 89, base=z0 - (3 if z0 > 1 else 0)); s2 = lambda Q: so(Q) * np.clip(1.08 - .55 * np.clip(fb(Q, .6, sp["seed"]) - .35, 0, 1), .4, 1.1)[:, None]
    A_, B_ = Lay(sp["seed"] + 21), Lay(sp["seed"] + 22); k = ad(np.array([(e[0], 0, e[1]) for e in lay.L]))[1] if ads else np.zeros(len(lay.L))
    for e, q in zip(lay.L, k): (B_ if q > .16 + .26 * r.random() else A_).L.append(e)
    B_.L = [e[:7] + (str(r.choice(["p_much", "p_some", "p_little"], p=[.40, .38, .22])), 1.) for e in B_.L]
    def ink(Q): c, a = ad(Q); c = np.clip(c * (.74 + .5 * fb(Q, 1.4, 44))[:, None], 0, 1) * (.72 + .28 * s2(Q) / np.array(tint) / .84); a = a[:, None]; return c * a + s2(Q) * (1 - a)
    A_.draw(m, dict(sets), None, s2, fine=False, depth=.10); B_.L and B_.draw(m, dict(p_some=1), None, ink, fine=False, depth=.03, mt="bricksp")
    mortar(m, 0, D, z0, T - .01, ops, col=(lambda Q: (lambda c, a: s2(Q) * .93 * (1 - .75 * a) + (.22 + .55 * c) * .75 * a)(ad(Q)[0], ad(Q)[1][:, None])) if ads else (lambda Q: s2(Q) * .93), g=.034 if ads else .05, seed=sp["seed"] + 21); coping(m, 0, D, -.04, .30, T, rg, col=(.44, .24, .17), l=.62)
    for i, q in enumerate(ops): jambs(m, q, col=tuple(np.array(tint) * .85)); wsill(m, q, r); sash(m, kit_bm(b), q, sp["win"], r, (1, 1), int(r.integers(10)), seed=sp["seed"] + 60 + i); inroom(m, kit_bm(b), q, r, ("blind", "shut", "none", "lath")[i % 4], sp["seed"] + 70 + i)
    if not b.nb[side == "R"]: pipe(m, fr(D - .5), -.1, T - .6, rg, "icream", y=-.075, breaks=(2.2, 4.6, 7.1, 9.4)); star(m, fr(2.2), F[1] - .1, rg); star(m, fr(6.0), F[1] - .1, rg); star(m, fr(10.), F[1] - .1, rg); lines(m, [(fr(.5), -.03, F[1] + .32), (fr(D * .45), -.03, F[1] + .28), (fr(D - .9), -.03, F[1] + .33)], .008, rg, sag=.04); vent(m, fr(D * .55), F[1] - .8)
    m.pop()
kit_bm = bmat
