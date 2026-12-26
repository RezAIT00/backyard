"""GROCER: Greengage Grocers, no. 130, a working corner store in an old building.  ./bl.sh - ../../world/src/SHOPS/store.py [quick]
public room v .24 .. 10.2, store room behind. Aisles run into the house; the door looks straight down the aisle between G3 and G4."""
import sys, time, os; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); T0 = time.time(); from packs import *; import parts as pt
S = Shop("GROCER", "grocer", 41); u0, u1, v0, v1, H = S.u0, S.u1, S.v0, S.v1, S.H; r = S.R; PV = 10.2; T_ = tg(); hx = mats.hexl; tick = lambda s: print("BY t", s, round(time.time() - T0, 1), "objects", len(S.col.objects))
SUP = []       # planes that stand for wire shelves: goods lie on them
FURN = []      # plan rectangles of everything standing on the floor: dirt gathers along them
def stand(a, c, e, f, h, col=True): FURN.append((a, c, e, f)); col and S.solid((a, c, 0), (e, f, h))
def tag(b, k, loc, rot=0, w=None, t=.0004, curl=0., col=(1, 1, 1), back=None):
    w = w or TG[k][4] / 1000; b.card(w, w * TG[k][5] / TG[k][4], loc, tm(k), rot=rot, uv=TT(k), t=t, curl=curl, col=col, seg=5, back=back)
def papers(b, u_, v_, z_, rz, n, k="news0"):
    """a stack of folded newspapers, folds to the front, each a little off the one below"""
    for i in range(n):
        dx, dy, bw_ = r.gauss(0, .004), r.gauss(0, .003), r.uniform(.0004, .0014); th = .0088
        with b.at((u_, v_, z_ + i * .0092), rz + r.gauss(0, 1.2)): f = lambda a, e: ((a - .5) * .38 + dx, (e - .5) * .285 + dy, th - .0014 * e + bw_ * math.sin(a * 5 + i) * math.sin(e * math.pi)); b.sheet(f, 8, 6, T_, TT(k), two=th - .0016)
    return z_ + n * .0092
SBJ = json.load(open(TEX + "SIGNB.json")); SGL = []
def paper_(b, k, loc, rot, w, curl=.01):
    """sign in the window: print to the street, from inside light comes through the paper and the print shows pale and mirrored"""
    SGL or SGL.append(uemat.glow("SH_g_signback", (1, 1, 1), 1.5, TEX + "SIGNB_base.png", 1, .8)); h = w * TG[k][5] / TG[k][4]; q = SBJ[k]
    f = lambda a, e: ((a - .5) * w, curl * (1 - ((2 * a - 1) ** 2 * .6 + (2 * e - 1) ** 2 * .4) ** 2), (e - .5) * h); t = .0035
    b.sheet(f, 12, 12, tm(k), TT(k), loc=loc, rot=rot); b.sheet(lambda a, e: (f(1 - a, e)[0], f(1 - a, e)[1] + t, f(1 - a, e)[2]), 12, 12, SGL[0], (q[2], q[1], q[0], q[3]), loc=loc, rot=rot)
    for i in range(4):      # edges, so the paper has no slit
        A = [(lambda e: (0, e)), (lambda e: (1, 1 - e)), (lambda e: (1 - e, 0)), (lambda e: (e, 1))][i]; b.sheet(lambda a, e: tuple(np.array(f(*A(a))) + (0, t * (1 - e), 0)), 12, 1, m("paper"), (0, 0, .1, .01), loc=loc, rot=rot)
GLS = json.load(open(TEX + "glass.json"))
def glass_v(x, z, w=0., h=0.):
    """inner face of the shop window (it is old and wavy) where it comes nearest to a paper of w x h"""
    u_, w_, V = np.array(GLS["u"]), np.array(GLS["w"]), np.array(GLS["v"]); k = (abs(u_ - x) <= max(w / 2, .16))[:, None] & (abs(w_ - z) <= max(h / 2, .16))[None] & (V > .1) & (V < .15); return float(V[k].max()) if k.any() else .1365
