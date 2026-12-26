# part of store.py: floor tiles, walls, tin ceiling, lamps, pipes, store room, notices on walls, lights, things to do
VCT = {}
def vct(k):
    if k not in VCT: q = uemat.tile("SH_floor_tile_" + k, files=dict(base=TEX + "VCT_base.png", orm=TEX + "VCT_orm.png", n=TEX + "VCT_n.png"), size=1, var=.02, rough_mul=1., rough_add=dict(wax=-.17, mid=-.06, dull=.13)[k], bump=.8); q["grain"] = "u"; VCT[k] = uemat.use_col(q)
    return VCT[k]
RC = np.array(FURN); LANE = [[(7.24, 1.4), (7.25, 3.2), (7.25, 9.0), (9.3, 9.05), (9.75, 9.9)], [(7.24, 1.6), (8.4, 2.6), (9.4, 3.0), (9.35, 4.6), (9.18, 9.0)], [(7.2, 2.4), (5.3, 2.75), (3.4, 2.75), (3.4, 9.0), (7.2, 9.05)], [(5.31, 2.75), (5.31, 9.0)], [(3.4, 2.5), (1.85, 2.5), (1.85, 8.6)], [(11.1, 1.5), (11.1, 5.1), (11.4, 8.8)]]
def dseg(P, L_):
    d = np.full(len(P), 9.)
    for (a, c), (e, f) in zip(L_, L_[1:]): A, D_ = np.array((a, c)), np.array((e - a, f - c)); t = np.clip(((P - A) @ D_) / (D_ @ D_), 0, 1); d = np.minimum(d, np.linalg.norm(P - A - t[:, None] * D_, axis=1))
    return d
def dfurn(P):
    d = np.minimum.reduce([P[:, 0] - u0, u1 - P[:, 0], P[:, 1] - v0, PV - P[:, 1]])
    for a, c, e, f in RC: d = np.minimum(d, np.hypot(np.maximum(np.maximum(a - P[:, 0], P[:, 0] - e), 0), np.maximum(np.maximum(c - P[:, 1], P[:, 1] - f), 0)))
    return np.maximum(d, 0)
TE = v0 - .05 + .2286 * (math.floor((PV + .1 - v0 + .05) / .2286 - .5) + 1)      # where the last row of tiles ends, just inside the store room
RSC = random.Random(77)
def scuffed(t, lane):
    """tiles 1, 5, 9 .. 37 wear black heel marks (drawn in tags.py vct): many where people walk and turn, hardly any elsewhere"""
    if t >= 40: return t
    q = RSC.random(); k = RSC.randrange(10) * 4 + 1; return k if q < (.34 if lane < .45 else .12 if lane < .8 else .02) else t + 1 if t % 4 == 1 else t
