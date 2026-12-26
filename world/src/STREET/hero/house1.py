"""the house: walls, windows, door, roof, gutter. python + numpy only (build.py turns the builders into meshes)"""
from base import *
W, R, G, C, B_ = MB(1), MB(2), MB(3), MB(4), MB(5); TXT = []; STREAK = []                # walls + trims, roof, glass, cloth and rooms; raised letters; (side, u, z, length, half width, strength, rgb)
FC = {k: face((-W2, W2, 0, DP_), k) for k in "SENW"}
def siding(m, prof, z0, ops, col, e=LAPE, side="S"):
    # the boards are a mesh of their own (B_) that throws no sun shadow: the engine loses the 1 cm shadow under a board at some distance and it broke into dashes. The line under every board is painted instead, the wall behind throws the shadow of the house
    line = lambda z: np.interp(z, [e - .0125, e - .0095, e], [1., .36, .27])
    B_.M = m.M; r = m.np; top = max(z for _, z in prof); n = math.ceil((top - z0) / e); PT = np.array([[.012, .003], [-.0140, -.0004], [-.0168, .0022], [-.0172, .0085], [-.0126, .5 * e], [-.0059, e - .0125], [-.0054, e - .0095], [-.0052, .93 * e], [-.0040, e + .003], [-.0030, e + .015]]); s0 = r.uniform(0, 99); JX = [np.cumsum(np.concatenate([[-r.uniform(0, 3.2)], r.uniform(3.3, 3.75, 6)])) + (0 if side == 'S' else 4) - 4.4 for _ in range(60)]; RT = r.normal(0, 1, (60, 4, 5))
    for i in range(n):
        a0 = z0 + i * e; cuts = sorted({a0, min(a0 + e, top)} | {q for o in ops for q in (o["z0"], o["z1"]) if a0 + .002 < q < min(a0 + e, top) - .002})
        for a, b in zip(cuts, cuts[1:]):                                  # a course is cut where a window begins or ends
            tz = np.unique(np.clip(PT[:, 1], a - a0, b - a0)) if len(cuts) > 2 else PT[:, 1]; low = a == a0; Y_ = np.interp(tz, PT[1:, 1], PT[1:, 0]); PZ_ = np.stack([Y_, tz], 1)
            if low: PZ_ = np.concatenate([[[.012, .003]], np.stack([np.interp(tz[tz < b - a0 + 1e-6], PT[1:, 1], PT[1:, 0]), tz[tz < b - a0 + 1e-6]], 1)]) if len(cuts) > 2 else PT
            if b < a0 + e - 1e-6 and b < top - 1e-6: PZ_ = np.concatenate([PZ_, [[.012, b - a0]]])
            fd = np.clip((e - PZ_[:, 1]) / (.6 * e), 0, 1); fd[0] = 0 if low else fd[0]
            for A_, B, C_, D in segs(prof, ops, a, b):
                ed = [A_] + [q for q in JX[i % len(JX)] if A_ + .25 < q < B - .25] + [B]
                for j, (p, q) in enumerate(zip(ed, ed[1:])):
                    lift = -.0016 * (j % 2) - .0004; k = max(2, math.ceil((q - p) / .045)); xs = np.linspace(p, q, k + 1); t = np.clip((PZ_[:, 1] + a0 - a) / (b - a), 0, 1)[:, None]; lo, hi = A_ + (D - A_) * t, B + (C_ - B) * t; X = np.clip(xs[None], lo, hi); w = (noise2(xs * 1.7 + s0, i * 3.1, 2) - .5) * .0042 + (noise2(xs * 7 + s0, i * 5.7, 1) - .5) * .0011; sg = (noise2(xs * .8 + s0, i * 1.9 + 50, 1) - .5) * .0036
                    P = np.stack([X, PZ_[:, :1] + lift + w[None] * fd[:, None], a0 + PZ_[:, 1:] + sg[None] * fd[:, None]], -1); P[..., 2] = np.minimum(P[..., 2], top); c = np.asarray(col) * (1 + RT[i % 60, j % 4, 0] * .016) * np.array([1 + RT[i % 60, j % 4, 1] * .006, 1, 1 - RT[i % 60, j % 4, 2] * .010]); u0, v0 = RT[i % 60, j % 4, 3:] * 5; U = np.stack([X + u0, np.broadcast_to(PZ_[:, 1:] + v0, X.shape)], -1); extr(B_, P, "siding", c, np.broadcast_to(c * line(PZ_[:, 1])[:, None, None], P.shape), smooth=True, uvs=U, out=(0, -1, 0))
                    if q < B: K = slice(1 if low else 0, None); hx = P[K, -1]; o2 = np.array([0, -.0006 if j % 2 else -.0022, 0]); wd = np.array([.0011, 0, 0]); extr(m, np.stack([hx + o2 - wd, hx + o2 + wd], 1), "dark", (.20, .175, .13), out=(0, -1, 0))
    flat(m, prof, z0, 99, ops, .014, "dark", (.06, .055, .05), 3)
def corner(m, x, y, z0, z1, sx, sy):
    """outside corner post, two faces with a small groove"""
    t = .076; a = .024
    for ax in (0, 1):
        if ax == 0: b = (min(x + sx * a, x - sx * t), max(x + sx * a, x - sx * t), min(y + sy * a, y + sy * .002), max(y + sy * a, y + sy * .002), z0, z1)
        else: b = (min(x + sx * a, x + sx * .002), max(x + sx * a, x + sx * .002), min(y + sy * a, y - sy * t), max(y + sy * a, y - sy * t), z0, z1)
        m.boxes([b], "smooth", TR, .004, "z")
def rotbox(m, M, *a, **k):
    with m.at(M=M): m.bx(*a, **k)
def casing(m, x0, x1, z0, z1, side, c=.062, sill=True):
    m.boxes([(x0 - c, x0, -.031, .012, z0 - .004, z1 + c), (x1, x1 + c, -.031, .012, z0 - .004, z1 + c), (x0 - .001, x1 + .001, -.031, .012, z1, z1 + c)], "smooth", TR, .0045)
    j = tone(WALL, 1.02); m.boxes([(x0 - c - .010, x0 - c - .0005, -.0215, .01, z0 - .06, z1 + c + .010), (x1 + c + .0005, x1 + c + .010, -.0215, .01, z0 - .06, z1 + c + .010), (x0 - c - .010, x1 + c + .010, -.0235, .01, z1 + c + .0005, z1 + c + .0105)], "smooth", j, .0012)
    if sill:
        with m.at(0, 0, z0): rotbox(m, trans(0, -.012, -.016) @ rotx(.17), x0 - c - .022, x1 + c + .022, -.050, .055, -.016, .014, "smooth", tone(TR, .97), .005)
        m.bx(x0 - c, x1 + c, -.024, .01, z0 - .092, z0 - .036, "smooth", TR, .003)
        for q, a in ((x0 - c - .02, .26), (x1 + c + .02, .30), (x0 + .1, .10), (x1 - .13, .13)): STREAK.append((side, q, z0 - .06, W.rng.uniform(.5, 1.25), W.rng.uniform(.014, .035), a, (.62, .58, .50)))
        STREAK.append((side, (x0 + x1) / 2, z0 - .08, .28, (x1 - x0) * .55, .15, (.72, .67, .56)))
    m.boxes([(x0, x0 + .012, 0, .15, z0, z1), (x1 - .012, x1, 0, .15, z0, z1), (x0, x1, 0, .15, z1 - .012, z1), (x0, x1, .01, .16, z0 - .004, z0 + .012)], "smooth", tone(TR, .90), .001)
def wsash(m, x0, x1, z0, z1, y, d=.034, st=.044, top=.044, bot=.044, col=None):
    col = col or tone(TR, .93); m.boxes([(x0, x0 + st, y, y + d, z0, z1), (x1 - st, x1, y, y + d, z0, z1), (x0 + st - .001, x1 - st + .001, y + .0005, y + d - .0005, z0, z0 + bot), (x0 + st - .001, x1 - st + .001, y + .0005, y + d - .0005, z1 - top, z1)], "smooth", col, .004); pane(G, x0 + st, x1 - st, z0 + bot, z1 - top, y + d * .55)