def tape_(b, loc, rot=0, an=0, w=.05): b.box((w, .0004, .018), loc, clear() if False else gloss(), rot=(0, an, rot), b=.0001, col=(.80, .76, .62))
steel_c = lambda nm: None
CART = [("ms_cardboard_box6", .229, .323, .170), ("ms_cardboard_box14", .241, .337, .183), ("ms_cardboard_used", .326, .208, .170), ("ms_cardboard_used2", .247, .166, .110), ("ms_cardboard_box12", .182, .150, .109), ("ms_cardboard_box13", .197, .197, .200), ("ms_cardboard_box15", .192, .161, .150), ("ms_cardboard_box16", .228, .169, .080), ("ms_cardboard_box5", 1.240, .841, .619), ("ms_cardboard_box10", .340, .221, .067), ("ms_cardboard_box8", .134, .133, .095)]; CLAST = [None, None]
PBX, PLAST = B(), []
def carton(w, d, h, loc, rot=0., pr=0.):
    """a scanned shipping carton that fills a place of w x d x h as well as it can; never the same twice in a row -> its real width, depth, height"""
    q = []
    for k, a, c, e in CART:
        for t in (0, 90): W_, D_ = (a, c) if t == 0 else (c, a); s = min(w / W_, d / D_, h / e); q.append((W_ * D_ * e * s ** 3 / (w * d * h), k, t, s, W_ * s, D_ * s, e * s))
    q = [x for x in q if x[1] not in CLAST and .4 < x[3] < 2.6]; q.sort(reverse=True); q = [x for x in q[:4] if x[0] > q[0][0] * .72]; _, k, t, s, W_, D_, H_ = r.choice(q); CLAST[:] = [CLAST[1], k]; turn = r.choice((0, 180))
    if RG.random() >= pr: S.put(k, loc, rot + t + turn, s); return W_, D_, H_
    kp = RG.choice([x for x in ("k0", "k1", "k2", "k3", "k4", "k5", "k6", "k7") if x not in PLAST]); PLAST[:] = [*PLAST[-3:], kp]; ship(PBX, kp, W_, D_, H_ - .004, loc, rot, col=RG.uniform(.84, 1.06)); return W_, D_, H_      # share pr of them: my own cartons with a maker's print to the front
def sm(n, rgb, base="paintnew", **k):
    q = "g_" + n; return dye(base, q, rgb, **k)
CREAM = sm("shelf", "#d9d2bd", rough_mul=.65); RAIL = sm("rail", "#24407c", rough_mul=.65); DARK = m("black"); WOODT = m("worn_dark")
def soil(b, k=.35, h0=.0, seed=0, foot=.5):
    """dirt that follows use: grey film, darker low down and in corners between parts, each piece different"""
    s0 = r.uniform(0, 50) + seed
    def f(P): n = noise(P, 1.7, s0); n2 = noise(P, 9., s0 + 7); lo = np.clip(1 - (P[:, 2] - h0) / .28, 0, 1); g = 1 - k * (np.clip(n - .42, 0, 1) * .9 + np.clip(n2 - .58, 0, 1) * .8) - foot * lo ** 1.5 * (.35 + .65 * n2); t = np.stack([g, g * (1 - .05 * lo - .03 * n), g * (1 - .16 * lo - .08 * n)], 1); return np.clip(t, .05, 1)
    shade(b, f)
def fade(b, nx, ny, f):
    """darkens the last sheet along its second direction: f(e) with e 0..1"""
    e = np.repeat(np.arange(ny)[:, None], nx, 1).ravel()[:, None] + np.array([[0, 0, 1, 1]]); b.C[-1] = b.C[-1] * f(e.ravel() / ny)[:, None]
# ================================================================== steel shelving
SEC = 1.22
def shelf_(b, L, d, z, gap=0, rail=None, br=True, tilt=None):
    """steel shelf seen from the aisle at -y; its back at y=0. sags a little, worn enamel, price rail in front"""
    sag = r.uniform(.0, .0045); tl = r.gauss(0, .25) if tilt is None else tilt; n = 12; p1 = r.uniform(0, 6); wv = r.uniform(0, .0007); zf = lambda a: -sag * math.sin(math.pi * a) + wv * math.sin(a * 6.283 + p1); q = r.randrange(4); mir = r.random() < .5; k = r.uniform(.84, 1.04); fw = min(1, L / SEC); u0_ = r.uniform(0, 1 - fw); uv = (u0_, 1 - (q + 1) / 4 + .002, u0_ + fw, 1 - (q + 1) / 4 + .002 + .246 * min(1, d / .42)); uv = (uv[2], uv[1], uv[0], uv[3]) if mir else uv; tint = (k, k * r.uniform(.975, 1.0), k * r.uniform(.94, 1.))
    with b.at((0, 0, z), (0, tl * .5, 0)):
        b.sheet(lambda a, e: ((a - .5) * (L - .006), -d + d * e, zf(a) * (1 - e)), n, 4, enamel(), uv, col=tint); fade(b, n, 4, lambda e: .80 - .62 * np.clip(e * 1.25, 0, 1) ** .8); b.sheet(lambda a, e: ((.5 - a) * (L - .006), -d + d * e, -.012 + zf(1 - a) * (1 - e)), 6, 2, CREAM, (0, 0, L, d), col=(.26, .25, .235))
        P = [(-d, .001), (-d - .004, .000), (-d - .012, -.003), (-d - .0145, -.030), (-d - .012, -.034), (-d - .002, -.034), (-d, -.012)]
        for i in range(len(P) - 1): (y0, z0), (y1, z1) = P[i], P[i + 1]; b.sheet(lambda a, e: ((a - .5) * (L - .004), y1 + (y0 - y1) * e, z1 + (z0 - z1) * e + zf(a)), n, 1, CREAM if i != 2 else rails() if rail in (None, "red") else rail, (0, 0, L, .03) if i != 2 or rail not in (None, "red") else (lambda q_, o_, t_: (o_, q_[1], o_ + t_, q_[3]) if r.random() < .5 else (o_ + t_, q_[1], o_, q_[3]))(RJ["rail"][r.randrange(5) if rail is None else r.randrange(5, 8)], r.uniform(0, 1 - min(1, L / 1.22)), min(1, L / 1.22)))
        if br: [b.sheet(lambda a, e: (s * (L / 2 - .005), -a * (d - .01), -.004 - e * (.075 - .055 * a)), 2, 1, CREAM, (0, 0, .3, .07), two=.002) for s in (-1, 1)]
    return zf