def floor_():
    s = .2286; nx, ny = int((u1 - u0) / s) + 1, int((PV - v0) / s) + 2; b = B(); K = 3; g = np.linspace(0, 1, K + 1); rn = np.random.default_rng(4); D_ = {k: ([], [], [], [], []) for k in ("wax", "mid", "dull")}; wob = rn.normal(0, .0007, (nx + 1, ny + 1, 2)); rowj = np.cumsum(rn.normal(0, .0005, ny + 1)); hid = 0
    quads = [(j * (K + 1) + i, j * (K + 1) + i + 1, (j + 1) * (K + 1) + i + 1, (j + 1) * (K + 1) + i) for j in range(K) for i in range(K)]; fl = np.array(quads).ravel(); aa, bb_ = np.meshgrid(g, g); aa, bb_ = aa.ravel(), bb_.ravel()
    for i in range(nx):
        for j in range(ny):
            c0 = np.array((u0 + (i + .5) * s, v0 - .05 + (j + .5) * s))
            if c0[0] > u1 + .1 or c0[1] > PV + .1: continue
            if c0[1] < 1.30 and 5.80 + (c0[1] - .12) * .76 < c0[0] < 8.69 - (c0[1] - .12) * .76: continue
            inside = any(a + .12 < c0[0] < e - .12 and c + .12 < c0[1] < f - .12 for a, c, e, f in RC)
            if inside: hid += 1
            x = u0 + (i + aa) * s; y = v0 - .05 + (j + bb_) * s; gap = .00055; x = x + np.where(aa == 0, gap, np.where(aa == 1, -gap, 0)) + rowj[j]; y = y + np.where(bb_ == 0, gap, np.where(bb_ == 1, -gap, 0))
            lx = (1 - aa) * (1 - bb_), aa * (1 - bb_), aa * bb_, (1 - aa) * bb_; w4 = wob[i, j], wob[i + 1, j], wob[i + 1, j + 1], wob[i, j + 1]; x = x + sum(l * q[0] for l, q in zip(lx, w4)); y = y + sum(l * q[1] for l, q in zip(lx, w4)); P = np.stack([x, y], 1); C0 = c0[None]
            lane = min(dseg(C0, L_)[0] for L_ in LANE); dl = np.minimum.reduce([dseg(P, L_) for L_ in LANE]); df = dfurn(P); n1 = noise(np.c_[P, np.zeros(len(P))], .7, 5.); wear = np.exp(-(dl / .34) ** 2) * (.65 + .6 * n1); wt = math.exp(-(lane / .36) ** 2) + rn.normal(0, .16); k = "dull" if wt > .62 else "mid" if wt > .22 else "wax"
            u_ = rn.random(); crack = u_ < .030 + .05 * (lane < .5); repl = (math.hypot(c0[0] - 9.0, c0[1] - 9.2) < .55 or math.hypot(c0[0] - 5.4, c0[1] - 2.5) < .36) or u_ > .991; t = rn.integers(40, 52) if crack else rn.integers(52, 58) if repl else rn.integers(58, 64) if u_ > .985 else rn.integers(0, 40); t = scuffed(t, lane); R_ = rn.integers(0, 4); m_ = rn.random() < .5
            a, e = (aa - .5), (bb_ - .5); a = -a if m_ else a; a, e = [(a, e), (-e, a), (-a, -e), (e, -a)][R_]; tx, ty = t % 8, t // 8; U = np.stack([(tx + .5 + a * .988) / 8, 1 - (ty + .5 - e * .988) / 8], 1)
            base = rn.normal(1., .032); yel = np.exp(-df / .30) * (1 - np.clip(wear, 0, 1)); blk = np.exp(-(df / .034) ** 1.2) * .74 + np.exp(-df / .15) * .34; c = base * (1 - .30 * np.clip(wear, 0, 1)[:, None] * np.array((1., .99, .94))) * (1 - yel[:, None] * np.array((.10, .19, .40))) * (1 - blk[:, None] * np.array((.92, .96, 1.))) * (1 - .10 * n1[:, None]); c = np.clip(c * .74, .03, 1)
            nn = np.array((rn.normal(0, .0035), rn.normal(0, .0035), 1.)); z = rn.normal(0, .00022) + (x - c0[0]) * -nn[0] + (y - c0[1]) * -nn[1]; Pl, Fl, Nl, Ul, Cl = D_[k]; o = len(Pl) * (K + 1) ** 2; Pl.append(np.c_[x, y, z + np.zeros(len(x))]); Fl.append(np.array(quads) + o); Nl.append(np.tile(nn, (len(fl), 1))); Ul.append(U[fl]); Cl.append(c[fl])
    for k, (P, F, N, U, C_) in D_.items(): b.raw(np.concatenate(P), [tuple(q) for q in np.concatenate(F)], np.concatenate(N), np.concatenate(U), vct(k), np.concatenate(C_))
    b.box((u1 - u0, TE - v0, .02), ((u0 + u1) / 2, (v0 + TE) / 2, -.0145), DARK, b=.001, col=(1,) * 3); print("BY tiles", sum(len(q[0]) for q in D_.values()), {k: len(q[0]) for k, q in D_.items()}); S.add(b, "GROCER_floor_tile", col=1)
floor_()
b = B(); grid(b, (u0, TE, 0), (u1 - u0, 0, 0), (0, v1 - TE, 0), 20, 14, (0, 0, 1), m("concrete_back"), col=lambda P: .55 + .35 * noise(P, .8)); S.add(b, "GROCER_floor_concrete", col=1)
# ---------------------------------------------------------------- walls: old paint over plaster, dirtier low, darker high, a lighter patch where a poster hung, drips, nail holes
WALL = "plaster_cream"
def wallcol(P):
    h = P[:, 2]; n = noise(P, .55, 2.); n2 = noise(P, 2.7, 9.); k = 1 - .22 * np.clip(1 - h / .9, 0, 1) * (.4 + n2) - .26 * np.clip((h - 2.7) / .95, 0, 1) * (.5 + .7 * n) - .13 * n; drip = np.clip(np.sin(P[:, 0] * 9.1 + P[:, 1] * 7.3 + np.sin(P[:, 1] * 3)) - .93, 0, 1) * 6 * np.clip((h - 1.6) / 2, 0, 1) * n; k = np.clip(k - .18 * drip, .2, 1); return np.stack([k * .97, k * (.955 - .03 * n), k * (.90 - .09 * n - .06 * drip)], 1)
GRN = np.array((.60, .735, .62)); DADO = 1.32
def boardcol(P, ph):
    """two paints: green to breast height, cream above; every board weathered by itself"""
    h = P[:, 2]; n = noise(P, .6, ph); k = 1 - .10 * n - .16 * np.clip((h - 2.8) / .85, 0, 1) * (.4 + n); c = np.stack([k, k * (.99 - .02 * n), k * (.965 - .05 * n)], 1); return np.where((h < DADO)[:, None], c * GRN * .92, c)
