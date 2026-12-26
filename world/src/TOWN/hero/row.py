# More houses of the row for house.py: their paints, SP lines, window displays, awnings. Read by fronts3.py after civic.py.
for k_, t_, o_ in (("coats", (.185, .235, .165), (.42, .38, .28)), ("coatt", (.024, .078, .086), (.36, .33, .25))): flakes.coat(k_, t_, o_)
kit.PEEL = flakes.PEEL
SP.update(
    music2=dict(paint="pbrown", coat="coatb", bare=(.32, .24, .24, .30), win="pcream", tin="iox", riser=.55, seed=150, pipe=(.24, .05, 10.9), wires=True, fills=[{1: "painted"}, {}, {}, {0: "prism", 1: "prism", 5: "vent"}], cards=(("notice", 3, 1.02, 1.46, .20, 1.2), ("card", 4, 9.72, 1.02, .22, -1.))),
    insurance=dict(paint="pnavy", coat="coatn", bare=(.22, .26), win="pwhite", tin="iblack", flat="pox", riser=.62, seed=160, pipe=(.24, .05, 10.6), fills=[{}, {0: "prism", 1: "prism", 6: "painted"}], cards=(("notice", 1, 7.95, 1.50, .20, -1.),)),
    hardware=dict(paint="pgreend", coat="coatg", bare=(.34, .26, .24, .30), win="pcream", tin="igreen", riser=.55, seed=156, pipe=(.24, .05, 7.4), wires=True, floor="cement", fills=[{0: "prism", 6: "ply"}, {}, {}, {2: "prism", 3: "prism", 4: "painted"}], cards=()),
    flowers2=dict(paint="psage", coat="coats", bare=(.28, .24, .22, .26), win="pwhite", tin="isage", riser=.55, seed=164, pipe=(9.62, .05, 7.1), wires=True, awn=(4, ((.050, .092, .062), (.30, .265, .195)), .47, -.47), fills=[{}, {}, {}, {}], cards=(("card", 6, 8.86, 1.02, .21, 1.),)),
)
def shopawning(id, b, bm, S, sp, rg):
    """striped canvas over the shop window, sewn, faded and wet as the grocer's. sp awn = (seed, two colours, left end, right end from the right)"""
    sd, cs, a, e = sp["awn"]; e = b.W + e; AW["awn_" + id] = [tuple(q) for q in cs]; m = M(); z = S["top"] - .03; awning(m, a, e, z, "awn_" + id, .62, .32, y=-.06, seed=sd, val=.19, ends=False, foot=.092); n = max(4, int(round((e - a) / .21))); mats.canvas("cv_" + id, a, (e - a) / n); m.F = [(F_, U_, "cv_" + id if t == "cloth" else t, s) for F_, U_, t, s in m.F]; x0 = a + (e - a) * rg.uniform(.3, .8)
    for i, V in enumerate(m.V): V[:, 2] += -.02 * np.exp(-((V[:, 0] - x0) / .5) ** 2) * (V[:, 1] < -.4); m.C[i] = np.clip(m.C[i] * (1 - .75 * np.clip(fb(V * [1, .5, .5], 1.6, 31 + sd) * 1.9 - .55, 0, 1) * np.clip((z + .10 - V[:, 2]) / .5, 0, 1) - .25 * fb(V * [3, .4, .4], 3., 8))[:, None], 0, 1)
    finish2(m, id + "_awning", bm)
