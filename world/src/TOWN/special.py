"""The buildings that are not ordinary shops: town hall, bank, library, post office, cinema, firehouse, garage, chapel, petrol station, house"""
from facade import *
import inside
def belt(*a, **k): import build as B_; return B_.belt(*a, **k)
F, X = {}, {}; EX = {}                                      # EX: extra sign places for fronts.json
PL = lambda W, D: dict(F=np.eye(4), R=np.array([[0, -1, 0, W], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]), L=np.array([[0, 1, 0, 0], [-1, 0, 0, D], [0, 0, 1, 0], [0, 0, 0, 1.]]), B=np.array([[-1, 0, 0, W], [0, -1, 0, D], [0, 0, 1, 0], [0, 0, 0, 1.]]))
def text(m, s, size, x, y, z, mt="stone", col=(.2, .18, .15), font="Cinzel[wght].ttf", depth=.02, width=None, align="CENTER"):
    """raised letters facing the street, centre x, foot at z"""
    c = bpy.data.curves.new("t", "FONT"); f = RT + "/assets/fonts/" + font; c.font = next((q for q in bpy.data.fonts if os.path.basename(q.filepath) == font), None) or bpy.data.fonts.load(f); c.body = s; c.size = size; c.extrude = depth / 2; c.align_x = align; c.resolution_u = 3; o = bpy.data.objects.new("t", c); bpy.context.scene.collection.objects.link(o); bpy.context.view_layer.update(); me = o.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); me.calc_loop_triangles(); V = np.array([v.co[:] for v in me.vertices]); T = np.array([t.vertices[:] for t in me.loop_triangles])
    if len(T): k = 1. if not width else min(1., width / (np.ptp(V[:, 0]) + 1e-6)); m.add(np.c_[V[:, 0] * k + x, -V[:, 2] + y, V[:, 1] * k + z], T, mt, col=col)
    o.to_mesh_clear(); bpy.data.objects.remove(o); bpy.data.curves.remove(c)
def blockwork(m, x0, x1, z0, z1, h=.36, l=.85, out=.0, col=STO, mt="stone", skip=(), seed=0, b=.014, y=0.):
    """dressed stone blocks with sunk joints, leaves out rectangles (x0, x1, z0, z1) in skip"""
    n = max(1, round((z1 - z0) / h)); h = (z1 - z0) / n; rg = RG(seed)
    for k in range(n):
        za, zb = z0 + k * h, z0 + (k + 1) * h; row = [(x0, x1)]
        for a, c, d, e in skip:
            if d < zb - .02 and e > za + .02: row = [q for s, t in row for q in ((s, min(t, a)), (max(s, c), t)) if q[1] - q[0] > .02]
        for s, t in row:
            q = max(1, round((t - s) / l)); e = [s + (t - s) * i / q for i in range(q + 1)]; o = .5 * (t - s) / q if k % 2 and q > 1 else 0; e = [s] + [v + o for v in e[:-1] if o] + [t] if o else e
            for i in range(len(e) - 1): m.box(e[i] + .002, e[i + 1] - .002, y - out - .03, y + .04, za + .002, zb - .002, mt, np.array(col) * rg.uniform(.86, 1.08) * (1 - .20 * math.exp(-max(za - z0, 0) / .5) * (z0 < .5)), b=b, uo=(rg.random(), rg.random()))
def tallwin(m, b, bm, pl, x, z, w, h, rise, kind="case", pc="black", room=None, rg=None): put_window(b, bm, pl, x, z, w, h, rise, kind, pc, rg or RG(int(x * 10)), room)
def hip(m, W, D, z, h, mt="slate", over=.5, col=(1, 1, 1), ridge=None):
    """hipped roof with eaves and gutter. ridge = length of the ridge"""
    a = over; r = (W - D) / 2 if ridge is None else (W - ridge) / 2; r = max(r, 0) if ridge is None else r; y = D / 2; x0, x1 = (y, W - y) if ridge is None else (r, W - r); A = [(-a, -a, z), (W + a, -a, z), (W + a, D + a, z), (-a, D + a, z)]; R0, R1 = (x0, y, z + h), (x1, y, z + h); sl = math.hypot(y + a, h)
    f = lambda P: np.array(col) * (1.05 - .4 * fb(P, .5, 3))[:, None]
    m.quad(A[0], A[1], R1, R0, mt, col=f, n=(24, 10), uv=None); m.quad(A[2], A[3], R0, R1, mt, col=f, n=(24, 10)); m.add([A[1], A[2], R1], [(0, 1, 2)], mt, col=col); m.add([A[3], A[0], R0], [(0, 1, 2)], mt, col=col); m.tube([R0, R1], .07, "metal", (.25, .27, .27), n=8); [m.tube([p, q], .05, "metal", (.25, .27, .27), n=8) for p, q in ((A[0], R0), (A[3], R0), (A[1], R1), (A[2], R1))]
    m.box(-a, W + a, -a, D + a, z - .06, z - .01, "wood", (.7, .66, .56), b=0); m.sweep([(0, -.14), (.10, -.14), (.14, -.05), (.14, 0), (.12, 0), (.11, -.05), (.02, -.05)], [(-a, -a, z + .03), (W + a, -a, z + .03), (W + a, D + a, z + .03), (-a, D + a, z + .03)], "galv", (.45, .46, .46), closed=True)
def steps(m, x0, x1, y, z1, n, rise=.15, tread=.32, mt="granite", col=(.85, .83, .8), cheeks=True):
    """stairs going down towards the street from z1 at y"""
    for i in range(n): m.box(x0, x1, y - (i + 1) * tread - .02, y - i * tread + .02 if i else y, z1 - (i + 1) * rise - .5, z1 - (i + 1) * rise + (0), mt, np.array(col) * RG(i).uniform(.92, 1.05), b=.012)
    if cheeks:
        for x in (x0 - .42, x1): m.box(x, x + .42, y - n * tread - .1, y + .02, z1 - n * rise - .6, z1 - .0, "stone", STO, b=.02); m.box(x - .04, x + .46, y - n * tread - .14, y + .02, z1, z1 + .10, "stone", np.array(STO) * 1.05, b=.015)
def globe(m, x, y, z, h=2.2, col=(.03, .05, .04)):
    """lamp standard with a glass globe on a pedestal"""
    m.lathe([(.16, z), (.16, z + .06), (.11, z + .10), (.09, z + .3), (.055, z + .4), (.045, z + h - .3), (.07, z + h - .26), (.04, z + h - .2), (.09, z + h - .05), (.11, z + h)], "iron", col, n=16, at=(x, y, 0), flute=0); m.lathe([(.10, z + h), (.17, z + h + .06), (.20, z + h + .17), (.17, z + h + .28), (.08, z + h + .35), (.03, z + h + .37)], "emitwarm" if False else "satin", (.88, .86, .78), n=20, at=(x, y, 0)); m.lathe([(.05, z + h + .36), (.02, z + h + .42), (.001, z + h + .47)], "iron", col, n=10, at=(x, y, 0))
def balus(m, x0, x1, z, h=.8, y=0., d=.22, mt="stone", col=STO):
    m.box(x0, x1, y - d / 2, y + d / 2, z, z + .12, mt, col, b=.012); m.box(x0, x1, y - d / 2 - .03, y + d / 2 + .03, z + h - .12, z + h, mt, col, b=.015); n = max(1, int((x1 - x0) / .24))
    for i in range(n): x = x0 + (x1 - x0) * (i + .5) / n; m.lathe([(.06, z + .12), (.045, z + .17), (.07, z + .32), (.035, z + .5), (.05, z + h - .16), (.05, z + h - .12)], mt, col, n=10, at=(x, y, 0), cap=False)
def shaft(m, x, y, z0, z1, r, flute=20, mt="stone", col=STO, order="ionic"):
    """stone column with base and capital"""
    m.box(x - r * 1.35, x + r * 1.35, y - r * 1.35, y + r * 1.35, z0, z0 + .16, mt, col, b=.012); m.lathe([(r * 1.30, z0 + .16), (r * 1.33, z0 + .22), (r * 1.18, z0 + .28), (r * 1.13, z0 + .32), (r * 1.2, z0 + .37), (r * 1.02, z0 + .42)], mt, col, n=32, at=(x, y, 0), cap=False)
    zz = np.linspace(z0 + .42, z1 - .42, 7); t = (zz - zz[0]) / (zz[-1] - zz[0]); m.lathe([(r * (1 - .15 * q ** 1.6), z) for q, z in zip(t, zz)], mt, np.array([np.array(col) * (.86 + .14 * min(1, q * 4)) for q in t]), at=(x, y, 0), cap=False, flute=flute); rt = r * .85; m.lathe([(rt, z1 - .42), (rt * 1.1, z1 - .40), (rt * 1.1, z1 - .37), (rt, z1 - .35), (rt * 1.3, z1 - .24)], mt, col, n=32, at=(x, y, 0), cap=False)
    if order == "ionic":
        for s in (-1, 1):
            for sy in (-1, 1): m.push(Tm(x + s * rt * 1.15, y + sy * rt * .95, z1 - .22, rx=90)); m.lathe([(.001, -.02), (rt * .16, -.02), (rt * .18, 0), (rt * .30, .0), (rt * .32, -.025), (rt * .46, -.025), (rt * .48, .02), (rt * .40, .06)] if sy < 0 else [(rt * .40, -.06), (rt * .48, -.02), (rt * .46, .025), (rt * .32, .025), (rt * .30, 0), (rt * .18, 0), (rt * .16, .02), (.001, .02)], mt, col, n=18, cap=False); m.pop()
            m.push(Tm(x + s * rt * 1.15, y, z1 - .22, rx=90)); m.lathe([(rt * .40, -rt * .95), (rt * .30, 0), (rt * .40, rt * .95)], mt, col, n=18, cap=False); m.pop()
        m.box(x - rt * 1.25, x + rt * 1.25, y - rt, y + rt, z1 - .26, z1 - .08, mt, col, b=.01)
    m.box(x - rt * 1.45, x + rt * 1.45, y - rt * 1.25, y + rt * 1.25, z1 - .08, z1, mt, col, b=.012)
