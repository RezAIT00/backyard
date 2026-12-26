"""The town green: bandstand, mill horse, benches, stalls, notice board, bicycle stand, lamps, bunting, and the things on the pavement"""
from props import *; import special
CX, CY = 145., -250.; INTER = []; G = lambda x, y: float(plan.z(x, y))
def strip(a, b, w): a, b = np.array(a, float), np.array(b, float); d = (b - a) / np.linalg.norm(b - a); n = np.array([-d[1], d[0]]) * w / 2; return [(a - n).tolist(), (b - n).tolist(), (b + n).tolist(), (a + n).tolist()]
def paths():
    t = np.linspace(0, 2 * math.pi, 41)[:-1]; ring = [[CX + 6.7 * math.cos(a), CY + 6.7 * math.sin(a)] for a in t]; e = lambda x: float(block.edge(x, "N", 8.62)[1])
    P = [dict(id="TOWN_ring", pts=ring, kind="brick"), dict(id="TOWN_south", pts=[[143.2, e(143.2)], [146.8, e(146.8)], [146.8, -256.2], [143.2, -256.2]], kind="brick"), dict(id="TOWN_north", pts=[[143.2, -243.8], [146.8, -243.8], [146.8, -240.4], [143.2, -240.4]], kind="brick"), dict(id="TOWN_fore", pts=[[135.5, -240.6], [154.5, -240.6], [154.5, -232.4], [135.5, -232.4]], kind="brick"),
        dict(id="TOWN_lib", pts=strip((139.4, -247.0), (125.2, -242.5), 2.2), kind="brick"), dict(id="TOWN_post", pts=strip((150.8, -247.2), (164.9, -236.4), 2.2), kind="brick"), dict(id="TOWN_sw", pts=strip((140.4, -254.6), (121.0, e(121.) + .4), 2.2), kind="brick"), dict(id="TOWN_se", pts=strip((149.6, -254.6), (168.0, e(168.) + .4), 2.2), kind="brick"),
        dict(id="TOWN_libfore", pts=[[122.8, -246.], [126.4, -246.], [126.4, -239.], [122.8, -239.]], kind="concrete"), dict(id="TOWN_postfore", pts=[[163.8, -239.6], [167.6, -239.6], [167.6, -232.6], [163.8, -232.6]], kind="concrete")]
    return P