def storm(m, x0, x1, z0, z1, screen=True, split=.5, alu=(.60, .60, .575)):
    """aluminium triple track storm window in front of the sash: upper glass, lower glass, insect screen over the lower half"""
    f = .027; zm = z0 + (z1 - z0) * split; m.boxes([(x0 - .010, x0 + f, -.0415, -.012, z0 + .004, z1 + .010), (x1 - f, x1 + .010, -.0415, -.012, z0 + .004, z1 + .010), (x0 - .010, x1 + .010, -.041, -.012, z1 - f, z1 + .010), (x0 - .006, x1 + .006, -.041, -.012, z0 + .004, z0 + f + .006)], "alu", alu, .0025); m.bx(x0 + f, x1 - f, -.0395, -.016, zm - .013, zm + .015, "alu", tone(alu, .96), .003); m.boxes([(x0 + f - .002, x0 + f + .010, -.034, -.018, z0 + f, z1 - f), (x1 - f - .010, x1 - f + .002, -.034, -.018, z0 + f, z1 - f)], "alu", tone(alu, .82), .001)
    pane(G, x0 + f, x1 - f, zm + .012, z1 - f, -.030)
    if screen: pane(G, x0 + f, x1 - f, z0 + f, zm - .010, -.033, "screen", 0); m.boxes([(x0 + f - .001, x0 + f + .013, -.0365, -.031, z0 + f, zm - .010), (x1 - f - .013, x1 - f + .001, -.0365, -.031, z0 + f, zm - .010), (x0 + f, x1 - f, -.0365, -.031, z0 + f - .002, z0 + f + .013), (x0 + f, x1 - f, -.0365, -.031, zm - .024, zm - .010)], "alu", tone(alu, .9), .001)
    pane(G, x0 + f, x1 - f, z0 + f, zm - .008, -.022)
    for q in (x0 + f + .05, x1 - f - .05): m.bx(q - .012, q + .012, -.044, -.036, zm - .008, zm + .004, "alu", tone(alu, .7), .002)
    for z in np.arange(z0 + .12, z1, .33): [screw(m, q, -.0415, z) for q in (x0 + .006, x1 - .006)]
    for q in (.22, .75): m.bx(x0 + (x1 - x0) * q - .006, x0 + (x1 - x0) * q + .006, -.0418, -.039, z0 + .008, z0 + .013, "dark", (.05, .05, .05), 0)
def blind(m, a, b, z0, z1, y, tilt=1.05, col=(.66, .645, .59), crook=()):
    p = .0425; n = int((z1 - .05 - z0) / p); z = z0 + .02 + np.arange(n) * p; J = np.linspace(a, b, 9); r = m.np
    for i in range(n):
        t = tilt + r.normal(0, .035); q = np.linspace(-1, 1, 5) * .0245; dip = (.012 * np.sin((J - a) / (b - a) * math.pi) if i in crook else 0) + r.normal(0, .0006); tl = r.normal(0, .0010) * (J - (a + b) / 2) * 2; P = np.stack([np.broadcast_to(J, (5, 9)), y + np.broadcast_to((q * math.cos(t) - .003 * (1 - (q / .0245) ** 2) * math.sin(t))[:, None], (5, 9)), z[i] - dip + tl + np.broadcast_to((q * math.sin(t) + .003 * (1 - (q / .0245) ** 2) * math.cos(t))[:, None], (5, 9))], -1); extr(m, P, "smooth", np.asarray(col) * r.uniform(.93, 1.03), smooth=True, out=(0, -1, .3))
    m.boxes([(a, b, y - .028, y + .028, z1 - .045, z1), (a, b, y - .024, y + .024, z0 - .010, z0 + .010)], "smooth", col, .004)
    for q in (a + (b - a) * .17, b - (b - a) * .17): m.boxes([(q - .009, q + .009, y - .0275, y - .0265, z0, z1 - .02)], "cloth", tone(col, .92), 0)
    m.tube([(b - .06, y - .035, z1 - .03), (b - .062, y - .037, z0 + (z1 - z0) * .42)], .0016, "cloth", (.6, .58, .5), 5); m.lathe([(0, 0), (.006, .002), (.008, .02), (.003, .03)], "smooth", (.6, .58, .5), 8, b - .062, y - .037, z0 + (z1 - z0) * .42 - .028)
def drape(m, a, b, z0, z1, y, col, pitch=.095, amp=.034, seed=0., mat="cloth"):
    """hanging curtain with pleats that open out towards the hem"""
    n = max(24, int((b - a) / .009)); xs = np.linspace(a, b, n + 1); K = 9; zz = np.linspace(z0, z1, K); ph = xs / pitch * 6.283 + seed + 1.7 * np.sin(xs * 5.1 + seed) + .8 * np.sin(xs * 13 + seed * 2); P = np.zeros((K, n + 1, 3))
    for i, z in enumerate(zz): t = (z - z0) / (z1 - z0); s = amp * (1.1 - .45 * t); P[i] = np.stack([xs + .010 * np.cos(ph + .5 * np.sin(z * 3)) * (1 - .4 * t), y + s * np.sin(ph + .35 * np.sin(z * 2.3 + xs * 3)) + .3 * s * np.sin(ph * 2.1 + z), np.full(n + 1, z) + (.006 * np.sin(xs * 4 + seed) if i == 0 else 0)], 1)
    extr(m, P, mat, col, smooth=True, out=(0, -1, 0))
def room(m, x0, x1, z0, z1, y0, y1, wall=(.30, .27, .21), floor=(.14, .085, .05)):
    """dim room behind the glass"""
    a = lambda *p: np.array(p, float)
    m.quads([[a(x0, y1, z0), a(x1, y1, z0), a(x1, y1, z1), a(x0, y1, z1)]], "plaster", wall, out=(0, -1, 0)); m.quads([[a(x0, y0, z0), a(x0, y1, z0), a(x0, y1, z1), a(x0, y0, z1)]], "plaster", tone(wall, .9), out=(1, 0, 0)); m.quads([[a(x1, y0, z0), a(x1, y1, z0), a(x1, y1, z1), a(x1, y0, z1)]], "plaster", tone(wall, .9), out=(-1, 0, 0)); m.quads([[a(x0, y0, z1), a(x1, y0, z1), a(x1, y1, z1), a(x0, y1, z1)]], "plaster", (.55, .53, .47), out=(0, 0, -1)); m.quads([[a(x0, y0, z0), a(x1, y0, z0), a(x1, y1, z0), a(x0, y1, z0)]], "floorwood", floor, out=(0, 0, 1))
