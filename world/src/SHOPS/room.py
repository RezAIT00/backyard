"""Parts every shop needs: room shell, partition with doorway, window display board, shelves, books, lamps, small cards. All in the shop's u,v,w frame"""
from kit import *; import kit, mats
from mats import m, atlas, dye
def grid(b, p0, du, dv, nu, nv, n, mat, uv0=(0, 0), swap=False, hole=(), col=None):
    """flat subdivided wall or floor, so that dirt can follow the corners. hole: list of (a0,b0,a1,b1) in metres left open"""
    p0, du, dv, n = (np.array(q, float) for q in (p0, du, dv, n)); lu, lv = np.linalg.norm(du), np.linalg.norm(dv); us = sorted(set([lu * i / nu for i in range(nu + 1)] + [h[k] for h in hole for k in (0, 2)])); vs = sorted(set([lv * i / nv for i in range(nv + 1)] + [h[k] for h in hole for k in (1, 3)])); eu, ev = du / lu, dv / lv; P = [p0 + eu * a + ev * c for c in vs for a in us]; W = len(us); f, U = [], []; flip = np.dot(np.cross(du, dv), n) < 0
    for j in range(len(vs) - 1):
        for i in range(W - 1):
            ca, cb = (us[i] + us[i + 1]) / 2, (vs[j] + vs[j + 1]) / 2
            if any(h[0] < ca < h[2] and h[1] < cb < h[3] for h in hole) or us[i + 1] - us[i] < 1e-6 or vs[j + 1] - vs[j] < 1e-6: continue
            q = [j * W + i, j * W + i + 1, (j + 1) * W + i + 1, (j + 1) * W + i]; t = [(us[i], vs[j]), (us[i + 1], vs[j]), (us[i + 1], vs[j + 1]), (us[i], vs[j + 1])]
            if flip: q, t = q[::-1], t[::-1]
            f.append(tuple(q)); U += [((y + uv0[1], x + uv0[0]) if swap else (x + uv0[0], y + uv0[1])) for x, y in t]
    C = np.ones((len(f) * 4, 3))
    if col is not None: Q = np.array(P)[[i for q in f for i in q]]; k = col(Q); C = k[:, None] * C if k.ndim == 1 else k
    b.raw(P, f, np.tile(n, (len(f) * 4, 1)), U, mat, C)
def grime(S, k=.28, floor=True):
    """darkening towards corners, floor edges and ceiling, uneven"""
    def f(P):
        d = np.minimum.reduce([P[:, 0] - S.u0, S.u1 - P[:, 0], P[:, 1] - S.v0, S.v1 - P[:, 1]]); d = np.where(np.abs(d) < .05, 9, d); h = np.minimum(P[:, 2], S.H - P[:, 2]); h = np.where(np.abs(h) < .02, 9, h); e = np.minimum(np.abs(d), np.abs(h)); return 1 - k * np.exp(-e / .20) * (.35 + .7 * noise(P, 1.1)) - .07 * noise(P, .45, 3)
    return f