def upright(b, x, H_, dbl=True, y=0.):
    for s in ((-1, 1) if dbl else (-1,)):
        b.box((.030, .028, H_), (x, y + s * .016, H_ / 2), CREAM, b=.003); [b.box((.004, .0012, .012), (x + t * .007, y + s * .0305, zz), DARK, b=.0002) for zz in np.arange(.22, H_ - .02, .0508) for t in (-1, 1)]
def ticket(b, key, loc, rot=0, w=.052): q = TKJ[key]; b.card(w, w * .505, loc, tkm(), rot=rot, uv=tuple(q), t=.0014, seg=2)
def yellow(b, k, xc, d, zz, w=.062):
    """special ticket: its red head lies flat on the face of the shelf edge (which leans 5 degrees), below the edge it hangs free and bends a little"""
    h = w * TG[k][5] / TG[k][4]; s5, c5 = math.sin(math.radians(5.3)), math.cos(math.radians(5.3)); s1 = .027; bow, tw = r.uniform(-.002, .007), r.gauss(0, .003); N = 10; Y, Z_ = [0.], [0.]
    for i in range(60):
        s_ = (i + .5) / 60 * h; an = 5.3 if s_ < s1 else 5.3 - 5.3 * min(1, (s_ - s1) / .012); Y.append(Y[-1] - math.sin(math.radians(an)) * h / 60); Z_.append(Z_[-1] - math.cos(math.radians(an)) * h / 60)
    def f(a, e): s_ = (1 - e) * h; q = max(0, (s_ - s1) / (h - s1)); return ((a - .5) * w, float(np.interp(s_, np.linspace(0, h, 61), Y)) - q * q * (bow + tw * (2 * a - 1) + .0015 * (2 * a - 1) ** 2), float(np.interp(s_, np.linspace(0, h, 61), Z_)))
    b.sheet(f, 5, N, T_, TT(k), loc=(xc, -d - .0148, zz + .0095), rot=(0, r.gauss(0, 1.8), 0))
TKP, YREG = json.load(open(TEX + "TICKP.json")), json.load(open(TEX + "YREG.json"))
def price_row(b, items, d, z, zf, L):
    """every product its own ticket in the rail, a few gone or doubled, now and then a yellow one hanging down beside it, never over a price"""
    P, Y = [], []
    for x, k in items:
        if r.random() < .05: continue
        zz = z - .0155 + zf(min(max(x / L + .5, 0), 1)); X = x + r.gauss(0, .006); ticket(b, k, (X, -d - .0150, zz), (-5, r.gauss(0, 1.1), 0)); P.append(X)
        w_ = [i for i, q in enumerate(YREG) if abs(q - TKP.get(k, 0)) < .005]
        if w_ and r.random() < .30: Y.append((X, f"y{r.choice(w_)}", zz, r.choice((-1, 1))))      # its REG price is the one on the card
    for X, k, zz, sd in Y:      # its upper edge lies on the face of the rail, which leans 5 degrees; it hangs down from there
        for xc in (X + sd * .0625, X - sd * .0625, X + sd * .068, X - sd * .068):
            if abs(xc) < L / 2 - .033 and all(abs(xc - q) > .0605 for q in P): P.append(xc); yellow(b, k, xc, d, zz); break
def eff(key):
    """height a product takes on the shelf"""
    w, d, h = size(key); return d * .80 if BAGK.get(key) in ("dry", "bar") or key in ("ram_beef", "ram_chick", "cheese_m") else h
