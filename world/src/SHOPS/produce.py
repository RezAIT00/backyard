# part of store.py: fruit, vegetables and bread, all scanned (Megascans). Left wall stand (u .3 .. 1.55), island with table, pallet, banana rack and bread shelf (u 2.35 .. 3.05)
# The heaps were poured by piles.py (real physics) into the inside of their box; here they are only put in place. pilelist.py says what lies where.
import pilelist as PL; from mathutils import Quaternion; PJ = json.load(open(TEX + "PILES.json")); GREEN = sm("green", "#8fa58c"); RED = sm("oxide", "#c8a08c"); BOARD = m("crate"); PLY = m("ply")
MCO = {}; DROP = {}
def mco(key): return MCO.get(key) if key in MCO else MCO.setdefault(key, np.concatenate([bring._co(q) for q in bring.get(key)]).astype(float))
VRS = {}; RV = random.Random(77)
RIPE = dict(ms_lemon=(.80, .95, .55), ms_mango=(.80, .92, .50), ms_bananas=(.74, .92, .42), ms_apple=(.95, .74, .60), ms_apple2=(1., .86, .72), ms_green_apple=(1., .93, .60), ms_red_yellow_apple=(1., .80, .62), ms_avocado=(.62, .52, .50), ms_pear=(1., .82, .58), ms_green_pear=(1., .90, .60), ms_orange=(1., .86, .52), ms_clementine=(1., .84, .48), ms_clementine2=(1., .82, .46), ms_yellow_red_nectarine=(.86, .60, .58), ms_cabbage=(.78, .92, .66), ms_zucchini=(.72, .84, .66), ms_cucumber=(.80, .92, .60), ms_cucumber2=(.74, .86, .62))      # what the riper or greener cheek of a piece is multiplied by
def vary(key):
    """the same scan, never the same piece: painted copies (fruitvar.py) where they exist, and four tones of each with one riper cheek"""
    if key not in VRS:
        ks = [q for q in (f"{key}_v{i}" for i in range(4)) if os.path.exists(f"{bring.CONV}/{q}.blend")] or [key]; VRS[key] = []; rv = random.Random(key)
        for k in ks:
            for j in range(4 if len(ks) == 1 else 2):
                out = []; g = 1 - .13 * rv.random(); t = np.array([g * (1 - .05 * rv.random()), g * (1 - .07 * rv.random()), g * (1 - .16 * rv.random())]); d = np.array([rv.gauss(0, 1) for _ in range(3)]); d /= np.linalg.norm(d); am = (0, .45, .8, 1.)[j] if len(ks) == 1 else (0, .3)[j]; rp = np.array(RIPE.get(key, (.94, .88, .80)))
                for me in bring.get(k):
                    m2 = me.copy(); m2.name = f"{k}_t{j}"; co = bring._co(m2).astype(float); q = co - co.mean(0); q = (q @ d) / np.abs(q @ d).max(); w = np.clip(q * .9 + .25, 0, 1)[:, None] ** 1.3 * am; c = t * (1 - w) + t * rp * w; vi = np.empty(len(m2.loops), np.int32); m2.loops.foreach_get("vertex_index", vi); a = m2.color_attributes.get("Col") or m2.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", np.c_[c, np.ones(len(c))][vi].astype(np.float32).ravel()); out.append(m2)
                VRS[key].append(out)
    return RV.choice(VRS[key])
