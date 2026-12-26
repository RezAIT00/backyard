"""Builds world/blend/TOWN.blend.   ./bl.sh - ../../world/src/TOWN/build.py [ids or all] [out=NAME]"""
import sys, time; sys.path.insert(0, r"C:/Backyard/world/src/TOWN"); from facade import *
import inside, kit
T0 = time.time(); FRONTS = []; DOORS = []; HERO = ("grocer", "dime", "carpark", "lawyer", "camera", "workwear", "bank", "bookshop", "toys", "townhall", "library", "post", "hardware", "music2")
def flags():
    """which sides of a row building are free, and how high the neighbour is"""
    for sd in "NS":
        r = sorted([b for b in block.LIST if b.side == sd], key=lambda b: b.x0)
        for i, b in enumerate(r):
            lo, hi = (r[i - 1] if i else None), (r[i + 1] if i + 1 < len(r) else None); g = lambda o, x: 0 if o is None else (o.top if abs((o.x1 if x == b.x0 else o.x0) - x) < .3 else 0); a, c = g(lo, b.x0), g(hi, b.x1); b.nb = (a, c) if sd == "N" else (c, a)       # height of neighbour at the left, right (0 = open)
flags()
SIDE = dict(R=lambda b: np.array([[0, -1, 0, b.W], [1, 0, 0, 0], [0, 0, 1, 0], [0, 0, 0, 1.]]), L=lambda b: np.array([[0, 1, 0, 0], [-1, 0, 0, b.D], [0, 0, 1, 0], [0, 0, 0, 1.]]), B=lambda b: np.array([[-1, 0, 0, b.W], [0, -1, 0, b.D], [0, 0, 1, 0], [0, 0, 0, 1.]]), F=lambda b: np.eye(4))
def style(b):
    p = b.k.get("paint", "green"); c = np.array(PC[p]); S = dict(c=c, c2=c, mt="wood", riser=.55, head=2.62, top=round(min(3.35, b.floors[0] - .80), 2), rk="panel", rg=R(b, 3), pc=p, tglass=None); f, st = b.k.get("front"), b.k["style"]
    if b.id == "hardware": S["riser"] = .45
    if p == "alu": S.update(mt="galv", c=np.array((.72, .72, .70)), riser=.28, rk="tile", rt="wtile" if st == "modern" else "gtile", rc=(.5, .62, .58) if st == "modern" else (.12, .30, .22), top=S["head"] + .12, pane=2.6)
    if st == "deco" and p != "alu": S.update(mt="metal", rk="tile", rt="gtile", rc=(.42, .10, .08), pane=2.4)
    if st == "deco2": S.update(mt="metal", rk="stone", c=np.array((.16, .10, .05)), pane=2.4)
    if f == "tavern": S.update(riser=1.12, pane=.9, tglass="mix")
    if f == "hotel": S.update(rk="stone")
    if st in ("roman", "corbel") and p != "alu": S["tglass"] = "mix"
    if st == "ital" and f == "center": S["tp"] = .30
    return S