def levels(P, first=.155, last=1.66, top=2.30):
    """shelf heights that fit what stands on them: every section of a real shop has other ones -> [(z, clear, products)]"""
    z = first; k = 0; out = []
    while True:
        pr = P[k % len(P)]; hs = sorted(eff(q) for q, _ in pr); hm = hs[-1]; n = 1 if hm > .15 else 2 if hm > .075 else max(3, int(.17 / hm)); c = max(hm * n, .17) + r.uniform(.018, .045); nx_ = .003 + math.ceil((z + c + .040) / .0508) * .0508
        if nx_ > last:
            if hm < .24 and J[pr[0][0]]["kind"] in ("bag", "label"): pr = max(P, key=lambda q: max(eff(a) for a, _ in q)); hm = max(eff(a) for a, _ in pr)      # nothing low on the top board
            out.append((z, max(top - z, hm + .02), pr)); return out
        out.append((z, nx_ - .040 - z, pr)); z = nx_; k += 1
# ---------------------------------------------------------------- goods on a shelf
FLAT = {"dry": 1, "bar": 1}; TK = list(J)
def place(key, X, var=0, rz=0., rx=0., ry=0., lie=None, dk=0): S.obj(pk(key, var, dk)[0], X=X @ mat4((0, 0, 0), (rx, ry, rz)), ue_col=0)
TRAY = []
def trays(b):
    """cut-open delivery cartons that goods were left standing in"""
    for X_, w, d, h in TRAY: b.T.append(np4(X_)); ship(b, None, w, d, h, cutf=.8, col=r.uniform(.82, 1.02)); b.T.pop()
    TRAY.clear()
COOL = set("milk_w milk_2 milk_1 yog_s yog_p yog_v yog_b butter cheese_m cheese_c pizza peas_fz choc_carton oj_carton cream pops water sport_b sport_r soda_cola soda_lemon soda_orange soda_root soda_grape bulb candy1 candy2 candy3".split()); CLEAN = set("dew_liq dew_free bleach glassc suds_l suds_b dew_powder big_trash cloud_tis cloud_tis2 towels tp12 napk foil mint_tooth rusty_dry big_sand mit_fish mit_chick mit_beef charcoal".split()); PET = set("mit_fish mit_chick mit_beef rusty_dry".split())
def like(key):
    """goods that would stand next to this one"""
    h = size(key)[2]; return [k for k in TK if k != key and J[k]["kind"] == J[key]["kind"] and k not in COOL and k[:3] not in ("bar", "gum", "sod") and (k in CLEAN) == (key in CLEAN) and (k in PET) == (key in PET) and abs(size(k)[2] - h) < h * .13 and BAGK.get(k) == BAGK.get(key)]