def bandstand(m, bm):
    """octagon, floor .9 m above the ground. frame: centre on the ground, x east, y north"""
    WH, GN, RD = np.array((.76, .73, .64)), np.array((.03, .10, .065)), np.array((.30, .035, .028)); n = 8; r0 = 3.45; fz = .90; A = [(math.pi / 8 + i * math.pi / 4) for i in range(n)]; pt = lambda r, i: np.array([r * math.cos(A[i % n]), r * math.sin(A[i % n])]); zr = 3.85 + fz
    for i in range(n):
        T, l = seg(pt(r0, i)[:2], pt(r0, i + 1)[:2]); T = T.copy(); a, b = pt(r0, i + 1), pt(r0, i); T, l = seg(a, b); st = i in (1, 5); m.push(T)               # x along the side seen from outside, y inwards. sides 1 (north) and 5 (south) carry the stairs
        blockh = grime_(3); wall(m, 0, l, -.5, fz - .12, "red", y=.0, g=.25, col=blockh); m.box(-.03, l + .03, -.06, .3, fz - .12, fz, "stone", STO, b=.015); m.box(-.03, l + .03, -.05, .2, -.5, .10, "stone", np.array(STO) * .9, b=.015)
        if not st:
            m.box(.12, l - .12, .10, .16, fz + .86, fz + .92, "wood", WH, b=.012); m.box(.12, l - .12, .11, .15, fz + .10, fz + .15, "wood", WH, b=.006); k = 15; [m.lathe([(.018, fz + .15), (.026, fz + .3), (.014, fz + .42), (.026, fz + .56), (.018, fz + .70), (.018, fz + .86)], "wood", WH, n=8, at=(.12 + (l - .24) * (j + .5) / k, .13, 0), cap=False) for j in range(k)]
        # frieze and brackets between the posts
        m.box(.08, l - .08, .09, .17, zr - .62, zr - .56, "wood", WH, b=.006); m.box(.05, l - .05, .06, .20, zr - .26, zr, "wood", WH, b=.01); k = 13; [m.lathe([(.012, zr - .56), (.022, zr - .48), (.010, zr - .40), (.018, zr - .32), (.012, zr - .26)], "wood", RD, n=8, at=(.08 + (l - .16) * (j + .5) / k, .13, 0), cap=False) for j in range(k)]
        for s in (0, 1):
            q = np.linspace(0, math.pi / 2, 9); R_ = .52; P_ = [(.10, zr - .62), (.10, zr - .62 - R_)] + [(.10 + R_ * (1 - math.cos(t)) , zr - .62 - R_ + R_ * math.sin(t)) for t in q[1:]]; P_ = [(x if not s else l - x, z) for x, z in P_]; P_ = P_[::-1] if not s else P_; m.prism(P_, .11, .15, "wood", WH, back=True)
        m.sweep([(0, 0), (.05, .02), (.06, .10), (.14, .14), (.30, .16), (.32, .22), (.38, .25), (.38, .30)], [(-.05, .06, zr - .02), (l + .05, .06, zr - .02)], "wood", WH, cap=False) if False else None; m.pop()
        x, y = pt(r0 - .16, i); m.lathe([(.12, fz), (.12, fz + .10), (.09, fz + .13), (.09, fz + .92), (.11, fz + .95), (.075, fz + 1.02), (.06, fz + 1.2), (.075, fz + 1.9), (.055, fz + 2.5), (.09, fz + 2.56), (.06, fz + 2.62), (.09, zr - .62), (.09, zr)], "wood", WH, n=14, at=(x, y, 0))
    ring = lambda r, z: [(*(pt(r, i)), z) for i in range(n)]; m.sweep([(0, 0), (.04, .02), (.06, .10), (.16, .13), (.42, .14), (.44, .20), (.48, .22), (.48, .27), (.0, .30)], ring(r0 + .02, zr - .02), "wood", WH, closed=True); m.poly(ring(r0 - .02, zr - .02)[::-1], "planks", (.75, .78, .72)); m.poly(ring(r0, fz + .002), "planks", (.62, .55, .46), uv=np.array([pt(r0, i) for i in range(n)])); [m.tube([(*(pt(r0 - .1, i)), zr - .04), (0, 0, zr - .04)], .03, "wood", WH, n=6) for i in range(n)]
    pr = [(4.05, .22), (3.4, .48), (2.6, .88), (1.8, 1.42), (1.15, 2.0), (.80, 2.35)]; m.lathe([(r, zr + z) for r, z in pr], "slate", (.60, .66, .62), n=8, a0=math.pi / 8, sm=False, cap=False); [m.tube([(r * math.cos(a), r * math.sin(a), zr + z + .015) for r, z in pr], .035, "metal", (.24, .42, .36), n=8) for a in A]
    zc = zr + 2.35; m.lathe([(.82, zc - .02), (.82, zc + .06), (.62, zc + .08), (.62, zc + .72), (.78, zc + .76), (.80, zc + .84), (.55, zc + 1.05), (.22, zc + 1.45), (.06, zc + 1.8), (.04, zc + 2.0)], "wood", np.array([GN * 1.2, GN * 1.2, WH, WH, WH, WH, (.24, .42, .36), (.24, .42, .36), (.24, .42, .36), (.24, .42, .36)]), n=8, a0=math.pi / 8, sm=False); m.lathe([(.001, zc + 1.98), (.10, zc + 2.07), (.001, zc + 2.17)], "brass", (.75, .55, .25), n=14); m.tube([(0, 0, zc + 2.1), (0, 0, zc + 2.7)], .012, "brass", (.7, .5, .2), n=6)
    for a in range(8): m.push(Tm(rz=45 * a)); m.push(Tm(0, -.578, 0)); m.box(-.16, .16, -.02, .02, zc + .2, zc + .6, "matte", (.03, .04, .035)); [m.box(-.16, .16, -.035, -.015, zc + .2 + j * .08, zc + .23 + j * .08, "wood", GN * 1.4, b=0) for j in range(5)]; m.pop(); m.pop()
    for s in (0, 1):
        m.push(Tm(rz=0 if s == 0 else 180)); yy = -r0 * math.cos(math.pi / 8); m.push(Tm(0, yy, 0)); special.steps(m, -.85, .85, .0, fz, 6, .15, .30, cheeks=False); [(m.box(x - .06, x + .06, -1.85, .0, -.4, .02, "stone", STO), m.tube([(x, .1, fz + .88), (x, -.02, fz + .88), (x, -1.75, .92), (x, -1.80, .0)], .022, "iron", BK, n=8), [m.tube([(x, -.3 * k, fz - .15 * k + .0), (x, -.3 * k, fz - .15 * k + .88)], .009, "iron", BK, n=6) for k in range(1, 6)]) for x in (-.93, .93)]; m.pop(); m.pop()
    special.lampion(m, 0, 0, zr - .05, bm, L=.7, lum=1200)
    for i, (r, a) in enumerate(((1.7, 60), (1.7, 100), (1.8, 140), (1.6, 20))): m.push(Tm(r * math.cos(math.radians(a)), r * math.sin(math.radians(a)), fz, rz=a - 90 + 0)); chair(m, (.30, .10, .05)); m.pop()
    x, y = .4, .55; m.push(Tm(x, y, fz)); m.tube([(0, 0, .0), (0, 0, 1.05)], .012, "iron", BK, n=8); [m.tube([(0, 0, .12), (.24 * math.cos(t), .24 * math.sin(t), .0)], .009, "iron", BK, n=6) for t in (0, 2.1, 4.2)]; m.push(Tm(0, 0, 1.05, rx=35)); m.box(-.26, .26, -.01, .01, 0, .36, "iron", BK); m.quad((-.2, -.012, .02), (.2, -.012, .02), (.2, -.012, .30), (-.2, -.012, .30), "matte", (.78, .75, .66)); m.pop(); m.pop()
