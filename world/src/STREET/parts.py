"""House parts on top of mb.MB. Every part is drawn in the frame of its wall: x along the wall, y = 0 the outer wall plane, -y outside, +y inside, z up."""
import numpy as np, math, random
from mb import *
WHITE = (.80, .79, .75)
def tone(c, k): return tuple(min(1, max(0, v * k)) for v in c)
def mixc(a, b, k): return tuple(x * (1 - k) + y * k for x, y in zip(a, b))
def face(r, k):
    x0, x1, y0, y1 = r; return {"S": (trans(x0, y0, 0), x1 - x0), "E": (trans(x1, y0, 0) @ rotz(math.pi / 2), y1 - y0), "N": (trans(x1, y1, 0) @ rotz(math.pi), x1 - x0), "W": (trans(x0, y1, 0) @ rotz(-math.pi / 2), y1 - y0)}[k]
def span(prof, z):
    s0 = s1 = None
    for (a, za), (b, zb) in zip(prof, prof[1:]):
        if max(za, zb) < z: continue
        lo = a if za >= z else a + (b - a) * (z - za) / (zb - za); hi = b if zb >= z else a + (b - a) * (z - za) / (zb - za); s0 = lo if s0 is None else min(s0, lo); s1 = hi if s1 is None else max(s1, hi)
    return (s0, s1) if s0 is not None else (0, 0)
def segs(prof, ops, a, b):
    """free pieces of the wall between heights a and b: (lower left, lower right, upper right, upper left)"""
    la, ra = span(prof, a + 1e-6); lb, rb = span(prof, b - 1e-6); c = (a + b) / 2
    if ra - la < .02: return []
    cuts = sorted((o["x0"], o["x1"]) for o in ops if o["z0"] < c < o["z1"]); out = []; cur = None
    for s0, s1 in cuts: out.append((cur, s0)); cur = s1
    out.append((cur, None)); r = []
    for s0, s1 in out:
        A_, D = (la, lb) if s0 is None else (max(s0, la), max(s0, lb)); B, C = (ra, rb) if s1 is None else (min(s1, ra), min(s1, rb))
        if B - A_ > .004: r.append((A_, B, max(C, D), min(D, max(C, D))))
    return r
def flat(m, prof, z0, z1, ops, y, mat, col=(1, 1, 1), step=.6, out=(0, -1, 0), uv0=0.):
    """plain wall with holes, cut into cells so that dirt can be painted on the corners"""
    top = min(z1, max(z for _, z in prof)); zs = {z0, top} | {z for _, z in prof if z0 < z < top} | {z for o in ops for z in (o["z0"], o["z1"]) if z0 < z < top}; zs = sorted(zs); rows = []
    for a, b in zip(zs, zs[1:]): n = max(1, math.ceil((b - a) / step)); rows += [(a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)]
    Q = []
    for a, b in rows:
        if b - a < 1e-4: continue
        for A_, B, C, D in segs(prof, ops, a, b):
            n = max(1, math.ceil((B - A_) / step)); lo, hi = np.linspace(A_, B, n + 1), np.linspace(D, C, n + 1); Q += [[(lo[i], y, a), (lo[i + 1], y, a), (hi[i + 1], y, b), (hi[i], y, b)] for i in range(n)]
    if Q: Q = np.array(Q); m.quads(Q, mat, col, out=out, uv=np.stack([Q[..., 0] + uv0, Q[..., 2]], -1))
def lap(m, prof, z0, z1, ops, col, exp=.115, mat="paint", t=.012, var=.035, joints=True):
    """real clapboard: overlapping boards with butt joints, each board its own tone"""
    r = m.rng; top = min(z1, max(z for _, z in prof)); n = max(1, round((top - z0) / exp)); e = (top - z0) / n; F, S, C1, U = [], [], [], []
    for i in range(n):
        a, b = z0 + i * e, z0 + (i + 1) * e
        for A_, B, C, D in segs(prof, ops, a, b):
            x = A_; ed = [A_]; nxt = A_ + r.uniform(.5, 4.0)
            while joints and nxt < B - .4: ed.append(nxt); nxt += r.uniform(2.2, 4.3)
            ed.append(B)
            for p, q in zip(ed, ed[1:]):
                k = 1 + r.uniform(-var, var); w = r.uniform(-.012, .012); c = (col[0] * k + w * col[0], col[1] * k, col[2] * k - w * col[2]); g = .0008 if joints else 0; p1, q1 = p + (g if p > A_ else 0), q - (g if q < B else 0); j = t + r.uniform(-.0015, .002); u0 = r.uniform(0, 9); v0 = r.uniform(0, 9); ns = max(1, math.ceil((q1 - p1) / .55)); xs = np.linspace(p1, q1, ns + 1)
                for l, h in zip(xs, xs[1:]):
                    l2, h2 = (D if p == A_ and l == p1 else min(max(l, D), C)), (C if q == B and h == q1 else min(max(h, D), C)); F.append([(l, -j, a), (h, -j, a), (h2, -.002, b), (l2, -.002, b)]); S.append([(l, 0, a), (h, 0, a), (h, -j, a), (l, -j, a)]); C1.append(c); U.append([(l + u0, v0), (h + u0, v0), (h + u0, v0 + e), (l + u0, v0 + e)])
    if F: m.quads(F, mat, C1, uv=U, out=(0, -1, 0)); m.quads(S, mat, np.array(C1) * .8, out=(0, 0, -1))
    flat(m, prof, z0, z1, ops, .004, "dark", (.10, .09, .08), 3)
def shake(m, prof, z0, z1, ops, col, exp=.17, mat="rawpaint", fish=False, var=.10):
    """split cedar shingles, or fish scales"""
    r = m.np; top = min(z1, max(z for _, z in prof)); n = max(1, round((top - z0) / exp)); e = (top - z0) / n; F, S, CC = [], [], []
    for i in range(n):
        a, b = z0 + i * e, z0 + (i + 1) * e
        for A_, B, C, D in segs(prof, ops, a, b):
            if fish: w = .15; k = max(1, round((B - A_) / w)); x = np.linspace(A_, B, k + 1) + (w / 2 if i % 2 else 0); x = np.concatenate([[A_], x[(x > A_ + .02) & (x < B - .02)], [B]])
            else: x = A_ + np.cumsum(r.uniform(.07, .21, int((B - A_) / .07) + 2)); x = np.concatenate([[A_], x[x < B - .05], [B]])
            l, h = x[:-1] + .001, x[1:] - .001; q = len(l); t = r.uniform(.008, .016, q); dz = np.zeros(q) if fish else r.uniform(-.006, .004, q); l2, h2 = np.clip(l, D, C), np.clip(h, D, C); c = np.asarray(col)[None] * (1 + r.uniform(-var, var, q))[:, None] * (1 + r.uniform(-.03, .03, (q, 3))); z = a + dz; Y = lambda v: -v
            if fish:                                                        # rounded lower end: five steps
                s = np.array([0, .10, .32, .68, .90, 1.]); dr = np.array([.055, .022, .004, .004, .022, .055])
                for g in range(5):
                    p0, p1 = l + (h - l) * s[g], l + (h - l) * s[g + 1]; F.append(np.stack([np.stack([p0, -t, a + dr[g]], 1) if False else np.stack([p0, -t, np.full(q, a - .02 + dr[g])], 1), np.stack([p1, -t, np.full(q, a - .02 + dr[g + 1])], 1), np.stack([np.clip(p1, D, C), np.full(q, -.003), np.full(q, b)], 1), np.stack([np.clip(p0, D, C), np.full(q, -.003), np.full(q, b)], 1)], 1)); CC.append(c); S.append(np.stack([np.stack([p0, 0 * t, np.full(q, a - .02 + dr[g])], 1), np.stack([p1, 0 * t, np.full(q, a - .02 + dr[g + 1])], 1), np.stack([p1, -t, np.full(q, a - .02 + dr[g + 1])], 1), np.stack([p0, -t, np.full(q, a - .02 + dr[g])], 1)], 1))
            else: F.append(np.stack([np.stack([l, -t, z], 1), np.stack([h, -t, z], 1), np.stack([h2, np.full(q, -.003), np.full(q, b)], 1), np.stack([l2, np.full(q, -.003), np.full(q, b)], 1)], 1)); CC.append(c); S.append(np.stack([np.stack([l, 0 * t, z], 1), np.stack([h, 0 * t, z], 1), np.stack([h, -t, z], 1), np.stack([l, -t, z], 1)], 1))
    if F: F, S, CC = map(np.concatenate, (F, S, CC)); u = np.stack([F[..., 2] + r.uniform(0, 9, len(F))[:, None], F[..., 0] + r.uniform(0, 9, len(F))[:, None]], -1); m.quads(F, mat, CC, uv=u, out=(0, -1, 0)); m.quads(S, mat, CC * .7, out=(0, 0, -1))
    flat(m, prof, z0, z1, ops, .004, "dark", (.10, .09, .08), 3)
