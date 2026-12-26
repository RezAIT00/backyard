# part of store.py: counter, till, clerk's side, wall behind to the ceiling. Counter u 9.98 .. 10.60, v 1.45 .. 4.55
WR = m("oak_dark"); TOPW = m("worn_dark"); OAK = m("oak"); GR = m("iron_grey"); BK = m("plastic_black"); b = B(); CA, CB, CF, CR = 1.45, 4.55, 9.98, 10.60; CL = CB - CA; CM = (CA + CB) / 2; CH = .945
RG = __import__("random").Random(58)      # own dice for late additions: everything placed after them stays where it was
def beads(b, w, z0, z1, mt, t=.014, bw=.083, c0=.55, c1=.95):
    """matchboarding facing -y, every board its own tone, two short ones patched"""
    n = int(w / bw); 
    for i in range(n): x = -w / 2 + (i + .5) * w / n; k = r.uniform(c0, c1); b.box((w / n - .0022, t, z1 - z0), (x, -t / 2 + r.gauss(0, .0008), (z0 + z1) / 2), mt, b=.0028, col=(k, k * r.uniform(.92, 1.0), k * r.uniform(.88, 1.)), edge=r.uniform(.6, 1.05), grain="z"); b.box((.006, .004, z1 - z0), (x, -t - .0008, (z0 + z1) / 2), mt, b=.0018, col=(k * .9,) * 3, grain="z")
with b.at((CF, CM, 0), -90):
    b.box((CL - .012, .006, CH - .06), (0, .0036, (CH - .05) / 2), WR, b=.001, col=(.10, .09, .08)); beads(b, CL, .11, CH - .05, WR); b.box((CL, .02, .12), (0, -.004, .06), WR, b=.003, col=(.33,) * 3); b.box((CL + .02, .018, .055), (0, -.018, CH - .062), WR, b=.004, col=(.55,) * 3); b.sweep([(0, 0), (.012, 0), (.012, .012), (.005, .02), (0, .02)], [(-CL / 2, -.014), (CL / 2, -.014)], WR) if False else None
with b.at((CF + .31, CA, 0), 0): b.box((.60, .006, CH - .06), (0, .0036, (CH - .05) / 2), WR, b=.001, col=(.10, .09, .08)); beads(b, .60, .11, CH - .05, WR); b.box((.62, .02, .12), (0, -.002, .06), WR, b=.003, col=(.33,) * 3)
with b.at((CF + .31, CB, 0), 180): b.box((.60, .006, CH - .06), (0, .0036, (CH - .05) / 2), WR, b=.001, col=(.10, .09, .08)); beads(b, .60, .11, CH - .05, WR)
# top: three boards glued, front lip worn round, one split with a brass strip over it
for i in range(3): b.box((.225, CL + .06 + r.gauss(0, .003), .032), (CF + .085 + i * .226, CM, CH - .0172 + r.gauss(0, .0003)), OAK, b=.0035 if i else .010, col=(.40, .30, .235), edge=1.35 if i == 0 else .9, grain="y", seg=1)
def topcol(x, y, i, s0):
    """varnish gone where goods and hands slide: before the till, along the customer's edge; dark film of hands at the clerk's side"""
    u_ = (i + x) / 3; v_ = CA + y * CL; P = np.array([[u_ * .6, v_, 0.]]); n1, n2 = float(noise(P, 2.2, s0)[0]), float(noise(P, 11., s0)[0]); w_ = .95 * math.exp(-((u_ - .22) / .20) ** 2) * (.25 + .9 * math.exp(-((v_ - 2.95) / .55) ** 2) + .5 * math.exp(-((v_ - 1.95) / .35) ** 2)) + .35 * math.exp(-(u_ / .05) ** 2); w_ = min(max(w_ * (.45 + 1.0 * n1) + .35 * (n2 - .5) * w_, 0), 1); c0 = np.array((.40, .30, .235)) * (.86 + .26 * n2); c1 = np.array((.86, .74, .60)); return np.clip((c0 * (1 - w_) + c1 * w_) * (1 - .22 * math.exp(-((1 - u_) / .1) ** 2)), 0, 1)
