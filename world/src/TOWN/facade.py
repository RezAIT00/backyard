"""Fronts, backs and roofs of the ordinary buildings on Main Street, out of kit.py"""
from kit import *
PC = dict(green=(.020, .062, .038), oxblood=(.135, .022, .018), sage=(.23, .29, .20), navy=(.016, .032, .075), black=(.014, .014, .015), cream=(.72, .63, .46), white=(.80, .78, .72), teal=(.028, .13, .135), mustard=(.52, .31, .055), crimson=(.30, .020, .018), alu=(.80, .80, .79), rust=(.30, .10, .035), grey=(.30, .31, .32))
TRIM = dict(green="cream", oxblood="cream", sage="white", navy="white", black="cream", cream="green", white="teal", teal="cream", mustard="oxblood", crimson="cream", alu="alu")
STO = (.70, .64, .53); DST = (.55, .50, .42); RG = np.random.default_rng
def R(b, k=0): return RG(abs(hash_(b.id)) % 100000 + k)
def hash_(s): h = 7; [h := (h * 131 + ord(c)) % 1000003 for c in s]; return h
snap = lambda z: round(z / C) * C
# ---------- colour of old walls
def grime(b, tint=(1, 1, 1), sills=(), H=8., base=0., k=1., seed=0):
    tint = np.array(tint, float)
    def f(P):
        P = np.asarray(P, float); x, z = P[:, 0], P[:, 2] - base; g = 1 - .30 * k * (fb(P, .55, seed) - .35) - .12 * k * (fb(P, 2.6, seed + 9) - .5); lo = np.exp(-np.maximum(z, 0) / .38) * (.55 + .6 * vn(P, 2.2, seed + 3)); g *= 1 - .42 * k * np.clip(lo, 0, 1); up = np.exp(-np.maximum(H - z, 0) / .55); g *= 1 - .34 * k * up * (.5 + .8 * vn(P * [1, 1, .15], 3.1, seed + 4)); st = np.zeros(len(P))
        for x0, x1, zs in sills:
            d = zs - z; e = np.minimum(np.abs(x - x0), np.abs(x - x1)); st = np.maximum(st, (d > -.02) * np.exp(-np.maximum(d, 0) / (.55 + .6 * vn(P * [1, 1, 0], 5., seed + 5))) * (np.exp(-(e / .10) ** 2) + .35 * ((x > x0) & (x < x1))) * (.5 + .7 * vn(P * [1, 1, .08], 8., seed + 6)))
        g *= 1 - .45 * k * np.clip(st, 0, 1); w = np.clip(lo * .5 + st * .3, 0, 1)[:, None]; return np.clip(tint * g[:, None] * (1 - w * np.array([.0, .03, .10])), 0, 1)
    return f
def tarnish(col, seed=0, k=1., f=2.):      # paint with a bit of dirt low down and random fading
    c = np.array(col, float)
    def g(P): P = np.asarray(P, float); q = 1 - .22 * k * (fb(P, f, seed) - .4) - .25 * k * np.exp(-np.maximum(P[:, 2], 0) / .12); return np.clip(c * q[:, None], 0, 1)
    return g
# ---------- windows: frame + glass once per size, rooms behind them in nine kinds
WIN = {}
def window(w, h, rise, kind, pc):
    key = (round(w, 2), round(h, 2), round(rise, 3), kind, pc)
    if key in WIN: return WIN[key]
    rg = RG(len(WIN) + 5); V = [];
    for q in range(2):
        m = M(); c = np.array(PC[pc]) * rg.uniform(.9, 1.05); a = w / 2; wd = "wood" if kind != "case" else "metal"; B = lambda x0, x1, y0, y1, z0, z1, b=.003: m.box(x0, x1, y0, y1, z0, z1, wd, c * rg.uniform(.93, 1.03), b=b)
        B(-a, -a + .05, .085, .19, 0, h); B(a - .05, a, .085, .19, 0, h); B(-a, a, .08, .19, 0, .035)
        if rise > .01: x = np.linspace(-a, a, 15); z = arch(-a, a, h, rise, x); m.prism([(-a, h - .05), (a, h - .05)] + list(zip(x[::-1], z[::-1])), .085, .19, wd, c)
        else: B(-a, a, .085, .19, h - .05, h)
        if kind == "case":
            nx, nz = max(2, round(w / .42)), max(3, round(h / .40)); d = .022
            for i in range(1, nx): X = -a + w * i / nx; m.box(X - d / 2, X + d / 2, .10, .135, .03, h - .04, wd, c, b=.002)
            for i in range(1, nz): Z = .03 + (h - .07) * i / nz; m.box(-a + .04, a - .04, .10, .135, Z - d / 2, Z + d / 2, wd, c, b=.002)
            m.quad((-a + .04, .118, .03), (a - .04, .119, .03), (a - .04, .116, h - .04), (-a + .04, .117, h - .04), "glass")
        else:
            mid = h * (.5 if kind != "cot" else .62)
            for s, (y, z0, z1) in enumerate(((.098, mid - .022, h - .045), (.138, .035 if q == 0 else .035 + .22 * (h > 1.3), mid + .022 if q == 0 else mid + .022 + .22 * (h > 1.3)))):      # variant 1 stands a hand open
                x0, x1 = -a + .042, a - .042; t = .045; m.box(x0, x0 + t, y, y + .036, z0, z1, wd, c, b=.004); m.box(x1 - t, x1, y, y + .036, z0, z1, wd, c, b=.004); bt = .07 if s else .04; m.box(x0 + t, x1 - t, y, y + .036, z0, z0 + bt, wd, c, b=.004); m.box(x0 + t, x1 - t, y, y + .036, z1 - .04, z1, wd, c, b=.004)
                nx, nz = dict(k11=(1, 1), k22=(2, 1), k66=(3, 2), k21=(2, 1), cot=(3, 1))[kind]; nx = nx if not (kind == "k21" and s) else 1
                for i in range(1, nx): X = x0 + (x1 - x0) * i / nx; m.box(X - .010, X + .010, y + .004, y + .032, z0 + bt, z1 - .04, wd, c, b=.003)
                for i in range(1, nz): Z = z0 + bt + (z1 - .04 - z0 - bt) * i / nz; m.box(x0 + t, x1 - t, y + .004, y + .032, Z - .010, Z + .010, wd, c, b=.003)
                e = rg.normal(0, .0016, 4); m.quad((x0 + .03, y + .018 + e[0], z0 + .03), (x1 - .03, y + .018 + e[1], z0 + .03), (x1 - .03, y + .018 + e[2], z1 - .02), (x0 + .03, y + .018 + e[3], z1 - .02), "glass", n=(3, 3))
        V.append(Proto(m, f"win_{len(WIN)}_{q}"))
    WIN[key] = V; return V