O = lambda x0, x1, z0, z1, c=.074, lo=.094: dict(x0=x0 - c, x1=x1 + c, z0=z0 - lo, z1=z1 + c, x=(x0 + x1) / 2)
# ------------------------------------------------------------ front wall
PX, PW, PZ = -2.57, 2.20, (.90, 2.22); KX, KW, KZ = 2.30, .80, (1.14, 2.22); DX, DW = -.36, .93; DZ = (.115, 2.17)
k0 = (KX - KW - .045, KX - .045); k1 = (KX + .045, KX + KW + .045); FL = .17                                       # floor inside
def front():
    m = W; M, L = FC["S"]
    with m.at(M=M @ trans(L / 2, 0, 0)), G.at(M=M @ trans(L / 2, 0, 0)), C.at(M=M @ trans(L / 2, 0, 0)):
        ops = [O(PX - PW / 2, PX + PW / 2, *PZ), O(k0[0], k1[1], *KZ), dict(x0=DX - DW / 2 - .074, x1=DX + DW / 2 + .074, z0=-1, z1=DZ[1] + .074, x=DX)]
        siding(m, [(-W2 + .02, 2.52), (W2 - .02, 2.52)], .125, ops, WALL)
        # picture window: fixed middle light, sliding wing at each side, aluminium frame of its time
        x0, x1 = PX - PW / 2, PX + PW / 2; z0, z1 = PZ; casing(m, x0, x1, z0, z1, "S"); a, b = x0 + PW * .235, x1 - PW * .235; al = (.60, .60, .57)
        m.boxes([(x0 - .008, x1 + .008, -.040, -.012, z1 - .030, z1 + .008), (x0 - .008, x1 + .008, -.044, -.012, z0 + .002, z0 + .036), (x0 - .008, x0 + .030, -.040, -.012, z0, z1), (x1 - .030, x1 + .008, -.040, -.012, z0, z1), (a - .028, a + .028, -.043, .02, z0 + .03, z1 - .03), (b - .028, b + .028, -.043, .02, z0 + .03, z1 - .03)], "alu", al, .003); pane(G, a + .02, b - .02, z0 + .03, z1 - .025, -.012, k=.0015)
        for p, q in ((x0 + .026, a - .024), (b + .024, x1 - .026)): m.boxes([(p, p + .024, -.026, -.010, z0 + .034, z1 - .028), (q - .024, q, -.026, -.010, z0 + .034, z1 - .028), (p, q, -.026, -.010, z0 + .034, z0 + .062), (p, q, -.026, -.010, z1 - .055, z1 - .028)], "alu", tone(al, .93), .002); pane(G, p + .02, q - .02, z0 + .058, z1 - .05, -.018); pane(G, p + .004, q - .004, z0 + .036, z1 - .03, -.034, "screen", 0); m.boxes([(p, p + .010, -.037, -.032, z0 + .036, z1 - .03), (q - .010, q, -.037, -.032, z0 + .036, z1 - .03)], "alu", tone(al, .85), .001)
        for q in np.linspace(x0 + .1, x1 - .1, 6): screw(m, q, -.040, z1 - .004)
        gr = (.27, .255, .205); sh = (.36, .355, .325)
        drape(C, x0 - .06, x0 + .42, z0 - .25, z1 + .06, .24, gr, seed=1.); drape(C, x1 - .50, x1 + .06, z0 - .25, z1 + .06, .245, gr, seed=4.); drape(C, x0 + .34, PX + .02, z0 - .22, z1 + .05, .21, sh, .062, .018, 2.); drape(C, PX - .02, x1 - .42, z0 - .22, z1 + .05, .20, sh, .058, .018, 7.); C.tube([(x0 - .1, .23, z1 + .075), (x1 + .1, .23, z1 + .075)], .010, "brass", (.4, .33, .2), 8); room(C, -4.25, -1.05, FL, 2.42, .16, 4.2)
        with C.at(a + .30, .118, z0 + .010):                                       # small table lamp behind the glass: glazed foot, linen shade a little askew
            C.lathe([(0, 0), (.052, 0), (.055, .006), (.050, .014), (.024, .022), (.030, .034), (.052, .060), (.060, .088), (.054, .116), (.030, .142), (.014, .152), (.011, .172), (0, .173)], "smooth", (.10, .15, .155), 40); C.tube([(0, 0, .17), (0, 0, .235)], .005, "oldbrass", (.6, .48, .25), 8)
            with C.at(M=roty(.035)): C.lathe([(.098, .165), (.062, .318), (.0605, .318), (.0965, .165)], "cloth", (.50, .455, .345), 44); C.lathe([(.0985, .163), (.0995, .169), (.0975, .171)], "cloth", (.36, .31, .22), 44)
        # kitchen: two double hung windows with storms, venetian blinds
        for i, (p, q) in enumerate((k0, k1)):
            z0, z1 = KZ; zm = (z0 + z1) / 2; storm(m, p, q, z0, z1); wsash(m, p + .012, q - .012, zm - .015, z1 - .012, .035, bot=.034); wsash(m, p + .012, q - .012, z0 + .012, zm + .019, .072, top=.034, bot=.062); blind(C, p + .02, q - .02, z0 + (.03 if i == 0 else .215), z1 - .02, .165, 1.15 if i == 0 else .75, crook=(9, 10) if i else ())
        casing(m, k0[0], k1[1], *KZ, "S"); m.bx(k0[1], k1[0], -.031, .15, KZ[0], KZ[1], "smooth", TR, .004); C.bx(k1[0] - .01, k1[1] + .01, .1585, .275, KZ[0] - .010, KZ[0] + .012, "smooth", tone(TR, .92), .003); room(C, -.2, 4.25, FL, 2.42, .16, 3.4, (.36, .33, .22), (.20, .17, .12))
        C.lathe([(.030, 0), (.034, .01), (.034, .10), (.012, .15), (.012, .19), (.015, .20)], "glossy", (.05, .16, .07), 36, k1[0] + .20, .228, KZ[0] + .012); C.lathe([(.05, 0), (.062, .10), (.066, .105), (.05, .10), (.04, .02)], "clay", (.42, .20, .12), 40, k1[1] - .20, .185, KZ[0] + .012); C.lathe([(.022, 0), (.026, .005), (.026, .07), (.018, .085), (.018, .095), (0, .097)], "smooth", (.62, .60, .52), 30, k1[0] + .33, .148, KZ[0] + .012)
        door_(m); stormdoor(m)
        # lantern, number, letter box between window and door
        lx = -1.165; coach(m, lx, 1.80); TXT.append((m.M @ trans(lx + .005, 0, 1.545), "155", .098)); lbox(m, lx - .01, 1.22); STREAK.extend([("S", lx - .17, 1.22, .7, .02, .22, (.66, .55, .42)), ("S", lx + .17, 1.21, .5, .018, .18, (.66, .55, .42)), ("S", lx, 1.72, .32, .05, .12, (.6, .56, .5))])
        m.bx(DX + DW / 2 + .115, DX + DW / 2 + .150, -.034, -.010, 1.17, 1.262, "brass", (.40, .30, .16), .004); m.lathe([(0, 0), (.0085, 0), (.0085, .004), (.006, .007), (0, .007)], "smooth", (.72, .70, .58), 12, DX + DW / 2 + .1325, -.034, 1.215, axis="-y")
        # slab edge of the house, dryer of leaves in front of it is garden work
        m.bx(-W2 + .012, W2 - .012, .004, .3, -.25, .118, "concrete", (.80, .77, .70), .004); m.bx(-W2, W2, -.010, .02, .116, .128, "alu", (.50, .50, .47), .001)
        for x, z in ((1.05, .02), (3.55, .02)): m.boxes([(x - .20, x + .20, -.004, .02, -.01, .105)], "iron", (.30, .30, .29), .002); m.boxes([(x - .18, x + .18, -.012, -.003, z + i * .016, z + i * .016 + .010) for i in range(5)], "iron", (.42, .41, .38), .001)
def medal(m, x, y, z, col, seed):
    """turned wooden rosette glued on the panel: beads and hollows in the door's own paint, the beads once picked out in dark grey, by now rubbed off here and there, dirt in the hollows, more of it at the bottom"""
    r = np.concatenate([np.linspace(.0005, .0205, 7), np.linspace(.0225, .104, 62), [.1055, .1072]]); a = np.linspace(0, 2 * math.pi, 73); R_, A_ = np.meshgrid(r, a, indexing="ij"); g = lambda c, w: np.exp(-np.abs((R_ - c) / w) ** 2.6); b1, b2, b3 = g(.0955, .0058), g(.0700, .0040), g(.0425, .0052); boss = np.sqrt(np.clip(1 - (R_ / .0215) ** 2, 0, 1)); h = .0032 * (R_ < .1065) + .0066 * b1 + .0046 * b2 + .0062 * b3 + .0062 * boss - .0016 * (g(.083, .004) + g(.056, .004) + g(.030, .005)); w = np.random.default_rng(seed); X, Z = R_ * np.cos(A_), R_ * np.sin(A_)
    n1, n2 = noise2(X * 16 + seed, Z * 16, 3, seed), noise2(X * 60, Z * 60 + seed, 2, seed + 1); keep = ss(.26, .60, n1 * .75 + n2 * .25 + w.uniform(-.02, .10)); ink = (np.exp(-((R_ - .0962) / .0040) ** 4) + .85 * np.exp(-((R_ - .0428) / .0036) ** 4) + .45 * np.exp(-((R_ - .0700) / .0022) ** 4)) * keep * w.uniform(.72, .90); dirt = (np.exp(-((R_ - .0870) / .0035) ** 2) + np.exp(-((R_ - .0560) / .006) ** 2) * .6 + np.exp(-((R_ - .0305) / .005) ** 2) + np.exp(-((R_ - .1062) / .002) ** 2)) * (.22 + .30 * n2) * (1.15 - .45 * np.sin(A_)); c = np.asarray(col) * (1 + .05 * (n1 - .5))[..., None]; c = c * (1 - np.clip(dirt, 0, .7)[..., None] * [.62, .68, .78]); c = c * (1 - np.clip(ink, 0, 1)[..., None]) + np.array([.115, .130, .138]) * np.clip(ink, 0, 1)[..., None]
    extr(m, np.stack([x + X, y - h, z + Z], -1), "smooth", col, c, smooth=True, out=(0, -1, 0))
def door_(m):
    x0, x1 = DX - DW / 2, DX + DW / 2; z0, z1 = DZ; c = .058; w = tone(TR, 1.0); m.boxes([(x0 - c, x0 + .002, -.034, .02, .07, z1 + c), (x1 - .002, x1 + c, -.034, .02, .07, z1 + c), (x0, x1, -.034, .02, z1, z1 + c)], "smooth", w, .010); m.boxes([(x0 - c - .010, x0 - c, -.021, .01, .07, z1 + c + .01), (x1 + c, x1 + c + .010, -.021, .01, .07, z1 + c + .01), (x0 - c - .01, x1 + c + .01, -.0225, .01, z1 + c, z1 + c + .01)], "smooth", tone(WALL, 1.0), .001); m.boxes([(x0, x0 + .032, -.004, .16, z0, z1), (x1 - .032, x1, -.004, .16, z0, z1), (x0, x1, -.004, .16, z1 - .032, z1)], "smooth", tone(w, .94), .003); m.boxes([(x0 + .032, x0 + .044, .012, .055, z0, z1 - .03), (x1 - .044, x1 - .032, .012, .055, z0, z1 - .03)], "rubber", (.5, .5, .48), .002)
    m.bx(x0 - .01, x1 + .01, -.062, .14, z0 - .034, z0 + .004, "alu", (.46, .44, .38), .004); m.boxes([(x0, x1, -.05 + i * .016, -.044 + i * .016, z0 + .003, z0 + .007) for i in range(5)], "alu", (.40, .38, .33), .001); m.bx(x0 - .02, x1 + .02, -.048, .10, .02, z0 - .033, "rawwood", (.40, .37, .32), .003)
    a, b, y = x0 + .034, x1 - .034, .057; zb, zt = z0 + .012, z1 - .036; w_, h_ = b - a, zt - zb; col = (.43, .505, .535); pw = .53; cx = (a + b) / 2; ps = [(zb + .165, zb + .69), (zb + .785, zb + 1.31), (zb + 1.405, zb + 1.93)]; ops = [dict(x0=cx - pw / 2, x1=cx + pw / 2, z0=p, z1=q) for p, q in ps]
    with m.at(0, y, 0):
        flat(m, [(a, zt), (b, zt)], zb, zt, ops, 0, "smooth", col, .05)
        for p, q in ps:
            l, r = cx - pw / 2, cx + pw / 2; mz = (p + q) / 2; rg = [(0, 0), (.010, .007), (.020, .007), (.034, .017)]                                                             # moulded frame round each square
            for (i0, d0), (i1, d1) in zip(rg, rg[1:]):
                A0, A1 = [(l + i0, d0, p + i0), (r - i0, d0, p + i0), (r - i0, d0, q - i0), (l + i0, d0, q - i0)], [(l + i1, d1, p + i1), (r - i1, d1, p + i1), (r - i1, d1, q - i1), (l + i1, d1, q - i1)]; [m.quads([[A0[k], A0[(k + 1) % 4], A1[(k + 1) % 4], A1[k]]], "smooth", col, out=(0, -1, 0)) for k in range(4)]
            m.quads([[(l + .034, .017, p + .034), (r - .034, .017, p + .034), (r - .034, .017, q - .034), (l + .034, .017, q - .034)]], "smooth", col, out=(0, -1, 0))
            medal(m, cx, .0175, mz, col, {0: 3, 1: 8, 2: 14}[ps.index((p, q))])
        m.boxes([(a, a + .001, 0, .044, zb, zt), (b - .001, b, 0, .044, zb, zt)], "smooth", col, 0); br = (.72, .56, .28); m.bx(a + .05, b - .05, -.0016, 0, zb + .02, zb + .148, "oldbrass", (.60, .47, .24), .0006); [screw(m, q, -.0016, zz, .003, "oldbrass", br) for q in (a + .06, cx, b - .06) for zz in (zb + .03, zb + .138)]
        s = a + .065; m.lathe([(0, 0), (.033, 0), (.033, .004), (.026, .009), (.013, .013), (.0115, .030), (.024, .040), (.0285, .050), (.026, .060), (.016, .066), (0, .067)], "oldbrass", br, 24, s, 0, .985, axis="-y"); m.lathe([(0, 0), (.030, 0), (.029, .006), (.024, .012), (.016, .013), (0, .013)], "oldbrass", br, 22, s, 0, 1.145, axis="-y"); m.bx(s - .0012, s + .0012, -.0138, -.012, 1.137, 1.152, "dark", (.03, .03, .03), 0); m.lathe([(0, 0), (.0085, 0), (.008, .003), (.005, .004), (0, .004)], "oldbrass", br, 12, cx, 0, 1.52, axis="-y")
        for z in (zb + .18, (zb + zt) / 2, zt - .2): m.lathe([(.006, 0), (.006, .09)], "brass", tone(br, .7), 8, b + .004, .004, z)