CTOP = uemat.tile("SH_ctop", files={k: TEX + f"CTOP_{k}.png" for k in ("base", "orm", "n")}, size=1, var=.0)      # counter_tex.py: worn varnish, rings, scratches
b.sheet(lambda a, e: (CF - .021 + a * .664, CA - .026 + e * (CL + .052), CH + .0006), 8, 30, CTOP, (.007 / .678, 0, .671 / .678, 1))
b.box((.62, .035, .0025), (CF + .30, 3.92, CH + .0018), m("brass"), b=.0008); [b.lathe([(0, .0028), (.0035, .0022), (.004, .001)], m("brass"), loc=(CF + x, 3.92, CH + .001), seg=10) for x in (.06, .22, .38, .54)]
# clerk's side: open shelves with bags, boxes, till rolls
b.box((.02, CL, .02), (CR - .02, CM, .50), WOODT, b=.002); b.box((.55, CL - .04, .018), (CF + .32, CM, .50), WOODT, b=.002, col=(.6,) * 3); b.box((.55, CL - .04, .018), (CF + .32, CM, .13), WOODT, b=.002, col=(.5,) * 3); [b.box((.54, .019, CH - .05), (CF + .32, v, (CH - .05) / 2), WOODT, b=.002, col=(.6,) * 3) for v in (CA + .02, 2.6, 3.6, CB - .02)]
for i, (v, k) in enumerate(((1.8, "k3"), (2.25, ""), (2.9, "k5"), (3.95, "k0"))): carton(.40, .32, .28, (CF + .34, v, .1395), 90 + r.gauss(0, 4))
soil(b, .30, 0, foot=.45); S.add(b, "GROCER_counter"); stand(CF - .02, CA - .02, CR + .02, CB + .02, 1.0)
# ---------------------------------------------------------------- on the counter
b = B(); g_ = gloss(); Z = CH + .0005; _q = np.concatenate([bring._co(q) for q in bring.get("telephone")]); TELD = float(_q[:, 1].max()) + .001
with b.at((CF + .33, 3.02, Z), 90 - 6):      # till: drawer, screen on a neck (faces the clerk at +u), keyboard dirt, customer pole
    c = (.055, .055, .06); b.box((.42, .43, .084), (0, 0, .050), g_, b=.005, col=c, edge=1.7); b.box((.412, .422, .004), (0, 0, .0935), g_, b=.0005, col=(.015,) * 3); b.box((.424, .434, .0185), (0, 0, .10375), g_, b=.005, col=c, edge=1.8); b.box((.385, .003, .066), (0, .2155, .050), g_, b=.001, col=(.075, .075, .08), edge=1.4); [b.box((.0035, .002, .040), (-.165 + .0085 * q, .2172, .050), g_, b=.0004, col=(.012,) * 3) for q in range(12)]; b.box((.058, .0008, .030), (.085, .2172, .054), m('steel'), b=.0002); [b.box((.044 - .012 * (q % 2), .0004, .0022), (.085 - .003 * (q % 2), .2177, .062 - .0062 * q), g_, b=.0001, col=(.05,) * 3) for q in range(4)]; [b.lathe([(0, .0016), (.003, .0014), (.0036, 0)], m('steel'), loc=(sx, .2170, .050 + sz), rot=(-90, 0, 0), seg=14) for sx in (-.183, .183) for sz in (-.024, .024)]; b.box((.395, .006, .085), (0, -.2165, .058), g_, b=.002, col=(.07, .07, .075)); b.lathe([(0, .004), (.010, .003), (.011, 0)], m("chrome"), loc=(0, -.2195, .072), rot=(90, 0, 0), seg=28); [b.box((.02, .02, .008), (x, y, .004), g_, b=.002, col=(.02,) * 3) for x in (-.18, .18) for y in (-.18, .18)]
    b.box((.20, .19, .018), (0, .02, .122), g_, b=.005, col=c); b.box((.05, .030, .168), (0, .031, .204), g_, rot=(14.8, 0, 0), b=.006, col=c); b.box((.335, .034, .245), (0, .0, .305), g_, rot=(-24, 0, 0), b=.008, col=c); scr = uemat.glow("SH_g_screen", (.75, .85, 1.), .9, tex=TEX + "TAG_base.png", size=1); Q = mat4((0, 0, .305), (-24, 0, 0)) @ Vector((0, -.0182, 0)); b.card(.300, .183, tuple(Q), scr, rot=(-24, 0, 0), uv=TT("screen"), t=.0004)
    b.tube([(.17, .16, .11), (.17, .16, .36)], .011, g_, seg=10, col=c); b.box((.20, .045, .06), (.17, .165, .385), g_, b=.006, col=c); b.box((.17, .002, .032), (.17, .189, .385), G_ if False else m("glow_green"), b=.0004) if False else b.box((.17, .002, .032), (.17, .1885, .385), g_, b=.0004, col=(.02, .05, .035))
with b.at((CF + .33, 3.48, Z), 90 + 4):      # receipt printer with a tongue of paper
    b.box((.145, .19, .115), (0, 0, .0585), g_, b=.010, col=(.62, .61, .57)); b.box((.110, .05, .006), (0, -.02, .1175), g_, b=.002, col=(.05,) * 3); a_ = TT("rcpt1"); b.sheet(lambda a, e: ((a - .5) * .074, -.022 - .03 * e ** 2 * 2.0, .118 + .10 * math.sin(min(e, 1) * 1.9)), 3, 10, T_, a_, two=.0002)