def curtain(m, x0, x1, z0, z1, y, col, folds=7, amp=.035, gather=None, mt="cloth", seed=0, nz=10):
    """hanging cloth with folds. gather = (side, z) tied back"""
    n = folds * 8 + 1; t = np.linspace(0, 1, n); s = np.linspace(0, 1, nz + 1); rg = RG(seed); ph_ = rg.random(folds + 2) * 1.2; V = []
    for q in s:
        z = z1 + (z0 - z1) * q; w = np.ones(n); X = x0 + (x1 - x0) * t
        if gather: sd, zg = gather; k = math.exp(-((z - zg) / .28) ** 2) * .62 + (.35 if z < zg else 0) * (1 - math.exp(-((z - zg) / .28) ** 2)); X = X + ((x0 if sd < 0 else x1) - X) * k
        a = amp * (.55 + .45 * q) * (1 + .3 * np.sin(np.arange(n) / 8 + seed)); V.append(np.c_[X, y + a * np.sin(t * folds * 2 * np.pi + .6 * np.sin(q * 2 + seed) + np.interp(t * folds, range(folds + 2), ph_)), np.full(n, z)])
    V = np.concatenate(V); m.add(V, gridf(n, nz + 1)[:, ::-1], mt, uv=np.c_[np.tile(t * (x1 - x0) * 1.6, nz + 1), np.repeat(s * (z1 - z0), n)], col=np.array(col) * (1 - .10 * np.sin(np.tile(t, nz + 1) * folds * 2 * np.pi)[:, None] ** 2), sm=True)
def pot(m, x, y, z, r=.09, h=.15, col=(.42, .17, .085), seed=0, leaf=(.05, .15, .03), size=.32, n=26):
    """potted plant of real bent leaves"""
    m.lathe([(r * .70, z), (r * .95, z + h * .8), (r * 1.08, z + h * .8), (r * 1.08, z + h), (r * .92, z + h), (r * .88, z + h * .86)], "matte", col, n=14, at=(x, y, 0), cap=False); m.fan([(x + r * .9 * math.cos(t), y + r * .9 * math.sin(t), z + h * .87) for t in np.linspace(0, 6.283, 13)[:-1]], "matte", (.035, .022, .014)); rg = RG(seed)
    for i in range(n):
        a = rg.random() * 6.283; e = rg.uniform(.35, 1.35); L = size * rg.uniform(.55, 1.1); w = L * rg.uniform(.13, .24); d = np.array([math.cos(a), math.sin(a)]); t = np.linspace(0, 1, 6); out = L * np.sin(e) * t * (1 + .1 * t); up = L * np.cos(e) * 1.2 * t - L * .55 * t ** 2 * np.sin(e); wd = w * np.sin(np.clip(t * .94 + .06, 0, 1) * np.pi) ** .7 * .5; c0 = np.array([x, y, z + h * .85]) + np.r_[d * r * .3 * rg.random(), 0]; pr = np.array([-d[1], d[0]]); V = []
        for k in range(6):
            q = c0 + np.r_[d * out[k], up[k]]; V += [q + np.r_[pr * wd[k], .15 * wd[k]], q - [0, 0, .1 * wd[k]], q - np.r_[pr * wd[k], -.15 * wd[k]]]
        c = np.clip(np.array(leaf) * rg.uniform(.7, 1.5) * np.repeat(np.linspace(.75, 1.15, 6), 3)[:, None], 0, 1); m.add(V, [(3 * k + j, 3 * k + j + 1, 3 * k + j + 4, 3 * k + j + 3) for k in range(5) for j in (0, 1)], "satin", col=c, sm=True)
