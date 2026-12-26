# part of store.py (exec). goods in the windows: nothing stands in anything else, scanned shoes in the cobbler's window
import bring
class Place:
    """remembers the floor each thing takes. put(x, y, w, d, rz) says True when nothing else is there"""
    def __init__(s, x0, x1, y0, y1): s.b = (x0, x1, y0, y1); s.L = []
    def box(s, x, y, w, d, rz=0.): a = math.radians(rz); c, q = abs(math.cos(a)), abs(math.sin(a)); W, D = (w * c + d * q) / 2, (w * q + d * c) / 2; return x - W, x + W, y - D, y + D
    def put(s, x, y, w, d, rz=0., gap=.008):
        a = s.box(x, y, w, d, rz); b = s.b
        if a[0] < b[0] or a[1] > b[1] or a[2] < b[2] or a[3] > b[3] or any(a[0] < e[1] + gap and a[1] > e[0] - gap and a[2] < e[3] + gap and a[3] > e[2] - gap for e in s.L): return False
        s.L.append(a); return True
def size_(key):
    """width, depth, height as d.put() will show it"""
    lo, hi = bsize(key); q = np.array(hi) - np.array(lo); k = display.SCALE[key] / float(q.max()) if key in display.SCALE else 1.; return q * k, (np.array(hi) + np.array(lo)) / 2 * k
from toys import WOOD, RED, CRM, NAVY, YEL, block as tblock, rocket, ball, lorry, tower, top_; from props import _MS
def stepcloth(m, u0, u1, lv, z, col, y1=1.255):
    """one cloth over the steps: lv = [(y where the step begins, height)]. Tops flat or a hair lower (goods stand on them), folds only on the upright parts, hem on the floor"""
    r = .014; P = [(lv[0][0] - .004, .001, 1.)]; h0 = 0.
    for k, (y, h) in enumerate(lv): P += [(y, h0 + (h - h0) * t, 1.) for t in (.08, .25, .45, .65, .85)] if k == 0 else [(y, h0 + (h - h0) * t, 1.) for t in (.02, .25, .45, .65, .85)]; P += [(y + r - r * math.cos(t), h - r + r * math.sin(t), .5 * math.cos(t)) for t in np.linspace(.3, math.pi / 2, 5)]; ye = lv[k + 1][0] if k + 1 < len(lv) else y1; P += [(y + r + (ye - y - r) * t, h, 0.) for t in (.1, .3, .5, .7, .9, .995)]; h0 = h
    P = np.array(P); X = np.arange(u0, u1 + .001, (u1 - u0) / round((u1 - u0) / .022)); nx, np_ = len(X), len(P); x = np.tile(X, np_); q = np.repeat(P, nx, 0); f = q[:, 2]; Q = np.c_[x, 0 * x, q[:, 1]]; am = fb(np.c_[x, 0 * x, q[:, 1] * .25], 5., 7) - .35; fold = np.clip(am, 0, 1) * .030 * (1.15 - np.clip(q[:, 1] / lv[-1][1], 0, 1) * .4)
    V = np.c_[x, q[:, 0] - f * fold, z + q[:, 1] - (1 - f) * .0014 * vn(np.c_[x, q[:, 0], 0 * x], 6., 3) * (q[:, 1] > .02)]; al = np.repeat(np.r_[0, np.cumsum(np.linalg.norm(np.diff(P[:, :2], axis=0), axis=1))], nx); c = np.array(col) * (1.04 - .30 * f * np.clip(.5 - am * 1.6, 0, 1) - .16 * fb(np.c_[x, q[:, 0], q[:, 1]], 2.1, 5))[:, None]; m.add(V, gridf(nx, np_), "linen", uv=np.c_[x, al], col=np.clip(c, 0, 1), sm=True)
    for s, xx in ((-1, u0), (1, u1)): L = [(xx, y, z + h) for y, h, _ in P] + [(xx, y1, z)]; m.fan(L if s > 0 else L[::-1], "linen", np.array(col) * .8)