def odd(): return Matrix.Diagonal((1 + RV.gauss(0, .025), 1 + RV.gauss(0, .025), 1 + RV.gauss(0, .025), 1))
def held(L):
    """pieces of a heap that nothing holds any more after another one was taken out: [(key, points)] -> which stay"""
    from mathutils.kdtree import KDTree
    keep = [True] * len(L); P = [Q[::max(1, len(Q) // 500)] for Q in L]; th = [.008 + .6 * math.sqrt(4 * math.pi * (np.ptp(Q, axis=0).mean() / 2) ** 2 / len(q)) for Q, q in zip(L, P)]; floor = min(float(Q[:, 2].min()) for Q in L)
    while True:
        T = KDTree(sum(len(q) for q, k in zip(P, keep) if k)); own = []
        for i, q in enumerate(P):
            if keep[i]:
                for p in q: T.insert(p, len(own)); own.append(i)
        T.balance(); bad = []
        for i, q in enumerate(P):
            if not keep[i] or L[i][:, 2].min() < floor + .012: continue
            cz = q[:, 2].mean(); low = q[q[:, 2] < cz]
            if not any(own[j] != i and co[2] < cz for p in low[::3] for co, j, d in T.find_range(p, th[i])): bad.append(i)
        if not bad: return keep
        for i in bad: keep[i] = False
def pile(name, X, sc=1., cut=None, out=None):
    """the heap as it came to rest, in the frame of its box"""
    L = []; n0 = len(PJ.get(name, []))
    for k, s_, x, y, z, qw, qx, qy, qz in PJ.get(name, []):
        R_ = Quaternion((qw, qx, qy, qz)).to_matrix(); Q = mco(k) @ (np.array(R_) * s_).T + (x, y, z)
        if cut:      # nothing may hang over the front rim where the price card is
            fy, a, c, zl = cut
            if Q[:, 1].min() < fy + .003 and (y < fy + .02 or (Q[Q[:, 1] < fy + .003][:, 0].max() > a and Q[Q[:, 1] < fy + .003][:, 0].min() < c)): continue
        if out:      # a piece beside the box below its rim has slipped through the wall; one that hangs far over the edge would have dropped
            a_ = np.abs(Q[:, :2]) - out[:2]
            if ((a_.max(1) > -.004) & (Q[:, 2] < out[2] - .012)).any() or a_.max() > .055: DROP[name] = DROP.get(name, 0) + 1; continue
        L.append((k, s_, (x, y, z), R_, Q))
    K = held([q[4] for q in L]) if L and len(L) < n0 else [True] * len(L)
    if not all(K): DROP[name + " floating"] = K.count(False)
    for (k, s_, p, R_, Q), ok in zip(L, K):
        if ok: M_ = X @ Matrix.Translation(tuple(q * sc for q in p)) @ R_.to_4x4() @ Matrix.Scale(s_ * sc, 4) @ odd(); [S.obj(me, X=M_, ue_col=0, hang=1) for me in vary(k)]
    if name not in PJ: print("BY no pile", name)
def bananas(X, w, d, z0):
    """hands of bananas standing on their tips, crown up, leaning back against each other"""
    C = mco("ms_bananas")
    for row, y0 in ((0, d * .20), (1, -d * .16)):
        x = -w / 2 + .005 + row * .05
        while True:
            s_ = r.uniform(.88, 1.06); R3 = mat4((0, 0, 0), (-15 + r.gauss(0, 3), r.gauss(0, 4), 0)) @ mat4((0, 0, 0), (0, 0, -90 + r.gauss(0, 14))) @ mat4((0, 0, 0), (r.gauss(0, 4), 90, 0), s_); Q = C @ np.array(R3)[:3, :3].T; lo, hi = Q.min(0), Q.max(0)
            if x + hi[0] - lo[0] > w / 2 + .01: break
            y_ = min(max(y0 - (lo[1] + hi[1]) / 2 + r.gauss(0, .008), -d / 2 + .004 - lo[1]), d / 2 - .004 - hi[1]); [S.obj(me, X=X @ mat4((x - lo[0], y_, z0 + .0005 - lo[2])) @ R3, ue_col=0, hang=1) for me in vary("ms_bananas")]; x += (hi[0] - lo[0]) * .74
def clipcard(b, key, X, front, z, w=.145, dx=0., an=None):
    """hand-written card in a black clip that bites the front rim of a box"""
    k = "c_" + key if "c_" + key in TG else "c_local"; h_ = w * TG[k][5] / TG[k][4]; b.T.append(np4(X @ mat4((dx, front, z), (0, 0, r.gauss(0, 1.5))))); b.box((.030, .016, .022), (0, .0060, -.0115), gloss(), b=.002, col=(.03,) * 3); an = r.uniform(-9, -3) if an is None else an; tag(b, k, (0, -.0046 - math.sin(math.radians(an)) * h_ * .45, math.cos(math.radians(an)) * h_ * .45), (an, r.gauss(0, 2.0), 0), w=w * r.uniform(.94, 1.05), t=.0018, back=m("paper"), curl=r.choice((0, .002, .004))); b.box((.024, .0070, .012), (0, -.0045, -.0072), gloss(), b=.0015, col=(.03,) * 3); b.T.pop()      # the jaw holds only the blank lowest edge of the card
def scanbox(b, box, name, X, s=1., card=None, floor=True, cw=.145):
    """a scanned crate or basket with its heap, a sheet of brown paper on the raised floor, and its price card"""
    key, W_, D_, H_, w, d, f, rim = PL.BOX[box]; q = box[-1] == "9"; p = PL.PILES[name]; S.put(key, X @ mat4((0, 0, 0), (0, 0, 90 if q else (180 if r.random() < .5 else 0))), 0, s, hang=1) if False else [S.obj(me, X=X @ mat4((0, 0, 0), (0, 0, (90 if q else 0) + (180 if r.random() < .5 else 0)), s), ue_col=0, hang=1) for me in bring.get(key)]
    if floor and p["z0"] > f * s + .02:
        with b.at(): b.T[-1] = np4(X); b.sheet(lambda a, e: ((a - .5) * (p["w"] - .004), (e - .5) * (p["d"] - .004), p["z0"] - .001 + .002 * math.sin(a * 9) * math.sin(e * 7)), 6, 5, m("kraft"), (0, 0, w, d), col=(.30, .27, .22))
    cut = None
    if card:
        C = mco(key) * s; C = np.c_[C[:, 1], C[:, 0], C[:, 2]] if q else C; dx = r.uniform(-.10, .10) * (W_ > .3); zr = rim * s; g = C[(np.abs(C[:, 0] - dx) < .05) & (np.abs(C[:, 2] - zr + .012) < .03)]; fy = float(min(g[:, 1].min(), -abs(g[:, 1]).max())) if len(g) else -D_ * s / 2; clipcard(b, card, X, fy, zr + .004, cw, dx); cut = (fy, dx - cw * .56, dx + cw * .56, zr)
    bananas(X, p["w"], p["d"], p["z0"]) if name == "s_banana" else pile(name, X, cut=cut or (-D_ * s / 2, 9, -9, 0), out=(W_ * s / 2, D_ * s / 2, rim * s))
# ---------------------------------------------------------------- the stand: three steps of crates and baskets on a rough frame
b = B(); FA, FB = 2.55, 8.75; FL = FB - FA; vm = (FA + FB) / 2; SL = math.radians(19); STEP = ((-1.006, .38), (-.621, .70), (-.236, 1.02))
for L_, (y, z) in zip(PL.ROW, STEP):
    W_ = [PL.BOX[k][1] * (1 if k == "tray9" else PL.SB) for _, k, _ in L_]; gap = (FL - .02 - sum(W_)) / len(L_); x = -FL / 2 + .01 + gap / 2
    for (n_, k, c_), w in zip(L_, W_):
        s_ = 1 if k == "tray9" else PL.SB; y_ = y - (PL.SB * .415 - PL.BOX[k][2] * s_) / 2 * math.cos(SL); X = mat4((u0, vm, 0), 90) @ mat4((x + w / 2, y_, z + (y_ - y) * math.tan(SL)), (19, 0, r.gauss(0, .35) if gap > .012 else 0)); x += w + gap
        if k == "tub":      # its underside is hollow: let it down until it lies on the two rails
            C_ = mco(PL.BOX[k][0]) * s_; bd = C_[np.abs(np.abs(C_[:, 1] + (y_ - y) / math.cos(SL)) - .150) < .028]; zb = float(bd[:, 2].min()) if len(bd) else 0.; print("BY tub", c_, "underside over the rails", round(zb * 1000, 1), "mm, lowest", round(float(C_[:, 2].min()) * 1000, 1)); X = X @ mat4((0, 0, -min(max(zb, 0), .024)))
        scanbox(b, k, n_, X, s_, c_, cw=.115 if w < .3 else .145)
with b.at((u0, vm, 0), 90):
    # frame: rough posts, sloping rails under the boxes, a lip in front of every step, front boards of different age (old green paint on some)
    for x in np.linspace(-FL / 2 + .03, FL / 2 - .03, 6):
        for y, h in ((-1.181, .303), (-.796, .623), (-.411, .943), (-.030, 1.055)): b.box((.045, .040, h), (x, y, h / 2), BOARD, b=.003, grain="z", col=(r.uniform(.4, .62),) * 3)
        b.box((.030, 1.16, .07), (x + .0375, -.605, .22), BOARD, b=.003, col=(.5,) * 3)
    for y, z in STEP:
        for t_ in (-.150, .150): b.box((FL - .01, .045, .030), (0, y + t_ * math.cos(SL) + .0153 * math.sin(SL), z + t_ * math.sin(SL) - .0153 * math.cos(SL)), BOARD, rot=(19, 0, 0), b=.003, col=(.42,) * 3)
        x = -FL / 2
        while x < FL / 2 - .02: L = min(r.uniform(1.3, 2.4), FL / 2 - x); g_ = r.random() < .72; k = r.uniform(.24, .34); b.box((L - .004, .019, .078 + r.uniform(-.006, .004)), (x + L / 2, y - .2045, z - .0790 + r.gauss(0, .0015)), GREEN if g_ else BOARD, rot=(0, r.gauss(0, .10), 0), b=.003, col=(k * .75, k, k * .72) if g_ else (r.uniform(.45, .7),) * 3, edge=r.uniform(1.3, 2.3) if g_ else .8); x += L
    b.box((FL - .01, .020, .06), (0, -1.190, .07), BOARD, b=.003, col=(.4,) * 3); x = -FL / 2
    while x < FL / 2 - .01:
        w = min(r.choice((.088, .088, .112, .088, .14)), FL / 2 - x); k = r.uniform(.19, .30)
        if r.random() > .02: b.box((w - r.uniform(.002, .006), .017, .245 + r.gauss(0, .004)), (x + w / 2, -1.2074 + r.gauss(0, .0012), .132), GREEN, rot=(r.gauss(0, .3), r.gauss(0, .25), 0), b=.0025, col=(k * .75, k, k * .72), edge=r.uniform(1.1, 2.4), grain="z")
        x += w
    # 109: the bottom shelf is made of old boards. They run between the rows of posts, end flush with the last posts and lie on battens nailed to the posts
    q9 = random.Random(109); XP = np.linspace(-FL / 2 + .03, FL / 2 - .03, 6)
    for i, x in enumerate(XP): b.box((.026, 1.19, .045), (x + (.0355 if i < 5 else -.0355), -.605, .0725), BOARD, b=.003, col=(.40,) * 3)
    for y0, y1 in ((-1.158, -.819), (-.773, -.434), (-.388, -.053)):
        w9 = (y1 - y0) / 3
        for j in range(3):
            cuts = [-FL / 2 + .010] + sorted(XP[k] + .0355 for k in q9.sample((1, 2, 3), q9.choice((1, 1, 2)))) + [FL / 2 - .010]
            for xa, xb in zip(cuts, cuts[1:]): k = q9.uniform(.30, .52); b.box((xb - xa - .003, w9 - q9.uniform(.007, .013), .018), ((xa + xb) / 2, y0 + w9 * (j + .5), .1041 + q9.uniform(0, .0006)), BOARD, rot=(0, 0, q9.gauss(0, .06)), b=.0025, col=(k, k * .97, k * .92), edge=q9.uniform(.9, 1.5))
    b.box((FL, .012, 1.02), (0, -.012 + .004, .54), DARK, b=.001)
    # above: old tilted mirrors in green frames, two of three left, a gap with bare wall; string light, sign
    for x, w in ((-2.05, 1.95), (.05, 1.95)):
        b.box((w, .006, .60), (x, -.045, 1.66), m("mirror"), rot=(8, 0, 0), b=.001, col=(.92, .95, .9)); [b.box((w + .05, .025, .04), (x, -.045 + t, z), GREEN, rot=(8, 0, 0), b=.003, col=(.2, .27, .2), edge=1.9) for z, t in ((1.35, .040), (1.97, -.045))]; [b.box((.035, .025, .62), (x + s * w / 2, -.047, 1.66), GREEN, rot=(8, 0, 0), b=.003, col=(.2, .27, .2), edge=1.9, grain="z") for s in (-1, 1)]
    b.box((2.4, .02, .40), (-1.0, -.03, 2.22), m("ply"), b=.002, col=(.7,) * 3) if False else None; tag(b, "s_prod", (-1.0, -.035, 2.20), (0, .4, 0), w=1.75, t=.010); [b.box((.05, .027, .26), (-1.0 + q, -.0125, 2.20), BOARD, b=.002, col=(.5,) * 3) for q in (-.7, 0, .7)]; [b.tube([(x + q, -.082, 1.965), (x + q * .97, .001, 2.045)], .0013, m("steel"), seg=5) for x in (-2.05, .05) for q in (-.6, .6)]; tag(b, "n_squeeze", (2.15, -.0015, 1.62), (0, -2.5, 0), curl=.006); tag(b, "w1", (2.35, -.0015, 2.08), (0, 1.4, 0), w=.62, curl=.02)
soil(b, .30, 0, foot=.38); S.add(b, "GROCER_stand"); stand(u0, FA - .02, u0 + 1.22, FB + .02, 1.25)
# ---------------------------------------------------------------- island
b = B(); IU = 2.68
def table(uc, vc, w, d, h, mt, legs=.05):
    with b.at((uc, vc, 0), r.gauss(0, .5)):
        n = max(2, int(w / .13)); [b.box((w / n - .003, d, .021), ((i + .5 - n / 2) * w / n, r.gauss(0, .003), h - .011 + r.gauss(0, .0008)), mt, b=.003, col=(r.uniform(.6, .95),) * 3, grain="y") for i in range(n)]; [b.box((legs, legs, h - .022), (sx * (w / 2 - .04), sy * (d / 2 - .05), (h - .022) / 2), mt, b=.003, grain="z", col=(.62,) * 3) for sx in (-1, 1) for sy in (-1, 1)]; [b.box((w - .1, .019, .09), (0, s * (d / 2 - .05), h - .0665), mt, b=.002, col=(.55,) * 3) for s in (-1, 1)]; [b.box((.019, d - .1, .09), (s * (w / 2 - .045), 0, h - .0665), mt, b=.002, col=(.55,) * 3) for s in (-1, 1)]; [b.box((w - .09, .13, .018), (0, y, .17), mt, b=.002, col=(.5,) * 3) for y in np.linspace(-d / 2 + .13, d / 2 - .13, max(3, int(d / .155)))]; [b.box((.024, d - .06, .055), (s * (w / 2 - .040), 0, .148), mt, b=.002, col=(.5,) * 3, grain="y") for s in (-1, 1)]
table(IU, 3.75, .66, 1.9, .66, m("worn_top"))
for i, (n_, k, c_) in enumerate((("t_melon", "green", "galia"), ("t_clementine", "green", "tangerine"), ("t_lemon", "wick", "lemon"), ("t_apple", "green", "gala"))):      # long side across the table; the card looks to the door
    X = mat4((IU + r.gauss(0, .008), 3.04 + i * .472, .6612), (0, 0, r.gauss(0, 1.2))); scanbox(b, k, n_, X, 1., c_)
for i in range(5): k_ = ("ms_pumpkin3", "ms_pumpkin", "ms_pumpkin2", "ms_pumpkin4")[i % 4]; s_ = r.uniform(.80, .95); C_ = mco(k_); print("BY pumpkin", k_, "lowest", round(float(C_[:, 2].min()) * 1000, 1), "mm", "dent", round(float(np.sort(C_[:, 2])[len(C_) // 200] - C_[:, 2].min()) * 1000, 1)); S.put(k_, (IU + r.uniform(-.12, .12), 3.05 + i * .35, .1792 - float(C_[:, 2].min()) * s_ - .002), r.uniform(0, 360), s_)
stand(IU - .34, 2.78, IU + .34, 4.72, .85)
# two crates of melons on a pallet, on two more
def bars(X, s=1.):
    """the two swing-over bars of a crate, closed: the crate above stands on them"""
    with b.at(): b.T[-1] = np4(X); [b.box((.020 * s, .405 * s, .0095 * s), (x * s, 0, (.2572 - .0049) * s), gloss(), b=.0015, col=(.05, .055, .06)) for x in (-.215, .215)]
def pallet(uc, vc, w=.68, d=.95):
    with b.at((uc, vc, 0), r.gauss(0, 1.)): [b.box((w, .09, .018), (0, y, .118), m("crate"), b=.002, col=(r.uniform(.5, .8),) * 3) for y in np.linspace(-d / 2 + .045, d / 2 - .045, 7)]; [b.box((.04, d, .085), (x, 0, .066), m("crate"), b=.002, col=(.5,) * 3) for x in (-w / 2 + .03, 0, w / 2 - .03)]; [b.box((w, .09, .018), (0, y, .012), m("crate"), b=.002, col=(.45,) * 3) for y in (-d / 2 + .06, 0, d / 2 - .06)]
pallet(IU, 5.42)
for i, n_ in enumerate(("p_melon", "p_canary")):
    y_ = 5.42 + (-.211, .211)[i]; [S.obj(me, X=mat4((IU + r.gauss(0, .006), y_, .1285), (0, 0, r.gauss(0, .5) + 180 * i)), ue_col=0, hang=1) for me in bring.get("ms_plastic_crate5")]; bars(mat4((IU, y_, .1285), (0, 0, 180 * i))); scanbox(b, "green", n_, mat4((IU + r.gauss(0, .006), y_, .1285 + .2572), (0, 0, r.gauss(0, .8))), 1., ("melon", "melon_canary")[i])
stand(IU - .36, 4.93, IU + .36, 5.92, .8)
# banana rack: bent pipes with bunches on hooks
with b.at((IU, 6.55, 0), 90 + 3):
    st = m("iron_grey"); [b.tube([(x, 0, .02), (x, 0, 1.35), (x + (.05 if x < 0 else -.05), 0, 1.42), (0, 0, 1.44)], .013, st, seg=10) for x in (-.36, .36)]; [b.tube([(x, -.28, .016), (x, .28, .016)], .013, st, seg=8) for x in (-.36, .36)]; [b.tube([(-.36, 0, z), (.36, 0, z)], .009, st, seg=8) for z in (.30,)]
    BX = mat4((IU, 6.55, 0), 93); YR = .118
    for z in (1.33, .98, .63):
        [b.tube([(x, -YR, z), (x, YR, z)], .011, st, seg=8) for x in (-.36, .36)]; [b.tube([(-.36, s * YR, z), (.36, s * YR, z)], .009, st, seg=8) for s in (-1, 1)]
        for s in (-1, 1):      # bunch by bunch along the rail, each measured; its weight hangs straight under the hook
            xe = -.335; yr = s * YR
            while True:
                for _ in range(20):
                    sc = r.uniform(.90, 1.08); R_ = mat4((0, 0, 0), (0, 90, (90 if s > 0 else -90) + r.gauss(0, 14)), sc); Q0 = mco("ms_bananas"); top = None
                    for _k in range(3):
                        Q = Q0 @ np.array(R_)[:3, :3].T; top = Q[Q[:, 2] > Q[:, 2].max() - .012].mean(0); c_ = Q.mean(0) - top; R_ = Matrix.Rotation(math.atan2(-c_[0], -c_[2]) * -1., 4, "Y") @ R_ if _k % 2 else Matrix.Rotation(math.atan2(c_[1], -c_[2]) * -1., 4, "X") @ R_
                    Q = Q0 @ np.array(R_)[:3, :3].T; top = Q[Q[:, 2] > Q[:, 2].max() - .012].mean(0); Q = Q - top
                    if (Q[:, 1] * -s).max() < YR - .002: break
                x_ = xe - Q[:, 0].min()
                if x_ + Q[:, 0].max() > .335: break
                xe = x_ + Q[:, 0].max() - .012
                if r.random() < .12: continue
                zt = z - .060 - r.uniform(0, .010); M_ = BX @ Matrix.Translation((x_, yr, zt)) @ Matrix.Translation(tuple(-top)) @ R_; [S.obj(me, X=M_, ue_col=0, hang=1) for me in vary("ms_bananas")]
                b.tube([(x_, yr - .0125, z - .006), (x_, yr - .0115, z + .006), (x_, yr, z + .0125), (x_, yr + .0115, z + .006), (x_, yr + .0130, z - .008), (x_, yr + .0130, zt - .004), (x_, yr + .0085, zt - .015), (x_, yr, zt - .019), (x_, yr - .0085, zt - .015), (x_, yr - .0130, zt - .002)], .0024, m("steel"), seg=6)
    tag(b, "c_banana_bunch", (0, -.0165, 1.50), (0, 2, 0), w=.17, t=.0018, back=m("paper")); [b.tube([(q, -.0133, 1.434), (q, -.0133, 1.50)], .0014, m("steel"), seg=5) for q in (-.05, .05)]
stand(IU - .20, 6.15, IU + .20, 6.95, 1.4)
# bread: two old shelves back to back, trays with rolls and doughnuts, loaves lying on the boards, long loaves standing in a tall basket on top
SV, SW, SD = 7.76, 1.081, .327; ZB = (.4315, .7605, 1.1185)
for s in (-1, 1): S.put("ms_shelf_worn", (IU + s * (SD / 2 + .004), SV, 0), 90 * s, 1.)
with b.at((IU, SV, 0), 90): b.box((SW - .10, .0050, .70), (0, 0, .745), PLY, b=.0008, col=(.30, .22, .16))      # back panel between the two
for q in (-.235, .245): S.put("ms_plastic_crate5", (IU + r.gauss(0, .01), SV + q, .0006), 90 * 0 + r.gauss(0, 1.5) + (180 if q > 0 else 0), .93)
def loaves(keys, side, z, x0, x1, dy=0., yaw=90, jit=9, lim=.436):
    """loaves side by side along a board, x along the shelf seen from its front. The posts stand at |x| .447 to .49: the row is pushed together (and baked up to 9 % smaller) until it lies between them"""
    x = x0; X = mat4((IU + side * (SD / 2 + .004), SV, z), 90 * side); Q = []
    for i in range(20):
        k = keys[i % len(keys)]; s_ = r.uniform(.92, 1.06); a = yaw + r.gauss(0, jit) + (180 if r.random() < .5 else 0); R_ = np.array(mat4((0, 0, 0), (0, 0, a), s_))[:3, :3]; C = mco(k) @ R_.T; lo, hi = C.min(0), C.max(0)
        if x + hi[0] - lo[0] > x1: break
        y_ = min(max(dy + r.gauss(0, .012), -SD / 2 + .012 - lo[1]), SD / 2 - .02 - hi[1]) if hi[1] - lo[1] < SD - .03 else -(lo[1] + hi[1]) / 2; mes = vary(k); g_ = r.uniform(.004, .016); x += hi[0] - lo[0] + g_; Q.append([a, s_, lo, hi, y_, g_, mes])
    l0, l1 = max(x0, -lim), min(x1, lim); W_ = sum(q[3][0] - q[2][0] for q in Q); f_ = min(1., (l1 - l0 - .003 * (len(Q) - 1)) / max(W_, 1e-6))
    if f_ < .91: Q.pop(); W_ = sum(q[3][0] - q[2][0] for q in Q); f_ = min(1., (l1 - l0 - .003 * (len(Q) - 1)) / max(W_, 1e-6))
    gs = sum(q[5] for q in Q[:-1]); gk = min(1., max(0., l1 - l0 - W_ * f_) / gs) if gs else 0.; x = l0 + (l1 - l0 - W_ * f_ - gs * gk) * .5; print("BY loaves", keys[0], len(Q), "size x %.2f gaps x %.2f" % (f_, gk), "from %.3f" % x)
    for a, s_, lo, hi, y_, g_, mes in Q: [S.obj(me, X=X @ mat4((x - lo[0] * f_, y_, .0005 - lo[2] * f_), (0, 0, a), s_ * f_), ue_col=0) for me in mes]; x += (hi[0] - lo[0]) * f_ + g_ * gk
def btray(side, z, x, n_, c_): scanbox(b, "tray", n_, mat4((IU + side * (SD / 2 + .004), SV, z + .0004), 90 * side) @ mat4((x, -.022, 0), (0, 0, r.gauss(0, 1.5))), 1., c_, cw=.115)
btray(-1, ZB[1], -.268, "b_rolls", "rolls"); btray(-1, ZB[1], .100, "b_donut", "donut"); loaves(["ms_round_white_bread"], -1, ZB[1], .283, .50); loaves(["ms_sourdough_bread", "ms_bread_roll5", "ms_sourdough_bread"], -1, ZB[0], -.50, .50, yaw=0)
btray(1, ZB[1], .268, "b_oval", "rolls"); loaves(["ms_brown_bread", "ms_cranberry_bread"], 1, ZB[1], -.50, .080, yaw=90); loaves(["ms_black_bread", "ms_bread"], 1, ZB[0], -.50, .080, yaw=0); btray(1, ZB[0], .268, "b_buns", "buns")
from mathutils.bvhtree import BVHTree; ZT = ZB[2]; WKX = mat4((IU - .02, SV - .315, ZT), (0, 0, r.uniform(0, 360)), .94); [S.obj(me, X=WKX, ue_col=0) for me in bring.get("ms_wick_tall")]; WKT = BVHTree.FromPolygons([tuple(WKX @ v.co) for me in bring.get("ms_wick_tall") for v in me.vertices], [tuple(i + o_ for i in p.vertices) for me, o_ in zip(bring.get("ms_wick_tall"), np.cumsum([0] + [len(q.vertices) for q in bring.get("ms_wick_tall")])) for p in me.polygons])
for i in range(9):      # long loaves: foot on the bottom of the basket, leaning on its rim, the scored side outwards
    an = i * 2.4 + .3; rf = (.030, .080, .058)[i % 3]; rt = (.072, .122, .100)[i % 3]; me_ = RV.choice(VRS.get("ms_baguette_bread") or [vary("ms_baguette_bread")] and VRS["ms_baguette_bread"]); C_ = bring._co(me_[0]).astype(float); lo_, hi_ = C_.min(0), C_.max(0); s_ = r.uniform(.92, 1.06); h_ = float(hi_[0] - lo_[0]) / 2 * s_; mid = Vector((lo_ + hi_) / 2); a = Vector((rf * math.cos(an), rf * math.sin(an), .036)); e = Vector((rt * math.cos(an + .3), rt * math.sin(an + .3), .38)); D_ = (e - a).normalized(); o_ = Vector((math.cos(an), math.sin(an), 0)); o_ = (o_ - D_ * o_.dot(D_)).normalized(); R_ = Matrix((D_, o_.cross(D_), o_)).transposed().to_4x4()
    LX = Matrix.Translation(Vector((IU - .02, SV - .315, ZT)) + a + D_ * h_) @ R_ @ Matrix.Rotation(r.gauss(0, .5), 4, "X") @ Matrix.Rotation(math.pi if "_v2_" in me_[0].name else 0., 4, "Z") @ Matrix.Scale(s_, 4) @ Matrix.Translation(-mid); push = 0.      # v2 has its end broken off: that end goes down

    if rf > .04: od = Vector((math.cos(an), math.sin(an), 0)); hd = [h[3] for p in C_[::2] for q_ in (LX @ Vector(p),) if .04 < q_.z - ZT < .42 for h in (WKT.ray_cast(q_, od, .3),) if h[0]]; push = min(hd) - .0008 if hd else 0.; print("BY loaf to the rim", round(push * 1000), "mm")      # outwards until the crust touches the wicker
    S_ = [S.obj(q, X=Matrix.Translation((math.cos(an) * push, math.sin(an) * push, 0)) @ LX, ue_col=0, hang=1) for q in me_]
scanbox(b, "wick", "b_round", mat4((IU + .01, SV + .235, ZT + .0004), 90 + 2), 1., "loaf")
clipcard(b, "baguette", mat4((IU - .02, SV - .315, ZT), 0), -float(np.abs(mco("ms_wick_tall")[:, 1]).max()) * .94 - .001, .33, .14, 0, -6); stand(IU - .34, SV - .55, IU + .34, SV + .55, 1.3)
# potatoes and onions from the sack, one crate of each on the floor
for i, (n_, c_) in enumerate((("f_potato", "potato"), ("f_onion", "onion"))): scanbox(b, "green", n_, mat4((1.70 + r.gauss(0, .010), 8.995 + i * .46, .0012), (0, 0, r.gauss(0, 1.8))), 1., c_)
S.put("ms_sack_e", (1.72, 9.95, 0), 170, .95); S.put("ms_sack_a", (2.76, 9.98, 0), 20, 1.)
stand(1.38, 8.76, 2.05, 10.12, .3); soil(b, .28, 0, foot=.4); S.add(b, "GROCER_island")
print("BY fruit left out", DROP)