def furnwin(d):
    """Hearth & Hall: a corner of a room in each large window, one small table in the slanting ones"""
    rg = RG(150 + d.i); m, z, L = d.m, d.z, d.w; shopfloor(m, d, (.36, .27, .18)); f = (lambda q: d.u0 + L * q) if d.i % 2 == 0 else (lambda q: d.u1 - L * q); top = lambda k: z + float(bsize(k)[1][2])
    if L < 2.4: d.put("side_table", d.c, .62, 0); d.put("lamp_ball", d.c, .62, 0, top("side_table")); standcard(m, d.i, d.c + .34, .30, z + .002, .11, rg); return
    a, e = d.u0 + .18, d.u1 - .18; m.box(a, e, .30, 1.16, z + .002, z + .010, "cloth", ((.26, .055, .045), (.07, .10, .16))[d.i > 1], b=.002); m.box(a + .10, e - .10, .39, 1.07, z + .010, z + .0115, "cloth", (.44, .36, .23), b=0); m.box(a + .16, e - .16, .44, 1.02, z + .0115, z + .013, "cloth", ((.26, .055, .045), (.07, .10, .16))[d.i > 1], b=0)
    if d.i < 2: d.put("armchair_mid", f(.30), .74, 24, z + .013); d.put("side_table", f(.56), .66, 0, z + .013); d.put("lamp_ball", f(.56), .66, 0, top("side_table") + .013); d.put("cabinet_vintage", f(.82), .92, 0, z + .013); k = ((.30, "frame_c"),)
    else: d.put("sofa_old", f(.42), .82, 0, z + .013); d.put("side_table", f(.84), .72, 0, z + .013); d.put("lamp_ball", f(.84), .72, 0, top("side_table") + .013); k = ((.30, "frame_c"), (.52, "frame_d"))
    [d.put(n, f(q), 1.2, 0, z + 1.18) for q, n in k]; standcard(m, 1 + d.i, f(.68), .24, z + .002, .12, rg)
def enamel(m, x, y, z, R_, h, c, rg, lid=True):
    """enamel pan: rolled black rim, two ears, lid with a knob, a chip or two"""
    m.lathe([(R_ * .90, z), (R_ * .985, z + .010), (R_, z + .022), (R_, z + h - .006), (R_ * 1.03, z + h), (R_ * 1.03, z + h + .004)], "gloss", c, n=40, at=(x, y, 0), cap=False); m.lathe([(R_ * 1.03, z + h + .0005), (R_ * 1.05, z + h + .0035), (R_ * 1.03, z + h + .0065), (R_ * .98, z + h + .006)], "gloss", (.02, .02, .022), n=40, at=(x, y, 0), cap=False); a = rg.uniform(-25, 25)
    lid and m.lathe([(R_ * 1.0, z + h + .006), (R_ * .97, z + h + .012), (R_ * .62, z + h + .026), (R_ * .2, z + h + .034), (.010, z + h + .036), (.010, z + h + .046), (.019, z + h + .052), (.020, z + h + .060), (.012, z + h + .067), (.0004, z + h + .068)], "gloss", c, n=40, at=(x, y, 0))
    for s in (0, 180): m.push(Tm(x, y, z + h * .78, rz=a + s)); m.tube(spl([(R_ * .985, -.032, 0), (R_ + .020, -.028, .004), (R_ + .028, 0, .005), (R_ + .020, .028, .004), (R_ * .985, .032, 0)], 4), .0052, "gloss", (.02, .02, .022), n=10); m.pop()