def shopfront(m, b, bm, S):
    P = block.front_plan(b); F0 = b.floors[0]; z1, z2 = S["top"] + .04, F0 - .12; c, k = S["c"], S["mt"]; rg = S["rg"]; st = b.k["style"]; dv = [q for q in P if q[0] in ("door", "flat")]; W = b.W; enter = b.id in block.SHOPS4
    for i, (kd, u0, v0, u1, v1) in enumerate(P):
        if kd == "pier": continue
        T, l = seg((u0, v0), (u1, v1)); m.push(T)
        if kd == "glass": glazing(m, l, S)
        elif kd == "side": m.box(0, l, -.02, .05, -.4, S["top"], k, c, b=.004); panel(m, .08, l - .04, .15, S["top"] - .1, -.02, k, c) if l > .4 else None
        elif kd == "post": pilaster(m, 0, l, 0, S["top"], k, c, d=.05)
        else:
            nl = 2 if l > 1.5 else 1; w = (l - .08) / nl; h = 2.2 if kd == "door" else 2.15
            for x in (0, l - .04): m.box(x, x + .04, -.03, .10, 0, S["top"], k, c, b=.005)
            m.box(0, l, -.03, .10, h, h + .07, k, c, b=.006); m.box(0, l, -.03, .10, S["top"] - .05, S["top"], k, c, b=.004); m.quad((.03, .03, h + .05), (l - .03, .03, h + .05), (l - .03, .03, S["top"] - .03), (.03, .03, S["top"] - .03), "glass"); m.box(-.02, l + .02, -.10, .12, -.12, .006, "granite" if k != "galv" else "galv", (.6, .6, .6), b=.006)
            for j in range(nl):
                dm = M(); gm = dm; dpc = S["pc"] if kd == "door" else ("oxblood" if S["pc"] != "oxblood" else "black"); door(dm, None, w - .004, h - .003, dpc, dict(tavern="half").get(b.k.get("front"), "glass" if kd == "door" else "half")); fl_ = j == 1; TD = Tm(.04 if not fl_ else l - .04, .045, 0, s=(1 if not fl_ else -1, 1, 1))
                if enter and kd == "door": door_obj(b, bm @ m.T @ TD, dm)
                else: m.merge(dm, TD)
        m.pop()
        for u, v in ((u0, v0), (u1, v1)):                                         # corner posts
            if kd == "glass": m.tube([(u, v + .012, S["riser"] + .02), (u, v + .012, S["top"])], .028, k, c, n=10)
    a, z = P[0][3], P[-1][1]; rec = [(q[1], q[2]) for q in P if q[0] != "pier"] + [(P[-2][3], P[-2][4])]; rec = [p for i, p in enumerate(rec) if i == 0 or p != rec[i - 1]]; i0 = next(i for i, p in enumerate(rec) if p[1] > .2); i1 = max(i for i, p in enumerate(rec) if p[1] > .2); poly = rec[max(i0 - 1, 0):i1 + 2]; q = [(x, y - (.12 if y < .2 else 0)) for x, y in poly]
    fmt, fc, fs = dict(ital=("wtile", (.75, .74, .70), .2), roman=("checker", (.9, .9, .9), 1), corbel=("terrazzo", (.9, .85, .8), 1)).get(st, ("terrazzo", (.8, .8, .8), 1)); porchslab(b, bm, q, fmt, fc, 3 if fmt == "wtile" else 1.); enter and closedset(b, bm, P, S); m.poly([(x, y, S["top"] - .02) for x, y in q][::-1], "wood", c * .9 + .05); m.box(q[0][0], q[-1][0], -.02, .10, -.5, .003, "granite", (.6, .6, .6), b=.006)
    cx = sum(x for x, _ in poly) / len(poly); m.lathe([(.09 * math.sin(a_), S["top"] - .13 - .09 * math.cos(a_)) for a_ in np.linspace(.02, 2.5, 12)] + [(.06, S["top"] - .05), (.06, S["top"] - .02)], "satin", (.80, .77, .69), n=40, at=(cx, .62, 0), cap=False); lamp(m, cx, .62, S["top"] - .3, 500, 2800, 3.5, mw=bm)
    # piers and columns
    w = P[0][3]; up = b.k.get("up"); xa, xb = P[0][3], P[-1][1]
    for x0, x1 in ((0, .45), (W - .45, W)) + (((1.45, 1.75),) if up == "L" else ((W - 1.75, W - 1.45),) if up == "R" else ()):
        if st in ("ital", "wood", "hotel"): pilaster(m, x0 + .03, x1 - .03, 0, z1, k if k != "galv" else "stone", c if k != "galv" else STO)
        elif st in ("roman", "corbel") and x1 - x0 > .4: m.box(x0, x1, -.04, .02, -.4, .5, "stone", STO, b=.012); m.box(x0 - .01, x1 + .01, -.06, .02, 2.55, 2.75, "stone", STO, b=.012)
        elif x1 - x0 < .4: pilaster(m, x0, x1, 0, z1, k, c)
    if up in ("L", "R"):
        x0 = .47 if up == "L" else W - 1.43; dm = M(); door(dm, None, .90, 2.12, "oxblood" if S["pc"] not in ("oxblood", "crimson") else "navy", "half"); m.merge(dm, Tm(x0 + .03, .17, .10)); [m.box(x0 + a, x0 + b_, .02, .20, .0, S["top"], "wood", c, b=.006) for a, b_ in ((-.02, .03), (.93, .98))]; m.box(x0, x0 + .96, .02, .20, 2.23, 2.31, "wood", c, b=.006); m.quad((x0, .12, 2.28), (x0 + .96, .12, 2.28), (x0 + .96, .12, S["top"]), (x0, .12, S["top"]), "glass"); m.box(x0 - .03, x0 + .99, -.10, .25, -.45, .10, "granite", (.7, .7, .7), b=.012); m.box(x0, x0 + .96, .6, .62, 0, S["top"], "plaster", (.3, .28, .25), b=0)
        m.box(x0 + (1.02 if up == "L" else -.17), x0 + (1.14 if up == "L" else -.05), -.075, -.05, 1.25, 1.55, "brass", (.6, .45, .22), b=.003)
    tall = st in ("deco", "modern")
    if not tall:
        m.box(.02, W - .02, -.06, .02, S["top"] - .006, S["top"] + .05, k if k != "galv" else "metal", c, b=.006); fx = fascia(m, b, .06, W - .06, z1, z2, "wood" if k == "wood" else "metal", c, lamps=0 if b.k.get("awn") else int(rg.integers(2, 5)) if W > 7 else 2, seed=int(rg.integers(99))); fz = (z1 + .065, z2 - .065); fv = -.099; fu = (.12, W - .12)
    else:
        h0, h1 = S["top"], b.top + b.k.get("par", .9) - .25
        if st == "modern":
            m.box(0, W, -.55, .05, h0, h0 + .16, "galv", (.7, .7, .7), b=.01); m.box(.03, W - .03, -.52, 0, h0 - .012, h0, "satin", (.75, .75, .72), b=0); n = int(W / .11); [m.box(W * i / n + .006, W * (i + 1) / n - .006, -.085 if i % 2 else -.10, .0, h0 + .16, h1, "metal", np.array((.13, .30, .33)) if b.id == "laundry" else np.array((.62, .60, .52)), b=.004) for i in range(n)]; m.box(0, W, -.13, .02, h1, h1 + .08, "galv", (.7, .7, .7), b=.006)
            fz = (h0 + .30, h1 - .15); fv = -.10; fu = (.5, W - .5)
        else:
            y = -.10; m.box(.0, W, y, .02, h0, h0 + .12, "galv", (.7, .7, .68), b=.01); fz = (h0 + .28, h0 + .95); fv = -.075; fu = (.8, W - .8); m.box(.6, W - .6, -.07, .02, h0 + .20, h0 + 1.02, "metal", c if k != "galv" else np.array((.05, .12, .09)), b=.01)
    if b.k.get("awn") and not tall:
        aw = awning(m, .30, W - .30, z1 - .02, b.k["awn"], seed=int(rg.integers(99)))
    FRONTS.append(dict(id=b.id, trade=b.k["trade"], name=b.k["name"], number=b.k["no"], year=b.k["yr"], paint=S["pc"], sign_rgb_linear=[round(float(x), 3) for x in c], fascia=dict(film_center=b.world(sum(fu) / 2, fv, sum(fz) / 2), width=round(fu[1] - fu[0] - .1, 3), height=round(fz[1] - fz[0], 3)), rot_z_deg=round(math.degrees(b.rot), 3), pavement_z=b.fz, blade=dict(film_wall_point=b.world(W - .3 if b.k.get("up") != "R" else .3, 0, F0 + .55), max_out=.95, max_height=.9), doors=[dict(kind=q[0], film_center=b.world((q[1] + q[3]) / 2, q[2], 0), transom_center=b.world((q[1] + q[3]) / 2, q[2] + .025, 2.78 if S["top"] > 3 else 2.5)) for q in dv], glass=[dict(a=b.world(q[1], q[2], S["riser"] + .1), b=b.world(q[3], q[4], S["head"])) for q in P if q[0] == "glass" and abs(q[3] - q[1]) > 1.2]))
    return P
INSIDE = dict(bookshop="BOOKS", cafe="CAFE", hardware="HARDWARE")          # SHOPS' levels behind my fronts
def shopin(k):
    """needs = the level with the room behind this door. The game keeps the door locked when that level is not part of the map (GAME, 25 Dec): without it there is no floor inside"""
    return dict(needs=INSIDE[k]) if k in INSIDE else {}
def porchslab(b, bm, q, mt, col, k):
    """floor of the recess: an object of its own and a real slab, 35 cm thick. As a thin sheet inside the big house mesh it was seen but did not carry, people sank half a metre (GAME, 25 Dec)"""
    q = [tuple(p) for p in q]; ar = sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q))); q = q if ar > 0 else q[::-1]; n = len(q); s = M(); s.poly([(x, y, .004) for x, y in q], mt, col, uv=np.array(q) * k)
    for i in range(n): a, e = q[i], q[(i + 1) % n]; s.quad((*a, -.35), (*e, -.35), (*e, .004), (*a, .004), mt, np.array(col) * .6)
    finish(s, f"porch_{b.id}", bm, solo=True, ue_col=1)
