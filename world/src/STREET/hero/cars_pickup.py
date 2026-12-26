"""old stepside pickup of the early sixties (679354, one-piece low model: doors, bonnet and grille slots are cut here; lettering and badges are gone because all paint is new): sun-bleached red, white bumpers, wooden bed with things on it"""
from carkit import *
FRONT = bool(os.environ.get("FRONT"))
UP = .015; X0 = -.038
WH0 = [(sx * .795, y) for sx in (-1, 1) for y in (-1.652, 1.278)]
def make(text=None, dz=None):
    PT = GC.parts(ROOT + "/assets/other/objaverse/679354c151984747bb74310ec5af8995.glb", 4.85, 0, ()); WH = WH0; R = .358; red, white = np.array([.26, .042, .028]), np.array([.50, .48, .42]); wm = np.load(ROOT + "/world/src/STREET/hero/pickup_parts.npy"); im = None
    s = Car(63, WH, R, red, dust=1.1, mud=1.1, rust=1.25, arch=.40, wave=.006, xside=.7); s.dz = np.zeros(4) if dz is None else dz; r = s.r; lift = np.array([-X0, 0, UP])
    s.dents = [((-.95, 1.72, .80), (1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.16, .09), .018, 1.), ((.55, 2.38, .92), (0, -1, 0), ((1, 0, 0), (0, 0, 1)), (.22, .13), .014, 1.), ((.95, -2.05, .78), (-1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.14, .10), .015, 1.)]
    def bleach(p): x, y, z = p[..., 0], p[..., 1], p[..., 2]; q = p.reshape(-1, 3); w = fbm(q * 2.1, 3, 31).reshape(z.shape); v = fbm(q * [30, 9, 30], 3, 32).reshape(z.shape); up = np.maximum(ss(1.02, 1.15, z) * (y < -.75), ss(1.66, 1.75, z)); return up * (.10 + .20 * ss(.35, .70, w) + .07 * ss(.5, .7, v)), 0 * z
    s.chips.append(bleach)
    door = rounded([(-.9325, .385, .04), (-.9325, 1.195, .03), (-.655, 1.205, .03), (-.680, 1.665, .05), (-.055, 1.665, .05), (.045, 1.375, .1), (.115, 1.19, .08), (.127, 1.08, .06), (.127, .385, .04)]); hood = rounded([(-1.2125, 1.6, .001), (-1.2125, .905, .02), (-3., .905, .001), (-3., 1.6, .001)])
    loops = [("door", door, (1, 2), lambda c, n: (c[:, 0] < -.45) & (n[:, 0] < -.25)), ("door", door, (1, 2), lambda c, n: (c[:, 0] > .45) & (n[:, 0] > .25)), ("hood", hood, (1, 2), lambda c, n: (c[:, 1] < -.95) & (c[:, 2] > .80))]
    glass = body = None
    for name, mat, P, N, UV, I in PT:
        if mat == "Glass": glass = (P[I] + lift, N[I], UV[I])
        elif mat == "Body": body = (P[I] + lift, N[I], UV[I])
        else: inner = (P[I] + lift, N[I], UV[I])
    p, n, u = body; n = resmooth(p, 42); u5 = np.concatenate([u, resmooth(p, 179)], -1); mp = p.mean(1); front = [c for c in comps(p) if p[c][..., 1].max() < -2.1 and p[c][..., 2].min() > .56]; assert len(front) == 1        # the model's grille with its lamp pots is one piece of its own: out. What lies behind is whole and red
    bump = [c for c in comps(p) if len(c) > 50 and p[c][..., 1].max() < -2.1 and p[c][..., 2].max() < .60]; assert len(bump) == 1; k = (wm == 1) & (mp[:, 1] < -1.6); k[bump[0]] = False; wm[k] = 0; wm[bump[0]] = 1; wm[front[0]] = 3
    k = (mp[:, 1] < -2.) & (mp[:, 2] > .56) & (mp[:, 2] < .84); n[k] = resmooth(p, 75)[k]                # the recess behind the panel: soft
    gone, wt, bed = wm == 3, wm == 1, wm == 2
    if FRONT: gone |= mp[:, 1] > -1.55                                         # quick look at the front only
    # own front panel: a long white shield with round ends, the lamps in the middle of the ends, 13 x 4 pressed slots, edge rolled over and led back to the body
    LX, LZ, RA, RE, RL = .752, .694, .117, .008, .0968; yf = lambda x, z: -(2.3165 + .11 * (z - .69)) + .044 * x ** 2; RX, Z0, Z1 = .636, .629, .771
    def on(V): x, z = V[..., 0], V[..., 1]; return np.stack([x, yf(x, z), z], -1), nrm(np.stack([.088 * x, -np.ones_like(x), -.11 * np.ones_like(x)], -1))
    def sheet(P_, N_, L=.034, flip=False):
        a, b = [(lambda Q: np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]))(np.stack([X[:-1, :-1], X[1:, :-1], X[1:, 1:], X[:-1, 1:]], 2).reshape(-1, 4, 3)) for X in (P_, N_)]; s.paint(a, b, np.zeros(a.shape[:2] + (2,)), base=white, L=L, flange=0, top=False)
    gx = np.linspace(-RX, RX, 27)
    for za, zb in ((LZ - RA + RE, Z0), (Z1, LZ + RA - RE)): sheet(*on(np.stack(np.meshgrid(gx, np.linspace(za, zb, 3), indexing="ij"), -1)))
    c0 = math.atan2(RA - RE, LX - RX); th = np.r_[np.linspace(-math.pi / 2, math.pi / 2, 37)[:-1], np.linspace(math.pi / 2, math.pi - c0, 9)[:-1], np.linspace(math.pi - c0, math.pi + c0, 13)[:-1], np.linspace(math.pi + c0, 1.5 * math.pi, 9)]; cs = np.stack([np.cos(th), np.sin(th)], 1); ro = np.where(th <= math.pi / 2 + 1e-9, RA - RE, np.minimum((RA - RE) / np.maximum(np.abs(cs[:, 1]), 1e-9), np.where(cs[:, 0] < -1e-9, (LX - RX) / np.maximum(-cs[:, 0], 1e-9), 9)))
    for sx in (-1, 1):
        V = np.array([sx * LX, LZ]) + cs[None] * np.array([sx, 1]) * (RL + (ro - RL)[None] * np.array([0, .25, .6, 1.])[:, None])[..., None]; sheet(*on(V)); io = np.stack([-cs[:, 0] * sx, 0 * th, -cs[:, 1]], -1); P_, N_ = on(V[0]); sheet(np.stack([P_, P_ + io * .0016 + [0, .0010, 0], P_ + io * .0022 + [0, .004, 0], P_ + io * .0022 + [0, .030, 0]]), np.stack([N_, nrm(N_ + io), io, io]))
    t = np.linspace(-math.pi / 2, math.pi / 2, 37); ol = np.concatenate([np.stack([LX + 0 * t, LZ + 0 * t, np.cos(t), np.sin(t)], 1), np.stack([np.linspace(LX, -LX, 33)[1:-1], np.full(31, LZ), np.zeros(31), np.ones(31)], 1), np.stack([-LX + 0 * t, LZ + 0 * t, -np.cos(t), -np.sin(t)], 1), np.stack([np.linspace(-LX, LX, 33)[1:-1], np.full(31, LZ), np.zeros(31), -np.ones(31)], 1)]); ol = np.r_[ol, ol[:1]]; oo = np.stack([ol[:, 2], 0 * ol[:, 2], ol[:, 3]], -1); P_, N_ = on(ol[:, :2] + ol[:, 2:] * (RA - RE)); Pr = [P_ + oo * RE * math.sin(a) + np.array([0, RE * (1 - math.cos(a)), 0]) for a in np.linspace(0, math.pi / 2, 6)]; Nr = [nrm(N_ * math.cos(a) + oo * math.sin(a)) for a in np.linspace(0, math.pi / 2, 6)]
    for y_ in (.35, .7, 1.): Pr.append(Pr[5] * [1, 0, 1] + np.array([0, 1, 0]) * (Pr[5][:, 1:2] * (1 - y_) + -2.160 * y_)); Nr.append(oo)
    sheet(np.stack(Pr), np.stack(Nr)); s.m.bx(-.70, .70, -2.262, -2.258, .60, .79, "iron", (.02, .02, .02), 0)
    ex = np.linspace(-.626, .626, 14); ez = np.linspace(.638, .762, 5); ex[0], ex[-1], ez[0], ez[-1] = -RX, RX, Z0, Z1; cx = np.linspace(-.626, .626, 27)[1::2]; cz = np.linspace(.638, .762, 9)[1::2]; HX, HZ, RR = (.626 / 13 - .0095), .0092, .0062; t4 = np.linspace(0, math.pi / 2, 6); sl = []; ou = []
    for k, (sx, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for t in t4 + k * math.pi / 2: sl.append((sx * (HX - RR) + RR * math.cos(t), sz * (HZ - RR) + RR * math.sin(t), math.cos(t), math.sin(t))); ou.append((sx, sz))
        if k % 2 == 0:
            for t in np.linspace(1, -1, 9)[1:-1]: sl.append((sx * t * (HX - RR), sz * HZ, 0, sz)); ou.append((sx * t, sz))
    sl = np.array(sl + sl[:1]); ou = np.array(ou + ou[:1], float); W_ = []
    for i in range(13):
        for j in range(4):
            c = np.array([cx[i], cz[j]]); a, b = np.array([ex[i], ez[j]]), np.array([ex[i + 1], ez[j + 1]]); W_.append(np.stack([a + (b - a) * (ou * .5 + .5), c + sl[:, :2] + sl[:, 2:] * .0034, c + sl[:, :2] + sl[:, 2:] * .0015, c + sl[:, :2]]))
    W_ = np.stack(W_); P_, N_ = on(W_); io = np.stack([-sl[:, 2], 0 * sl[:, 0], -sl[:, 3]], -1); P_[:, 2, :, 1] += .0005; P_[:, 3, :, 1] += .0022; N_[:, 2] = nrm(N_[:, 2] + io * .45); N_[:, 3] = nrm(N_[:, 3] * .7 + io); T3 = lambda X: (lambda Q: np.concatenate([Q[:, [0, 1, 2]], Q[:, [0, 2, 3]]]))(np.stack([X[:, :-1, :-1], X[:, 1:, :-1], X[:, 1:, 1:], X[:, :-1, 1:]], 3).reshape(-1, 4, X.shape[-1]))
    a, b = T3(P_), T3(N_); s.paint(a, b, np.zeros(a.shape[:2] + (2,)), base=white, tess=False, flange=0, top=False); a = np.stack([P_[:, 3], P_[:, 3] + [0, .005, 0], P_[:, 3] + [0, .024, 0]], 1)
    k = np.array([.55, .22, .03])[None, :, None, None]; s.m.quads(T3(a), "carpaint", T3(white * k * np.ones(a.shape)), T3(np.broadcast_to(io, a.shape)))
    [s.m.bx(x - .05, x + .05, -2.270, -2.262, .60, .79, "iron", (.035, .033, .03), 0) for x in (-.45, -.15, .15, .45)]
    k = wt & ~gone
    if k.any(): s.paint(p[k], n[k], u[k], base=white, top=False)
    k = ~(gone | wt | bed)
    gp = GC.tess(*glass, .05)[0].reshape(-1, 3); gp = gp[gp[:, 2] > 1.0]
    def pane(q): return np.concatenate([np.sqrt(((q[i:i + 2000, None] - gp[None]) ** 2).sum(2).min(1)) for i in range(0, len(q), 2000)]) < .045 if len(q) else np.zeros(0, bool)
    near = lambda O_, ax, q: np.abs(sdist(q[:, list(ax)], O_)) < .0045
    for nm, q, m_, w in cut(p[k], n[k], u5[k], loops):
        L = [a for a in loops if a[0] == nm] if nm != "body" else loops; s.paint(q, m_, w, seam=lambda pt: np.any([near(a[1], a[2], pt) for a in L], 0), gasket=pane, bare=lambda e: (np.abs(e[:, 0]) < .66) & (e[:, 1] > .3) & (e[:, 2] > .60))
    # glass: windows; round lamp faces become proper lamps
    for c in comps(glass[0]):
        q = glass[0][c].reshape(-1, 3); a, b = q.min(0), q.max(0); mid = (a + b) / 2
        if mid[1] < -2.0 and mid[2] < .9: s.roundhead(math.copysign(LX, mid[0]), yf(LX, LZ) + .002, LZ, .090)
        elif mid[1] > 1.9:
            with s.m.at(M=trans(mid[0], b[1] + .001, mid[2]) @ rotz(math.pi)): rr = np.linspace(0, .044, 9); th = np.linspace(0, PI2, 37); X = np.array([[(v * math.cos(t), -.010 * (1 - (v / .044) ** 2), v * math.sin(t)) for t in th] for v in rr]); w_ = np.sin(rr / .0055 * math.pi)[:, None]; N_ = nrm(np.stack([X[..., 0] * 9 + .35 * w_ * np.cos(th), -np.ones(X.shape[:2]), X[..., 2] * 9 + .35 * w_ * np.sin(th)], -1)); s.m.quads(c4(X), "lampplastic", c4(np.array([.36, .010, .012]) * (.7 + .3 * w_)[..., None] * np.ones(X.shape)), c4(N_)); s.m.lathe([(.043, 0), (.043, .004), (.047, .006), (.050, .002), (.050, -.012)], "carchrome", (.8, .78, .74), 32, axis="-y")
        else: s.glass(glass[0][c], glass[1][c], glass[2][c], mid[1] < -.6 and abs(mid[0]) < .12)
    p, n, u = inner; keep = []
    for c in comps(p):
        q = p[c].reshape(-1, 3); m_ = (q.min(0) + q.max(0)) / 2; sz = np.ptp(q, axis=0)
        if any(np.hypot(m_[1] - wy, m_[2] - R) < .16 and abs(m_[0] - wx) < .22 and sz[2] < .80 for wx, wy in WH): continue       # the old wheels
        keep.append(c)
    seat = []; rest = []
    for c in keep: q = p[c].reshape(-1, 3); m_ = (q.min(0) + q.max(0)) / 2; (seat if len(c) < 100 and .4 < np.ptp(q[:, 0]) < .7 and abs(m_[1] + .25) < .2 and np.ptp(q[:, 2]) > .6 else rest).append(c)
    for c in seat: q, m_, w = GC.tess(p[c], n[c], u[c], .022, 0.); xm = p[c][..., 0].mean(); d = np.abs(((q[..., 0] - xm) / .062 + .5) % 1 - .5); g = ss(.0, .16, d); side = ss(.6, .9, np.abs(m_[..., 0])); g = g * (1 - side) + side; m2 = m_.copy(); m2[..., 0] += (1 - g) * np.sign(((q[..., 0] - xm) / .062 + .5) % 1 - .5) * .5 * (1 - side); s.m.quads(q, "vinyl", np.array([.150, .098, .062]) * (.45 + .55 * g)[..., None], nrm(m2), boxuv(q, m_))
    keep = np.concatenate(rest); q, m_, w = GC.tess(p[keep], n[keep], u[keep], .06, 0.); x, y, z = q[..., 0], q[..., 1], q[..., 2]; cab = (z.mean(1) > .55) & (np.abs(y.mean(1)) < 1.3) & (y.mean(1) < .3); s.m.quads(q[cab], "vinyl", np.array([.062, .055, .046]), m_[cab], boxuv(q[cab], m_[cab])); s.solid(q[~cab], m_[~cab], w[~cab], "iron", (.06, .052, .045), .08)
    # front turn lamps and the two air slots over the grille
    fy = lambda x, z: (lambda t: float(t[:, :, 1].mean(1).min()))(body[0][(np.abs(body[0][..., 0].mean(1) - x) < .16) & (np.abs(body[0][..., 2].mean(1) - z) < .10) & (body[0][..., 1].mean(1) < -1.9)])
    for sx in (-1, 1):
        F = trans(sx * .756, fy(sx * .756, .97) - .004, .967 + UP) @ rotz(sx * .10) @ rotx(.10); s.lens(F, .190, .054, "amber", ring=True, r=.014); F = np.eye(4); fr = body[0][body[0][..., 1].mean(1) < -2.]; e = .19; c_, dx, dz_ = [ray(fr, (sx * .235 + a, 0, .981 + b), 1).min() for a, b in ((0, 0), (e, 0), (0, .02))]; F[1, 0] = (dx - ray(fr, (sx * .235 - e, 0, .981), 1).min()) / (2 * e); F[1, 2] = (dz_ - c_) / .02; F[:3, 3] = sx * .235, c_ - .0012, .981
        with s.m.at(M=F): s.m.bx(-.19, .19, -.0022, .012, -.024, .024, "iron", (.012, .012, .012), .001); [s.m.bx(-.19, .19, -.0048, .006, h - .0015, h + .0015, "carpaint", white * .5, .001) for h in (-.010, .008)]; o = rounded([(-.195, -.028), (.195, -.028), (.195, .028), (-.195, .028)], .02); o = np.r_[o, o[:1]]; s.m.tube([(a, -.003, b) for a, b in o], .0045, "carchrome", (.8, .78, .74), 6)
    for sx in (-1, 1):                                                               # push-button door handles
        hy, hz = -.045, 1.062; X_ = ray(body[0], (0, hy, hz), 0); hx = X_.min() if sx < 0 else X_.max(); F = trans(hx, hy, hz) @ rotz(sx * math.pi / 2)
        t = np.linspace(-1, 1, 33); hd = np.stack([.085 * np.sign(t) * np.abs(t) ** .8, -.030 * (1 - np.abs(t) ** 5) ** .55 + .002, 0 * t], 1); X2 = ray(body[0], (0, hy, hz - .050), 0); sk = lambda y, z: (lambda q: float((q * sx).max()))(ray(body[0], (0, y, z), 0)); til = lambda y, z: trans(sx * sk(y, z), y, z) @ rotz(sx * math.pi / 2) @ rotx(math.atan((sk(y, z + .012) - sk(y, z - .012)) / .024)); F2 = til(hy, hz - .050)
        with s.m.at(M=F): s.m.tube(hd, .0080 + .0025 * (1 - t ** 4), "carchrome", (.82, .80, .76), 16); s.m.lathe([(.0125, -.004), (.0125, .003), (.0100, .012), (.0080, .0135), (0, .0138)], "carchrome", (.82, .80, .76), 28, -.115 * sx, 0, 0, axis="-y")
        for q in (-.085, .085):
            with s.m.at(M=til(hy + q, hz)): s.m.lathe([(.0150, -.004), (.0150, .0012), (.0125, .0028), (.0080, .0030)], "carchrome", (.80, .78, .74), 28, 0, 0, 0, axis="-y")
        s.lock(F2)
    # bed: weathered planks between steel strips
    q = body[0][bed]; n_bed = resmooth(q); fl = max(comps(q), key=lambda c: np.ptp(q[c][..., 0]) - np.ptp(q[c][..., 2])); zf = float(q[fl][..., 2].mean()); oth = np.ones(len(q), bool); oth[fl] = False; x0, x1, y0, y1 = -.627, .627, float(q[fl][..., 1].min()), 2.209; w_ = (x1 - x0) / 8      # floor between the side boards, the boxes over the wheels stay
    s.solid(q[oth], n_bed[oth], body[2][bed][oth], "carpaint", red * .8, .05)
    for i in range(8): s.m.bx(x0 + i * w_ + .009, x0 + (i + 1) * w_ - .009, y0, y1, zf - .012, zf + .006 + r.uniform(-.002, .002), "rawwood", np.array([.36, .32, .27]) * r.uniform(.72, 1.05), .003, "y")
    for i in range(9): s.m.bx(max(x0, x0 + i * w_ - .013), min(x1, x0 + i * w_ + .013), y0, y1, zf - .004, zf + .0085, "iron", (.13, .085, .06), .002)
    z = zf + .008                                                             # load: a tool box, three planks, a coil of rope, a bucket
    with s.m.at(x0 + .325, y0 + .20, z, .10): s.m.bx(-.28, .28, -.12, .12, 0, .17, "enamel", (.10, .16, .20), .006); s.m.bx(-.285, .285, -.125, .125, .172, .215, "enamel", (.11, .175, .215), .012); s.m.tube([(-.08, 0, .215), (-.08, 0, .245), (.08, 0, .245), (.08, 0, .215)], .006, "galv", (.6, .58, .52), 7); [s.m.bx(x - .018, x + .018, -.131, -.124, .135, .195, "galv", (.55, .53, .48), .002) for x in (-.17, .17)]
    for i, (x, a_) in enumerate(((.16, .02), (.33, -.035), (.24, .05))):
        with s.m.at(x, (y0 + y1) / 2 + .08 * i, z + (.028 if i == 2 else 0), a_): s.m.bx(-.07, .07, -.92, .80, 0, .026, "rawwood", np.array([.95, .82, .62]) * r.uniform(.75, 1.), .002, "y")
    t = np.linspace(0, 5 * PI2, 200); s.m.tube(np.stack([-.40 + (.17 + .012 * np.sin(t * .37)) * np.cos(t), y1 - .24 + (.17 + .010 * np.cos(t * .23)) * np.sin(t), z + .012 + .017 * (t / PI2) * .8 + .004 * np.sin(t * 1.7)], 1), .011, "cloth", (.46, .37, .23), 7)
    with s.m.at(.45, y1 - .24, z): s.m.lathe([(.0, .004), (.105, .004), (.108, 0), (.140, .25), (.146, .256), (.140, .260), (.134, .25), (.104, .010), (0, .010)], "galv", (.62, .60, .55), 28); s.m.tube([(.143 * math.cos(q), .143 * math.sin(q) * .5 + .10, .24 + .10 * math.sin(q) * 0 - .02 * math.sin(q)) for q in np.linspace(0, math.pi, 12)], .0030, "galv", (.5, .48, .44), 5)
    s.ends(); s.TP = s.TP[s.TP[:, 1] < .2]
    for i, (wx, wy) in enumerate(WH): s.wheel(i, W=.185, rim=.205, style="cap", steer=(.09 if wy < 0 else 0), paint=white * .9)
    zw = s.ws[:, 2].min(); s.wiper(-.52, -.06, zw + .045, (-.34, zw + .008)); s.wiper(.12, .58, zw + .045, (.30, zw + .008))
    s.plate(text, body[0][wt][..., 1].min() - .008, .462 + UP, 0, 0, "26 41 TR", "HARROW VALLEY", (.06, .05, .04), (.58, .44, .12)); s.plate(text, body[0][wt][..., 1].max() + .007, .49 + UP, 1, 0, "26 41 TR", "HARROW VALLEY", (.06, .05, .04), (.58, .44, .12)); s.leaves(10); s.tuck(); return s