SKIRT = [(0, 0), (.022, 0), (.022, .13), (.016, .145), (.016, .155), (.006, .17), (0, .17)]
CORN = [(0, -.13), (.012, -.13), (.018, -.11), (.045, -.085), (.075, -.05), (.085, -.02), (.1, -.018), (.1, 0), (0, 0)]
DADO = [(0, 0), (.018, .004), (.03, .018), (.034, .03), (.022, .04), (.022, .05), (0, .055)]
def shell(S, floor, wall, ceil, trim, right=None, back=None, left=None, front=None, dado=None, dado_h=1.05, dado_mat=None, rug=None, swap=False, vr=None, wall_col=None):
    """floor, ceiling, four inside faces with holes for the rear window and the back door, skirting, cornice, optional panelling up to dado_h. vr = where the public room ends (partition), only for skirting"""
    u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; g = grime(S); b = B(); du, dv = u1 - u0, v1 - v0
    grid(b, (u0, v0, 0), (du, 0, 0), (0, dv, 0), 24, 40, (0, 0, 1), m(floor), swap=swap, col=lambda P: 1 - .32 * np.exp(-np.minimum(np.minimum(P[:, 0] - u0, u1 - P[:, 0]), np.minimum(P[:, 1] - v0, v1 - P[:, 1])) / .3) - .12 * noise(P, .6))
    S.add(b, S.A + "_floor_" + floor, col=1); b = B(); grid(b, (u0, v0, H), (du, 0, 0), (0, dv, 0), 14, 24, (0, 0, -1), m(ceil), col=g); S.add(b, S.A + "_ceiling", col=1)
    b = B(); rw = S.J.get("rear_window"); hole = [(rw["u"] - rw["width"] / 2 - u0, rw["sill"], rw["u"] + rw["width"] / 2 - u0, rw["head"])] if rw else []
    grid(b, (u0, v0, 0), (0, dv, 0), (0, 0, H), 40, 14, (1, 0, 0), m(left or wall), col=g); grid(b, (u1, v0, 0), (0, dv, 0), (0, 0, H), 40, 14, (-1, 0, 0), m(right or wall), col=g); grid(b, (u0, v1, 0), (du, 0, 0), (0, 0, H), 24, 14, (0, -1, 0), m(back or wall), hole=hole, col=g)
    f = S.J["front"]; gl = [q for q in f["line"] if q["kind"] != "pier"]; a, z = gl[0]["a"][0], gl[-1]["b"][0]; fr = m(front or wall)
    grid(b, (u0, v0, 0), (a - u0, 0, 0), (0, 0, H), 2, 14, (0, 1, 0), fr, col=g); grid(b, (z, v0, 0), (u1 - z, 0, 0), (0, 0, H), 2, 14, (0, 1, 0), fr, col=g); top = f["transom"][1] + .06; grid(b, (a, v0, top), (z - a, 0, 0), (0, 0, H - top), 24, 2, (0, 1, 0), fr, col=g)
    d0 = S.J["door"]["center_uv"]; pol = [(gl[1]["a"][0], v0), (gl[1]["b"][0], d0[1] + .08), (gl[3]["a"][0], d0[1] + .08), (gl[3]["b"][0], v0)]      # bulkhead over the splayed entrance
    for p, q in zip(pol, pol[1:]): e = np.array([q[0] - p[0], q[1] - p[1], 0.]); grid(b, (*p, top), e, (0, 0, H - top), max(2, int(np.linalg.norm(e) / .4)), 2, (-e[1], e[0], 0), fr, col=g)
    b.prism(pol, .02, m(trim), loc=(0, 0, top - .02)); S.add(b, S.A + "_walls_plaster", col=1); b = B(); ve = vr or v1
    if rw:      # deep reveal and sill
        x0, x1, s0, s1 = rw["u"] - rw["width"] / 2, rw["u"] + rw["width"] / 2, rw["sill"], rw["head"]; b.box((rw["width"] + .16, .30, .035), (rw["u"], v1 + .05, s0 - .0175), m(trim), b=.006); [b.box((.09, .025, s1 - s0 + .09), (x, v1 - .0125, (s0 + s1) / 2 + .045), m(trim)) for x in (x0 - .045, x1 + .045)]; b.box((x1 - x0, .025, .09), (rw["u"], v1 - .0125, s1 + .045), m(trim)); [b.box((.02, .24, s1 - s0), (x, v1 + .12, (s0 + s1) / 2), m(trim), b=.002) for x in (x0 + .01, x1 - .01)]; b.box((x1 - x0, .24, .02), (rw["u"], v1 + .12, s1 - .01), m(trim), b=.002)
    runs = [[(u0, ve), (u0, v0)], [(u1, v0), (u1, ve)]]
    for r_ in runs: b.sweep(SKIRT, r_[::-1] if False else r_, m(trim))
    with b.at((0, 0, H)): b.sweep(CORN, [(u0, v1), (u0, v0), (u1, v0), (u1, v1)], m(ceil), closed=True)
    if dado:
        for r_ in runs:
            (xa, ya), (xb, yb) = r_; L = abs(yb - ya); x = xa; sg = 1 if x == u0 else -1; n = int(L / .105)
            for i in range(n): y = min(ya, yb) + (i + .5) * L / n; b.box((.012, L / n - .0015, dado_h - .16), (x + sg * .006, y, .16 + (dado_h - .16) / 2), m(dado_mat or trim), b=.0035, edge=.62, jit=.05)
        with b.at((0, 0, dado_h)): [b.sweep(DADO, r_, m(trim)) for r_ in runs]
    shade(b, lambda P: 1 - .3 * np.clip(1 - P[:, 2] / .25, 0, 1) * (.4 + .8 * noise(P, 2.)) - .06 * noise(P, .8, 2)); S.add(b, S.A + "_trim")
    return S