with b.at((CF + .17, 2.68, Z), -90 + 10):      # card reader on its foot, towards the customer (-u)
    b.box((.10, .12, .012), (0, .02, .006), g_, b=.004, col=(.04,) * 3); b.box((.022, .022, .114), (0, .0135, .0625), g_, rot=(15.4, 0, 0), b=.004, col=(.05,) * 3); b.box((.082, .030, .175), (0, -.005, .13), g_, rot=(-38, 0, 0), b=.008, col=(.10, .105, .115)); Y = mat4((0, -.005, .13), (-38, 0, 0)); Qs = lambda x, z: tuple(Y @ Vector((x, -.0158, z))); b.card(.062, .040, Qs(0, .052), T_, rot=(-38, 0, 0), uv=TT("term"), t=.0003)
    [b.box((.015, .004, .010), Qs((i - 1) * .020, .012 - j * .0165), g_, rot=(-38, 0, 0), b=.0015, col=(.55, .55, .54) if j < 4 else [(.55, .05, .04), (.65, .5, .05), (.05, .4, .1)][i]) for i in range(3) for j in range(5)]; cable(b, [(0, .06, .02), (.02, .10, .006), (.06, .19, .003), (.16, .25, .003), (.22, .21, .003), (.27, .27, .003), (.36, .36, .003)], .0024)
with b.at((CF + .32, 3.98, Z), -90 - 5):      # counter scale with a dull steel plate
    b.box((.33, .34, .085), (0, 0, .048), g_, b=.012, col=(.70, .69, .64)); b.box((.345, .30, .010), (0, .0, .102), m("steel"), b=.004); b.card(.27, .072, (0, -.1716, .052), T_, rot=(-0, 0, 0), uv=TT("scale"), t=.0016); [b.lathe([(0, 0), (.014, 0), (.014, .012), (0, .012)], g_, loc=(x, y, 0), seg=24, col=(.03,) * 3) for x in (-.13, .13) for y in (-.13, .13)]; tag(b, "n_scale", (.10, -.1705, .085), (0, 3, 0), w=.05) if False else tag(b, "n_scale", (-.1665, .06, .055), (0, 0, -90), w=.055)
# small things: jar of lollies, bell, mug with pens, spike, tape, coffee cup with ring, notepad, price gun, charity tin
JG = B(); JG.lathe([(0, .001), (.055, 0), (.062, .006), (.062, .15), (.052, .165)], clear(), loc=(CF + .13, 2.12, Z), seg=72); [b.lathe([(.012 * math.sin(math.pi * q / 8), -.012 * math.cos(math.pi * q / 8)) for q in range(9)], g_, loc=(CF + .13 + gr * math.cos(ga), 2.12 + gr * math.sin(ga), Z + .0136 + .0192 * l_ + RG.uniform(0, .003) * (l_ > 0)), seg=18, col=hx(RG.choice(("#d02020", "#f0b010", "#20a040", "#e060a0", "#4060d0", "#f07010")))) for l_ in range(6) for gr, ga in ([(.0475, l_ * .33 + j * math.tau / 11) for j in range(11)] + [(.0205, l_ * .9 + j * math.tau / 4) for j in range(4)]) if l_ < 5 or RG.random() < .55]; [r.choice(range(6)) for _ in range(58)]; b.lathe([(.056, 0), (.058, .012), (.054, .018), (0, .02)], g_, loc=(CF + .13, 2.12, Z + .160), seg=72, col=hx("#c81c14"))
S.obj(pt.bell()[0], (CF + .15, 2.42, Z), 0, 1., name="GROCER_bell", ue_col=0)
b.lathe([(0, .002), (.036, 0), (.040, .004), (.041, .092), (.038, .092), (.037, .01), (0, .009)], m("ceramic"), loc=(CF + .50, 2.42, Z), seg=72); [b.tube([(CF + .50 + r.uniform(-.02, .02), 2.42 + r.uniform(-.02, .02), Z + .012), (CF + .50 + r.uniform(-.05, .05), 2.42 + r.uniform(-.05, .05), Z + r.uniform(.13, .165))], .0038, g_, seg=10, col=hx(c)) for c in ("#1a3c98", "#16161a", "#c81818", "#f0b010", "#16161a", "#1c7030")]
b.box((.09, .09, .014), (CF + .52, 3.74, Z + .007), WOODT, b=.002); b.tube([(CF + .52, 3.74, Z + .01), (CF + .52, 3.74, Z + .15)], .0014, m("steel"), seg=6); [tag(b, f"rcpt{i % 3}", (CF + .52 + r.gauss(0, .006), 3.74 + r.gauss(0, .006), Z + .03 + i * .012), (-90 + r.gauss(0, 8), 0, r.uniform(0, 360)), w=.055, curl=.006) for i in range(8)]
b.lathe([(0, .0005), (.028, 0), (.037, .105), (.0385, .107), (.036, .105), (.028, .006)], gloss(), loc=(CF + .475, 2.648, Z), seg=72, col=(.86, .84, .79)); b.lathe([(.0385, .104), (.0395, .108), (.037, .114), (.030, .116), (0, .1155)], g_, loc=(CF + .475, 2.648, Z), seg=72, col=(.12, .07, .05)); b.lathe([(.037, .0003), (.039, .0005), (.041, .0003)], g_, loc=(CF + .40, 2.74, Z), seg=72, col=(.10, .05, .03))
tag(b, "n_list", (CF + .45, 1.93, Z + .0012), (-90, 0, 75), t=.001); tag(b, "n_card", (CF - .0195, 2.35, .73), (0, 1.5, -90), curl=.004); tag(b, "n_credit", (CF - .0195, 3.35, .70), (0, -1.2, -90), curl=.006); tag(b, "n_bag", (CF - .0195, 4.2, .74), (0, 2.2, -90), curl=.003); [(b.T.append(np4(mat4((CF + .055, 2.285, Z), (0, 0, -78)))), tag(b, "n_ring", (0, 0, .0392), (-14, 0, 0), w=.12), b.box((.12, .0006, .080), (0, .0198, .0392), m("paper"), rot=(14, 0, 0), b=.0002), b.T.pop())]; tag(b, "poster1", (CF - .019, 1.72, .53), (0, .6, -90), w=.34, curl=.004)
b.lathe([(.0385, .0004), (.052, .0003), (.0525, .001), (.0525, .047), (.052, .0476), (.0385, .0475), (.0380, .047), (.0380, .001), (.0385, .0004)], g_, loc=(CF + .50, 2.20, Z), seg=96, col=(.36, .22, .10)); papers(b, CF + .27, 1.70, Z + .0005, -88, 7); S.put("telephone", (11.05, PV - TELD, 1.22), 0, 1.)
# open display cartons with bars and gum
def disp(loc, rot, key, n, rows=1):
    w, d, h = size(key); W_ = n * h * 1.02 + .012; D_ = w * rows + .02
    with b.at(loc, rot): ship(b, None, W_, D_, .055, cutf=.72, col=.95)
    X = mat4(loc, rot)
    for i in range(n):
        for j in range(rows):
            for q in range(2):
                if q and r.random() < .35: continue
                S.obj(pk(key, 0)[0], X=X @ mat4((-W_ / 2 + .008 + (i + .5) * h * 1.02, -D_ / 2 + .012 + (j + .5) * w, .012 + d * .6 * q), (0, 0, 90 + r.gauss(0, 2))) @ mat4((0, h / 2, 0), (90, 0, 0)), ue_col=0)
