"""paint.py STORE|HOME: layout_PATCH.json -> the maps of the whole patch, 8192 x 4096 for 44 x 22 m (python paint.py STORE; needs cv2). v up = up in the picture.
road, |v| < hw:       U1 R crack G paint B tar A young patch, all as distances to the edge (.5 .. see EN), so the shader draws a sharp line at any size    U2 R grit G polish of wheels B oil A tone    N the relief
pavement:             U1 R crack G gum B leaf and rust stains A smooth margin the trowel left    U2 R dirt G worn down to the stones B dark stain A tone (each flag its own)
kerb, unrolled at |v| 9.9 .. 10.65 (starts at the gutter's edge): U1 R crack G chips B rubber and rust A moss    U2 as pavement"""
import sys, os, json, math, time; os.environ["OPENCV_IO_MAX_IMAGE_PIXELS"] = "99999999999"; import numpy as np, cv2; from scipy.spatial import cKDTree
H = os.path.dirname(os.path.abspath(__file__)); P = sys.argv[1]; R = "C:/Backyard/"; O = R + "world/hero/"; os.makedirs(O, exist_ok=True); D = json.load(open(f"{H}/layout_{P}.json")); sys.path.insert(0, H); import more; more.more(D, P); W_, H_ = 8192, 4096; L = D["L"]; K = W_ / L; HV = H_ / K / 2; HW, BACK, VE = D["hw"], D["back"], D["verge_end"]; r = np.random.default_rng(3); T0 = time.time(); say = lambda *a: print(f"[{time.time() - T0:4.1f}]", *a, flush=True); F = np.float32
KV = 9.9                                                                      # where the unrolled kerb starts
PXY = lambda q: np.stack([np.asarray(q, float)[..., 0] * K - .5, (HV - np.asarray(q, float)[..., 1]) * K - .5], -1)
u = ((np.arange(W_) + .5) / K).astype(F); v = (HV - (np.arange(H_) + .5) / K).astype(F)[:, None]; a = np.abs(v); ss = lambda p, q, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - p) / (q - p), 0, 1).astype(F))
def noise(size, seed, sv=None, o=1):
    """smooth noise -1..1, size in metres (sv = other size across), o octaves"""
    n = 0; am = 1
    for i in range(o): g = np.random.default_rng(seed * 101 + i).uniform(-1, 1, (max(4, int(2 * HV / (sv or size) * 2 ** i) + 4), max(4, int(L / size * 2 ** i) + 4))).astype(F); n = n + am * cv2.resize(g, (W_, H_), interpolation=cv2.INTER_CUBIC); am *= .55
    return (n / 1.25).astype(np.float16)                                        # half precision: the PC is short of memory
def near(lines, reach, base=9.):
    """signed distance to a set of (points, width): 0 on the edge, - inside; exact, not from pixels"""
    out = np.full((H_, W_), base, F)
    for Q, w in lines:
        Q, w = np.asarray(Q, float), np.asarray(w, float)
        for i in range(len(Q) - 1):
            A, B = Q[i], Q[i + 1]; m = reach + max(w[i], w[i + 1]); lo, hi = np.minimum(A, B) - m, np.maximum(A, B) + m; x0, x1 = max(int(lo[0] * K), 0), min(int(hi[0] * K) + 2, W_); y0, y1 = max(int((HV - hi[1]) * K), 0), min(int((HV - lo[1]) * K) + 2, H_)
            if x1 <= x0 or y1 <= y0: continue
            d = B - A; l2 = max(d @ d, 1e-12); X, Y = u[None, x0:x1] - A[0], v[y0:y1] - A[1]; t = np.clip((X * d[0] + Y * d[1]) / l2, 0, 1); q = np.sqrt((X - t * d[0]) ** 2 + (Y - t * d[1]) ** 2) - (w[i] + (w[i + 1] - w[i]) * t) / 2; s = out[y0:y1, x0:x1]; np.minimum(s, q.astype(F), out=s)
    return out
def area(polys, reach=.06):
    """signed distance to closed outlines, + inside"""
    d = near([(np.concatenate([p, p[:1]]), np.zeros(len(p) + 1)) for p in polys], reach, reach); m = np.zeros((H_, W_), np.uint8); [cv2.fillPoly(m, [np.round(PXY(p) * 16).astype(np.int32)], 1, cv2.LINE_8, 4) for p in polys]; return np.where(m > 0, d, -d)