def fill(X, keys, L, z, clear_, dep, zf=None, full=.95, deepmax=4, mass=1.):
    """one shelf: X = matrix with x along the shelf, -y to the aisle, origin in the middle at the back. keys = [(product, facings or 0)]. returns ticket places"""
    x = -L / 2 + r.uniform(.006, .02); tk_ = []; i = 0; zf = zf or (lambda a: 0); keys = [k for k in keys if eff(k[0]) <= clear_ * .99] or [("tol_corn", 4), ("lum_kidney", 4), ("ski_oil", 3)]
    while x < L / 2 - .05:
        key, nf = keys[i % len(keys)]; i += 1
        if mass < 1 and i > len(keys):      # rest of the board: something similar, not the same again
            q = [k for k in like(key) if eff(k) <= clear_ * .99 and all(k != a[1] for a in tk_)]; key, nf = (r.choice(q), 0) if q else (key, nf)
        w, d, h = size(key); kd = J[key]["kind"]; bk = BAGK.get(key); nf = nf or max(2, round(r.uniform(.20, .34) / w)); nf = max(1 if w > .11 else 2, round(nf * mass * r.uniform(.85, 1.15))) if mass < 1 else nf; lying = bk in ("dry", "bar") or key in ("ram_beef", "ram_chick", "cheese_m") ; end = key.startswith("loafly")
        if lying: ww, dd, hh = w, h, d * .80      # flat on its back, top to the rear
        elif end: ww, dd, hh = d, w, h             # loaves: end to the front
        else: ww, dd, hh = w, d, h
        if hh > clear_ * .99:
            if i > len(keys) * 2: break
            if hh > clear_: continue
        nst = max(1, int((clear_ * .97) / hh)); nst = min(nst, 5 if lying else 3 if kd in ("can", "box") and hh < .13 else 2 if kd in ("can", "box") and hh < .20 else 3 if key[:5] in ("tuna",) or hh < .06 else 1)
        if key[:3] in ("ski", "mit"): nst = min(6, int(clear_ * .9 / hh))
        if clear_ > .46 and kd in ("can", "box"): nst = min(int(clear_ / hh), 4 if hh < .13 else 2)
        nst = 1 if key in ("cream", "choc_carton", "oj_carton") else max(1, nst)      # nothing stands on a gable
        if kd == "label": nst = 1 if hh > .10 else min(2, nst)
        nd = max(1, min(deepmax, int(dep / (dd * 1.02)))); nd = min(nd, 3) if mass > 1 else nd; x0 = x; n_ = 0
        cut = kd == "can" and hh > .08 and nf >= 3 and x + ww * nf * 1.012 < L / 2 and r.random() < .17
        if cut: TRAY.append((X @ mat4((x + ww * nf * 1.012 / 2, -dep / 2 - .002, z + .0005)), ww * nf * 1.012 + .010, dep, r.uniform(.034, .055)))
        for f in range(nf):
            if x + ww > L / 2 + .001: break
            st = r.random(); gone = 0 if st < full else (nd if st > full + (1 - full) * .55 else r.randint(1, max(1, nd - 1))); shift = r.uniform(0, .014) if r.random() > .25 else r.uniform(.02, .07); lean = r.gauss(0, 1.8) if r.random() > .25 else r.gauss(0, 7); top_less = r.choice((0, 0, 0, 0, 0, 1, 1, 2)) if nst > 1 else 0; cy = 0
            for j in range(nd):
                if j < gone: cy += dd; continue
                y = -dep + .002 + dd / 2 + j * dd * 1.012 + shift + r.gauss(0, .0035); s_ = nst - (top_less if j == gone else r.choice((0, 0, 1)) if nst > 2 else 0); s_ = max(1, s_)
                dk = 0 if mass == 1 else min(2, (j - gone) + (gone > 0) + (shift > .05 and j > gone))
                if y + dd / 2 > .005: break
                zz = z + zf(min(max((x + ww / 2) / L + .5, 0), 1)) * (1 - j / max(nd, 1)); wrong = 0; zz += .003 if cut else 0
                for q in range(s_):
                    v = (5 if r.random() < .045 else r.randrange(5)) if kd == "can" else r.randrange(6); jx, jy = r.gauss(0, .0014), r.gauss(0, .002)
                    if lying: place(key, X @ mat4((x + ww / 2 + jx * 3, y - hh * 0 + dd / 2 * .97, zz + hh * (q + .5) + r.uniform(0, .004)), (90 + r.gauss(0, 3) - q * 1.0, r.gauss(0, 3), r.gauss(0, 5))) @ mat4((0, 0, 0)), v) if False else S.obj(pk(key, v, dk)[0], X=X @ mat4((x + ww / 2 + jx * 3, y - dd / 2, zz + hh * (q + .55) + .002), (0, 0, r.gauss(0, 5))) @ mat4((0, 0, 0), (-90 + r.gauss(0, 2.5), 0, 0)), ue_col=0)
                    elif end: S.obj(pk(key, v, dk)[0], X=X @ mat4((x + ww / 2 + jx * 2, y, zz + hh * q), (0, r.gauss(0, 1), 90 + r.gauss(0, 1.1))), ue_col=0)
                    elif kd == "can": place(key, X @ mat4((x + ww / 2 + jx, y + jy, zz + hh * q * .992)), v, dk=dk, rz=r.gauss(0, 24) if r.random() > .10 else r.uniform(60, 300))
                    elif kd == "bag" and bk in ("chip", "pouch", "big"): S.obj(pk(key, v, dk)[0], X=X @ mat4((x + ww / 2 + jx * 4, y - .01, zz), (-r.uniform(2, 12), r.gauss(0, 3), r.gauss(0, 6))), ue_col=0)
                    else: tw = max(-9, min(9, lean + r.gauss(0, 1.2))) if j == gone and kd == "box" else r.gauss(0, 1.6 if kd == "box" else 14 if abs(w - d) < .004 and key[:4] != "milk" else 1.8); place(key, X @ mat4((x + ww / 2 + jx * (1 if q == 0 else 3), y + jy * (1 if q == 0 else 2.5) - (abs(math.sin(math.radians(tw))) * ww * .5 if j == gone and kd == "box" and shift > .02 else 0), zz + hh * q)), v, tw + (180 if r.random() < .03 else 0), dk=dk)
            x += ww * (1.012 if kd != "bag" else .985 if bk != "chip" else .86); n_ += 1
        if n_ and (not tk_ or (x0 + x) / 2 - tk_[-1][0] > .058): tk_.append((min((x0 + x) / 2, L / 2 - .03), key))      # one ticket per group that really stands there
        if mass > 1 and r.random() < .075 and x < L / 2 - .16:      # somebody changed their mind
            q = [k for k in STRAY if eff(k) <= clear_ * .95 and k != key]; k2 = r.choice(q) if q else None
            if k2: w2, d2, h2 = size(k2); a2 = r.uniform(-28, 28); c2, s2 = math.cos(math.radians(a2)), abs(math.sin(math.radians(a2))); w3, d3 = w2 * c2 + d2 * s2, d2 * c2 + w2 * s2; place(k2, X @ mat4((x + w3 / 2 + .006, -dep + d3 / 2 + r.uniform(.004, .05), z + zf(min(max(x / L + .5, 0), 1)) + .0005)), r.randrange(3), a2); x += w3 + .014
        x += r.uniform(.003, .016) if r.random() > (.08 if mass <= 1 else .11) else r.uniform(.04, .11)
    return tk_
