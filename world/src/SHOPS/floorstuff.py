# part of store.py: window displays, stacks by the door, unpacked cartons, tools, small litter
b = B()
def tray(key, nx, ny, X, nz=1, col=1.):
    """shrink tray: cardboard tray with goods standing in it"""
    w, d, h = size(key); W_, D_ = nx * w * 1.01 + .012, ny * d * 1.01 + .012; b.T.append(np4(X)); ship(b, None, W_, D_, .07, cutf=.85, col=col); b.T.pop()
    for i in range(nx):
        for j in range(ny): S.obj(pk(key, r.randrange(6))[0], X=X @ mat4(((i + .5 - nx / 2) * w * 1.01, (j + .5 - ny / 2) * d * 1.01, .005), (0, 0, r.gauss(0, 5) if J[key]["kind"] != "box" else 0)), ue_col=0)
    return W_, D_, h
# window boards: painted boards behind the glass, 50 cm high, cluttered; goods face the street
def wboard(x0, x1, z=.50, d=.62):
    n = 4; [b.box((x1 - x0, d / n - .003, .022), ((x0 + x1) / 2, v0 + (i + .5) * d / n, z - .011), GREEN, b=.003, col=tuple(q * r.uniform(.8, 1.1) for q in (.30, .38, .30)), edge=1.7) for i in range(n)]; k = int((x1 - x0) / .11); [b.box(((x1 - x0) / k - .003, .016, z - .03), (x0 + (i + .5) * (x1 - x0) / k, v0 + d - .010, (z - .03) / 2), GREEN, b=.003, col=tuple(q * r.uniform(.8, 1.1) for q in (.26, .34, .26)), edge=1.6, grain="z") for i in range(k)]
    b.box((x1 - x0, .04, .05), ((x0 + x1) / 2, v0 + d - .038, z - .046), BOARD, b=.002, col=(.4,) * 3); [b.box((.04, d - .06, .05), (x0 + .03 + i * (x1 - x0 - .06) / 4, v0 + d / 2 - .02, z - .046), BOARD, b=.002, col=(.4,) * 3) for i in range(5)]
    stand(x0, v0, x1, v0 + d, 1.2)
wboard(.36, 5.70); wboard(8.80, 12.70)
def win(x, y, key, n, rows, up=1, face=0, rz=0.):
    w, d, h = size(key); 
    for q in range(up):
        for i in range(n - (q if up > 1 and rows == 1 else 0)):
            for j in range(rows):
                if q == up - 1 and r.random() < .22 and up > 1: continue
                S.obj(pk(key, r.randrange(6))[0], X=mat4((x + (i + .5 * (q if rows == 1 else 0)) * w * 1.03, v0 + y + j * d * 1.05, .501 + q * h), (0, 0, face + rz + r.gauss(0, 4))), ue_col=0)