def cloth(m, x0, x1, zt, zb, y, seed, col=(.40, .35, .245)):
    """oiled roller blind, yellow with age, pulled down, not quite level"""
    rg = RG(seed); n, k = 13, 12; u, t = np.meshgrid(np.linspace(0, 1, n), np.linspace(0, 1, k)); u, t = u.ravel(), t.ravel(); tl = rg.normal(0, .008); V = np.c_[x0 + (x1 - x0) * u, y + .005 * np.sin(u * 7 + t * 3 + seed) * t + .008 * (fb(np.c_[u * 2, 0 * u + seed, t * 2], 1.5, 7) - .5), zt + (zb + tl * (u - .5) * 2 - zt) * t]; st = np.clip(fb(V, 2.4, seed) * 2.2 - .95, 0, 1); c = np.array(col) * rg.uniform(.88, 1.06) * (1 - .22 * np.abs(2 * u - 1) ** 3 - .40 * st - .12 * (t < .1))[:, None]
    m.add(V, gridf(n, k)[:, ::-1], "linen", uv=np.c_[u * abs(x1 - x0), t * abs(zt - zb)] / .6, col=c, sm=True); m.box(x0 + .01, x1 - .01, y - .004, y + .006, zb - .014, zb + .010, "matte", np.array(col) * .75, b=.001); m.tube([(x0, y + .022, zt), (x1, y + .022, zt)], .018, "matte", np.array(col) * .7, n=10)
def closedset(b, bm, P, S):
    """what one sees as long as SHOPS' room is not loaded: blinds down in all windows, never an empty shell. The game shows it only at a locked door ("iflocked")"""
    m = M(); s0 = int(b.x0 * 10) % 900; Q = [q for q in P if q[0] != "pier"]; C = [np.array(q[1:3], float) for q in Q] + [np.array(Q[-1][3:5], float)]; D = [(C[i + 1] - C[i]) / np.linalg.norm(C[i + 1] - C[i]) for i in range(len(Q))]; NN = [np.array([-d[1], d[0]]) for d in D]
    def inner(d, more=0.):
        """the line of the shop front moved d into the house, corners mitred: no slit beside the door, nothing pokes into the porch"""
        O = [C[0] + NN[0] * d - D[0] * more]
        for i in range(1, len(Q)): O.append(C[i] + (NN[i - 1] + NN[i]) * d / (1 + NN[i - 1] @ NN[i]))
        return O + [C[-1] + NN[-1] * d + D[-1] * more]
    B0, B1, B2 = inner(.30, .4), inner(.20), inner(.165)
    for i, q in enumerate(Q):
        lo = S["riser"] + .02 if q[0] == "glass" else 2.27; T, l = seg(tuple(B0[i]), tuple(B0[i + 1])); m.push(T); z0 = lo - .4 if q[0] == "glass" else -.02; m.quad((0, 0, z0), (l, 0, z0), (l, 0, S["top"] + .15), (0, 0, S["top"] + .15), "matte", (.060, .052, .040)); m.pop()
        if q[0] == "glass": m.quad((*C[i], S["riser"] + .025), (*C[i + 1], S["riser"] + .025), (*B0[i + 1], S["riser"] + .025), (*B0[i], S["riser"] + .025), "matte", (.10, .082, .060))          # window floor and ceiling: no look past the hem of the blind
        m.quad((*B0[i], S["top"] + .12), (*B0[i + 1], S["top"] + .12), (*C[i + 1], S["top"] + .12), (*C[i], S["top"] + .12), "matte", (.060, .052, .040))
        for B, zt, zb, sd, c in ((B1, S["top"] - .03, S["head"] + .02 if q[0] == "glass" else lo, 0, (.36, .32, .235)), (B2, S["head"] - .015, lo, 50, (.40, .35, .245))):
            if sd and q[0] != "glass": continue
            T, l = seg(tuple(B[i]), tuple(B[i + 1])); n = max(1, round(l / 1.15)); m.push(T); [cloth(m, l * j / n + .006, l * (j + 1) / n - .006, zt, zb + (.15 if sd and (j + i) % 4 == 3 else 0), 0, s0 + sd + i * 7 + j, c) for j in range(n)]; m.pop()
    finish(m, f"closed_{b.id}", bm, solo=True, ue_col=0)
def closedcard(b, T, w, h):
    """hangs on the inside of the door glass and swings with the leaf: blind and CLOSED card"""
    import special
    m = M(); s = .115; cloth(m, s - .002, w - s + .002, h - .125, .27, -.003, int(b.x0) % 300, (.42, .37, .26)); x = w / 2 + .012; a, e, z0, z1 = x - .135, x + .135, 1.52, 1.695; m.push(Tm(x, 0, z1, ry=1.6)); m.push(Tm(-x, 0, -z1)); m.box(a, e, -.0142, -.0128, z0, z1, "paper", (.70, .66, .55), b=.0003); R_ = (.32, .035, .028)
    for p in ((a + .008, e - .008, z0 + .008, z0 + .012), (a + .008, e - .008, z1 - .012, z1 - .008), (a + .008, a + .012, z0 + .012, z1 - .012), (e - .012, e - .008, z0 + .012, z1 - .012)): m.box(p[0], p[1], -.0146, -.0140, p[2], p[3], "matte", R_, b=0)
    special.text(m, "CLOSED", .062, x, -.0145, z0 + .082, "matte", R_, "AlfaSlabOne-Regular.ttf", .0006, width=.225); special.text(m, "please call again", .034, x, -.0145, z0 + .035, "matte", (.06, .05, .045), "Lobster-Regular.ttf", .0006, width=.20); m.pop(); m.pop(); m.tube([(x - .09, -.0135, z1 - .01), (x, -.0175, z1 + .085), (x + .09, -.0135, z1 - .01)], .0009, "matte", (.10, .08, .06), n=5); m.push(Tm(x, -.0205, z1 + .088, rx=-90)); m.lathe([(.016, 0), (.012, .002), (.005, .004), (.004, .008), (.0005, .009)], "satin", (.62, .60, .54), n=16); m.pop()
    return finish(m, f"door_{b.id}_closed", T, solo=True, ue_col=0)
def door_obj(b, T, dm, card=None):
    """card = (frame, width, height) of the leaf's inside when it is not facade.door()"""
    a, g = finish(dm, f"door_{b.id}", T, solo=True); parts = list(dict.fromkeys([o.name for o in [a, g, *getattr(kit, "LAST", [])] if o])) + ([f"SIGNS_door_{b.id}"] if b.id in ("bookshop", "cafe", "hardware") else []); more = {}
    if b.id in INSIDE: closedcard(b, *(card or (T, float(np.concatenate(dm.V)[:, 0].max()), 2.197))); parts.append(f"{kit.AR}_door_{b.id}_closed"); more = dict(iflocked=[f"{kit.AR}_door_{b.id}_closed", f"{kit.AR}_closed_{b.id}"], ifopen=[f"SIGNS_door_{b.id}"])          # locked: card and blinds instead of OPEN and an empty shell
    h = T[:3, 3]; DOORS.append(dict(id=f"TOWN_{b.id}", hinge=[round(float(x), 4) for x in h], open=88, both=False, parts=parts, kind="shop", weight=1.6, autoclose=4, **shopin(b.id), **more))