def partition(S, p0, p1, wall, trim, door=None, t=.1, dh=2.15, back=None, dado=None, dado_h=1.05, window=None, top=None, trim2=None):
    """wall from p0 to p1 (u,v). Its front is on the right hand side when walking from p0 to p1. door=(from, to) in metres along the wall, window = hatch (from, w0, to, w1)"""
    b = B(); H = top or S.H; g = grime(S); hole = ([(door[0], 0, door[1], dh)] if door else []) + ([window] if window else []); L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); an = math.degrees(math.atan2(p1[1] - p0[1], p1[0] - p0[0])); trim2 = trim2 or trim
    with b.at((*p0, 0), an):
        grid(b, (0, 0, 0), (L, 0, 0), (0, 0, H), int(L / .5) + 1, 12, (0, -1, 0), m(wall), hole=hole); grid(b, (0, t, 0), (L, 0, 0), (0, 0, H), int(L / .5) + 1, 12, (0, 1, 0), m(back or wall), hole=hole); [grid(b, (x, 0, 0), (0, t, 0), (0, 0, H), 1, 12, (sg, 0, 0), m(wall)) for x, sg in ((0, -1), (L, 1))]; shade(b, g)
        if top: b.box((L + .04, t + .04, .03), (L / 2, t / 2, H + .015), m(trim))
        for x0, w0, x1, w1 in hole:
            for x in (x0, x1): b.box((.02, t + .03, w1 - w0), (x + (.01 if x == x0 else -.01), t / 2, (w0 + w1) / 2), m(trim), b=.003)
            b.box((x1 - x0, t + .03, .02), ((x0 + x1) / 2, t / 2, w1 - .01), m(trim), b=.003)
            for y in (-.012, t + .012): [b.box((.085, .024, w1 - w0 + .085), (x, y, (w0 + w1) / 2 + .0425), m(trim), b=.006) for x in (x0 - .0425, x1 + .0425)]; b.box((x1 - x0, .024, .085), ((x0 + x1) / 2, y, w1 + .0425), m(trim), b=.006)
            if w0: b.box((x1 - x0 + .2, t + .2, .035), ((x0 + x1) / 2, t / 2, w0 - .0175), m(trim), b=.006)
        for p, q in ([(0, L)] if not door else [(0, door[0] - .085), (door[1] + .085, L)]):
            if q - p < .06: continue
            b.sweep(SKIRT, [(p, 0), (q, 0)], m(trim)); b.sweep(SKIRT, [(q, t), (p, t)], m(trim2))
            if dado:
                n = max(1, int((q - p) / .105)); [b.box(((q - p) / n - .0015, .012, dado_h - .16), (p + (i + .5) * (q - p) / n, -.006, .16 + (dado_h - .16) / 2), m(dado), b=.0035, edge=.62, jit=.05) for i in range(n)]
                with b.at((0, 0, dado_h)): b.sweep(DADO, [(p, 0), (q, 0)], m(trim))
        if not top:
            with b.at((0, 0, H)): b.sweep(CORN, [(0, 0), (L, 0)], m("ceiling"))
    S.n += 1; S.add(b, f"{S.A}_partition{S.n}_plaster", col=1)