def gondola(name, uc, va, n, sides, H_=1.86, Z=(.155, .50, .83, 1.14, 1.45, 1.74), dep=(.42, .36, .36, .34, .32, .30), end=None, single=0, rail=None, sign=None):
    """double steel gondola along v. sides = (left list, right list) of shelves, each a list per section: Z order from below -> product lists"""
    b = B(); L = n * SEC; q = B()
    with b.at((uc, va + L / 2, 0), 90):
        [upright(b, -L / 2 + i * SEC, H_, not single) for i in range(n + 1)]
        for i in range(n):
            x = -L / 2 + (i + .5) * SEC; b.sheet(lambda a, e: (x + (a - .5) * (SEC - .014), -.004 + .0016 * math.sin(a * 7 + i) * math.sin(e * 5), .10 + e * (H_ - .11)), 8, 12, sm("peg", "#cfc7b0"), (0, 0, SEC, H_), col=(.30, .29, .27)); b.sheet(lambda a, e: (x + (.5 - a) * (SEC - .014), .004 + .0016 * math.sin(a * 7) * math.sin(e * 5), .10 + e * (H_ - .11)), 8, 12, sm("peg", "#cfc7b0"), (0, 0, SEC, H_), col=(.30, .29, .27)); b.box((SEC - .03, .022, .02), (x, 0, H_ - .012), CREAM, b=.002)
    for sd in (0, 1) if not single else (0,):
        ry = -90 if sd == 0 else 90      # side 0 looks towards smaller u
        for i in range(n):
            vc = va + (i + .5) * SEC; X = mat4((uc, vc, 0), ry); P = sides[sd][i % len(sides[sd])]()
            with b.at((uc, vc, 0), ry):
                d0 = dep[0]; b.sheet(lambda a, e: ((a - .5) * (SEC - .004), -d0 + .010 + .003 * math.sin(a * 11 + i), .0006 + e * .1235), 16, 3, CREAM, (0, 0, SEC, .1), col=(.55, .53, .50))
                for k, (z, up, prod) in enumerate(levels(P)):
                    d = .42 if k == 0 else .36 if z < 1.1 else .32; zf = shelf_(b, SEC, d, z, br=k > 0, rail=rail); tk_ = fill(X, prod, SEC - .012, z + .0015, up, d - .006, zf, mass=1.01); price_row(b, tk_, d, z, zf, SEC)
    if end is not None:      # shelves across the end that looks at the street
        X = mat4((uc, va - .012, 0), 0); EL = .86
        with b.at((uc, va - .012, 0), 0):
            [upright(b, s * EL / 2, H_ - .25, False) for s in (-1, 1)]; b.sheet(lambda a, e: ((a - .5) * EL, -.006, .10 + e * (H_ - .36)), 6, 8, sm("peg", "#cfc7b0"), (0, 0, EL, H_), col=(.34, .33, .31)); b.sheet(lambda a, e: ((a - .5) * EL, -.35, .0006 + e * .1235), 10, 2, CREAM, (0, 0, EL, .1), col=(.55, .53, .50))
            for k, (z, up, prod) in enumerate(levels(end, last=1.36, top=2.05)): zf = shelf_(b, EL, .36, z, br=k > 0, rail=rail); tk_ = fill(X, prod, EL - .012, z + .0015, up, .354, zf, mass=1.01); price_row(b, tk_, .36, z, zf, EL)
    if sign:      # painted sign on the bare steel over the end shelf
        with b.at((uc, va - .012, 0), 0): tag(b, sign[0], (r.gauss(0, .02), -.012, sign[1]), (0, r.gauss(0, 1.2), 0), w=sign[2], t=.003, curl=.004)      # end_sign
    trays(b); soil(b, .34, 0, foot=.42); S.add(b, "GROCER_" + name); w = dep[0] + .015; stand(uc - w, va - (.39 if end is not None else 0), uc + (w if not single else .03), va + L, H_)
    return b