for i, k in enumerate(("gum0", "gum1", "gum2")): disp((CF + .10, 3.22 + i * .125, Z), -90, k, 4)
# lighters, jerky, pennies, flyers, a basket of apples, cleaner, cables, notes on the back of the till
with b.at((CF + .10, 3.64, Z), -90 + 5):
    b.box((.150, .085, .004), (0, 0, .002), g_, b=.001, col=(.03,) * 3); [b.box((.150, .003, .036), (0, y, .018), g_, b=.001, col=(.03,) * 3) for y in (-.042, .042)]; [b.box((.003, .085, .036), (x, 0, .018), g_, b=.001, col=(.03,) * 3) for x in (-.075, .075)]
    for i in range(6):
        for j in range(3):
            if r.random() < .14: continue
            x, y = -.060 + i * .024, -.026 + j * .026; c = hx(r.choice(("#d41818", "#1860c8", "#18a048", "#f0c010", "#f08018", "#8020a0", "#f0f0ec", "#101014"))); b.box((.0125, .0225, .060), (x, y, .034), g_, rot=(r.gauss(0, 2), r.gauss(0, 2), 0), b=.003, col=c); b.box((.012, .016, .015), (x, y + .002, .071), m("chrome"), b=.002); b.box((.008, .007, .006), (x, y - .009, .068), g_, b=.001, col=c)