def grime_(s, k=1.): return lambda P: np.clip(np.ones(3) * (1.02 - .3 * (fb(P, .8, s) - .3) - .3 * np.exp(-np.maximum(P[:, 2], 0) / .3) * vn(P, 2, s))[:, None], 0, 1)
def islands(L):
    """splits meshes into loose parts and drops the stray little balls (eyes left at the origin)"""
    o = []
    for me in L:
        me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); F = np.array([t.vertices[:] for t in me.loop_triangles]); _, inv = np.unique(np.round(V, 4), axis=0, return_inverse=True); inv = inv.ravel(); p = np.arange(inv.max() + 1)
        for _ in range(400):
            q = p.copy(); f = inv[F]; mn = p[f].min(1); [np.minimum.at(q, f[:, k], mn) for k in range(3)]; q = q[q]
            if (q == p).all(): break
            p = q
        lab = p[inv][F[:, 0]]
        for l in np.unique(lab):
            G_ = F[lab == l]; u, iv = np.unique(G_, return_inverse=True); W = V[u]; e = np.ptp(W, axis=0)
            if e.max() < .16 and W[:, 2].max() < .2: print("dropped a loose part", np.round(W.mean(0), 2), e.round(2)); continue
            o.append((W, iv.reshape(-1, 3)))
    return o