def batten(m, prof, z0, z1, ops, col):
    flat(m, prof, z0, z1, ops, -.006, "paint", col, .5); top = min(z1, max(z for _, z in prof)); L = prof[-1][0]; x = .15; B = []
    while x < L:
        zs = [z0] + sorted(z for o in ops if o["x0"] - .06 < x < o["x1"] + .06 for z in (o["z0"] - .06, o["z1"] + .12)) + [min(top, np.interp(x, [p[0] for p in prof], [p[1] for p in prof]))]
        for a, b in zip(zs[::2], zs[1::2]):
            if b - a > .05: B.append((x - .024, x + .024, -.028, -.004, a, b))
        x += .305
    m.boxes(B, "paint", tone(col, 1.02), .003, "z")
BRICKS = {"brick": "brick_red", "brick_old": "brick_old", "brick_buff": "brick_buff", "brick_dark": "brick_dark"}
def wall(m, prof, z0, ops, bands, uv0=0.):
    """bands = [(from z, style, colour)...] bottom to top"""
    for i, (za, st, col) in enumerate(bands):
        za = max(za, z0); zb = bands[i + 1][0] if i + 1 < len(bands) else 99
        if zb <= za: continue
        if st in ("lap", "wide", "vinyl"): lap(m, prof, za, zb, ops, col, dict(lap=.108, wide=.16, vinyl=.205)[st], "smooth" if st == "vinyl" else "paint", .016 if st == "vinyl" else .012, .012 if st == "vinyl" else .035)
        elif st in ("shake", "fish"): shake(m, prof, za, zb, ops, col, .13 if st == "fish" else .17, fish=st == "fish", var=.05 if st == "fish" else .09)
        elif st == "batten": batten(m, prof, za, zb, ops, col); flat(m, prof, za, zb, ops, .004, "dark", (.1, .09, .08), 3)
        else: flat(m, prof, za, zb, ops, 0, BRICKS.get(st, st), col, .16 if st in BRICKS else .5, uv0=uv0)      # brick: fine enough for the run-off under the sills
def op(x, z, w, h, t="win", **k): return dict(x=x, z=z, w=w, h=h, x0=x - w / 2, x1=x + w / 2, z0=z, z1=z + h, t=t, **k)
def panes(m, x0, x1, z0, z1, y, nx, nz, col=(1, 1, 1)):
    """glass, every pane tilted a hair so that the reflections break up like in real old windows"""
    r = m.np; X, Z = np.linspace(x0, x1, nx + 1), np.linspace(z0, z1, nz + 1)
    for i in range(nx):
        for j in range(nz): a, b = r.normal(0, .006, 2); m.quads([[(X[i], y, Z[j]), (X[i + 1], y, Z[j]), (X[i + 1], y, Z[j + 1]), (X[i], y, Z[j + 1])]], "glass", col, n=[(a, -1, b)])
def sash(m, x0, x1, z0, z1, y, col, nx=1, nz=1, st=.045, top=.045, bot=.06, d=.034, head=0):
    """one glazed frame, front face at y"""
    B = [(x0, x0 + st, y, y + d, z0, z1), (x1 - st, x1, y, y + d, z0, z1), (x0 + st, x1 - st, y, y + d, z0, z0 + bot), (x0 + st, x1 - st, y, y + d, z1 - top, z1)]; a, b, c, e = x0 + st, x1 - st, z0 + bot, z1 - top
    for i in range(1, nx): x = a + (b - a) * i / nx; B.append((x - .010, x + .010, y + .004, y + d - .004, c, e))
    for j in range(1, nz): z = c + (e - c) * j / nz; B.append((a, b, y + .005, y + d - .005, z - .010, z + .010))
    m.boxes(B, "smooth", col, .003); panes(m, a, b, c, e, y + d * .5, nx, nz)
def crown(m, x0, x1, z, col, d=.07, h=.07, mat="smooth"):
    """small moulded cap over a head board, returns included. z = underside"""
    p = [(0, 0), (d * .3, 0), (d * .38, h * .25), (d * .75, h * .55), (d * .8, h * .75), (d, h * .78), (d, h), (0, h)]; m.sweep(p, [(x0, 0, z), (x1, 0, z)], mat, col, True, True)
FACES = __import__("json").load(open(__import__("os").path.dirname(__import__("os").path.abspath(__file__)) + "/brickfaces.json"))
LITES = {"1/1": (1, 1, 1, 1), "2/2": (2, 1, 2, 1), "6/6": (3, 2, 3, 2), "6/1": (3, 2, 1, 1), "4/1": (4, 1, 1, 1), "3/1": (3, 1, 1, 1), "8/8": (4, 2, 4, 2), "2/1": (2, 1, 1, 1), "9/9": (3, 3, 3, 3)}
def brickset(m, B, h, bc):
    """single bricks (sill, flat arch) cut from the scanned wall itself"""
    k = {"brick": "brick_red"}.get(h.maskey, h.maskey); cc = np.asarray(bc)[None] * m.np.uniform(.80, 1.06, (len(B), 1))
    if k in FACES: m.bricks(B, h.maskey, cc, FACES[k], size=dict(brick_red=3.41328, brick_old=3.1, brick_buff=2., brick_dark=1.07)[k])
    else: m.boxes(B, "clay", np.asarray(h.sillc)[None] * m.np.uniform(.80, 1.08, (len(B), 1)), .005, "z")