def upper(m, b, bm, S):
    """windows of the upper floors, their heads and sills, and the ornaments of the style. returns openings"""
    W, st, rg = b.W, b.k["style"], R(b, 9); F = np.cumsum((0,) + tuple(b.floors)); ops, wins, tn, br = [], [], BT(b), BR(b); tr = TRIM[S["pc"]]; tr = tr if tr != "alu" else "white"
    for i in range(1, len(b.floors)):
        f = b.floors[i]; top = i == len(b.floors) - 1; n = max(2, int(round(W / 2.45))) if W > 6.5 else 2; ww = 1.02 if W / n > 2.1 else .92; z0 = snap(F[i] + (.70 if f > 3.4 else .63)); wh = snap(min(2.03, f - 1.42)); rise = 0.; kd = "k11"; pair = False
        if st == "ital": rise = .17; kd = "k22"
        elif st == "roman": rise = ww / 2 - .001 if top else 0.; wh = wh - (.35 if top else 0); wh = snap(wh); kd = "k11"
        elif st == "corbel": rise = .10 if top else 0; kd = "k21"
        elif st == "hotel": kd = "k66" if not top else "k11"
        elif st == "deco2": kd = "case"; ww = 1.75; n = max(2, int(round(W / 3.3)))
        elif st == "wood": kd = "k66"; ww = .98
        elif st == "fire": rise = .20; ww = 1.15
        m0 = W / n * .52 if n > 2 else W * .27; xs = np.linspace(m0, W - m0, n)
        for j, x in enumerate(xs): o = dict(x0=x - ww / 2, x1=x + ww / 2, z0=z0, z1=z0 + wh, rise=rise); ops.append(o); wins.append((x, z0, ww, wh, rise, kd, tr, i, j))
        for (x, *_), o in zip([w for w in wins if w[7] == i], ops[-n:]):
            if st == "wood": [m.box(*q, "wood", np.array(PC["white"]), b=.004) for q in ((x - ww / 2 - .11, x - ww / 2, -.045, .02, z0 - .02, z0 + wh + .02), (x + ww / 2, x + ww / 2 + .11, -.045, .02, z0 - .02, z0 + wh + .02), (x - ww / 2 - .14, x + ww / 2 + .14, -.055, .02, z0 + wh, z0 + wh + .15), (x - ww / 2 - .17, x + ww / 2 + .17, -.09, .02, z0 + wh + .15, z0 + wh + .19), (x - ww / 2 - .14, x + ww / 2 + .14, -.09, .05, z0 - .07, z0 - .02))]; continue
            sill(m, x, z0, ww, br=st == "ital")
            if st == "ital" or st == "fire":
                bricks_arch(m, o, br, 2, col=np.array(tn) * .92, seed=int(x * 77), key=("stone", STO))
                if st == "ital":                                                 # iron hood over the arch
                    a = ww / 2 + .20; q = np.linspace(-1, 1, 15); h = arch(-a, a, 0, .24, q * a); y0 = z0 + wh + .14; m.sweep([(0, 0), (.05, 0), (.06, .03), (.09, .05), (.09, .08), (0, .11)], [(x - a, 0, y0 - .16)] + [(x + p * a, 0, y0 + zz) for p, zz in zip(q, h)] + [(x + a, 0, y0 - .16)], "metal", PC[S["pc"]] if S["pc"] not in ("black", "navy") else PC["cream"], up=(0, 0, 1) if False else (0, -1, 0)) if False else hood(m, x, y0, a, .24, np.array(PC[S["pc"]]) if S["pc"] not in ("black", "navy") else np.array(PC["cream"]))
            elif rise > .3: bricks_arch(m, o, br, 2, col=np.array(tn) * .92, seed=int(x * 77), key=("stone", STO)); [m.box(x + s * (ww / 2 + .10) - .13, x + s * (ww / 2 + .10) + .13, -.03, .05, z0 + wh - .13, z0 + wh, "stone", STO, b=.008) for s in (-1, 1)]
            elif rise > 0: bricks_arch(m, o, br, 2, col=np.array(tn) * .95, seed=int(x * 77))
            elif st == "corbel":                                                  # flat brick arch
                k = int((ww + .24) / .072); 
                for q in range(k): t = (q + .5) / k * 2 - 1; xm = x + t * (ww / 2 + .02); xt = x + t * (ww / 2 + .12); d = .032; wedge(m, [(xm - d, z0 + wh), (xm + d, z0 + wh), (xt + d + .003, z0 + wh + .27), (xt - d - .003, z0 + wh + .27)], -.012 - rg.random() * .004, .02, br, np.clip(np.array(tn) * rg.normal(.95, .10), 0, 1), .0035)
            else: m.box(x - ww / 2 - .16, x + ww / 2 + .16, -.025, .10, z0 + wh, z0 + wh + .28, "stone", STO, b=.01); (st == "hotel") and m.prism([(x - .10, z0 + wh - .03), (x + .10, z0 + wh - .03), (x + .14, z0 + wh + .34), (x - .14, z0 + wh + .34)], -.06, .02, "stone", STO)
        if st in ("roman", "corbel", "hotel", "deco2"):
            m.box(-.0, W, -.045, .02, z0 - .11 - .0, z0 - .0, "stone", grime(b, STO, k=.7), b=.008) if False else belt(m, 0, W, z0 - .11, .11, .045)
            if rise > .3: belt(m, 0, W, z0 + wh - .06, .07, .02, skip=[(o["x0"], o["x1"]) for o in ops[-n:]])
        if st == "corbel" and i == 1: course(m, 0, W, F[i] + .16, br, out=.03, col=tn, seed=3); course(m, 0, W, F[i] + .16 + C, br, out=.05, l=.105, col=tn, seed=4, skip=1); course(m, 0, W, F[i] + .16 + 2 * C, br, out=.055, col=tn, seed=5)
    return ops, wins