def kitchenwin(d):
    """Pots & Pans: one set of pans going down in size, a few kettles, copper on a rail. Nothing doubled"""
    rg = RG(164 + d.i); m, z, L = d.m, d.z, d.w; shopfloor(m, d, (.40, .37, .30)); f = (lambda q: d.u0 + L * q) if d.i % 2 == 0 else (lambda q: d.u1 - L * q); C_ = ((.40, .040, .030), (.050, .15, .28), (.62, .59, .51), (.055, .20, .125)); stepcloth(m, d.u0 + .05, d.u1 - .05, [(.60, .15), (.92, .32)], z, ((.52, .48, .40), (.16, .23, .19))[d.i % 2]); z1, z2 = z + .1502, z + .3202
    n = 5 if L > 2.4 else 3; X = np.linspace(.16, .84, n)
    for j, q in enumerate(X): R_ = .135 - .018 * j; enamel(m, f(q), 1.09, z2, R_, R_ * 1.15, C_[d.i % 4], rg)
    for q, k in zip((.22, .52, .80) if L > 2.4 else (.3, .7), (("kettle_e", "moka", "jug"), ("jug_clay", "kettle_steel", "grinder_hand"))[d.i % 2]): d.put(k, f(q), .76, rg.uniform(-30, 30), z1)
    if L > 2.4: [enamel(m, f(.24), .38, z + .002 + i * .034, .125 - .004 * i, .07, C_[(d.i + 2) % 4], rg, lid=False) for i in range(3)]; d.put("bowl_b", f(.70), .38, 0); standcard(m, 3 + d.i, f(.46), .30, z + .002, .12, rg)
    else: standcard(m, d.i, f(.5), .32, z + .002, .11, rg)
    zr = d.top - .34; x0, x1 = f(.5) - min(L * .36, .85), f(.5) + min(L * .36, .85); m.tube([(x0, .92, zr), (x1, .92, zr)], .009, "brass", (.42, .31, .14), n=12); [m.tube([(x, .92, zr), (x, .92, d.top + .2)], .002, "iron", (.2, .2, .2), n=6) for x in (x0 + .06, x1 - .06)]; k = 5 if L > 2.4 else 3
    for j, x in enumerate(np.linspace(x0 + .16, x1 - .16, k)):
        r = .115 - .014 * j; c = np.array((.62, .27, .13)) * rg.uniform(.85, 1.05); zc = zr - .205 - r; m.push(Tm(x, .92, zc, rx=90, rz=0)); m.lathe([(.0004, .0), (r * .90, .0), (r * .965, .006), (r, .018), (r, r * .62), (r * 1.02, r * .62 + .002), (r * .985, r * .62 + .001), (r * .975, .018), (r * .90, .004), (.0004, .003)], "brass", tuple(c), n=44); m.pop(); m.box(x - .009, x + .009, .9175 - r * .30, .9215 - r * .30 + .001, zc + r * .97, zr - .012, "brass", tuple(c * .75), b=.001); m.tube(spl([(x, .92 - r * .28, zr - .016), (x, .92 - r * .15, zr + .004), (x, .92, zr + .012), (x, .932, zr + .002)], 4), .0026, "iron", (.15, .15, .15), n=8)
def officewin(d):
    """insurance office: half curtain on a brass rail, one plant, an old typing machine, scales, a globe, each by itself"""
    rg = RG(160 + d.i); m, z, L = d.m, d.z, d.w; shopfloor(m, d, (.30, .23, .16)); zr = z + 1.02
    if L < 2.4: d.put("plant_calathea", d.c, .62); return
    m.tube([(d.u0 + .04, 1.16, zr), (d.u1 - .04, 1.16, zr)], .008, "brass", (.45, .33, .15), n=12); [m.lathe([(.013, -.003), (.016, 0), (.013, .003)], "brass", (.5, .38, .17), n=14, at=(x, 1.16, zr)) for x in ()]
    n = max(2, round(L / 1.6)); [drape(m, d.u0 + .05 + (L - .1) * i / n + .012, d.u0 + .05 + (L - .1) * (i + 1) / n - .012, zr - .005, z + .03, 1.16, rg, (.40, .37, .29), 9, 0., .020) for i in range(n)]
    f = lambda q: d.u0 + L * q; d.put("plant_pachira", f(.08), .70); d.put("typewriter", f(.34), .62, 176); d.put("globe", f(.54), .56, 20); d.put("scale_balance", f(.73), .58, 0); d.put("books_ency", f(.91), .66, 180); standcard(m, 5, f(.44), .28, z + .002, .13, rg); standcard(m, 2, f(.82), .30, z + .002, .11, rg)
display.W["furniture"], display.W["kitchen"], display.W["insurance"] = furnwin, kitchenwin, officewin