def window(m, o, h):
    """o: op dict. style k: dh double hung | slider | pic | case | attic. h = house (colours, rng, streak list)"""
    r = m.rng; x0, x1, z0, z1 = o["x0"], o["x1"], o["z0"], o["z1"]; k = o.get("k", "dh"); tr, sc = o.get("trim", h.trim), o.get("sash", h.sashc); br = o.get("rec", h.recess); cw = o.get("cw", h.cw); y = .03 + br
    if br: # masonry: reveal, rowlock sill, flat arch, narrow brickmould
        bc = o.get("bc", h.wallc); mt = h.maskey
        for a, b, n in (((x0, z0), (x0, z1), (1, 0, 0)), ((x1, z0), (x1, z1), (-1, 0, 0))): m.quads([[(a[0], 0, a[1]), (a[0], br + .03, a[1]), (b[0], br + .03, b[1]), (b[0], 0, b[1])]], mt, bc, out=n)
        h.sills.append((m.M.copy(), x0 - .06, x1 + .06, z0 - .115)); n = max(3, round((x1 - x0 + .12) / .072)); e = np.linspace(x0 - .06, x1 + .06, n + 1); cc = np.asarray(h.sillc)[None] * m.np.uniform(.82, 1.08, (n, 1))
        if h.stonesill: m.bx(x0 - .07, x1 + .07, -.045, br + .06, z0 - .11, z0 - .012, "concrete", h.stonesill, .008)
        else: brickset(m, [(a + .005, b - .005, -.03 + m.np.uniform(-.003, .003), br + .05, z0 - .115, z0 - .012 + m.np.uniform(-.002, .002)) for a, b in zip(e, e[1:])], h, bc); m.bx(x0 - .06, x1 + .06, -.0235, br, z0 - .111, z0 - .018, "concrete", (.88, .85, .78), .002)
        if h.stonesill: m.bx(x0 - .10, x1 + .10, -.012, br + .03, z1, z1 + .20, "concrete", h.stonesill, .006)
        else:
            n = max(4, round((x1 - x0 + .24) / .074)); e = np.linspace(x0 - .12, x1 + .12, n + 1); mid = (x0 + x1) / 2; cc = np.asarray(h.sillc)[None] * m.np.uniform(.80, 1.08, (n, 1)); brickset(m, [(a + .005, b - .005, -.0085 - .0015 * (i % 2), br, z1, z1 + .215) for i, (a, b) in enumerate(zip(e, e[1:]))], h, bc); m.bx(x0 - .127, x1 + .127, -.0040, br, z1 + .002, z1 + .226, "concrete", (.88, .85, .78), .001)
        f = .05; m.boxes([(x0, x0 + f, br - .015, br + .05, z0, z1), (x1 - f, x1, br - .015, br + .05, z0, z1), (x0, x1, br - .015, br + .05, z1 - f, z1), (x0, x1, br - .03, br + .06, z0 - .012, z0 + .03)], "smooth", tr, .006); x0, x1, z0, z1 = x0 + f, x1 - f, z0 + .03, z1 - f
    else:
        so = o.get("so", 1.); B = [(x0 - cw, x0, -.027, .02, z0 - .01, z1), (x1, x1 + cw, -.027, .02, z0 - .01, z1), (x0 - cw - .012 * so, x1 + cw + .012 * so, -.033, .02, z1, z1 + cw * 1.15), (x0 - cw * .85, x1 + cw * .85, -.024, 0, z0 - .045 - .085, z0 - .045)]; m.boxes(B, "smooth", tr, .004); hd = o.get("head", h.head); zt = z1 + cw * 1.15
        m.bx(x0 - cw - .035 * so, x1 + cw + .035 * so, -.068, .05, z0 - .045, z0 - .002, "smooth", tr, .007)
        if hd == "cap": m.bx(x0 - cw - .03 * so, x1 + cw + .03 * so, -.056, 0, zt, zt + .022, "smooth", tr, .005)
        elif hd == "crown": crown(m, x0 - cw - .02 * so, x1 + cw + .02 * so, zt, tr, .085, .075)
        elif hd == "ped":                                                   # little pediment
            a, b = x0 - cw - .05, x1 + cw + .05; c = (a + b) / 2; H = .20; m.poly([(a, -.03, zt), (b, -.03, zt), (c, -.03, zt + H)], "smooth", tr, out=(0, -1, 0)); m.bx(a, b, -.075, 0, zt - .012, zt + .02, "smooth", tr, .005); [m.beam((p, -.042, zt + .02), (c, -.042, zt + H + .02), .085, .032, "smooth", tr, ext=.02) for p in (a, b)]
        elif hd == "hood":                                                  # Italianate arched hood on brackets
            a, b = x0 - cw - .03 * so, x1 + cw + .03 * so; c = (a + b) / 2; W_ = (b - a) / 2; q = np.linspace(math.pi, 0, 13); pt = [(c + W_ * math.cos(t), -.0, zt + .02 + .20 * math.sin(t)) for t in q]; m.sweep([(0, 0), (.11, 0), (.12, .03), (.10, .07), (0, .08)], pt, "smooth", tr, True, True); [m.poly([(p[0], -.025, p[2]), (p2[0], -.025, p2[2]), (p2[0], -.025, zt), (p[0], -.025, zt)], "smooth", tr, out=(0, -1, 0)) for p, p2 in zip(pt, pt[1:])]; [m.bx(p - .035, p + .035, -.09, 0, zt - .16, zt + .02, "smooth", tr, .01) for p in (a + .05, b - .05)]
        h.sills.append((m.M.copy(), x0 - cw - .035, x1 + cw + .035, z0 - .13))
    J = .165 + br; T = .016; m.boxes([(x0, x0 + T, .0, J, z0, z1), (x1 - T, x1, 0, J, z0, z1), (x0, x1, 0, J, z1 - T, z1), (x0, x1, .02, J + .03, z0 - .002, z0 + .016)], "smooth", tr, .002); x0, x1, z0, z1 = x0 + T, x1 - T, z0 + .016, z1 - T
    la = LITES.get(o.get("lites", h.lites), (1, 1, 1, 1))
    if k == "dh":
        zm = z0 + (z1 - z0) * o.get("split", .5); op_ = o.get("open", 0.); sash(m, x0, x1, zm - .018, z1, y, sc, la[0], la[1], bot=.034); sash(m, x0, x1, z0 + op_, zm + .018 + op_, y + .038, sc, la[2], la[3], top=.034, bot=.075)
        if o.get("storm"): m.boxes([(x0 - .01, x0 + .02, y - .022, y - .004, z0, z1), (x1 - .02, x1 + .01, y - .022, y - .004, z0, z1), (x0, x1, y - .022, y - .004, z0, z0 + .03), (x0, x1, y - .022, y - .004, z1 - .03, z1), (x0, x1, y - .02, y - .006, zm - .014, zm + .014)], "galv", (.75, .75, .74), .002)
    elif k == "slider": xm = (x0 + x1) / 2; sash(m, x0, xm + .02, z0, z1, y, sc); sash(m, xm - .02, x1, z0, z1, y + .038, sc)
    elif k == "case": n = o.get("n", 2); e = np.linspace(x0, x1, n + 1); [sash(m, a, b, z0, z1, y, sc, *o.get("grid", (1, 1)), st=.05) for a, b in zip(e, e[1:])]
    elif k == "pic":                                                        # big fixed pane between two double hung wings
        a, b = x0 + (x1 - x0) * .24, x1 - (x1 - x0) * .24; zm = (z0 + z1) / 2; m.boxes([(a - .03, a + .03, 0, .12, z0, z1), (b - .03, b + .03, 0, .12, z0, z1)], "smooth", tr, .004); sash(m, a + .03, b - .03, z0, z1, y, sc, *o.get("grid", (1, 1)))
        for p, q in ((x0, a - .03), (b + .03, x1)): sash(m, p, q, zm - .018, z1, y, sc, *la[:2], bot=.034); sash(m, p, q, z0, zm + .018, y + .038, sc, *la[2:], top=.034, bot=.075)
    elif k == "attic": sash(m, x0, x1, z0, z1, y, sc, *o.get("grid", (2, 2)))
    if o.get("shut"):                                                       # louvred or panelled shutters, a little off square
        w = min((x1 - x0) / 2 + .02, .46, o.get("shutw", 9)); c = o.get("shutc", h.accent); zz0, zz1 = o["z0"] - .02, o["z1"] + .04
        for sg in (-1, 1):
            a = (o["x0"] - cw - .012 - w) if sg < 0 else (o["x1"] + cw + .012)
            with m.at(a + w / 2, -.022, zz0, M=None):
                with m.at(M=roty(r.uniform(-.004, .004))):
                    H = zz1 - zz0; B = [(-w / 2, -w / 2 + .05, -.03, 0, 0, H), (w / 2 - .05, w / 2, -.03, 0, 0, H), (-w / 2 + .05, w / 2 - .05, -.0295, 0, 0, .07), (-w / 2 + .05, w / 2 - .05, -.0295, 0, H - .06, H), (-w / 2 + .05, w / 2 - .05, -.0295, 0, H * .48, H * .48 + .06)]; m.boxes(B, "smooth", c, .004)
                    if h.shutk == "louvre":
                        for lo, hi in ((.07, H * .48), (H * .48 + .06, H - .06)):
                            n = int((hi - lo) / .034); zz = lo + (np.arange(n) + .5) * (hi - lo) / n; Q = [[(-w / 2 + .05, -.026, z - .017), (w / 2 - .05, -.026, z - .017), (w / 2 - .05, -.006, z + .017), (-w / 2 + .05, -.006, z + .017)] for z in zz]; m.quads(Q, "smooth", c, out=(0, -1, .6)); m.quads([[(-w / 2 + .05, -.004, lo), (w / 2 - .05, -.004, lo), (w / 2 - .05, -.004, hi), (-w / 2 + .05, -.004, hi)]], "smooth", tone(c, .5), out=(0, -1, 0))
                    else:
                        for lo, hi in ((.07, H * .48), (H * .48 + .06, H - .06)): m.bx(-w / 2 + .05, w / 2 - .05, -.012, 0, lo, hi, "smooth", c, .001); m.bx(-w / 2 + .085, w / 2 - .085, -.024, 0, lo + .035, hi - .035, "smooth", c, .012)
                    e_ = -sg * w / 2; ch = tone(c, .82); m.boxes([(min(e_, e_ + sg * .036), max(e_, e_ + sg * .036), -.0325, -.0295, zz, zz + .062) for zz in (.14, H - .20)], "smooth", ch, .001); m.boxes([(e_ - .006, e_ + .006, -.028, .026, zz + .016, zz + .046) for zz in (.14, H - .20)], "smooth", ch, .001)      # the pin sits in a lug that goes into the wall
                    for zz in (.14, H - .20): m.lathe([(0, zz - .003), (.0052, zz - .001), (.0052, zz + .063), (.003, zz + .066), (0, zz + .067)], "smooth", ch, 10, e_, -.031, 0); [(m.lathe([(.0046, -.0004), (.0046, .0010), (.0040, .0019), (.0024, .0025), (0, .0027)], "smooth", tone(c, .62), 18, e_ + sg * q, -.0325, zz + v, axis="-y"), m.bx(e_ + sg * q - .0032, e_ + sg * q + .0032, -.0354, -.0340, zz + v - .0005, zz + v + .0005, "smooth", (.02, .02, .02), 0)) for q, v in ((.012, .012), (.027, .031), (.012, .050))]
    if o.get("box"): planter(m, (o["x0"] + o["x1"]) / 2, -.10, o["z0"] - .30, o["x1"] - o["x0"] + .1, h)
    if o.get("ac"): a, b = (x0 + x1) / 2 - .27, (x0 + x1) / 2 + .27; m.bx(a, b, -.38, .1, z0 + .01, z0 + .39, "smooth", (.72, .70, .63), .012); m.boxes([(a + .02, b - .02, -.386, -.378, z0 + .03 + i * .018, z0 + .038 + i * .018) for i in range(19)], "smooth", (.42, .41, .38), .001); m.beam((a + .05, -.36, z0), (a + .05, -.01, z0 - .28), .02, .02, "galv"); m.beam((b - .05, -.36, z0), (b - .05, -.01, z0 - .28), .02, .02, "galv")
    dress(m, o, h, x0, x1, z0, z1, .185 + br)