def P_(s): return [(q.split("*")[0], int(q.split("*")[1]) if "*" in q else 0) for q in s.split()]
G = lambda *a: [[P_(s) for s in sec] for sec in a]
# ------------------------------------------------------------------ what stands where: families of goods, every board draws the ones the shop has shown least so far
import collections; USE = collections.Counter(); STRAY = "tol_corn qui_tom wo_straw jam_g hu_corn ski_light spice_pap sp_soda bi_graham ves_paste tm_bars mustard hh_corn pepper".split(); STRAY = [k for k in STRAY if k in J]
FAM = {k: v.split() for k, v in dict(veg="tol_peas tol_corn tol_mixed tol_carrot hh_corn hh_mush hh_diced", beans="lum_kidney lum_black lum_pinto lum_chick lum_white lum_lentil hh_beans eg_refr", tomato="ves_whole ves_crush ves_sauce ves_paste hh_diced eg_ench", soup="qui_tom qui_nood qui_chili qui_veg qc_stew qc_veg rus_beef rus_chick eg_chili", fruit="orc_peach orc_pine orc_pear sc_mand sc_pine sc_blue sc_fruit dun_evap", fish="ski_light ski_oil cp_sard cp_salm",
    pasta="ves_spag ves_ling ves_penne ves_fus mac pep_egg", rice="two_rice two_jas tr_rice pep_rice", dry="lub_black lub_pinto lub_lentil lub_white pep_egg", psauce="ves_mar ves_arr ves_pes", mex="salsa_m salsa_h salsa_v eg_taco hot hot_v", cond="ketchup mustard mayo bbq1 bbq2 bbq3 hot hot_v soy soy_t", pickle="pickle_d pickle_b pickle_r olives", oil="vegoil olive olive_b vinegar vinegar_w", jam="jam_s jam_g jam_p jam_o jam_b pb_c pb_x honey syrup", spice="spice_cin spice_gar spice_pap spice_chi spice_nut spice_lem", wob="wo_straw wo_orange wo_lemon",
    bake="flour sugar cake_y cake_d hu_corn sugar_c no_cocoa pancake sp_soda sp_starch", cereal="hon_flakes gol_rings coc_bould fru_puff hon_honey hon_oats st_star st_rais st_berry", bars="tm_bars tm_nut", crack="sna_water sna_salt qui_cook bi_butter bi_graham bi_wafer", tea="tea_black tea_green tea_cham tea_mint ll_lemon", coffee="cof_bag cof_bag2 mor_can mor_dark no_cocoa", chips="cri_salt cri_bbq cri_cream tru_nacho tru_ranch pip_pop twi_pret sam_pret sam_kett eg_tort", nuts="nut_mix nut_rais nut_cookie nut_candy candy1 candy2 candy3", pop="kc_pop", noodle="ram_beef ram_chick ht_stuff ht_gravy mac",
    bread="loafly loafly_w", laundry="dew_liq dew_free dew_powder sc_borax bleach", clean="glassc glassc_o bleach so_tabs sc_pads", dish="suds_l suds_b suds_g", paper="tp12 towels napk cloud_tis cloud_tis2", tis="cloud_tis cloud_tis2 napk", house="foil bulb big_trash big_sand mint_tooth", pet="mit_fish mit_chick mit_beef", petdry="rusty_dry", juice="juice_a juice_o").items()}
def faces_(w): return r.choice((2, 2, 3, 3)) if w < .05 else r.choice((1, 1, 2, 2, 3)) if w < .082 else r.choice((1, 1, 2, 2)) if w < .125 else r.choice((1, 1, 2)) if w < .16 else 1
def board(fs, L=SEC):
    out = []; F = fs.split(); share = L * 1.12 / len(F)
    for f in F:
        w0 = 0
        for k in sorted(FAM[f], key=lambda k: USE[k] + r.random() * .9):
            if any(k == a for a, _ in out): continue
            w, d, h = size(k); w = d if k.startswith("loafly") else w; n = faces_(w) if f != "bread" else 3; out.append((k, n)); USE[k] += n; w0 += n * w + .014
            if w0 > share: break
    return out