ROOM = []
def rooms():
    """nine room pieces behind a window 1.0 x 1.9 whose foot is at the origin. scaled to the real window"""
    if ROOM: return ROOM
    W, H = 1., 1.9; pal = [(.62, .55, .42), (.50, .56, .52), (.66, .60, .52), (.45, .38, .34), (.60, .62, .62), (.58, .46, .36), (.40, .47, .54), (.68, .64, .55), (.52, .50, .45), (.62, .52, .50)]
    for k, wc in enumerate(pal):
        m = M(); rg = RG(k + 40); a, z0, z1, y0, y1 = .83, -.78, H + .62, .20, 2.9; wcol = lambda P: np.array(wc) * (1 - .25 * fb(P, 1.3, k))[:, None]
        wall(m, -a, a, z0, z1, "plaster", [dict(x0=-.5, x1=.5, z0=0, z1=H)], y=y0, g=.6, rev=-.02, col=wcol); m.quad((-a, y1, z0), (a, y1, z0), (a, y1, z1), (-a, y1, z1), "plaster", col=wcol, n=(3, 3)); m.quad((-a, y0, z0), (-a, y1, z0), (-a, y1, z1), (-a, y0, z1), "plaster", col=wcol, n=(3, 3)); m.quad((a, y1, z0), (a, y0, z0), (a, y0, z1), (a, y1, z1), "plaster", col=wcol, n=(3, 3))
        m.quad((-a, y0, z1), (-a, y1, z1), (a, y1, z1), (a, y0, z1), "plaster", (.72, .70, .64)); m.quad((-a, y0, z0), (a, y0, z0), (a, y1, z0), (-a, y1, z0), "floor", (.6, .55, .5)); m.box(-a, a, y1 - .02, y1, z0, z0 + .16, "wood", (.7, .67, .6)); m.box(-.6, .6, .19, .30, -.05, -.01, "wood", (.75, .72, .65))
        if k % 3 != 1: m.box(-.35, .25, y1 - .03, y1, .85, 1.45, "mahog", (.8, .7, .6)); m.box(-.30, .20, y1 - .035, y1 - .02, .90, 1.40, "matte", rg.random(3) * .35 + .1)
        else: m.box(.0, .72, y1 - .05, y1, z0, 1.2, "wood", (.55, .5, .42)); m.box(-.7, -.25, y1 - .45, y1 - .02, z0, 1.1, "mahog", (.7, .6, .5))
        if k in (0, 5): curtain(m, -.60, -.12, -.10, H + .02, .27, (.55, .12, .10) if k else (.62, .55, .40), 5, gather=(-1, .75), seed=k); curtain(m, .12, .60, -.10, H + .02, .27, (.55, .12, .10) if k else (.62, .55, .40), 5, gather=(1, .75), seed=k + 1); curtain(m, -.62, .62, H - .30, H + .03, .24, (.50, .10, .09) if k else (.58, .50, .36), 9, .02, seed=3, nz=3)
        elif k == 1: m.box(-.49, .49, .235, .239, H * .52, H, "linen", (.74, .67, .50), b=0); m.tube([(-.49, .237, H * .52), (.49, .237, H * .52)], .008, "linen", (.7, .62, .45), n=6); m.tube([(0, .235, H * .52), (0, .235, H * .52 - .12)], .002, "linen", (.8, .8, .75), n=4)
        elif k in (2, 7):
            zt = H - .02; zb = H * (.18 if k == 2 else .60); n = int((zt - zb) / .042); an = .55 if k == 2 else 1.0
            for i in range(n): z = zt - .05 - i * .042; dy, dz = .021 * math.cos(an), .021 * math.sin(an); m.quad((-.48, .25 - dy, z - dz), (.48, .25 - dy, z - dz), (.48, .25 + dy, z + dz), (-.48, .25 + dy, z + dz), "satin", (.66, .63, .54) if k == 2 else (.72, .72, .70))
            m.box(-.49, .49, .228, .272, zt - .04, zt, "satin", (.6, .57, .5)); m.box(-.48, .48, .235, .265, zb - .03, zb - .01, "satin", (.6, .57, .5)); [m.tube([(x, .25, zb - .02), (x, .25, zt)], .0015, "linen", (.8, .78, .7), n=4, cap=False) for x in (-.3, .3)]
        elif k == 3: curtain(m, -.52, .52, -.08, H + .02, .26, (.70, .66, .56), 13, .028, seed=8)
        elif k == 4: curtain(m, -.49, .49, .02, H * .47, .25, (.80, .78, .72), 12, .014, seed=9, nz=4); m.tube([(-.5, .25, H * .47), (.5, .25, H * .47)], .006, "brass", (.8, .6, .3), n=6); pot(m, -.22, .24, .0, .06, .1, seed=1, size=.22); pot(m, .2, .25, .0, .055, .09, col=(.6, .58, .52), seed=2, size=.26)
        elif k == 6:
            for i in range(9): x, y = rg.uniform(-.55, .45), rg.uniform(.7, 1.9); s = rg.uniform(.25, .45); z = z0 + rg.integers(0, 3) * .36; m.push(Tm(x, y, z, rg.uniform(-14, 14))); m.box(-s / 2, s / 2, -s / 2, s / 2, 0, .355, "matte", np.array((.36, .24, .13)) * rg.uniform(.75, 1.2)); m.pop()
            m.box(-.15, .28, .30, .55, -.40, .22, "matte", (.38, .26, .15))
        elif k == 8: pot(m, 0., .30, -.01, .10, .16, seed=5, size=.55, n=34); curtain(m, .30, .60, -.10, H, .29, (.26, .33, .30), 4, seed=4)
        else: m.tube([(0, 1.5, z1), (0, 1.5, z1 - .6)], .004, "rubber", (.05, .05, .05), n=5); m.lathe([(.02, z1 - .60), (.17, z1 - .84), (.165, z1 - .845)], "satin", (.75, .72, .62), n=18, at=(0, 1.5, 0), cap=False); m.lathe([(.001, z1 - .83), (.032, z1 - .80), (.02, z1 - .74)], "emitwarm", n=10, at=(0, 1.5, 0)); curtain(m, -.60, -.28, -.1, H, .27, (.30, .16, .10), 4, seed=4); curtain(m, .28, .60, -.1, H, .27, (.30, .16, .10), 4, seed=5)
        ROOM.append(Proto(m, f"room_{k}"))
    return ROOM
def put_window(b, bm, pl, x, z, w, h, rise, kind, pc, rg, room=None, y=0.):
    """pl = frame of the wall (kit T), x = middle, z = foot"""
    T = bm @ pl @ Tm(x, y, z); P = window(w, h, rise, kind, pc); P[int(rg.random() < .22)].put(T, ue_col=0); k = room if room is not None else int(rg.integers(10)); fx = -1 if rg.random() < .5 else 1; rooms()[k].put(T @ Tm(s=(w * (1 if fx > 0 else -1), 1, h / 1.9)) if False else T @ Tm(s=(w, 1, (h + rise * .6) / 1.9)), ue_col=0, ue_shadow=1)
def sill(m, x, z, w, mt="stone", col=STO, y=0., out=.075, h=.11, br=False):
    m.box(x - w / 2 - .09, x + w / 2 + .09, y - out, y + .10, z - h, z, mt, col, b=.008)
    if br: [slab(m, [(0, z - h), (-out + .015, z - h), (-out + .02, z - h - .05), (-.02, z - h - .16), (0, z - h - .16)], x + s * (w / 2 - .02) - .045, x + s * (w / 2 - .02) + .045, mt, col, y=y) for s in (-1, 1)]
def slab(m, yz, x0, x1, mt, col=(1, 1, 1), y=0.):
    """polygon in y z (y to the street is negative) extruded in x: brackets, cheeks"""
    p = np.asarray(yz, float) + [y, 0]; n = len(p); A, B = np.c_[np.full(n, x0), p], np.c_[np.full(n, x1), p]; ar = .5 * sum(p[i][0] * p[(i + 1) % n][1] - p[(i + 1) % n][0] * p[i][1] for i in range(n)); 
    if ar < 0: A, B = A[::-1], B[::-1]
    m.poly(B, mt, col); m.poly(A[::-1], mt, col); m.add(np.r_[A, B], [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], mt, col=col)
