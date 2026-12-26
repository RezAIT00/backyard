"""House = walls, rooms, porch and roof put together. kinds.py says what each house looks like."""
import sys, zlib; sys.path.insert(0, r"C:/Backyard/world")
import plan, lots
from roofs import *
def HOSE(m, h, M, x, z):
    """coiled hose on its hook, on a board in front of the siding (the model is centred: its back plate lies at y + .126)"""
    m.bx(x - .062, x + .068, -.045, .01, z + .245, z + .500, "smooth", h.trim, .004); h.inst.append(("hose", M @ trans(x, -.1712, z)))
MASON = ("brick", "brick_old", "brick_buff", "brick_dark", "stucco")
ROOMC = [(.74, .70, .60), (.62, .66, .60), (.70, .62, .50), (.60, .64, .70), (.78, .75, .70), (.66, .56, .50), (.74, .66, .44), (.55, .60, .56)]
def bays(L, n, z, w, H, skip=(), xs=None, **k): return [op(x, z, w, H, **k) for i, x in enumerate(xs if xs else [L * (i + .5) / n for i in range(n)]) if i not in skip]
def self_fit(h, o, L):
    """windows close together or at the corner get narrower casings, sills and shutters, so nothing overlaps"""
    w = sorted([q for q in o if q["t"] in ("win", "door")], key=lambda q: q["x0"])
    for q in w:
        c = q.get("cw", h.cw); same = [p for p in w if p is not q and p["z0"] < q["z1"] and p["z1"] > q["z0"]]; gap = min([p["x0"] - q["x1"] for p in same if p["x0"] >= q["x1"]] + [q["x0"] - p["x1"] for p in same if p["x1"] <= q["x0"]] + [99])
        if q["t"] == "win" and gap < 2 * c + .08: q["cw"] = max(.03, min(c, gap / 2 - .012)); q["so"] = min(1., max(.02, gap / 2 - q["cw"] - .002) / .035)
        if q.get("shut"): q["shutw"] = max(.2, min((gap - 2 * q.get("cw", h.cw) - .09) / 2, min(q["x0"], L - q["x1"]) - q.get("cw", h.cw) - .13))