def planter(m, x, y, z, w, h):
    m.boxes([(x - w / 2, x + w / 2, y - .10, y - .082, z, z + .18), (x - w / 2, x + w / 2, y + .062, y + .08, z, z + .18), (x - w / 2, x - w / 2 + .018, y - .1, y + .08, z, z + .18), (x + w / 2 - .018, x + w / 2, y - .1, y + .08, z, z + .18), (x - w / 2, x + w / 2, y - .1, y + .08, z, z + .02)], "smooth", h.accent, .004); m.quads([[(x - w / 2, y - .09, z + .155), (x + w / 2, y - .09, z + .155), (x + w / 2, y + .07, z + .155), (x - w / 2, y + .07, z + .155)]], "soil", (1, 1, 1), out=(0, 0, 1)); h.boxes.append((m.M.copy(), x, y, z + .16, w))
CURT = [(.62, .56, .44), (.30, .36, .42), (.50, .24, .18), (.70, .68, .62), (.42, .46, .34), (.62, .50, .24), (.76, .74, .70), (.36, .28, .34)]
def cloth(m, s0, s1, z0, z1, y, col, full=1., mat="cloth", seed=0.):
    n = max(10, int((s1 - s0) / .018)); xs = np.linspace(s0, s1, n + 1); w = lambda zz: np.interp(zz, [z0, z1], [1.15, .75]); ph = xs / .085 * 6.2832 / full + seed + 1.3 * np.sin(xs * 9 + seed)
    def F(u, v): z = z0 + (z1 - z0) * v; x = s0 + (s1 - s0) * u; p = np.interp(x, xs, ph); return np.stack([x + .008 * np.cos(p) * w(z), y + .020 * np.sin(p) * w(z) + .006 * np.sin(p * .37 + z * 2), z], 1)
    m.grid(F, n, 5, mat, col)