def towel(m, x, y, z, w, dp, h, col, stripe, rg, rz=0.):
    """one folded towel or blanket: round fold to the street, soft edges, two woven stripes"""
    nu, nt = 25, 28; u = np.linspace(-1, 1, nu); t = np.linspace(0, 2 * np.pi, nt + 1)[:-1]; e = lambda a, p: np.sign(a) * np.abs(a) ** p; U, T_ = np.meshgrid(u, t, indexing="ij"); U, T_ = U.ravel(), T_.ravel(); end = np.clip((np.abs(U) - .93) / .07, 0, 1); k = 1 - .20 * end ** 2; yy = e(np.cos(T_), .30) * dp / 2 * (1 - .012 * end); zz = e(np.sin(T_), .62) * h / 2 * k; sag = -.0035 * np.clip(np.abs(yy) / (dp / 2) - .75, 0, 1) - .003 * np.abs(U) ** 6; P = np.c_[U * w / 2, yy, zz]; n = fb(P + [x * 3, z * 9, 0], 9., int(rg.integers(999))) - .5; P[:, 1] += n * .006; P[:, 2] += h / 2 + (zz > 0) * (sag + n * .0022); P[:, 2] = np.maximum(P[:, 2], 0)
    s = (np.abs(U - .66) < .035) | (np.abs(U - .80) < .018); c = np.where(s[:, None], np.array(stripe), np.array(col)) * (1 - .10 * n - .25 * np.exp(-((zz + h * .02) / (h * .07)) ** 2) * (end > .3) - .12 * (zz < -h * .3))[:, None]; m.push(Tm(x, y, z, rz=rz)); F = [(i * nt + j, i * nt + (j + 1) % nt, (i + 1) * nt + (j + 1) % nt, (i + 1) * nt + j) for i in range(nu - 1) for j in range(nt)]; m.add(P, np.array(F)[:, ::-1], "linen", uv=np.c_[P[:, 0], T_ / 6.283 * (dp * 2)], col=np.clip(c, 0, 1), sm=True)
    for i, q in ((0, 1), (nu - 1, -1)): m.fan([tuple(v) for v in P[i * nt:(i + 1) * nt][::q]], "linen", np.array(col) * .80)
    m.pop()
def linens(m, x, y, z, w, dp, n, pal, rg, h=.034):
    for k in range(n): a, b_ = pal[int(rg.integers(len(pal)))], pal[int(rg.integers(len(pal)))]; towel(m, x + rg.normal(0, .004), y + rg.normal(0, .004), z + k * (h - .0035), w * rg.uniform(.96, 1.02), dp * rg.uniform(.96, 1.02), h, a, b_, rg, rg.normal(0, 1.2))