def window_board(S, side, depth=.95, mat="oak", trim="paint_cream", back=0):
    """display floor behind the glass, left or right of the door, with a front edge into the room. Returns (polygon, board height)"""
    f = S.J["front"]["line"]; w = S.J["front"]["stall_riser"]; dv = S.J["door"]["center_uv"][1]; g = [q for q in f if q["kind"] == "glass"]; q = g[0:2] if side == "l" else g[2:4]; sg = 1 if side == "l" else -1
    if side == "l": x0 = S.u0; (x1, y1), (x2, y2) = q[1]["a"], q[1]["b"]
    else: x0 = S.u1; (x2, y2), (x1, y1) = q[0]["a"], q[0]["b"]
    t = (depth - .06 - y1) / (y2 - y1); xs = x1 + (x2 - x1) * min(1, t); y0 = .19; pol = [(x0, y0), (x1 - sg * .06, y0), (xs - sg * .07, depth), (x0, depth)]; b = B(); b.prism(pol, .028, m(mat), loc=(0, 0, w - .028), b=.004); a, z = sorted((x0, xs - sg * .07)); b.box((z - a, .02, w - .03), ((a + z) / 2, depth - .035, (w - .03) / 2), m(trim), b=.003); n = max(2, round((z - a) / .8)); [b.box((.07, .012, w - .16), (a + (z - a) * i / n, depth - .02, (w - .03) / 2), m(trim), b=.003) for i in range(n + 1)]; [b.box((z - a, .012, .07), ((a + z) / 2, depth - .02, h), m(trim), b=.003) for h in (.06, w - .07)]; S.add(b, f"{S.A}_window_board_{side}_wood"); S.solid((a, .15, 0), (z, depth, w)); return pol, w
def shelf(b, w, d, h, n, mat, t=.022, back=True, plinth=.08, top=True, edge=True, nose=None, backmat=None, gaps=None, side=None):
    """bookcase standing on 0,0,0 (middle of its back edge at v=0, opening towards -v). Returns the heights of the shelf tops"""
    T = m(mat); P = side or T
    for x in (-w / 2 + t / 2, w / 2 - t / 2): b.box((t, d, h), (x, -d / 2, h / 2), P, b=.002)
    zs = [plinth + i * (h - plinth - t) / n for i in range(n)] if gaps is None else gaps
    for z in zs: b.box((w - 2 * t, d - .012, t), (0, -d / 2 + .003, z + t / 2), T, b=.0025)
    if top: b.box((w + .04, d + .025, .03), (0, -d / 2 - .006, h + .015), T, b=.006)
    b.box((w - 2 * t, .012, plinth), (0, -d + .035, plinth / 2), T, b=.001)
    if back: b.box((w - 2 * t, .008, h - plinth), (0, -.004, plinth + (h - plinth) / 2), m(backmat) if backmat else T, b=.0005, grain="z", col=(.7, .7, .7))
    return [z + t for z in zs]