ENT = [(0, 0), (.03, 0), (.03, .14), (.05, .14), (.05, .28), (.08, .30), (.08, .33), (.02, .34), (.02, .74), (.06, .77), (.06, .86), (.16, .88), (.20, .96), (.34, .99), (.36, 1.06), (.42, 1.10), (.42, 1.14), (0, 1.17)]
def entab(m, path, col=STO, mt="stone", k=1., closed=False, dent=True):
    m.sweep([(a * k, b * k) for a, b in ENT], path, mt, grime_s(col), closed=closed, step=.6)
    if dent:
        for a, c in zip(path, path[1:]): a, c = np.array(a, float), np.array(c, float); d = c - a; l = np.linalg.norm(d); d /= l; no = np.array([d[1], -d[0], 0]); n = int(l / (.19 * k)); T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 3] = d, -no, a; m.push(T); [m.box(l * (i + .25) / n, l * (i + .75) / n, -.15 * k, 0, .77 * k, .87 * k, mt, col, b=.004) for i in range(n)]; m.pop()
def grime_s(col, seed=2): return lambda P: np.clip(np.array(col) * (1.04 - .32 * (fb(P, 1.1, seed) - .3) - .10 * vn(P * [3, 3, .4], 2, seed))[:, None], 0, 1)
def clock(m, x, y, z, r, hh=4, mm=40, frame=(.05, .05, .045)):
    """dial with real hands and roman numerals, facing the street"""
    m.push(Tm(x, y, z, rx=90)); m.lathe([(r * 1.12, -.05), (r * 1.14, .03), (r * 1.06, .06), (r * 1.0, .02)], "metal", frame, n=48, cap=False); m.lathe([(r * 1.02, .015), (r * .001, .0151)], "satin", (.86, .83, .72), n=48, cap=False); m.pop()
    for i in range(60): a = i * math.pi / 30; q = .06 if i % 5 else .0; m.push(Tm(x, y, z, ry=math.degrees(a))); m.box(-.010 if i % 5 else -.018, .010 if i % 5 else .018, -.022, -.016, r * .90, r * .96, "satin", (.02, .02, .02), b=0); m.pop()
    for i, s in enumerate(("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")): m.push(Tm(x, y, z, ry=i * 30)); text(m, s, r * .27, 0, -.02, r * .66, "satin", (.02, .02, .02), "OldStandard-Bold.ttf", .006); m.pop()
    for a, l, w in ((hh * 30 + mm * .5, r * .52, .055), (mm * 6, r * .84, .038)): m.push(Tm(x, y, z, ry=a)); k = r / .9; m.prism([(-w * .5 * k, -.18 * k), (w * .5 * k, -.18 * k), (w * k, l * .55), (0, l), (-w * k, l * .55)], -.055 if l > .6 * r else -.045, -.040 if l > .6 * r else -.03, "satin", (.015, .015, .015)); m.pop()
    m.push(Tm(x, y - .03, z, rx=90)); m.lathe([(.05, 0), (.045, .035), (.001, .045)], "brass", (.6, .45, .2), n=14); m.pop()
def louvre(m, x0, x1, z0, z1, rise, y=.10, mt="wood", col=(.7, .66, .56)):
    m.quad((x0, y + .14, z0), (x1, y + .14, z0), (x1, y + .14, z1 + rise), (x0, y + .14, z1 + rise), "matte", (.02, .02, .02)); n = int((z1 + rise - z0) / .11)
    for i in range(n):
        z = z0 + i * .11; hw = (x1 - x0) / 2; c = (x0 + x1) / 2
        if z + .1 > z1 and rise > 0: hw = hw * math.sqrt(max(0, 1 - ((z + .1 - z1) / rise) ** 2))
        if hw > .05: m.quad((c - hw, y - .02, z), (c + hw, y - .02, z), (c + hw, y + .09, z + .12), (c - hw, y + .09, z + .12), mt, col); m.quad((c - hw, y + .09, z + .135), (c + hw, y + .09, z + .135), (c + hw, y - .02, z + .015), (c - hw, y - .02, z + .015), mt, np.array(col) * .9)
def civicwalls(m, b, bm, H, wins, br, tn, base=1.35, water=True, seed=0, skip_side=()):
    """four walls with the same kind of windows. wins = {side: [(x, z, w, h, rise, kind, pc, room)]}, returns nothing"""
    W, D = b.W, b.D; P = PL(W, D); rg = R(b, 5)
    for s, L_ in (("F", W), ("R", D), ("B", W), ("L", D)):
        m.push(P[s]); q = wins.get(s, []); ops = [dict(x0=x - w / 2, x1=x + w / 2, z0=z, z1=z + h, rise=r, rev=.16) for x, z, w, h, r, *_ in q]; wall(m, 0, L_, -base - .5, H, br, ops, g=.2, col=grime(b, tn, [(o["x0"], o["x1"], o["z0"]) for o in ops], H, base=-base, seed=seed + ord(s)))
        for (x, z, w, h, r, kind, pc, rm), o in zip(q, ops):
            if kind == "door": continue
            put_window(b, bm, P[s], x, z, w, h, r, kind, pc, rg, rm); sill(m, x, z, w, br=True)
            if r > 0: bricks_arch(m, o, br, 2, col=np.array(tn) * .93, seed=int(x * 9 + z), key=("stone", STO)); [m.box(x + t * (w / 2 + .11) - .13, x + t * (w / 2 + .11) + .13, -.035, .05, z + h - .16, z + h, "stone", STO, b=.01) for t in (-1, 1)]
            else: m.prism([(x - w / 2 - .20, z + h), (x + w / 2 + .20, z + h), (x + w / 2 + .28, z + h + .30), (x - w / 2 - .28, z + h + .30)], -.04, .06, "stone", STO); m.prism([(x - .10, z + h - .02), (x + .10, z + h - .02), (x + .15, z + h + .38), (x - .15, z + h + .38)], -.075, .02, "stone", STO)
        if water: blockwork(m, 0, L_, -base - .4, -.16, h=.38, skip=[(x - w / 2, x + w / 2, z, z + h) for x, z, w, h, r, k, *_ in q if k == "door"], seed=seed); m.sweep([(.03, 0), (.10, .02), (.10, .08), (.0, .16)], [(0, 0, -.16), (L_, 0, -.16)], "stone", STO, cap=False)
        m.pop()
def flag(m, x, y, z, h=6., cols=((.05, .16, .10), (.75, .70, .55))):
    m.tube([(x, y, z), (x, y, z + h)], [.045, .025], "metal", (.8, .8, .78), n=10); m.lathe([(.001, z + h), (.06, z + h + .05), (.001, z + h + .12)], "brass", (.7, .5, .2), n=12, at=(x, y, 0)); L, Hh = 1.5, .95; u, v = np.meshgrid(np.linspace(0, 1, 19), np.linspace(0, 1, 9)); u, v = u.ravel(), v.ravel(); V = np.c_[x + .03 + u * L * .82, y + .16 * u * np.sin(u * 7 + 1.2 * v), z + h - .1 - Hh * (1 - v) - .42 * u ** 1.4 + .04 * np.sin(u * 9)]; c = np.where(((v - .5) ** 2 < .028)[:, None], cols[1], cols[0]); m.add(V, gridf(19, 9), "cloth", col=c, sm=True)