def stormdoor(m):
    """full glass storm door in front of the house door: white aluminium frame, rubber line, lever, closer, a little dust along the bottom"""
    x0, x1 = DX - DW / 2 + .004, DX + DW / 2 - .004; z0, z1 = DZ; z0 += .010; z1 -= .006; f, fb, ft = .058, .105, .070; ya, yb = -.036, -.008; w = tone(TR, 1.03); m.boxes([(x0, x0 + f, ya, yb, z0, z1), (x1 - f, x1, ya, yb, z0, z1), (x0 + f, x1 - f, ya, yb, z1 - ft, z1), (x0 + f, x1 - f, ya, yb, z0, z0 + fb)], "alu", w, .004); a, b, c, d = x0 + f, x1 - f, z0 + fb, z1 - ft
    m.boxes([(a, a + .007, ya + .004, ya + .010, c, d), (b - .007, b, ya + .004, ya + .010, c, d), (a, b, ya + .004, ya + .010, c, c + .007), (a, b, ya + .004, ya + .010, d - .007, d)], "rubber", (.5, .5, .5), .001); pane(G, a + .004, b - .004, c + .004, d - .004, ya + .012, k=.0025); m.boxes([(x0 + .004, x1 - .004, ya - .004, ya, z0 - .012, z0 + .016)], "rubber", (.5, .5, .48), .001)
    s = x0 + f / 2; br = (.62, .49, .26); m.bx(s - .012, s + .012, ya - .005, ya, 1.02, 1.17, "oldbrass", br, .002); m.tube([(s, ya - .004, 1.125), (s, ya - .036, 1.125), (s + .018, ya - .044, 1.122), (s + .085, ya - .040, 1.112)], .0062, "oldbrass", br, 10); m.lathe([(0, 0), (.008, 0), (.008, .006), (0, .007)], "oldbrass", br, 12, s, ya - .005, 1.048, axis="-y")
    m.boxes([(x1 + .002, x1 + .012, -.040, -.030, zz, zz + .075) for zz in (z0 + .22, (z0 + z1) / 2, z1 - .28)], "alu", tone(w, .9), .003)      # hinges
    zc = z0 + .245; m.tube([(x1 - .02, .010, zc), (x1 - .34, .004, zc)], .0125, "alu", (.42, .42, .40), 14); m.tube([(x1 - .34, .004, zc), (x1 - .47, -.004, zc)], .0045, "galv", (.6, .6, .58), 8); m.bx(x1 - .50, x1 - .45, -.008, .004, zc - .02, zc + .02, "alu", (.5, .5, .48), .002)
def coach(m, x, z):
    """brass and glass coach lamp, a little crooked"""
    br = (.55, .42, .22)
    with m.at(M=trans(x, -.012, z) @ roty(.03)), G.at(M=trans(x, -.012, z) @ roty(.03)):
        m.lathe([(0, 0), (.040, 0), (.040, .006), (.030, .012), (.022, .014), (0, .015)], "oldbrass", br, 56, 0, 0, -.02, axis="-y"); m.tube([(0, -.012, -.02), (0, -.028, -.030), (0, -.045, -.045), (0, -.060, -.0605), (0, -.075, -.075), (0, -.090, -.0835), (0, -.105, -.0860), (0, -.114, -.0825), (0, -.118, -.0745)], .0075, "oldbrass", br, 16); c = (0, -.118); P6 = lambda r, z_: [(c[0] + r * math.cos(t), c[1] + r * math.sin(t), z_) for t in np.arange(6) * math.pi / 3 + math.pi / 6]
        m.lathe([(0, -.075), (.018, -.072), (.044, -.060), (.048, -.052), (.040, -.048), (0, -.0485)], "oldbrass", br, 6, *c, 0, a0=math.pi / 6, a1=math.pi / 6 + 2 * math.pi); lo, hi = P6(.044, -.050), P6(.066, .115)
        for i in range(6):
            j = (i + 1) % 6; m.tube([lo[i], hi[i]], .0032, "oldbrass", br, 6); G.quads([[lo[i], lo[j], hi[j], hi[i]]], "glass", (1, 1, 1), uv=[[(0, 0), (1, 0), (1, 1), (0, 1)]], out=(lo[i][0] + lo[j][0], lo[i][1] + lo[j][1] - 2 * c[1], 0)); [m.tube([p, q], .0032, "oldbrass", br, 6) for p, q in ((lo[i], lo[j]), (hi[i], hi[j]))]
        m.lathe([(.078, .112), (.074, .120), (.052, .142), (.030, .165), (.026, .168), (.028, .180), (.018, .192), (.010, .200), (.012, .208), (.006, .220), (0, .222)], "oldbrass", br, 6, *c, 0, a0=math.pi / 6, a1=math.pi / 6 + 2 * math.pi); m.lathe([(.010, -.050), (.011, .0), (.004, .005)], "smooth", (.62, .60, .50), 10, *c, 0); m.lathe([(.011, .0), (.021, .025), (.022, .040), (.014, .058), (0, .064)], "smooth", (.70, .69, .62), 14, *c, 0)
def lbox(m, x, z):
    """wall letter box, white enamel, lid not quite shut, post in it"""
    w, h, d = .17, .155, .095; c = (.66, .655, .61)
    with m.at(M=trans(x, -.016, z) @ roty(-.012)):
        m.boxes([(-w, w, -d, -d + .003, 0, h - .03), (-w, -w + .003, -d, 0, 0, h), (w - .003, w, -d, 0, 0, h), (-w, w, -d, 0, 0, .003), (-w, w, -.003, 0, 0, h + .03)], "enamel", c, .0014)
        with m.at(M=trans(0, 0, h) @ rotx(-.34)): m.bx(-w - .004, w + .004, -d - .010, .002, -.002, .002, "enamel", c, .0012); m.bx(-w - .004, w + .004, -d - .012, -d - .008, -.022, .002, "enamel", c, .0012)
        for a, y0, t, k in ((-.040, -.0865, .03, (.74, .73, .69)), (.030, -.0815, -.02, (.60, .66, .72))):                                    # two letters stand in front, below the edge
            with m.at(M=trans(a, y0, .007) @ roty(t)): m.bx(-.105, .105, 0, .0014, 0, .098, "paper", k, .0004)
        # a magazine and a long envelope lean from the back to the front and hold the lid open
        with m.at(M=trans(.052, -.0165, .0215) @ rotx(.560)): m.bx(-.080, .080, -.0050, .0, -.012, .198, "paper", (.52, .50, .44), .002); m.bx(-.0802, .0802, -.0056, -.0049, .128, .182, "paper", (.36, .10, .07), 0)
        with m.at(M=trans(-.060, -.0165, .0215) @ rotx(.560) @ roty(-.05)): m.bx(-.098, .098, .0004, .0016, .010, .176, "paper", (.70, .66, .55), .0004)
        # rolled newspaper on two wire holders: the wire runs round the roll, the roll hangs 4 mm under the box
        import real; cy, cz, R_ = -.100, -.0365, .0352
        for q in (-.10, .10): m.tube([(q, -.0640, .004), (q, -.0655, -.006)] + [(q, cy + R_ * math.cos(t), cz + R_ * math.sin(t)) for t in np.linspace(.42, -3.45, 24)] + [(q, -.1385, -.0170), (q, -.1430, -.0120)], .0026, "iron", (.45, .44, .42), 10)
        m.merge(real.roll(), trans(-.155, cy, cz) @ rotx(.6))