def boards_(b, p0, dr, L, holes=(), z1=None, bw=.0850):
    """old narrow boards, each its own strip of the sheet, a little proud or sunk"""
    p0 = np.array(p0, float); dr = np.array(dr, float); nm = np.array((dr[1], -dr[0], 0.)); n = int(round(L / bw)); w = L / n; z1 = z1 or H
    for i in range(n):
        c0 = (i + .5) * w; z0 = 0.
        for a, e, zt in holes:
            if a < c0 < e: z0 = zt
        q = r.randrange(12); sh = nm * r.gauss(0, .0007); mir = r.random() < .5; ph = r.uniform(0, 40); tn = r.gauss(1, .02); zz = np.unique(np.concatenate([np.linspace(z0, z1, 15), [DADO - .001, DADO + .001] if z0 < DADO else []])); P = []; U = []; F = []; dz = r.uniform(-.02, .02)
        for z in zz:
            for s_ in (0, 1): P.append(p0 + dr * (i + s_) * w + sh + (0, 0, z)); t = 1 - s_ if mir else s_; U.append(((q + .012 + t * .976) / 12, min(max(z / 3.65 + dz * (0 if z < .5 else 1), .001), .999)))
        P = np.array(P); U = np.array(U); m_ = len(zz); F = [(2 * j, 2 * j + 1, 2 * j + 3, 2 * j + 2) for j in range(m_ - 1)]; fl = np.array(F).ravel(); co = boardcol(P, ph) * tn; b.raw(P, F, np.tile(nm, (len(fl), 1)), U[fl], boards(), np.clip(co, 0, 1)[fl])
def dado(b, p0, p1, z=DADO, col=(.62, .75, .64)): b.sweep([(0, -.03), (.010, -.028), (.018, -.012), (.022, .004), (.014, .014), (.010, .022), (0, .026)], [p0, p1], m("paint_white") if False else GREEN, col=(.34, .43, .35))
b = B(); g = lambda P: wallcol(P) * np.array((1.0, 1.0, 1.0)); f = S.J["front"]; top = f["transom"][1] + .06; WALL = "plaster_white"; DU = (9.36, 10.26)
grid(b, (u0, v0, 0), (0, PV - v0, 0), (0, 0, H), 60, 24, (1, 0, 0), m(WALL), col=g); grid(b, (u1 + .012, v0, 0), (0, PV - v0, 0), (0, 0, H), 8, 4, (-1, 0, 0), m("black")); grid(b, (u0, PV + .012, 0), (u1 - u0, 0, 0), (0, 0, H), 20, 6, (0, -1, 0), m("black"), hole=[(DU[0] - u0, 0, DU[1] - u0, 2.12)]); boards_(b, (u1, PV, 0), (0, -1, 0), PV - v0);      # backing: no light through the joints
boards_(b, (u0, PV, 0), (1, 0, 0), u1 - u0, holes=[(DU[0] - u0, DU[1] - u0, 2.12)])
grid(b, (u0, PV + .11, 0), (u1 - u0, 0, 0), (0, 0, H), 20, 10, (0, 1, 0), m("plaster_white"), hole=[(DU[0] - u0, 0, DU[1] - u0, 2.12)], col=lambda P: .5 + .3 * noise(P, 1.))
for q0, q1 in (((u0, PV), (DU[0] - .09, PV)), ((DU[1] + .09, PV), (u1, PV)), ((u1, PV), (u1, 5.02))):
    with b.at((0, 0, DADO)): dado(b, q0, q1)
grid(b, (u0, PV + .1, 0), (0, v1 - PV - .1, 0), (0, 0, H), 12, 8, (1, 0, 0), m("brick_paint"), col=lambda P: .5 + .3 * noise(P, 1.)); grid(b, (u1, PV + .1, 0), (0, v1 - PV - .1, 0), (0, 0, H), 12, 8, (-1, 0, 0), m("brick_paint"), col=lambda P: .5 + .3 * noise(P, 1.)); grid(b, (u0, v1, 0), (u1 - u0, 0, 0), (0, 0, H), 12, 8, (0, -1, 0), m("brick_paint"), col=lambda P: .5 + .3 * noise(P, 1.))
gl_ = [q for q in f["line"] if q["kind"] != "pier"]; a, z = gl_[0]["a"][0], gl_[-1]["b"][0]
grid(b, (u0, v0, 0), (a - u0, 0, 0), (0, 0, H), 2, 14, (0, 1, 0), m(WALL), col=g); grid(b, (z, v0, 0), (u1 - z, 0, 0), (0, 0, H), 2, 14, (0, 1, 0), m(WALL), col=g); grid(b, (a, v0, top), (z - a, 0, 0), (0, 0, H - top), 24, 2, (0, 1, 0), m(WALL), col=g)
d0 = S.J["door"]["center_uv"]; pol = [(gl_[1]["a"][0], v0), (gl_[1]["b"][0], d0[1] + .08), (gl_[3]["a"][0], d0[1] + .08), (gl_[3]["b"][0], v0)]
for p, q in zip(pol, pol[1:]): e = np.array([q[0] - p[0], q[1] - p[1], 0.]); grid(b, (*p, top), e, (0, 0, H - top), max(2, int(np.linalg.norm(e) / .4)), 2, (-e[1], e[0], 0), m(WALL), col=g)
b.prism(pol, .02, GREEN, loc=(0, 0, top - .02), col=(.3, .38, .3)); S.add(b, "GROCER_walls_boards", col=1)
# ---------------------------------------------------------------- pressed tin ceiling: real relief, panels a little off, stains around a leak
def tin_panel(i):
    n = 44; q = B(); s = .6096; r_ = random.Random(i)
    def z(a, e):
        x, y = abs(a - .5) * 2, abs(e - .5) * 2; m_ = max(x, y); d = math.hypot(x, y); an = math.atan2(e - .5, a - .5); h = 0
        h += .0055 * (1 - min(abs(m_ - .90) / .055, 1) ** 2); h += .003 * (1 - min(abs(m_ - .77) / .03, 1) ** 2); h += .0045 * math.exp(-((d - .47) / .045) ** 2) * (.75 + .25 * math.cos(an * 16)); h += .006 * max(0, 1 - d / .13) ** .6; h += .0035 * max(0, math.cos(an * 8)) * math.exp(-((d - .27) / .085) ** 2); h += .0035 * math.exp(-(((x - .64) ** 2 + (y - .64) ** 2) / .006)); return -h - .0018 * math.sin(a * 3.1 + i) * math.sin(e * 3.1 + i)
    st = [None, None, None, (.3, .4), (.8, .2)][i]
    def col(a, e): k = .86 + .08 * math.sin(a * 5 + i) * math.sin(e * 4 + i * 2) - .16 * max(0, 1 - min(a, 1 - a, e, 1 - e) / .02); c = np.array((k, k * .985, k * .94)); return c * (1 - np.array((.18, .34, .55)) * max(0, 1 - abs(math.hypot(a - st[0], e - st[1]) - .33) / .07) * .8 - np.array((.10, .18, .30)) * (math.hypot(a - st[0], e - st[1]) < .33)) if st else c
    q.sheet(lambda a, e: (a * s, (1 - e) * s, z(a, 1 - e)), n, n, TINM, (0, 0, s, s), col=lambda x, y: col(x, y)); return q.mesh(f"tinpanel_{i}")