def dress(m, o, h, a, b, z0, z1, y):
    """what hangs behind the glass"""
    r = m.rng; w, H = b - a, z1 - z0; k = o.get("cur") or r.choice(h.curt); c = o.get("curc") or h.curc; m.rng.random()
    if k == "none": return
    if k in ("curtain", "drape"):
        p = r.uniform(.16, .30) * w; p = o["curp"] * w if o.get("curp") else p; m.tube([(a - .08, y + .05, z1 + .03), (b + .08, y + .05, z1 + .03)], .009, "brass", (.5, .45, .4), 6); lo = z0 - (.03 if k == "curtain" else .3); cloth(m, a - .05, a + p, lo, z1 + .02, y + .05, c, 1, seed=r.random() * 9); cloth(m, b - p, b + .05, lo, z1 + .02, y + .05, c, 1, seed=r.random() * 9)
    if k == "closed": q = a + w * r.uniform(.42, .58); cloth(m, a - .05, q + .02, z0 - .03, z1 + .02, y + .05, c, 1.1, seed=r.random() * 9); cloth(m, q - .02, b + .05, z0 - .03, z1 + .02, y + .06, c, 1.1, seed=r.random() * 9)
    if k == "sheer": cloth(m, a - .02, a + w * .52, z0, z1, y + .03, (.78, .77, .74), 1.0, seed=r.random() * 9); cloth(m, a + w * .5, b + .02, z0, z1, y + .035, (.78, .77, .74), 1.0, seed=r.random() * 9)
    if k == "cafe": zt = z0 + H * .48; m.tube([(a, y + .03, zt), (b, y + .03, zt)], .006, "brass", (.5, .45, .4), 5); cloth(m, a, b, z0 + .01, zt, y + .03, c, .9, seed=r.random() * 9); cloth(m, a, b, z1 - .18, z1, y + .03, c, .9, seed=r.random() * 9)
    if k in ("shade", "shade2"): zt = z1 - H * r.uniform(.18, .55); cc = r.choice([(.74, .70, .58), (.70, .69, .64), (.58, .52, .38)]); m.quads([[(a + .005, y, zt), (b - .005, y, zt), (b - .005, y, z1), (a + .005, y, z1)]], "cloth", cc, out=(0, -1, 0)); m.bx(a + .005, b - .005, y - .004, y + .006, zt - .012, zt + .012, "cloth", tone(cc, .9), .003); m.tube([((a + b) / 2, y, zt - .01), ((a + b) / 2, y, zt - .07)], .0015, "cloth", (.7, .7, .65), 4); m.lathe([(.012, 0), (.016, .003), (.016, .006)], "cloth", (.7, .7, .65), 8, (a + b) / 2, y, zt - .09)
    if k in ("blind", "blindup"):
        zt = z0 if k == "blind" else z1 - H * r.uniform(.25, .6); n = max(2, int((z1 - .05 - zt) / .048)); t = r.uniform(.25, 1.1); z = zt + .02 + np.arange(n) * .048; d = .024; dy, dz = d * math.cos(t), d * math.sin(t); sl = m.np.normal(0, .0012, n); Q = np.stack([np.stack([np.full(n, a + .01), np.full(n, y - dy), z - dz + sl], 1), np.stack([np.full(n, b - .01), np.full(n, y - dy), z - dz - sl], 1), np.stack([np.full(n, b - .01), np.full(n, y + dy), z + dz - sl], 1), np.stack([np.full(n, a + .01), np.full(n, y + dy), z + dz + sl], 1)], 1); cc = r.choice([(.78, .76, .70), (.72, .70, .64), (.46, .30, .17)]); m.quads(Q, "smooth", cc, out=(0, -1, 1)); m.boxes([(a, b, y - .025, y + .025, z1 - .04, z1), (a, b, y - .022, y + .022, zt - .012, zt + .008)], "smooth", cc, .004); [m.tube([(q, y - .024, zt), (q, y - .024, z1)], .0012, "cloth", (.7, .7, .65), 4) for q in (a + w * .2, b - w * .2)]
DOORC = [(.42, .05, .04), (.05, .09, .14), (.06, .13, .09), (.30, .14, .06), (.55, .42, .08), (.10, .22, .26), (.70, .69, .65), (.16, .04, .05)]
def knob(m, x, y, z, col=(.62, .47, .22), mat="brass"): m.lathe([(.0, 0), (.030, 0), (.030, .006), (.014, .010), (.012, .028), (.027, .040), (.030, .052), (.022, .062), (0, .065)], mat, col, 14, x, y, z, axis="-y")
def door(m, o, h):
    """entry door in its frame. k: 6p 4p craft half lite | side = sidelights | trans = transom | storm"""
    r = m.rng; x0, x1, z0, z1 = o["x0"], o["x1"], o["z0"], o["z1"]; tr = o.get("trim", h.trim); c = o.get("col", h.doorc); br = h.recess; cw = o.get("cw", h.cw * 1.15); side, tz = o.get("side", 0), o.get("trans", 0); y = .055 + br; k = o.get("k", "6p")
    if br:
        for q, n in ((x0, (1, 0, 0)), (x1, (-1, 0, 0))): m.quads([[(q, 0, z0), (q, br + .05, z0), (q, br + .05, z1), (q, 0, z1)]], h.maskey, h.wallc, out=n)
    if not br or o.get("surr"):
        m.boxes([(x0 - cw, x0, -.030, .02, z0, z1), (x1, x1 + cw, -.030, .02, z0, z1), (x0 - cw - .015, x1 + cw + .015, -.036, .02, z1, z1 + cw * 1.3)], "smooth", tr, .005); crown(m, x0 - cw - .02, x1 + cw + .02, z1 + cw * 1.3, tr, .09, .08)
        if o.get("surr") == "pil":                                          # pilasters and entablature
            for q in (x0 - cw - .02, x1 + cw + .02):
                m.boxes([(q - .10, q + .10, -.075, 0, z0 + .16, z1 + .02), (q - .125, q + .125, -.10, 0, z0, z0 + .17), (q - .12, q + .12, -.095, 0, z1 + .02, z1 + .08)], "smooth", tr, .006); m.boxes([(q - .062 + i * .031 - .007, q - .062 + i * .031 + .007, -.080, -.074, z0 + .3, z1 - .1) for i in range(5)], "smooth", tone(tr, .82), .002)
            a, b = x0 - cw - .16, x1 + cw + .16; hi = o.get("hi"); m.bx(a, b, -.085, 0, z1 + .08, hi or z1 + .32, "smooth", tr, .006)      # hi: a low eave, the frame ends inside the soffit and has no crown (it came out through the roof)
            if not hi: crown(m, a - .02, b + .02, z1 + .32, tr, .17, .13)
            if o.get("ped"): c_ = (a + b) / 2; zt = z1 + .45; m.poly([(a - .1, -.06, zt), (b + .1, -.06, zt), (c_, -.06, zt + .42)], "smooth", tr, out=(0, -1, 0)); [m.beam((p, -.085, zt + .02), (c_, -.085, zt + .46), .17, .07, "smooth", tr, ext=.03) for p in (a - .16, b + .16)]
    F = .035; m.boxes([(x0, x0 + F, .0 + br, .16 + br, z0, z1), (x1 - F, x1, br, .16 + br, z0, z1), (x0, x1, br, .16 + br, z1 - F, z1)], "smooth", tr, .004); m.bx(x0, x1, br - .05, .16 + br, z0 - .02, z0 + .022, "rawwood", (.42, .30, .18), .006); x0, x1, z1 = x0 + F, x1 - F, z1 - F
    if tz: m.bx(x0, x1, br, .13 + br, z1 - tz - .05, z1 - tz, "smooth", tr, .004); n = max(3, round((x1 - x0) / .28)); sash(m, x0, x1, z1 - tz, z1, y - .01, tr, n, 1, .035, .035, .035); z1 = z1 - tz - .05
    if side:
        for a, b in (((x0, x0 + side), (x1 - side, x1)) if o.get("both", 1) else ((x0, x0 + side),)): m.bx(a, b, y, y + .04, z0 + .02, z0 + .62, "smooth", tr, .004); m.bx(a + .05, b - .05, y - .012, y + .01, z0 + .1, z0 + .54, "smooth", tr, .01); sash(m, a, b, z0 + .62, z1, y, tr, 1, 4, .04, .04, .04)
        m.boxes([(x0 + side, x0 + side + .05, br, .13 + br, z0, z1), (x1 - side - .05, x1 - side, br, .13 + br, z0, z1)] if o.get("both", 1) else [(x0 + side, x0 + side + .05, br, .13 + br, z0, z1)], "smooth", tr, .004); x0 = x0 + side + .05; x1 = x1 - side - .05 if o.get("both", 1) else x1
    leaf(m, x0 + .004, x1 - .004, z0 + .025, z1 - .004, y, c, k, o, h)
    if o.get("storm"): cs = (.74, .73, .69); sash(m, x0 - .01, x1 + .01, z0 + .02, z1, y - .05, cs, 1, 2, .07, .07, .20, .028); knob(m, x1 - .06, y - .05, z0 + 1.0, (.3, .3, .3))
    if o.get("light", 1):
        for q in ((o["x1"] + cw + .22,) if o.get("light", 1) == 1 else (o["x0"] - cw - .22, o["x1"] + cw + .22)): lantern(m, q, .002 if br else -.02, z0 + 1.72)
    q = o["x1"] + cw + .07 if o.get("light", 1) != 1 else o["x0"] - cw - .07; m.bx(q - .018, q + .018, -.028, 0, z0 + 1.08, z0 + 1.17, "brass", (.45, .36, .2), .004); m.lathe([(0, 0), (.007, 0), (.007, .004), (0, .006)], "smooth", (.8, .79, .7), 10, q, -.028, z0 + 1.125, axis="-y"); h.bells.append((m.M.copy() @ np.array([q, -.03, z0 + 1.125, 1.])).tolist())
    if o.get("mat", 1): m.bx((x0 + x1) / 2 - .36, (x0 + x1) / 2 + .36, -.62, -.16, z0 - .015 + o.get("matz", 0), z0 + .004 + o.get("matz", 0), "coir", r.choice([(.42, .30, .17), (.16, .15, .14), (.34, .20, .13)]), .003)