JX, JY = CF + .13, 3.79 - .02; JG.lathe([(0, .001), (.050, 0), (.056, .006), (.056, .135), (.047, .15)], clear(), loc=(JX, JY, Z), seg=72); b.lathe([(.050, 0), (.052, .012), (.048, .018), (0, .02)], g_, loc=(JX, JY, Z + .146), seg=72, col=(.04,) * 3); [b.tube([(JX + .036 * math.cos(a), JY + .036 * math.sin(a), Z + .0022), (JX + .030 * math.cos(a + .3), JY + .030 * math.sin(a + .3), Z + r.uniform(.11, .135))], .0052, m("bookcloth"), seg=6, col=(.16, .045, .02)) for a in np.linspace(0, 6.1, 13)]; tag(b, "c_garlic" if False else "y5", (JX - .0575, JY, Z + .062), (0, 0, -90), w=.045, curl=.006)
b.lathe([(0, .002), (.036, 0), (.045, .012), (.046, .016), (.040, .012), (0, .006)], m("ceramic"), loc=(CF + .30, 2.27, Z), seg=72); [b.cyl(.0095 if q % 4 else .0106, .0014, (CF + .30 + r.gauss(0, .013), 2.27 + r.gauss(0, .013), Z + .006 + q * .0007), m("copper" if q % 4 else "steel"), rot=(r.gauss(0, 9), r.gauss(0, 9), 0), seg=28, b=.0003) for q in range(17)]
b.box((.14, .14 * TG["poster5"][5] / TG["poster5"][4], .011), (CF + .16, 1.86, Z + .0055), m("paper"), rot=-90, b=.0004, col=(.86, .85, .82))
for q in range(3): tag(b, "poster5" if q else "n_yard", (CF + .16 + r.gauss(0, .003), 1.86 + r.gauss(0, .003), Z + .0122 + q * .0014), (-90, 0, -90 + r.gauss(0, 1.4) + 5 * q), w=.14, t=.0004)
S.obj(pk("glassc", 1)[0], (CF + .52, 4.20, Z), 40, 1., ue_col=0); BKX = mat4((CF + .20, 4.40, Z), (0, 0, -86)); S.put("ms_old_wicker_basket", (CF + .20, 4.40, Z), -86, 1.); C_ = mco("ms_old_wicker_basket"); C_ = C_[(np.abs(C_[:, 0]) < .052) & (C_[:, 1] < 0)]; BKF = float(C_[:, 1].min()); BKR = float(C_[C_[:, 1] < BKF + .035][:, 2].max()); print("BY basket front", round(BKF, 3), "rim", round(BKR, 3)); pile("k_apples", BKX @ Matrix.Translation((0, 0, .0003)), cut=(BKF, -.056, .056, BKR))
b.sheet(lambda a, e: (CF + .20 + .092 * e * math.cos(a * 6.2832), 4.40 + .092 * e * math.sin(a * 6.2832), Z + .0195), 16, 2, m("bookcloth"), (0, 0, .2, .2), col=(.28, .30, .26))
clipcard(b, "apple", BKX, BKF - .0015, BKR + .003, .10, 0, -5)
with b.at((CF + .33, 3.02, Z), 90 - 6): Q = lambda x, z: tuple(mat4((0, 0, .305), (-24, 0, 0)) @ Vector((x, .0186, z))); tag(b, "n_card", Q(.055, .035), (24, 0, 180), w=.135, curl=.004); tag(b, "n_sticky", Q(-.085, -.02), (24, 3, 180), w=.070, curl=.006); [b.box((.10, .002, .005), Q(x, -.085), g_, rot=(-24, 0, 0), b=.0005, col=(.015,) * 3) for x in (-.10, .10)]; cable(b, [(-.05, .21, .03), (-.08, .235, .008), (-.17, .245, .004), (-.25, .20, .004), (-.27, .05, .004), (-.30, -.12, .004), (-.285, -.27, .003), (-.28, -.30, -.04)], .0029); cable(b, [(.05, .21, .03), (.10, .235, .005), (.20, .232, .004), (.255, .15, .004), (.30, .08, .004), (.36, .05, .03)], .0023, (.45, .43, .39))
for q in range(5): tag(b, f"rcpt{q % 3}", (CF + .42 + r.gauss(0, .06), 3.60 + r.gauss(0, .05), Z + .003 + q * .002), (-90 + r.gauss(0, 5), r.gauss(0, 5), r.uniform(0, 360)), w=.055, curl=.010)
soil(b, .16, Z, foot=.12); S.add(b, "GROCER_counter_things"); S.add(JG, "GROCER_counter_jar_glass", ue_shadow=0)
# ---------------------------------------------------------------- candy rack in front of the counter: wire steps
b = B(); RA, RB = 2.55, 4.40; st = m("chrome"); WIRE = m("iron_grey"); RU = CF - .02
with b.at((RU, (RA + RB) / 2, 0), -90):
    L = RB - RA; [b.tube([(x, -.02, .0), (x, -.02, .86)], .006, WIRE, seg=6) for x in np.linspace(-L / 2, L / 2, 4)]; [b.tube([(x, -.02, .05), (x, -.30, .05), (x, -.30, .0)], .006, WIRE, seg=6) for x in np.linspace(-L / 2, L / 2, 4)]; [b.tube([(x, -.30, .05), (x, -.31, .079), (x, -.29, .259), (x, -.26, .439), (x, -.22, .619), (x, -.22, .682)], .0045, WIRE, seg=6) for x in (-L / 2, L / 2)]; zs = ((.12, .29), (.30, .27), (.48, .24), (.66, .20)); [b.tube([(x, -.018, z), (x, -.02 - d, z - .045), (x, -.02 - d, z + .022)], .0035, st, seg=6) for x in np.linspace(-L / 2, L / 2, 4) for z, d in zs]; [b.box((L, .0020, .032), (0, -.0243 - d, z + .008), g_, b=.0006, col=(.75, .75, .72)) for z, d in zs]; [SUP.append([tuple(mat4((RU, (RA + RB) / 2, 0), -90) @ Vector(p)) for p in ((-L / 2, -.02 - d, z - .0447), (L / 2, -.02 - d, z - .0447), (L / 2, -.02, z + .0003), (-L / 2, -.02, z + .0003))]) for z, d in zs]
    for z, d in zs: [b.tube([(-L / 2, -.02 - t * d, z - t * .045), (L / 2, -.02 - t * d, z - t * .045)], .0028, st, seg=5) for t in np.linspace(0, 1, 6)]; b.tube([(-L / 2, -.02 - d, z + .02), (L / 2, -.02 - d, z + .02)], .0035, st, seg=5); [ticket(b, r.choice(("bar0", "bar1", "bar2", "bar3", "bar4", "bar5") if z > .2 else ("candy1", "candy2", "candy3")), (x + r.gauss(0, .02), -.0268 - d, z + .008), (0, r.gauss(0, 1.5), 0), .046) for x in np.arange(-L / 2 + .1, L / 2, .15) if r.random() > .1]