TINM = sm("tinceil", "#e9e4d2"); TP = [tin_panel(i) for i in range(5)]; s = .6096
for i in range(int((u1 - u0) / s) + 1):
    for j in range(int((PV - v0) / s) + 1):
        near = math.hypot(i - 14, j - 11); k = (3 if near < 1.1 else 4 if near < 2 else r.randrange(3)); S.obj(TP[k], X=mat4((u0 + (i + .5) * s, v0 + (j + .5) * s, H - .004 + r.gauss(0, .0012)), (r.gauss(0, .25), r.gauss(0, .25), 90 * r.randrange(4))) @ Matrix.Translation((-s / 2, -s / 2, 0)), ue_col=0)
b = B(); grid(b, (u0, v0, H + .009), (u1 - u0, 0, 0), (0, v1 - v0, 0), 8, 8, (0, 0, -1), m("ceiling"), col=lambda P: .45 + .2 * noise(P, .5)); S.add(b, "GROCER_ceiling", col=1); b = B()
with b.at((0, 0, H)): b.sweep(CORN, [(u0, PV), (u0, v0), (u1, v0), (u1, PV)], TINM, col=(.8, .78, .72)); b.sweep(CORN, [(u1, PV), (u0, PV)], TINM, col=(.8, .78, .72))
for x0_, y0_, x1_, y1_ in ((u0, v0, u0, PV), (u1, PV, u1, v0)): b.sweep([(0, 0), (.016, 0), (.016, .11), (.008, .12), (0, .12)], [(x0_, y1_), (x1_, y0_)] if x0_ == u0 else [(x0_, y1_), (x1_, y0_)], WOODT, col=(.6,) * 3)
# ---------------------------------------------------------------- shop lights: bare twin tubes on chains, one dead, one going pink
tube_on = uemat.glow("SH_g_tube", (1., .89, .74), 7.); tube_warm = uemat.glow("SH_g_tube_old", (1., .80, .66), 4.5); CN_ = m("zinc"); LF = [(3.42, 3.9, 0), (3.42, 6.6, 0), (5.31, 3.9, 0), (5.31, 6.6, 2), (5.31, 8.55, 0), (7.25, 3.4, 0), (7.25, 5.7, 0), (7.25, 8.0, 1), (9.2, 4.4, 0), (9.2, 7.2, 0), (11.35, 2.6, 0), (11.35, 7.0, 0), (1.6, 5.4, 0)]
for x, y, k in LF:
    zl = 2.93 + r.gauss(0, .012)
    with b.at((x, y, zl), (r.gauss(0, .7), r.gauss(0, .5), 90 + r.gauss(0, 1.))):
        b.box((1.24, .115, .045), (0, 0, .022), sm("enam", "#e6e6e0"), b=.006, col=(.85, .83, .76)); [b.sheet(lambda a, e: ((a - .5) * 1.24, sg * (.055 + .085 * e), .010 + .045 * e), 2, 1, sm("enam", "#e6e6e0"), (0, 0, 1.2, .1), two=.0012, col=(.8, .78, .7)) for sg in (-1, 1)]; [b.box((.012, .075, .050), (sx * .612, 0, -.022), sm("enam", "#e6e6e0"), b=.002) for sx in (-1, 1)]
        for t, y_ in ((0, -.028), (1, .028)):
            on = k == 0 or (k == 1 and t == 0); mt = (tube_on if k == 0 else tube_warm) if on else m("plastic_white"); b.cyl(.0128, 1.19, (-.595, y_, -.020), mt, rot=(0, 90, 0), seg=14, b=.001, col=(1,) * 3 if on else (.62, .60, .56)); [b.cyl(.0135, .022, (sx * .597 - (.011 if sx > 0 else .011), y_, -.020), m("alu"), rot=(0, 90, 0), seg=12, b=.001) for sx in (-1, 1)]
        for sx in (-.48, .48): zz = .045; [b.tube([(sx + (.003 if q % 2 else 0), 0 if q % 2 else .003, zz - .003 + q * .024), (sx - (.003 if q % 2 else 0), 0 if q % 2 else -.003, zz + q * .024 + .026)], .0016, m("steel"), seg=4) for q in range(int((H - zl - .045) / .024) + 1)]; b.box((.045, .045, .012), (sx, 0, H - zl - .006), CN_, b=.002)
        b.tube([(.20, 0, .045), (.26, .01, .30), (.30, 0, H - zl + .002)], .0035, g_, seg=6, col=(.75, .73, .68))