TOWELS = [(.42, .10, .08), (.56, .52, .43), (.14, .20, .29), (.60, .56, .47), (.22, .29, .20), (.55, .36, .14)]; WOOL = [(.20, .045, .04), (.09, .13, .17), (.33, .28, .20), (.10, .14, .09), (.42, .37, .28)]
bring.M.update(ms_basket_a=(*_MS("wicker_basket_wjkjegiaw_mid"), 0, "r", dict(tex=1024)), ms_basket_b=(*_MS("old_wicker_basket_ukqpfhsaw_mid"), 0, "r", dict(tex=1024)), ms_basket_c=(*_MS("historic_bazaar_basket_wicker_old_10_xflffau_mid"), 0, "r", dict(tex=1024)), ms_basket_d=(*_MS("historic_bazaar_basket_wicker_old_03_xfkpbcd_mid"), 0, "r", dict(tex=1024)), ms_carton_a=(*_MS("cardboard_box_slightly_used_tfnndjepa_mid"), 0, "r", dict(tex=1024)), ms_carton_b=(*_MS("cardboard_box_slightly_used_tfvjabqpa_mid"), 0, "r", dict(tex=1024)), ms_woodbox=(*_MS("old_wooden_box_tmdmebrjw_mid"), 0, "r", dict(tex=1024)))
def dimewin(d):
    """two show windows, each in five groups as such shops did it: the same thing piled up, a few taken out of the box, one price card. Left toys, right household. Everything stands on a flat level of its own (Place), nothing hangs"""
    rg = RG(90 + d.i); m = d.m; z = d.z; m.quad((d.u0, .16, z + .002), (d.u1, .16, z + .002), (d.u1, 1.28, z + .002), (d.u0, 1.28, z + .002), "paper", (.33, .25, .17)); L = d.u1 - d.u0; bad = []
    stepcloth(m, d.u0 + .05, d.u1 - .05, [(.52, .15), (.83, .32)], z, [(.105, .035, .03), (.10, .135, .095)][d.i % 2]); zs = z + .80; y0 = 1.10; up = [d.u0 + .13, d.u0 + L * .305, d.u0 + L * .70, d.u1 - .13]
    H = [z + .003, z + .1502, z + .3202, zs + .0006]; top = [2.1, 2.0, zs - .022 - z - .325, d.top - zs - .02]; P = [Place(d.u0 + .05, d.u1 - .05, a, b_) for a, b_ in ((.18, .512), (.522, .826), (.842, 1.255), (.945, 1.255))]; P[2].L += [(x - .014, x + .014, y0 - .14, y0 + .16) for x in up]; Y = [.35, .675, 1.0485, 1.10]
    def put(key, lv, x, rz=0., dy=0., h=None, n=1):
        """one model, tried a little to the left and right until it stands free. h = height in metres if it must be another size"""
        lo, hi = (np.array(q) for q in bsize(key)); k = h / float(hi[2] - lo[2]) if h else display.SCALE[key] / float((hi - lo).max()) if key in display.SCALE else 1.; q = (hi - lo) * k; c = (hi + lo) / 2 * k
        if q[2] > top[lv]: k *= (top[lv] - .01) / q[2]; q = (hi - lo) * k; c = (hi + lo) / 2 * k
        for t in range(41):
            dx = (t + 1) // 2 * .012 * (-1) ** t; a = math.radians(rz)
            if P[lv].put(x + dx, Y[lv] + dy, q[0], q[1], rz, .010): d.put(key, x + dx - c[0] * math.cos(a) + c[1] * math.sin(a), Y[lv] + dy - c[0] * math.sin(a) - c[1] * math.cos(a), rz, H[lv] - lo[2] * k, sc=k); return True
        bad.append((key, lv, round(x - d.u0, 2), q.round(2).tolist())); return False
    def own(lv, x, w, dp, dy=0., rz=0.):
        for t in range(41):
            dx = (t + 1) // 2 * .012 * (-1) ** t
            if P[lv].put(x + dx, Y[lv] + dy, w, dp, rz, .008): return x + dx, Y[lv] + dy, H[lv]
        bad.append(("own", lv, round(x - d.u0, 2), (w, dp))); return None
    def pile(lv, x, ids, n, s, asp_=1., rows=9, dp=.055, dy=0., kind="box", rz=0.):
        """n packets in the lowest row, one less in each row above. ids are taken in turn, row by row"""
        g = s + .005; r_ = min(rows, n, int((top[lv] - .004) / (s * asp_ + .0006))); q = own(lv, x, n * g + .02, dp + .03, dy, rz)
        if not q: return
        a = math.radians(rz)
        for r in range(r_):
            for i in range(n - r): u = (i - (n - r - 1) / 2) * g + rg.normal(0, .0009); v = -dp / 2 + rg.normal(0, .0022); pbox(m, kind, ids[r % len(ids)] if len(ids) < 3 else ids[(i + r) % len(ids)], q[0] + u * math.cos(a) - v * math.sin(a), q[1] + u * math.sin(a) + v * math.cos(a), q[2] + r * (s * asp_ + .0004), s, dp, s * asp_, rz + rg.normal(0, .5))
    def price(i, x, lv=0, dy=-.12, w=.125):
        q = own(lv, x, w + .01, .05, dy)
        if not q: return
        up_ = .058 if lv == 0 else .0          # the front row stands on little wire feet, else the window frame hides the lower half from the pavement
        if up_: m.lathe([(.0005, q[2] + .0045), (.017, q[2] + .0040), (.0195, q[2] + .0022), (.0195, q[2])], "chrome", (.55, .53, .48), n=20, at=(q[0], q[1] + .006, 0)); m.tube([(q[0], q[1] + .006, q[2] + .003), (q[0], q[1] + .006, q[2] + up_ + .016)], .0014, "chrome", (.55, .53, .48), n=8); m.box(q[0] - .009, q[0] + .009, q[1] - .0045, q[1] + .0085, q[2] + up_ - .002, q[2] + up_ + .006, "chrome", (.55, .53, .48), b=.001)
        card(m, "price", i, q[0], q[1], q[2] + up_, w, lean=rg.uniform(9, 15), rz=rg.uniform(-3, 3))
    X = lambda f: d.u0 + L * f
    if d.i % 2 == 0:
        # bricks
        pile(2, X(.115), [2], 3, .145, dp=.10); q = own(1, X(.115), .24, .16)
        if q: s = .040; [tblock(m, q[0] + (i - (2 - r) / 2) * .049, q[1] + rg.normal(0, .002), q[2] + r * (s + .0003), s, rg.uniform(-9, 9), WOOD[(i + r * 2) % 5]) for r in range(3) for i in range(3 - r)]
        for fx, i in ((.075, 1), (.125, 4), (.155, 0)):
            q = own(0, X(fx), .06, .06, rg.uniform(-.03, .05)); q and tblock(m, q[0], q[1], q[2], .040, rg.uniform(-40, 40), WOOD[i])
        price(0, X(.10))
        # lorries
        pile(2, X(.30), [0, 7], 2, .20, dp=.12); q = own(1, X(.285), .335, .13, 0., -14)
        if q: m.push(Tm(*q, rz=-14)); lorry(m, 0, RG(3)); m.pop()
        q = own(0, X(.315), .335, .13, .05, 9)
        if q: m.push(Tm(*q, rz=189)); lorry(m, 7, RG(4)); m.pop()
        price(1, X(.27))
        # the bear
        put("ov:6d523d60eaf14b4097bcc953db69f8d2", 1, X(.50), -92, h=.345); pile(2, X(.50), [1, 8], 3, .145, dp=.09, rows=2); price(2, X(.50))
        q = own(0, X(.425), .23, .17, .03)
        if q:
            x_, y_, z_ = q; [m.box(*b_, "satin", (.30, .22, .12), b=.001) for b_ in ((x_ - .11, x_ + .11, y_ - .08, y_ + .08, z_, z_ + .003), (x_ - .11, x_ + .11, y_ - .08, y_ - .077, z_, z_ + .022), (x_ - .11, x_ + .11, y_ + .077, y_ + .08, z_, z_ + .022), (x_ - .11, x_ - .107, y_ - .08, y_ + .08, z_, z_ + .022), (x_ + .107, x_ + .11, y_ - .08, y_ + .08, z_, z_ + .022))]          # a tray of marbles, one layer
            for r in range(9):
                for i in range(11 - r % 2):
                    if rg.random() < .93: ball(m, x_ - .097 + (i + .5 * (r % 2)) * .0194, y_ - .067 + r * .0168, .0095, [WOOD[1], (.60, .10, .06), (.05, .24, .22), (.55, .50, .40), (.30, .10, .32)][int(rg.integers(5))], z=z_ + .003, n=20, k=13)
        price(5, X(.375), dy=-.10)
        # rockets
        pile(2, X(.695), [10, 3], 3, .145, dp=.09)
        for fx, h, c in ((.665, .29, RED), (.71, .22, (.03, .25, .12)), (.75, .25, NAVY)):
            q = own(1, X(fx), h * .52, h * .52); q and rocket(m, q[0], q[1], q[2], h, c)
        for fx, s, c1, c2 in ((.625, .9, RED, CRM), (.665, .75, NAVY, YEL), (.70, .8, (.03, .25, .12), CRM)):
            q = own(0, X(fx), .10, .13, .05); q and top_(m, q[0], q[1] + .045 * s, q[2], s, c1, c2, rg.uniform(-14, 14))
        price(3, X(.75)); price(4, X(.64))
        # puzzles and towers
        pile(2, X(.89), [5, 12], 2, .205, dp=.05); q = own(1, X(.86), .11, .11, 0., 0.)
        if q: m.push(Tm(*q, rz=22)); tower(m, RG(12)); m.pop()
        pile(1, X(.925), [9], 2, .125, dp=.08); pile(0, X(.90), [11, 6], 4, .088, dp=.04, rows=2, dy=.06); price(6, X(.835)); price(7, X(.945), dy=-.12)
        shelf_ = [("ship", 84), ("globe", 0)]; fx_ = (.42, .60); piles = [(.215, [7], 2, .19), (.76, [13], 3, .15)]; lin = []
    else:
        # chemist's goods
        pile(2, X(.115), [4], 5, .092, 1.4375, 3, .05, kind="label"); put("kettle_steel", 1, X(.075), 24); put("tea_pot", 1, X(.165), -78); pile(0, X(.12), [9, 21], 4, .078, 1.4375, 2, .045, .06, "label"); price(15, X(.06)); price(16, X(.18)); price(9, X(.21), 1, -.09)
        # wireless
        put("radio_green", 2, X(.31), 7); put("radio", 1, X(.30), -8); put("telephone", 1, X(.392), 4, .03); price(10, X(.27))
        # baskets and towels
        put("ms_basket_a", 2, X(.50), 20, h=.205); put("ms_basket_b", 1, X(.49), 0, h=.108); q = own(0, X(.455), .29, .21, .04); q and linens(m, *q, .27, .19, 3, TOWELS, rg, .030); q = own(0, X(.54), .29, .21, .04); q and linens(m, *q, .27, .19, 4, TOWELS, rg, .030); price(11, X(.40)); price(12, X(.50), dy=-.13)
        # clocks
        put("clock_mantel", 2, X(.69), 4)
        for fx, r_ in ((.65, -16), (.69, 5), (.73, 14)): put("h_alarm", 1, X(fx), r_)
        pile(0, X(.70), [6, 18], 4, .070, 1.4375, 2, .04, .06, "label"); price(13, X(.64)); price(17, X(.76))
        # buckets
        put("bucket_zinc", 2, X(.815), 30); put("bucket_blue", 2, X(.905), -20); put("watering_can", 1, X(.88), 98); pile(0, X(.90), [8, 20], 3, .09, 1.4375, 2, .05, .05, "label"); price(14, X(.84))
        noflame(); shelf_ = [("suitcase_b", 1), ("lamp_oil", 0), ("vase_d", 30)]; fx_ = (.175, .445, .625); piles = []; lin = [(.345, 5), (.53, 6), (.715, 4), (.80, 6)]
    m.box(d.u0 + .12, d.u1 - .12, y0 - .15, y0 + .15, zs - .022, zs, "planks", (.40, .33, .24), b=.003); [m.box(x - .012, x + .012, y0 - .13, y0 + .15, z, zs - .022, "planks", (.34, .28, .20), b=.002) for x in up]
    for (k_, r_), fx in zip(shelf_, fx_): put(k_, 3, X(fx), r_)
    for fx, ids, n, s in piles: pile(3, X(fx), ids, n, s, dp=.10)
    for fx, n in lin: q = own(3, X(fx), .34, .27); q and linens(m, *q, .32, .25, n, WOOL, rg, .040)
    print("WIN", d.i, "width", round(L, 2), "placed", [len(p.L) for p in P], "no room for", bad, flush=True)