win(.55, .22, "dew_powder", 4, 1, 3); win(1.55, .24, "soda_cola", 5, 2, 1); win(1.55, .48, "soda_orange", 5, 1, 1); win(2.35, .20, "towels", 2, 1, 2); win(3.05, .22, "hon_flakes", 3, 1, 2); win(3.75, .24, "tp12", 2, 1, 2); win(4.55, .20, "lum_kidney", 5, 2, 3); win(4.98, .22, "cof_bag", 3, 1, 1)
for k, x, y in (("ms_pumpkin3", 5.55, .22), ("ms_pumpkin2", 5.53, .50), ("ms_pumpkin", 2.95, .48)): S.put(k, (x, v0 + y, .50), r.uniform(0, 360), .95)
win(8.95, .24, "charcoal", 1, 1); win(9.45, .20, "suds_b", 5, 2, 1); win(9.95, .22, "tp12", 3, 1, 2); win(11.05, .22, "dew_liq", 3, 1, 1); win(11.85, .24, "mor_can", 4, 1, 2)
for i in range(5): S.put(("plant_a", "plant_b", "plant_c")[i % 3], (11.0 + i * .33, v0 + .47, .4917), r.uniform(0, 360), .55) if i % 2 == 0 and "plant_a" in bring.M else None
# paper signs taped inside the panes, painted side to the street; posters below; hours by the door
SG = v0 - .055
for k, x, z, w in (("w0", .93, 2.12, .80), ("w1", 1.75, 2.20, .74), ("w3", 10.15, 2.14, .82), ("w5", 4.41, 2.19, .70), ("w2", 5.18, 2.12, .70), ("w7", 9.24, 2.15, .80), ("w6", 12.12, 2.18, .68)): SG = glass_v(x, z, w, w * TG[k][5] / TG[k][4]) + .0012; paper_(b, k, (x, SG, z), (0, r.gauss(0, 1.3), 0), w, .012); [tape_(b, (x + s * (w / 2 - .02), SG + .003, z + t * w * .32), 0, 45 * s * t) if False else b.box((.055, .0032, .017), (x + s * (w / 2 - .012), SG + .0062, z + t * (w * TG[k][5] / TG[k][4] / 2 - .015)), g_, rot=(0, 45 * s * t + r.gauss(0, 9), 0), b=.0004, col=(.75, .70, .55)) for s in (-1, 1) for t in (-1, 1)]
for k, x, z, w in (("poster0", .78, 1.42, .40), ("poster2", 5.42, 1.40, .38), ("poster3", 12.30, 1.45, .40), ("n_supper", 9.02, 1.50, .21), ("n_cat", 9.27, 1.47, .21), ("n_yard", 9.10, 1.17, .20)): paper_(b, k, (x, glass_v(x, z, w, w * TG[k][5] / TG[k][4]) + .0012, z), (0, r.gauss(0, 1.2), 0), w, .008)
S.add(b, "GROCER_window"); b = B()
# soda and water stacks left of the door, in front of the shelves
def shrink_(w, d, h):
    """shrink film round a tray of tins: tight over the rims, wrinkled at the edges, an oval hole left open at both ends"""
    b = B(); q = random.Random(8); ph = [q.uniform(0, 6) for _ in range(6)]; rr = .012; U = 2 * (d + h)
    def ring(e):      # once round the section (y, z), starting under the front
        s_ = (e % 1) * U; y, z, ny, nz = (-d / 2 + s_, 0, 0, -1) if s_ < d else (d / 2, s_ - d, 1, 0) if s_ < d + h else (d / 2 - (s_ - d - h), h, 0, 1) if s_ < 2 * d + h else (-d / 2, h - (s_ - 2 * d - h), -1, 0); return y, z, ny, nz
    def f(a, e): y, z, ny, nz = ring(e); y = math.copysign(min(abs(y), d / 2), y); x = (a - .5) * w; k = min(a, 1 - a) * w; cr = .0016 * math.sin(e * U * 420 + ph[0] + 3 * math.sin(x * 40)) * math.exp(-k / .030) + .0009 * math.sin(x * 95 + 2 * math.sin(e * 30 + ph[1])) * (1 if nz > 0 else .5); sag = -.0022 * (.5 + .5 * math.cos(x / .066 * 2 * math.pi)) * (nz > 0) * (.5 + .5 * math.cos(y / .066 * 2 * math.pi)); return (x, y + ny * (.0036 + cr), z + nz * (.0036 + cr) + sag)
    b.sheet(f, 60, 112, clear(), (0, 0, w, U))
    for sg in (-1, 1):
        def g_(a, e): y, z, ny, nz = ring(a if sg > 0 else 1 - a); k = 1 - .48 * e; wv = .0024 * math.sin(a * 190 + ph[3]) * math.sin(e * 3.1); return (sg * (w / 2 + .0036 + .004 * math.sin(e * 1.6) + wv), y * k, h / 2 + (z - h / 2) * k)
        b.sheet(g_, 96, 6, clear(), (0, 0, U, .05))
    return b.mesh("pk_shrink")
SHR = {}
def shrink(key, nx, ny, X):
    w, d, h = size(key); q = (round(nx * w * 1.01 + .016, 3), round(ny * d * 1.01 + .016, 3), round(h + .008, 3)); SHR.get(q) or SHR.__setitem__(q, shrink_(*q)); S.obj(SHR[q], X=X, ue_col=0)
for q in range(5):
    for i in range(3):
        if q == 4 and i != 1: continue
        X = mat4((3.36 + i * .43 + r.gauss(0, .006), 1.42 + r.gauss(0, .008), .003 + q * .127), (0, 0, r.gauss(0, 1.5))); k = ("sod_cola", "sod_orange", "sod_lemon")[i]; tray(k, 6, 4, X); shrink(k, 6, 4, X)