X0 = mat4((RU, (RA + RB) / 2, 0), -90)
def onwire(k, i, x, y, z, d, tilt, yaw, back=0.):
    """a bag on the sloping wires of a step: lifted until its lowest point lies on them, pushed back until it is behind the front rail"""
    M_ = mat4((x, y, z), (tilt, 0, yaw)); me = pk(k, i)[0]; Q = bring._co(me).astype(float) @ np.array(M_)[:3, :3].T + np.array(M_)[:3, 3]; dy = -.02 - d + .010 + RG.uniform(0, .012) - Q[Q[:, 2] < z + .03][:, 1].min() + back; Q[:, 1] += dy; up = float((z + (Q[:, 1] + .02) * .045 / d + .0034 - Q[:, 2]).max()); top = Q[:, 2].max() + up
    S.obj(me, X=X0 @ Matrix.Translation((0, dy, up)) @ M_, ue_col=0); return top
for (z, d), ks in zip(zs, (["candy1", "candy3", "candy2", "candy1"], ["bar0", "bar1", "bar2", "bar3", "bar4", "bar5"], ["bar3", "bar5", "bar0", "bar2", "bar1", "bar4"], ["bar1", "bar4", "bar3", "bar5", "bar2", "bar0"])):
    x = -L / 2 + .02; i = 0
    while x < L / 2 - .07:
        k = ks[i % len(ks)]; i += 1; w, dd, h = size(k)
        if k[:3] != 'bar' and x + w > L / 2 - .010: break
        if k[:3] == "bar":
            n = r.choice((4, 5, 6)); 
            if x + n * h * 1.03 > L / 2 - .008: break
            with b.at(tuple(mat4((x + n * h / 2, -.02 - d / 2, z - .020)).translation), (9, 0, 0)): ship(b, None, n * h * 1.03 + .01, w + .016, .05, cutf=.55, col=r.uniform(.85, 1.)) if False else None
            for q in range(n):
                for u_ in range(r.choice((1, 2, 3, 3))): S.obj(pk(k, 0)[0], X=X0 @ mat4((x + (q + .5) * h * 1.03, -.02 - d / 2 - .01, z - .015 + u_ * dd * .62), (math.degrees(math.atan(.045 / d)), 0, 90 + r.gauss(0, 3))) @ mat4((0, -h / 2, dd * .5), (-90, 0, 0)), ue_col=0)      # print side up
            x += n * h * 1.03 + .018
        else: t0 = onwire(k, i, x + w / 2, -.13, z, d, -38, r.gauss(0, 3), .068); r.random() > .2 and onwire(k, i + 1, x + w / 2 + .004, -.20, z, d, -38, r.gauss(0, 4)); print("BY drops", k, round(t0, 3)); x += w * 1.02
S.add(b, "GROCER_candyrack"); stand(RU - .33, RA - .02, RU, RB + .02, .85)
# ---------------------------------------------------------------- behind the clerk: cupboards, shelves up to the ceiling with uneven bays
b = B(); BA, BB = 1.0, 5.0; BL = BB - BA
with b.at((u1, (BA + BB) / 2, 0), -90):      # local -y = into the room
    b.box((BL, .46, .03), (0, -.23, .885), TOPW, b=.004, col=(.8,) * 3); b.box((BL, .02, .10), (0, -.40, .05), WOODT, b=.002, col=(.3,) * 3)
    n = 6; w = BL / n
    for i in range(n):
        x = -BL / 2 + (i + .5) * w; k = r.uniform(.5, .75); g2 = CREAMP = sm("cupb", "#d8cfae"); b.box((w - .006, .020, .74), (x + r.gauss(0, .001), -.432 + r.gauss(0, .001), .49), g2, rot=(0, r.gauss(0, .25), 0), b=.003, col=(k,) * 3, edge=1.25, grain="z"); [b.box((.05, .006, .74), (x + s * (w / 2 - .03), -.445, .49), g2, b=.002, col=(k,) * 3, edge=1.2, grain="z") for s in (-1, 1)]; [b.box((w - .1, .006, .05), (x, -.445, z), g2, b=.002, col=(k,) * 3, edge=1.2) for z in (.145, .835)]; b.lathe([(0, .022), (.010, .020), (.013, .012), (.006, .004), (.007, 0)], m("brass"), loc=(x + (.18 if i % 2 else -.18), -.4415, .70), rot=(90, 0, 0), seg=14)
        shade_ = 0
    b.box((BL, .022, .76), (0, -.4125, .49), WOODT, b=.002, col=(.3,) * 3)      # carcass behind the doors
    ZB = [.90, 1.30, 1.62, 1.95, 2.28, 2.62]; ups = [-BL / 2 + .012, -.72, .55, BL / 2 - .012]
    [b.box((.022, .29, 1.95), (x, -.145, .90 + .975), WOODT, b=.002, grain="z", col=(r.uniform(.6, .85),) * 3) for x in ups]
    for i in range(int(BL / .14)): x = -BL / 2 + (i + .5) * .14; k = r.uniform(.45, .7); en = (i == 0) - (i == int(BL / .14) - 1); b.box((.1375 - .004 * abs(en), .012, 1.95), (x + .002 * en, -.0085, 1.875), sm("backb", "#cdbf98", rough_mul=1.), b=.002, col=(k, k * .97, k * .9), grain="z")
    EDG = {}
    for z in ZB[1:]:
        for a, c in zip(ups, ups[1:]): L = c - a - .022; dz = r.gauss(0, .006); sg = r.uniform(.001, .006); EDG[z, a] = (dz, sg, a + .011, L); b.sheet(lambda u_, e: (a + .011 + u_ * L, -.28 + .28 * e, z + dz - sg * math.sin(math.pi * u_)), 10, 1, WOODT, (0, 0, L, .28), col=(.75,) * 3); b.sheet(lambda u_, e: (a + .011 + (1 - u_) * L, -.28 + .28 * e, z + dz - .019 - sg * math.sin(math.pi * u_)), 10, 1, WOODT, (0, 0, L, .28), col=(.4,) * 3); b.sheet(lambda u_, e: (a + .011 + u_ * L, -.28, z + dz - .019 + .019 * e - sg * math.sin(math.pi * u_)), 10, 1, WOODT, (0, 0, L, .02), col=(.95,) * 3)