SCROLL = [(0, 0), (-1, 0), (-1, -.10), (-.93, -.16), (-.95, -.24), (-.80, -.36), (-.52, -.44), (-.38, -.56), (-.36, -.72), (-.44, -.84), (-.36, -.95), (-.18, -1.), (0, -1.)]
def bracket(m, x, z, d, h, w, mt, col, y=0.): slab(m, [(p * d, z + q * h) for p, q in SCROLL], x - w / 2, x + w / 2, mt, col, y=y); slab(m, [(p * d * .96 - .012, z - .03 + q * h * .92) for p, q in SCROLL[1:-1]], x - w * .22, x + w * .22, mt, np.array(col) * .9, y=y)
CROWN = [(0, 0), (.02, 0), (.02, .03), (.05, .045), (.085, .08), (.10, .12), (.10, .14), (.125, .14), (.125, .165), (0, .165)]
def scale(p, a, b): return [(x * a, z * b) for x, z in p]
# ---------- cornices. all run from x0 to x1 along the wall face, return the height of their top
def cornice(m, b, x0, x1, z, kind, pc, ret=(True, True), seed=0):
    c = np.array(PC[pc]); tc = tarnish(c, seed, 1.2, 1.5); e0 = [(x0, .35, 0)] if ret[0] else []; e1 = [(x1, .35, 0)] if ret[1] else []
    path = lambda zz, o=0.: [(x, y, zz) for x, y, _ in e0 + [(x0, 0, 0), (x1, 0, 0)] + e1]
    if kind == "ital":
        w = x1 - x0; m.sweep(scale(CROWN, .7, .55), path(z), "metal", tc, step=.6); m.box(x0, x1, -.035, .02, z + .09, z + .62, "metal", c * .92, b=.003); n = max(3, int(round(w / 1.15))); s = w / n
        for i in range(n): a = x0 + i * s; m.sweep([(0, 0), (.018, 0), (.026, .02), (0, .035)], [(a + .20, -.035, z + .19), (a + s - .20, -.035, z + .19), (a + s - .20, -.035, z + .52), (a + .20, -.035, z + .52)], "metal", c, closed=True, up=(0, -1, 0))
        for i in range(n + 1): bracket(m, x0 + i * s + (.07 if i == 0 else -.07 if i == n else 0), z + .66, .40, .54, .12, "metal", c * 1.05, y=-.03)
        k = int(w / .16); [m.box(x0 + (i + .25) * w / k, x0 + (i + .75) * w / k, -.14, -.02, z + .60, z + .67, "metal", c, b=.002) for i in range(k)]
        m.sweep([(0, 0), (.42, 0), (.42, .05), (.45, .06), (.50, .12), (.52, .17), (.55, .17), (.55, .20), (0, .26)], path(z + .67), "metal", tc, step=.6); return z + .93
    if kind == "corbel":
        bk = BR(b); tn = BT(b)
        for i, o in enumerate((.03, .03, .06)): course(m, x0, x1, z + i * C, bk, out=o, col=tn, seed=seed + i)
        z += 3 * C; n = int((x1 - x0) / .42); s = (x1 - x0) / n
        for i in range(n):
            for j, (h, o) in enumerate(((0, .04), (1, .065), (2, .09), (3, .115))): m.box(x0 + i * s + .10, x0 + i * s + s - .10, -o, .03, z + h * C + .004, z + h * C + C - .004, bk, np.array(tn) * RG(i * 7 + j).normal(1, .08), b=.003)
        z += 4 * C
        for i, o in enumerate((.12, .12, .15)): course(m, x0, x1, z + i * C, bk, out=o, col=tn, seed=seed + 5 + i)
        return z + 3 * C
    if kind == "dentil":
        bk = BR(b); tn = BT(b); course(m, x0, x1, z, bk, out=.03, col=tn, seed=1); course(m, x0, x1, z + C, bk, out=.06, l=.105, col=tn, seed=2, skip=1); course(m, x0, x1, z + 2 * C, bk, out=.065, col=tn, seed=3); m.sweep([(0, 0), (.10, 0), (.10, .05), (.13, .07), (.19, .10), (.19, .17), (0, .20)], path(z + 3 * C), "stone", grime(b, STO, k=.6), step=.5); return z + 3 * C + .20
    if kind == "deco":
        for i, (zz, h, o) in enumerate(((0, .10, .05), (.16, .05, .03), (.27, .05, .03), (.38, .16, .07))): m.box(x0, x1, -o, .02, z + zz, z + zz + h, "stone", np.array(c) * .95, b=.006)
        return z + .54
    return z
def BR(b): k = b.k["brick"]; return dict(stone="stone", painted_cream="pbrick", painted_white="pbrick", painted_grey="pbrick", tile_green="gtile", tile_cream="gtile", clap_blue="wood").get(k, k)
def BT(b): return dict(painted_cream=(.74, .64, .45), painted_white=(.82, .80, .74), painted_grey=(.38, .42, .43), tile_green=(.10, .27, .19), tile_cream=(.80, .72, .54), clap_blue=(.26, .36, .42), stone=(.72, .66, .55)).get(b.k["brick"], (1, 1, 1) if not b.k.get("tint") else b.k["tint"])
def coping(m, x0, x1, y0, y1, z, mt="concrete", col=(.75, .70, .62), seed=0):
    n = max(1, round((x1 - x0) / .9)); rg = RG(seed)
    for i in range(n): e = rg.normal(0, .004); m.box(x0 + (x1 - x0) * i / n + .003, x0 + (x1 - x0) * (i + 1) / n - .003, y0 - .05, y1 + .05, z + e * .3, z + .09 + e, mt, np.array(col) * rg.uniform(.85, 1.1), b=.012)
# ---------- shopfronts
def door(m, g, w=.96, h=2.2, pc="green", kind="glass", brass=(.75, .52, .22), num=None, hand=1):
    """leaf in its own frame: x 0..w from the hinge, y 0..-.045 (outside at y = -.045), z .008... Put into m"""
    c = np.array(PC[pc]) if isinstance(pc, str) else np.array(pc); t = .045; mt = "wood" if pc != "alu" else "galv"; B = lambda x0, x1, z0, z1, y0=-t, y1=0., mm=None, cc=None, b=.004: m.box(x0, x1, y0, y1, z0, z1, mm or mt, c if cc is None else cc, b=b); s = .115 if pc != "alu" else .06
    B(.003, s, .008, h - .004); B(w - s, w - .003, .008, h - .004); B(s, w - s, .008, .26); B(s, w - s, h - s, h - .004)
    if kind == "glass": zz = [(.26, h - s)]
    elif kind == "half": B(s, w - s, .88, 1.00); zz = [(1.0, h - s)]; m.box(s, w - s, -t + .014, -.014, .26, .88, mt, c * .97, b=.0); [m.box(s + .05 + i * (w - 2 * s) / 2, s - .05 + (i + 1) * (w - 2 * s) / 2, -t + .004, -.004, .31, .83, mt, c, b=.010) for i in (0, 1)]
    elif kind == "panel":
        zz = []; B(s, w - s, .95, 1.07); B(w / 2 - .05, w / 2 + .05, .26, h - s)
        for x0, x1 in ((s, w / 2 - .05), (w / 2 + .05, w - s)):
            for z0, z1 in ((.26, .95), (1.07, h - s)): m.box(x0, x1, -t + .016, -.016, z0, z1, mt, c * .95, b=0); m.box(x0 + .035, x1 - .035, -t + .005, -.005, z0 + .035, z1 - .035, mt, c, b=.011)
    else: zz = []; m.box(s, w - s, -t + .004, -.004, .26, h - s, mt, c, b=0)
    for z0, z1 in zz: (g or m).quad((s - .01, -t / 2, z0 - .01), (w - s + .01, -t / 2, z0 - .01), (w - s + .01, -t / 2, z1 + .01), (s - .01, -t / 2, z1 + .01), "glass"); [m.box(x0, x1, -t + .006, -.006, a, b_, mt, c * .93, b=.003) for x0, x1, a, b_ in ((s, s + .012, z0, z1), (w - s - .012, w - s, z0, z1), (s, w - s, z0, z0 + .012), (s, w - s, z1 - .012, z1))]
    if kind != "steel":
        x = w - s / 2; m.box(.02, w - .02, -t - .0015, -t, .03, .22, "brass", np.array(brass) * .9, b=.0008); m.box(x - .028, x + .028, -t - .003, -t, .93, 1.22, "brass", brass, b=.001); m.tube([(x, -t, .97), (x, -t - .045, .985), (x, -t - .052, 1.02), (x, -t - .052, 1.13), (x, -t - .045, 1.165), (x, -t, 1.18)], .008, "brass", brass, n=8); m.lathe([(.011, 0), (.011, .006), (.004, .007)], "brass", brass, n=10, at=(0, 0, 0)) if False else None
        m.push(Tm(x, 0, 1.03, rx=90)); m.lathe([(.010, -.060), (.012, -.050), (.026, -.045), (.028, -.030), (.022, -.022), (.010, -.018), (.010, 0)], "brass", brass, n=14) if False else None; m.pop(); m.tube([(x, 0, .97), (x, .045, .985), (x, .05, 1.02), (x, .05, 1.13), (x, .045, 1.165), (x, 0, 1.18)], .008, "brass", brass, n=8); m.box(x - .022, x + .022, -t - .005, .003, .845, .895, "brass", np.array(brass) * .8, b=.002)
    else: m.box(w - .10, w - .06, -t - .05, -t, .98, 1.02, "chrome", (.6, .6, .6)); m.box(w - .19, w - .06, -t - .06, -t - .045, .99, 1.01, "chrome", (.6, .6, .6)); m.box(w - .11, w - .05, -t - .004, -t, .9, 1.1, "chrome", (.55, .55, .55), b=.001)
    [m.tube([(0, -.0, z), (0, -.0, z + .09)], .0075, "brass", np.array(brass) * .8, n=8) for z in (.18, 1.05, h - .28)]