rg_ = np.random.default_rng(404)
def disc(L_, soft=None):
    """signed distance to round spots (u, v, radius), + inside, a bit lumpy"""
    out = np.full((H_, W_), -9., F)
    for q in L_:
        x, y, rad = q[:3]; m = rad * 1.6 + .04; x0, x1, y0, y1 = max(int((x - m) * K), 0), min(int((x + m) * K) + 2, W_), max(int((HV - y - m) * K), 0), min(int((HV - y + m) * K) + 2, H_)
        if x1 <= x0 or y1 <= y0: continue
        X, Y = u[None, x0:x1] - x, v[y0:y1] - y; an = np.arctan2(Y, X); f1, f2, ph = r.uniform(.04, .16), r.uniform(.01, .05), r.uniform(0, 6, 2); s = out[y0:y1, x0:x1]; g3 = rg_.uniform(0, 1, 9); k3 = 1 + 1.3 * g3[0] * f1 * np.sin(2 * an + ph[0]) + (.03 + .13 * g3[1]) * np.sin(3 * an + ph[1]) + .11 * g3[2] * np.sin(5 * an + 6 * g3[3]) + .07 * g3[4] * np.sin(8 * an + 6 * g3[5])
        np.maximum(s, (rad * k3 - np.hypot(X, Y)).astype(F), out=s)
        if g3[6] < .4: w3 = 6.3 * g3[7]; l3 = rad * (.7 + .5 * g3[8]); np.maximum(s, (rad * (.35 + .35 * g3[1]) * k3 - np.hypot(X - math.cos(w3) * l3, Y - math.sin(w3) * l3)).astype(F), out=s)      # trodden: a lobe drawn out to one side
    return out
def EN(d, lo, hi): return np.clip((d - lo) / (hi - lo), 0, 1)                  # distance -> 0..1
def save(n, ch): cv2.imwrite(O + n, np.stack([c if c.dtype == np.uint8 else (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8) for c in ((ch[2], ch[1], ch[0]) + tuple(ch[3:]))], -1), [cv2.IMWRITE_PNG_COMPRESSION, 2])
road = (a < HW - .40); walk = (a > HW + .15) & (a < BACK + .05) if P == "STORE" else (a > HW + .15) & (a < BACK + .1); kerb = (a > KV - .1) & (a < KV + .9); hgt = np.zeros((H_, W_), F)
n03, n1, n4, n12 = noise(.33, 1, o=3), noise(1.1, 2, o=3), noise(4., 3, o=3), noise(12., 4, 5., o=2); fine = noise(.05, 5, o=2); say("noise")
MS = R + "assets/ms/"; r2 = np.random.default_rng(77)
def pic_(d, k): import glob; return cv2.imread(glob.glob(f"{MS}{d}_2k/*_{k}.jpg")[0], 0)
def lay(im, wm, hm, x, y, an, flip, fill, out, op):
    """a scanned picture (wm x hm metres) onto the map: its middle at x y, turned by an"""
    m = .5 * math.hypot(wm, hm); x0, x1, y0, y1 = max(int((x - m) * K), 0), min(int((x + m) * K) + 2, W_), max(int((HV - y - m) * K), 0), min(int((HV - y + m) * K) + 2, H_)
    if x1 <= x0 or y1 <= y0: return
    X, Y = np.meshgrid(u[x0:x1] - x, v[y0:y1, 0] - y); c, s_ = math.cos(an), math.sin(an); p, q = X * c + Y * s_, (-X * s_ + Y * c) * flip; s = out[y0:y1, x0:x1]; op(s, cv2.remap(im.astype(F), ((p / wm + .5) * im.shape[1] - .5).astype(F), ((.5 - q / hm) * im.shape[0] - .5).astype(F), cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=fill), out=s)
def scanned():
    """side cracks and small nets from scans (Megascans asphalt cracks), as distance to the edge; made narrower to 4 to 8 mm"""
    SD = {}
    for d, k in (("asphalt_crack_ukxodjdcw", "side"), ("asphalt_crack_ugcmfivcw", "up"), ("asphalt_crack_vh3odgzo", "side"), ("asphalt_crack_umegahkcw", "net"), ("asphalt_crack_umegfd0cw", "net")):
        m = (pic_(d, "Opacity") > 110).astype(np.uint8); m = np.rot90(m, 3).copy() if k == "up" else m; di, do = cv2.distanceTransform(m, cv2.DIST_L2, 5), cv2.distanceTransform(1 - m, cv2.DIST_L2, 5); rg = di[(di >= cv2.dilate(di, np.ones((5, 5))) - .01) & (di > 2)]; xs = np.where(m.any(0))[0]
        SD[d] = (cv2.GaussianBlur((do - di + max(np.median(rg) - 6.5, 0)) / 2048, (0, 0), 4), "net" if k == "net" else "side", xs[0] / 2048 - .5)
    S_ = [d for d in SD if SD[d][1] == "side"]; N_ = [d for d in SD if SD[d][1] == "net"]
    for x, y, an, l, main in D["stamps"]:
        if abs(y) > HW - .3: continue
        fl = r2.choice((-1, 1)); net = r2.random() < .34; d = r2.choice(N_ if net else S_); k = r2.uniform(.75, 1.25) if net else np.clip(l * 1.7, .45, 1.3); im, _, xs = SD[d]; an = main + r2.choice((0, math.pi)) + r2.normal(0, .12) if net else an; cx, cy = (x, y) if net else (x - xs * k * math.cos(an), y - xs * k * math.sin(an))
        lay(im * k, k, k, cx, cy, an, fl, 9., Cr, np.minimum)