def G(*a): return [(lambda sec=sec: [board(s) for s in sec]) for sec in a]
CER = ["cereal", "crack", "coffee tea", "bake wob", "cereal", "cereal bars"]; BAK = ["bake", "bake pop", "spice wob spice", "jam bake", "coffee crack", "cereal"]; SNK = ["chips", "chips", "nuts pop", "crack bars", "chips", "chips"]; BRD = ["bread bake", "bread jam", "crack tea", "nuts", "cereal bars", "chips"]
CAN = ["beans dry", "tomato veg", "veg beans", "soup", "fish fruit", "fruit"]; SOU = ["soup rice", "psauce tomato", "noodle fish", "soup beans", "veg fruit", "soup"]; MEX = ["rice dry", "mex cond", "beans pickle", "spice mex", "pasta", "psauce mex"]; CON = ["oil juice", "cond", "pickle cond", "jam", "spice cond", "jam"]; PAS = ["rice dry", "pasta", "psauce pickle", "tomato fish", "pasta noodle", "oil"]
HOU = ["laundry", "clean dish", "dish house", "house tis", "tis", "paper"]; PET = ["petdry house", "pet clean", "house", "clean tis", "paper", "paper"]
quick = "quick" in sys.argv; VA = 3.62; E_ = lambda *a: [board(s, .86) for s in a]
gondola("shelves_G3", 6.27, VA, 4, sign=("w0", 1.38, .62), sides=(G(BRD, SNK, BAK, SNK), G(CER, BAK, SNK, CER)), end=[P_(s) for s in ("soda_cola*3 soda_orange*2 soda_lemon*2", "soda_root*3 soda_grape*3")] + E_("chips", "nuts"))
gondola("shelves_G4", 8.22, VA, 4, (G(CAN, SOU, PAS, MEX), G(CON, SOU, CAN, PET)), end=E_("tomato", "pasta", "psauce mex", "beans soup"))
gondola("shelves_G2", 4.35, VA, 4, sign=("w7", 1.40, .60), rail="red", sides=(G(HOU, CAN, PET, BRD), G(MEX, SNK, HOU, CON)), end=[P_("charcoal*2")] + E_("laundry", "dish clean", "tis"))
gondola("shelves_G5", 10.32, 5.50, 3, rail=m("alu"), sides=(G(PET, HOU, SOU), G(HOU, BAK, PET)), end=E_("juice oil") + [P_(s) for s in ("sport_b*3 sport_r*3", "water*9")] + E_("coffee tea"))
def strip(u_, v_, ry, key, n=7, z1=1.545):
    """hanging strip with small bags clipped on, at the end of a shelf: white plastic strip on a wire hook, header card, a clip for every bag"""
    X = mat4((u_, v_, 0), ry); b = B(); hb = size(key)[2] * .74; L = .17 * (n - 1) + .10
    with b.at((u_, v_, 0), ry):
        b.box((.042, .003, L), (0, 0, z1 - L / 2), gloss(), b=.0006, col=(.80, .80, .78)); b.box((.070, .003, .085), (0, -.0025, z1 - .030), gloss(), b=.0008, col=(.72, .05, .05)); b.card(.070, .085, (0, -.0057, z1 - .030), tm("poster_"), uv=TT("poster_" + key), t=.0006)
        s_ = 1 if ry > 0 else -1; yw = .011; b.box((.024, .003, .052), (s_ * .170, yw, z1 + .022), m("steel"), b=.0008); b.tube([(s_ * .168, yw - .001, z1 + .030), (s_ * .150, yw - .006, z1 + .034), (s_ * .010, .001, z1 + .034), (0, -.001, z1 + .026), (0, .0005, z1 - .006)], .0024, m("steel"), seg=8)      # arm hooked into the upright of the end shelf
        for i in range(n): z = z1 - .105 - i * .17; b.box((.020, .021, .016), (0, -.0115, z), gloss(), b=.002, col=(.85, .85, .83))
    for i in range(n):
        if r.random() < .16: continue
        z = z1 - .105 - i * .17; S.obj(pk(key, r.randrange(4))[0], X=X @ mat4((r.gauss(0, .003), -.020, z + .012), (r.gauss(-5, 2.5), r.gauss(0, 3), r.gauss(0, 5))) @ mat4((0, 0, -hb), 0, .74), ue_col=0, hang=1)
    S.add(b, f"GROCER_strip_{len(FURN)}_{key}")
strip(6.27 + .455, VA - .20, 90, "candy2"); strip(8.22 - .455, VA - .20, -90, "candy3", 6); strip(8.22 + .455, VA - .20, 90, "candy1", 6); strip(4.35 - .455, VA - .20, -90, "ram_beef", 6)
tick("gondolas")
# ================================================================== produce, left wall and island
exec(open(HERE + "/produce.py", encoding="utf-8").read()); tick("produce")
exec(open(HERE + "/counter.py", encoding="utf-8").read()); tick("counter")
exec(open(HERE + "/cooler.py", encoding="utf-8").read()); tick("cooler")
exec(open(HERE + "/floorstuff.py", encoding="utf-8").read()); tick("clutter")
exec(open(HERE + "/house.py", encoding="utf-8").read()); tick("room")
exec(open(HERE + "/t_look.py", encoding="utf-8").read()) if os.path.exists(HERE + "/t_look.py") else None
import settle; settle.unmix(S); tick("unmixed"); settle.settle(S, SUP); tick("settled")
S.save(); tick("saved")