# =================================================================== town hall
def tower(m, b, W, H, br, tn, brick=True):
    """clock tower of the town hall. brick=False: only what stands on the brick shaft (hero/stone.py lays that one brick by brick)"""
    c = W / 2
    ty = 4.4; s = 2.45; m.push(Tm(c, ty, 0)); z0, z1, z2, z3 = H + .9, 15.6, 18.6, 19.4; CW = (.74, .70, .60)
    for a in range(4):
        m.push(Tm(rz=90 * a))
        if brick: wall(m, -s, s, z0, z1, br, [dict(x0=-.6, x1=.6, z0=12.6, z1=14.1, rise=.59, rev=.18)], y=-s, g=.25, col=grime(b, tn, [(-.6, .6, 12.6)], z1, base=z0, seed=a)); louvre(m, -.6, .6, 12.6, 14.1, .59, y=-s + .08); bricks_arch(m, dict(x0=-.6, x1=.6, z0=12.6, z1=14.1, rise=.599), br, 2, y=-s, key=("stone", STO)); m.push(Tm(0, -s, 0)); quoin(m, -s, z0, z1 - .2, 1); quoin(m, s, z0, z1 - .2, -1); belt(m, -s, s, 12.35, .16, .05); m.pop()
        q = 2.2; m.box(-q, q, -q, -q + .3, z1 + .4, z2, "wood", CW, b=.01); m.push(Tm(0, -q, 0)); clock(m, 0, -.03, z1 + 1.72, .92); [panel(m, u - .28, u + .28, z1 + .62, z2 - .35, -.03, "wood", np.array(CW), r=.05) for u in (-1.72, 1.72)]; [pilaster(m, u - .14, u + .14, z1 + .55, z2, "wood", np.array(CW), d=.06) for u in (-2.06, 2.06)]; m.pop()
        q = 1.55; wall(m, -q, q, z3, z3 + 2.6, "wood", [dict(x0=-.55, x1=.55, z0=z3 + .45, z1=z3 + 1.45, rise=.54, rev=.16)], y=-q, g=.4, col=tarnish(CW, a)); louvre(m, -.55, .55, z3 + .45, z3 + 1.45, .54, y=-q + .07); m.push(Tm(0, -q, 0)); [pilaster(m, u - .12, u + .12, z3 + .4, z3 + 2.6, "wood", np.array(CW), d=.06) for u in (-1.38, 1.38)]; m.pop(); m.pop()
    sq = lambda r, z: [(-r, -r, z), (r, -r, z), (r, r, z), (-r, r, z)]; entab(m, sq(s, z1 - .3), k=.6, closed=True, dent=False); m.box(-s, s, -s, s, z1 + .35, z1 + .42, "metal", (.3, .32, .32), b=0); entab(m, sq(2.2, z2 - .1), col=CW, mt="wood", k=.7, closed=True, dent=False); m.box(-2.3, 2.3, -2.3, 2.3, z2 + .68, z2 + .8, "metal", (.3, .32, .32), b=.01); entab(m, sq(1.55, z3 + 2.5), col=CW, mt="wood", k=.6, closed=True, dent=False); zt = z3 + 3.2; CU = (.24, .42, .36)
    [m.lathe([(.12, z2 + .8), (.12, z2 + 1.3), (.16, z2 + 1.32), (.10, z2 + 1.4), (.13, z2 + 1.55), (.001, z2 + 1.7)], "wood", CW, n=12, at=(x, y, 0)) for x in (-2., 2.) for y in (-2., 2.)]
    m.lathe([(1.85, zt - .02), (1.82, zt + .15), (1.72, zt + .6), (1.45, zt + 1.1), (1.02, zt + 1.55), (.55, zt + 1.85), (.40, zt + 1.95), (.36, zt + 2.3), (.42, zt + 2.34), (.10, zt + 2.7), (.06, zt + 2.9)], "metal", CU, n=32, sm=True); [m.tube([(r * math.cos(t), r * math.sin(t), z) for r, z in ((1.86, zt), (1.75, zt + .6), (1.48, zt + 1.1), (1.04, zt + 1.57), (.56, zt + 1.87))], .025, "metal", CU, n=5) for t in np.arange(16) * math.pi / 8]; m.tube([(0, 0, zt + 2.8), (0, 0, zt + 4.6)], .025, "brass", (.7, .5, .2), n=8); m.lathe([(.001, zt + 3.0), (.13, zt + 3.12), (.001, zt + 3.25)], "brass", (.75, .55, .25), n=16); m.box(-.6, .5, -.008, .008, zt + 4.1, zt + 4.14, "brass", (.7, .5, .2), b=0); m.prism([(.35, zt + 3.98), (.75, zt + 4.12), (.35, zt + 4.26)], -.008, .008, "brass", (.7, .5, .2), back=True); m.prism([(-.85, zt + 4.02), (-.5, zt + 4.10), (-.5, zt + 4.14), (-.85, zt + 4.24)], -.008, .008, "brass", (.7, .5, .2), back=True); m.pop()