def hood(m, x, z, a, rise, c):
    q = np.linspace(-1, 1, 17); h = arch(-a, a, 0, rise, q * a); pr = [(0, 0), (.055, 0), (.065, .03), (.10, .05), (.105, .085), (0, .12)]; Pt = [(x + p * a, 0., z + zz) for p, zz in zip(q, h)]; V = []
    for i, p in enumerate(Pt): t = np.subtract(Pt[min(i + 1, 16)], Pt[max(i - 1, 0)]); t = t / np.linalg.norm(t); n = np.array([-t[2], 0, t[0]]); V += [np.array(p) + n * b_ + np.array([0, -a_, 0]) for a_, b_ in pr]
    K = len(pr); m.add(V, [(i * K + j, (i + 1) * K + j, (i + 1) * K + j + 1, i * K + j + 1) for i in range(16) for j in range(K - 1)], "metal", col=c); m.poly(V[:K], "metal", c); m.poly(V[-K:][::-1], "metal", c)
    for s in (-1, 1): bracket(m, x + s * (a - .05), z + .05, .10, .24, .10, "metal", c)
    m.prism([(x - .06, z + rise - .02), (x + .06, z + rise - .02), (x + .09, z + rise + .17), (x - .09, z + rise + .17)], -.13, 0, "metal", c)
def belt(m, x0, x1, z, h, out, skip=(), col=STO, mt="stone"):
    a = x0
    for s0, s1 in list(sorted(skip)) + [(x1, x1)]:
        n = max(1, round((s0 - a) / 1.1)); [m.box(a + (s0 - a) * i / n + .0015, a + (s0 - a) * (i + 1) / n - .0015, -out, .03, z, z + h, mt, np.array(col) * RG(int(z * 100) + i).uniform(.88, 1.06), b=.008) for i in range(n)] if s0 - a > .05 else None; a = s1
def topping(m, b, S):
    W, st = b.W, b.k["style"]; H = b.top; par = b.k.get("par", .95 if st not in ("deco", "modern") else .9); c = S["pc"]; tn, br = BT(b), BR(b); z = snap(H + .02); T = H + par; ret = (b.nb[0] < H, b.nb[1] < H) if hasattr(b, "nb") else (True, True)
    if st in ("ital", "wood"): cornice(m, b, 0, W, H - .12, "ital", c if c not in ("alu",) else "cream", ret, seed=int(b.x0)); T = H + .80
    elif st == "corbel":
        zt = cornice(m, b, 0, W, z - .30, "corbel", c); T = max(T, zt + .35); coping(m, 0, W, 0, .30, T, seed=3); cw = 1.9; m.box(W / 2 - cw / 2, W / 2 + cw / 2, -.06, .30, T - .55, T + .42, br, tn, b=.006); m.box(W / 2 - cw / 2 - .06, W / 2 + cw / 2 + .06, -.11, .34, T + .42, T + .53, "stone", STO, b=.012); m.box(W / 2 - .62, W / 2 + .62, -.085, 0, T - .30, T + .16, "stone", STO, b=.012); b.date = (b.world(W / 2, -.085, T - .07), 1.1, .34)
    elif st == "roman": zt = cornice(m, b, 0, W, z - .05, "dentil", c); T = max(zt + .30, H + .6); coping(m, 0, W, 0, .30, T, seed=4)
    elif st == "hotel": cornice(m, b, 0, W, H - .05, "ital", "cream", ret, seed=1); T = H + 1.0; 
    elif st == "deco2": T = H + 1.0; [m.box(W / 2 - w / 2, W / 2 + w / 2, -.06 - i * .02, .3, T - .2, T + h, br, tn, b=.006) for i, (w, h) in enumerate(((W * .5, .28), (W * .28, .55)))]; coping(m, 0, W, 0, .30, T, seed=5); [m.box(W / 2 + s * W * .20 - .16, W / 2 + s * W * .20 + .16, -.10, .02, b.floors[0] + .1, T + .75, "stone", STO, b=.015) for s in (-1, 1)]
    elif st == "deco": cornice(m, b, 0, W, H - .1, "deco", "cream"); coping(m, 0, W, 0, .3, T, seed=6); m.box(W / 2 - W * .22, W / 2 + W * .22, -.05, .3, T - .1, T + .45, br, tn, b=.01); m.box(W / 2 - W * .23, W / 2 + W * .23, -.08, .33, T + .45, T + .53, "stone", STO, b=.01)
    elif st == "modern": m.box(-.02, W + .02, -.02, .32, T, T + .07, "galv", (.6, .6, .6), b=.01)
    else: coping(m, 0, W, 0, .30, T, seed=7)
    return T