def horse(m):
    """the mill horse, bronze on a granite block"""
    g = (.80, .78, .75); m.box(-1.75, 1.75, -1.05, 1.05, -.4, .16, "granite", np.array(g) * .9, b=.02); m.box(-1.5, 1.5, -.80, .80, .16, .32, "granite", g, b=.02); m.box(-1.32, 1.32, -.62, .62, .32, 1.42, "granite", g, b=.02); m.sweep([(0, 0), (.03, .02), (.05, .07), (.05, .12), (0, .14)], [(-1.32, -.62, 1.38), (1.32, -.62, 1.38), (1.32, .62, 1.38), (-1.32, .62, 1.38)], "granite", g, closed=True); m.box(-1.3, 1.3, -.6, .6, 1.42, 1.53, "granite", g, b=.02); m.box(-1.12, 1.12, -.46, .46, 1.53, 1.60, "brass", (.10, .085, .05), b=.02)
    L = bring.get("ov:725065392aad4b04b7a172f8cd965497", size=2.35); L = [me for me in L if len(me.vertices)]; L = islands(L); V = np.concatenate([q[0] for q in L]); lo, hi = V.min(0), V.max(0); long = 0 if hi[0] - lo[0] > hi[1] - lo[1] else 1; print("horse", np.round(lo, 2), np.round(hi, 2), len(V)); k = 2.35 / (hi - lo).max(); T = Tm(0, 0, 1.60, rz=0 if long == 0 else 90) @ Tm(*(-(lo + hi) / 2 * [1, 1, 0] * k), -lo[2] * k) if False else Tm(0, 0, 1.60, rz=0 if long == 0 else 90) @ Tm(-(lo[0] + hi[0]) / 2 * k, -(lo[1] + hi[1]) / 2 * k, -lo[2] * k, s=k)
    def pat(P): n = fb(P, 1.6, 3); up = np.clip((P[:, 2] - .9) * .5, 0, .6); k = np.clip(n * 1.5 - .45 + up * .5, 0, 1)[:, None]; return np.array((.17, .105, .045)) * (1 - k) + np.array((.14, .25, .19)) * k
    m.push(T); [m.add(V_, F_, "bronze", col=pat(V_), sm=True) for V_, F_ in L]; m.pop()
    printq(m, "plaque", 0, (-.55, -.624, .55), (.55, -.624, .55), (.55, -.624, 1.27), (-.55, -.624, 1.27)); m.sweep([(-.004, 0), (.02, .0), (.02, .025), (-.004, .03)], [(-.57, -.62, .53), (-.57, -.62, 1.29), (.57, -.62, 1.29), (.57, -.62, .53)], "brass", (.5, .36, .16), closed=True, up=(0, -1, 0))
