"""layout.py STORE|HOME: what happened to this piece of street in fifty years. C:/Python314/python.exe layout.py STORE -> layout_STORE.json (metres: u along the street from the patch's start, v = offset, + = left of the stations: STORE south side, HOME house side)
paint.py draws the maps from it, hgeo.py builds the geometry from it"""
import sys, os, json, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H)); from shapes import *; H = os.path.dirname(os.path.abspath(__file__))
P = sys.argv[1]; S0, KEY, SEED = dict(STORE=(358., MAIN, 5), HOME=(178., "thru", 9))[P]; L, HW, BACK, VE = 44., *(float(lims(KEY, S0)[i]) for i in (0, 2, 1)); r = np.random.default_rng(SEED); U_ = r.uniform; o = dict(patch=P, s0=S0, key=KEY, L=L, hw=HW, back=BACK, verge_end=VE)
def uv(x, y): s, v = plan.where(LINE[KEY], x, y); return float(s) - S0, float(v)
o["lows"] = [dict(u=q[0], side=1 if q[1] > 0 else -1, hw=l["hw"], L=l["L"], what=l["what"]) for l in LOWS for q in [uv(*l["p"])] if -4 < q[0] < L + 4 and abs(abs(q[1]) - HW) < .5]
o["drains"] = [dict(u=q[0], side=1 if q[1] > 0 else -1) for d in drain_spots() for q in [uv(d[0], d[1])] if 0 < q[0] < L and abs(q[1]) < HW + 1]
X = lambda x: uv(x, -283.4 if P == "STORE" else -23.25)[0]                    # u at a film x
def wob(a, b, amp=.01, h=.05, keep=True):
    """a sawn or shovelled edge from a to b that is not quite straight"""
    a, b = np.array(a, float), np.array(b, float); n = max(2, int(math.dist(a, b) / h)); t = np.linspace(0, 1, n + 1); w = np.convolve(r.normal(0, 1, n + 9), np.ones(5) / 5, "same")[4:4 + n + 1] * amp * np.sin(np.pi * t) ** .3 + r.normal(0, amp * .25, n + 1); d = (b - a) / math.dist(a, b); return a + (b - a) * t[:, None] + np.array([-d[1], d[0]]) * w[:, None]