def rear(m, b, bm, rg, T):
    """side walls where they are free, back wall with everything that collects there"""
    F = np.cumsum((0,) + tuple(b.floors)); H = b.top; ent = b.id in block.SHOPS4; tint = np.array((1., .97, .94)) * rg.uniform(.82, 1.1)
    for s in "LR":
        nb = b.nb[s == "R"]
        if s in b.k.get("own", ""): continue                                       # special buildings draw this side themselves
        if nb >= T + .5: continue
        m.push(SIDE[s](b)); D = b.D; ops, W_ = [], []; free = nb == 0; z0 = -.9 if free else nb - .8; fr = (lambda y: y) if s == "R" else (lambda y: D - y)
        if free:
            for i in range(1, len(b.floors)):
                for y in np.arange(5.2, D - 2.2, 3.6 + rg.random()):
                    if rg.random() < .72 and not (b.k.get("ghost") == s and y < D * .8): x = fr(y); w, h, z = .95, 1.61, snap(F[i] + .8); ops.append(dict(x0=x - w / 2, x1=x + w / 2, z0=z, z1=z + h, rise=.10, rev=.14)); W_.append((x, z, w, h, .10, "k11", "white" if rg.random() < .6 else "cream"))
        sm = [(o["x0"], o["x1"], o["z0"]) for o in ops]; wall(m, 0, D, z0, H + .55 + .0, "common", ops, g=.33 if not free else .22, col=grime(b, tint, sm, H + .5, seed=int(b.x0) + 3, k=1.2), rev=.14, top=None)
        for o in ops: bricks_arch(m, o, "common", 2, col=(.85, .82, .8), seed=int(o["x0"] * 50)); sill(m, (o["x0"] + o["x1"]) / 2, o["z0"], .95, "concrete", (.62, .58, .5))
        for x, z, w, h, r, k, pc in W_: put_window(b, bm, SIDE[s](b), x, z, w, h, r, k, pc, rg)
        if b.k.get("ghost") == s and free:
            import adverts; hh = H - .6; [adverts.paint(m, n_, x_, z_, w_) for n_, x_, z_, w_ in ((("flour", D * .16, 2.7, 7.2),) if b.id == "grocer" else (("tonic", D * .10, 3.6, 7.4), ("overalls", D * .62, 5.2, 4.6)))]
        if free:
            for x, z, w, h in [(fr(rg.uniform(3, 5)), rg.uniform(.9, 1.4), 1.0, 1.5)] if not b.k.get("ghost") else []: patch(m, x, z, w, h)      # bricked-up window
            downpipe(m, fr(D - .5), -.1, H + .1); hopper(m, fr(D - .5), H + .15); cable(m, [(fr(.8), -.03, F[1] + .5), (fr(D * .4), -.03, F[1] + .45), (fr(D - 1.0), -.03, F[1] + .6)], sag=.05); vent(m, fr(D * .55), F[1] - .7)
            if rg.random() < .8 and W_: x, z, w, h, *_ = W_[0]; aircon(m, x, z + .03)
            meter(m, fr(D - 2.0), 1.15)
        m.pop()
    m.push(SIDE["B"](b)); W = b.W; ops, W_ = [], []; dx = 1.27; dw = .95                             # back
    ops.append(dict(x0=dx - dw / 2 - .03, x1=dx + dw / 2 + .03, z0=-.02 if ent else .15, z1=2.13, rise=0, rev=.2))
    if b.id in ("cafe", "bookshop"): x = W - (b.W / 2 - 1.6); ops.append(dict(x0=x - .8, x1=x + .8, z0=.9, z1=2.6, rise=0, rev=.14)); W_.append((x, .9, 1.6, 1.7, 0, "case", "green", None))
    elif not ent: [ops.append(dict(x0=x - .5, x1=x + .5, z0=1.33, z1=2.59, rise=.10, rev=.14)) for x in np.arange(3.4, W - 1.2, 2.6)]; W_ += [((o["x0"] + o["x1"]) / 2, 1.33, 1.0, 1.26, .10, "case", "green", 6) for o in ops[1:]]
    for i in range(1, len(b.floors)):
        for x in np.linspace(1.5, W - 1.5, max(2, int(W / 3.1))): z = snap(F[i] + .8); ops.append(dict(x0=x - .48, x1=x + .48, z0=z, z1=z + 1.61, rise=.10, rev=.14)); W_.append((x, z, .96, 1.61, .10, "k11", "white" if rg.random() < .5 else "cream", int(rg.integers(10))))
    wall(m, 0, W, -.9, H + .30, "common", ops, g=.24, col=grime(b, tint * .97, [(o["x0"], o["x1"], o["z0"]) for o in ops[1:]], H + .3, seed=int(b.x0) + 8, k=1.35), rev=.14)
    for o in ops: bricks_arch(m, o, "common", 2, col=(.85, .82, .8), seed=int(o["x0"] * 50)); o["z0"] > .5 and sill(m, (o["x0"] + o["x1"]) / 2, o["z0"], o["x1"] - o["x0"], "concrete", (.6, .56, .5))
    for x, z, w, h, r, k, pc, rm in W_: (put_window(b, bm, SIDE["B"](b), x, z, w, h, r, k, pc, rg, rm) if rm is not None else [p.put(bm @ SIDE["B"](b) @ Tm(x, 0, z), ue_col=1) for p in window(w, h, r, k, pc)[:1]])
    dm = M(); door(dm, None, dw - .004, 2.08, [(.10, .13, .12), (.20, .07, .05), (.16, .17, .17)][int(rg.integers(3))], "steel"); m.merge(dm, Tm(dx - dw / 2, .13, .04 if ent else .2 - .02)); m.box(dx - .75, dx + .75, -.95, .2, -.7, (0 if ent else .15), "concrete", (.6, .58, .54), b=.015); m.push(Tm(dx, 0, 2.45)); goose(m, 0, 0, 0, L=.4); m.pop()
    downpipe(m, W - .35, -.1, H + .1); downpipe(m, .25, -.1, H + .1) if W > 9 else None; hopper(m, W - .35, H + .15); meter(m, 2.35, 1.1); vent(m, W * .62, 2.9, s=.35); cable(m, [(W - .6, -.03, 3.2), (W * .5, -.03, 3.1), (2.35, -.05, 3.4)], sag=.04); cable(m, [(W * .5, -.03, 3.1), (W * .52, -.03, H - .3)])
    for x, z, w, h, *_ in W_[-2:]: rg.random() < .6 and z > 3 and aircon(m, x, z + .03)
    for x in (W * .8,): m.tube([(x, -.09, .3), (x, -.09, H + .9), ], .055, "iron", (.35, .33, .30), n=10)
    m.box(W * .66, W * .66 + .5, -.42, 0, 2.95, 3.45, "galv", (.5, .5, .5), b=.01) if b.k["trade"] in ("bakery", "SHOP", "tavern", "laundry") else None; m.pop()