stand(3.13, 1.24, 4.46, 1.60, .7)
for i in range(4): S.obj(pk("charcoal" if i < 2 else "rusty_dry", i)[0], X=mat4((4.98 + r.gauss(0, .02), 1.34 + r.gauss(0, .02), .10 + i * .165), (0, 0, 90 + r.gauss(0, 4))) @ mat4((0, .30, 0), (90, 0, 0)), ue_col=0)
for i in range(3): S.obj(pk("rusty_dry", i)[0], X=mat4((5.42 + r.gauss(0, .01), 1.18 + i * .17, .0), (-10, 0, r.gauss(0, 5))), ue_col=0)
stand(4.66, 1.0, 5.62, 1.62, .75)
def basket(z, X, c):      # plastic shopping baskets, nested
    with b.at(tuple(X.translation)): 
        for i in range(9): a = i / 8; b.box((.40 * (1 - .10 * (1 - a)), .003, .012), (0, -.135 * (1 - .10 * (1 - a)), z + .02 + a * .19), g_, b=.001, col=c); b.box((.40 * (1 - .10 * (1 - a)), .003, .012), (0, .135 * (1 - .10 * (1 - a)), z + .02 + a * .19), g_, b=.001, col=c); [b.box((.003, .27 * (1 - .1 * (1 - a)), .012), (s * .20 * (1 - .10 * (1 - a)), 0, z + .02 + a * .19), g_, b=.001, col=c) for s in (-1, 1)]
        [b.box((.012, .004, .20), (x, s * .13, z + .115), g_, b=.001, col=c, rot=(-4 * s, 0, 0)) for x in np.linspace(-.18, .18, 9) for s in (-1, 1)]; b.box((.362, .246, .004), (0, 0, z + .014), g_, b=.001, col=c); b.box((.425, .295, .012), (0, 0, z + .222), g_, b=.004, col=c) if False else [b.box((.425, .016, .014), (0, s * .142, z + .222), g_, b=.004, col=c) for s in (-1, 1)]; [b.box((.016, .295, .014), (s * .207, 0, z + .222), g_, b=.004, col=c) for s in (-1, 1)]; [b.tube([(-.20, s * .02, z + .232), (-.10, s * (.03 + .03), z + .238), (.10, s * .06, z + .238), (.20, s * .02, z + .232)], .004, m("steel"), seg=6) for s in (-1, 1)]
for i in range(6): basket(-.0118 + i * .0620, mat4((6.12 + r.gauss(0, .0015), 1.90 + r.gauss(0, .0008), .0)), tuple(q * r.uniform(.8, 1.05) for q in (.42, .035, .03)))
stand(5.90, 1.74, 6.34, 2.06, .55)
# newspapers on a low rack right of the door
for i in range(3): b.box((.42, .30, .014), (8.28, 1.52, .12 + i * .20), m("pine"), b=.002, col=(.6,) * 3); papers(b, 8.28, 1.52, .1275 + i * .20, r.gauss(0, 3), (13, 6, 15)[i], ("news1", "news0", "news0")[i])
[b.box((.02, .30, .62), (8.28 + s * .22, 1.52, .31), m("pine"), b=.002, col=(.5,) * 3, grain="z") for s in (-1, 1)]; stand(8.05, 1.36, 8.52, 1.68, .65)
# cartons just delivered: hand truck, one open on the floor with tins in it, flattened ones against the shelf, knife, step ladder
S.put("hand_truck", (11.55, 9.55, 0), 200, 1.) ; 
zc = .002
for i in range(4): zc += carton(.44, .36, .28, (12.35 + r.gauss(0, .010), 8.45, zc), -90 + r.gauss(0, 4))[2] + .001
zc = .002
for i in range(3): zc += carton(.46, .37, (.30, .30, .22)[i], (12.38, 9.05 + r.gauss(0, .012), zc), -90 + r.gauss(0, 5))[2] + .001
stand(12.1, 8.2, u1, 9.3, 1.1)
OX, OY = 7.03, 7.55; ship(b, "k0", .42, .255, .235, (OX, OY, .002), 90 + 4, open=1.)
for i in range(5):
    for j in range(3):
        for q in range(2):
            if q and (i + j * 2) % 3 != 0: continue
            S.obj(pk("lum_pinto", r.randrange(6))[0], X=mat4((OX, OY, .008 + q * .1105), (0, 0, 94)) @ mat4(((i - 2) * .077, (j - 1) * .077, 0), (0, 0, r.uniform(0, 360))), ue_col=0)