# ------------------------------------------------------------ gables and back
def gablewall(k):
    m = W; M, L = FC[k]; E = k == "E"; zt = lambda y: ZE + PITCH * (y + EO + .03) - .16
    with m.at(M=M), G.at(M=M), C.at(M=M):
        prof = [(.02, zt(.02)), (L / 2, zt(L / 2)), (L - .02, zt(.02))]; wins = [(2.55, 1.05, .74, 1.17, 0), (5.10, 1.05, .74, 1.17, 1), (3.72, 3.52, .72, 1.02, 2)] if E else [(2.2, 1.05, .74, 1.17, 0), (5.6, 1.35, .62, .85, 0), (3.88, 3.52, .72, 1.02, 2)]; ops = [O(x - w / 2, x + w / 2, z, z + h) for x, z, w, h, _ in wins]; vx, vz = L / 2, 5.06; ops.append(dict(x0=vx - .25, x1=vx + .25, z0=vz - .02, z1=vz + .52, x=vx))
        siding(m, prof, .125, ops, WALL, side=k); m.bx(.012, L - .012, .004, .3, -.35, .118, "concrete", (.78, .75, .68), .004); m.bx(0, L, -.010, .02, .116, .128, "alu", (.5, .5, .47), .001)
        for x, z, w, h, t in wins:
            p, q, z0, z1 = x - w / 2, x + w / 2, z, z + h; zm = z + h * .5; casing(m, p, q, z0, z1, k)
            if t == 1:                                                      # window air conditioner in the lower half
                wsash(m, p + .012, q - .012, zm - .015, z1 - .012, .035, bot=.034); wsash(m, p + .012, q - .012, zm - .06, zm + .28, .072, top=.034, bot=.05); a, b = x - .27, x + .27; zc = z0 + .02; hh = zm - .09 - zc; cc = (.50, .465, .375); m.bx(a, b, -.40, .12, zc, zc + hh, "enamel", cc, .012); m.boxes([(a + .03, b - .03, -.4065, -.398, zc + .03 + i * .0155, zc + .037 + i * .0155) for i in range(int((hh - .06) / .0155))], "enamel", tone(cc, .62), .001)
                for sx, xx in ((-1, a), (1, b)): m.boxes([(min(xx, xx + sx * .002), max(xx, xx + sx * .002), -.36 + (i % 9) * .030, -.342 + (i % 9) * .030, zc + .05 + (i // 9) * .05, zc + .085 + (i // 9) * .05) for i in range(27)], "dark", (.04, .04, .035), 0)
                for p0, p1 in ((p + .012, a), (b, q - .012)): m.boxes([(p0 + i * (p1 - p0) / 5, p0 + (i + .8) * (p1 - p0) / 5, .02 + .006 * (i % 2), .034 + .006 * (i % 2), zc, zc + hh) for i in range(5)], "enamel", (.56, .54, .46), .002)
                m.bx(p + .012, q - .012, .015, .04, zc + hh, zm - .055, "rawwood", (.45, .40, .32), .002); [m.beam((xx, -.34, zc), (xx, -.004, zc - .30), .018, .022, "galv", (.5, .48, .42)) for xx in (a + .06, b - .06)]; STREAK.extend([(k, x - .10, zc - .02, .95, .030, .50, (.55, .40, .27)), (k, x - .02, zc - .02, .8, .10, .24, (.62, .56, .44)), (k, x + .19, zc - .05, .5, .02, .28, (.55, .38, .24))])
                drape(C, p - .03, q + .03, zm, z1 + .03, .20, (.42, .41, .37), .06, .016, 3.)
            else:
                storm(m, p, q, z0, z1, screen=t == 0); wsash(m, p + .012, q - .012, zm - .015, z1 - .012, .035, bot=.034); wsash(m, p + .012, q - .012, z0 + .012, zm + .019, .072, top=.034, bot=.062)
                if t == 0: drape(C, p - .02, x - .07, z0 - .02, z1 + .03, .19, (.42, .41, .38), .055, .015, x); drape(C, x + .11, q + .02, z0 - .02, z1 + .03, .19, (.42, .41, .38), .055, .015, x + 3)
                else: zz = z1 - .43; C.quads([[(p + .01, .16, zz), (q - .01, .16, zz), (q - .01, .16, z1), (p + .01, .16, z1)]], "cloth", (.60, .53, .38), out=(0, -1, 0)); C.bx(p + .01, q - .01, .154, .168, zz - .012, zz + .012, "cloth", (.55, .48, .34), .003)
            room(C, max(.2, x - 1.6), min(L - .2, x + 1.6), FL if z < 2.5 else 2.75, 2.42 if z < 2.5 else 4.6, .17, 2.6, (.27, .24, .19))
        f = .045; a, b = vx - .264, vx + .264; z0, z1 = vz - .034, vz + .534; m.boxes([(a, a + f, -.030, .02, z0, z1), (b - f, b, -.030, .02, z0, z1), (a, b, -.030, .02, z0, z0 + f), (a, b, -.030, .02, z1 - f, z1)], "smooth", TR, .003); n = 9
        for i in range(n): z = z0 + f + (i + .5) * (z1 - z0 - 2 * f) / n; m.quads([[(a + f, -.026, z - .028), (b - f, -.026, z - .028), (b - f, .010, z + .016), (a + f, .010, z + .016)]], "smooth", tone(TR, .92), out=(0, -1, .5))
        m.quads([[(a, .016, z0), (b, .016, z0), (b, .016, z1), (a, .016, z1)]], "dark", (.03, .03, .03), out=(0, -1, 0)); STREAK.extend([(k, a + .02, z0, .9, .03, .2, (.6, .57, .5)), (k, b - .02, z0, 1.1, .03, .24, (.6, .57, .5))])
def back():
    m = W; M, L = FC["N"]
    with m.at(M=M), G.at(M=M), C.at(M=M):
        ops = [O(1.6, 2.5, 1.1, 2.1), O(6.0, 6.8, 1.1, 2.1), dict(x0=3.9, x1=4.95, z0=-1, z1=2.24, x=4.4)]; siding(m, [(.02, 2.52), (L - .02, 2.52)], .125, ops, WALL, side="N"); [(casing(m, p, q, 1.1, 2.1, "N"), storm(m, p, q, 1.1, 2.1), wsash(m, p + .012, q - .012, 1.11, 2.09, .04), drape(C, p, q, 1.05, 2.12, .19, (.6, .58, .52))) for p, q in ((1.6, 2.5), (6.0, 6.8))]; m.bx(3.97, 4.88, .02, .06, .12, 2.17, "smooth", (.40, .38, .33), .003); m.boxes([(3.9, 3.97, -.03, .06, .1, 2.24), (4.88, 4.95, -.03, .06, .1, 2.24), (3.9, 4.95, -.03, .06, 2.17, 2.24)], "smooth", TR, .005); m.bx(.012, L - .012, .004, .3, -.4, .118, "concrete", (.78, .75, .68), .004)
# ------------------------------------------------------------ roof
RC = np.array([(.218, .238, .198), (.285, .302, .260), (.184, .205, .170), (.345, .356, .316), (.252, .268, .228)])
def tabs(m, P0, u, v, n, L, H, seed):
    """three-tab asphalt shingles: each tab a bent piece with a real edge. 12 x 5 inch, counted in the straightened photo h_ewing_cape: 42 courses, 30 tabs across. tones run softly from strip to strip, no two-colour blocks; the first course is rounded over the eave"""
    r = np.random.default_rng(seed); e = .127; tw = .300; k = math.ceil(H / e); ph = r.uniform(0, 6, 4); sag = lambda a, b: (.012 * np.sin(a * .62 + ph[0]) + .007 * np.sin(a * 1.9 + b * .7 + ph[1]) + .003 * np.sin(b * 5.2 + ph[2]) * np.sin(a * 5.1 + ph[3])) * np.minimum(1, np.maximum(H - b, 0) / .5) * np.minimum(1, .35 + np.maximum(b, 0) / .8); K = 6; w01 = np.linspace(-1, 1, K); DK, PL = np.array([.200, .228, .182]), np.array([.402, .418, .374])
    for j in range(k):
        b0 = j * e; b1 = min(H, b0 + e); off = (j % 2) * tw / 2 + r.normal(0, .004) + (r.normal(0, .02) if r.random() < .12 else 0); x = np.arange(-off, L, tw); N_ = len(x) // 3 + 2; st = np.repeat(r.normal(0, 1, N_), 3)[:len(x)]; patch = noise2(x * .55 + seed * 3, np.full(len(x), b0 * .8), 3, 61) - .5; t = np.clip(.50 + .17 * st + .25 * r.normal(0, 1, len(x)) + .50 * patch, 0, 1)[:, None]; c = (DK * (1 - t) + PL * t) * (1 + r.normal(0, .025, (len(x), 1))) * (1 + r.normal(0, .006, (len(x), 3)))
        for i, a in enumerate(x):
            g0, g1 = r.uniform(.0022, .0052, 2); l, h = max(0, a + g0), min(L, a + tw - g1)
            if h - l < .02: continue
            s = np.linspace(l, h, K); lift = .0046 + r.uniform(0, .0018) + (r.uniform(.002, .008) * np.abs(w01) ** 2.5 if r.random() < .26 else 0) + (r.uniform(.003, .010) * np.linspace(0, 1, K)[::r.choice((-1, 1))] ** 3 if r.random() < .16 else 0); dz = r.normal(0, .0017) + w01 * r.normal(0, .0014) + r.normal(0, .0005, K)
            row = [(b0 + dz, 0 * lift - .003, .36), (b0 + dz, lift * .75, .70), (b0 + dz + .003, lift, 1.03), (b0 + e * .40, lift * .78, 1.0), (b0 + e * .74, .0032, .95), (b0 + e * .93, .0022, .74), (b1 + .008, .0012, .48)]
            if j == 0: row[:3] = [(b0 - .056 + dz, -.046, .55), (b0 - .053 + dz, -.022, .80), (b0 - .040 + dz * .5, -.005, .95), (b0 - .014, lift * .8, 1.02)]
            P = np.array([P0 + u[None] * s[:, None] + v[None] * np.broadcast_to(np.asarray(q, float), s.shape)[:, None] + n[None] * (np.broadcast_to(np.asarray(t_, float), s.shape) + sag(s, np.broadcast_to(np.asarray(q, float), s.shape)))[:, None] for q, t_, _ in row]); cc = np.stack([np.repeat((c[i] * f)[None], K, 0) for *_, f in row]); cc = cc * (1 + r.normal(0, .035, cc.shape[:2]))[..., None]; uv = np.stack([np.broadcast_to(s, (len(row), K)) + (i * 7 % 5) * .1 + (j * 13 % 7) * .07, np.array([np.broadcast_to(np.asarray(q, float), s.shape) for q, *_ in row])], -1); extr(m, P, "granule", c[i], cc, uvs=uv, out=n)
    # the course below, seen in the narrow cut-outs: the same grains in shade, close under the tabs (it was a black hole)
    a_, b_ = np.meshgrid(np.linspace(0, L, 60), np.linspace(0, H, 50)); Q = P0 + u * a_[..., None] + v * b_[..., None] + n * (sag(a_, b_) - .0062)[..., None]; extr(m, Q, "granule", (.128, .143, .127), smooth=True, uvs=np.stack([a_, b_], -1), out=n)
def roof():
    m = R; x0, x1 = -W2 - .065, W2 + .065; k = math.hypot(1, PITCH); H = (DP_ / 2 + EO + .03) * k; zr = float(roofz(DP_ / 2))
    for sg, y0 in ((1, -EO - .03), (-1, DP_ + EO + .03)):
        n = A(0, -sg * PITCH, 1) / k; v = A(0, sg, PITCH) / k; u = A(sg, 0, 0); tabs(m, A(x0 if sg > 0 else x1, y0, ZE), u, v, n, x1 - x0, H, 5 + sg)
        ye = -EO if sg > 0 else DP_ + EO; m.boxes([(x0 + .012, x1 - .012, min(ye, ye + sg * .02), max(ye, ye + sg * .02), ZS - .018, ZE - .012)], "smooth", tone(TR, .96), .003)
        # soffit: V-grooved aluminium panels, every third one perforated
        xs = np.arange(x0 + .02, x1 - .02, .0085); g = np.minimum(np.abs(((xs / .1016) % 1) - .5) * .1016, .008) ; zz = ZS - .004 + np.clip(.008 - g, 0, .008) * .8; ya, yb = ye + sg * .018, (0. if sg > 0 else DP_) - sg * .006; P = np.array([np.stack([xs, np.full_like(xs, q), zz], 1) for q in (ya, (ya + yb) / 2, yb)]); extr(m, P, "smooth", tone(TR, .95), out=(0, 0, -1)); B = []
        if sg > 0:
            for px in np.arange(x0 + .25, x1 - .3, .915):
                for a in range(12):
                    if (a * .0254) % .1016 < .018: continue
                    B += [(px + a * .0254, px + a * .0254 + .0035, ya + .035 + q * .034, ya + .055 + q * .034, ZS - .0062, ZS - .003) for q in range(6)]
            m.boxes(B, "dark", (.03, .03, .03), 0)
        yw = 0. if sg > 0 else DP_; m.boxes([(x0 + .03, x1 - .03, min(yw - sg * .026, yw - sg * .004), max(yw - sg * .026, yw - sg * .004), ZS - .034, ZS + .002)], "smooth", TR, .002)
        for sx, xe in ((-1, x0), (1, x1)):                                  # rake board, its cap, and the boxed end of the eave
            q0, q1 = A(xe - sx * .014, y0 + sg * .03, ZE + .03 * PITCH), A(xe - sx * .014, DP_ / 2, zr); m.beam(q0 - n * .083, q1 - n * .083, .024, .140, "smooth", TR, up=n, bev=.004); m.beam(q0 - n * .013 + A(sx * .012, 0, 0), q1 - n * .013 + A(sx * .012, 0, 0), .034, .012, "alu", (.55, .55, .52), up=n, bev=.002); xw = sx * W2; pt = [(ye, ZS - .016), (yw + sg * .05, ZS - .016), (yw + sg * .05, float(roofz(.05)) - .10), (ye, ZE - .02)]
            for xx, o in ((xe - sx * .004, sx), (xw - sx * .02, -sx)): m.poly([(xx, a, b) for a, b in pt], "smooth", TR, out=(o, 0, 0))
            m.quads([[(xw, ye, ZS - .015), (xe, ye, ZS - .015), (xe, yw + sg * .05, ZS - .015), (xw, yw + sg * .05, ZS - .015)]], "smooth", TR, out=(0, 0, -1)); m.quads([[(xw, yw + sg * .05, ZS - .015), (xe, yw + sg * .05, ZS - .015), (xe, yw + sg * .05, float(roofz(.05)) - .10), (xw, yw + sg * .05, float(roofz(.05)) - .10)]], "smooth", TR, out=(0, sg, 0)); m.quads([[(xw - sx * .03, yw, float(roofz(0)) - .155), (xe, yw, float(roofz(0)) - .155), (xe, DP_ / 2, zr - .155), (xw - sx * .03, DP_ / 2, zr - .155)]], "smooth", tone(TR, .85), out=-n)
    w = A(0, -1, -PITCH) / k, A(0, 1, -PITCH) / k; roofs.caps(m, (x0, DP_ / 2, zr + .006), (x1, DP_ / 2, zr + .006), *w, (.298, .318, .275), "granule")
    # what sticks out of a roof
    for x, y, r_, h in ((1.6, 5.2, .042, .42), (-2.2, 4.9, .030, .30)): z = float(roofz(y)); m.lathe([(r_ + .10, -.10), (r_ + .03, .02), (r_ + .004, .06), (r_, .062), (r_, h), (r_ - .006, h), (r_ - .006, h - .1)], "galv", (.42, .42, .40), 18, x, y, z)
    y = 3.05; z = float(roofz(y)); roofs.turtle(m, 2.55, y, z, PITCH, 1)
    gutter_()
def gutter_():
    m = R; x0, x1 = -W2 - .055, W2 + .055; xs = np.arange(x0, x1 + .001, .014); J = len(xs); ze = ZE - .016; K = np.array([(.0, .0), (.0, -.120), (.004, -.124), (.066, -.124), (.080, -.104), (.082, -.076), (.092, -.056), (.112, -.040), (.118, -.012), (.118, .0), (.104, .001), (.104, -.006)]); fr = np.clip(K[:, 0] / .118, 0, 1)[:, None]
    sag = -.013 * (xs - x0) / (x1 - x0) - .0045 * np.sin((xs - x0) / .82 * math.pi) ** 2 - .008 * np.exp(-((xs - 1.95) / .5) ** 2); hang = np.arange(x0 + .3, x1, .82); d = lambda c, w: np.exp(-((xs - c) / w) ** 2); push = .021 * d(1.95, .085) + .009 * d(2.12, .05) + .014 * d(-3.3, .06) + .004 * (noise2(xs * 4, 3, 2) - .5); drop = .010 * d(1.95, .11) + .006 * d(-3.3, .08)
    Y = -EO - .001 - K[:, :1] + push[None] * fr * np.where(K[:, 1:] < -.09, .35, 1.); Z = ze + K[:, 1:] + sag[None] - drop[None] * fr; P = np.stack([np.broadcast_to(xs, Y.shape), Y, Z], -1); st = noise2(xs * 9, 1.5, 3, 4); st2 = noise2(xs * 31, 2.5, 2, 8); dirt = ss(.45, .75, st) * .20 + ss(.55, .85, st2) * .16; cl = np.asarray(tone(TR, .97)) * (1 - dirt[None, :, None] * np.array([.8, .9, 1.]) * np.array([0, .3, .5, .7, .8, 1, 1, .9, .6, .2, .1, .1])[:, None, None]); extr(m, P, "alu", TR, cl, out=(0, -1, 0))
    for i in (0, -1): m.poly([(xs[i], a, b) for a, b in P[:9, i, 1:]], "alu", TR, out=(-1 if i == 0 else 1, 0, 0))
    for h in hang: j = int(np.argmin(np.abs(xs - h))); m.lathe([(0, 0), (.0065, 0), (.0065, .002), (0, .003)], "galv", (.40, .36, .30), 10, h, P[8, j, 1], P[8, j, 2] + .003, axis="-y"); m.boxes([(h - .008, h + .008, -EO - .116, -EO, P[9, j, 2] - .004, P[9, j, 2] - .001)], "galv", (.45, .45, .43), 0)
    for sx in (-1.52, 1.40): j = int(np.argmin(np.abs(xs - sx))); m.boxes([(sx - .024, sx + .024, -EO - .1215 + push[j], -EO - .116 + push[j], P[8, j, 2] - .012, P[8, j, 2] + .010)], "alu", tone(TR, .9), .001)
    q = [(xs[0] + .01, -EO - .012, ze - .060), (xs[-1] - .01, -EO - .012, ze - .077), (xs[-1] - .01, -EO - .060, ze - .077), (xs[0] + .01, -EO - .060, ze - .060)]; m.quads([q], "soil", (.55, .46, .34), out=(0, 0, 1)); r = m.np; n = 330; X = np.concatenate([r.uniform(x0 + .05, x1 - .05, 140), r.normal(1.95, .28, 60), r.normal(3.9, .35, 90), r.normal(-3.5, .4, 40)]); X = np.clip(X, x0 + .05, x1 - .05)
    def fit(q): zr = q[:, 2] - ze - np.interp(q[:, 0], xs, sag); lim = np.interp(zr, [-.124, -.104, -.076, -.056, -.040, -.012, .002, .012], [.060, .078, .080, .090, .110, .116, .116, .2]) - .006 - np.interp(q[:, 0], xs, push) * (zr < .012); q = q.copy(); q[:, 1] = np.clip(q[:, 1], -EO - lim, -EO - .004); q[:, 0] = np.clip(q[:, 0], x0 + .006, x1 - .006); return q
    litter(m, np.stack([X, r.uniform(-EO - .10, -EO - .015, n), ze + np.interp(X, xs, sag) - .05 + r.uniform(0, .045, n) + .02 * np.exp(-((X - 3.9) / .4) ** 2)], 1), (.04, .085), flat=.9, fit=fit)
    n = 70; X = r.uniform(x0 + .1, x1 - .1, n); t = r.exponential(.22, n); litter(m, np.stack([X, -EO + t, roofz(-EO + t) + .008], 1), (.03, .06), flat=.4, ground=lambda x_, y_: roofz(y_) + .009)
    # downspout at the right corner, its foot turned out over the grass
    x = W2 - .09; col = tone(TR, .98); w = -.036; path = [(x, -EO - .062, ze - .118), (x, -EO - .062, ze - .185), (x, w, ze - .36), (x, w, .33), (x + .02, w - .10, .17), (x + .30, -1.02, .085), (x + .42, -1.38, .075)]; m.sweep([(a * 1.08, b * 1.15) for a, b in roofs.DP], path, "alu", col, True, True, up=(1e-3, -1., 1e-3))
    for z in (2.0, 1.15, .45): m.bx(x - .052, x + .052, w - .031, w + .028, z, z + .024, "alu", tone(col, .9), .002); [screw(m, x + s * .045, w - .031, z + .012) for s in (-1, 1)]
    m.boxes([(x - .041, x + .041, w - .034, w + .030, z, z + .004) for z in (ze - .37, .345)], "alu", tone(col, .8), .001); STREAK.extend([("S", x - .08, 2.3, 1.9, .03, .22, (.62, .60, .52)), ("S", 1.95, 2.38, .9, .10, .30, (.60, .55, .44)), ("S", 1.98, 1.02, .7, .06, .18, (.60, .55, .44))])
# ------------------------------------------------------------ on the walls: meter, hose tap, cables, aerial, chimes
def fittings():
    m = W; M, L = FC["E"]
    with m.at(M=M), G.at(M=M):
        x = .62; m.bx(x - .105, x + .105, -.105, -.014, 1.32, 1.72, "enamel", (.40, .41, .40), .006); m.bx(x - .095, x + .095, -.110, -.104, 1.33, 1.46, "enamel", (.43, .44, .43), .004); import meter; meter.meter(m, G, x, -.105, 1.590, 80)
        m.tube([(x, -.055, 1.72), (x, -.055, 3.05)], .0165, "galv", (.50, .50, .48), 12); m.tube([(x, -.055, 1.32), (x, -.055, .05)], .0165, "galv", (.46, .46, .44), 12); m.lathe([(.017, 0), (.034, .01), (.040, .05), (.030, .09), (0, .10)], "galv", (.48, .48, .46), 14, x, -.055, 3.02); [m.bx(x - .032, x + .032, -.075, -.012, z, z + .018, "galv", (.45, .45, .43), .002) for z in (.6, 1.95, 2.75)]
        for i, d in enumerate((-.018, 0, .018)): m.tube([(x + d, -.075, 3.05), (x + d * 2, -.17, 2.98), (x + d * 2.5, -.20, 2.88), (x + d * 2, -.15, 2.98 + .05 * i), (x + d, -.10, 3.22)], .0045, "rubber", (.4, .4, .4), 6)
        cab = (.10, .095, .09); r = random.Random(4)                         # television cable: down from the aerial, stapled, hanging loose, a loop left over
        def slack(pts, n=26, a=.03):
            """cable that hangs from clip to clip: one soft line, a little loose, no corners"""
            P_ = np.array(pts, float); Q = np.concatenate([[2 * P_[0] - P_[1]], P_, [2 * P_[-1] - P_[-2]]]); o = []
            for k in range(1, len(Q) - 2):
                p0, p1, p2, p3 = Q[k - 1:k + 3]; l_ = np.linalg.norm(p2 - p1); w0, w1 = (p2 - p0) * .5 * min(1, l_ / max(np.linalg.norm(p1 - p0), .01)), (p3 - p1) * .5 * min(1, l_ / max(np.linalg.norm(p3 - p2), .01)); f = r.uniform(0, 6); q_ = ss(.15, .55, l_)
                for t in np.linspace(0, 1, n, endpoint=False): h = math.sin(math.pi * t) ** 2; o.append((2 * t ** 3 - 3 * t ** 2 + 1) * p1 + (t ** 3 - 2 * t ** 2 + t) * w0 + (3 * t ** 2 - 2 * t ** 3) * p2 + (t ** 3 - t ** 2) * w1 + A(.010 * q_ * h * math.sin(f + 5 * t), -.010 * q_ * h, -a * h * abs(p2 - p1)[0]))
            return np.array(o + [P_[-1]])
        clip_ = lambda x, z, c=cab: (m.bx(x - .009, x + .009, -.0275, -.012, z - .003, z + .003, "rubber", (.62, .60, .55), .001), screw(m, x + .013, -.0165, z, .0032, "galv", (.5, .48, .44)))
        tv = [(4.55, -.075, 5.30), (4.57, -.024, 4.75), (4.57, -.022, 4.05), (4.50, -.022, 3.30), (4.47, -.022, 2.50), (4.43, -.022, 1.75), (4.42, -.022, 1.10), (4.41, -.023, .74), (4.385, -.034, .585), (4.335, -.036, .555), (4.30, -.030, .60), (4.292, -.018, .640), (4.290, .012, .648)]
        m.tube(slack(tv), .0042, "rubber", cab, 7); [clip_(x, z) for x, _, z in tv[2:8]]; m.lathe([(0, 0), (.016, 0), (.016, .004), (.011, .008), (0, .008)], "rubber", (.5, .48, .44), 16, 4.290, -.010, .648, axis="-y"); STREAK.append(("E", 4.29, .64, .35, .02, .22, (.55, .52, .46)))
        zc = 2.02; m.tube([(4.455 + (.118 + .007 * math.sin(t * .43 + 1)) * math.cos(t) + .004 * math.sin(t * .7), -.028 - .0014 * (t - 1.57) - .003 * math.sin(t) ** 2, zc + (.150 + .008 * math.sin(t * .37)) * math.sin(t) - .05 * abs(math.cos(t)) ** 3 * .3) for t in np.linspace(math.pi / 2, math.pi / 2 + 6 * math.pi, 150)], .0042, "rubber", cab, 7)       # spare length, three turns tied to the cable
        m.lathe([(.018, -.013), (.0205, -.010), (.0205, .010), (.018, .013)], "rubber", (.75, .72, .66), 16, 4.455, -.041, zc + .153); m.bx(4.455 - .011, 4.455 + .011, -.050, -.012, zc + .147, zc + .159, "rubber", (.62, .60, .55), .002); ln = [(.62, -.05, 3.2), (.80, -.024, 3.02), (1.5, -.022, 2.93), (2.4, -.022, 2.91), (3.3, -.022, 2.90), (4.0, -.022, 2.88), (4.47, -.022, 2.86)]; m.tube(slack(ln, 20, .035), .0034, "rubber", (.55, .53, .48), 7); [clip_(x, z) for x, _, z in ln[2:-1]]
        m.tube([(4.55, -.09, 4.55), (4.55, -.09, 8.1)], .0175, "galv", (.46, .45, .42), 12); [m.beam((4.55, -.10, z), (4.55, -.005, z), .035, .025, "galv", (.4, .38, .34)) for z in (4.65, 5.15)]
        with m.at(4.55, -.09, 7.95): m.beam((-.9, .55, 0), (.9, -.55, 0), .018, .018, "galv", (.55, .55, .53)); u = A(.9, -.55, 0) / math.hypot(.9, .55); v = A(u[1], -u[0], 0); [m.tube([u * s + v * l, u * s - v * l], .005, "galv", (.58, .58, .56), 6) for s, l in ((-1.0, .85), (-.72, .78), (-.45, .70), (-.2, .62), (.05, .5), (.28, .42), (.5, .36), (.72, .32), (.95, .28))]
        x = 1.46; import tap; m.bx(x - .046, x + .046, -.026, .004, .47, .57, "smooth", TR, .003); tap.tap(m, x, .52, -.026, hose=True, br=(.40, .28, .14), red=(.36, .05, .04)); STREAK.extend([("E", x, .50, .4, .05, .5, (.50, .55, .40)), ("E", .62, 1.3, 1.1, .035, .25, (.6, .5, .4))])
        x = 6.35; m.bx(x - .075, x + .075, -.022, 0, .42, .57, "smooth", TR, .003); m.lathe([(.050, 0), (.054, .03), (.050, .07), (.045, .07)], "smooth", tone(TR, .9), 18, x, -.02, .495, axis="-y"); m.quads([[(x - .05, -.088, .45), (x + .05, -.088, .45), (x + .05, -.062, .545), (x - .05, -.062, .545)]], "smooth", TR, out=(0, -1, 0)); STREAK.append(("E", x, .45, .3, .06, .45, (.72, .70, .66)))
        for x in (3.8, 6.9): m.boxes([(x - .20, x + .20, -.004, .02, -.01, .105)], "iron", (.3, .3, .29), .002); m.boxes([(x - .18, x + .18, -.012, -.003, .02 + i * .016, .030 + i * .016) for i in range(5)], "iron", (.42, .41, .38), .001)
    # wind chimes under the soffit
    x, y = 1.42, -.17; m.tube([(x, y, ZS), (x, y, 2.27)], .0008, "cloth", (.5, .48, .4), 4); m.lathe([(0, .02), (.045, .012), (.05, 0), (0, -.004)], "rawwood", (.40, .26, .14), 18, x, y, 2.25)
    for i in range(6): t = i * math.pi / 3 + .2; L_ = .20 + .028 * i; xx, yy = x + .036 * math.cos(t), y + .036 * math.sin(t); m.tube([(xx, yy, 2.25), (xx + .002, yy, 2.17)], .0006, "cloth", (.5, .48, .4), 4); m.tube([(xx + .002, yy, 2.17), (xx + .004, yy + .002, 2.17 - L_)], .0055, "chrome", (.62, .62, .60), 9)
    m.tube([(x, y, 2.25), (x + .006, y, 1.86)], .0006, "cloth", (.5, .48, .4), 4); m.lathe([(0, .006), (.020, .004), (.020, -.004), (0, -.006)], "rawwood", (.40, .26, .14), 14, x, y, 2.06); m.bx(x - .02, x + .032, y - .0015, y + .0015, 1.80, 1.86, "rawwood", (.42, .28, .15), .001)
# ------------------------------------------------------------ dirt
def weather():
    f_ = {"S": lambda P: (P[:, 0], P[:, 1] < .03), "E": lambda P: (P[:, 1], P[:, 0] > W2 - .03), "W": lambda P: (DP_ - P[:, 1], P[:, 0] < -W2 + .03), "N": lambda P: (-P[:, 0], P[:, 1] > DP_ - .03)}
    def fn(P, N, key):
        n = len(P); f = np.ones((n, 3)); key = key.astype(str); sd = key == "siding"; tr = np.isin(key, ["smooth", "alu", "enamel"]); any_ = sd | tr | (key == "concrete"); ax = np.abs(N[:, 1]) > np.abs(N[:, 0]); front = P[:, 1] < .06; bk = P[:, 1] > DP_ - .06; u = np.where((front | bk) & (np.abs(P[:, 0]) < W2 + .001), P[:, 0], P[:, 1] + 20); z = P[:, 2]
        n1 = noise2(u * 1.1, z * 1.1, 3, 3); n2 = noise2(u * 6.5, z * 6.5, 3, 11); n3 = noise2(u * 16, z * .55, 3, 17); n4 = noise2(u * 42, z * 1.3, 2, 23); mul = lambda a, c: f.__imul__(1 - a[:, None] * (1 - np.asarray(c)))
        top = np.where(front | bk, 2.40, roofz(P[:, 1]) - .16); e = ss(.62, .04, (top - z) + (n1 - .5) * .42 + (n2 - .5) * .10) * np.where(front | bk, .85, .55); mul(e * np.where(sd, 1., .5 * (tr & (z > 1.6))), (.80, .72, .57))                                                # never washed by rain: tan dust under the eaves
        b = ss(.46, .02, z + (n2 - .5) * .30) * .62; mul(b * any_, (.62, .56, .44)); g = ss(.50, .72, n1) * ss(1.25, .10, z + (n2 - .5) * .5) * .42; mul(g * sd, (.70, .78, .58)); mul((ss(.50, .78, n3) * .20 + ss(.52, .8, n4) * .10) * sd * ss(2.5, 1.9, z), (.70, .67, .60)); mul(ss(.35, .8, n1) * .13 * any_, (.80, .78, .72))
        t = ((z - .125) / LAPE) % 1; mul((ss(.62, .97, t) * .22 + ss(.13, .02, t) * .16) * sd * (.5 + n2), (.66, .61, .50)); mul(ss(.60, .80, n2) * .10 * any_, (.6, .57, .5)); mul(ss(.6, .95, N[:, 2]) * tr * .30, (.62, .58, .48))
        for side, u0, zt, ln, w, a, c in STREAK:
            uu, on = f_[side](P); d = uu - u0; k = on & (np.abs(d) < w * 3.2) & (z < zt) & (z > zt - ln * 1.3)
            if k.any(): zz = z[k]; mx = noise2(uu[k] * 70, zz * 2.2, 2, 31); s = np.exp(-(d[k] / w) ** 2) * ss(zt - ln * 1.25, zt - ln * .1, zz) * a * (.55 + .9 * mx) * (sd[k] | tr[k]); f[k] *= 1 - s[:, None] * (1 - np.asarray(c)) * 1.6
        # hands: round the door knob, the lid of the letter box; shoes: foot of the door
        dl = np.hypot(P[:, 0] - (DX - .335), z - 1.04); mul(np.exp(-(dl / .11) ** 2) * .30 * front * tr, (.55, .50, .42)); mul(ss(.42, .12, z) * front * (np.abs(P[:, 0] - DX) < .5) * tr * (.2 + .5 * n2), (.55, .52, .46)); return np.clip(f, .12, 1.1)
    W.shade(fn); B_.shade(fn)
    def rf(P, N, key):
        key = key.astype(str); n = len(P); f = np.ones((n, 3)); g = key == "granule"; s = P[:, 1]; st = noise2(P[:, 0] * 1.5, s * .22, 3, 41); a = noise2(P[:, 0] * .5, s * .5, 3, 43); fi = noise2(P[:, 0] * 9, s * 9, 3, 47); up = np.clip((P[:, 2] - ZE) / 3.6, 0, 1); mul = lambda a, c: f.__imul__(1 - a[:, None] * (1 - np.asarray(c)))
        mul((ss(.50, .74, st) * .34 * (.55 + .45 * up) + ss(.50, .75, a) * .12) * g, (.52, .54, .50)); f *= (1 + (.18 * (noise2(P[:, 0] * 17, s * 17, 2, 67) - .5) + .18 * (noise2(P[:, 0] * 4.5, s * 4.5, 2, 71) - .5)) * g)[:, None]; mul(ss(.62, .80, fi) * .35 * g, (.60, .62, .58)); mul(ss(.72, .84, noise2(P[:, 0] * 23, s * 23, 2, 53)) * .28 * g, (1.22, 1.24, 1.14)); mul(ss(.55, 0, P[:, 2] - ZE) * ss(.45, .7, fi) * .45 * g, (.62, .72, .42))
        tr = np.isin(key, ["smooth", "alu"]); mul((ss(.45, .8, noise2(P[:, 0] * 5, (P[:, 1] + P[:, 2]) * 5, 3, 59)) * .24 + (N[:, 2] < -.6) * .16) * tr, (.62, .57, .46)); return f
    R.shade(rf)
def make():
    front(); gablewall("E"); gablewall("W"); back(); [corner(W, sx * W2, y, .115, 2.42, sx, sy) for sx in (-1, 1) for y, sy in ((0, -1), (DP_, 1))]; roof(); fittings(); weather(); return W, R, G, C
if __name__ == "__main__":
    import time; t = time.time(); [print(n, m.tris()) for n, m in zip("WRGC", make())]; print(round(time.time() - t, 1), "s")