def oils():
    """drips and pools of oil from scans: how much darker than the asphalt round them"""
    A = {}
    for d, w, h in (("oil_stain_sernecd", .5, .5), ("oil_stain_semlsbi", .5, .5), ("oil_stain_semqccd", .5, .5), ("large_oil_stain_seqlq3d", 2., 1.), ("oil_stain_sdfplbi", .5, 1.)):
        o_, b_ = pic_(d, "Opacity").astype(F) / 255, cv2.GaussianBlur(pic_(d, "BaseColor"), (0, 0), 6).astype(F) / 255; A[d] = (cv2.resize(o_ * np.clip(1.05 - b_ / .34, .12, 1), (512, 512), interpolation=cv2.INTER_AREA), w, h)
    big = [q for q in D["oil"] if q[2] > .05]; big = [big[i] for i in r2.permutation(len(big))]; n = 60 if P == "STORE" else 32; at = []
    for i in range(n):
        for try_ in range(25):                                                    # the same scan never twice where one looks: 11 m apart the large one, 4 m the small ones
            d = list(A)[int(r2.choice(5, p=[.34, .22, .20, .10, .14]))]; im, w, h = A[d]; x, y = (big[i % len(big)][:2] if i < len(big) and big else (r2.uniform(1, L - 1), r2.choice((-1, 1)) * (r2.choice((D["oilband"][1], HW - 1.45), p=[.45, .55]) + r2.normal(0, .22))))
            if all(e != d or math.hypot(x - X_, y - Y_) > (11 if w > 1 else 4) for e, X_, Y_ in at): break
        else: continue
        at.append((d, x, y)); s_ = r2.uniform(.7, 1.3)
        lay(im * r2.uniform(.6, 1.2), w * s_, h * s_, x, y, r2.uniform(0, 6.28) if w == h else (0 if w > h else math.pi / 2) + r2.normal(0, .15), r2.choice((-1, 1)), 0., oil, np.maximum)
    say(f"oil stains {len(at)}, large ones at", [round(float(x), 1) for d, x, y in at if A[d][1] > 1])
# ---------------------------------------------------------------- road
Cr = near([(c["p"], c["w"]) for c in D["cracks"]], .045); scanned(); say("cracks"); sl = [(np.asarray(c["p"])[::3], np.asarray(c["w"])[::3]) for c in D["seals"]]; Cs = near(sl, .03)
tarw = []
for q, w in sl:                                                               # the hose man's band: 5 to 9 cm wide, blobs where he stopped
    w_ = np.interp(np.arange(len(q)), np.linspace(0, len(q) - 1, 40), r.uniform(.045, .085, 40)); w_[:3] *= 1.5; w_[-3:] *= 1.4; o_ = r.normal(0, .006, (40, 2)); q2 = q + np.stack([np.interp(np.arange(len(q)), np.linspace(0, len(q) - 1, 40), o_[:, i]) for i in (0, 1)], 1); k = np.ones(9) / 9; q2 = np.stack([np.convolve(np.pad(q2[:, i], 4, "edge"), k, "valid") for i in (0, 1)], 1); tarw.append((q2, w_))
for p in D["patches"]:
    if p["tar"]: q = np.asarray(p["p"]); q = np.concatenate([q, q[:1]]); tarw.append((q[::2], np.interp(np.arange(len(q[::2])), np.linspace(0, len(q[::2]), 30), r.uniform(.7, 1.3, 30)) * p["tar"] * 1.4))
tar = -near(tarw, .05) + .004 * n03; say("tar"); young, step = np.full((H_, W_), -.06, F), np.zeros((H_, W_), F); tone = .5 + .13 * n4 + .07 * n1 + .06 * n12
for p in D["patches"]:
    d = area([np.asarray(p["p"])]); young = np.maximum(young, np.where(d > -.055, d, -9) - 0) if p["age"] < .2 else young; m = ss(-.006, .012, d); step += m * p["dz"] - .004 * np.exp(-((d - .0) / .012) ** 2) * (p["tar"] == 0); tone += m * ({1: -.10, 0: .05}[int(p["age"] < .5)] if p["age"] >= .2 else -.05); Cr = np.minimum(Cr, np.where(np.abs(d) < .05, np.abs(d) - .0016 + .003 * n03, 9)) if not p["tar"] else Cr
pt = cKDTree  # voronoi cells = crocodile skin in the tired places
al = np.zeros((H_, W_), F); alt = np.zeros((H_, W_), F)
for z in D["alli"]:
    (cx, cy), (rx, ry), c = z["c"], z["r"], z["cell"]; x0, x1, y0, y1 = max(int((cx - rx * 1.4) * K), 0), min(int((cx + rx * 1.4) * K), W_), max(int((HV - cy - ry * 1.5) * K), 0), min(int((HV - cy + ry * 1.5) * K), H_); X, Y = np.meshgrid(u[x0:x1], v[y0:y1, 0]); w = 1 - np.hypot((X - cx) / rx, (Y - cy) / ry) + .50 * n1[y0:y1, x0:x1] + .24 * n03[y0:y1, x0:x1]; g = np.stack(np.meshgrid(np.arange(cx - rx * 1.5, cx + rx * 1.5, c), np.arange(cy - ry * 1.7, cy + ry * 1.7, c * .85)), -1).reshape(-1, 2) + r.uniform(-.42, .42, (10 ** 6, 2))[:0].sum(); g = (g + r.uniform(-.46, .46, g.shape) * c)[r.random(len(g)) > .34]; q = np.stack([X + .020 * n03[y0:y1, x0:x1] + .007 * fine[y0:y1, x0:x1], Y + .020 * np.roll(n03, 211, 1)[y0:y1, x0:x1] + .007 * np.roll(fine, 77, 1)[y0:y1, x0:x1]], -1).reshape(-1, 2)
    d, i = cKDTree(g).query(q, 2, workers=4); e = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(g[i[:, 0]] - g[i[:, 1]], axis=1))).reshape(X.shape); wd = .0021 * np.clip(w * 2.2, 0, 1.2) * np.clip(.75 + 1.1 * np.roll(n03, 503, 1)[y0:y1, x0:x1] + .5 * n1[y0:y1, x0:x1], .12, 1.9); on = w > .02; s = Cr[y0:y1, x0:x1]; np.minimum(s, np.where(on, e - wd, 9).astype(F), out=s); al[y0:y1, x0:x1] = np.maximum(al[y0:y1, x0:x1], np.clip(w * 2.5, 0, 1)); alt[y0:y1, x0:x1] += (r.normal(0, 1, len(g))[i[:, 0]].reshape(X.shape) * np.clip(w * 2, 0, 1)).astype(F)