class Books:
    """rows of real books with spines from the SPINES sheets, every shelf different"""
    def __init__(s, seed=1):
        s.r = random.Random(seed); s.sh = [atlas("SPINES0"), atlas("SPINES1")]; s.k = [(i, k, v) for i, a in enumerate(s.sh) for k, v in a[1].items()]; s.bag = []; s.cv = atlas("COVERS"); s.seq = {(i, k): (j) for j, (i, k, v) in enumerate(s.k)}
    def pick(s, ok=lambda v: True):
        for _ in range(60):
            if not s.bag: s.bag = list(range(len(s.k))); s.r.shuffle(s.bag)
            i = s.bag.pop()
            if ok(s.k[i][2]): return s.k[i]
        return s.k[i]
    def book(s, b, kv, X=None, d=None, front=None, lod=False):
        """book standing on 0,0,0 with its spine towards -v and its left cover at x=0. front: name of a cover picture on the right side (seen from the front it then faces +x)"""
        i, k, v = kv; T, H = v[4], v[5]; st = v[7]; mt = s.sh[i][0] if i < 2 else s.cv[0]; D = d or H * s.r.uniform(.66, .74); cov = m("bookcloth") if st in ("cloth", "leather") else m("bookcard"); c = np.array(v[6]) * .9; hard = st != "paper" and st != "band"; e = .0028 if hard else .0004; ov = .0035 if hard else 0.; q = b.at() if X is None else None; T0 = s_stack(b, X)
        # spine: slightly round, 4 strips
        n = 3; bl = min(.006, T * .22) if hard else .0015; P, N, U = [], [], []
        for a in range(n + 1): t = a / n; x = T * t; y = -bl * math.sin(math.pi * t); nx = -math.cos(math.pi * t) * (.5 if hard else .15); P += [(x, y, 0), (x, y, H)]; l = math.hypot(nx, 1); N.append((nx / l, -1 / l, 0)); U.append(v[0] + (v[2] - v[0]) * t)
        f = [(2 * a, 2 * a + 2, 2 * a + 3, 2 * a + 1) for a in range(n)]; b.raw(P, f, [N[z] for a in range(n) for z in (a, a + 1, a + 1, a)], [w for a in range(n) for w in ((U[a], v[1]), (U[a + 1], v[1]), (U[a + 1], v[3]), (U[a], v[3]))], mt)
        o = s.r.uniform(0, 3)
        def quad(p, nn, mm, uv, col): b.raw(p, [(0, 1, 2, 3)], [nn] * 4, uv, mm, col)
        for sg, x in ((-1, 0.), (1, T)):      # covers
            ps = [(x, 0, 0), (x, D, 0), (x, D, H), (x, 0, H)] if sg > 0 else [(x, D, 0), (x, 0, 0), (x, 0, H), (x, D, H)]
            if front and sg > 0: r_ = s.cv[1][front]; quad(ps, (1, 0, 0), s.cv[0], [(r_[0], r_[1]), (r_[2], r_[1]), (r_[2], r_[3]), (r_[0], r_[3])], (1, 1, 1))
            else: quad(ps, (sg, 0, 0), cov, [(o, o), (o + D, o), (o + D, o + H), (o, o + H)], c)
        for z, nz in ((H, 1), (0, -1)):      # top and bottom: boards and the page block between them, set in a little
            zz = z - nz * ov; pg = [(e, 0, zz), (T - e, 0, zz), (T - e, D - ov, zz), (e, D - ov, zz)]; quad(pg if nz > 0 else pg[::-1], (0, 0, nz), m("pages"), [(p[1] + o, p[0]) for p in (pg if nz > 0 else pg[::-1])], (1, 1, 1) if nz > 0 else (.8, .8, .8))
            if hard:
                for x0, x1 in ((0, e), (T - e, T)): bd = [(x0, 0, z), (x1, 0, z), (x1, D, z), (x0, D, z)]; quad(bd if nz > 0 else bd[::-1], (0, 0, nz), cov, [(p[1], p[0]) for p in (bd if nz > 0 else bd[::-1])], c * .8)
        y = D - ov; pg = [(T - e, y, 0), (e, y, 0), (e, y, H), (T - e, y, H)]; quad(pg, (0, 1, 0), m("pages"), [(p[2] + o, p[0]) for p in pg], (1, 1, 1)); b.T.pop()
        return T
    def row(s, b, x0, x1, y, z, hmax, deep=.0, full=.97, ok=None, face=0, sag=0.):
        """fills a shelf from x0 to x1, spines at y (towards -v), standing on z. Some books lean, some lie on top, some gaps"""
        r = s.r; x = x0 + r.uniform(0, .004); ok = ok or (lambda v: v[5] < hmax - .008); end = x0 + (x1 - x0) * full; cnt = 0
        while True:
            i, k, v = kv = s.pick(ok)
            if x + v[4] > end: break
            if k.startswith("set") and r.random() < .75: continue
            if k.startswith("set"):      # keep the set together
                b0 = k.split("_")[0]; g = [q for q in s.k if q[0] == i and q[1].split("_")[0] == b0]
                if x + sum(q[2][4] for q in g) < end:
                    for q in g: s.book(b, q, mat4((x, y + .004, z))); x += q[2][4] + .0006; cnt += 1
                    continue
            u = r.random()
            if u < .035 and x + .2 < end and hmax > .2:      # a lying pile fills a gap
                zz = z; q0 = None; wmax = 0
                for _ in range(r.randint(2, 6)):
                    q = s.pick(lambda v: v[5] < .235)
                    if zz + q[2][4] > z + hmax - .02: break
                    s.book(b, q, mat4((x + q[2][5] + r.uniform(0, .008), y + r.uniform(0, .015), zz)) @ mat4(rot=(0, -90, 0)), d=q[2][5] * .68); zz += q[2][4] + .0004; wmax = max(wmax, q[2][5]); cnt += 1
                x += wmax + .012; continue
            if u < .055 and x + v[4] + .07 < end: a = r.uniform(7, 15); h = v[5]; s.book(b, kv, mat4((x + math.sin(math.radians(a)) * h, y + .005, z)) @ mat4(rot=(0, -a, 0))); x += v[4] / math.cos(math.radians(a)) + math.sin(math.radians(a)) * h + .001; cnt += 1; continue
            s.book(b, kv, mat4((x, y + abs(r.gauss(0, .006)), z + .0003), r.gauss(0, .5))); x += v[4] + r.uniform(.0003, .0016); cnt += 1
        # books lying across the top of the row
        if hmax > .27 and r.random() < .35:
            xx = r.uniform(x0, max(x0 + .01, end - .3)); zz = z + .236
            for _ in range(r.randint(1, 3)):
                q = s.pick(lambda v: v[5] < .235 and v[4] < .03)
                if zz + q[2][4] > z + hmax - .01: break
                s.book(b, q, mat4((xx + q[2][5], y + .01, zz)) @ mat4(rot=(0, -90, 0)), d=q[2][5] * .68); zz += q[2][4]; cnt += 1
        return cnt
    def pile(s, b, loc, n, rot=0, top=None, spread=6):
        """floor or table pile, spines towards -v. The top book shows a cover"""
        z = 0; L = sorted([s.pick(lambda v: v[5] > .17) for _ in range(n)], key=lambda q: -q[2][5] + s.r.uniform(-.05, .05))
        with b.at(loc, rot):
            for j, q in enumerate(L): a = s.r.gauss(0, spread); s.book(b, q, mat4((q[2][5] / 2, -.07 + s.r.gauss(0, .008), z), a) @ mat4(rot=(0, -90, 0)), d=q[2][5] * .68, front=None); z += q[2][4] + .0005
            if top: v = s.cv[1]["s" + top[1:]]; s.book(b, (2, "s", v), mat4((-.105 + .0, -.07, z + v[4]), s.r.gauss(0, spread)) @ mat4(rot=(0, 90, 0)), d=.15, front=top); z += v[4]
        return z
    def show(s, b, loc, rot, name, tilt=12):
        """one book with its cover towards -v, leaning back"""
        v = s.cv[1]["s" + name[1:]]; X = mat4(loc, rot) @ mat4(rot=(-tilt, 0, 0)) @ mat4((-.075, v[4], 0), -90); s.book(b, (2, "s", v), X @ mat4((0, 0, 0)), d=.15, front=name)