BAYS = [["mor_can*3 mor_dark*2", "cof_bag*4 cof_bag2*3"], ["tea_black*2 tea_green*2 tea_cham*1", "bulb*4 big_sand*2"], ["mint_tooth*2 cloud_tis2*2 mint_tooth*2", "honey*5 jam_o*3"], ["olive*5 vinegar*4", "soy*4 hot*6 syrup*3"], ["foil*2 cloud_tis*2", "towels*2 napk*2"], ["tp12*2 cloud_tis*2", "charcoal*1 dew_powder*4"]]
X = mat4((u1, (BA + BB) / 2, 0), -90)
for k, z in enumerate(ZB):
    for j, (a, c) in enumerate(zip(ups, ups[1:])):
        ks = board(("coffee tea", "spice jam", "house dish", "oil cond", "clean house", "nuts pop", "fish beans", "bake", "noodle pasta", "jam tea", "cond spice", "house bars", "paper")[(k * 3 + j) % 13], c - a); up = (ZB[k + 1] if k < 5 else 3.0) - z - .03
        if k == 0: continue
        tk_ = fill(X @ mat4(((a + c) / 2, 0, 0)), ks, c - a - .03, z + .004 if k == 5 else z + .001, up, .26, None, .95, 2, mass=1.01); dz, sg, a0, L0 = EDG[z, a]
        with b.at((u1, (BA + BB) / 2, 0), -90):      # price cards stuck to the wooden edge with a bit of tape, some long gone
            for x_, k_ in tk_:
                x_ += (a + c) / 2 + r.gauss(0, .008); z_ = z + dz - sg * math.sin(math.pi * min(1, max(0, (x_ - a0) / L0)))
                if r.random() < .72: ro_ = r.gauss(0, 2.2); ticket(b, k_, (x_, -.2816, z_ - .0135), (0, ro_, 0), .050); r.random() < .6 and (gx := r.gauss(0, .006), r.gauss(0, 5)) and [b.box(s_, (x_ + gx, y_, z_ + h_), g_, b=.0001, col=(.72, .66, .48)) for s_, y_, h_ in (((.013, .0004, .0042), -.2827, -.0016), ((.013, .0085, .0004), -.2780, .0005))]
# things on the back counter
Zb = .901
with b.at((u1, (BA + BB) / 2, 0), -90): tag(b, "n_lic", (1.12, -.0172, 1.12), (0, 1, 0), t=.001); tag(b, "n_smile", (-.10, -.2825, 1.565), (0, -1, 0), w=.20)
for k, (x, y), rz in (("radio", (-1.35, -.20), 8),): S.put(k, tuple(X @ Vector((x, y, Zb))), -90 + rz, 1.)
for k, x, y, z, rz in (("mor_can", -.50, -.10, 0, 20), ("mor_can", -.33, -.08, 0, -35), ("sugar", -.41, -.25, 0, 14), ("bulb", -.17, -.11, 0, 6), ("bulb", -.165, -.105, .118, -9), ("tea_black", -.17, -.25, 0, 38), ("hot", .05, -.16, 0, 0), ("mustard", .11, -.12, 0, 70), ("ketchup", .17, -.19, 0, -20), ("cloud_tis", .33, -.16, 0, 12), ("napk", -1.72, -.17, 0, 9), ("glassc", 1.22, -.13, 0, -60), ("dew_liq", 1.42, -.14, 0, 25), ("foil", 1.70, -.12, 0, 4), ("foil", 1.71, -.13, .055, -3), ("mor_dark", 1.86, -.30, 0, 80)):
    if z == .118: z = size("bulb")[2]
    if z == .055: z = size("foil")[2]
    S.obj(pk(k, r.randrange(3))[0], X=X @ mat4((x, y, Zb + z), (0, 0, rz)), ue_col=0)