def townhall(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 9.6; br, tn = "red", (1, .98, .95); c = W / 2; top = 5.0
    side = [1.95, 4.15, 6.35]; fr = [(x, .85, 1.12, 2.66, 0., "k66", "white", None) for q in side for x in (q, W - q)] + [(x, 5.85, 1.12, 2.10, .555, "k22", "white", None) for q in side for x in (q, W - q)] + [(x, 5.85, 1.25, 2.24, .62, "k22", "white", None) for x in (c - 2.35, c, c + 2.35)] + [(c - 2.35, .85, 1.12, 2.66, 0., "k66", "white", None), (c + 2.35, .85, 1.12, 2.66, 0., "k66", "white", None), (c, 0, 1.9, 3.1, .0, "door", None, None)]
    sd = [(x, z, 1.12, h, r, k, "white", None) for x in (2.2, 5.4, 8.6, 11.8) for z, h, r, k in ((.85, 2.66, 0., "k66"), (5.85, 2.10, .555, "k22"))]; bk = [(x, z, 1.12, h, r, k, "white", None) for x in (2.2, 5.5, 8.8, 14.2, 17.5, 20.8) for z, h, r, k in ((.85, 2.66, 0., "k66"), (5.85, 2.10, .555, "k22"))]
    civicwalls(m, b, bm, H, dict(F=fr, L=sd, R=sd, B=bk), br, tn, seed=5); P = PL(W, D)
    for s, L_ in (("F", W), ("R", D), ("B", W), ("L", D)):
        m.push(P[s]); belt(m, 0, W if s in "FB" else D, 5.0, .24, .06); belt(m, 0, L_, 5.70, .14, .05, skip=()); [quoin(m, x, -.0, H - .1, t) for x, t in ((0, 1), (L_, -1))]; m.pop()
    entab(m, [(0, 0, H - .25), (W, 0, H - .25), (W, D, H - .25), (0, D, H - .25)], closed=True); entab_d(m, W, D, H - .25)
    m.push(Tm(-.0, 0, 0)); hip(m, W, D, H + .95, 4.2, over=.42); m.pop()
    # portico
    py = -3.1; cols = [c - 3.7, c - 1.35, c + 1.35, c + 3.7]; m.box(c - 4.6, c + 4.6, py - .7, .0, -1.9, -.0, "stone", STO, b=.02); m.poly([(c - 4.55, py - .65, .004), (c + 4.55, py - .65, .004), (c + 4.55, .0, .004), (c - 4.55, 0, .004)], "terrazzo", (.95, .92, .86)); [shaft(m, x, py - .15, 0, 4.75, .31) for x in cols]; [pilaster(m, x - .26, x + .26, 0, 4.75, "stone", np.array(STO), d=.10) for x in (cols[0], cols[-1])]
    x0, x1 = c - 4.25, c + 4.25; m.box(x0 + .1, x1 - .1, py - .46, .0, 4.75, 5.65, "stone", np.array(STO) * .97, b=0); entab(m, [(x0 + .1, 0, 4.75), (x0 + .1, py - .46, 4.75), (x1 - .1, py - .46, 4.75), (x1 - .1, 0, 4.75)], k=.92); m.box(x0, x1, py - .5, 0, 5.8, 5.84, "concrete", (.6, .58, .52), b=0); balus(m, x0 + .5, x1 - .5, 5.84, .78, y=py - .35); [m.box(x - .25, x + .25, py - .60, py - .10, 5.84, 6.78, "stone", STO, b=.015) for x in (x0 + .25, x1 - .25, c - 1.35, c + 1.35)]
    for x in (x0 + .25, x1 - .25): m.push(np.array([[0, -1, 0, x], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])); balus(m, py - .1, -.1, 5.84, .78); m.pop(); m.lathe([(.12, 6.78), (.10, 6.84), (.24, 7.0), (.25, 7.1), (.12, 7.25), (.05, 7.35), (.001, 7.42)], "stone", STO, n=20, at=(x, py - .35, 0))
    text(m, "TOWN HALL", .34, c, py - .487, 5.10, "matte", (.10, .085, .06), depth=.03); m.quad((x1 - .2, py - .4, 4.74), (x0 + .2, py - .4, 4.74), (x0 + .2, 0, 4.74), (x1 - .2, 0, 4.74), "wood", (.72, .69, .6)); lampion(m, c, py / 2, 4.74, bm)
    steps(m, c - 4.1, c + 4.1, py - .7, 0., 9, .15, .34); [globe(m, x, py - .7 - 2.7, .10) for x in (c - 4.31, c + 4.31)]; [m.tube([(x, py - .75, .85), (x, py - .7 - 9 * .34, .85 - 1.35)] , .022, "brass", (.55, .42, .2), n=8) or [m.tube([(x, py - .75 - t * 3.0, -1.35 * t - .02), (x, py - .75 - t * 3.0, .85 - 1.33 * t)], .018, "brass", (.5, .38, .18), n=6) for t in (.02, .5, .98)] for x in (c,)]
    for s in (0, 1): dm = M(); door(dm, None, .90, 2.35, (.05, .10, .07), "panel"); m.merge(dm, Tm(c - .92 if not s else c + .92, .22, .01, s=(1 if not s else -1, 1, 1)))
    [m.box(a, e, .0, .24, z0, z1, "wood", (.72, .69, .6), b=.006) for a, e, z0, z1 in ((c - .95, c - .90, 0, 3.1), (c + .90, c + .95, 0, 3.1), (c - .95, c + .95, 2.38, 2.48), (c - .95, c + .95, 3.05, 3.1))]; m.quad((c - .9, .12, 2.46), (c + .9, .12, 2.46), (c + .9, .12, 3.07), (c - .9, .12, 3.07), "glass"); m.box(c - 1.4, c + 1.4, -.10, .05, 3.1, 3.4, "stone", STO, b=.015); m.sweep(scale(CROWN, 1.3, 1.), [(c - 1.5, 0, 3.4), (c - 1.5, -.1, 3.4), (c + 1.5, -.1, 3.4), (c + 1.5, 0, 3.4)], "stone", STO); [m.box(x - .15, x + .15, -.08, .05, 0, 3.1, "stone", STO, b=.012) for x in (c - 1.12, c + 1.12)]; dimhall(m, c - 3.2, c + 3.2, .3, 6, 4.2)
    m.box(c + 1.4, c + 2.0, -.07, -.03, 0, 0, "brass") if False else None
    # tower
    tower(m, b, W, H, br, tn)
    for x in (4.4, W - 4.4): m.box(x - .4, x + .4, 9.6, 10.6, H + 2, H + 4.9, "red", (.85, .82, .8), b=0); m.box(x - .47, x + .47, 9.53, 10.67, H + 4.9, H + 5.1, "stone", STO, b=.02)
    flag(m, c - 8.6, -3.2, -1.4, 7.5); [downpipe(m, x, -1.2, H - .2, col=(.3, .32, .31)) for x in (.75, W - .75)]
    finish(m, b.id, bm)
def quoin(m, x, z0, z1, s, h=.35):
    k, z = 0, z0
    while z < z1 - .1: l = .52 if k % 2 else .32; m.box(min(x, x + s * l), max(x, x + s * l), -.035, .02, z + .003, min(z + h, z1) - .003, "stone", np.array(STO) * RG(k).uniform(.88, 1.06), b=.012); z += h; k += 1
def entab_d(m, W, D, z):
    for a, c in (((0, 0, z), (W, 0, z)), ((W, 0, z), (W, D, z)), ((W, D, z), (0, D, z)), ((0, D, z), (0, 0, z))):
        a, c = np.array(a, float), np.array(c, float); d = c - a; l = np.linalg.norm(d); d /= l; T = np.eye(4); T[:3, 0], T[:3, 1], T[:3, 3] = d, [-d[1], d[0], 0], a; m.push(T); n = int(l / .55); [m.box(l * (i + .32) / n, l * (i + .68) / n, -.36, 0, .87, .985, "stone", STO, b=.006) for i in range(n)]; m.pop()
def lampion(m, x, y, z, bm, L=.8, lum=900):
    m.tube([(x, y, z), (x, y, z - L)], .012, "iron", (.05, .05, .05), n=6); m.lathe([(.10, z - L - .5), (.17, z - L - .45), (.19, z - L - .1), (.05, z - L)], "emitwarm", n=6, at=(x, y, 0), sm=False); m.lathe([(.12, z - L - .54), (.18, z - L - .5), (.18, z - L - .47)], "iron", (.05, .05, .05), n=6, at=(x, y, 0), sm=False); m.lathe([(.22, z - L - .1), (.07, z - L + .04)], "iron", (.05, .05, .05), n=6, at=(x, y, 0), sm=False); lamp(m, x, y, z - L - .65, lum, 2800, 6, mw=bm)
def dimhall(m, x0, x1, y0, y1, h, col=(.55, .52, .44), floor="checker", lit=True):
    f = lambda P: np.array(col) * (1 - .3 * fb(P, .9, 4))[:, None]; m.quad((x0, y0, .0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), floor, (.85, .85, .85)); m.quad((x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h), "plaster", (.75, .73, .66)); m.quad((x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h), "plaster", col=f, n=(5, 4)); m.quad((x0, y0, 0), (x0, y1, 0), (x0, y1, h), (x0, y0, h), "plaster", col=f, n=(5, 4)); m.quad((x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h), "plaster", col=f, n=(5, 4)); m.quad((x1, y0, 0), (x0, y0, 0), (x0, y0, h), (x1, y0, h), "plaster", col) if False else None
F["townhall"] = townhall
# =================================================================== library and post office
def library(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 5.2; br = "buff"; tn = (1, 1, 1); c = W / 2; k = "case"
    fr = [(x, 1.0, 1.35, 2.45, .67, k, "green", r) for x, r in ((2.1, 5), (4.3, 9), (W - 4.3, 7), (W - 2.1, 8))] + [(c, 0, 1.7, 2.7, .84, "door", None, None)]; sd = [(x, 1.0, 1.35, 2.45, .67, k, "green", None) for x in (2.2, 5.5, 8.8)]
    civicwalls(m, b, bm, H, dict(F=fr, L=sd, R=sd, B=[(x, 1.0, 1.35, 2.45, .67, k, "green", None) for x in (2.2, 7.5, 12.8)]), br, tn, base=.95, seed=9); P = PL(W, D)
    for s, L_ in (("F", W), ("R", D), ("B", W), ("L", D)): m.push(P[s]); quoin(m, 0, 0, H - .1, 1); quoin(m, L_, 0, H - .1, -1); belt(m, 0, L_, .84, .14, .05, skip=[(c - 1.35, c + 1.35)] if s == "F" else ()); m.pop()
    entab(m, [(0, 0, H - .3), (W, 0, H - .3), (W, D, H - .3), (0, D, H - .3)], k=.8, closed=True); hip(m, W, D, H + .64, 2.9, over=.36)
    for s in (-1, 1): shaft(m, c + s * 1.55, -.95, 0, 3.9, .24, flute=16)
    m.box(c - 2.1, c + 2.1, -1.5, 0, -1.4, 0, "stone", STO, b=.02); m.box(c - 1.95, c + 1.95, -1.25, 0, 3.9, 4.75, "stone", STO, b=0); entab(m, [(c - 1.95, 0, 3.9), (c - 1.95, -1.25, 3.9), (c + 1.95, -1.25, 3.9), (c + 1.95, 0, 3.9)], k=.72); m.prism([(c - 2.25, 4.74), (c + 2.25, 4.74), (c, 5.95)], -1.35, 0, "stone", STO); m.prism([(c - 1.75, 4.86), (c + 1.75, 4.86), (c, 5.72)], -1.30, -1.28, "stone", np.array(STO) * .7); [m.sweep(scale(CROWN, 1.2, .9), [(c, -1.35, 5.95), (c + s * 2.3, -1.35, 4.72)] if s > 0 else [(c - 2.3, -1.35, 4.72), (c, -1.35, 5.95)], "stone", STO, up=(0, 0, 1), cap=False) for s in (-1, 1)]; [m.quad((c, -1.48, 6.06), (c, .3, 6.06), (c + s * 2.42, .3, 4.76), (c + s * 2.42, -1.48, 4.76), "metal", (.24, .42, .36)) for s in (-1, 1)]
    text(m, "FREE LIBRARY", .24, c, -1.272, 4.17, "matte", (.10, .085, .06)); steps(m, c - 1.7, c + 1.7, -1.5, 0., 6, .155, .33); [globe(m, x, -1.5 - 1.9, .10, 1.7) for x in (c - 1.91, c + 1.91)]
    for s in (0, 1): dm = M(); door(dm, None, .80, 2.55, "oxblood", "half"); m.merge(dm, Tm(c - .82 if not s else c + .82, .22, .01, s=(1 if not s else -1, 1, 1)))
    m.box(c - .85, c + .85, .06, .2, 2.56, 2.70, "wood", PC["oxblood"], b=.006); m.quad((c - .8, .14, 2.7), (c + .8, .14, 2.7), (c + .55, .14, 3.4), (c - .55, .14, 3.4), "glass"); bricks_arch(m, dict(x0=c - .85, x1=c + .85, z0=0, z1=2.7, rise=.849), br, 2, key=("stone", STO)); dimhall(m, c - 1.4, c + 1.4, .3, 5, 3.6)
    [m.box(x - .28, x + .28, 7.2, 8., H + 1.4, H + 3.9, "buff", (.8, .78, .75), b=0) for x in (3.4,)]; m.box(c - 1.32, c - .95, -.06, 0, 1.35, 1.75, "brass", (.6, .45, .22), b=.004); bookdrop(m, W - .9, -.55, -.93); finish(m, b.id, bm)
def bookdrop(m, x, y, z): m.box(x - .32, x + .32, y - .3, y + .3, z, z + 1.05, "metal", (.10, .16, .28), b=.03); m.box(x - .24, x + .24, y - .315, y - .29, z + .78, z + .92, "metal", (.45, .47, .5), b=.006); text(m, "BOOK RETURN", .085, x, y - .302, z + .60, "matte", (.8, .78, .7), "Oswald[wght].ttf", .003)
F["library"] = library
def post(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 5.4; br = "red"; tn = (1.02, .98, .95); c = W / 2
    fr = [(x, .95, 1.5, 2.94, 0., "case", "black", None) for x in (2.0, 4.55, W - 4.55, W - 2.0)] + [(c, 0, 1.9, 3.3, 0, "door", None, None)]; sd = [(x, .95, 1.5, 2.94, 0., "case", "black", None) for x in (2.4, 5.5, 8.6)]
    civicwalls(m, b, bm, H, dict(F=fr, L=sd, R=sd, B=[(3.2, .95, 1.5, 1.9, 0., "case", "black", None), (12, .95, 1.5, 1.9, 0., "case", "black", None)]), br, tn, base=.5, seed=13); P = PL(W, D)
    for s, L_ in (("F", W), ("R", D), ("B", W), ("L", D)): m.push(P[s]); belt(m, 0, L_, H - .75, .42, .05); belt(m, 0, L_, H - .28, .10, .09); n = int(L_ / .9); [m.box(L_ * (i + .3) / n, L_ * (i + .7) / n, -.075, .02, H - .70, H - .38, "stone", np.array(STO) * .9, b=.01) for i in range(n)] if s != "F" else None; coping(m, 0, L_, 0, .3, H, mt="stone", col=STO, seed=2); m.pop()
    m.quad((0, 0, H - .5), (W, 0, H - .5), (W, D, H - .5), (0, D, H - .5), "gravel", (.9, .9, .9)); [m.box(*q, H - .55, H, "common", b=0) for q in ((0, W, .2, .3), (0, W, D - .3, D - .2), (.2, .3, 0, D), (W - .3, W - .2, 0, D))]
    m.box(c - 1.7, c - .95, -.12, .1, -.6, 4.3, "stone", STO, b=.015); m.box(c + .95, c + 1.7, -.12, .1, -.6, 4.3, "stone", STO, b=.015); m.box(c - 1.8, c + 1.8, -.18, .1, 3.3, 4.75, "stone", STO, b=.015); m.box(c - 1.95, c + 1.95, -.24, .12, 4.75, 4.92, "stone", STO, b=.015); text(m, "POST OFFICE", .30, c, -.195, 3.55, "brass", (.55, .42, .2), "Oswald[wght].ttf", .03); eagle(m, c, -.2, 4.1)
    for s in (0, 1): dm = M(); door(dm, None, .90, 2.4, (.10, .11, .10), "glass"); m.merge(dm, Tm(c - .92 if not s else c + .92, .16, .01, s=(1 if not s else -1, 1, 1)))
    m.box(c - .95, c + .95, .0, .2, 2.41, 2.52, "metal", (.1, .11, .1), b=.006); m.quad((c - .9, .1, 2.5), (c + .9, .1, 2.5), (c + .9, .1, 3.3), (c - .9, .1, 3.3), "glass"); [m.box(x - .015, x + .015, .08, .12, 2.5, 3.3, "metal", (.1, .11, .1), b=0) for x in (c - .45, c, c + .45)]; dimhall(m, c - 3.6, c + 3.6, .3, 5, 4.0, floor="terrazzo"); steps(m, c - 1.6, c + 1.6, -.6, 0., 3, .16, .34); m.box(c - 1.9, c + 1.9, -.6, 0, -.9, 0, "granite", (.8, .8, .78), b=.012); [lampwall(m, x, -.14, 2.9, bm) for x in (c - 1.32, c + 1.32)]
    flag(m, W - .9, -2.6, -.6, 6.5, cols=((.10, .12, .32), (.75, .72, .6))); [postbox(m, 1.2 + i * .75, -.9, -.55) for i in range(1)]; finish(m, b.id, bm)
def eagle(m, x, y, z): m.push(Tm(x, y, z)); m.prism([(-.62, .30), (-.5, .05), (-.2, -.02), (0, -.10), (.2, -.02), (.5, .05), (.62, .30), (.42, .22), (.2, .24), (.08, .30), (0, .40), (-.08, .30), (-.2, .24), (-.42, .22)], -.05, .02, "stone", np.array(STO) * .95); m.pop()
def lampwall(m, x, y, z, bm): m.box(x - .08, x + .08, y - .03, y, z - .2, z + .1, "metal", (.06, .06, .055), b=.004); m.lathe([(.04, z - .22), (.09, z - .17), (.10, z + .16), (.05, z + .2)], "emitwarm", n=12, at=(x, y - .15, 0)); m.lathe([(.12, z + .17), (.10, z + .2), (.02, z + .28)], "metal", (.06, .06, .055), n=12, at=(x, y - .15, 0)); m.tube([(x, y, z + .22), (x, y - .15, z + .24)], .012, "metal", (.06, .06, .055), n=6); lamp(m, x, y - .15, z - .3, 350, 2800, 3.5, mw=bm)
PBX = (.028, .055, .13)
def postbox(m, x, y, z, col=PBX):
    """street letter box with a round top"""
    w, d, h = .52, .50, .92; t = np.linspace(0, math.pi, 13); sec = [(-d / 2, .14), (d / 2, .14)] + [(d / 2 * math.cos(a), h + d / 2 * math.sin(a) * .85) for a in t]; m.push(Tm(x, y, z)); slab(m, sec, -w / 2, w / 2, "metal", col); [m.box(sx * (w / 2 - .05) - .025, sx * (w / 2 - .05) + .025, sy * (d / 2 - .05) - .025, sy * (d / 2 - .05) + .025, 0, .16, "metal", np.array(col) * .8) for sx in (-1, 1) for sy in (-1, 1)]; m.box(-.21, .21, -d / 2 - .012, -d / 2 + .02, .98, 1.10, "metal", np.array(col) * 1.4, b=.006); m.tube([(-.12, -d / 2 - .01, 1.02), (-.12, -d / 2 - .05, 1.02), (.12, -d / 2 - .05, 1.02), (.12, -d / 2 - .01, 1.02)], .007, "galv", (.6, .6, .6), n=6); m.box(-.17, .17, -d / 2 - .004, -d / 2 + .01, .52, .78, "satin", (.80, .79, .74), b=.002); text(m, "LETTERS", .062, 0, -d / 2 - .006, .67, "matte", (.03, .05, .12), "Oswald[wght].ttf", .001); text(m, "Collected daily 9.00  4.30", .021, 0, -d / 2 - .006, .60, "matte", (.03, .05, .12), "Oswald[wght].ttf", .001); m.pop()
F["post"] = post
# =================================================================== bank
def bank(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 9.4; c = W / 2; tn = np.array((.86, .80, .68)); pw = 1.35
    ops = [dict(x0=pw, x1=W - pw, z0=.55, z1=7.7, rise=0, rev=1.0)]; wall(m, 0, W, -.6, H + 1.1, "stone", ops, g=.2, col=grime(b, tn, H=H + 1, seed=3), rev=1.0); m.push(PL(W, D)["R"]); so = [dict(x0=x - .8, x1=x + .8, z0=1.4, z1=5.6, rise=.79, rev=.22) for x in (3.0, 6.7, 10.4, 14.1)]; wall(m, 0, D, -.6, H + 1.1, "stone", so, g=.25, col=grime(b, tn, [(o["x0"], o["x1"], o["z0"]) for o in so], H + 1, seed=4))
    for o in so: x = (o["x0"] + o["x1"]) / 2; put_window(b, bm, PL(W, D)["R"], x, 1.4, 1.6, 4.2, .79, "case", "black", RG(int(x)), 3); sill(m, x, 1.4, 1.6, br=True); archstone(m, o)
    for x in (.45, 4.85, 8.55, 12.25, 15.95, 19.5): pilaster(m, x - .38, x + .38, .6, 7.7, "stone", tn, d=.13)
    blockwork(m, 0, D, -.6, .55, h=.38, out=.06, col=tn * .93, seed=1); belt(m, 0, D, .55, .12, .12, col=tn); m.pop(); blockwork(m, 0, W, -.6, .55, h=.38, out=.06, col=tn * .93, skip=[(c - 1.1, c + 1.1, -.6, .55)], seed=2); belt(m, 0, W, .55, .12, .12, col=tn, skip=[(c - 1.1, c + 1.1)])
    for x0, x1 in ((0, pw), (W - pw, W)): blockwork(m, x0 + .02, x1 - .02, .67, 7.4, h=.45, l=.7, out=.02, col=tn, seed=int(x0)); m.box(x0 - .03, x1 + .03, -.12, .02, 7.4, 7.7, "stone", tn, b=.02)
    [shaft(m, x, .42, .55, 7.7, .40, flute=24, col=tn) for x in (c - 1.75, c + 1.75)]; bk = 1.0; m.quad((pw, bk, .55), (W - pw, bk, .55), (W - pw, bk, 7.7), (pw, bk, 7.7), "stone", col=grime_s(tn * .95), n=(12, 12)) if False else None
    q = [dict(x0=c - 1.0, x1=c + 1.0, z0=.0, z1=3.3, rise=0, rev=.15), dict(x0=c - .85, x1=c + .85, z0=4.55, z1=7.0, rise=0, rev=.15)] + [dict(x0=x - .62, x1=x + .62, z0=z, z1=z + h, rise=0, rev=.15) for x in (pw + 1.05, W - pw - 1.05) for z, h in ((1.35, 2.6), (4.75, 2.1))]; wall(m, pw, W - pw, 0, 7.7, "stone", q, y=bk, g=.3, col=grime_s(tn * .95)); [put_window(b, bm, np.eye(4), (o["x0"] + o["x1"]) / 2, o["z0"], o["x1"] - o["x0"], o["z1"] - o["z0"], 0, "case", "black", RG(i), 3 if i else 0, y=bk) for i, o in enumerate(q[1:])]
    m.poly([(pw, 0, .555), (W - pw, 0, .555), (W - pw, bk, .555), (pw, bk, .555)], "granite", (.9, .9, .9)); m.quad((W - pw, 0, 7.7), (pw, 0, 7.7), (pw, bk, 7.7), (W - pw, bk, 7.7), "stone", tn); m.quad((c - 1.0, bk, 0), (c + 1.0, bk, 0), (c + 1.0, bk, .555), (c - 1.0, bk, .555), "granite", (.6, .6, .6))
    for s in (0, 1): dm = M(); door(dm, None, .97, 2.7, (.16, .10, .05), "panel"); m.merge(dm, Tm(c - .98 if not s else c + .98, bk + .1, .56, s=(1 if not s else -1, 1, 1)))
    m.box(c - 1.35, c + 1.35, bk - .14, bk + .02, 3.3, 3.65, "stone", tn, b=.02); m.sweep(scale(CROWN, 1.5, 1.1), [(c - 1.45, bk, 3.65), (c - 1.45, bk - .14, 3.65), (c + 1.45, bk - .14, 3.65), (c + 1.45, bk, 3.65)], "stone", tn); steps(m, c - 1.1, c + 1.1, .0, .55, 4, .15, .30, cheeks=False); path = [(0, 0, 7.7), (W, 0, 7.7), (W, D, 7.7)]; entab(m, path, col=tn, k=1.35); text(m, "HARROW VALLEY SAVINGS", .36, c, -.05, 8.27, "matte", (.12, .10, .07), depth=.03, width=W - 1.6); belt(m, 0, W, H + 1.1, .16, .06, col=tn)
    m.box(c - 1.6, c + 1.6, -.05, .3, H + 1.1, H + 1.75, "stone", tn, b=.02); text(m, "1915", .34, c, -.07, H + 1.26, "matte", (.12, .10, .07)); b.top = H; b.k["own"] = "R"; rear(m, b, bm, H + 1.1); lampion(m, c, .55, 7.68, bm, L=2.6)
    for s in (-1, 1): m.box(c + s * 1.45 - .14, c + s * 1.45 + .14, bk - .04, bk, 1.5, 1.95, "brass", (.6, .45, .22), b=.004)
    finish(m, b.id, bm)
def archstone(m, o, n=13, mt="stone", col=STO, d=.05, h=.34):
    a = (o["x1"] - o["x0"]) / 2; c = (o["x0"] + o["x1"]) / 2; r = o["rise"]; R_ = (a * a + r * r) / (2 * r); zc = o["z1"] + r - R_; ph = math.asin(min(1, a / R_))
    for i in range(n): t0, t1 = -ph + 2 * ph * i / n + .004, -ph + 2 * ph * (i + 1) / n - .004; k = i == n // 2; p = [(c + q * math.sin(t), zc + q * math.cos(t)) for q, t in ((R_, t0), (R_, t1), (R_ + h + .1 * k, t1), (R_ + h + .1 * k, t0))][::-1]; wedge(m, p, -d - .04 * k, .02, mt, np.array(col) * RG(i).uniform(.9, 1.06), .01)
def rear(m, b, bm, T, front=True): import build as B_; B_.rear(m, b, bm, R(b), T); roof(m, b, b.D, R(b, 4), b.top, T - b.top - .02)
F["bank"] = bank
# =================================================================== cinema
def cinema(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 11.; c = W / 2; tn = (1.02, .98, .92); lob = 3.4; x0, x1 = 2.6, W - 2.6; hz = 3.55; TC = (.70, .62, .45); GR = (.05, .16, .13)
    up = [dict(x0=x - .5, x1=x + .5, z0=6.3, z1=8.4, rise=.499, rev=.15) for x in (1.75, W - 1.75)]; wall(m, 0, W, -.6, H + .6, "buff2", [dict(x0=x0, x1=x1, z0=-.6, z1=hz, rise=0, rev=.05)] + up, g=.16, col=grime(b, tn, [(o["x0"], o["x1"], o["z0"]) for o in up], H + .6, seed=3)); [put_window(b, bm, np.eye(4), (o["x0"] + o["x1"]) / 2, 6.3, 1.0, 2.1, .499, "case", "black", RG(5), 3) or sill(m, (o["x0"] + o["x1"]) / 2, 6.3, 1.0, br=True) or archstone(m, o, h=.22, col=TC) for o in up]
    # glazed tile frontispiece
    m.box(c - 4.1, c + 4.1, -.16, .02, 5.35, H + 1.4, "stone", TC, b=.02); [m.box(c + s * 4.1 - .30, c + s * 4.1 + .30, -.32, .05, 5.0, H + 1.9, "stone", TC, b=.03) for s in (-1, 1)]; [m.box(c + s * 4.1 - .22, c + s * 4.1 + .22, -.40, .05, 5.0, H + 2.3, "stone", np.array(TC) * 1.05, b=.03) for s in (-1, 1)]
    for i, w in enumerate((3.3, 2.5, 1.6, .8)): m.box(c - w, c + w, -.18 - i * .035, .05, H + 1.35 + i * .30, H + 1.72 + i * .30, "stone", np.array(TC) * (1 + .03 * i), b=.02)
    for i in range(9): x = c - 3.5 + i * .875; m.box(x - .14, x + .14, -.27, -.1, 5.9, H + .9 - abs(i - 4) * .22, "stone", TC, b=.03); m.push(Tm(x, -.26, H + 1.02 - abs(i - 4) * .22, rx=90)); m.lathe([(.18, 0), (.17, .04), (.10, .07), (.001, .08)], "satin", GR, n=8, sm=False); m.pop()
    for i in range(8): x = c - 3.06 + i * .875; m.box(x - .26, x + .26, -.185, -.1, 6.2, 9.4, "gtile", GR, b=0); [m.prism([(x - .24, 9.5 + j * .3), (x, 9.62 + j * .3), (x + .24, 9.5 + j * .3), (x, 9.8 + j * .3)], -.22, -.1, "stone", np.array(TC) * (.8 if j else 1.05)) for j in (0, 1)]
    cornice(m, b, 0, c - 4.4, H - .1, "deco", "cream"); cornice(m, b, c + 4.4, W, H - .1, "deco", "cream"); coping(m, 0, c - 4.3, 0, .3, H + .6, seed=1); coping(m, c + 4.3, W, 0, .3, H + .6, seed=2)
    # marquee
    z0, z1 = 3.55, 4.95; p = [(c - 4.6, 0), (c - 3.3, -2.35), (c + 3.3, -2.35), (c + 4.6, 0)]; P3 = lambda z: [(x, y, z) for x, y in p]; m.poly(P3(z0)[::-1], "metal", (.74, .70, .60)); m.poly(P3(z1), "tar", (.8, .8, .8)); m.sweep([(0, 0), (.06, .02), (.08, .10), (.04, .16), (.04, .20), (-.02, .22), (-.02, 1.12), (.04, 1.14), (.04, 1.2), (.10, 1.24), (.10, 1.36), (.03, 1.42), (-.1, 1.42)], P3(z0), "metal", lambda P: np.where(((P[:, 2] > z0 + .20) & (P[:, 2] < z0 + 1.15))[:, None], (.84, .82, .74), PC["crimson"]))
    for a, e in zip(p, p[1:]):
        T, l = seg(a, e); m.push(T); n = int(l / .16)
        for i in range(n):
            for z in (z0 + .09, z0 + 1.30): m.lathe([(.001, -.034), (.022, -.02), (.026, 0), (.018, .02)], "emitwarm", n=8, at=(l * (i + .5) / n, -.105, z))
        for z in (z0 + .42, z0 + .66, z0 + .90): m.box(.1, l - .1, .0, .03, z, z + .014, "galv", (.5, .5, .5), b=0)
        m.pop()
    for i in range(7):
        for j in range(4): y = -.35 - j * .5; hw = 4.4 + y * .55 - .3; x = c - hw + 2 * hw * i / 6; m.lathe([(.001, z0 - .075), (.035, z0 - .05), (.04, z0 - .02), (.02, z0)], "emitwarm", n=10, at=(x, y, 0)); m.lathe([(.07, z0 - .008), (.05, z0)], "brass", (.7, .55, .3), n=10, at=(x, y, 0))
    [lamp(m, c + s * 2.2, -1.2, z0 - .25, 2600, 2700, 7, mw=bm) for s in (-1, 1)]; [m.tube([(c + s * 3.2, -2.1, z1), (c + s * 3.2, -.1, z1 + 2.2)], .018, "iron", (.1, .1, .1), n=6) for s in (-1, 1)]
    EX["cinema"] = dict(reader_boards=[dict(a=b.world(*q0, z0 + .24), b=b.world(*q1, z0 + .24), height=.86, note="white board, three rails for loose letters at +.18 +.42 +.66") for q0, q1 in zip(p, p[1:])], name="lit name on the vertical blade", blade_faces=dict(film_center=b.world(c, -1.15, 8.0), height=5.2, depth=1.1, thickness=.36, note="two sides, faces left and right along the street"))
    # vertical blade
    m.box(c - .18, c + .18, -1.75, -.55, 5.35, 10.7, "metal", GR, b=.04); [m.box(c + s * .185 - .004, c + s * .185 + .004, -1.62, -.68, 5.55, 10.5, "metal", (.03, .10, .085), b=0) for s in (-1, 1)]; m.lathe([(.001, 10.7), (.32, 10.72), (.40, 10.85), (.30, 11.05), (.12, 11.2), (.03, 11.7), (.001, 11.75)], "metal", (.62, .45, .12), n=10, at=(c, -1.15, 0), sm=False)
    for z in np.arange(5.5, 10.6, .22): [m.lathe([(.001, -.03), (.02, -.015), (.024, 0), (.018, .02)], "emitwarm", n=6, at=(c + s * .19, y, z)) for s in (-1, 1) for y in (-1.70, -.60)]
    [m.box(c - .05, c + .05, -.6, 0, z, z + .08, "iron", (.1, .1, .1)) for z in (6., 8., 10.)]
    # lobby
    f = lambda P: np.array((.50, .16, .12)) * (1 - .3 * fb(P, 1., 3))[:, None]; m.quad((x0, -.02, .006), (x1, -.02, .006), (x1, lob, .02), (x0, lob, .02), "terrazzo", (.95, .85, .75)); m.quad((x0, lob, hz), (x1, lob, hz), (x1, 0, hz), (x0, 0, hz), "plaster", (.76, .70, .56)); m.box(x0, x1, -.1, .1, -.6, .002, "granite", (.6, .6, .6))
    for s, x in ((1, x0), (-1, x1)):
        T = np.array([[0, -s, 0, x], [s, 0, 0, 0 if s > 0 else lob], [0, 0, 1, 0], [0, 0, 0, 1.]]) if False else (PL(x1 - x0, lob)["L"] if s < 0 else PL(x1 - x0, lob)["R"]); T = T.copy(); T[0, 3] = x; T = T if s < 0 else T; m.push(T if s < 0 else np.array([[0, -1, 0, x], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]])); m.quad((0, 0, 0), (lob, 0, 0), (lob, 0, hz), (0, 0, hz), "gtile", (.42, .11, .08)); m.box(0, lob, -.02, .02, 0, .3, "granite", (.3, .3, .3)); poster(m, lob * .5, 0, .85, int(x)); m.pop()
    wall(m, x0, x1, 0, hz, "wood", [dict(x0=c + s * 3.0 - 1.0, x1=c + s * 3.0 + 1.0, z0=0, z1=2.5, rise=0, rev=.1) for s in (-1, 1)], y=lob, g=.5, col=f)
    for s in (-1, 1):
        for j in (0, 1): dm = M(); door(dm, None, .98, 2.4, "crimson", "glass"); m.merge(dm, Tm(c + s * 3.0 + (-.99 if not j else .99), lob + .08, .02, s=(1 if not j else -1, 1, 1)))
        poster(m, c + s * 1.45, lob, .85, 20 + s, w=.62); poster(m, c + s * 5.05, lob, .85, 26 + s, w=.62)
    dimhall(m, x0, x1, lob + .2, lob + 5, hz, col=(.40, .12, .09), floor="matte" if False else "checker"); booth(m, c, 1.0); lamp(m, c, 1.9, hz - .3, 1200, 2700, 5, mw=bm); lamp(m, c, lob + 2, hz - .3, 900, 2700, 5, mw=bm)
    for s, xx in ((-1, 1.3), (1, W - 1.3)): poster(m, xx, 0, 1.0, 30 + s, w=1.0, h=1.5); m.box(xx - .62, xx + .62, -.10, .02, 2.62, 2.80, "metal", PC["crimson"], b=.01)
    b.top = H; rear(m, b, bm, H + .6); finish(m, b.id, bm)
def poster(m, x, y, z, seed, w=.70, h=None):
    """framed poster case. picture comes from the print sheet"""
    import props; h = h or w * 1.45; m.box(x - w / 2 - .07, x + w / 2 + .07, y - .06, y + .01, z - .07, z + h + .07, "brass", (.55, .42, .22), b=.01); props.printq(m, "film", seed, (x - w / 2, y - .063, z), (x + w / 2, y - .063, z), (x + w / 2, y - .063, z + h), (x - w / 2, y - .063, z + h)); m.quad((x - w / 2 - .02, y - .075, z - .02), (x + w / 2 + .02, y - .075, z - .02), (x + w / 2 + .02, y - .075, z + h + .02), (x - w / 2 - .02, y - .075, z + h + .02), "glass")
def booth(m, x, y):
    """ticket booth with a rounded front"""
    r = .85; t = np.linspace(math.pi, 2 * math.pi, 13); P = [(x + r * math.cos(a), y + r * math.sin(a)) for a in t]; P = [(x - r, y + .7)] + P + [(x + r, y + .7)]
    for a, e in zip(P, P[1:]): T, l = seg(a, e); m.push(T); m.box(0, l, 0, .05, 0, 1.02, "gtile", (.05, .16, .13), b=0); m.quad((0, .02, 1.06), (l, .02, 1.06), (l, .02, 2.2), (0, .02, 2.2), "glass"); m.box(-.012, .012, -.01, .04, 1.02, 2.2, "brass", (.7, .52, .25), b=.002); m.pop()
    path = [(q[0], q[1], 0) for q in P]; up = lambda z: [(a, b_, z) for a, b_, _ in path]; m.sweep([(-.10, 0), (.05, 0), (.06, .025), (.05, .05), (-.10, .05)], up(1.02), "brass", (.7, .52, .25)); m.sweep([(-.05, 0), (.06, 0), (.09, .08), (.09, .24), (.05, .32), (-.05, .34)], up(2.2), "metal", PC["crimson"]); m.poly(up(2.5), "metal", PC["crimson"]); m.poly(up(2.24)[::-1], "plaster", (.7, .68, .6)); m.box(x - .3, x + .3, y + .1, y + .4, .4, .98, "mahog", (.8, .7, .6)); text(m, "TICKETS", .15, x, y - r - .095, 2.26, "brass", (.75, .58, .28), "Limelight-Regular.ttf", .012)
F["cinema"] = cinema
# =================================================================== firehouse and garage
def segdoor(m, x0, x1, h, rise, c, n=4, y=.18):
    """pair of tall panelled doors with a glazed upper part"""
    w = (x1 - x0) / n; Z = h * .60
    for i in range(n):
        a, e = x0 + i * w + .006, x0 + (i + 1) * w - .006; [m.box(*q, "wood", c, b=.006) for q in ((a, a + .11, y, y + .05, .02, h), (e - .11, e, y, y + .05, .02, h), (a, e, y, y + .05, .02, .26), (a, e, y, y + .05, Z - .06, Z + .06), (a, e, y, y + .05, h - .12, h))]; panel(m, a + .11, e - .11, .26, Z * .5, y + .012, "wood", c, r=.02, d=.006); panel(m, a + .11, e - .11, Z * .5, Z - .06, y + .012, "wood", c, r=.02, d=.006)
        for q in (1, 2): m.box(a + .11, e - .11, y + .01, y + .04, Z + .06 + (h - .12 - Z - .06) * q / 3 - .012, Z + .06 + (h - .12 - Z - .06) * q / 3 + .012, "wood", c, b=.003)
        m.box((a + e) / 2 - .012, (a + e) / 2 + .012, y + .01, y + .04, Z + .06, h - .12, "wood", c, b=.003); m.quad((a + .1, y + .025, Z + .05), (e - .1, y + .025, Z + .05), (e - .1, y + .025, h - .11), (a + .1, y + .025, h - .11), "glass"); [m.box(a - .01 if i % 2 == 0 else e - .32, a + .32 if i % 2 == 0 else e + .01, y - .012, y, z, z + .05, "iron", (.05, .05, .05), b=.003) for z in (.5, Z - .3, h - .4)]
    if rise: q = np.linspace(x0, x1, 15); m.prism([(x0, h), (x1, h)] + list(zip(q[::-1], arch(x0, x1, h, rise, q[::-1]))), y, y + .05, "wood", c)
def firehouse(b):
    import build as B_; m = M(); bm = bmat(b); W, D = b.W, b.D; S = B_.style(b); S["pc"] = "crimson"; ops, wins = B_.upper(m, b, bm, S); T = B_.topping(m, b, S); T = max(T, b.top + 1.2); h = 3.5; ds = [(1.0, 4.9), (5.7, 9.6)]; g = [dict(x0=a, x1=e, z0=-.6, z1=h, rise=.42, rev=.22) for a, e in ds] + [dict(x0=10.75, x1=11.75, z0=-.6, z1=2.75, rise=.12, rev=.2)]; tn = BT(b); c = np.array(PC["crimson"]) * 1.1
    wall(m, 0, W, -.6, T, "red2", ops + g, g=.15, col=grime(b, (1.1, 1.03, 1.), [(o["x0"], o["x1"], o["z0"]) for o in ops], T, seed=2)); [bricks_arch(m, o, "red2", 3, col=(1.1, 1, .95), seed=i, key=("stone", STO)) for i, o in enumerate(g)]
    for a, e in ds: segdoor(m, a, e, h, .42, c); m.box(a - .02, e + .02, -.3, .3, -.5, .01, "concrete", (.6, .58, .54), b=.02); [m.lathe([(.16, 0), (.16, .5), (.10, .75), (.001, .8)], "iron", (.55, .42, .06), n=16, at=(x, -.18, 0)) for x in (a - .12, e + .12)]
    dm = M(); door(dm, None, .92, 2.2, "crimson", "half"); m.merge(dm, Tm(10.79, .19, .02)); m.box(10.75, 11.75, .1, .2, 2.21, 2.3, "wood", c); m.quad((10.76, .15, 2.3), (11.74, .15, 2.3), (11.74, .15, 2.86), (10.76, .15, 2.86), "glass"); m.box(10.65, 11.85, -.12, .2, -.5, .015, "granite", (.7, .7, .7)); [lampwall(m, x, -.0, 2.7, bm) for x in (5.3, 10.2, 12.3)]
    belt(m, 0, W, 4.40, .55, .07); text(m, "ENGINE COMPANY No. 1", .30, W / 2, -.085, 4.54, "matte", (.14, .11, .08), "LibreCaslonDisplay-Regular.ttf"); belt(m, 0, W, 4.30, .10, .12); belt(m, 0, W, 4.95, .09, .12); dimhall(m, .3, W - .3, .24, 9, 4.2, floor="concrete"); lamp(m, 3, 3, 3.9, 1500, 3500, 7, mw=bm); lamp(m, 7.6, 3, 3.9, 1500, 3500, 7, mw=bm); engine(m, 7.65, 1.4)
    for x, z, w, hh, r, k, pc, i, j in wins: put_window(b, bm, np.eye(4), x, z, w, hh, r, k, pc, RG(j + 3))
    rear(m, b, bm, T); m.push(Tm(W - 2.6, D - 3.4, b.top)); hz = 5.2
    for a in range(4): m.push(Tm(1.3, 1.3, 0, rz=90 * a)); wall(m, -1.3, 1.3, -.2, hz, "red2", [dict(x0=-.45, x1=.45, z0=3.2, z1=4.3, rise=.44, rev=.15)], y=-1.3, g=.3, col=grime(b, (1.1, 1.03, 1.), H=hz)); louvre(m, -.45, .45, 3.2, 4.3, .44, y=-1.22); m.pop()
    m.push(Tm(1.3, 1.3, 0)); m.lathe([(2.15, hz - .05), (2.15, hz), (.05, hz + 1.9), (.03, hz + 2.6)], "slate", n=4, a0=math.pi / 4, sm=False); m.pop(); m.pop(); flag(m, W / 2, .5, T, 4.); finish(m, b.id, bm)
def engine(m, x, y):
    """front of an old red fire engine in the dim hall"""
    r = np.array((.34, .018, .014)); ch = (.7, .7, .7); m.box(x - .95, x + .95, y + 1.3, y + 6.2, .55, 1.6, "gloss", r, b=.05); m.box(x - .55, x + .55, y + .25, y + 1.6, .6, 1.35, "gloss", r, b=.09); m.box(x - .42, x + .42, y + .18, y + .27, .62, 1.38, "chrome", ch, b=.03); [m.box(x - .38 + i * .076, x - .36 + i * .076, y + .16, y + .2, .66, 1.32, "chrome", ch, b=0) for i in range(11)]; m.box(x - .9, x + .9, y - .02, y + .08, .42, .56, "chrome", ch, b=.02); m.quad((x - .8, y + 1.35, 1.6), (x + .8, y + 1.35, 1.6), (x + .8, y + 1.75, 2.2), (x - .8, y + 1.75, 2.2), "glass"); m.sweep([(-.02, 0), (.02, 0), (.02, .03), (-.02, .03)], [(x - .8, y + 1.35, 1.6), (x - .8, y + 1.75, 2.2), (x + .8, y + 1.75, 2.2), (x + .8, y + 1.35, 1.6)], "chrome", ch, up=(0, -1, 0))
    for s in (-1, 1):
        m.push(Tm(x + s * .72, y + .30, 1.22, rx=90)); m.lathe([(.001, -.02), (.13, -.02), (.15, 0), (.14, .06), (.05, .14)], "chrome", ch, n=18); m.pop(); m.push(Tm(x + s * .82, y + .85, .46, ry=90)); m.lathe([(.30, -.1), (.45, -.11), (.47, 0), (.45, .11), (.30, .1)], "rubber", (.03, .03, .03), n=28, cap=False); m.lathe([(.30, .06), (.06, .09), (.001, .13)], "gloss", r, n=20, cap=False); m.pop(); t = np.linspace(.15, 3.0, 12); m.sweep([(-.16, 0), (.16, 0), (.16, .03), (-.16, .03)], [(x + s * .82, y + .85 - .56 * math.cos(q), .46 + .56 * math.sin(q)) for q in t], "gloss", r, up=(1, 0, 0) if False else (0, 0, 1)) if False else None
    m.box(x - .30, x + .30, y + 2.4, y + 7, 2.0, 2.06, "oak", (.6, .5, .4)); [m.tube([(x + s * .28, y + 2, 2.08), (x + s * .28, y + 6.5, 2.12)], .03, "oak", (.7, .55, .4), n=8) for s in (-1, 1)]
F["firehouse"] = firehouse
def garage(b):
    m = M(); bm = bmat(b); W, D = b.W, b.D; H = 4.6; T = H + .9; tn = BT(b); c = np.array(PC["green"]) * 1.3; ds = [(.8, 4.2), (4.9, 8.3)]; h = 3.15; g = [dict(x0=a, x1=e, z0=-.6, z1=h, rise=0, rev=.28) for a, e in ds] + [dict(x0=9.0, x1=11.6, z0=.9, z1=2.6, rise=0, rev=.12), ]; top = lambda x: np.where(np.abs(x - W / 2) < 2.2, T + .55, np.where(np.abs(x - W / 2) < 4.2, T + .15, T - .3)); wall(m, 0, W, -.6, T + .55, "pbrick", g, g=.16, col=grime(b, tn, [(9., 11.6, .9)], T, seed=5, k=1.3), top=top)
    for x0, x1, z in ((0, W / 2 - 4.2, T - .3), (W / 2 - 4.2, W / 2 - 2.2, T + .15), (W / 2 - 2.2, W / 2 + 2.2, T + .55), (W / 2 + 2.2, W / 2 + 4.2, T + .15), (W / 2 + 4.2, W, T - .3)): coping(m, x0, x1, 0, .3, z, seed=int(x0))
    m.box(W / 2 - 4., W / 2 + 4., -.05, .02, 3.55, 4.55, "metal", (.06, .15, .10), b=.01); EX["garage"] = dict(fascia=dict(film_center=b.world(W / 2, -.05, 4.05), width=7.9, height=.9))
    for k, (a, e) in enumerate(ds):
        m.box(a, e, .05, .25, h - .02, h + .1, "iron", (.2, .2, .2)); [m.box(x - .05, x + .05, -.02, .28, 0, h, "iron", (.35, .28, .1), b=.01) for x in (a, e)]
        z1 = 0. if k else h - .75; n = 5; w = (e - a)                                     # sectional door, one of them pushed up under the ceiling
        if k == 0:
            for i in range(n): z = i * h / n; m.box(a + .06, e - .06, .16, .21, z + .003, z + h / n - .003, "wood", c, b=.006); [(m.box(a + .12 + j * (w - .12) / 4, a + .06 + (j + 1) * (w - .12) / 4, .148, .17, z + .08, z + h / n - .08, "wood", c * .95, b=.008) if i != 3 else m.quad((a + .12 + j * (w - .12) / 4, .15, z + .08), (a + .06 + (j + 1) * (w - .12) / 4, .15, z + .08), (a + .06 + (j + 1) * (w - .12) / 4, .15, z + h / n - .08), (a + .12 + j * (w - .12) / 4, .15, z + h / n - .08), "glass")) for j in range(4)]
        else: [m.box(a + .06, e - .06, .4 + i * .62, 1.0 + i * .62, h + .02, h + .07, "wood", c, b=.006) for i in range(4)]
    import props; props.workshop(m, bm, 4.5, W - .3, .28, 8.5, 3.6, ds[1]); [m.box(*q, "wood", c, b=.006) for q in ((9.0, 9.06, .02, .12, .9, 2.6), (11.54, 11.6, .02, .12, .9, 2.6), (10.27, 10.33, .02, .12, .9, 2.6), (9., 11.6, .02, .12, .9, .96), (9., 11.6, .02, .12, 2.54, 2.6))]; m.quad((9.04, .07, .94), (11.56, .07, .94), (11.56, .07, 2.56), (9.04, .07, 2.56), "glass"); sill(m, 10.3, .9, 2.6, "concrete", (.6, .56, .5)); [goose(m, x, 0, 4.7) for x in (2.5, 6.6, 10.3)]
    rear(m, b, bm, T - .3); finish(m, b.id, bm)
F["garage"] = garage
