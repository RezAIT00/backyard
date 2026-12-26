"""Roofs: real shingles course by course, ridge caps, boxed eaves, rakes, gutters, downpipes, vents, chimneys. Drawn in house coordinates."""
import numpy as np, math
from parts import *
def shingles(m, pts, col, kind="arch", sag=.010, exp=None, deck=True, moss=0.):
    """roof plane. pts = convex polygon, the first edge is the eave, left to right seen from outside. Every tab is a real piece"""
    P = np.asarray(pts, float); u = P[1] - P[0]; W = np.linalg.norm(u); u = u / W; nrm = None
    for i in range(2, len(P)):
        nrm = np.cross(u, P[i] - P[0])
        if np.linalg.norm(nrm) > 1e-6: break
    nrm /= np.linalg.norm(nrm); nrm = nrm if nrm[2] > 0 else -nrm; v = np.cross(nrm, u); Q = np.stack([(P - P[0]) @ u, (P - P[0]) @ v], 1); r = m.np; top = Q[:, 1].max(); ph = r.uniform(0, 6, 3)
    if kind == "metal":                                                     # standing seam
        m.poly(P, "smooth", col, out=nrm); xs = np.arange(Q[:, 0].min() + .02, Q[:, 0].max(), .42)
        for x in xs:
            y = _cross(Q, x)
            if y: a, b = P[0] + u * x + v * y[0], P[0] + u * x + v * y[1]; m.beam(a + nrm * .016, b + nrm * .016, .022, .034, "smooth", tone(col, 1.05), up=nrm, bev=.004)
        return
    e = exp or dict(arch=.143, tab=.127, slate=.20, wood=.14)[kind]; n = max(1, round(top / e)); e = top / n; F, NF, C, B, S = [], [], [], [], []; bend = lambda a, b: sag * (np.sin(a * .9 + ph[0]) * .5 + np.sin(b * 1.7 + ph[1]) * .3 + .35 * np.sin(a * 2.4 + b + ph[2])) * np.minimum(1, b / .6) * np.minimum(1, (top - b) / .6)
    pos = lambda a, b, h: P[0] + u * a[:, None] + v * b[:, None] + nrm * (h + bend(a, b))[:, None]; col = np.asarray(col, float)
    for j in range(n):
        b0, b1 = j * e, (j + 1) * e; i0, i1 = _row(Q, b0 + 1e-4), _row(Q, b1 - 1e-4)
        if i0 is None or i1 is None: continue
        ex = .03 if j == 0 else 0; lo, hi = i0
        if kind == "tab": off = (j % 2) * .1525 + r.normal(0, .004); x = np.arange(lo - off, hi, .305); gap = .005; t = np.full(len(x), .006); k = r.normal(1, .06, len(x))
        elif kind == "slate": x = lo - (j % 2) * .12 + np.arange(0, hi - lo + .3, .24) + r.normal(0, .004, len(np.arange(0, hi - lo + .3, .24))); gap = .003; t = r.uniform(.007, .012, len(x)); k = r.normal(1, .13, len(x))
        elif kind == "wood": x = lo - .1 + np.cumsum(r.uniform(.08, .2, int((hi - lo) / .08) + 3)); x = x[x < hi]; gap = .004; t = r.uniform(.008, .018, len(x)); k = r.normal(1, .12, len(x))
        else: x = lo - .1 + np.cumsum(r.uniform(.09, .30, int((hi - lo) / .09) + 3)); x = x[x < hi]; gap = 0.; t = np.where(np.arange(len(x)) % 2 == int(r.integers(2)), .012, .005); k = r.normal(1, .085, len(x)) * np.where(t > .008, 1.05, .90)
        l = np.clip(np.concatenate([[lo], x[(x > lo + .03) & (x < hi - .03)]]), lo, hi); q = len(l); h = np.concatenate([l[1:] - gap, [hi]]); t, k = np.resize(t, q), np.resize(k, q); wm = r.normal(0, .025, q); c = col[None] * k[:, None] * np.stack([1 + wm, np.ones(q), 1 - wm], 1); l1, h1 = np.clip(l, *i1), np.clip(h, *i1); y0 = np.full(q, b0 - ex) + (r.uniform(-.004, .004, q) if kind in ("wood", "slate") else 0); y1 = np.full(q, b1 + .012); z1 = np.full(q, .0015)
        a, b, cc, d = pos(l, y0, t), pos(h, y0, t), pos(h1, y1, z1), pos(l1, y1, z1); F.append(np.stack([a, b, cc, d], 1)); C.append(np.repeat(c[:, None], 4, 1) * np.array([1.0, 1.0, .62, .62])[None, :, None]); a0, b0_ = pos(l, y0, 0 * t - .002), pos(h, y0, 0 * t - .002); B.append(np.stack([a0, b0_, b, a], 1)); S.append(c)
        f = pos(l, y0, 0 * t); g = pos(l1, y1, 0 * t); F.append(np.stack([f, a, d, g], 1)); C.append(np.repeat(c[:, None], 4, 1) * .55); f = pos(h, y0, 0 * t); g = pos(h1, y1, 0 * t); F.append(np.stack([b, f, g, cc], 1)); C.append(np.repeat(c[:, None], 4, 1) * .55)
    F, C, B, S = map(np.concatenate, (F, C, B, S)); uv = np.stack([(F - P[0]) @ u, (F - P[0]) @ v], -1); mt = "slate" if kind == "slate" else "rawwood" if kind == "wood" else "granule"; ln = np.linalg.norm(np.cross(F[:, 2] - F[:, 0], F[:, 3] - F[:, 1]), axis=1); k = ln > 2e-5; m.quads(F[k], mt, C[k], uv=uv[k]); uv = np.stack([(B - P[0]) @ u, (B - P[0]) @ nrm], -1); m.quads(B, mt, S * .8, uv=uv)
    if deck:                                                                # boards: seen from above between the shingles, and from below (without it daylight sparkled through)
        m.poly(P - nrm * .004, "dark", (.08, .08, .08), out=nrm); m.poly(P - nrm * .010, "dark", (.10, .085, .07), out=-nrm); i0 = _row(Q, 1e-4)
        if i0: a, b = pos(np.array(i0), np.full(2, -.0295), np.full(2, -.0022)), pos(np.array(i0), np.full(2, .012), np.full(2, -.0022)); m.quads([[a[0], a[1], b[1], b[0]]], "dark", (.07, .07, .065), out=-nrm)