def s_stack(b, X): b.T.append(b.T[-1] @ np4(X) if X is not None else b.T[-1].copy()); return b
def picture(b, sheet, key, w=None, h=None, loc=(0, 0, 0), rot=0, curl=0., t=.0005, col=(1, 1, 1), glow=0, back="card"):
    """a card, label or poster of a picture sheet, facing -v. Give w or h"""
    q, R_ = atlas(sheet, glow=glow); v = R_[key]; a = v[4]; w = w or h * a; h = h or w / a; b.card(w, h, loc, q, rot, tuple(v[:4]), t, col, curl, back=m(back)); return w, h
def pendant(S, b, u, v, w, H, shade="enamel_green", r=.17, kind="dome", bulb=True):
    """hanging lamp: cord, cap, shade, bulb. w = height of the lower rim"""
    b.tube([(u, v, H), (u, v, w + .21)], .0035, m("rubber"), seg=6); b.cyl(.045, .025, (u, v, H - .025), m("brass"))
    if kind == "dome": pr = [(.0, .20), (.022, .20), (.024, .17), (.04, .155), (.075, .14), (.12, .10), (.155, .05), (r, .0)]
    elif kind == "cone": pr = [(0, .2), (.03, .2), (.034, .16), (r * .5, .1), (r, 0)]
    else: pr = [(0, .16), (.03, .16), (.032, .13), (r * .75, .118), (r * .97, .06), (r, 0)]
    b.lathe(pr[::-1], m(shade), (u, v, w), seg=36, sharp=60); b.lathe([(x - .0015 if x > .01 else 0, z - .002) for x, z in pr], m("enamel_white"), (u, v, w), seg=36, sharp=60); b.lathe([(r - .002, 0), (r + .002, -.003), (r + .003, .003), (r, .004)], m(shade), (u, v, w), seg=36)
    b.cyl(.017, .05, (u, v, w + .12), m("brass"))
    if bulb: b.lathe([(0, -.0), (.017, .004), (.029, .02), (.03, .035), (.022, .056), (.014, .075), (.012, .08)], m("bulb"), (u, v, w + .035), seg=16)