def leaf(m, x0, x1, z0, z1, y, c, k, o, h):
    W, H = x1 - x0, z1 - z0; d = .042; st = .115; X = lambda f: x0 + W * f; Z = lambda f: z0 + H * f; holes = []; pan = []; glz = []
    if k == "6p": xs = [(st, W / 2 - .05), (W / 2 + .05, W - st)]; pan = [(a, b, p, q) for a, b in xs for p, q in ((.25, .80), (.95, 1.55), (1.66, H - .12))]
    elif k == "4p": xs = [(st, W / 2 - .05), (W / 2 + .05, W - st)]; pan = [(a, b, p, q) for a, b in xs for p, q in ((.25, .82), (1.0, H - .13))]
    elif k == "craft": e = np.linspace(st, W - st, 4); glz = [(e[i] + .012, e[i + 1] - .012, H - .62, H - .14) for i in range(3)]; pan = [(e[0], W / 2 - .04, .25, H - .82), (W / 2 + .04, e[3], .25, H - .82)]
    elif k == "half": glz = [(st, W - st, .98, H - .13)]; pan = [(st, W / 2 - .04, .22, .84), (W / 2 + .04, W - st, .22, .84)]
    elif k == "lite": glz = [(st, W - st, .26, H - .13)]
    elif k == "oval": glz = [(W / 2 - .19, W / 2 + .19, .85, H - .25)]; pan = [(st, W - st, .22, .70)]
    elif k == "flush3": glz = [(W * .30, W * .70, H - .34 - i * .27, H - .17 - i * .27) for i in range(3)]
    ops = [op((a + b) / 2, p, b - a, q - p) for a, b, p, q in pan + glz]
    with m.at(x0, y, z0):
        flat(m, [(0, H), (W, H)], 0, H, ops, 0, "smooth", c, .7)
        for a, b, p, q in pan + glz:                                       # moulded edges
            for P in ([(a, 0, p), (b, 0, p), (b - .018, .016, p + .018), (a + .018, .016, p + .018)], [(b, 0, p), (b, 0, q), (b - .018, .016, q - .018), (b - .018, .016, p + .018)], [(b, 0, q), (a, 0, q), (a + .018, .016, q - .018), (b - .018, .016, q - .018)], [(a, 0, q), (a, 0, p), (a + .018, .016, p + .018), (a + .018, .016, q - .018)]): m.poly(P, "smooth", c, out=(0, -1, 0))
        for a, b, p, q in pan: m.bx(a + .016, b - .016, .012, .03, p + .016, q - .016, "smooth", c, .001); m.bx(a + .045, b - .045, .004, .03, p + .045, q - .045, "smooth", c, .007)
        for a, b, p, q in glz:
            panes(m, a + .015, b - .015, p + .015, q - .015, .02, 1, 1); nx, nz = o.get("dgrid", (1, 1)); B = [(a + (b - a) * i / nx - .011, a + (b - a) * i / nx + .011, .004, .03, p + .01, q - .01) for i in range(1, nx)] + [(a + .01, b - .01, .005, .03, p + (q - p) * i / nz - .011, p + (q - p) * i / nz + .011) for i in range(1, nz)]
            if B: m.boxes(B, "smooth", c, .003)
        if o.get("dcurt", 1) and any(q - p > .6 for *_, p, q in glz): a, b, p, q = glz[0]; cloth(m, a, b, p, q, .055, (.72, .70, .64), 1.)
        m.boxes([(0, .001, 0, d, 0, H), (W - .001, W, 0, d, 0, H)], "smooth", c, 0); m.bx(.02, W - .02, -.0015, 0, .02, .17, "brass", (.52, .42, .22), .0005) if o.get("kick") else None
        s = W - .065 if o.get("hand", 1) > 0 else .065; bc = o.get("hw", (.62, .47, .22)); knob(m, s, 0, .96, bc); m.lathe([(0, 0), (.027, 0), (.025, .010), (.012, .014), (0, .014)], "brass", bc, 14, s, 0, 1.14, axis="-y"); m.bx(s - .003, s + .003, -.02, -.012, 1.130, 1.150, "brass", tone(bc, .8), .001)
        if o.get("slot", 1) and k not in ("lite", "half"): m.bx(W / 2 - .14, W / 2 + .14, -.006, 0, .865, .925, "brass", bc, .003); m.bx(W / 2 - .115, W / 2 + .115, -.011, -.004, .878, .912, "brass", tone(bc, .9), .003)
        if o.get("knock", 1) and k in ("6p", "4p"): m.lathe([(0, 0), (.022, 0), (.018, .012), (0, .014)], "brass", bc, 12, W / 2, 0, 1.52, axis="-y"); m.tube([(W / 2 + .035 * math.sin(t), -.014, 1.48 - .045 * math.cos(t) + .01) for t in np.linspace(-2.6, 2.6, 13)], .005, "brass", bc, 6)
        m.boxes([(-.004 if o.get("hand", 1) > 0 else W - .004, .006 if o.get("hand", 1) > 0 else W + .006, -.008, .004, z, z + .09) for z in (.2, H / 2, H - .3)], "brass", tone(bc, .7), .002)