for i in range(3): S.obj(pk("lum_black", i)[0], X=mat4((OX + .02 + i * .085, OY + .36 + r.gauss(0, .03), 0), (0, 0, r.uniform(0, 360))), ue_col=0)
stand(6.70, 7.33, 6.98, 7.77, 1.0)
for i in range(5): b.box((.72 + r.uniform(-.1, .1), .005, .62 + r.uniform(-.08, .08)), (10.95 + r.gauss(0, .03), PV - .03 - i * .011, .33), T_, rot=(-4 - i * .5, r.gauss(0, 2), 0), b=.001, uv=None, col=(.9,) * 3) if False else b.sheet(lambda a, e: ((a - .5) * (.72 - i * .03), .012 * math.sin(a * 4 + i) - e * .06 - i * .012, e * (.66 - i * .03)), 6, 4, T_, TT("kraft" if i % 2 else f"k{i}"), two=.004, loc=(10.95 + r.gauss(0, .04), PV - .02, .003), rot=r.gauss(0, 2), col=(.9,) * 3)
S.put("ladder_step", (2.30, PV - .53, 0), 80, 1.); S.put("broom", (1.22, PV - .10, 0), (6, 0, 15), 1.); S.put("ms_industrial_construction_bucket_paint_plastic_worn_02", (1.20, 9.75, 0), 40, 1.); [S.put("ms_plastic_crate5", (.62 + r.gauss(0, .003), 9.25, .0005 + q * .2572), 90 + r.gauss(0, .6) + 180 * (q % 2), 1.) for q in range(3)]; [bars(mat4((.62, 9.25, .0005 + q * .2572), (0, 0, 90))) for q in range(2)]; S.put("ms_plastic_crate3", (.62, 9.80, 0), 8, 1.); S.put("ms_plastic_crate2", (.62, 9.80, .268), 4, 1.)
stand(.3, 8.95, 1.5, PV, .9); stand(2.05, 9.17, 2.93, PV, 1.4)
# a few things that lie about: receipts, onion skins, a leaf, a dropped price tag, crumbs
for _ in range(7): x, y = r.uniform(5.2, 9.7), r.uniform(1.7, 3.1); tag(b, r.choice(("rcpt0", "t5", "t9", "rcpt0", "t22")), (x, y, .0022), (-90 + r.gauss(0, .5), 0, r.uniform(0, 360)), w=.055, curl=.004)
for _ in range(150):
    x, y = (r.gauss(1.75, .22), r.uniform(2.6, 8.8)) if r.random() < .6 else (r.gauss(3.0, .2), r.uniform(2.8, 8)); c = r.choice(((.45, .20, .05), (.12, .20, .04), (.30, .16, .06), (.08, .05, .03))); s_ = r.uniform(.004, .017); b.sheet(lambda a, e: ((a - .5) * s_ * 1.6, (e - .5) * s_, .0006 + .004 * abs(a - .5) * r.random()), 2, 2, m("bookcloth"), (0, 0, s_, s_), loc=(x, y, .0004), rot=r.uniform(0, 360), col=c)
S.add(b, "GROCER_clutter")
# door mat, worn in the middle
b = B(); b.sheet(lambda a, e: ((a - .5) * 1.32, (e - .5) * .92, .011 * min(1, min(a, 1 - a, e, 1 - e) * 30) + .0012 * math.sin(a * 31) * math.sin(e * 9) + .001 * math.sin(a * 420)), 60, 24, sm("mat", "#3a3a3a", "fabric", rough_mul=1.), (0, 0, 1.32, .92), loc=(7.25, 1.95, .001), rot=1.2, col=lambda x, y: (1 + .6 * math.exp(-((x - .5) / .22) ** 2 - ((y - .4) / .4) ** 2)) * np.array((.42, .40, .37))); S.add(b, "GROCER_mat")

# ceiling fans that nobody has switched on this year
for x, y, rz in ((4.35, 1.95, 20), (10.2, 6.6, 65)): S.put("fan", (x, y, H - .503), rz, 1.); b = B(); b.tube([(x, y, H - .503 + .262), (x, y, H - .503 + .462)], .0115, m("iron"), seg=14); S.add(b, f"GROCER_fanrod_{round(x)}")