def second_front(m, b, bm, S, s, T0):
    """the side of a corner building that looks at a street or the green: same brick, windows, belts and cornice as the front, a display window near the corner"""
    import copy, display as W_; D = b.D; fb = copy.copy(b); fb.W = D; fb.nb = (0, 0); X = SIDE[s](b); F0 = b.floors[0]; tn, br = BT(b), BR(b); fr = (lambda y: y) if s == "R" else (lambda y: D - y); had = getattr(b, "date", None); m.push(X); fb.id = b.id + "s"; fb.brick = br
    ops, wins = upper(m, fb, bm, S); T = topping(m, fb, S); T = max(T, T0); g, Wn = [], []; disp = b.k["trade"] in ("pharmacy", "bikes")
    if disp:
        x = fr(3.15); g.append(dict(x0=x - 1.45, x1=x + 1.45, z0=S["riser"], z1=3.0, rise=0, rev=.12)); m.push(Tm(x - 1.45, .02, 0)); [m.box(*q, "wood", S["c"], b=.006) for q in ((0, .07, .02, .10, S["riser"], 3.), (2.83, 2.9, .02, .10, S["riser"], 3.), (0, 2.9, .02, .10, S["riser"], S["riser"] + .08), (0, 2.9, .02, .10, 2.92, 3.), (0, 2.9, .02, .10, 2.45, 2.51), (1.42, 1.48, .02, .10, S["riser"], 2.5))]; m.quad((.05, .06, S["riser"] + .05), (2.85, .06, S["riser"] + .05), (2.85, .06, 2.95), (.05, .06, 2.95), "glass"); z = S["riser"]; m.box(.05, 2.85, .12, 1.15, z - .04, z, "oak", (.8, .7, .6)); inside.lamp_strip(m, .2, 2.7, .25, 2.9); W_.W[b.k["trade"]](W_.D(m, bm, .05, 2.85, z, 2.95, RG(5), 1, b)); m.quad((2.9, 1.4, 0), (0, 1.4, 0), (0, 1.4, 3.1), (2.9, 1.4, 3.1), "plaster", (.5, .47, .4)); m.quad((0, 1.4, 0), (2.9, 1.4, 0), (2.9, 1.4, 3.1), (0, 1.4, 3.1), "plaster", (.46, .44, .38)); m.quad((0, 1.4, 3.02), (2.9, 1.4, 3.02), (2.9, .12, 3.02), (0, .12, 3.02), "plaster", (.6, .58, .5)); [m.quad(*q, "plaster", (.46, .44, .38)) for q in (((0, .12, 0), (0, 1.4, 0), (0, 1.4, 3.1), (0, .12, 3.1)), ((2.9, 1.4, 0), (2.9, .12, 0), (2.9, .12, 3.1), (2.9, 1.4, 3.1)))]; m.pop(); sill(m, x, S["riser"], 2.9, br=False)
        aw = b.k["trade"] == "pharmacy" and (m.push(Tm(x - 1.7, 0, 0)), awning(m, 0, 3.4, 3.35, "stripe_green", seed=4), m.pop())
    ys = np.arange(6.6 if disp else 2.2, D - 1.6, 2.75)
    for i, y in enumerate(ys): x = fr(y); h = 1.68 if disp else 2.24; z = 1.40 if disp else .84; g.append(dict(x0=x - .56, x1=x + .56, z0=z, z1=z + h, rise=0, rev=.13)); Wn.append((x, z, 1.12, h))
    dx = fr(D - 1.2); g.append(dict(x0=dx - .5, x1=dx + .5, z0=-.6, z1=2.38, rise=0, rev=.2)); dm = M(); door(dm, None, .94, 2.3, S["pc"], "half"); m.merge(dm, Tm(dx - .47, .15, .05)); m.box(dx - .65, dx + .65, -.32, .2, -.6, .04, "granite", (.7, .7, .7), b=.012); m.box(dx - .7, dx + .7, -.45, .02, 2.75, 2.83, "metal", S["c"], b=.01); [bracket(m, dx + q * .6, 2.75, .10, .30, .40, "metal", S["c"]) for q in (-1, 1)]
    sm = [(o["x0"], o["x1"], o["z0"]) for o in ops + g[:-1]]; wall(m, 0, D, -.9, T, br, ops + g, g=.16, col=grime(b, tn, sm, T, seed=int(b.x0) + 5), rev=.13)
    for o in g[1 if disp else 0:]: x = (o["x0"] + o["x1"]) / 2; w = o["x1"] - o["x0"]; m.box(x - w / 2 - .16, x + w / 2 + .16, -.03, .10, o["z1"], o["z1"] + .28, "stone", STO, b=.01); o["z0"] > .3 and sill(m, x, o["z0"], w, br=False)
    for x, z, w, h in Wn: put_window(b, bm, X, x, z, w, h, 0, "k22" if disp else "k66", TRIM.get(S["pc"], "cream"), R(b, int(x * 10)))
    for x, z, w, h, r, k, pc, i, j in wins: put_window(b, bm, X, x, z, w, h, r, k, pc, R(b, 50 + i * 9 + j))
    m.box(0, D, -.035, .02, -.6, .42, "stone", grime_st(b), b=.012) if False else [m.box(a, e, -.035, .02, -.6, .40, "stone", np.array(STO) * .92, b=.012) for a, e in ((0, dx - .52), (dx + .52, D)) if e - a > .1]; belt(m, 0, D, F0 - .20, .20, .05); downpipe(m, fr(D - .35), -.3, b.top + .1); droppings(m, b, ops, T, RG(8)); lp = fr(5.3); m.push(Tm(lp, 0, 2.9)); goose(m, 0, 0, 0, L=.35); m.pop(); m.pop()
    if had: b.date = had
def droppings(m, b, ops, T, rg):
    """what pigeons leave: thin white runs under sills and on the ledge"""
    for o in ops:
        if rg.random() > .28: continue
        x = rg.uniform(o["x0"] - .1, o["x1"] - .1)
        for k in range(int(rg.integers(3, 8))):
            u = x + rg.normal(0, .07); l = rg.uniform(.05, .42); w = rg.uniform(.005, .014); z = o["z0"] - .10; m.quad((u - w * .4, -.0035, z - l), (u + w * .4, -.0035, z - l), (u + w, -.0035, z), (u - w, -.0035, z), "matte", np.array((.66, .66, .60)) * rg.uniform(.7, 1.05))
def patch(m, x, z, w, h):
    y = -.004; wall(m, x - w / 2, x + w / 2, z, z + h, "red2", y=y, g=.25, col=lambda P: (1.0 - .35 * fb(P, 1.2, 4))[:, None] * np.array((1.3, 1.2, 1.1)) * .75); o = dict(x0=x - w / 2, x1=x + w / 2, z0=z, z1=z + h, rise=.10); bricks_arch(m, o, "common", 2, col=(.8, .78, .75), seed=int(x * 31)); sill(m, x, z, w, "concrete", (.55, .5, .45))
def building(b):
    t = time.time(); m = M(); bm = bmat(b); rg = R(b); S = style(b); W = b.W; st = b.k["style"]; P = block.front_plan(b)
    ops, wins = upper(m, b, bm, S); T = topping(m, b, S); g0 = []
    if P:
        shopfront(m, b, bm, S); xa, xb = P[0][3], P[-1][1]; lining = dict(rmt=S["mt"], rcol=np.clip(np.array(S["c"]) * .9, 0, 1)); g0 = [dict(x0=xa, x1=xb, z0=-.6, z1=S["top"], rise=0, rev=.12, **lining)]; up = b.k.get("up")          # the opening is lined with the wood of the shopfront
        if up in ("L", "R"): x0 = .47 if up == "L" else W - 1.43; g0.append(dict(x0=x0 - .02, x1=x0 + .98, z0=-.6, z1=S["top"], rise=0, rev=.6))
        if b.id not in block.SHOPS4: inside.shop(m, b, bm, S, P)
    sm = [(o["x0"], o["x1"], o["z0"]) for o in ops]
    if hasattr(b, "date"): import special; special.text(m, str(b.k["yr"]), .26, W / 2, -.093, T - .16, "matte", (.16, .13, .10), "OldStandard-Bold.ttf", .016)
    droppings(m, b, ops, T, rg)
    if b.k.get("corner") and b.id != "bank": second_front(m, b, bm, S, b.k["corner"], T); b.k["own"] = b.k["corner"]
    if st == "wood": clap(m, b, ops + g0, T); 
    else: wall(m, 0, W, -.6, T, BR(b), ops + g0, g=.14, col=grime(b, BT(b), sm, T, seed=int(b.x0)), rev=.13)
    for x, z, w, h, r, k, pc, i, j in wins: put_window(b, bm, np.eye(4), x, z, w, h, r, k, pc, rg)
    if st == "hotel": quoins(m, 0, b.floors[0], T - .1, 1); quoins(m, W, b.floors[0], T - .1, -1)
    for x, z, w, h, r, k, pc, i, j in wins:
        q = rg.random()
        if q < .10 and st not in ("hotel", "roman"): aircon(m, x, z + .03)
        elif q < .20: pot(m, x - .2, -.02 + .03, z - .0, .055, .09, seed=int(x * 9), size=.2); pot(m, x + .15, .01, z, .06, .10, seed=int(x * 9) + 1, size=.24, col=(.5, .48, .42))
        elif q < .27 and st != "wood": flowerbox(m, x, z, w, rg)
    rear(m, b, bm, rg, T); roof(m, b, b.D, rg, b.top, T - b.top - .02)
    F = np.cumsum((0,) + tuple(b.floors)); fe = b.k.get("fire")
    if fe: pl = dict(front="F", alleyL="L", alleyR="R")[fe]; m.push(SIDE[pl](b)); fire_escape(m, W / 2 - 1.3 if fe == "front" else b.D * .45, [F[i] + .35 for i in range(1, len(b.floors))]); m.pop()
    if rg.random() < .75: downpipe(m, .13 if rg.random() < .5 else W - .13, b.floors[0] + .3, T - 1.0, col=(.35, .33, .28), shoe=False)
    cable(m, [(.3, -.02, b.floors[0] + .28), (W * .5, -.02, b.floors[0] + .25), (W - .3, -.02, b.floors[0] + .30)], sag=.03)
    finish(m, b.id, bm); print(f"T {b.id} {m.tris()} tris {time.time() - t:.1f}s", flush=True)