S.add(b, "GROCER_lamps")
# ---------------------------------------------------------------- pipes, conduit, boxes, air conditioner, camera, fan, aisle signs, fly paper
b = B(); PI = sm("pipe", "#cfc8b2", "iron"); CN = m("zinc")
b.tube([(u0 + .06, 9.3, H - .16), (u1 - .05, 9.32, H - .17)], .030, PI, seg=14, col=(.8,) * 3); [b.lathe([(.031, 0), (.039, .002), (.039, .05), (.031, .052)], PI, loc=(x, 9.31, H - .165), rot=(0, 90, 0), seg=14, col=(.7,) * 3) for x in (3.4, 6.6, 9.9)]; [b.tube([(x, 9.31, H - .13), (x, 9.31, H)], .004, m("iron"), seg=6) for x in (1.5, 4.7, 7.9, 11.0)]; b.tube([(u1 - .055, 9.32, H - .17), (u1 - .055, 9.32, .0)], .030, PI, seg=14, col=(.75,) * 3)
for y in (3.0, 7.6): b.tube([(u0 + .02, y, H - .022), (u1 - .02, y, H - .024)], .0085, CN, seg=8); [b.box((.095, .095, .040), (x, y, H - .030), CN, b=.003) for x in (3.42, 5.31, 7.25, 9.2, 11.35)]
b.tube([(u1 - .012, 5.25, H - .03), (u1 - .012, 5.25, 1.75)], .0085, CN, seg=8); b.box((.10, .32, .46), (u1 - .05, 5.27, 1.62), sm("fusebox", "#8a8f8c"), b=.005, col=(.8,) * 3); b.box((.006, .29, .43), (u1 - .103, 5.27, 1.62), sm("fusebox", "#8a8f8c"), b=.003, col=(.9,) * 3); b.lathe([(0, .01), (.012, .008), (.012, 0)], m("steel"), loc=(u1 - .106, 5.15, 1.60), rot=(0, -90, 0), seg=12)
with b.at((9.81, PV, 2.55), 0):      # window unit through the partition over the door
    b.box((.64, .30, .42), (0, -.10, .22), sm("ac", "#cdc6b0"), b=.012, col=(.85, .83, .76)); [b.box((.40, .010, .009), (-.10, -.252, .05 + i * .0165), sm("ac", "#cdc6b0"), rot=(24, 0, 0), b=.001, col=(.55, .53, .47)) for i in range(20)]; b.box((.15, .008, .34), (.215, -.252, .22), g_, b=.002, col=(.12, .11, .10)); [b.lathe([(0, .016), (.015, .014), (.018, 0)], g_, loc=(.215, -.256, .30 - i * .08), rot=(90, 0, 0), seg=16, col=(.6, .58, .52)) for i in range(2)]; b.box((.74, .03, .05), (0, -.0145, -.02), m("pine"), b=.003, col=(.6,) * 3); cable(b, [(.28, -.2, .02), (.30, -.05, -.10), (.50, -.014, -.30), (.56, -.012, -.55), (.56, -.012, -.9)], .0045, (.55, .50, .42)); [b.tube([(-.05 + i * .06, -.258, .30), (-.05 + i * .06 + .01, -.35, .24), (-.05 + i * .06, -.40, .20 - i * .02)], .0014, m("paper"), seg=4) for i in range(3)]
with b.at((9.0, 9.0, H), 0): b.lathe([(0, -.085), (.035, -.078), (.052, -.05), (.056, -.02), (.062, 0)], g_, seg=24, col=(.02,) * 3); b.lathe([(.056, -.025), (.075, -.018), (.078, 0)], g_, seg=24, col=(.8,) * 3)
for i, (x, y) in enumerate(((1.85, 3.2), (3.42, 3.0), (5.31, 3.0), (7.25, 2.9), (9.2, 3.3))):
    with b.at((x + r.gauss(0, .02), y, 2.62), (0, r.gauss(0, .8), r.gauss(0, 2.5))): w = .30; h = w * 420 / 260; b.box((w + .012, .008, h + .012), (0, 0, 0), sm("green", "#8fa58c"), b=.002, col=(.2, .28, .2)); b.card(w, h, (0, -.0064, 0), T_, uv=TT(f"s_aisle{i}"), t=.0011); b.card(w, h, (0, .0064, 0), T_, rot=(0, 0, 180), uv=TT(f"s_aisle{i}"), t=.0011); [b.box((.006, .0150, .006), (sx * (w / 2 - .012), 0, sz * (h / 2 - .012)), m("steel"), b=.001) for sx in (-1, 1) for sz in (-1, 1)]; [b.tube([(sx * .12, 0, h / 2), (sx * .13, 0, H - 2.62)], .0012, m("steel"), seg=4) for sx in (-1, 1)]