for z in D["net"]:                                                            # the wide net that an old road falls into: wandering, comes and goes
    y0, y1 = int((HV - HW) * K), int((HV + HW) * K); X, Y = np.meshgrid(u[::2], v[y0:y1:2, 0]); N1, N3, N4, NF = (n[y0:y1:2, ::2].astype(F) for n in (n1, n03, n4, fine)); c = z["cell"]; g = np.stack(np.meshgrid(np.arange(-2, L + 2, c), np.arange(-HW - 2, HW + 2, c * .85)), -1).reshape(-1, 2); g = g + r.uniform(-.48, .48, g.shape) * c; f_ = min(c, 2.) / 2.
    d, i = cKDTree(g).query(np.stack([X + (.34 * N1 + .075 * N3) * f_ + .012 * NF, Y + (.30 * np.roll(N1, 700, 1) + .075 * np.roll(N3, 300, 1)) * f_ + .012 * np.roll(NF, 99, 1)], -1).reshape(-1, 2), 2, workers=4); e = ((d[:, 1] ** 2 - d[:, 0] ** 2) / (2 * np.linalg.norm(g[i[:, 0]] - g[i[:, 1]], axis=1))).reshape(X.shape).astype(F); wd = z["w"] * np.clip(z["keep"] + 1.5 * N4 + .9 * N1, -1, 1) * (1 + .7 * N3); e = np.where(wd > 0, e - wd / 2, .05); Cr[y0:y1] = np.minimum(Cr[y0:y1], cv2.resize(np.clip(e, -.02, .05), (W_, y1 - y0), interpolation=cv2.INTER_CUBIC)); del X, Y, d, i, e
for x, y, a_ in {"STORE": [(10.65, 1.05, .24)]}.get(P, []): Cr = np.maximum(Cr, .045 * ss(a_, a_ * .75, np.hypot(u[None] - x, v - y)))      # short pieces of the net that look like a worm
tone += .035 * alt - .07 * al; bl = np.full((H_, W_), -.06, F)
for b in D["blobs"]: X, Y = (u[None] - b["c"][0]) / b["r"][0], (v - b["c"][1]) / b["r"][1]; q = (1 - np.hypot(X, Y) + .50 * n1 + .34 * n03 + .05 * fine) * min(b["r"]); bl = np.maximum(bl, q)            # cold mix thrown into a hole and driven flat
young = np.maximum(young, bl); hgt += .012 * ss(0, .06, bl) * road; Cr = np.where(bl > .0, .04, Cr); say("patches, crocodile skin")
wh = sum(np.exp(-((v + .05 * n12 - c) / w) ** 2) for c, w in D["wheel"]); ob = sum(np.exp(-((v - c + .08 * n12) / .34) ** 2) for c in D["oilband"]); polish = np.clip(wh * (.72 + .25 * noise(6., 7, .8, 2)), 0, 1); say("wheels")
oil = np.clip(ob * (.36 + .26 * noise(3., 8, .7, 3)), 0, 1)
for x, y, rad, k in D["oil"]:
    if rad > .05: continue                                                      # the big ones come from scans
    m = rad * 2.2 + .02; x0, x1, y0, y1 = max(int((x - m) * K), 0), min(int((x + m) * K) + 2, W_), max(int((HV - y - m) * K), 0), min(int((HV - y + m) * K) + 2, H_)
    if x1 > x0 and y1 > y0: q = np.hypot(u[None, x0:x1] - x, v[y0:y1] - y) + .25 * rad * n03[y0:y1, x0:x1]; s = oil[y0:y1, x0:x1]; s += (1 - s) * k * (.75 * ss(rad, rad * .7, q) + .25 * ss(rad * 2, rad * .3, q)) * (1 if rad < .03 else .6)
oils()
for s in D["skid"]:
    for o_ in (-.055, 0, .055): q = near([([s["a"], s["b"]], [.045, .045])], .06); break
    oil = np.maximum(oil, ss(.012, -.012, q - .055) * (.42 + .3 * noise(.02, 11, .035)) * (.55 + .45 * n1))