def quoins(m, x, z0, z1, s):
    k = 0; z = z0 + .25
    while z < z1 - .3: l = .42 if k % 2 else .27; m.box(min(x, x + s * l), max(x, x + s * l), -.028, .02, z + .003, z + 4 * C - .003, "stone", np.array(STO) * RG(k).uniform(.88, 1.06), b=.010); z += 4 * C; k += 1
def flowerbox(m, x, z, w, rg):
    m.box(x - w / 2, x + w / 2, -.27, -.08, z - .02, z + .15, "wood", np.array(PC["green"]) * 1.5, b=.006); cs = [(.62, .05, .06), (.75, .30, .45), (.80, .72, .60), (.55, .12, .35)][int(rg.integers(4))]
    for i in range(6): pot_free(m, x - w / 2 + .1 + i * (w - .2) / 5, -.175, z + .13, rg, cs)
def pot_free(m, x, y, z, rg, cs, size=.17, n=14):
    pot(m, x, y, z - .1, .03, .08, seed=int(rg.integers(9999)), size=size, n=n, leaf=(.07, .17, .035))
    for i in range(7): a, r, h = rg.random() * 6.28, rg.random() * size * .7, rg.uniform(.4, 1.15) * size; c = np.clip(np.array(cs) * rg.uniform(.8, 1.2), 0, 1); q = np.array([x + r * math.cos(a), y + r * math.sin(a), z + h]); m.add([q + .024 * np.array([math.cos(t), math.sin(t), .35 * (k % 2)]) for k, t in enumerate(np.linspace(0, 6.283, 11)[:-1])] + [q - [0, 0, .006]], [(k, (k + 1) % 10, 10) for k in range(10)], "matte", col=c)
def clap(m, b, ops, T):
    """wooden boards, each a real wedge"""
    c = np.array(BT(b)); h = .115; W = b.W; z = b.floors[0]; rg = RG(3); wall(m, 0, W, -.6, T, "wood", ops, y=.012, g=.5, col=lambda P: np.tile(c * .5, (len(P), 1)), rev=.1)
    while z < T - .02:
        xs = [0.]; 
        for o in sorted([o for o in ops if o["z0"] < z + h * .6 and o["z1"] > z + .02], key=lambda o: o["x0"]): xs += [o["x0"] - .0, o["x1"] + .0]
        xs.append(W)
        for a, e in zip(xs[::2], xs[1::2]):
            if e - a < .05: continue
            f = lambda P: c * (1 - .30 * (fb(P, 1.4, 5) - .3) - .15 * (vn(P * [6, 1, 40], 1, 2)))[:, None]; m.quad((a, -.022, z), (e, -.022, z), (e, -.004, z + h + .02), (a, -.004, z + h + .02), "wood", col=f, n=(max(1, int((e - a) / .4)), 1), uv=(z * 3.7, a, z * 3.7 + h, e) if False else None); m.quad((a, .012, z), (e, .012, z), (e, -.022, z), (a, -.022, z), "wood", c * .6)
        z += h
    for x in (0, W): m.box(x - (.0 if x == 0 else .14), x + (.14 if x == 0 else 0), -.04, .02, b.floors[0], T, "wood", np.array(PC["white"]), b=.005)
if __name__ == "__main__":
    av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; out = next((a[4:] for a in av if a.startswith("out=")), "TOWN"); ids = [a for a in av if "=" not in a]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; area(out)
    import special, square, places; special.X.update(festoon=square.festoon, green=square.green, pavement=square.pavement, station=places.station, chapel=places.chapel, house2=places.house2, carpark=places.carpark, alleys=places.alleys)
    for b in block.LIST:
        if ids and ids != ["all"] and b.id not in ids: continue
        if not ids and b.id in HERO: continue                                      # stands in hero/store.py, area HS_TOWN, or hero/house.py, areas HS_B1 ...
        (special.F[b.id] if b.id in special.F else building)(b)
    [f() for n, f in special.X.items() if (not ids and n not in HERO) or n in ids or ids == ["all"]]
    if not ids:
        import atlas; atlas.run(); places.footprints(); json.dump(dict(things=square.INTER), open(RT + f"/world/interact/{out}.json", "w"), indent=1); FRONTS += [dict(id=k, **v) for k, v in special.EX.items()]; FRONTS += [f for f in json.load(open(RT + "/world/src/TOWN/fronts.json")) if f["id"] in HERO and f["id"] not in {q["id"] for q in FRONTS}]
        json.dump(FRONTS, open(RT + "/world/src/TOWN/fronts.json", "w"), indent=1); os.makedirs(RT + "/world/lights", exist_ok=True); json.dump(dict(lights=LAMPS), open(RT + f"/world/lights/{out}.json", "w")); json.dump(dict(doors=DOORS), open(RT + f"/world/doors/{out}.json", "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=RT + f"/world/blend/{out}.blend", compress=False); print(f"T saved {out} objects {len(bpy.data.objects)} meshes {len(bpy.data.meshes)} lamps {len(LAMPS)} {time.time() - T0:.0f}s")
    lk = next((a[5:] for a in av if a.startswith("look=")), None)
    if lk: sys.argv = ["x", "--", RT + "/world/src/TOWN/cams.json"] + lk.split(",") + [a for a in av if "=" in a and a[:2] in ("w=", "s=", "ev", "pr")]; exec(compile(open(RT + "/world/src/TOWN/look.py").read(), "look.py", "exec"))