MD["bronze"] = own("brass", 1.4, rough_add=.12)
def notice(m):
    for s in (-1, 1): m.box(s * .95 - .05, s * .95 + .05, -.05, .05, -.4, 2.05, "oak", (.34, .24, .16), b=.008)
    m.box(-.92, .92, -.04, .06, .88, 1.86, "oak", (.34, .24, .16), b=.006); m.quad((-.86, -.042, .94), (.86, -.042, .94), (.86, -.042, 1.80), (-.86, -.042, 1.80), "linen", (.14, .22, .16)); rg = RG(4)
    for i in range(10): x = -.72 + (i % 5) * .345 + rg.uniform(-.03, .03); z = .98 + (i // 5) * .42 + rg.uniform(-.02, .02); w = rg.uniform(.20, .27); m.push(Tm(x, -.046 - .0006 * i, z, ry=rg.uniform(-4, 4))); h = w * asp("notice", i); h = min(h, .37); printq(m, "notice", i, (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)); m.lathe([(.007, 0), (.004, .01)], "gloss", (.6, .05, .04), n=6, at=(0, 0, h - .015)) if False else None; m.pop()
    m.quad((-.88, -.075, .92), (.88, -.075, .92), (.88, -.075, 1.82), (-.88, -.075, 1.82), "glass"); [m.box(*q, "oak", (.30, .21, .14), b=.004) for q in ((-.92, .92, -.085, -.04, .86, .93), (-.92, .92, -.085, -.04, 1.81, 1.88), (-.92, -.86, -.085, -.04, .9, 1.85), (.86, .92, -.085, -.04, .9, 1.85), (-.02, .02, -.085, -.06, .9, 1.85))]
    for s in (-1, 1): m.push(Tm(0, 0, 2.22, rx=s * 32)); m.box(-1.15, 1.15, *((-.42, .0) if s > 0 else (0, .42)), -.03, .0, "planks", (.5, .4, .3), b=.004); m.pop()
def fountain(m): c = (.86, .84, .80); m.lathe([(.30, -.3), (.30, .08), (.22, .12), (.17, .2), (.15, .62), (.20, .72), (.32, .80), (.34, .88), (.31, .90), (.27, .85), (.05, .80), (.04, .82)], "granite", c, n=8, sm=False, cap=False); m.lathe([(.04, .80), (.035, .86), (.02, .88), (.02, .92)], "brass", (.7, .52, .25), n=12); m.tube([(.0, .0, .92), (.03, 0, .95), (.05, 0, .94)], .008, "brass", (.7, .52, .25), n=8); m.box(-.5, .5, -.5, .5, -.35, .01, "granite", np.array(c) * .8, b=.01)
def fl(x, y, rz=0., dz=0.): return Tm(x, y, G(x, y) + dz, rz=rz)
def face(x, y, tx, ty): return math.degrees(math.atan2(ty - y, tx - x)) + 90     # rotation that turns the front (-y) to a target
def sit(id, x, y, rz, n=2):
    a = math.radians(rz - 90); d = np.array([math.cos(a), math.sin(a)]); s = np.array([-d[1], d[0]])
    for k in range(n): o = (k - (n - 1) / 2) * .85; p = np.array([x, y]) + s * o; z = G(x, y); q = p + d * .65; INTER.append(dict(id=f"TOWN_{id}_{k}", type="sit", eye=[round(float(v), 3) for v in (*(p - d * .02), z + 1.18)], yaw=round(math.degrees(a), 1), stand=[round(float(v), 3) for v in (*q, G(*q) + .02)]))
def green():
    m = M(); z = G(CX, CY); bm = fl(CX, CY); bandstand(m, bm); finish(m, "bandstand", bm)
    m = M(); horse(m); hx, hy = 131.6, -258.3; finish(m, "horse", fl(hx, hy, face(hx, hy, 134.0, -270))); INTER.append(dict(id="TOWN_horse", type="read", at=[hx + .1, hy - .7, G(hx, hy) + .9], reach=3, text="The Mill Horse. Nobody ever thanked them. So here it is."))
    m = M(); notice(m); nx, ny = 150.2, -267.4; rz = face(nx, ny, 149.6, -275); finish(m, "notice", fl(nx, ny, rz)); INTER.append(dict(id="TOWN_notice", type="read", at=[nx, ny - .1, G(nx, ny) + 1.4], reach=2.6, text="Spring fair on Saturday. Pies, band, a duck race. The choir needs tenors. Any tenors."))
    m = M(); fountain(m); finish(m, "fountain", fl(141.6, -259.8)); B = msbench(); k = 0
    for a in (18, 162, 198, 342): x, y = CX + 7.6 * math.cos(math.radians(a)), CY + 7.6 * math.sin(math.radians(a)); rz = face(x, y, CX, CY); B.put(fl(x, y, rz), ue_col=1); sit(f"ring{k}", x, y, rz); k += 1
    for x, y, tx, ty in ((142.2, -263.4, 146, -263.4), (147.8, -261.2, 143, -261.2), (136.6, -241.9, 136.6, -250), (153.4, -241.9, 153.4, -250), (127.9, -262.4, 129.5, -266), (134.2, -260.8, 131.6, -258.3), (161.4, -259.0, 158.5, -262.5), (127.3, -246.9, 131, -246.4)): rz = face(x, y, tx, ty); B.put(fl(x, y, rz), ue_col=1); sit(f"green{k}", x, y, rz); k += 1
    P = proto("bin", binp); [P.put(fl(x, y), ue_col=1) for x, y in ((142.3, -265.3), (152.3, -245.3), (137.7, -254.6), (155.0, -241.8), (126.9, -238.6), (163.5, -240.6), (163.4, -266.1))]
    L = proto("glamp", globelamp); GL = [(142.5, -257.8), (147.5, -266.4), (138.3, -245.1), (151.9, -244.6), (131.3, -243.6), (158.6, -243.0), (133.2, -262.3), (158.0, -262.3), (124.4, -268.2), (166.0, -266.9)]; [L.put(fl(x, y), ue_col=1) for x, y in GL]
    for i, (x, y, r) in enumerate(((158.2, -254.2, 20), (162.6, -251.0, -35), (157.0, -249.4, 75))): bput("ph:wooden_picnic_table", fl(x, y, r), col=1)
    m = M(); bikerack(m); finish(m, "rack", fl(126.4, -250.6, 90)); [bikeproto(k).put(fl(126.4 + dx, -250.6 + (k - 2 + (k > 1) * .0) * .75 + .16, 180 * (k % 2) + r) @ Tm(rx=4), ue_col=1) for k, dx, r in ((0, .25, 3), (1, -.2, -4), (3, .3, 2))]
    for i, (x, y) in enumerate(((155.6, -265.7), (160.1, -265.2))): m = M(); bm = fl(x, y, face(x, y, x + .35, y - 5)); stall(m, bm, i); finish(m, f"stall{i}", bm)
    m = M(); rs = [(136.2, -243.6), (153.8, -243.6), (136.0, -256.6), (154.0, -256.6)]; [m.tube([(x, y, G(x, y) - .4), (x, y, G(x, y) + 4.4)], [.045, .03], "wood", (.78, .75, .66), n=10) or m.lathe([(.001, 4.4), (.06, 4.46), (.001, 4.52)], "brass", (.7, .5, .2), n=10, at=(x, y, G(x, y))) for x, y in rs]; ez = z + 4.92
    for i in range(8): a = math.pi / 8 + i * math.pi / 4; e = (CX + 3.95 * math.cos(a), CY + 3.95 * math.sin(a), ez); q = min(rs, key=lambda p: math.hypot(p[0] - e[0], p[1] - e[1])); bunting(m, e, (*q, G(*q) + 4.3), .35, seed=i)
    a, b = GL[4], GL[2]; [bunting(m, (*p, G(*p) + 3.0), (*q, G(*q) + 3.0), .6, seed=9 + i) for i, (p, q) in enumerate(((GL[6], GL[0]), (GL[0], GL[1]), (GL[1], GL[7]), (GL[2], GL[4]), (GL[3], GL[5])))]; finish(m, "bunting")
    F_ = [proto(f"planter{k}", planter, k) for k in range(4)]; [F_[i % 4].put(fl(x, y, i * 50), ue_col=1) for i, (x, y) in enumerate(((139.4, -236.9), (150.6, -236.9), (136.4, -239.9), (153.6, -239.9), (125.9, -245.6), (125.9, -239.3), (142.6, -268.9), (147.4, -268.6)))]
def on(x, side, off, rz=0., dz=.012):
    """place on the pavement: x along the street, off from the centre line (5.3 kerb .. 8.7 fronts). front looks to the road, rz turns it"""
    p = block.edge(x, side, off); t = block.tang(x); a = math.degrees(math.atan2(t[1], t[0])) + (0 if side == "N" else 180); return Tm(p[0], p[1], G(*p) + dz, rz=a + rz)
def HEROX(x, sd): return sd == "S" and 103.6 < x < 138.7          # pavement of the STORE patch: hero/fronts3.py walk() stands there
def pavement():
    B = msbench(); k = 0
    for x, sd in ((92.9, "N"), (67.5, "N"), (187.0, "N"), (208.6, "N"), (240.0, "N"), (122.6, "S"), (163.4, "S"), (189.5, "S"), (233.0, "S"), (266.0, "S"), (72.0, "S")):   # benches along the kerb look at the shops
        k += HEROX(x, sd)
        if HEROX(x, sd): continue
        mw = on(x, sd, 6.62, 180); B.put(mw, ue_col=1); a = math.degrees(math.atan2(mw[1, 0], mw[0, 0])); sit(f"street{k}", mw[0, 3], mw[1, 3], a); k += 1
    F_ = [proto(f"planter{k}", planter, k) for k in range(4)]
    for i, (x, sd, o) in enumerate(((95.9, "N", 8.2), (104.0, "N", 8.2), (190.9, "N", 6.5), (201.4, "N", 6.5), (182.0, "N", 8.2), (177.4, "N", 8.2), (224.4, "N", 6.5), (170.0, "S", 8.2), (182.6, "S", 8.2), (112.8, "S", 6.5), (158.8, "S", 6.5), (203.2, "S", 6.5), (219.9, "S", 6.5), (252.0, "S", 8.1), (143.9, "S", 6.5), (60.5, "N", 6.5), (77.0, "N", 8.15), (74.8, "N", 8.15))): HEROX(x, sd) or F_[i % 4].put(on(x, sd, o, i * 40), ue_col=1)   # what grows in the tubs is FLORA's (level FL_TOWN, reads the places from TOWN_planter*.inst)
    N_ = [proto(f"news{k}", newsbox, k) for k in range(3)]
    for x, sd, ks in ((246.2, "N", (0, 2)), (199.9, "S", (2, 0, 1)), (275.0, "N", (0, 1))): [N_[k].put(on(x + i * .56, sd, 6.35, 180 + (i * 5 - 4)), ue_col=1) for i, k in enumerate(ks)]
    A_ = [proto(f"aboard{k}", aboard, k) for k in range(4)]; [A_[k].put(on(x, sd, o, r), ue_col=1) for x, sd, o, r, k in ((228.0, "N", 7.6, 80, 0), (193.0, "N", 6.7, 84, 1), (78.6, "N", 7.7, 95, 2), (254.3, "S", 7.7, 85, 3), (286.0, "S", 7.7, 98, 2))]
    T_, C_ = proto("ctable", ctable), proto("cchair", chair)                                       # cafe tables in front of the cafe, either side of its door
    for i, x in enumerate((192.6, 194.1, 198.6)):
        mw = on(x, "N", 8.05); T_.put(mw, ue_col=1); [C_.put(mw @ Tm(s * .62, dy, 0, rz=-90 * s + r), ue_col=1) for s, dy, r in ((-1, .02, 8), (1, -.05, -14 + 9 * i))]; [bput(q, mw @ Tm(a, b, .742, rz=c)) for q, a, b, c in (("mug_orange", -.14, .04, 30), ("tea_cup_only", .15, -.06, 100)) if i != 1]
        for s in (-1, 1): p = mw @ np.array([s * .62, 0, 0, 1]); yw = math.degrees(math.atan2(mw[1, 0], mw[0, 0])) + (0 if s < 0 else 180); d = np.array([mw[0, 1], mw[1, 1]]); INTER.append(dict(id=f"TOWN_cafe{i}{'ab'[s > 0]}", type="sit", eye=[round(float(p[0]), 3), round(float(p[1]), 3), round(float(p[2]) + 1.19, 3)], yaw=round(yw, 1), stand=[round(float(v), 3) for v in (*(p[:2] - d * .62), p[2] + .01)]))
    [bikeproto(k).put(on(x, sd, o, r) @ Tm(rx=6), ue_col=1) for x, sd, o, r, k in ((284.2, "S", 8.25, 0, 2), (290.0, "S", 8.25, 180, 0), (247.6, "N", 8.28, 0, 1))]
def tparts(t):
    V, C_ = np.concatenate(t.V), np.concatenate(t.C)
    for F, U, mt, sm in t.F: q, i = np.unique(F, return_inverse=True); yield mt, (V[q], i.reshape(F.shape), C_[q])
def festoon():
    """the spring fair: strings of flags over Main Street and a cloth banner, tied to hooks in the fronts"""
    m = M(); W_ = 8.70
    for i, (xn, xs, h) in enumerate(((56.5, 58.5, 6.7), (74.5, 72.5, 6.3), (90, 86, 6.6), (100.5, 104, 0), (197, 200, 6.5), (206.5, 209, 6.4), (221, 224, 6.4), (238, 235.5, 6.5), (250.5, 255.5, 6.3))):
        if not h: continue
        a, b = block.edge(xn, "N", W_), block.edge(xs, "S", W_); za, zb = G(*a) + h, G(*b) + h; bunting(m, (*a, za), (*b, zb), .75, seed=20 + i)
        for p, z in ((a, za), (b, zb)): m.lathe([(.03, z - .03), (.03, z + .03)], "iron", (.08, .08, .08), n=8, at=(p[0], p[1], 0))
    a, b = np.array(block.edge(188.6, "N", W_), float), np.array(block.edge(188.6, "S", W_), float); d = (b - a) / np.linalg.norm(b - a); no = np.array([d[1], -d[0]]); c = (a + b) / 2; z0 = G(*c) + 5.35; L, H = 8.4, 1.05; nu, nv = 56, 10; U, V_ = np.meshgrid(np.linspace(-L / 2, L / 2, nu), np.linspace(0, H, nv))
    wave = lambda u, v: (.07 * np.sin(u * 1.9 + .5) + .035 * np.sin(u * 4.3 + 2)) * (1.15 - .5 * np.abs(v / H - .5)); drop = lambda u: -.16 * (1 - (2 * u / L) ** 2); pt = lambda u, v, o=0.: np.stack([c[0] + d[0] * u + no[0] * (wave(u, v) + o), c[1] + d[1] * u + no[1] * (wave(u, v) + o), z0 + v + drop(u)], -1); F = gridf(nu, nv)
    edge_ = ((V_ < .09) | (V_ > H - .09))[..., None]; col = np.where(edge_, (.50, .05, .04), (.80, .76, .66)) * (1 - .10 * np.random.default_rng(5).random(U.shape))[..., None]
    for sg in (1, -1): m.add(pt(U, V_, .002 * sg).reshape(-1, 3), F if sg > 0 else F[:, ::-1], "cloth", col=col.reshape(-1, 3), sm=True)
    for sg in (1, -1):                                                     # letters follow the cloth on both faces
        t = M(); special.text(t, "SPRING FAIR", .72, 0, 0, .41, "cloth", (.50, .05, .04), "Rye-Regular.ttf", .004); special.text(t, "SATURDAY ON THE GREEN  \u00b7  PIES, BAND, DUCK RACE", .29, 0, 0, .13, "cloth", (.06, .10, .16), "BebasNeue-Regular.ttf", .004, width=L - .6)
        for mt, (vv, ff, cc) in tparts(t): q = pt(vv[:, 0] * sg, vv[:, 2], .0); q[:, :2] += no * (sg * (.013 - vv[:, 1]))[:, None]; m.add(q, ff, mt, col=cc)
    for sx, e in ((-1, a), (1, b)):
        for v in (0, H): p = pt(np.array(sx * L / 2), np.array(float(v))); m.tube([tuple(p), (e[0], e[1], z0 + v + (.35 if v else -.1))], .006, "linen", (.6, .52, .4), n=5)
    finish(m, "festoon")
def tidy(path, new, key="id"):
    """adds or replaces our entries in a shared json list"""
    try: L = json.load(open(path))
    except Exception: L = []
    L = [q for q in L if not str(q.get(key, "")).startswith("TOWN_")] + new; json.dump(L, open(path + ".tmp", "w"), indent=0); os.replace(path + ".tmp", path)