b.lathe([(0, .002), (.036, 0), (.040, .004), (.041, .092), (.038, .092), (.037, .01), (0, .009)], m("ceramic_blue"), loc=tuple(X @ Vector((.10, -.33, Zb))), seg=72)
for i in range(9): tag(b, r.choice(("rcpt1", "rcpt2", "n_list", "rcpt0")), tuple(X @ Vector((-.86 + r.gauss(0, .05), -.30 + r.gauss(0, .03), Zb + .003 + i * .0025))), (-90 + r.gauss(0, 3), r.gauss(0, 3), r.uniform(0, 360)), w=r.choice((.055, .10)), curl=.006)
b.box((.23, .30, .035), tuple(X @ Vector((-.86, -.20, Zb + .018))), m("bookcloth"), rot=-90 + 8, b=.003, col=(.16, .05, .04)); b.box((.222, .292, .027), tuple(X @ Vector((-.862, -.205, Zb + .018))), m("pages"), rot=-90 + 8, b=.001)
for k, x, z, w in (("n_card", 1.75, .60, .16), ("n_help", -.42, .55, .17), ("n_supper", .50, .57, .19), ("poster5", -1.62, .52, .24)):
    if k in TG: tag(b, k, tuple(X @ Vector((x, -.4434, z))), (0, r.gauss(0, 2), -90), w=w, curl=.004, t=.001)
ship(b, "k4", .34, .26, .22, tuple(X @ Vector((.75, -.20, Zb))), -90 + 7, open=1.); soil(b, .30, 0, foot=.4); S.add(b, "GROCER_backwall"); stand(u1 - .47, BA, u1, BB, 2.9)
# stool with a cardigan thrown over, bin, mat
S.put("stool_metal", (11.35, 2.85, 0), 30, 1.); b = B(); cg = B(); _c = np.concatenate([bring._co(q) for q in bring.get("stool_metal")]); _c = _c - (*(_c.max(0) + _c.min(0))[:2] / 2, _c[:, 2].min()); _r = np.hypot(_c[:, 0], _c[:, 1]); hs = float(_c[:, 2].max()); print("BY stool", round(hs, 3), [round(float(_c[(_r > q) & (_r <= q + .03), 2].max(initial=0)), 3) for q in np.arange(0, .24, .03)]); KN = dye("fabric", "knit2", "#56616e", size=.10, rough_mul=1.)
CL_ = drape("cardigan", .66, .50, 52, 40, [(0, 0, .172, hs)], hs, shift=(.05, -.03), rot=24); _t = CL_.reshape(-1, 3); _t = _t[np.hypot(_t[:, 0], _t[:, 1]) < .12][:, 2]; print("BY cardigan over the seat", round(float(_t.min() - hs) * 1000), "mm"); CL_ = CL_ - (0, 0, float(_t.min()) - hs + .0005); cg.sheet(lambda a, e: tuple(CL_[int(round(e * 40)), int(round(a * 52))]), 52, 40, KN, (0, 0, .66, .50), two=.005, loc=(11.35, 2.85, .004))
b.box((.62, 1.7, .012), (11.0, 3.0, .006), m("bookcloth"), b=.004, col=(.022, .022, .024)); S.add(cg, "GROCER_cardigan_t"); S.add(b, "GROCER_clerkmat"); S.put("ms_trash_can2", (10.85, 4.35, 0), 10, .95); stand(11.1, 2.6, 11.6, 3.1, .75)
# carrier bags hanging at the end of the counter
b = B(); PB = sm("carrier", "#e9e9e4", "plastic", rough_mul=.9)
for i in range(16): y = -.012 - i * .0045; s_ = r.uniform(0, 6); b.sheet(lambda a, e: ((a - .5) * (.29 - .05 * e * (abs(a - .5) * 2)), y - .012 * math.sin(a * 5 + s_) * (1 - e) - .006 * math.sin(a * 23 + e * 7 + s_), .30 + .46 * e - (.09 * (math.sin(min(max((a - .27) / .46, 0), 1) * math.pi) ** .6) if .27 < a < .73 else 0) * max(0, (e - .8) / .2)), 18, 8, PB, (0, 0, .3, .5), two=.0004, loc=(CF + .31, CA - .02, 0), col=(r.uniform(.8, 1.),) * 3)
b.tube([(CF + .20, CA - .02, .765), (CF + .20, CA - .12, .765), (CF + .20, CA - .125, .80)], .003, m("steel"), seg=6); b.tube([(CF + .42, CA - .02, .765), (CF + .42, CA - .12, .765), (CF + .42, CA - .125, .80)], .003, m("steel"), seg=6); S.add(b, "GROCER_carriers")