g = HW - .42; edge = g - a; dr = ss(.62, .0, edge + .26 * n1 + .16 * n03 + .24 * n4) * .50 + .42 * ss(.10, .0, edge + .06 * n03 + .05 * n1); pb = .13 * ss(2.4, 1.2, edge) * (1 if P == "STORE" else .6)
drift = ss(.05, .75, noise(2.2, 41, .9) + .35 * n1); dr += .55 * drift * ss(.34, .02, edge + .10 * n1 + .06 * n03)      # sand and grit that the last rain left: long tongues, not an even band
for d_ in D["drains"]: dr += .5 * np.exp(-(((u[None] - d_["u"]) / 1.2) ** 2 + ((v - d_["side"] * (HW - .2)) / .5) ** 2))
dirt = np.clip(dr + pb * (1 + n1) + .10 * (n03 > .5) * n1 - .25 * polish + .10 * al * (.5 + .5 * n03) + .16 * ss(.035, .0, Cr), 0, 1)
pa = [(np.stack([np.linspace(q["a"][i], q["b"][i], 2 + int(math.dist(q["a"], q["b"]) / .1)) for i in (0, 1)], 1), q["w"]) for q in D["paint"] + [s for s in D["spray"] if abs(s["a"][1]) < HW]]; pa = [(q + np.stack([0 * q[:, 0], .004 * np.sin(q[:, 0] * 1.3) + .002 * np.sin(q[:, 0] * 5)], 1), np.full(len(q), w)) for q, w in pa]; pnt = -near(pa, .045)
for (q_, w_), s_ in zip(pa, D["paint"] + [s for s in D["spray"] if abs(s["a"][1]) < HW]):
    if s_["k"] != "w": continue                                                 # stencilled bars have square ends
    A_, B_ = np.array(s_["a"]), np.array(s_["b"]); d_ = (B_ - A_) / math.dist(A_, B_); m_ = s_["w"] + .06; lo, hi = np.minimum(A_, B_) - m_, np.maximum(A_, B_) + m_; x0, x1, y0, y1 = max(int(lo[0] * K), 0), min(int(hi[0] * K) + 1, W_), max(int((HV - hi[1]) * K), 0), int((HV - lo[1]) * K) + 1
    if x1 > x0: t_ = (u[None, x0:x1] - A_[0]) * d_[0] + (v[y0:y1] - A_[1]) * d_[1]; s = pnt[y0:y1, x0:x1]; e_ = np.minimum(t_, math.dist(A_, B_) - t_); pnt[y0:y1, x0:x1] = np.where(np.abs(e_) < .4, np.minimum(s, e_), s)
if 1:
    wear = .55 * polish + .30 * n1 + .22 * n03 + .25 * n4 + .5 * al + .55 * ss(.03, 0, Cr) + .3 * dirt; pnt = np.where(pnt > -.04, pnt - .012 * ss(.20, .95, wear) - .005 * np.clip(n03, 0, 1), pnt); pnt = np.where(ss(.0, .01, young) * (np.array([p["age"] for p in D["patches"]]).min() < .1) > .5, -.05, pnt); say("paint and dirt")
for m in D["manholes"] + D["valves"]:                                         # new concrete or tar ring round every lid
    d = np.hypot(u[None] - m["u"], v - m["v"]) - m["r"]; k = ss(.16, .10, d + .03 * n03) if m["r"] > .2 else ss(.06, .03, d + .01 * n03); tone += .14 * k; dirt = np.clip(dirt + .5 * ss(.02, -.01, np.abs(d)), 0, 1); Cr = np.where(d < .15, np.minimum(np.abs(d - .13 - .02 * n03) - .001, .04) if m["r"] > .2 else .04, Cr); pnt = np.where(d < .0, -.05, pnt); step -= .006 * ss(.10, .0, np.abs(d))