class House:
    def __init__(h, l):
        h.l = l; h.id = l["id"]; s = zlib.crc32(l["id"].encode()) % 99991; h.rng = random.Random(s); h.B, h.W, h.R = MB(s + 1), MB(s + 2), MB(s + 3); h.G = MB(s + 4); r = h.rng; h.wallc, h.trim, h.roofc = l["wall"], l["trim"], l["roof"]; h.roofk = l.get("roofk", "arch"); h.sashc = l.get("sash", tone(h.trim, .98)); h.gutc = l.get("gut", h.trim); h.doorc = l.get("door") or DOORC[s % len(DOORC)]; h.accent = l.get("acc", (.05, .06, .06)); h.shutk = l.get("shutk", r.choice(("louvre", "panel"))); h.recess, h.cw, h.head, h.lites = 0., .10, l.get("head", "cap"), l.get("lites", "6/6"); h.curt = l.get("curt", ["curtain", "curtain", "shade", "blind", "blindup", "sheer", "drape", "none"]); h.curc = CURT[s // 7 % len(CURT)]; h.sillc = (.62, .30, .22); h.stonesill = None; h.maskey = "brick_red"; h.chim = l.get("chim", ("brick_old", (.92, .86, .80)))
        h.sills, h.boxes, h.text, h.inst, h.plants, h.wet = [], [], [], [], [], []; h.z0 = float(plan.z(l["x"], l["y"])); h.fl = l.get("fl", .48); h.nr = l.get("no"); h.foundm = l.get("found", ("concrete", (.70, .68, .64)))
    def gz(h, x, y): X, Y = lots.world(h.l, x, y); g = plan.z(X, Y); return (g if np.ndim(g) == 0 else g) - h.z0
    def zg(h, M, x, y): p = M @ A(x, y, 0, 1); return float(h.gz(p[0], p[1]))
    def style(h, st, col=None):
        """masonry or wood details for the following walls"""
        if st in MASON: h.recess, h.maskey = .07, BRICKS.get(st, st)
        else: h.recess = 0.
    def found(h, r, zt, m=None, ops={}, skip="", bands=()):
        """foundation under the walls. Same brick above and below: it runs through to the ground, no board across it. Other masonry above: a stone ledge. Wood above: a painted board"""
        m = m or h.B; mt, c = h.foundm; bd = bands if isinstance(bands, dict) else {"*": bands}
        for k in "SENW":
            if k in skip: continue
            M, L = face(r, k)
            with m.at(M=M):
                o = ops.get(k, []); b = bd.get(k, bd.get("*")) or [(0, "", None)]; st = b[0][1]
                if st in MASON and BRICKS.get(st, st) == mt: flat(m, [(0, zt), (L, zt)], -1.3, zt, o, 0, mt, b[0][2], .16, uv0={"S": 0, "E": r[1] - r[0], "N": 0, "W": .5}[k])
                else: flat(m, [(0, zt), (L, zt)], -1.3, zt, o, .015, mt, c, .45, uv0=r[0] * 1.3); m.bx(0, L, -.022, .015, zt - .10, zt + .015, "concrete" if st in MASON else "smooth", (.74, .71, .65) if st in MASON else h.trim, .005)
                for q in o: m.bx(q["x0"], q["x1"], .10, .12, q["z0"], q["z1"], "dark", (.05, .05, .05), 0); sash(m, q["x0"], q["x1"], q["z0"], q["z1"], .05, (.55, .54, .50), 2, 1, .035, .035, .035)
    def walls(h, r, z0, ze, bands, ops={}, prof={}, skip="", corner=True, m=None, cc=None):
        """bands list or dict per face. ops / prof per face S E N W"""
        m = m or h.W; bd = bands if isinstance(bands, dict) else {"*": bands}
        for k in "SENW":
            if k in skip: continue
            M, L = face(r, k); b = bd.get(k, bd.get("*")); o = ops.get(k, []); p = prof.get(k) or [(0, ze), (L, ze)]; h.style(b[0][1], b[0][2]); keep = h.wallc; h.wallc = b[0][2]
            with m.at(M=M):
                self_fit(h, o, L); wall(m, p, z0, o, b, uv0={"S": 0, "E": r[1] - r[0], "N": 0, "W": .5}[k]); mas = b[0][1] in MASON; c = cc or h.trim
                if corner and not mas: zz = p[0][1], p[-1][1]; m.boxes([(-.029, .09, -.030, .0, z0 - .02, zz[0] - .02), (L - .09, L + .029, -.030, .0, z0 - .02, zz[1] - .02)], "smooth", c, .005, "z")
                for q in o: {"win": window, "door": door, "garage": garage}.get(q["t"], lambda *a: None)(m if q["t"] == "win" else h.B if m is h.W else m, q, h) if q["t"] == "win" else None
            with h.B.at(M=M):
                for q in o:
                    if q["t"] == "door": door(h.B, q, h)
                    elif q["t"] == "garage": garage(h.B, q, h)
                flat(h.B, p, z0, 99, o, .03, "dark", (.1, .09, .08), 6)          # solid, simple wall for collision and light
            h.wallc = keep
        h.recess = 0.
    def rooms(h, r, zf, zc, ops={}, kinds=None, skip="", one=False):
        """furnished shells behind the windows: a front and a back band, partitions away from the windows"""
        m, g = h.W, h.rng; I = .17; x0, x1, y0, y1 = r[0] + I, r[1] - I, r[2] + I, r[3] - I; D = y1 - y0; W = x1 - x0; bands = [(y0, y1, "SN")] if D < 5.2 or one else [(y0, y0 + min(4.6, D * .52), "S"), (y0 + min(4.6, D * .52) + .1, y1, "N")]
        for bi, (c, d, f) in enumerate(bands):
            occ = [(q["x0"] + r[0] if k == "S" else r[1] - q["x1"], q["x1"] + r[0] if k == "S" else r[1] - q["x0"]) for k in f for q in ops.get(k, []) if q["z0"] < zc and q["z1"] > zf]; n = max(1, round(W / 4.3)); cut = [x0]
            for i in range(1, n):
                t = x0 + W * i / n; cand = [x for x in np.arange(cut[-1] + 1.8, x1 - 1.7, .1) if not any(a - .14 < x < b + .14 for a, b in occ)]
                if cand: cut.append(min(cand, key=lambda x: abs(x - t)))
            cut.append(x1)
            for i, (a, b) in enumerate(zip(cut, cut[1:])):
                a, b = a + (.05 if i else 0), b - (.05 if i < len(cut) - 2 else 0); col = g.choice(ROOMC); ext = {"S": c == y0, "N": d == y1, "W": a == x0, "E": b == x1}; fc = g.choice([(.55, .36, .20), (.42, .26, .14), (.66, .48, .30)]); carpet = g.random() < .35 and zf > 2
                m.quads([[(a, c, zf), (b, c, zf), (b, d, zf), (a, d, zf)]], "cloth" if carpet else "floorwood", (.50, .46, .40) if carpet else fc, out=(0, 0, 1)); m.quads([[(a, c, zc), (b, c, zc), (b, d, zc), (a, d, zc)]], "plaster", (.80, .79, .76), out=(0, 0, -1))
                for k in "SENW":
                    M, L = face(r, k)
                    if ext[k]:
                        s0, s1 = {"S": (a - r[0], b - r[0]), "N": (r[1] - b, r[1] - a), "E": (c - r[2], d - r[2]), "W": (r[3] - d, r[3] - c)}[k]
                        with m.at(M=M): flat(m, [(s0, zc), (s1, zc)], zf, zc, [q for q in ops.get(k, [])], I, "plaster", col, 2.5, out=(0, 1, 0)); m.bx(s0, s1, I, I + .016, zf, zf + .12, "smooth", (.78, .77, .73), .003)
                    else:
                        P = {"S": [(a, c), (b, c)], "N": [(b, d), (a, d)], "E": [(b, c), (b, d)], "W": [(a, d), (a, c)]}[k]; o = {"S": (0, 1, 0), "N": (0, -1, 0), "E": (-1, 0, 0), "W": (1, 0, 0)}[k]; p, q = P; dr = None
                        if k in "SN" and b - a > 2.2 and g.random() < .7: dr = g.uniform(a + .6, b - .6)          # an open door, dark beyond
                        for u0, u1 in ([(a, b)] if dr is None else [(a, dr - .42), (dr + .42, b)]) if k in "SN" else [(c, d)]:
                            Y = p[1] if k in "SN" else None; Q = [(u0, Y, zf), (u1, Y, zf), (u1, Y, zc), (u0, Y, zc)] if k in "SN" else [(p[0], u0, zf), (p[0], u1, zf), (p[0], u1, zc), (p[0], u0, zc)]; m.quads([Q], "plaster", col, out=o)
                            if k in "SN": m.bx(u0, u1, Y + min(0, o[1] * .016), Y + max(0, o[1] * .016), zf, zf + .12, "smooth", (.78, .77, .73), .003)
                            else: m.bx(p[0] + min(0, o[0] * .016), p[0] + max(0, o[0] * .016), u0, u1, zf, zf + .12, "smooth", (.78, .77, .73), .003)
                        if dr is not None: Y = p[1]; m.quads([[(dr - .42, Y, zf + 2.05), (dr + .42, Y, zf + 2.05), (dr + .42, Y, zc), (dr - .42, Y, zc)]], "plaster", col, out=o); m.quads([[(dr - .42, Y - o[1] * .9, zf), (dr + .42, Y - o[1] * .9, zf), (dr + .42, Y - o[1] * .9, zf + 2.05), (dr - .42, Y - o[1] * .9, zf + 2.05)]], "plaster", tone(col, .35), out=o) if False else None; m.boxes([(dr - .5, dr - .42, Y - .02, Y + .02, zf, zf + 2.05), (dr + .42, dr + .5, Y - .02, Y + .02, zf, zf + 2.05), (dr - .5, dr + .5, Y - .02, Y + .02, zf + 2.05, zf + 2.13)], "smooth", (.78, .77, .73), .003)
                h.roomlist.append(dict(r=(a, b, c, d), zf=zf, zc=zc, ext=ext, front=bi == 0, dr=None, kind=(kinds[len(h.roomlist) % len(kinds)] if kinds else None), ops=ops))
    roomlist = None
    def block(h, r, z0, floors, ze, bands, ops={}, prof={}, skip="", found=True, corner=True, fops={}, rooms=True, kinds=None, cc=None):
        """a wing of the house: foundation, walls with openings, rooms per floor [(floor, ceiling)...]"""
        if h.roomlist is None: h.roomlist = []
        if found: h.found(r, z0, ops=fops, skip=skip, bands=bands)
        h.walls(r, z0, ze, bands, ops, prof, skip, corner, cc=cc)
        if rooms: [h.rooms(r, a, b, ops, kinds, skip) for a, b in floors]
        a, b, c, d = r; h.B.quads([[(a, c, ze - .02), (b, c, ze - .02), (b, d, ze - .02), (a, d, ze - .02)]], "dark", (.1, .1, .1), out=(0, 0, 1))
    def poly(h, pts, z0, ze, bands, ops, found=True, trim=True, zb=-1.3):
        """walls round a polygon (bay window, turret), pts counter-clockwise. ops(i, L) -> list for side i"""
        m = h.W
        for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
            o = ops(i, math.dist(p, q))
            if o is None: continue
            L = math.dist(p, q); M = trans(p[0], p[1], 0) @ rotz(math.atan2(q[1] - p[1], q[0] - p[0]))
            with m.at(M=M):
                wall(m, [(0, ze), (L, ze)], z0, o, bands); [window(m, w, h) for w in o]
                if trim: m.boxes([(-.02, .075, -.028, 0, z0, ze), (L - .075, L + .02, -.028, 0, z0, ze)], "smooth", h.trim, .005, "z")
            with h.B.at(M=M):
                flat(h.B, [(0, ze), (L, ze)], z0, 99, o, .03, "dark", (.1, .1, .1), 6)
                if found: flat(h.B, [(0, z0), (L, z0)], zb, z0, [], .01, *h.foundm, .5); h.B.bx(-.01, L + .01, -.03, .01, z0 - .10, z0 + .015, "smooth", h.trim, .005)
    def cone(h, pts, ze, top, ov=.35, kind=None, col=None):
        c = A(*np.mean(pts, 0)); q = [c + (A(*p) - c) * (1 + ov / np.linalg.norm(A(*p) - c)) for p in pts]; z = ze + .1 - ov * (top - ze) / np.linalg.norm(A(*pts[0]) - c)
        for a, b, a0, b0 in zip(q, q[1:] + q[:1], pts, pts[1:] + pts[:1]):
            shingles(h.R, [(a[0], a[1], z), (b[0], b[1], z), (c[0], c[1], top)], col or h.roofc, kind or h.roofk); h.R.beam((a[0], a[1], z - .06), (b[0], b[1], z - .06), .025, .13, "smooth", h.trim); h.R.quads([[(a[0], a[1], z - .12), (b[0], b[1], z - .12), (b0[0], b0[1], z - .12), (a0[0], a0[1], z - .12)]], "smooth", h.trim, out=(0, 0, -1))
        h.R.lathe([(.10, -.12), (.05, .02), (.03, .10), (.07, .20), (.075, .26), (.03, .34), (.02, .5), (.035, .55), (.012, .62), (.004, .95)], "smooth", h.trim, 14, c[0], c[1], top)
    def porch(h, x0, x1, dep, zf, zc, y=0., roof="shed", posts=4, pk="box", pw=.15, step=None, rail_="sq", deckc=(.36, .38, .37), base="lattice", zr=None, pitch=.32, zt=.86, col=None, steps_="wood", pier=None, ceil=(.55, .68, .72), gab=.5, srail=True, deck=True, sw=1.5, beam_=.26, skip=(), sides=(1, 1), ov=.28, rk=None, furnish=True):
        """porch in front of the wall plane y. posts = number or list of x"""
        m, tr = h.B, col or h.trim; yf = y - dep; g = lambda x, yy: float(h.gz(x, yy)); r = m.np
        if deck:
            n = max(2, round((x1 - x0) / .092)); e = np.linspace(x0 - .03, x1 + .03, n + 1); m.boxes([(a + .0015, b - .0015, yf - .04, y, zf - .028, zf) for a, b in zip(e, e[1:])], "smooth", np.asarray(deckc) * r.uniform(.93, 1.05, (n, 1)), .003, "y"); S = [(x0, x1, yf, yf + .035, zf - .24, zf - .03), (x0, x0 + .035, yf, y, zf - .24, zf - .03), (x1 - .035, x1, yf, y, zf - .24, zf - .03)]; m.boxes(S, "smooth", tr, .004); m.quads([[(x0, yf, zf - .05), (x1, yf, zf - .05), (x1, y, zf - .05), (x0, y, zf - .05)]], "dark", (.1, .1, .1), out=(0, 0, -1))
        ps = [x0 + pw * .5 + .04 + (x1 - x0 - pw - .08) * i / (posts - 1) for i in range(posts)] if isinstance(posts, int) else posts; yp = yf + pw * .5 + .04
        if base == "lattice":
            for (a, b, M) in ((0, x1 - x0, trans(x0, yf + .05, 0)), (0, dep, trans(x1 - .05, yf, 0) @ rotz(math.pi / 2)), (0, dep, trans(x0 + .05, y, 0) @ rotz(-math.pi / 2))):
                with m.at(M=M): z1 = zf - .24; z0 = -.12; k = int((b - a) / .11); m.boxes([(a + (b - a) * (i + .5) / k - .019, a + (b - a) * (i + .5) / k + .019, -.012, 0, z0, z1) for i in range(k)], "smooth", tone(tr, .92), .002, "z"); k = max(1, int((z1 - z0) / .11)); m.boxes([(a, b, .0, .010, z0 + (z1 - z0) * (i + .5) / k - .019, z0 + (z1 - z0) * (i + .5) / k + .019) for i in range(k)], "smooth", tone(tr, .88), .002, "x")
            m.quads([[(x0 + .2, yf + .3, -.3), (x1 - .2, yf + .3, -.3), (x1 - .2, yf + .3, zf - .1), (x0 + .2, yf + .3, zf - .1)]], "dark", (.05, .05, .045), out=(0, -1, 0))
        elif base: h.found2((x0, x1, yf, y), zf - (.03 if deck else 0), base, m)
        if not deck: m.bx(x0 - .03, x1 + .03, yf - .03, y, zf - .09, zf, "concrete", (.74, .72, .68), .012)
        for i, x in enumerate(ps):
            if pier: w, zp, mt, c = pier; m.boxes([(x - w / 2 - .03, x + w / 2 + .03, yp - w / 2 - .03, yp + w / 2 + .03, zp - .07, zp)], "concrete", (.78, .76, .72), .01); [(lambda ML: flat_in(m, ML, -1., zp - .07, mt, c, x))(face((x - w / 2, x + w / 2, yp - w / 2, yp + w / 2), k)) for k in "SENW"]; post(m, x, yp, zp, zc, tr, pk, pw)
            else: post(m, x, yp, zf, zc, tr, pk, pw)
        hp = [post(m, x, y - .06, zf, zc, tr, "box", pw * .7) for x in (ps[0], ps[-1])] if not pier else None
        m.bx(ps[0] - pw * .6, ps[-1] + pw * .6, yp - pw * .42, yp + pw * .42, zc - .0, zc + beam_, "smooth", tr, .006); [m.bx(x - pw * .42, x + pw * .42, yp, y, zc, zc + beam_, "smooth", tr, .006) for x in (ps[0], ps[-1])]; nb = int((x1 - x0) / .08)
        m.quads([[(x0, yf, zc + .06), (x1, yf, zc + .06), (x1, y, zc + .06), (x0, y, zc + .06)]], "smooth", ceil, out=(0, 0, -1)); m.boxes([(x0 + (x1 - x0) * (i + .5) / nb - .003, x0 + (x1 - x0) * (i + .5) / nb + .003, yf, y, zc + .054, zc + .062) for i in range(nb)], "smooth", tone(ceil, .85), 0, "y")
        zE = zc + beam_ + .05; zr = zr or zE + pitch * dep
        if roof == "shed": shed(h, x0, x1, yf, y, zE, zr, front=ov, ends=(ov * .7, ov * .7), soffit=False); [h.R.poly([(x, yf, zE - .1), (x, y, zE - .1), (x, y, zr - .06)], "smooth", tr, out=(s, 0, 0)) for x, s in ((x0 + .02, -1), (x1 - .02, 1))]
        elif roof == "hip":
            o = ov; R_ = min(dep + o, (x1 - x0) / 2 + o - .05); p = (zr - zE) / dep; ze = zE - p * o; a, b = (x0 - o, yf - o), (x1 + o, yf - o); zz = ze + p * (dep + o); shingles(h.R, [(a[0], a[1], ze), (b[0], b[1], ze), (b[0] - R_, y, zz), (a[0] + R_, y, zz)], h.roofc, h.roofk); k = math.hypot(1, p)
            shingles(h.R, [(b[0], b[1], ze), (b[0], y, ze), (b[0] - R_, y, zz)], h.roofc, h.roofk); shingles(h.R, [(a[0], y, ze), (a[0], a[1], ze), (a[0] + R_, y, zz)], h.roofc, h.roofk)
            for c, t, s in ((a, (a[0] + R_, y, zz), -1), (b, (b[0] - R_, y, zz), 1)): e = A(*t) - A(*c, ze); e /= np.linalg.norm(e); f = lambda w: (lambda q: q / np.linalg.norm(q))(A(*w) - e * (A(*w) @ e)); u, w = f((0, -1 / k, -p / k)), f((s / k, 0, -p / k)); caps(h.R, (*c, ze + .004), (t[0], t[1], t[2] + .004), *((w, u) if s < 0 else (u, w)), h.roofc, h.roofk)
            for p0, p1 in (((a[0], y), a), (a, b), (b, (b[0], y))): h.R.beam((*p0, ze - .075), (*p1, ze - .075), .022, .14, "smooth", tr); gutter(h.R, (*p0, ze - .012), (*p1, ze - .012), h.gutc)
            h.R.quads([[(a[0], a[1], ze - .13), (b[0], b[1], ze - .13), (b[0], y, ze - .13), (a[0], y, ze - .13)]], "smooth", tr, out=(0, 0, -1)) if zc + beam_ <= ze - .10 else None; h.R.beam((x0, y - .02, zz + .02), (x1, y - .02, zz + .02), .03, .06, "galv", (.6, .6, .6))
        elif roof == "gable":
            W = x1 - x0; _, pr, _ = gable(h, (x0, x1, yf, y + .3), zE - .1, gab, "y", ov=ov, rk=rk or ov, gut="", soffit="open", ends=(1, 0)); M, L = face((x0, x1, yf + .02, y), "S")
            with h.W.at(M=M): wall(h.W, pr, zE - .1, [], h.gablebands if h.gablebands else [(0, "shake", h.wallc)]); h.W.bx(0, L, -.03, .02, zE - .17, zE - .04, "smooth", tr, .005)
        elif roof == "flat":
            m.bx(x0 - ov, x1 + ov, yf - ov, y, zc + beam_, zc + beam_ + .06, "smooth", tr, .008); crown(m.__class__ and m, 0, 0.001, 0, tr) if False else None
            with m.at(x0 - ov, yf - ov, zc + beam_ + .06): crown(m, 0, x1 - x0 + 2 * ov, 0, tr, .08, .10)
            m.bx(x0 - ov + .0, x1 + ov, yf - ov, y, zc + beam_ + .06, zc + beam_ + .16, "smooth", tr, .008); m.quads([[(x0 - ov, yf - ov, zc + beam_ + .165), (x1 + ov, yf - ov, zc + beam_ + .165), (x1 + ov, y, zc + beam_ + .185), (x0 - ov, y, zc + beam_ + .185)]], "galv", (.35, .36, .36), out=(0, 0, 1))
        if step:
            sx = step if not isinstance(step, tuple) else step[0]; g0 = g(sx, yf - .8); steps(m, sx, yf, g0, zf, sw, deckc if steps_ == "wood" else (.70, .67, .61), steps_, wall=tr, rails=(tr if srail is True else srail) if zf - g0 > .42 else None); h.stepat = (sx, yf, g0)
        if rail_:
            xs = list(ps)
            for i, (a, b) in enumerate(zip(xs, xs[1:])):
                pz = [(a + pw * .5, b - pw * .5)]
                if step and a - .01 < sx < b + .01: c, d = sx - sw / 2 - .02, sx + sw / 2 + .02; pz = [q for q in ((a + pw * .5, c), (d, b - pw * .5)) if q[1] - q[0] > .12]; [post(m, q, yp, zf, zf + zt + .06, tr, "box", .09) for q in (c, d) if a + .15 < q < b - .15]
                if i in skip: continue
                [rail(m, (p, yp, zf), (q, yp, zf), tr, zt, rail_) for p, q in pz]
            [rail(m, (x, yp + pw * .5, zf), (x, y - .1, zf), tr, zt, rail_) for x, on in zip((ps[0], ps[-1]), sides) if on]
        if furnish: h.spots.append(((x0, x1, yf, y), zf, step if not isinstance(step, tuple) else step[0]))
    spots = None; gablebands = None; stepat = None
    def found2(h, r, zt, mt, m):
        for k in "SEW": M, L = face(r, k); flat_in(m, (M, L), -1.2, zt, mt, h.foundm[1] if mt == h.foundm[0] else (.92, .88, .84), r[0])
    def stoop(h, x, zf, w=1.9, dep=1.25, y=0., mt="brick_red", col=(.95, .9, .86), rails="iron", slab_=(.74, .72, .68)):
        """masonry landing with steps to the front"""
        m = h.B; yf = y - dep; g0 = float(h.gz(x, yf - .7)); h.found2((x - w / 2, x + w / 2, yf, y + .02), zf - .07, mt, m); m.bx(x - w / 2 - .03, x + w / 2 + .03, yf - .03, y, zf - .07, zf, "concrete", slab_, .014); a = steps(m, x, yf - .03, g0, zf, min(w, 1.7), slab_, "concrete", rails=rails if zf - g0 > .35 else None); h.stepat = (x, yf, g0)
        if rails == "iron" and zf - g0 > .35:
            for s in (-1, 1):
                X = x + s * (w / 2 - .05); m.tube([(X, y - .03, zf), (X, y - .03, zf + .9), (X, yf + .04, zf + .9), (X, yf + .04, zf)], .014, "iron", (.032, .031, .030), 7); [m.tube([(X, t, zf), (X, t, zf + .9)], .007, "iron", (.032, .031, .030), 5) for t in np.arange(yf + .16, y - .1, .125)]
    def dormer(h, x, yf, w, zb, H, pitch=.7, main=None, bands=None, win=None, kind="gable", back=3., cw=.09):
        """main = (eave wall y, eave z, pitch) of the roof it stands on"""
        m = h.W; r = (x - w / 2, x + w / 2, yf, yf + back); ze = zb + H; b = bands or [(0, "lap", h.wallc)]; o = win if win is not None else [op(w / 2, zb + .30, min(w - .5, .85), H - .42, cw=cw)]
        if kind == "gable": zr, pr, _ = gable(h, r, ze, pitch, "y", ov=.16, rk=.18, gut="", soffit="box", ends=(1, 0), heel=.08)
        elif kind == "hip": hip(h, (r[0], r[1], r[2], r[3] + w), ze, pitch, ov=.22, gut=False, sides="SEW", heel=.08); pr = [(0, ze), (w, ze)]
        else: zr = ze; pr = [(0, ze), (w, ze)]; shed(h, r[0], r[1], r[2], r[3], ze + .02, ze + pitch * back, ends=(.16, .16), front=.18, gut=False)
        h.walls(r, zb - .6, ze, b, {"S": o}, {"S": pr, "E": [(0, ze), (back, ze + (pitch * back if kind == "shed" else 0))], "W": [(0, ze + (pitch * back if kind == "shed" else 0)), (back, ze)]}, "N"); y = r[2] + .17; m.quads([[(r[0], y + 2.2, zb - .3), (r[1], y + 2.2, zb - .3), (r[1], y + 2.2, ze), (r[0], y + 2.2, ze)]], "plaster", (.62, .60, .55), out=(0, -1, 0)); m.quads([[(r[0], y, ze), (r[1], y, ze), (r[1], y + 2.2, ze), (r[0], y + 2.2, ze)]], "plaster", (.7, .69, .66), out=(0, 0, -1)); [m.quads([[(q, y, zb - .3), (q, y + 2.2, zb - .3), (q, y + 2.2, ze), (q, y, ze)]], "plaster", (.62, .60, .55), out=(s, 0, 0)) for q, s in ((r[0] + .1, 1), (r[1] - .1, -1))]
        flat(m, [(r[0] + .0, ze), (r[1], ze)], zb - .3, ze, [op(r[0] + q["x"], q["z"], q["w"], q["h"]) for q in o], y, "plaster", (.6, .58, .54), 3, out=(0, 1, 0)); return ze
    def louvre(h, M, x, z, w, H, m=None):
        m = m or h.W
        with m.at(M=M): m.boxes([(x - w / 2 - .05, x + w / 2 + .05, -.035, 0, z - .05, z), (x - w / 2 - .05, x + w / 2 + .05, -.035, 0, z + H, z + H + .05), (x - w / 2 - .05, x - w / 2, -.035, 0, z, z + H), (x + w / 2, x + w / 2 + .05, -.035, 0, z, z + H)], "smooth", h.trim, .004); n = int(H / .05); m.quads([[(x - w / 2, -.03, z + H * i / n), (x + w / 2, -.03, z + H * i / n), (x + w / 2, -.008, z + H * (i + 1.1) / n), (x - w / 2, -.008, z + H * (i + 1.1) / n)] for i in range(n)], "smooth", tone(h.trim, .85), out=(0, -1, .5)); m.bx(x - w / 2, x + w / 2, -.018, -.016, z, z + H, "dark", (.03, .03, .03), 0)
    def meters(h, r, k="E", x=1.2, ac=True, gas=True):
        """electricity meter with service mast, gas meter, condenser, hose tap, phone box, dryer vent on a side wall"""
        m = h.B; M, L = face(r, k); s = 1
        with m.at(M=M):
            g = h.zg(M, x, -.3); c = (.55, .56, .56); m.bx(x - .14, x + .14, -.13, -.02, g + 1.25, g + 1.72, "smooth", c, .012); import meter; meter.meter(m, m, x, -.13, g + 1.56, 48); m.tube([(x, -.07, g + 1.70), (x, -.07, g + 4.6)], .03, "galv", (.62, .62, .62), 20); m.lathe([(.031, -.012), (.045, 0), (.050, .06), (.040, .092), (.02, .11), (0, .113)], "galv", (.6, .6, .6), 20, x, -.07, g + 4.6); m.tube([(x + .05, -.06, g + 1.3), (x + .05, -.06, g - .1)], .018, "smooth", c, 16); m.bx(x + .35, x + .53, -.09, -.02, g + .75, g + 1.0, "smooth", (.62, .60, .54), .01); h.mast = (M @ A(x, -.07, g + 4.68, 1))[:3]
            if gas: X = x + 1.0; m.tube([(X - .12, -.16, g - .1), (X - .12, -.16, g + .55), (X - .12, -.16, g + .62), (X - .02, -.16, g + .62)], .014, "smooth", (.42, .43, .42), 8); m.tube([(X + .16, -.16, g + .62), (X + .24, -.16, g + .62), (X + .24, -.16, g + .75), (X + .24, .05, g + .75)], .014, "smooth", (.42, .43, .42), 8); m.bx(X - .04, X + .18, -.25, -.07, g + .26, g + .56, "smooth", (.52, .53, .52), .03); m.bx(X - .06, X + .20, -.27, -.05, g + .54, g + .64, "smooth", (.48, .49, .48), .02); m.lathe([(0, 0), (.09, 0), (.09, .035), (.03, .05), (0, .05)], "smooth", (.5, .5, .5), 16, X - .12, -.16, g + .47, axis="z")
            if ac:
                X = x + 2.5
                if X + .6 < L: G = h.zg(M, X, -.6); m.bx(X - .5, X + .5, -1.05, -.10, G - .05, G + .06, "concrete", (.7, .68, .65), .015); h.inst.append(("ac_unit", M @ trans(X, -.58, G + .06) @ rotz(.03)))
            import tap; m.bx(x - .745, x - .655, -.040, .01, g + .50, g + .60, "smooth", h.trim, .003); tap.tap(m, x - .7, g + .55, -.040); HOSE(m, h, M, x - .95, g + .62)
    def number(h, M, x, z, s=.13, col=None, vert=False, y=-.034):
        if h.nr: h.text.append((M, str(h.nr), x, y, z, s, col or (.05, .05, .05)))
def flat_in(m, ML, z0, z1, mt, c, u):
    with m.at(M=ML[0]): flat(m, [(0, z1), (ML[1], z1)], z0, z1, [], 0, mt, c, .5, uv0=u)