def poly(c, amp=.01): return np.concatenate([wob(c[i], c[(i + 1) % len(c)], amp)[:-1] for i in range(len(c))])
STAMP, FLAGS = [], False
def crack(a, b, rough=.10, w=.004, h=.012, br=0., lvl=0):
    """fractal crack from a to b: list of (points, width at each point)"""
    a, b = np.array(a, float), np.array(b, float); D = math.dist(a, b); n = max(5, int(math.log2(max(D / h, 4)))); y = np.zeros(2 ** n + 1); amp = 1.7 * rough * D ** .72
    for k in range(n): st = 2 ** (n - k); y[st // 2::st] = (y[:-1:st] + y[st::st]) / 2 + r.normal(0, amp * .5 ** (k * .78) * .36, 2 ** k)
    t = np.linspace(0, 1, len(y)); d = (b - a) / max(D, 1e-6); Q = a + (b - a) * t[:, None] + np.array([-d[1], d[0]]) * y[:, None]; g = np.interp(t, np.linspace(0, 1, 9), U_(.45, 1.5, 9)) * np.where(r.random(len(y)) < .05, U_(1.5, 2.6, len(y)), 1); g = np.convolve(g, [.25, .5, .25], "same"); W = w * g * np.clip(np.minimum(t, 1 - t) * 9 + .25, 0, 1); O = [(Q, W)]
    if br and lvl < 2:
        for i in np.where(r.random(len(y)) < br * h)[0]: an = math.atan2(d[1], d[0]) + r.choice((-1, 1)) * U_(.5, 1.3); l = U_(.15, .8) * (1 - .4 * lvl); sub = crack(Q[i], Q[i] + np.array([math.cos(an), math.sin(an)]) * l, min(rough * 1.35, .085), w * .55, h, br, lvl + 1); (lvl == 0 and not FLAGS) and STAMP.append((*map(float, Q[i]), float(an), float(l), float(math.atan2(d[1], d[0])))); O += sub if FLAGS else []      # side cracks of the road are scanned ones, see paint.py
    return O
J = lambda C: [dict(p=np.round(q, 4).tolist(), w=np.round(w, 5).tolist()) for q, w in C]
CR, SEAL, PA, TARP, ALLI, OIL, SKID, BLOB = [], [], [], [], [], [], [], []
if P == "STORE":
    g = X(118.)                                                              # the grocer's door
    # water main trench along the street (older, sunk), its branch to the grocer, a young patch with a tar band
    PA += [dict(p=poly([(4., 1.86), (33.5, 1.93), (33.5, 2.66), (4., 2.60)], .010), dz=-.007, age=.55, tar=.0, name="main"), dict(p=poly([(g + 5.0, 2.60), (g + 5.65, 2.60), (g + 5.72, 4.86), (g + 5.06, 4.86)], .010), dz=-.010, age=.7, tar=.0, name="branch"), dict(p=poly([(g - 4.6, .62), (g - 1.55, .56), (g - 1.50, 1.86), (g - 4.55, 1.90)], .008), dz=.004, age=.05, tar=.05, name="young"), dict(p=poly([(34.6, -3.9), (36.4, -3.95), (36.45, -2.2), (34.65, -2.15)], .01), dz=.005, age=.3, tar=.045, name="square"), dict(p=poly([(9.2, -1.75), (10.15, -1.7), (10.1, -.5), (9.15, -.55)], .02), dz=.003, age=.4, tar=.0, name="small")]
    for u_, seal in ((1.6, 0), (7.9, 1), (14.7, 1), (21.6, 0), (27.4, 1), (31.2, 0), (38.8, 1), (42.7, 0)): (SEAL if seal else CR).extend(crack((u_ + U_(-.3, .3), -4.86), (u_ + U_(-.4, .4), 4.86), .055, .005 if seal else .0105, br=0 if seal else 1.0))
    for a, b, v, w in ((0, 17, .02, .008), (17.6, 30, -.03, .007), (31, 44, .03, .009)): CR += crack((a, v), (b, v + U_(-.04, .04)), .010, w, br=.25)                                            # the paver's middle seam
    for a, b, v, s in ((0, 12.6, 3.02, 1), (13, 26, 2.96, 0), (27, 44, 3.0, 1), (0, 21, -3.0, 0), (22, 44, -2.95, 1)): (SEAL if s else CR).extend(crack((a, v), (b, v), .012, .005 if s else .009, br=0 if s else .6))
    ALLI = [dict(c=(X(114.) + .2, 4.25), r=(2.1, .72), cell=.135), dict(c=(33.9, 2.95), r=(1.5, .55), cell=.12), dict(c=(12.9, -4.35), r=(1.9, .55), cell=.14), dict(c=(24.4, -1.0), r=(1.2, .42), cell=.11)]; BLOB = [dict(c=(X(114.) + 1.4, 3.75), r=(.42, .27)), dict(c=(24.9, -.72), r=(.34, .25)), dict(c=(12.2, -4.2), r=(.5, .28))]
    o["paint"] = [dict(k="y", a=(0, v), b=(L, v), w=.105) for v in (-.115, .115)]
    seen = set()
    for kind, q in PAINT:
        if kind != "white": continue
        c = np.array([uv(*p) for p in q])
        if -1 < c[:, 0].min() and c[:, 0].max() < L + 1: i = tuple(np.round(c.mean(0), 1)); seen.add(i) or o["paint"].append((lambda c: dict(k="w", a=((c[0, 0] + c[3, 0]) / 2, (c[0, 1] + c[3, 1]) / 2), b=((c[1, 0] + c[2, 0]) / 2, (c[1, 1] + c[2, 1]) / 2), w=math.dist(c[0], c[3])))(c if math.dist(c[0], c[1]) > math.dist(c[1], c[2]) else np.roll(c, -1, 0)))
    bays = [(b[1] - S0, b[2]) for b in BAYS if S0 - 4 < b[1] < S0 + L + 4]
    for u_, v_ in bays:                                                      # under every parked engine: the drips of decades, both ways round
        for k in range(26): e = r.choice((-1.35, 1.35)); OIL.append((u_ + e + r.normal(0, .26), v_ - .02 * np.sign(v_) + r.normal(0, .13), abs(r.normal(.012, .035)) + .008, U_(.25, .9)))
    for k in range(90): OIL.append((U_(0, L), r.choice((-1.62, 1.6)) + r.normal(0, .17), abs(r.normal(0, .03)) + .008, U_(.2, .7)))
    for u_, v_, l_ in ((g - 7, 1.25, 5.), (g + 9, -1.1, 6.5), (g + 9.1, -2.55, 5.8)): SKID.append(dict(a=(u_, v_), b=(u_ + l_, v_ + U_(-.15, .15)), w=.17))
    o["manholes"] = [dict(u=g + 3.1, v=-1.55, r=.33), dict(u=X(131.), v=1.30, r=.33)]; o["valves"] = [dict(u=g + 4.6, v=2.25, r=.085), dict(u=g + 5.36, v=4.35, r=.075), dict(u=30.6, v=2.3, r=.085)]
    o["wheel"] = [(-2.42, .30), (-.92, .28), (.92, .28), (2.40, .30)]; o["oilband"] = [-1.65, 1.65]
    # locator marks of the gas company: sprayed arrows and dashes, half worn off
    o["spray"] = [dict(k="y2", a=(g + 1.2 + .9 * i, 3.55 + .06 * math.sin(i * 2)), b=(g + 1.55 + .9 * i, 3.53 + .05 * math.sin(i * 3)), w=.045) for i in range(6)] + [dict(k="b", a=(g + 4.7, 5.62), b=(g + 4.95, 5.95), w=.035), dict(k="b", a=(g + 4.95, 5.95), b=(g + 5.2, 5.62), w=.035)]
else:
    PA += [dict(p=poly([(23.9, -.55), (25.4, -.6), (25.45, 3.33), (23.95, 3.33)], .014), dz=-.009, age=.45, tar=.05, name="service"), dict(p=poly([(12.2, -2.7), (15.1, -2.65), (15.05, -1.1), (12.25, -1.15)], .012), dz=.006, age=.12, tar=.045, name="young"), dict(p=poly([(30.8, .35), (39.4, .25), (39.4, 1.05), (30.8, 1.15)], .012), dz=-.006, age=.6, tar=.0, name="long"), dict(p=poly([(4.5, .9), (5.6, .85), (5.65, 2.2), (4.55, 2.25)], .02), dz=.003, age=.5, tar=.0, name="old")]
    for u_, seal in ((2.4, 1), (9.3, 0), (17.6, 1), (21.2, 0), (28.6, 1), (35.6, 0), (41.7, 1)): (SEAL if seal else CR).extend(crack((u_ + U_(-.4, .4), -3.31), (u_ + U_(-.5, .5), 3.31), .085, .006 if seal else .008, br=0 if seal else 1.))
    for a, b, v, w in ((0, 13, .05, .007), (13.8, 23.8, -.04, .006), (26, 44, .02, .008)): CR += crack((a, v), (b, v + U_(-.08, .08)), .020, w, br=.5)
    SEAL += crack((5.8, 1.7), (17.9, 2.25), .06, .006) + crack((28.4, -1.7), (40.9, -1.35), .06, .006)
    CR += crack((25.6, 2.55), (34.8, 2.7), .05, .007, br=.8) + crack((15.3, -2.2), (27.9, -2.55), .05, .006, br=.8)
    ALLI = [dict(c=(19.4, 2.72), r=(2.4, .60), cell=.14), dict(c=(33.4, -2.62), r=(2.2, .66), cell=.13), dict(c=(8.3, -2.8), r=(1.4, .5), cell=.15), dict(c=(40.6, 2.7), r=(1.6, .5), cell=.13)]; BLOB = [dict(c=(18.5, 2.55), r=(.46, .30)), dict(c=(34.3, -2.5), r=(.40, .30)), dict(c=(9.6, .12), r=(.33, .22))]
    o["paint"] = []; o["spray"] = [dict(k="b", a=(24.2 + .5 * i, 3.0 - .75 * i), b=(24.42 + .5 * i, 2.7 - .75 * i), w=.04) for i in range(3)]
    for u_, v_ in ((14.2, 2.7), (31.5, 2.7), (27.5, -2.7), (37.6, -2.7)):
        for k in range(18): OIL.append((u_ + r.normal(0, .28), v_ + r.normal(0, .16), abs(r.normal(.01, .03)) + .008, U_(.25, .8)))
    for k in range(50): OIL.append((U_(0, L), r.choice((-1.75, 1.75)) + r.normal(0, .25), abs(r.normal(0, .025)) + .008, U_(.2, .6)))
    o["manholes"] = [dict(u=20.7, v=-.35, r=.33)]; o["valves"] = [dict(u=24.7, v=-.25, r=.085), dict(u=24.65, v=2.95, r=.075)]; o["wheel"] = [(-2.5, .36), (-1.0, .34), (1.0, .34), (2.5, .36)]; o["oilband"] = [-1.75, 1.75]
# ---------- pavement flags: (u0, u1, v0, v1), own tone, finish, tilt. Rows of the same pour share a tone
FL = []; pitch, rows = (1.60, 2) if P == "STORE" else (1.52, 1); fr, bk = (HW + .165, BACK) if P == "STORE" else (VE, BACK)
for m in (1, -1):
    u_ = -.6 + U_(0, .4); pour = 0; n = 0
    while u_ < L + .5:
        e = u_ + pitch * U_(.985, 1.015)
        if n % 6 == 0: pour = r.normal(0, .075); wm = r.normal(0, .02)
        for i in range(rows):
            a, b = fr + (bk - fr) * i / rows, fr + (bk - fr) * (i + 1) / rows; new = r.random() < (.06 if P == "STORE" else .09); heave = r.random() < (.03 if P == "STORE" else .10); FL.append(dict(u=(round(u_, 4), round(e, 4)), v=(round(a, 4), round(b, 4)), side=m, tone=float(np.clip(.5 + pour + r.normal(0, .075) + .16 * new, .1, .95)), warm=float(wm + r.normal(0, .01)), new=int(new), broom=int(r.random() < .85), tilt=(r.normal(0, .0028, 2) * (3.6 if heave else 1)).tolist(), h=float(.010 + r.normal(0, .0022) + .012 * heave)))
        u_ = e; n += 1
o["flags"] = FL; FC = []
for f in FL:                                                                  # cracks through flags: corner breaks and middles
    if f["new"] or r.random() > (.30 if P == "STORE" else .40): continue
    a, b = f["u"]; c, d = f["v"]; m = f["side"]; t = r.random()
    if t < .35: k = U_(.2, .45); q = ((a, m * (c + (d - c) * k)), (a + (b - a) * U_(.25, .5), m * c)) if r.random() < .5 else ((b, m * (d - (d - c) * k)), (b - (b - a) * U_(.25, .5), m * d))
    elif t < .85: q = ((a + (b - a) * U_(.3, .7), m * c), (a + (b - a) * U_(.3, .7), m * d))
    else: q = ((a, m * (c + (d - c) * U_(.3, .7))), (b, m * (c + (d - c) * U_(.3, .7))))
    FLAGS = True; FC += crack(*q, .07, .0062, br=.8)
o["flag_cracks"] = J(FC); GUM = []
if P == "STORE":                                                              # gum: old black spots, dense at the door and the bench, thin elsewhere
    for m, dens in ((1, 3.6), (-1, 2.2)):
        for k in range(int(dens * L * (BACK - HW))): v_ = HW + .2 + (BACK - HW - .3) * r.beta(1.6, 1.5); GUM.append((U_(0, L), m * v_, U_(.009, .021), U_(.35, 1.)))
    for k in range(120): GUM.append((g + r.normal(0, 1.5), BACK - abs(r.normal(.2, .9)) - .1, U_(.009, .023), U_(.4, 1.)))
else:
    for k in range(30): GUM.append((U_(0, L), r.choice((-1, 1)) * U_(VE + .1, BACK - .1), U_(.008, .017), U_(.3, .8)))
o["gum"] = [q for q in GUM if HW < abs(q[1]) < BACK]
# ---------- kerb: joints every 3 m, chips on the nose, rust and rubber where wheels touch
KB = {}
for m in (1, -1):
    j = np.arange(U_(.5, 2.5), L, 3.05); j = j + r.normal(0, .02, len(j)); n = 84 if P == "STORE" else 64; ch = [dict(u=float(U_(0, L) if k % 3 else np.clip(r.choice(j) + r.choice((-1, 1)) * U_(.0, .07), 0, L)), l=float(abs(r.normal(.02, .05)) + .012), d=float(U_(.005, .027))) for k in range(n)]; sc = []
    for k in range(40 if P == "STORE" else 14): sc.append(dict(u=float(U_(0, L)), l=float(U_(.25, 1.5)), h=float(U_(.35, .9)), rust=float(r.random() < .45), a=float(U_(.3, 1.))))
    KB[str(m)] = dict(joints=j.tolist(), tone=r.uniform(.36, .62, len(j) + 1).tolist(), chips=ch, scuffs=sc, cracks=[float(U_(0, L)) for _ in range(6)])
o["kerb"] = KB; o["net"] = [dict(cell=2.7, w=.0055, keep=.12)] if P == "STORE" else [dict(cell=1.9, w=.0085, keep=.38), dict(cell=.62, w=.0045, keep=-.32)]; o.update(stamps=STAMP, cracks=J(CR), seals=J(SEAL), patches=[dict(q, p=np.round(q["p"], 4).tolist()) for q in PA], alli=ALLI, oil=[tuple(map(float, q)) for q in OIL], skid=SKID, blobs=BLOB)
o["yellow"] = [(1, X(111.9) - 4.8, X(111.9) + 4.6), (1, 37.4, 44.)] if P == "STORE" else []      # no stopping: painted kerb, half worn off
json.dump(o, open(f"{H}/layout_{P}.json", "w"), default=float); print(P, "hw", HW, "back", BACK, "ve", VE, "lows", o["lows"], "drains", o["drains"], "flags", len(FL), "cracks", len(CR), len(SEAL), "paint", len(o["paint"]), "gum", len(o["gum"]))