def panel(m, x0, x1, z0, z1, y, mt, c, r=.07, d=.018):
    """framed panel, raised field in the middle"""
    m.box(x0, x1, y, y + .03, z0, z1, mt, c * .92, b=0)
    for q in ((x0, x0 + r, z0, z1), (x1 - r, x1, z0, z1), (x0 + r, x1 - r, z0, z0 + r), (x0 + r, x1 - r, z1 - r, z1)): m.box(q[0], q[1], y - d, y + .01, q[2], q[3], mt, c, b=.004)
    if x1 - x0 > 3 * r and z1 - z0 > 2.6 * r: m.box(x0 + r + .025, x1 - r - .025, y - d * .75, y + .01, z0 + r + .025, z1 - r - .025, mt, c * .98, b=.012)
def glazing(m, l, S, first=True, last=True):
    """one straight run of shop window in a segment frame: x 0..l, outer glass face at y = 0"""
    c, k = S["c"], S["mt"]; zr, za, zb, zc = S["riser"], S["riser"] + .07, S["head"], S["top"]; rg = S["rg"]; n = max(1, int(round(l / S.get("pane", 2.1)))); c2 = np.array(S.get("c2", c))
    if zr > .12:
        if S["rk"] == "panel": m.box(0, l, -.055, .06, -.45, .11, "granite", (.62, .62, .62), b=.006); q = max(1, round(l / .85)); [panel(m, l * i / q, l * (i + 1) / q, .11, zr, -.03, k if k == "wood" else "metal", c2) for i in range(q)]
        elif S["rk"] == "tile": m.box(0, l, -.06, .06, -.45, .10, "granite", (.35, .35, .35), b=.006); m.quad((0, -.04, .10), (l, -.04, .10), (l, -.04, zr), (0, -.04, zr), S["rt"], S["rc"]); m.quad((0, .06, zr), (l, .06, zr), (l, .06, 0), (0, .06, 0), "plaster", (.5, .5, .5))
        elif S["rk"] == "brick": m.box(0, l, -.05, .06, -.45, zr, S["rt"], S["rc"], b=0)
        else: m.box(0, l, -.05, .06, -.45, zr, "stone", STO, b=.01)
    m.box(-.01, l + .01, -.085, .10, zr, za, "stone" if S["rk"] in ("stone", "brick") else k, STO if S["rk"] in ("stone", "brick") else c, b=.008); f = .05
    for x0, x1, z0, z1, d in [(0, f, za, zb, 0), (l - f, l, za, zb, 0), (f, l - f, za, za + f, 0), (f, l - f, zb - f, zb, 0)] + [(l * i / n - .022, l * i / n + .022, za + f, zb - f, 0) for i in range(1, n)]: m.box(x0, x1, -.02, .05, z0, z1, k, c, b=.006)
    for i in range(n): e = rg.normal(0, .0014, 4); a, b_ = l * i / n + .02, l * (i + 1) / n - .02; m.quad((a, .012 + e[0], za + .03), (b_, .012 + e[1], za + .03), (b_, .012 + e[2], zb - .03), (a, .012 + e[3], zb - .03), "glass", n=(3, 3))
    m.box(-.01, l + .01, -.06, .07, zb, zb + .10, k, c, b=.01); m.sweep([(0, 0), (.02, 0), (.035, .02), (0, .03)], [(0, -.06, zb + .035), (l, -.06, zb + .035)], k, c, cap=False)
    if zc > zb + .25:
        z0, z1 = zb + .10, zc; q = max(1, round(l / S.get("tp", .42)))
        for x0, x1, a, b_ in [(0, .04, z0, z1), (l - .04, l, z0, z1), (.04, l - .04, z1 - .04, z1), (.04, l - .04, z0, z0 + .03)] + [(l * i / q - .010, l * i / q + .010, z0 + .03, z1 - .04) for i in range(1, q)]: m.box(x0, x1, -.015, .045, a, b_, k, c, b=.004)
        for i in range(q): e = rg.normal(0, .002, 4); a, b_ = l * i / q + .012, l * (i + 1) / q - .012; tg = S.get("tglass"); (m.quad((a, .015 + e[0], z0 + .02), (b_, .015 + e[1], z0 + .02), (b_, .015 + e[2], z1 - .02), (a, .015 + e[3], z1 - .02), "glass") if not tg or (tg == "mix" and rg.random() < .75) else m.quad((a, .015, z0 + .02), (b_, .015, z0 + .02), (b_, .015, z1 - .02), (a, .015, z1 - .02), "satin", np.array([(.55, .50, .32), (.30, .42, .30), (.55, .52, .44)][int(rg.integers(3))]) * .8))