# ---------- shoes: scans and models from Sketchfab (CC-BY, assets/CREDITS.md), turned so that the toe looks to the street, one mirrored for the other foot
SHOES = [("a77f8c86090042c1973db829e3fb8b1e", .27), ("1ed333dc22e74cf6b4aeb2c9dabd469c", .29), ("6d656faa5a1d4309a43cb5763cba002f", .24), ("27abe84ed89345f39b529f09757c4de8", .24), ("2ca0ce74910147a1a1774b2fac9bc9c6", .30), ("c0263f184b484120aef43b611df24ae0", .28), ("a337046823fc4e41a3cc7187d263d046", .25), ("0ad165ecf7264702b7b805b1d0c3967e", .25)]
SHW = {}
def noflame(key="lamp_oil"):
    """the model of the oil lamp burns: takes the flame off (the lower part of the mesh that also holds the chimney) and gives the chimney the glass of the jars, its own is invisible in the game"""
    import bmesh
    for me in get(key):
        if len(me.materials) < 2: continue
        Z = {}; [Z.setdefault(p.material_index, []).extend(me.vertices[v].co.z for v in p.vertices) for p in me.polygons]; H_ = {i: max(z) - min(z) for i, z in Z.items()}
        if len(H_) < 2: continue
        fl_ = min(H_, key=H_.get); print("FLAME off", key, {me.materials[i].name: round(h, 3) for i, h in H_.items()}, "->", me.materials[fl_].name, flush=True)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.delete(b, geom=[p for p in b.faces if p.material_index == fl_], context="FACES")
        for p in b.faces: p.material_index = 0; p.smooth = True
        b.to_mesh(me); b.free(); me.materials.clear(); me.materials.append(kit.mat("glass"))