for x, y in ((2.0, 4.8), (4.4, 2.4), (11.9, 4.2)):      # fly paper, curled, used
    L = .62; b.sheet(lambda a, e: ((a - .5) * .042 * math.cos(e * 11), (a - .5) * .042 * math.sin(e * 11), H - .10 - e * L), 2, 40, gloss(), (0, 0, .04, L), two=.0003, col=(.62, .36, .08), loc=(x, y, 0)); b.tube([(x, y, H), (x, y, H - .10)], .0008, m("rope"), seg=4); b.cyl(.011, .05, (x, y, H - .10 - L - .05), T_ if False else m("kraft"), seg=12); [(lambda a, e: b.box((.004, .003, .002), (x + a * math.cos(e * 11), y + a * math.sin(e * 11), H - .10 - e * L), DARK, b=.0005))(r.uniform(-.019, .019), r.uniform(.03, .97)) for _ in range(26)]
S.add(b, "GROCER_pipes"); b = B()
# notices, calendar, clock, old hooks, nails, switches
tag(b, "cal", (u1 - .0022, 5.62, 1.72), (0, 1.2, -90), curl=.01); S.obj(pt.clock(.17, "wood_red")[0], (u1 - .002, 5.62, 2.35), -90, 1., ue_col=0); tag(b, "n_emp", (9.06, PV - .012, 1.72), (0, -1, 0)) if False else tag(b, "n_emp", (10.52, PV - .0022, 1.66), (0, -1.2, 0), curl=.004); tag(b, "n_wash", (10.53, PV - .0022, 1.45), (0, .8, 0), curl=.006); tag(b, "n_help", (10.95, PV - .0022, 1.92), (0, 1.4, 0), curl=.012)
S.obj(pt.switch()[0], (10.46, PV, 1.18), 0, 1.)
S.obj(pt.socket()[0], (11.6, PV, .34), 0, 1.)
S.obj(pt.socket()[0], (u0, 9.2, 1.18), 90, 1.)
for _ in range(60): side = r.choice((0, 1, 2)); y = r.uniform(.4, PV - .1); z_ = r.uniform(2.35, 3.3); p = (u0 + .001, y, z_) if side == 0 else (u1 - .001, y, z_) if side == 1 else (r.uniform(u0, u1), PV - .001, z_); (b.lathe([(0, .004), (.0035, .003), (.0035, 0)], m("iron"), loc=p, rot=(0, 90, 0) if side == 0 else (0, -90, 0) if side == 1 else (90, 0, 0), seg=8) if r.random() < .5 else b.box((.004, .004, .004), p, DARK, b=.0005))
def bracket(b, p, d, dep, w=.026):
    """pressed steel shelf bracket: leg on the wall with two screws, arm under the board, stay between. p = wall, underside of the board; d = direction (u, v) into the room"""
    u_, v_, z_ = p; h = dep * .78; M_ = m("iron"); sz = lambda a, c: (a, w, c) if d[0] else (w, a, c); at = lambda a, c: (u_ + d[0] * a, v_ + d[1] * a, z_ + c)
    b.box(sz(.004, h), at(.002, -h / 2), M_, b=.0008); b.box(sz(dep, .004), at(dep / 2, -.002), M_, b=.0008); b.tube([at(.006, -h * .86), at(dep * .45, -h * .42), at(dep * .88, -.006)], .0075, M_, seg=8); [b.lathe([(0, .003), (.004, .002), (.0045, 0)], m("steel"), loc=at(.004, -h * q), rot=(0, 90 * d[0], 0) if d[0] else (-90 * d[1], 0, 0), seg=8) for q in (.14, .95)]
for y0_, y1_, z_ in ((.6, 5.2, 2.42), (5.3, 9.9, 2.44), (.9, 8.8, 2.86)):      # stock boards high on the left wall
    n = int((y1_ - y0_) / 1.0); [bracket(b, (u0, y0_ + .1 + i * (y1_ - y0_ - .2) / n, z_ - .0105), (1, 0), .33) for i in range(n + 1)]; b.box((.36, y1_ - y0_, .021), (u0 + .185, (y0_ + y1_) / 2, z_), m("pine"), b=.003, col=(.62,) * 3, grain="y"); y = y0_ + .2
    while y < y1_ - .25:
        k = r.choice(("ship", "ship", "tp12", "towels", "tp12", "gap")); w = r.uniform(.34, .50)
        if y + (w if k == "ship" else 0 if k == "gap" else size(k)[0] if k != "towels" else size(k)[2]) > y1_ - .03: break
        if k == "ship": w = carton(w, .34, r.uniform(.20, .33), (u0 + .185, y + w / 2, z_ + .012), 90 + r.gauss(0, 3), .5)[0]; y += w + .03
        elif k == "gap": y += .3
        else: [S.obj(pk(k, 0)[0], X=mat4((u0 + .19, y + size(k)[0] / 2, z_ + .011), (0, 0, 90 + r.gauss(0, 3))) if k != "towels" else mat4((u0 + .19, y, z_ + .0115 + size(k)[0] / 2), (0, 0, 90)) @ mat4((0, 0, 0), (0, 90, 0)), ue_col=0)]; y += size(k)[0] + .02 if k != "towels" else size(k)[2] + .03