def column(m, x, y, z0, z1, r, mt="iron", col=(.03, .05, .04), n=20, flute=0):
    """slender cast iron column with base and capital"""
    h = z1 - z0; m.box(x - r * 1.5, x + r * 1.5, y - r * 1.5, y + r * 1.5, z0, z0 + .10, mt, col, b=.006); m.lathe([(r * 1.4, z0 + .10), (r * 1.4, z0 + .13), (r * 1.15, z0 + .15), (r * 1.2, z0 + .19), (r, z0 + .23), (r * .86, z1 - .30), (r * 1.05, z1 - .29), (r * 1.05, z1 - .26), (r * .9, z1 - .25), (r * 1.0, z1 - .16), (r * 1.35, z1 - .09), (r * 1.45, z1 - .08)], mt, col, n=n, at=(x, y, 0), cap=False, flute=flute); m.box(x - r * 1.55, x + r * 1.55, y - r * 1.55, y + r * 1.55, z1 - .08, z1, mt, col, b=.006)
def pilaster(m, x0, x1, z0, z1, mt, c, y=0., d=.09):
    m.box(x0, x1, y - d, y + .02, z0 - .45, z0 + .24, mt, c, b=.008); m.box(x0 + .02, x1 - .02, y - d + .015, y + .02, z0 + .24, z1 - .22, mt, c, b=.004); w = x1 - x0; panel(m, x0 + .045, x1 - .045, z0 + .34, z1 - .32, y - d + .012, mt, np.array(c), r=.03, d=.014) if w > .2 else None
    for i, (h, o) in enumerate(((.22, .0), (.17, .02), (.10, .035), (.04, .05))): m.box(x0 - o + .01, x1 + o - .01, y - d - o, y + .02, z1 - h, z1 - h + (.05 if i < 3 else .04), mt, c, b=.006)
def fascia(m, b, x0, x1, z0, z1, mt, c, y=0., lamps=0, seed=0):
    """empty sign board with moulded frame and small cornice above. letters come from SHOPS at y - .10"""
    m.box(x0, x1, y - .085, y + .02, z0, z1, mt, c, b=.004); r = [(0, 0), (.025, 0), (.03, .012), (.018, .03), (0, .035)]; m.sweep(r, [(x0 + .03, y - .085, z0 + .03), (x1 - .03, y - .085, z0 + .03), (x1 - .03, y - .085, z1 - .03), (x0 + .03, y - .085, z1 - .03)], mt, c * 1.05, closed=True, up=(0, -1, 0)); m.box(x0 + .06, x1 - .06, y - .099, y - .08, z0 + .065, z1 - .065, mt, c * .85, b=.002)
    m.sweep(scale(CROWN, 1.6, .8), [(x0 - .03, y + .02, z1), (x0 - .03, y - .085, z1), (x1 + .03, y - .085, z1), (x1 + .03, y + .02, z1)], mt, tarnish(c, seed), step=.5); m.box(x0 - .24, x1 + .24, y - .30, y + .02, z1 + .13, z1 + .145, "galv", (.45, .45, .45), b=.002)
    for i in range(lamps): goose(m, x0 + (x1 - x0) * (i + .5) / lamps, y - .02, z1 + .24)
def goose(m, x, y, z, col=(.03, .05, .04), L=.55, on=False):
    """gooseneck sign lamp"""
    P = [(x, y + .02, z), (x, y - .10, z + .03), (x, y - .26, z + .10), (x, y - .42, z + .11), (x, y - L, z + .04), (x, y - L - .04, z - .04)]; m.tube(spl(P, 5), .011, "metal", col, n=8); m.push(Tm(x, y + .02, z, rx=90)); m.lathe([(.05, 0), (.05, .012), (.02, .02)], "metal", col, n=16); m.pop(); m.push(Tm(x, y - L - .045, z - .05, rx=-28)); m.lathe([(.125, -.13), (.118, -.10), (.055, -.05), (.03, -.02), (.028, .03), (.012, .04)], "metal", col, n=20, cap=False); m.lathe([(.120, -.128), (.112, -.10), (.05, -.055)], "satin", (.8, .78, .7), n=20, cap=False); m.lathe([(.002, -.115), (.03, -.10), (.032, -.075), (.015, -.05)], "emitwarm" if on else "gloss", (.85, .82, .72) if not on else (1, 1, 1), n=12); m.pop()