def shoepair(i):
    """keys of the left and the right shoe; SHW = width, height"""
    from mathutils import Matrix; k = f"sh{i}"
    if k + "L" in BM: return k
    uid, L = SHOES[i]; ms = [q.copy() for q in bring.get("ov:" + uid, size=L, tris=9000, tex=1024) if len(q.vertices)]; V = np.concatenate([bring._co(q) for q in ms]); c = (V.max(0) + V.min(0)) / 2; C = np.cov((V - V.mean(0))[:, :2].T); w, U = np.linalg.eigh(C); a = U[:, 1]; Q = (V - c) @ np.array([[-a[1], a[0], 0], [a[0], a[1], 0], [0, 0, 1.]]).T; n = np.ptp(Q[:, 1]); top = lambda s: Q[s * Q[:, 1] > .28 * n][:, 2].max()
    s = -1. if top(-1) > top(1) else 1.                                                                        # the heel end is the higher one: it goes to the back
    R_ = np.eye(4); R_[:2, :2] = [[-a[1] * s, a[0] * s], [a[0] * s, a[1] * s]]; R_[:2] *= np.sign(np.linalg.det(R_[:3, :3])) if False else 1.
    if np.linalg.det(R_[:3, :3]) < 0: R_[0] *= -1
    z = (V @ R_[:3, :3].T)[:, 2].min(); W = V @ R_[:3, :3].T; k_ = L / np.ptp(W[:, 1]); mid = (W.max(0) + W.min(0)) / 2; X = np.diag([k_, k_, k_, 1.]) @ Tm(-mid[0], -mid[1], -z) @ R_; SHW[k] = (np.ptp(W[:, 0]) * k_, (W[:, 2].max() - z) * k_)
    for q in ms: q.transform(Matrix(X.tolist()))
    mir = [q.copy() for q in ms]
    for q in mir: q.transform(Matrix.Diagonal((-1, 1, 1, 1))); q.flip_normals()
    BM[k + "L"], BM[k + "R"] = ms, mir; print("SHOE", k, np.round(SHW[k], 3), flush=True); return k