def lantern(m, x, y, z, s=1.):
    """black wall lantern: plate, arm, roof with a closed underside, four posts let into a frame above and below, a floor, and the candle standing on it"""
    k = (.030, .028, .026); a, b, z0, z1 = .054 * s, .040 * s, -.135 * s, .045 * s; cy = -.115 * s; w = .0045 * s
    with m.at(x, y, z, M=None):
        m.lathe([(0, 0), (.045 * s, 0), (.043 * s, .008), (.030 * s, .013), (0, .015)], "iron", k, 24, 0, .004, .12 * s, axis="-y"); m.tube([(0, 0, .12 * s), (0, -.030 * s, .150 * s), (0, -.070 * s, .172 * s), (0, cy * .92, .165 * s), (0, cy, .145 * s), (0, cy, .110 * s)], .006 * s, "iron", k, 10)
        with m.at(0, cy, 0):
            m.lathe([(.100 * s, z1 + .004), (.100 * s, z1 + .010), (.036 * s, z1 + .046 * s), (.020 * s, z1 + .052 * s), (.018 * s, z1 + .064 * s), (0, z1 + .070 * s)], "iron", k, 4, 0, 0, 0, a0=math.pi / 4, a1=math.pi * 2.25); m.bx(-.070 * s, .070 * s, -.070 * s, .070 * s, z1 - .002, z1 + .005, "iron", k, .001)
            for q, zz in ((a, z1 - .006 * s), (b, z0 + .010 * s)): m.boxes([(-q - w, q + w, -q - w, -q + w, zz - .005 * s, zz + .005 * s), (-q - w, q + w, q - w, q + w, zz - .005 * s, zz + .005 * s), (-q - w, -q + w, -q + w, q - w, zz - .005 * s, zz + .005 * s), (q - w, q + w, -q + w, q - w, zz - .005 * s, zz + .005 * s)], "iron", k, .0008)
            m.bx(-b - .008 * s, b + .008 * s, -b - .008 * s, b + .008 * s, z0 - .002 * s, z0 + .006 * s, "iron", k, .0015); m.lathe([(0, z0 - .022 * s), (.006 * s, z0 - .019 * s), (.008 * s, z0 - .012 * s), (.005 * s, z0 - .006 * s), (.012 * s, z0 - .001 * s)], "iron", k, 12)
            for i in range(4):
                t = math.pi / 4 + i * math.pi / 2; u = t + math.pi / 2; p = lambda R, tt, zz: (R * 1.41421 * math.cos(tt), R * 1.41421 * math.sin(tt), zz); m.beam(p(b, t, z0 + .004 * s), p(a, t, z1), 2 * w, 2 * w, "iron", k, up=(math.cos(t + math.pi / 4), math.sin(t + math.pi / 4), 0), bev=.0008); m.quads([[p(b - .001, t, z0 + .012 * s), p(b - .001, u, z0 + .012 * s), p(a - .001, u, z1 - .010 * s), p(a - .001, t, z1 - .010 * s)]], "glass")
            c = z0 + .006 * s; m.lathe([(.019 * s, c), (.020 * s, c + .003 * s), (.013 * s, c + .005 * s), (.0125 * s, c + .014 * s), (.0105 * s, c + .015 * s)], "brass", (.40, .31, .16), 16); m.lathe([(.0095 * s, c + .003 * s), (.0095 * s, c + .082 * s), (.0085 * s, c + .085 * s), (.004 * s, c + .086 * s)], "smooth", (.70, .67, .56), 14); m.lathe([(.0045 * s, c + .085 * s), (.0085 * s, c + .097 * s), (.0095 * s, c + .106 * s), (.0065 * s, c + .122 * s), (.0015 * s, c + .136 * s), (0, c + .137 * s)], "gloss", (.62, .60, .53), 14)
def digits(m, txt, x, y, z, s, col, h): h.text.append((m.M.copy(), str(txt), x, y, z, s, col))
def garage(m, o, h):
    """sectional door: 4 rows of pressed panels, one row glazed"""
    r = m.rng; x0, x1, z0, z1 = o["x0"], o["x1"], o["z0"], o["z1"]; tr = h.trim; c = o.get("col", tone(h.trim, .97)); cw = .11; y = .09 + h.recess; W = x1 - x0; n = 4; nx = max(3, round(W / .62)); wd = o.get("glz", 3)
    m.boxes([(x0 - cw, x0, -.03, .03, z0, z1), (x1, x1 + cw, -.03, .03, z0, z1), (x0 - cw - .015, x1 + cw + .015, -.036, .03, z1, z1 + .15), (x0, x0 + .02, 0, .2, z0, z1), (x1 - .02, x1, 0, .2, z0, z1), (x0, x1, 0, .2, z1 - .02, z1)], "smooth", tr, .005); m.bx(x0 - cw - .03, x1 + cw + .03, -.06, 0, z1 + .15, z1 + .172, "smooth", tr, .004); H = (z1 - .02 - z0) / n; w = W / nx
    for i in range(n):
        a, b = z0 + i * H + .004, z0 + (i + 1) * H - .002; g = wd == i and o.get("glass", 1); ops = [op(x0 + (j + .5) * w, a + .10, w - .15, b - a - .19) for j in range(nx)]
        with m.at(0, y, 0): flat(m, [(x0, b), (x1, b)], a, b, ops, 0, "smooth", c, .8); m.quads([[(x0, 0, a), (x1, 0, a), (x1, .03, a), (x0, .03, a)]], "smooth", tone(c, .7), out=(0, 0, -1)); m.quads([[(x0, 0, b), (x1, 0, b), (x1, .03, b), (x0, .03, b)]], "smooth", tone(c, .9), out=(0, 0, 1))
        for q in ops:
            with m.at(0, y, 0):
                a0, b0, p, s = q["x0"], q["x1"], q["z0"], q["z1"]; e = .016
                for P in ([(a0, 0, p), (b0, 0, p), (b0 - e, .012, p + e), (a0 + e, .012, p + e)], [(b0, 0, p), (b0, 0, s), (b0 - e, .012, s - e), (b0 - e, .012, p + e)], [(b0, 0, s), (a0, 0, s), (a0 + e, .012, s - e), (b0 - e, .012, s - e)], [(a0, 0, s), (a0, 0, p), (a0 + e, .012, p + e), (a0 + e, .012, s - e)]): m.poly(P, "smooth", c, out=(0, -1, 0))
                if g: panes(m, a0 + e, b0 - e, p + e, s - e, .012, 1, 1); m.boxes([(a0 + (b0 - a0) / 2 - .008, a0 + (b0 - a0) / 2 + .008, .002, .014, p + .01, s - .01)], "smooth", c, .002)
                else: m.bx(a0 + e, b0 - e, .003, .013, p + e, s - e, "smooth", c, .010)
    m.bx(x0, x1, y - .004, y + .03, z0 - .02, z0 + .012, "rubber", (.045, .044, .042), .004); m.bx((x0 + x1) / 2 - .09, (x0 + x1) / 2 + .09, y - .035, y - .012, z0 + H * .5, z0 + H * .5 + .03, "iron", (.05, .048, .045), .006); m.bx(x0, x1, y + .28, y + .30, z0, z1 + .1, "dark", (.03, .03, .03), 0)