hr = step + .0035 * n1 + .0012 * n03 + .0022 * ss(-.004, .010, tar) - .007 * ss(.004, -.003, Cr) - .0018 * ss(.026, .0, Cr) * (1 - ss(0, .01, young)) + .0011 * alt * al - .003 * ss(.55, .9, n03 + .4 * n1) * (al + .25); hgt = np.where(road, hr + hgt, 0)
U1 = [EN(Cr, -.010, .040), EN(pnt, -.025, .025), EN(tar, -.025, .025), EN(young, -.025, .025)]; U2 = [dirt, polish, oil, tone]; del Cr, Cs, tar, young, pnt, step, hr, al, alt, bl, wh, ob, polish, oil, dirt, dr, wear, edge, tone, tarw; U1, U2 = [[(np.clip(c, 0, 1) * 255 + .5).astype(np.uint8) for c in X] for X in (U1, U2)]; say("road")
U8 = lambda c: (np.clip(c, 0, 1) * 255 + .5).astype(np.uint8)
# ---------------------------------------------------------------- pavement
def outlines():
    """left and right edge of real cracks in concrete (Megascans), per 2048th of the picture: wander and width that no random number has"""
    o = []
    for d in ("concrete_crack_sfengfg", "concrete_crack_sfhmrfg", "concrete_crack_sfio1qg", "concrete_crack_sfelnxg", "concrete_crack_sfiqk0g", "concrete_crack_sfhotng", "concrete_crack_seznlkg"):
        m = pic_(d, "Opacity") > 110; x0, x1 = (lambda x: (x.min() + 60, x.max() - 60))(np.where(m.any(0))[0]); y = None; E = []
        for x in range(x0, x1):
            c = np.diff(np.r_[0, m[:, x].astype(np.int8), 0]); a_, b_ = np.where(c == 1)[0], np.where(c == -1)[0]
            if not len(a_): E.append((np.nan, np.nan)); continue
            i = int(np.argmax(b_ - a_)) if y is None else int(np.argmin(np.abs((a_ + b_) / 2 - y))); y = (a_[i] + b_[i]) / 2; E.append((a_[i], b_[i]))
        E = np.array(E, float); k = np.arange(len(E)); [E.__setitem__((slice(None), j), np.interp(k, k[np.isfinite(E[:, j])], E[np.isfinite(E[:, j]), j])) for j in (0, 1)]; w = E[:, 1] - E[:, 0]; w = np.minimum(w, np.percentile(w, 93)); c = E.mean(1); sm = lambda q, n_: np.convolve(np.pad(q, n_ // 2, mode="edge"), np.ones(n_) / n_, "valid")
        g_ = np.gradient(sm(c, 9)); c = np.cumsum(.62 * np.tanh(g_ / .62)); o.append((np.clip(c - sm(c, 301), -60, 60) / 2048, w / np.median(w)))      # a scan that turns back on itself becomes a worm when it is laid along my line: never steeper than 32 degrees
    return o
def real(cracks, r_):
    """my paths, the edges of real cracks along them: 1 to 9 mm, chipped on one side, thin again"""
    O_, thin, wide = outlines(), [], []
    for c in cracks:
        p, w = np.asarray(c["p"], float), np.asarray(c["w"], float); s_ = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        if s_[-1] < .03: continue
        n = max(4, int(s_[-1] / .005)); t = np.linspace(0, s_[-1], n); q = np.stack([np.interp(t, s_, p[:, i]) for i in (0, 1)], 1); w0 = np.interp(t, s_, w); of, wr = O_[r_.integers(len(O_))]; j = r_.integers(len(of)) + t * 2048 * r_.uniform(.7, 1.1) * r_.choice((-1, 1)); j = np.abs((j + len(of)) % (2 * len(of)) - len(of)).clip(0, len(of) - 1).astype(int)
        d = np.stack([np.convolve(np.pad(q[:, i], 12, mode="reflect", reflect_type="odd"), np.ones(25) / 25, "valid") for i in (0, 1)], 1) if n > 13 else q; d = np.gradient(d, axis=0); d /= np.maximum(np.hypot(*d.T), 1e-9)[:, None]; g = np.minimum(np.minimum(t, s_[-1] - t) / .05, 1); q2 = q + np.stack([-d[:, 1], d[:, 0]], 1) * (of[j] * .55 * g)[:, None]; f = np.clip(wr[j], .15, 2.6) ** 1.3; thin.append((q2, np.clip(w0 * .62 * f, .0009, .0085))); wide.append((q2, np.clip(w0 * 3.2 * np.clip(f - .8, 0, 2), 0, .030)))
    return thin, wide
thin_, wide_ = real(D["flag_cracks"], np.random.default_rng(91)); Fc = near(thin_, .045); Fw = near(wide_, .03); say("real cracks in the flags"); gum = disc([g_ for i, g_ in enumerate(D["gum"]) if i * 7 % 12 < 6]); T, M_, B_, WN, J_ = (np.zeros((H_, W_), F) for _ in range(5)); T += .5; J_ += .2
for f in D["flags"]:
    (u0, u1), (v0, v1), m = f["u"], f["v"], f["side"]; x0, x1 = max(int(u0 * K), 0), min(int(u1 * K) + 1, W_); y0, y1 = sorted((int((HV - m * v0) * K), int((HV - m * v1) * K))); y1 += 1
    if x1 <= x0: continue
    X, Y = u[None, x0:x1], a[y0:y1]; e = np.minimum(np.minimum(X - u0, u1 - X), np.minimum(Y - v0, v1 - Y)); T[y0:y1, x0:x1] = f["tone"] + .03 * r.normal(); J_[y0:y1, x0:x1] = e; mg = ss(.062, .052, e + .003 * n03[y0:y1, x0:x1]); M_[y0:y1, x0:x1] = np.maximum(mg, 0 if f["broom"] else .75); WN[y0:y1, x0:x1] = -.9 if f["new"] else r.normal(0, .16)
    hgt[y0:y1, x0:x1] += .0016 * ss(.03, .06, e) - .0035 * ss(.012, .0, e) - .0012 * np.exp(-((e - .055) / .006) ** 2)
n8 = noise(.8, 21, o=3); st = noise(2.6, 22, o=4); dk = noise(1.6, 23, o=4); walkm = walk | False
wn = np.clip(.42 + WN + .34 * n1 + .22 * n4 + .30 * ss(.25, .0, np.abs(a - (HW + BACK) / 2 - (.1 if P == "STORE" else 0)) - .55) * .8, 0, 1); dt = np.clip(.20 * ss(.10, .0, J_ + .03 * n1) + np.clip(.62 + .85 * n1 + .45 * n4, .16, 1.05) * ss(.018, .004, J_ + .011 * n03 + .004 * fine) + .16 * ss(.2, .8, dk) + .34 * ss(.03, 0, Fc) + .30 * ss(.35, .0, BACK - a + .10 * n1) * (P == "STORE") + .28 * ss(.35, .0, a - HW - .15 + .1 * n1) + .12 * n8, 0, 1)
wn = np.clip(wn + .75 * ss(.006, -.004, Fw + .004 * n03), 0, 1); del Fw      # beside a crack the skin has broken off: sand and stones
bs = np.clip(.62 * ss(.52, .82, dk + .25 * n03) + .35 * ss(.45, .75, st), 0, 1) * (.42 if P == "STORE" else .28); lf = np.clip(ss(.45, .9, st - .3 * n1) * .22, 0, 1)
for k in range(150 if P == "STORE" else 90):                                  # leaves and rusty things leave their print; spilled drinks and drips under the awning edge
    x, y, w = r.uniform(0, L), r.choice((-1, 1)) * r.uniform(HW + .2, BACK), r.uniform(.02, .055); x0, x1, y0, y1 = max(int((x - .15) * K), 0), min(int((x + .15) * K), W_), int((HV - y - .15) * K), int((HV - y + .15) * K); X, Y = u[None, x0:x1] - x, v[y0:y1] - y; an = np.arctan2(Y, X) + r.uniform(0, 6); q = np.hypot(X, Y) / (w * (.55 + .45 * np.abs(np.cos(2.5 * an)) ** .6)); s = lf[y0:y1, x0:x1]; np.maximum(s, ss(1.1, .8, q) * r.uniform(.25, .8), out=s)
if P == "STORE":
    for k in range(34):
        x, y, w = r.uniform(0, L), r.choice((-1, 1)) * r.uniform(HW + .3, BACK - .2), r.uniform(.05, .22); q = np.hypot((u[None] - x) * r.uniform(.7, 1.3), v - y)[max(int((HV - y - .6) * K), 0):int((HV - y + .6) * K)]; s = bs[max(int((HV - y - .6) * K), 0):int((HV - y + .6) * K)]; w2 = w * (1 + .35 * n03 + .3 * n1)[max(int((HV - y - .6) * K), 0):int((HV - y + .6) * K)]; np.maximum(s, (ss(1.06, .94, q / w2) * .35 + .3 * np.exp(-((q / w2 - .97) / .06) ** 2)) * r.uniform(.4, 1.), out=s)
hgt = np.where(walk, hgt - .004 * ss(.003, -.002, Fc) - .0025 * ss(.02, 0, Fc) + .0011 * ss(.0, .003, gum) - .0010 * ss(.5, .9, wn) * (.5 + .5 * n03) + .0011 * n8 - .003 * ss(.72, .86, n03 + .25 * n1) * ss(.5, .8, wn), hgt)
for s in D["spray"]:
    if abs(s["a"][1]) > HW: q = near([([s["a"], s["b"]], [s["w"]] * 2)], .05); bs = np.where(walk, bs, bs)
for i, c in enumerate((EN(Fc, -.010, .040), EN(gum, -.010, .010), lf, M_)): U1[i] = np.where(walk, U8(c), U1[i])
for i, c in enumerate((dt, wn, bs, np.clip(T + .09 * st + .05 * n4, 0, 1))): U2[i] = np.where(walk, U8(c), U2[i])
del Fc, gum, T, M_, B_, WN; say("pavement")
# ---------------------------------------------------------------- kerb strip: q = way along the profile from the gutter's front edge. .0-.40 pan, .40-.51 face, .51-.545 nose, .545-.66 top
KS = np.load(H + "/kerbscan.npz")
def used(m):
    """what is left clean of the concrete along one whole kerb (1 = clean), from six scanned kerbs laid end to end, turned round at random, 40 cm faded into each other: rows as Q in kerbscan.py"""
    g = np.random.default_rng(770 + m + (10 if P == "HOME" else 0)); n = KS[KS.files[0]].shape[0]; o = np.ones((n, W_), F); f = int(.4 * K); x = -int(g.uniform(.5, 4) * K); last = -1
    while x < W_:
        i = int(g.choice([j for j in range(len(KS.files)) if j != last])); last = i; t = KS[KS.files[i]].astype(F)[:, 12:-12]; t = t[:, ::-1] if g.random() < .5 else t; t = np.minimum(t, 1.05)
        w = np.minimum(np.arange(t.shape[1]) / f, 1.).astype(F)[None]; a0, a1 = max(x, 0), min(x + t.shape[1], W_)
        if a1 > a0: c = slice(a0 - x, a1 - x); o[:, a0:a1] = o[:, a0:a1] * (1 - w[:, c]) + t[:, c] * w[:, c]
        x += t.shape[1] - f
    return o
for m in (1, -1):
    y0, y1 = sorted((int((HV - m * (KV - .1)) * K), int((HV - m * (KV + .9)) * K))); sl_ = slice(y0, y1); q = (a[sl_] - KV); k = D["kerb"][str(m)]; js = np.array(k["joints"]); e = np.abs(u[None] - js[:, None]).min(0)[None]; seg = np.searchsorted(js, u); tn = np.array(k["tone"])[seg][None]; N1, N3, N4, N8 = n1[sl_], n03[sl_], n4[sl_], n8[sl_]
    face = ss(.395, .41, q) * ss(.53, .50, q); cr_ = np.minimum(e - .0010 + .0012 * N3, near([([(x, m * KV), (x + .03 * math.sin(9 * x), m * (KV + .4)), (x + .02 * math.sin(5 * x), m * (KV + .7))], [.003, .002, .0025]) for x in k["cracks"]], .045)[sl_]); chip = np.full(q.shape[:1] + (W_,), -9., F)
    for c in k["chips"]: X = u[None] - c["u"]; chip = np.maximum(chip, c["d"] * 1.15 * np.clip(1 - (np.abs(X) / c["l"]) ** 2.2, -1, 1) - np.abs(q - .522 - .1 * c["d"]) + .004 * N3)
    sc = np.zeros_like(chip)
    for s in k["scuffs"]: X = np.abs(u[None] - s["u"]) / s["l"]; w = ss(1, .75, X) * np.exp(-((q - .41 - .10 * s["h"] - .012 * np.sin(u[None] * 3 + s["u"])) / .016) ** 2) * s["a"] * (.10 + .90 * ss(-.15, .75, noise(.9, 31, .012)[sl_] * .7 + noise(.21, 33, .009)[sl_] * .6)); sc = np.maximum(sc, w) if not s["rust"] else np.maximum(sc, w * .45)
    dt = np.clip(.62 * drift[sl_] * ss(.21, .02, np.abs(q - .33) + .05 * N3 + .04 * N1) + .38 * ss(.30, .42, q) * ss(.47, .40, q + .03 * N3) + .62 * ss(.075, .0, np.abs(q - .385) - .01 - .05 * N1 - .03 * N4) + .45 * ss(.12, .0, q + .04 * N1) + .35 * ss(.02, 0, cr_) + .18 * N1 + .15 * ss(.60, .66, q) + .10, 0, 1); ms = np.clip(ss(.045, .0, np.abs(q - .402) + .02 * N3) * ss(-.1, .5, N4 + .5 * N1) + .8 * ss(.02, .0, cr_) * ss(0, .5, N1), 0, 1) * (.7 if P == "STORE" else 1.)
    wn = np.clip(.55 + .3 * N1 + .25 * N4 + .35 * ss(.5, .53, q), 0, 1); bs = np.clip(.55 * ss(.26, .36, q + .05 * N1) * ss(.44, .39, q) + .45 * ss(.35, .8, N8 + .3 * N3) * (1 - .5 * face), 0, 1); hk = -.005 * ss(.004, -.002, cr_) + .0012 * N3 + .0010 * N8 - .003 * ss(.70, .85, N3 + .2 * N1) * (1 - face) - .004 * ss(0, .008, chip) * (1 + .6 * N3); hgt[sl_] = hk
    us = 1 - used(m)[np.clip((q[:, 0] * K).astype(int), 0, len(KS[KS.files[0]]) - 1)] ; us = us * ss(-.02, .02, q) * ss(.68, .64, q); sc = np.maximum(sc * .8, ss(.26, .62, us) * face * .85); dt = np.clip(dt * .85 + us * .55 * ss(.46, .38, q), 0, 1); bs = np.clip(bs * .7 + ss(.10, .60, us) * .9 * (1 - .6 * face), 0, 1)      # tyres on the face, dirt in the pan, drips
    for i, c in enumerate((EN(cr_, -.010, .040), EN(chip, -.010, .010), sc, ms)): U1[i][sl_] = U8(c)
    for i, c in enumerate((dt, wn, bs, np.clip(tn + .06 * N4, 0, 1))): U2[i][sl_] = U8(c)
say("kerb"); s = cv2.GaussianBlur(hgt, (0, 0), .7); gx = (np.roll(s, -1, 1) - np.roll(s, 1, 1)) * K / 2; gy = (np.roll(s, -1, 0) - np.roll(s, 1, 0)) * K / 2; n = np.stack([-gx, gy * 1., np.ones_like(gx)]); n /= np.sqrt((n ** 2).sum(0)); n[1] *= -1      # picture rows run down: up slope = -d/drow; stored for DirectX (green flipped)
save(f"{P}_n.png", [n[i] * .5 + .5 for i in range(3)]); save(f"{P}_u1.png", U1); save(f"{P}_u2.png", U2); say("saved")
import subprocess; subprocess.run([sys.executable, "-X", "utf8", os.path.join(os.path.dirname(os.path.abspath(__file__)), "ends.py"), P], check=True)      # nothing small on the last row of the map
if "sheet" in sys.argv:
    Z = [cv2.resize(cv2.merge([c.astype(F) / 255 for c in (x[0], x[1], x[2])]), (2048, 1024), interpolation=cv2.INTER_AREA) for x in (U1, U2)]; cv2.imwrite(R + f"checks/WORLD/hero_{P}_maps.jpg", (np.vstack(Z) * 255).astype(np.uint8)[:, :, ::-1])