def spl(p, n=6):
    p = np.asarray(p, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); o = []
    for i in range(1, len(p) - 2): t = np.linspace(0, 1, n, endpoint=False)[:, None]; a, b, c, d = p[i - 1:i + 3]; o.append(.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack([*o, p[-2:-1]])
AW = dict(stripe_green=[(.03, .13, .07), (.78, .74, .64)], stripe_red=[(.42, .035, .03), (.80, .76, .66)], plain_rust=[(.36, .10, .04)] * 2, plain_green=[(.035, .12, .075)] * 2, plain_navy=[(.02, .035, .085)] * 2)
def awning(m, x0, x1, z, kind, proj=1.25, drop=.62, y=-.10, seed=0, val=.20, ends=True, foot=None):
    cs = AW[kind]; n = max(4, int(round((x1 - x0) / .21))); w = (x1 - x0) / n; nr = max(2, round((x1 - x0) / 1.3)); rg = RG(seed); ns = 25; t = np.linspace(0, 1, ns); sub = 8
    def S(x, t_): r = (x - x0) / (x1 - x0) * nr; sag = .030 * np.sin(np.pi * (r % 1)) ** 2 * np.sin(np.pi * np.clip(t_, 0, 1)); yy = y - proj * t_ + 0 * x; return np.c_[x, yy, z - drop * t_ - sag - .06 * np.sin(np.pi * t_) * .5 + .006 * np.sin(x * 9 + t_ * 7 + seed)]
    for i in range(n):
        xs = x0 + w * (i + np.linspace(0, 1, sub + 1)); X, Tt = np.meshgrid(xs, t); V = S(X.ravel(), Tt.ravel()); cc = np.array(cs[i % 2]); f = lambda P: cc * (1 - .28 * (fb(P, 2.2, seed) - .35) - .16 * vn(P * [1, .1, .1], 14, seed + 2) * np.clip((z - P[:, 2]) / drop, 0, 1))[:, None]; m.add(V, gridf(sub + 1, ns)[:, ::-1], "cloth", uv=V[:, [0, 1]] * [1, 1.15], col=np.clip(f(V), 0, 1), sm=True)
        q = np.linspace(0, 1, 17); u = x0 + w * (i + q); zt = z - drop + .005 - .0 * q; sc = val - .055 + .055 * np.sqrt(np.maximum(1 - (2 * q - 1) ** 2, 0)); swing = .012 * np.sin(u * 5 + seed); V = np.r_[np.c_[u, y - proj + 0 * u, S(u, 1.)[:, 2]], np.c_[u, y - proj - .004 + swing * .5, S(u, 1.)[:, 2] - sc * .5], np.c_[u, y - proj + swing, S(u, 1.)[:, 2] - sc]]; m.add(V, gridf(17, 3)[:, ::-1], "cloth", uv=V[:, [0, 2]], col=np.clip(cc * .95 * (1 - .2 * vn(V, 5, seed))[:, None], 0, 1), sm=True)
    for x, s in ((x0, -1), (x1, 1)) if ends else (): c = np.array(cs[0]) * .9; q = S(np.full(ns, x), t); b_ = np.c_[np.full(ns, x), q[:, 1], np.full(ns, z - drop - .0)]; V = np.r_[q, b_]; m.add(V, gridf(ns, 2) if s < 0 else gridf(ns, 2)[:, ::-1], "cloth", uv=V[:, [1, 2]], col=c)
    for i in range(nr + 1): x = x0 + (x1 - x0) * i / nr + (.015 if i == 0 else -.015 if i == nr else 0); m.tube([(x, y, z - .055), (x, y - proj + .03, z - drop - .045)], .012, "galv", (.6, .6, .6), n=6); 
    for x in (x0 + .02, x1 - .02): m.box(x - .018, x + .018, foot - .006, foot + .012, z - drop - .60, z - drop - .50, "galv", (.5, .5, .5), b=.002) if foot is not None else None; m.tube([(x, y if foot is None else foot, z - drop - .55), (x, y - proj + .03, z - drop - .03)], .012, "galv", (.55, .55, .55), n=6)
    m.tube([(x0, y - proj + .013, z - drop - .011), (x1, y - proj + .013, z - drop - .011)], .011, "galv", (.6, .6, .6), n=8); [m.tube([(x0 + w * i + .0005, y - proj + .013, z - drop - .011), (x0 + w * (i + 1) - .0005, y - proj + .013, z - drop - .011)], .0165, "cloth", np.array(cs[i % 2]) * .9, n=12, cap=False) for i in range(n)]
    for i in range(n):          # the pocket the front bar runs in: closed at the back, no light between bar and cloth
        u = x0 + w * (i + np.linspace(0, 1, 9)); t0 = 1 - .034 / proj; zt = S(u, t0)[:, 2] + .004; m.add(np.r_[np.c_[u, 0 * u + y - proj + .034, zt], np.c_[u, 0 * u + y - proj + .031, S(u, 1.)[:, 2] - .030], np.c_[u, 0 * u + y - proj + .002, S(u, 1.)[:, 2] - .034]], gridf(9, 3), "cloth", uv=np.r_[np.c_[u, 0 * u], np.c_[u, 0 * u + .06], np.c_[u, 0 * u + .09]], col=np.array(cs[i % 2]) * .85, sm=False)
    m.tube([(x0, y + .03, z + .02), (x1, y + .03, z + .02)], .05, "metal", (.085, .090, .085), n=20)
    for x, s in ((x0, -1), (x1, 1)): m.box(min(x, x + s * .010), max(x, x + s * .010), y - .040, y + .13, z - .048, z + .088, "metal", (.060, .066, .060), b=.003); m.push(Tm(x + s * .010, y + .03, z + .02, ry=s * 90)); m.lathe([(.017, 0), (.017, .007), (.013, .011), (.0004, .011)], "metal", (.12, .12, .11), n=14); m.pop()          # iron cheek with the axle in it: the roll never shows its cut end
# ---------- things on walls
def downpipe(m, x, z0, z1, y=0., r=.045, col=(.42, .43, .42), mt="galv", shoe=True):
    m.tube([(x, y - .07, z1), (x, y - .07, z0 + .25)] + ([(x, y - .075, z0 + .17), (x, y - .14, z0 + .09), (x, y - .20, z0 + .07)] if shoe else []), r, mt, col, n=10)
    for z in np.arange(z0 + .5, z1, 1.9): m.box(x - r - .02, x + r + .02, y - .075, y, z, z + .035, mt, np.array(col) * .85, b=.002); m.lathe([(r + .006, z + .5), (r + .006, z + .56)], mt, col, n=10, at=(x, y - .07, 0))
def hopper(m, x, z, y=0., col=(.42, .43, .42)): m.lathe([(.05, z - .25), (.06, z - .2), (.13, z), (.14, z), (.14, z + .05), (.12, z + .05)], "galv", col, n=4, at=(x, y - .11, 0), a0=math.pi / 4, sm=False)
def aircon(m, x, z, y=0., col=(.68, .65, .57)):
    m.box(x - .30, x + .30, y - .40, y + .05, z, z + .40, "metal", col, b=.012)
    for i in range(11): m.box(x - .26, x + .26, y - .405, y - .397, z + .04 + i * .03, z + .052 + i * .03, "metal", np.array(col) * .35, b=0)
    for s in (-1, 1): m.tube([(x + s * .24, y - .36, z), (x + s * .24, y, z - .28)], .010, "iron", (.3, .3, .3), n=6); [m.box(x + s * .3005 - .001, x + s * .3005 + .001, y - .33 + j * .05, y - .30 + j * .05, z + .1, z + .3, "metal", np.array(col) * .3, b=0) for j in range(4)]
def cable(m, P, r=.007, col=(.03, .03, .03), sag=0., n=10):
    P = np.asarray(P, float); Q = []
    for a, b_ in zip(P, P[1:]): t = np.linspace(0, 1, n if sag else 2)[:, None]; q = a + (b_ - a) * t; q[:, 2] -= sag * 4 * (t * (1 - t))[:, 0]; Q.append(q if not Q else q[1:])
    m.tube(np.concatenate(Q), r, "rubber", col, n=6)
def meter(m, x, z, y=0.): m.box(x - .13, x + .13, y - .10, y, z, z + .42, "metal", (.42, .44, .45), b=.01); m.push(Tm(x, y - .10, z + .27, rx=90)); m.lathe([(.085, 0), (.085, .05), (.06, .075), (.001, .08)], "gloss", (.35, .38, .38), n=18); m.pop(); m.tube([(x, y - .05, z + .42), (x, y - .05, z + 2.6)], .02, "galv", (.5, .5, .5), n=8); m.tube([(x, y - .05, z), (x, y - .05, z - .8)], .02, "galv", (.45, .45, .45), n=8)
def vent(m, x, z, y=0., s=.3, col=(.5, .5, .48)):
    m.box(x - s / 2, x + s / 2, y - .03, y + .01, z, z + s, "metal", col, b=.004); [m.quad((x - s / 2 + .02, y - .045, z + .03 + i * .035), (x + s / 2 - .02, y - .045, z + .03 + i * .035), (x + s / 2 - .02, y - .025, z + .06 + i * .035), (x - s / 2 + .02, y - .025, z + .06 + i * .035), "metal", np.array(col) * .8) for i in range(int((s - .05) / .035))]
def fire_escape(m, xs, zs, w=2.6, y=0., col=(.05, .05, .05), ladder=True):
    """iron balconies at heights zs with slanting stairs between, xs = left edge"""
    d = 1.0; I = lambda P, r=.012: m.tube(P, r, "iron", col, n=6)
    for k, z in enumerate(zs):
        for s in np.arange(xs + .02, xs + w, .06): m.box(s, s + .025, y - d, y - .05, z - .012, z, "iron", col, b=0)
        for yy in (y - d, y - d / 2, y - .06): m.box(xs, xs + w, yy - .015, yy + .015, z - .06, z - .012, "iron", col, b=.002)
        for x in (xs + .08, xs + w - .08): m.tube([(x, y - d + .05, z - .05), (x, y - .02, z - .75)], .016, "iron", col, n=6); m.box(x - .02, x + .02, y - .012, y, z - .85, z - .6, "iron", col, b=.002)
        for h in (.45, .95): I([(xs, y - .02, z + h), (xs, y - d, z + h), (xs + w, y - d, z + h), (xs + w, y - .02, z + h)], .012)
        for x in np.arange(xs, xs + w + .01, .13): I([(x, y - d, z), (x, y - d, z + .95)], .006)
        for yy in np.arange(y - d + .13, y - .1, .13): I([(xs, yy, z), (xs, yy, z + .95)], .006); I([(xs + w, yy, z), (xs + w, yy, z + .95)], .006)
        if k:
            z0 = zs[k - 1]; n = int((z - z0) / .22); a, b_ = (xs + .35, xs + w - .55) if k % 2 else (xs + w - .35, xs + .55)
            for yy in (y - d + .12, y - d + .58): m.box(-.0, .0, 0, 0, 0, 0, "iron") if False else m.tube([(a, yy, z0), (b_, yy, z)], .018, "iron", col, n=5); m.tube([(a, yy, z0 + .8), (b_, yy, z + .8)], .010, "iron", col, n=5)
            for i in range(1, n): t = i / n; m.box(a + (b_ - a) * t - .09, a + (b_ - a) * t + .09, y - d + .12, y - d + .58, z0 + (z - z0) * t - .01, z0 + (z - z0) * t + .01, "iron", col, b=.002)
    if ladder:
        x = xs + w - .5; z = zs[0]
        for s in (-.2, .2): m.tube([(x + s, y - d - .05, z + .9), (x + s, y - d - .05, z - 1.55)], .014, "iron", col, n=6)
        for i in range(10): m.tube([(x - .2, y - d - .05, z + .8 - i * .26), (x + .2, y - d - .05, z + .8 - i * .26)], .009, "iron", col, n=6)
def roof(m, b, D, rg, z, par, lo=.55):
    """flat roof with parapets on all sides, seen from the hill and from upper floors"""
    W = b.W; T = .28; m.quad((T, T, z + .12), (W - T, T, z + .12), (W - T, D - T, z), (T, D - T, z), "gravel" if rg.random() < .5 else "tar", col=lambda P: (1.6 - .7 * fb(P, .35, 3))[:, None] * np.array([.62, .60, .56]), n=(8, 14))
    ow = str(b.k.get("own", "")) + str(b.k.get("corner", "")); e0, e1 = .08 * ("L" in ow), .08 * ("R" in ow)      # sides drawn as fronts are higher: keep the coping inside them
    for x0, x1, y0, y1, h in ((e0 + .02, T, .06, D - .02, lo), (W - T, W - e1 - .02, .06, D - .02, lo), (T, W - T, D - T, D - .02, .30)): m.box(x0, x1, y0, y1, z - .3, z + h, "common", (.8, .8, .8), b=0); L = max(x1 - x0, y1 - y0); n = max(1, int(L / .6)); [m.box(*((x0 - .03, x1 + .03, y0 + (y1 - y0) * i / n + .003, y0 + (y1 - y0) * (i + 1) / n - .003) if y1 - y0 > x1 - x0 else (x0 + (x1 - x0) * i / n + .003, x0 + (x1 - x0) * (i + 1) / n - .003, y0 - .03, y1 + .03)), z + h, z + h + .06, "matte", np.array((.30, .12, .07)) * rg.uniform(.75, 1.2), b=.012) for i in range(n)]
    m.box(T, W - T, .22, .30, z - .1, z + par, "common", (.75, .75, .75), b=0)
    for i in range(int(rg.integers(1, 3))):                                       # chimneys on the party walls
        x = .35 if rg.random() < .5 else W - .35; y = rg.uniform(.25, .85) * D; h = rg.uniform(1.0, 1.7); m.box(x - .28, x + .28, y - .42, y + .42, z - .2, z + h, "common", (.85, .8, .78), b=0); m.box(x - .33, x + .33, y - .47, y + .47, z + h, z + h + .10, "concrete", (.6, .57, .5), b=.01); [m.lathe([(.10, z + h + .1), (.085, z + h + .38), (.11, z + h + .40), (.11, z + h + .45), (.08, z + h + .45)], "matte", (.36, .15, .08), n=14, at=(x, y + s * .2, 0)) for s in (-1, 1)]
    for i in range(int(rg.integers(2, 5))): x, y = rg.uniform(1, W - 1), rg.uniform(.3, .92) * D; h = rg.uniform(.4, .9); m.lathe([(.12, z), (.06, z + .1), (.055, z + h)], "galv", (.5, .5, .5), n=12, at=(x, y, 0)); m.lathe([(.13, z + h - .02), (.12, z + h + .08), (.001, z + h + .16)], "galv", (.5, .5, .5), n=12, at=(x, y, 0))
    x, y = rg.uniform(1.6, W - 1.6), rg.uniform(.45, .75) * D; m.box(x - .5, x + .5, y - .6, y + .6, z, z + .55, "metal", (.45, .46, .46), b=.02)
    if rg.random() < .7: x, y = rg.uniform(1.5, W - 1.5), rg.uniform(.6, .85) * D; m.box(x - .55, x + .55, y - .45, y + .45, z + .15, z + 1.05, "metal", (.62, .61, .57), b=.02); [m.box(x - .5, x + .5, y - .455, y - .45, z + .25 + i * .07, z + .28 + i * .07, "metal", (.2, .2, .2), b=0) for i in range(10)]; m.push(Tm(x, y, z + 1.05)); m.lathe([(.36, 0), (.36, .06), (.3, .07)], "metal", (.4, .4, .4), n=20); m.pop()
    if rg.random() < .5:                                                            # aerial
        x, y = rg.uniform(1, W - 1), rg.uniform(.2, .6) * D; m.tube([(x, y, z), (x, y, z + 3.0)], .018, "galv", (.5, .5, .5), n=6); [m.tube([(x - w, y, z + h), (x + w, y, z + h)], .006, "galv", (.6, .6, .6), n=5) for w, h in ((.7, 2.95), (.6, 2.75), (.5, 2.55), (.42, 2.35))]