def rail(m, p, q, col, zt=.86, kind="sq", gap=.105, posts=False, mat="smooth"):
    """balustrade from p to q (floor points), top rail at zt"""
    p, q = A(*p), A(*q); d = q - p; L = np.linalg.norm(d[:2]); u = d / L; up = A(0, 0, 1)
    m.beam(p + up * (zt - .03), q + up * (zt - .03), .085, .038, mat, col, bev=.01); m.beam(p + up * (zt - .075), q + up * (zt - .075), .045, .05, mat, col); m.beam(p + up * .10, q + up * .10, .055, .05, mat, col); n = max(2, round(L / gap)); xs = (np.arange(n) + .5) / n
    if kind == "sq":
        for t in xs: a = p + d * t; m.bx(a[0] - .017, a[0] + .017, a[1] - .017, a[1] + .017, a[2] + .12, a[2] + zt - .09, mat, col, .002, "z")
    else:
        H = zt - .21
        for t in xs: a = p + d * t; m.bx(a[0] - .02, a[0] + .02, a[1] - .02, a[1] + .02, a[2] + .12, a[2] + .22, mat, col, .002, "z"); m.bx(a[0] - .02, a[0] + .02, a[1] - .02, a[1] + .02, a[2] + zt - .20, a[2] + zt - .09, mat, col, .002, "z"); m.lathe([(.014, 0), (.02, .015), (.012, .03), (.021, .12), (.013, H - .32 + .05), (.019, H - .28 + .07), (.013, H - .20 + .1), (.014, H - .08)], mat, col, 8, a[0], a[1], a[2] + .22, cap=False)
def post(m, x, y, z0, z1, col, kind="box", w=.16, mat="smooth"):
    if kind == "box": m.bx(x - w / 2, x + w / 2, y - w / 2, y + w / 2, z0, z1, mat, col, .006, "z"); m.boxes([(x - w / 2 - .025, x + w / 2 + .025, y - w / 2 - .025, y + w / 2 + .025, z0, z0 + .14), (x - w / 2 - .02, x + w / 2 + .02, y - w / 2 - .02, y + w / 2 + .02, z1 - .16, z1 - .13), (x - w / 2 - .035, x + w / 2 + .035, y - w / 2 - .035, y + w / 2 + .035, z1 - .06, z1)], mat, col, .006)
    elif kind == "turned":
        b = w * .5; H = z1 - z0; m.bx(x - b, x + b, y - b, y + b, z0, z0 + .75, mat, col, .005, "z"); m.bx(x - b, x + b, y - b, y + b, z1 - .55, z1, mat, col, .005, "z"); L = H - 1.30; m.lathe([(b * .8, 0), (b * 1.0, .03), (b * .55, .07), (b * .95, .14), (b * .62, .22), (b * .72, L * .5), (b * .56, L - .20), (b * .92, L - .12), (b * .55, L - .06), (b * .98, L - .02), (b * .8, L)], mat, col, 16, x, y, z0 + .75, cap=False)
    elif kind == "round":
        R = w * .5; H = z1 - z0; m.bx(x - R * 1.35, x + R * 1.35, y - R * 1.35, y + R * 1.35, z0, z0 + .07, mat, col, .006); m.lathe([(R * 1.28, .07), (R * 1.30, .10), (R * 1.12, .13), (R, .17), (R * 1.0, H * .4), (R * .84, H - .22), (R * .95, H - .20), (R * .84, H - .18), (R * .86, H - .11), (R * 1.18, H - .07)], mat, col, 24, x, y, z0, cap=False); m.bx(x - R * 1.3, x + R * 1.3, y - R * 1.3, y + R * 1.3, z1 - .07, z1, mat, col, .006)
    elif kind == "taper":                                                   # bungalow: tapered box on a masonry pier, pier drawn by the porch
        a, b = w * .5, w * .34; V = lambda k, z: [(x - k, y - k, z), (x + k, y - k, z), (x + k, y + k, z), (x - k, y + k, z)]; p, q = V(a, z0), V(b, z1 - .1); [m.quads([[p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]]], mat, col, uvo="z") for i in range(4)]; m.bx(x - b - .04, x + b + .04, y - b - .04, y + b + .04, z1 - .11, z1, mat, col, .008); m.bx(x - a - .02, x + a + .02, y - a - .02, y + a + .02, z0, z0 + .06, mat, col, .008)
def steps(m, x, y, z0, z1, w, col, kind="wood", tread=.29, side=None, wall=None, rails=None, gz=None, n=None):
    """stairs going down towards -y, starting at the edge y (floor height z1), foot on z0. returns y of the last riser"""
    H = z1 - z0; n = n or max(1, math.ceil(H / .185)); rh = H / n; k = n - 1
    for i in range(n - 1):
        zt = z1 - rh * (i + 1); a = y - tread * (i + 1)
        if kind == "wood": m.boxes([(x - w / 2 - .02, x + w / 2 + .02, a - .03, a + tread / 2 - .004, zt - .038, zt), (x - w / 2 - .02, x + w / 2 + .02, a + tread / 2, a + tread - .01, zt - .038, zt)], "smooth" if side is None else side, col, .005); m.bx(x - w / 2, x + w / 2, a + tread - .02, a + tread, zt, zt + rh - .038, "smooth", wall or WHITE, .002)
        else: m.bx(x - w / 2, x + w / 2, a, y + .02, z0 - .3, zt, kind, col, .012)
    a = y - tread * k
    if kind == "wood":
        m.bx(x - w / 2, x + w / 2, a - .0, a + .02, z0 - .05, z0 + rh - .038, "smooth", wall or WHITE, .002)
        for s in (-1, 1): X = x + s * w / 2; [m.poly([(X + q, y, z1 - .04), (X + q, y, z0 - .1), (X + q, a, z0 - .1), (X + q, a, z0 + rh - .04)], "smooth", wall or WHITE, out=(s, 0, 0)) for q in (0,)]; m.beam((X, y, z1 - .10), (X, a - .02, z0 + rh - .10), .03, .10, "smooth", wall or WHITE)
    if rails:
        for s in (-1, 1):
            X = x + s * (w / 2 - .04)
            if rails == "iron":
                p, q = (X, y - .05, z1), (X, a - .12, z0); m.tube([(p[0], p[1], p[2] - .02), (p[0], p[1], p[2] + .88), (q[0], q[1], q[2] + .9), (q[0], q[1], q[2])], .014, "iron", (.032, .031, .030), 7); d = A(*q) - A(*p)
                for t in np.linspace(0, 1, max(3, int(np.hypot(*d[1:]) / .13)))[1:-1]: b = A(*p) + d * t; m.tube([b + A(0, 0, .06), b + A(0, 0, .885)], .007, "iron", (.032, .031, .030), 5)
                m.tube([A(*p) + A(0, 0, .08), A(*q) + A(0, 0, .08)], .009, "iron", (.032, .031, .030), 5)
            else: m.bx(X - .05, X + .05, a - .16, a - .06, z0 - .1, z0 + .95, "smooth", rails, .006, "z"); m.bx(X - .065, X + .065, a - .175, a - .045, z0 + .95, z0 + .985, "smooth", rails, .008); rail(m, (X, y - .02, z1), (X, a - .10, z0 + .02), rails, .86)
    return a