def _row(Q, y):
    x = []
    for (ax, ay), (bx, by) in zip(Q, np.roll(Q, -1, 0)):
        if (ay - y) * (by - y) <= 0 and ay != by: x.append(ax + (bx - ax) * (y - ay) / (by - ay))
    return (min(x), max(x)) if len(x) >= 2 and max(x) - min(x) > .015 else None
def _cross(Q, x): return _row(Q[:, ::-1], x)
def caps(m, p, q, w1, w2, col, kind="arch"):
    """ridge or hip: overlapping bent shingles. w1, w2 = unit vectors down the two sides"""
    p, q, w1, w2 = map(lambda x: np.asarray(x, float), (p, q, w1, w2)); L = np.linalg.norm(q - p); d = (q - p) / L; n = max(1, int(L / .14)); r = m.np; up = -(w1 + w2); up /= max(np.linalg.norm(up), 1e-6); F, C, B = [], [], []
    for i in range(n):
        a, b = p + d * L * i / n, p + d * (L * (i + 1) / n + .02); k = r.normal(1, .08); h0, h1 = .018 + r.uniform(0, .004), .006
        for w in (w1, w2):
            wv = .155 * w; F.append([a + up * h0, a + wv + up * h0 * .8, b + wv + up * h1 * .6, b + up * h1]); C.append(np.asarray(col) * k * (1.0 if w is w1 else .97)); B.append([a, a + wv - up * .002, a + wv + up * h0 * .8, a + up * h0]); B.append([a + wv - up * .003, b + wv - up * .003, b + wv + up * h1 * .6, a + wv + up * h0 * .8])
    F, C, B = np.array(F), np.array(C), np.array(B); m.quads(F, "slate" if kind == "slate" else "granule", C, out=np.tile(up, (len(F), 1)) + np.tile(np.stack([w1, w2]), (len(F) // 2, 1)) * .5); m.quads(B, "granule", np.repeat(C, 2, 0) * .7)
KG = [(.012, 0.), (.012, -.118), (.072, -.118), (.084, -.095), (.084, -.066), (.112, -.036), (.116, -.004), (.104, 0.)]     # K-style gutter, x = outward
def gutter(m, p, q, col, ends=True, leaves=True):
    """p -> q runs so that the outside is on the right hand"""
    m.sweep(KG, [p, q], "smooth", col, False); p, q = A(*p), A(*q); d = (q - p) / np.linalg.norm(q - p); o = np.cross(d, [0, 0, 1.]); L = np.linalg.norm(q - p)
    for e in (p, q): m.poly([e + o * a + A(0, 0, b) for a, b in KG], "smooth", col, out=(d if e is q else -d))
    m.sweep([(.012, 0), (.012, -.004), (.108, -.004), (.108, 0)], [p + d * .001, p + d * .02], "smooth", col, False)
    m.quads([[p + d * .003 + o * .014 + A(0, 0, -.072), q - d * .003 + o * .014 + A(0, 0, -.072), q - d * .003 + o * .0815 + A(0, 0, -.072), p + d * .003 + o * .0815 + A(0, 0, -.072)]], "soil", (.5, .42, .32), out=(0, 0, 1))
DP = [(.033 * math.copysign(1, a) if abs(a) > .5 else a * .05, b) for a, b in ((-1, -.022), (-.4, -.024), (-.2, -.019), (.2, -.019), (.4, -.024), (1, -.022), (1, .022), (.4, .024), (.2, .019), (-.2, .019), (-.4, .024), (-1, .022))]
def downpipe(m, x, y, zt, wy, zb, col, sg=-1, splash=True):
    """gutter outlet at (x, y, zt), pipe runs on the wall plane y = wy, sg = outside direction in y"""
    w = wy + sg * .035; drop = max(.18, abs(y - w) * .9); path = [(x, y, zt), (x, y, zt - .10), (x, w, zt - .10 - drop), (x, w, zb + .22), (x, w + sg * .28, zb + .07)]; path = [p for i, p in enumerate(path) if i == 0 or np.linalg.norm(A(*p) - A(*path[i - 1])) > .01]
    m.sweep([(a * 1.0, b) for a, b in DP], [(p[0], p[1], p[2]) for p in path], "smooth", col, True, True, up=(1e-3, sg * 1., 1e-3)); H = zt - drop - zb
    for z in np.arange(zb + .5, zt - drop - .2, max(1.2, H / 2.2)): m.bx(x - .046, x + .046, w - .026, w + .026, z, z + .022, "smooth", tone(col, .92), .002)
    if splash: m.boxes([(x - .15, x + .15, min(w + sg * .15, w + sg * .85), max(w + sg * .15, w + sg * .85), zb - .04, zb + .02), (x - .15, x - .11, min(w + sg * .15, w + sg * .85), max(w + sg * .15, w + sg * .85), zb, zb + .06), (x + .11, x + .15, min(w + sg * .15, w + sg * .85), max(w + sg * .15, w + sg * .85), zb, zb + .06)], "concrete", (.8, .78, .74), .01)
T = .17                                                                    # roof edge thickness
def gable(h, r, ze, pitch, axis="x", ov=.36, rk=.30, kind=None, col=None, gut="fb", ends=(1, 1), ridge=None, zb=None, heel=.15, soffit="box", down=(), base=None, brk=False, R=None, inset=(0, 0)):
    """gable or saltbox roof over rect r. returns (ridge z, wall profile S or W end, profile other end). axis = ridge direction. ridge = distance of the ridge line from the front eave wall (saltbox), zb = rear eave height. gut: f front, b back. down: list of (x fraction 0..1, 'f'|'b')"""
    m = R or h.R; kind, col, tr = kind or h.roofk, col or h.roofc, h.trim; x0, x1, y0, y1 = r; W, D = (x1 - x0, y1 - y0) if axis == "x" else (y1 - y0, x1 - x0); yr = D / 2 if ridge is None else ridge; zr = ze + pitch * yr; zb = ze if zb is None else zb; pb = (zr - zb) / (D - yr)
    M = trans(x0, y0, 0) if axis == "x" else trans(x1, y0, 0) @ rotz(math.pi / 2)            # axis y: local x = +y, local y = -x (the 'front' eave then is the +x side)
    with m.at(M=M):
        a0, a1 = -rk * ends[0], W + rk * ends[1]; zt = zr + heel; g = lambda x, y: y
        for sg, p, ew, yw, e_ in ((1, pitch, ze, 0., "f"), (-1, pb, zb, D, "b")):
            ye = yw - sg * ov; zE = ew + heel - p * ov; k = math.hypot(1, p); n = A(0, -sg * p, 1) / k; lo, hi = (a0, a1) if sg > 0 else (a1, a0); shingles(m, [(lo, ye, zE), (hi, ye, zE), (hi, yr, zt), (lo, yr, zt)], col, kind); th = T * .95
            m.beam((a0, ye - sg * -.011, zE - .085), (a1, ye + sg * .011, zE - .085), .022, .155, "smooth", tr); m.beam((a0, ye - sg * .004, zE - .006), (a1, ye - sg * .004, zE - .006), .03, .012, "galv", (.8, .8, .78), bev=.002)
            for x, s2, on in ((a0, -1, ends[0]), (a1, 1, ends[1])):
                if not on: continue
                xq = x - s2 * (.011 if sg > 0 else .0135); q0, q1 = A(xq, ye, zE) - n * .088, A(xq, yr, zt) - n * .088; m.beam(q0, q1, .022, .165, "smooth", tr, up=n, ext=.0); m.beam(q0 + n * .066 + A(s2 * .016, 0, 0), q1 + n * .066 + A(s2 * .016, 0, 0), .032, .045, "smooth", tr, up=n); xw = 0 if s2 < 0 else W
                m.quads([[(xw, ye, zE - .165), (x, ye, zE - .165), (x, yr, zt - .165 * 1.0), (xw, yr, zt - .165)]], "smooth", tone(tr, .93), out=-n)
                if soffit == "box": zs = zE - .16; xs_ = x - s2 * .006; m.poly([(xs_, ye, zs), (xs_, yw + sg * .05, zs), (xs_, yw + sg * .05, zE + p * (ov + .05) - .15)], "smooth", tr, out=(s2, 0, 0)); m.poly([(xw + s2 * .02, yw + sg * .05, zs), (x, yw + sg * .05, zs), (x, yw + sg * .05, zE + p * (ov + .05) - .15), (xw + s2 * .02, yw + sg * .05, zE + p * (ov + .05) - .15)], "smooth", tr, out=(0, sg, 0))
                if brk:                                                     # bungalow knee braces under the rake
                    for f in ((.12, .5, .88) if sg > 0 else ()):
                        yb = D * f; zb_ = min(ze + pitch * yb, zb + pb * (D - yb)) - .10; m.bx(min(xw, x - s2 * .03), max(xw, x - s2 * .03), yb - .045, yb + .045, zb_ - .10, zb_, "smooth", tr, .006); m.bx(min(xw, xw + s2 * .09), max(xw, xw + s2 * .09), yb - .045, yb + .045, zb_ - .62, zb_, "smooth", tr, .006); m.beam((xw + s2 * .05, yb, zb_ - .55), (x - s2 * .07, yb, zb_ - .08), .07, .07, "smooth", tr)
            if soffit == "box":
                zs = zE - .16; m.quads([[(a0, ye, zs), (a1, ye, zs), (a1, yw, zs), (a0, yw, zs)]], "smooth", tone(tr, .95), out=(0, 0, -1)); n_ = int(W / 1.6); m.boxes([(W * (i + .5) / n_ - .2, W * (i + .5) / n_ + .2, min(yw - sg * ov * .35, yw - sg * ov * .65), max(yw - sg * ov * .35, yw - sg * ov * .65), zs - .006, zs + .001) for i in range(n_)], "smooth", tone(tr, .8), .002); m.bx(0, W, min(yw, yw - sg * .024), max(yw, yw - sg * .024), zs - .14, zs, "smooth", tr, .004)
            else:                                                           # open eaves with rafter tails
                m.quads([[(a0, ye, zE - .03), (a1, ye, zE - .03), (a1, yw + sg * .1, zE + p * (ov + .1) - .03), (a0, yw + sg * .1, zE + p * (ov + .1) - .03)]], "smooth", tone(tr, .9), out=-n); n_ = max(2, int(W / .6)); [m.beam((W * (i + .5) / n_, ye + sg * .03, zE - .10), (W * (i + .5) / n_, yw + sg * .1, zE + p * (ov + .07) - .10), .045, .13, "smooth", tr, up=n) for i in range(n_)]
            if e_ in gut:
                zg = zE - .012; a, b = (a0 + .02, ye, zg), (a1 - .02, ye, zg); a, b = (a, b) if sg > 0 else (b, a); gutter(m, a, b, h.gutc)
                for f, side in down:
                    if side == e_: xx = .22 + (W - .44) * f; downpipe(m, xx, ye - sg * .06, zg - .10, yw, (h.zg(M, xx, yw) if base is None else base), h.gutc, -sg)
        kk = math.hypot(1, pitch), math.hypot(1, pb); caps(m, (a0, yr, zt + .004), (a1, yr, zt + .004), (0, -1 / kk[0], -pitch / kk[0]), (0, 1 / kk[1], -pb / kk[1]), tone(col, .97), kind) if kind != "metal" else m.beam((a0, yr, zt + .02), (a1, yr, zt + .02), .16, .05, "smooth", col)
    prof = [(0, ze), (yr, zr), (D, zb)]; rev = [(D - a, b) for a, b in prof[::-1]]; return (zr, prof, rev)             # E end reads 0..D from the front, W end the other way round
def hip(h, r, ze, pitch, ov=.42, kind=None, col=None, heel=.12, gut=True, flat_top=None, down=(), R=None, brackets=0, soff=True, sides="SENW"):
    """hipped roof. flat_top = height above ze where it is cut off (Italianate, mansard top)"""
    m = R or h.R; kind, col, tr = kind or h.roofk, col or h.roofc, h.trim; x0, x1, y0, y1 = r; X0, X1, Y0, Y1 = x0 - ov, x1 + ov, y0 - ov, y1 + ov; w, d = X1 - X0, Y1 - Y0; zE = ze + heel - pitch * ov; s = min(w, d) / 2
    if flat_top is not None: s = min(s - .01, (ze + flat_top - zE) / pitch)
    zt = zE + pitch * s; I = (X0 + s, X1 - s, Y0 + s, Y1 - s); c = [(X0, Y0, zE), (X1, Y0, zE), (X1, Y1, zE), (X0, Y1, zE)]; t = [(I[0], I[2], zt), (I[1], I[2], zt), (I[1], I[3], zt), (I[0], I[3], zt)]
    for i, sd in enumerate("SENW"):
        j = (i + 1) % 4; P = [c[i], c[j]] + ([t[j]] if np.allclose(t[i], t[j]) else [t[j], t[i]])
        if sd in sides: shingles(m, P, col, kind)
    k = math.hypot(1, pitch); dn = {"S": (0, -1 / k, -pitch / k), "E": (1 / k, 0, -pitch / k), "N": (0, 1 / k, -pitch / k), "W": (-1 / k, 0, -pitch / k)}
    for i, (a, b) in enumerate((("W", "S"), ("S", "E"), ("E", "N"), ("N", "W"))):
        e = A(*t[i]) - A(*c[i]); e /= np.linalg.norm(e); wa, wb = (A(*dn[q]) for q in (a, b)); fx = lambda q, wv: (lambda z: z / np.linalg.norm(z))(wv - e * (wv @ e)); caps(m, A(*c[i]) + A(0, 0, .004), A(*t[i]) + A(0, 0, .004), fx(a, wa), fx(b, wb), tone(col, .97), kind)
    if flat_top is None:
        if w > d + .02: caps(m, t[0], t[1], dn["S"], dn["N"], tone(col, .97), kind)
        elif d > w + .02: caps(m, t[0], t[3], dn["W"], dn["E"], tone(col, .97), kind)
    else: m.quads([t], "granule", tone(col, .8), out=(0, 0, 1)); [m.beam(t[i], t[(i + 1) % 4], .10, .07, "smooth", tr) for i in range(4)]
    P = [c[i] for i in range(4)] + [c[0]]
    for a, b, o in zip(P, P[1:], ((0, -1), (1, 0), (0, 1), (-1, 0))): a, b = A(*a), A(*b); u = (b - a) / np.linalg.norm(b - a); off = A(o[0], o[1], 0) * -.011; m.beam(a + off + A(0, 0, -.085), b + off + A(0, 0, -.085), .022, .155, "smooth", tr); gutter(m, a + A(0, 0, -.012), b + A(0, 0, -.012), h.gutc) if gut else m.beam(a - off * 2 + A(0, 0, -.03), b - off * 2 + A(0, 0, -.03), .03, .05, "smooth", tr)
    if soff: zs = zE - .16; m.quads([[(X0, Y0, zs), (X1, Y0, zs), (x1, y0, zs), (x0, y0, zs)], [(X1, Y0, zs), (X1, Y1, zs), (x1, y1, zs), (x1, y0, zs)], [(X1, Y1, zs), (X0, Y1, zs), (x0, y1, zs), (x1, y1, zs)], [(X0, Y1, zs), (X0, Y0, zs), (x0, y0, zs), (x0, y1, zs)]], "smooth", tone(tr, .95), out=(0, 0, -1))
    if brackets:
        zs = zE - .16
        for kf in "SEW":
            M, L = face(r, kf)
            with m.at(M=M):
                m.bx(-.02, L + .02, -.03, 0, zs - .42, zs, "smooth", tr, .006); n = max(2, round(L / 1.1)); xs = [q for i in range(n + 1) for q in ([L * i / n] if i in (0, n) else [L * i / n - .09, L * i / n + .09])]
                for x in xs: x = min(max(x, .06), L - .06); m.poly([(x - .035, -.03, zs), (x - .035, -ov * .82, zs), (x - .035, -ov * .82, zs - .07), (x - .035, -ov * .45, zs - .16), (x - .035, -.10, zs - .36), (x - .035, -.03, zs - .40)], "smooth", tr, out=(-1, 0, 0)); m.poly([(x + .035, -.03, zs), (x + .035, -ov * .82, zs), (x + .035, -ov * .82, zs - .07), (x + .035, -ov * .45, zs - .16), (x + .035, -.10, zs - .36), (x + .035, -.03, zs - .40)], "smooth", tr, out=(1, 0, 0)); q = [(-ov * .82, zs), (-ov * .82, zs - .07), (-ov * .45, zs - .16), (-.10, zs - .36), (-.03, zs - .40)]; m.quads([[(x - .035, a[0], a[1]), (x + .035, a[0], a[1]), (x + .035, b[0], b[1]), (x - .035, b[0], b[1])] for a, b in zip(q, q[1:])], "smooth", tr, out=(0, -1, -.5))
    for kf, f in down:
        M, L = face(r, kf)
        with m.at(M=M): xx = .2 + (L - .4) * f; downpipe(m, xx, -ov - .06, zE - .11, 0, h.zg(M, xx, 0), h.gutc, -1)
    return zE + pitch * (s if flat_top is None else s)
def shed(h, x0, x1, y0, y1, zlow, zhigh, kind=None, col=None, R=None, gut=True, ends=(.2, .2), front=.25, soffit=True):
    """lean-to: low edge at y0 (front), high edge at y1"""
    m = R or h.R; kind, col, tr = kind or h.roofk, col or h.roofc, h.trim; a, b = x0 - ends[0], x1 + ends[1]; p = (zhigh - zlow) / (y1 - y0); ye = y0 - front; zE = zlow - p * front; shingles(m, [(a, ye, zE), (b, ye, zE), (b, y1, zhigh), (a, y1, zhigh)], col, kind); m.beam((a, ye + .011, zE - .075), (b, ye + .011, zE - .075), .022, .14, "smooth", tr)
    for x, s in ((a, 1), (b, -1)): m.beam((x + s * .011, ye, zE - .075), (x + s * .011, y1, zhigh - .075), .022, .14, "smooth", tr); m.poly([(x + s * .02, ye, zE - .13), (x + s * .02, y1, zE - .13), (x + s * .02, y1, zhigh - .1)], "smooth", tr, out=(-s, 0, 0))
    if soffit: m.quads([[(a, ye, zE - .13), (b, ye, zE - .13), (b, y1, zE - .13), (a, y1, zE - .13)]], "smooth", tone(tr, .95), out=(0, 0, -1))
    if gut: gutter(m, (a + .01, ye, zE - .012), (b - .01, ye, zE - .012), h.gutc)
    m.beam((a, y1 + .0, zhigh + .02), (b, y1, zhigh + .02), .05, .012, "galv", (.6, .6, .6)); return zE
def chimney(h, x, y, z0, z1, w, d, B=None, mat=None, col=None, pots=1):
    m = B or h.B; mt, c = mat or h.chim[0], col or h.chim[1]; r = (x - w / 2, x + w / 2, y - d / 2, y + d / 2)
    for k in "SENW":
        M, L = face(r, k)
        with m.at(M=M): flat(m, [(0, z1), (L, z1)], z0, z1, [], 0, mt, c, .5, uv0={"S": 0, "E": w, "N": w + d, "W": 0}[k] + x * .37)
    for i, (o, a, b) in enumerate(((.035, -.30, -.225), (.07, -.225, -.15), (.045, -.15, -.075))): q = [(r[0] - o, r[1] + o, r[2] - o, r[3] + o, z1 + a, z1 + b)]; m.boxes(q, *((mt, tone(c, .94)) if mt.startswith("brick") else ("clay", tone(c, .9 if mt != "stucco" else .8))), .006)
    m.bx(r[0] - .05, r[1] + .05, r[2] - .05, r[3] + .05, z1 - .075, z1 + .02, "concrete", (.75, .73, .70), .015)
    for i in range(pots): px = x + (i - (pots - 1) / 2) * w / pots; m.lathe([(.125, 0), (.135, .02), (.115, .05), (.10, .30), (.125, .34), (.12, .37), (.09, .37), (.09, .05)], "clay", (.72, .38, .24), 16, px, y, z1 + .02, cap=False)
def flash(m, x, y, zr, pitch, w, d, sg=1):
    """lead flashing round a chimney that comes through a slope falling to -y (sg 1)"""
    m.beam((x - w / 2 - .02, y - d / 2 - .06, zr - sg * pitch * (d / 2 + .06)), (x + w / 2 + .02, y - d / 2 - .06, zr - sg * pitch * (d / 2 + .06)), .14, .006, "galv", (.5, .5, .52), up=(0, -pitch, 1))
def vent(m, x, y, z, h=.35, r=.045): m.cyl(x, y, z - .3, z + h, r, "smooth", (.70, .69, .65), 12); m.cyl(x, y, z - .12, z + .05, r * 2.2, "galv", (.5, .5, .5), 14, r * 1.1)
def flue(m, x, y, z, h=.75): c = (.72, .72, .72); m.cyl(x, y, z - .3, z + h, .085, "galv", c, 14); m.lathe([(.09, 0), (.16, .05), (.17, .06), (.17, .16), (.14, .22), (.03, .25), (0, .25)], "galv", c, 16, x, y, z + h)
def turtle(m, x, y, z, pitch, sg=1):
    with m.at(M=trans(x, y, z) @ rotx(math.atan(pitch) * sg)): m.bx(-.2, .2, -.2, .2, 0, .015, "smooth", (.16, .15, .14), .003); m.bx(-.15, .15, -.16, .12, .01, .11, "smooth", (.17, .16, .15), .02)
def dish(m, x, y, z, az):
    c = (.62, .63, .64); d = A(math.cos(az), math.sin(az)); m.tube([(x, y, z - .15), (x, y, z + .35), (x + .1 * d[0], y + .1 * d[1], z + .47)], .02, "galv", c, 8); f = A(d[0] * .8, d[1] * .8, .6); q = np.cross(f, [0, 0, 1.]); q /= np.linalg.norm(q); u = np.cross(q, f); o = A(x + .12 * d[0], y + .12 * d[1], z + .55); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = q, u, f / np.linalg.norm(f), o
    with m.at(M=M): p = [(k / 8 * .3, .28 * (k / 8 * .3) ** 2 / .3) for k in range(9)]; m.lathe(p, "smooth", c, 28, cap=False); m.lathe([(a, b - .004) for a, b in p[::-1]], "smooth", c, 28, cap=False); m.tube([(0, -.3, .02), (0, -.12, .36)], .011, "galv", c, 6); m.bx(-.035, .035, -.15, -.07, .34, .43, "smooth", (.7, .69, .65), .01)
def antenna(m, x, y, z, az, h=1.7):
    c = (.6, .6, .6); m.tube([(x, y, z - .5), (x + .02, y, z + h)], .016, "galv", c, 7); d = A(math.cos(az), math.sin(az), .02); s = A(-d[1], d[0], 0); o = A(x + .015, y, z + h - .08); m.tube([o - d * .75, o + d * .95], .010, "galv", c, 5)
    for i in range(11): t = -.7 + i * .16; l = .52 - i * .03; m.tube([o + d * t - s * l, o + d * t + s * l], .005, "galv", c, 5)
def pv(m, E, u, v, n, cols, rows, w=1., H=1.68):
    E, u, v, n = map(lambda q: np.asarray(q, float), (E, u, v, n))
    for r in range(rows):
        for c in range(cols):
            a = E + u * c * (w + .02) + v * r * (H + .02) + n * .09; M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = u, v, n, a
            with m.at(M=M):
                m.boxes([(0, w, 0, .02, 0, .038), (0, w, H - .02, H, 0, .038), (0, .02, 0, H, 0, .038), (w - .02, w, 0, H, 0, .038)], "galv", (.7, .7, .7), .002); m.bx(.02, w - .02, .02, H - .02, .015, .032, "gloss", (.012, .016, .036), 0); m.boxes([(.02 + (w - .04) * i / 6 - .0015, .02 + (w - .04) * i / 6 + .0015, .02, H - .02, .032, .0328) for i in range(1, 6)] + [(.02, w - .02, .02 + (H - .04) * i / 10 - .0015, .02 + (H - .04) * i / 10 + .0015, .032, .0328) for i in range(1, 10)], "gloss", (.22, .23, .25), 0)