# over the freezer: a shelf with stock, faded posters, a clipboard, a row of hooks
zf_ = 2.02; b.box((.30, 2.3, .021), (u1 - .152, 6.95, zf_), m("pine"), b=.003, col=(.6,) * 3, grain="y"); [bracket(b, (u1, y, zf_ - .0105), (-1, 0), .27) for y in (5.95, 6.95, 7.95)]; fill(mat4((u1 - .01, 6.95, 0), -90), P_("tp12*2 sc_borax*2 cloud_tis*1 bleach*3 big_trash*4 dew_liq*2 towels*1 rusty_dry*1"), 2.24, zf_ + .0115, .62, .28, None, .9, 2)
for k_, y, z, w in (("poster4", 6.25, 1.645, .33), ("poster1", 7.35, 1.655, .34), ("n_yard" if "n_yard" in TG else "n_cat", 6.80, 1.56, .20), ("n_wash", 8.10, 1.52, .20)): tag(b, k_, (u1 - .0022, y, z), (0, r.gauss(0, 1.5), -90), w=w, curl=.006, t=.0015)
zs_ = 2.94; b.box((8.7, .40, .024), (4.72, PV - .205, zs_), m("pine"), b=.003, col=(.66,) * 3); b.box((8.7, .018, .05), (4.72, PV - .40, zs_ - .02), m("pine"), b=.003, col=(.55,) * 3); [b.prism([(0, 0), (-.36, 0), (-.36, -.03), (-.03, -.30), (0, -.30)], .022, m("pine"), loc=(x, PV - .002, zs_ - .013), rot=mat_e, b=.002) if False else bracket(b, (x, PV, zs_ - .012), (0, -1), .36) for x in np.arange(.6, 9.1, 1.21)]; x = .42
while x < 8.7:
    w = r.uniform(.32, .52); h_ = r.uniform(.22, .34); q = r.random()
    if q < .72: w, _, h_ = carton(w, .34, h_, (x + w / 2, PV - .21 + r.gauss(0, .010), zs_ + .013), r.gauss(0, 3), .6); (carton(w * .95, .32, .24, (x + w / 2, PV - .21, zs_ + .0145 + h_), r.gauss(0, 5), .4) if h_ < .30 and r.random() < .6 else None); x += w + r.uniform(.01, .06)
    elif q < .92: k = r.choice(("tp12", "tp12", "towels")); sx_ = size(k)[0]; [S.obj(pk(k, 0)[0], X=mat4((x + sx_ / 2, PV - .22, zs_ + .013 + j * size(k)[2]), (0, 0, r.gauss(0, 3))), ue_col=0) for j in range(2 if size(k)[2] < .3 else 1)]; x += sx_ + .02
    else: x += r.uniform(.10, .3)
soil(b, .16, 0, foot=0.); S.add(b, "GROCER_walls_things")
# ---------------------------------------------------------------- doorway with plastic strips, dim store room behind
b = B(); TR = GREEN; c = (.30, .38, .30); [b.box((.085, .022, 2.16), (x, PV - .011, 1.08), TR, b=.004, col=c, edge=1.9, grain="z") for x in (DU[0] - .0425, DU[1] + .0425)]; b.box((DU[1] - DU[0] + .20, .024, .095), ((DU[0] + DU[1]) / 2, PV - .012, 2.165), TR, b=.004, col=c, edge=1.6); [b.box((.02, .13, 2.12), (x, PV + .055, 1.06), TR, b=.003, col=c, edge=1.6, grain="z") for x in (DU[0] + .01, DU[1] - .01)]; b.box((DU[1] - DU[0], .050, .046), ((DU[0] + DU[1]) / 2, PV + .055, 2.097), TR, b=.003, col=c); soil(b, .3, 0, foot=.5); S.add(b, "GROCER_storedoor"); b = B()
def vinyl(): q_ = uemat.use_col(uemat.tile("SH_vinyl", files=dict(orm=TEX + "w_plastic_orm.png", n=TEX + "w_plastic_n.png"), size=.9, tint=(1, 1, 1), rough_mul=.5, rough_add=.24, bump=.05, var=.03)); q_["grain"] = "u"; return q_
for i in range(7): x = DU[0] + .07 + i * .127; s_ = r.uniform(0, 6); b.sheet(lambda a, e: (x + (a - .5) * .19, PV + .05 + .014 * (i % 2) + .018 * math.sin(a * 3 + s_) + .05 * (1 - e) * math.sin(s_), .03 + 2.05 * e), 4, 10, vinyl(), (0, 0, .2, 2), two=.0018, col=(.52, .52, .44))
def grime(P):      # trolleys and shoes: the lower half metre is grey-brown and dull, scuffed in streaks
    n1, n2 = noise(P * (6., 6., 1.2), 1., 3.), noise(P, 14., 8.); lo = np.clip(1 - (P[:, 2] - .10) / .75, 0, 1); g = np.clip(1 - lo ** .8 * (.45 + .55 * n1) - .12 * n2, .10, 1); return np.stack([g, g * (1 - .06 * lo), g * (1 - .20 * lo)], 1)