def shoewin(d):
    """a cobbler's window: a few pairs waiting for their owners, each with its ticket; tins, a last, nothing new"""
    rg = RG(400 + d.i); m = d.m; m.quad((d.u0, .16, d.z + .003), (d.u1, .16, d.z + .003), (d.u1, 1.26, d.z + .003), (d.u0, 1.26, d.z + .003), "paper", (.33, .25, .17)); T_ = [(.34, d.z + .004), (.66, d.z + .16), (.98, d.z + .32)]
    for k, (y, z) in enumerate(T_[1:]): [m.box(d.u0 + .10, d.u1 - .10, y - .14 + q * .094, y - .14 + (q + 1) * .094 - .003, z - .018 + rg.normal(0, .0006), z, "planks", np.array((.40, .32, .23)) * rg.uniform(.75, 1.05), b=.002) for q in range(3)]; [m.box(x - .012, x + .012, y - .12, y + .13, d.z, z - .018, "planks", (.33, .27, .19), b=.002) for x in (d.u0 + .14, d.u1 - .14, d.c)]
    P = [Place(d.u0 + .10, d.u1 - .10, y - .15, y + .15) for y, _ in T_]; order = [int(i) for i in rg.permutation(len(SHOES)) if i != 4] * 3          # 4 tears into shards and loose laces when it is reduced (fault 95)
    tick = [int(i) for i in rg.permutation(16)]; tins = [int(i) for i in rg.permutation(40)]
    for r, (y, z) in enumerate(T_):
        x = d.u0 + .22 + .1 * rg.random()
        while x < d.u1 - .2:
            q = rg.random()
            if q < .20: x += rg.uniform(.10, .3); continue
            if q < .82:
                k = shoepair(order.pop(0)); w, h = SHW[k]; rz = rg.uniform(-28, 28); W = 2 * w + .03
                if P[r].put(x + W / 2, y, W, .29, rz if abs(rz) < 12 else 0.):
                    rz = np.clip(rz, -11, 11); a = math.radians(rz)
                    for s, f in ((-1, "L"), (1, "R")): bput(k + f, d.bm @ m.T @ Tm(x + W / 2 + s * (w / 2 + .010) * math.cos(a), y + s * (w / 2 + .010) * math.sin(a) + rg.normal(0, .006), z + .001, rz=rz + s * rg.uniform(1, 6)))
                    if rg.random() < .7 and r < 2: m.push(Tm(x + W / 2 + rg.uniform(-.03, .03), y - .147, z + .002, rz=rg.uniform(-20, 20))); m.box(-.032, .032, -.022, .022, 0, .0012, "paper", (.62, .50, .30), b=0); m.pop()
                x += W + rg.uniform(.07, .20)
            else:
                n = int(rg.integers(2, 5)); i = tins.pop()                                                 # tins of polish, stacked
                if P[r].put(x + .045, y + .05, .10, .10): [m.lathe([(.001, z + .001 + j * .027), (.041, z + .001 + j * .027), (.0415, z + .024 + j * .027), (.043, z + .0245 + j * .027), (.042, z + .0275 + j * .027), (.001, z + .0275 + j * .027)], "satin", [(.05, .045, .04), (.24, .09, .03), (.14, .02, .02)][i % 3], n=24, at=(x + .045 + rg.normal(0, .002), y + .05 + rg.normal(0, .002), 0), cap=False) for j in range(n)]
                x += .14
    card(m, "card", 3, d.c + .1, .215, d.z + .004, .17, lean=12, rz=-6) if P[0].put(d.c + .1, .235, .18, .06) else None