shade(b, grime); S.add(b, "GROCER_strips"); b = B()
for i, (x, y, rz) in enumerate(((9.0, 12.2, 90), (10.8, 12.6, -90), (9.7, 15.6, 0), (8.0, 14.6, 0))): S.put("shelf_steel" if i % 2 else "shelf_steel_b", (x, y, 0), rz, 1.)
for (x, y), n_ in zip(((9.0, 11.2), (10.75, 11.4), (9.9, 14.9), (8.9, 13.5), (10.9, 13.9), (9.35, 14.9)), (5, 4, 5, 3, 5, 4)):
    zc = .0005
    for i in range(n_): zc += carton(.44, .36, r.uniform(.24, .32), (x + r.gauss(0, .015), y + r.gauss(0, .015), zc), r.gauss(0, 5) + (90 if x == 10.9 else 0))[2] + .001
with b.at((9.81, 13.0, H - .05), 0): b.tube([(0, 0, .05), (0, 0, -.55)], .003, g_, seg=6, col=(.02,) * 3); b.lathe([(0, -.68), (.026, -.67), (.031, -.63), (.016, -.58), (.014, -.55), (0, -.545)], uemat.glow("SH_g_bulb", (1., .72, .42), 9.), seg=18)
S.add(PBX, "GROCER_cartons_print"); S.add(b, "GROCER_storeroom"); S.solid((DU[0], PV - .02, 0), (DU[1], PV + .08, 2.2)); S.solid((u0, PV + .3, 0), (DU[0] - .1, PV + .5, 2.2)); S.solid((DU[1] + .1, PV + .3, 0), (u1, PV + .5, 2.2))
# ---------------------------------------------------------------- light. Real tubes: 2 x 2500 lm per fitting; six lamps stand for thirteen fittings
B0 = float(os.environ.get("BOOST", 1.7))
for x, y in ((3.6, 5.6), (8.6, 5.4)): S.lamp((x, y, 3.02), 22000, 4400, 6.5, type="rect", dir=(0, 0, 1), size=[4.5, 2.2], side=[round(q, 4) for q in S.W.to_3x3() @ Vector((0, 1, 0))], boost=B0)
for (x, y), lm, sh in (((3.42, 5.2), 22000, 1), ((5.31, 4.6), 9750, 1), ((5.31, 8.7), 12000, 1), ((7.25, 5.0), 15600, 1), ((9.2, 5.8), 13650, 1), ((11.35, 3.4), 10400, 1)): S.lamp((x, y, 2.86), lm, 4400, 8, type="rect", dir=(0, 0, -1), size=[2.4, .20], side=[round(q, 4) for q in S.W.to_3x3() @ Vector((0, 1, 0))], boost=B0, shadow=sh)
for p_, lm, d_, s_ in (((5.82, 7.56, 2.75), 9000, (0, .984, -.178), (1, 0, 0)), ((9.63, 5.17, 2.75), 9000, (.984, 0, -.178), (0, 1, 0)), ((2.19, 4.79, 2.75), 14000, (-.984, 0, -.178), (0, 1, 0))): S.lamp(p_, lm, 4400, 4.2, type="rect", dir=d_, size=[5., .3], side=[round(q, 4) for q in S.W.to_3x3() @ Vector(s_)], boost=B0)      # LIGHT, 25 Dec: soft wash without shadow for back wall, counter wall, vegetable wall
S.lamp((9.81, 13.0, 2.9), 2400, 2700, 5, radius=.03, boost=B0)
# ---------------------------------------------------------------- things to do
S.things = [dict(type="look", parts=["GROCER_bell"], text="The counter bell. Someone will come, once the cans are straight.", hold=.3), dict(type="read", at=S.film((CF - .02, 3.35, .70)), text="NO CREDIT\nexcept Mrs. Quill", prompt="Read the card"), dict(type="read", at=S.film((u0 + .05, vm + 2.15, 1.62)), text="please do not SQUEEZE the peaches\n\nThey have been squeezed.", prompt="Read the notice"), dict(type="read", at=S.film((u1 - .02, 5.62, 1.72)), text="JUNE. Every day crossed out up to the 14th.\nThe 24th says: delivery.", prompt="Look at the calendar", reach=2.), dict(type="read", at=S.film((9.27, v0, 1.47)), text="LOST CAT\nanswers to Biscuit\ngray, very round\ncall the bakery", prompt="Read the notice", reach=2.2)]
