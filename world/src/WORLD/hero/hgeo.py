"""hgeo.py STORE|HOME: road, kerbs, flags of a hero patch -> unreal/export/{HS,HH}_WORLD.{bin,json} and hero/geo_PATCH.npz (for look.py in Cycles).  C:/Python314/python.exe hgeo.py STORE
uv: metres along the patch, metres across + 11 (see paint.py); the kerb is unrolled at 9.9 .. 10.65 on its side"""
import sys, os, json, math; HH = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HH)); from shapes import *
P_ = sys.argv[1]; A = dict(STORE="HS", HOME="HH")[P_]; D = json.load(open(f"{HH}/layout_{P_}.json")); import more; more.more(D, P_); S0, L, KEY, HW = D["s0"], D["L"], D["key"], D["hw"]; r = np.random.default_rng(4); OUT = []
def xy(u, v): return pt(KEY, S0 + np.asarray(u, float), np.asarray(v, float))
def flat_n(P, I): n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); return n
def smooth(P, I, deg=40):
    n = flat_n(P, I); fn = n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; o = np.stack([np.bincount(I.ravel(), np.repeat(n[:, i], 3), len(P)) for i in range(3)], 1); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]; c = o[I.ravel()]; f3 = np.repeat(fn, 3, 0); return np.where(((c * f3).sum(1) > math.cos(math.radians(deg)))[:, None], c, f3)
def grid(n, m, flip): i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); q = np.stack([i, i + m, i + m + 1, i + 1], 1); I = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return I[:, ::-1] if flip else I
def put(name, P, I, UV, mat, deg=40): OUT.append((name, np.asarray(P, float), I, smooth(P, I, deg), np.asarray(UV, float)[I.ravel()], mat))
# ---------- road
w = HW - .42; us, vs = np.r_[-.03, np.linspace(0, L, int(L / .08) + 1), L + .03], np.r_[-w - .016, np.linspace(-w, w, int(2 * w / .08) + 1), w + .016]; U, V = np.meshgrid(us, vs, indexing="ij"); q = xy(U.ravel(), V.ravel()); x, y = q.T; dk = HW - np.abs(V.ravel())
def bumps(x, y): return .010 * plan.noise(x, y, 3.1) + .012 * plan.noise(x + 40, y + 9, 7.7) + .003 * plan.noise(x, y + 70, .9)
def road_z(x, y, dk): return plan.z(x, y) - .115 * (1 - np.clip(dk / HW, 0, 1)) ** 1.7 + (bumps(x, y) - .006) * ss(.43, 1.2, dk) + .004
z = road_z(x, y, dk)
for p in D["patches"]: b = np.array(p["p"]); pg = Polygon(b); m_ = np.where((np.abs(U.ravel() - b[:, 0].mean()) < np.ptp(b[:, 0]) / 2 + .2) & (np.abs(V.ravel() - b[:, 1].mean()) < np.ptp(b[:, 1]) / 2 + .2))[0]; pp = shapely.points(U.ravel()[m_], V.ravel()[m_]); d_ = shapely.distance(pg.exterior, pp) * np.where(shapely.contains(pg, pp), 1, -1); z[m_] += p["dz"] * ss(-.09, .09, d_)      # a hand wide slope: the sharp edge is in the relief map, a step here would show the mesh
zc_ = road_z(x, y, dk) - .004; z = zc_ + (z - zc_) * ss(0, .35, np.minimum(U.ravel(), L - U.ravel())); z[(U.ravel() < -.01) | (U.ravel() > L + .01)] -= .02; z[np.abs(V.ravel()) > w + .001] -= .03;      # at both ends exactly the height of the old road, a sealed saw cut lies over the seam (props.tar)
I = grid(len(us), len(vs), False); PP = np.c_[x, y, z]; UV = np.c_[U.ravel(), V.ravel() + 11]
for k in range(4): a = len(I) // 2; h = np.r_[I[:a][k * a // 4:(k + 1) * a // 4], I[a:][k * a // 4:(k + 1) * a // 4]]; s, inv = np.unique(h, return_inverse=True); put(f"{A}_road_{k}", PP[s], inv.reshape(-1, 3), UV[s], A + "_road", 80)
# ---------- kerb: (out from the kerb line, height over the gutter, share let down at a drive, way along the profile)
PRF = [(-.42, -.12, 0, -.02), (-.42, -.003, 0, 0), (-.413, .002, 0, .008), (-.34, -.004, 0, .08), (-.26, -.011, 0, .16), (-.18, -.018, 0, .24), (-.11, -.024, 0, .31), (-.06, -.028, .02, .36), (-.030, -.028, .06, .388), (-.012, -.020, .14, .402), (-.002, -.006, .25, .416), (.006, .018, .42, .436), (.014, .042, .58, .458), (.022, .066, .72, .480), (.029, .086, .84, .498), (.034, .097, .90, .509), (.041, .106, .94, .519), (.051, .112, .97, .530), (.064, .1165, .99, .544), (.085, .1190, 1, .566), (.115, .1205, 1, .596), (.144, .1210, 1, .624), (.153, .117, .97, .634), (.158, .105, .92, .646), (.160, -.25, 0, .70)]
for m in (1, -1):
    k = D["kerb"][str(m)]; js = np.array(k["joints"]); st = np.arange(0, L + 1e-6, .025); st = st[np.abs(st[:, None] - js[None]).min(1) > .008]; pit = [d["u"] for d in D["drains"] if d["side"] == m]; s = np.unique(np.concatenate([st, js - .005, js - .002, js + .002, js + .005] + [np.array([c["u"] + t * c["l"] for t in (-1, -.8, -.4, 0, .4, .8, 1)]) for c in k["chips"]] + [np.array([t - .417, t - .413, t + .413, t + .417]) for t in pit])); s = s[(s >= 0) & (s <= L)]; gr = (np.abs(s[:, None] - js[None]).min(1) < .003)
    q = xy(s, np.full(len(s), m * HW)); n_ = xy(s, np.full(len(s), m * (HW + 1.))) - q; zt = plan.z(*q.T); lo = low(*(q + n_ * .05).T); seg = np.searchsorted(js, s); tl = r.normal(0, .0035, len(js) + 1)[seg]; off = r.normal(0, .0018, len(js) + 1)[seg]; zg = zt - .115; zp = zt - .115 * (1 - .42 / HW) ** 1.7; wob = .0022 * plan.noise(s, s * 0 + 5 * m, .16) + .0016 * plan.noise(s, s * 0 + 9 * m, .05); ch = np.zeros(len(s))
    for c in k["chips"]: ch = np.maximum(ch, c["d"] * np.clip(1 - (np.abs(s - c["u"]) / c["l"]) ** 2.2, 0, 1) * (.8 + .5 * r.random(len(s))))
    PP, UU = [], []
    for i, (o, h, sh, pw) in enumerate(PRF):
        nose = math.exp(-((pw - .522) / .017) ** 2); H_ = zg + h - lo * sh + tl * (i > 8) if i > 6 else zp + (zg - .028 - zp) * ss(0, .36, max(pw, 0)) + (h if i == 0 else [-.003, .002, 0, 0, 0, 0][i - 1]); H_ = zt - .25 if i == len(PRF) - 1 else H_; edge = .35 + .65 * nose; o_ = o + off * (i > 0) + wob * edge * (1 <= i < len(PRF) - 1) + ch * nose * .75; H_ = H_ - ch * nose * .85 - gr * .006 * (0 < i < len(PRF) - 1) + wob * .5 * nose
        PP.append(np.c_[q + n_ * o_[:, None], H_]); UU.append(np.c_[s, np.full(len(s), m * (9.9 + pw) + 11)])
    PP, UU = np.stack(PP, 1), np.stack(UU, 1); M = len(PRF)
    KP = 9; inp = np.abs(s[:, None] - np.array(pit or [-9.])[None]).min(1) < .415      # over a drain the pan is cut out from the kerb's foot (point KP) on; the shaft gets walls of its own. One pulled sheet of 85 cm showed as a band of streaks
    for k2, i0 in enumerate(range(0, len(s) - 1, 700)):
        i1 = min(i0 + 701, len(s)); I = grid(i1 - i0, M, m < 0); I = I[~(inp[i0:i1][I // M].any(1) & (I % M).max(1).__le__(KP))]; put(f"{A}_kerb_{'L' if m > 0 else 'R'}{k2}", PP[i0:i1].reshape(-1, 3), I, UU[i0:i1].reshape(-1, 2), A + "_kerb", 50)
    for ip, t in enumerate(pit):
        a = np.where(s < t - .415)[0][-1]; b = np.where(s > t + .415)[0][0]; dd = np.array([0, .02, .06, .14, .30, .55, .85]); P, I, T, o = [], [], [], 0
        for top, uvt, dr_ in ((PP[a:b + 1, KP], UU[a:b + 1, KP], (0, -m)), (PP[a, :KP + 1], UU[a, :KP + 1], (1, 0)), (PP[b, :KP + 1], UU[b, :KP + 1], (-1, 0))):
            q_ = np.repeat(top[:, None], len(dd), 1).copy(); q_[..., 2] -= dd; P.append(q_.reshape(-1, 3)); T.append((np.repeat(uvt[:, None], len(dd), 1) + dd[None, :, None] * np.array(dr_)).reshape(-1, 2)); g = grid(len(top), len(dd), False); c_ = P[-1][g].mean(1); fn = np.cross(P[-1][g[:, 1]] - P[-1][g[:, 0]], P[-1][g[:, 2]] - P[-1][g[:, 0]]); mid = np.r_[xy(np.array([t]), np.array([m * (HW - .22)]))[0], 0]; f = ((mid - c_)[:, :2] * fn[:, :2]).sum(1) < 0; g[f] = g[f][:, ::-1]; I.append(g + o); o += len(P[-1])
        put(f"{A}_shaft_{'L' if m > 0 else 'R'}{ip}", np.concatenate(P), np.concatenate(I), np.concatenate(T), A + "_kerb", 30)
# ---------- flags
def slab(Q, h0, tilt, side, wear=1.):
    """Q outline (u, v) counter-clockwise in (u, v). Rounded, slightly crumbled edges; returns points, triangles, uv"""
    n = len(Q); r.normal(0, .0008, n); r.random(n); r.uniform(0, .013, n)       # these turns of the dice belonged to the old edge (one point every 8 cm); everything after them has to stay as it lies
    a1, a2 = np.roll(Q, -1, 0) - Q, Q - np.roll(Q, 1, 0); e_ = np.linalg.norm(a1, axis=1); a1 /= e_[:, None]; a2 /= np.linalg.norm(a2, axis=1)[:, None]; N = np.stack([-a1[:, 1] - a2[:, 1], a1[:, 0] + a2[:, 0]], 1); N /= np.maximum((N ** 2).sum(1) / 2, .3)[:, None]; c = Q.mean(0)
    k_ = np.maximum(1, np.round(e_ / .0105)).astype(int); f_ = np.concatenate([np.arange(k) / k for k in k_])[:, None]; mid_ = lambda X: np.repeat(X, k_, 0) * (1 - f_) + np.repeat(np.roll(X, -1, 0), k_, 0) * f_; Q, N = mid_(Q), mid_(N); n = len(Q)      # the inward direction runs evenly from the corner's mitre to the straight side: rows never cross
    x_, y_ = Q[:, 0] + 7.3 * c[0], Q[:, 1] + 3.1 * c[1]; f3, f1 = plan.noise(x_, y_, .041), plan.noise(x_ + 3, y_, .0135); g_ = ss(-.1, .5, plan.noise(x_, y_ + 9, .46))
    wb = np.clip(.0007 + .0013 * np.abs(f1) + wear * ((.0010 + .0030 * g_) * np.clip(f3 + .15, 0, 1) + (.0060 + .0050 * g_) * ss(.30, .55, f3 + .25 * f1 - .10 * (1 - g_)) * (.75 + .5 * f1)), .0004, .0105);      # crumbled edge: fine teeth everywhere, stretches of small bites, now and then a bite as long as a finger
    R_, Z_, V_ = [], [], []
    for e, h in ((.0012, -.08), (.0012, -.007), (.0036, -.0022), (.0085, -.0003), (.018, 0.)): R_.append(Q + N * (e + wb * (e < .012))[:, None]); Z_.append(np.full(n, h) - wb * .5 * (-.01 < h < -.0001)); V_.append(R_[-1] + N * min(h, 0))
    R_.append(c[None]); Z_.append(np.zeros(1)); V_.append(c[None]); W = np.concatenate(R_); Zz = np.concatenate(Z_) + h0 + (W - c) @ np.array(tilt); i = np.arange(n); j = (i + 1) % n; T = []
    for k in range(4): b = k * n; T += [np.stack([b + i, b + j, b + n + j], 1), np.stack([b + i, b + n + j, b + n + i], 1)]
    T.append(np.stack([4 * n + i, 4 * n + j, np.full(n, 5 * n)], 1)); return W, Zz, np.concatenate(T), np.concatenate(V_)
def ring(u0, u1, v0, v1, h=.08): f = lambda a, b: np.linspace(a, b, max(2, int(abs(b - a) / h)) + 1)[:-1]; return np.concatenate([np.c_[f(u0, u1), np.full(len(f(u0, u1)), v0)], np.c_[np.full(len(f(v0, v1)), u1), f(v0, v1)], np.c_[f(u1, u0), np.full(len(f(u1, u0)), v1)], np.c_[np.full(len(f(v1, v0)), u0), f(v1, v0)]])
class Height:
    """top of a heap of triangles at many places, binned in cells of 6 cm (numpy only)"""
    def __init__(o, P, I, c=.06):
        T = P[I]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); T = T[np.abs(n[:, 2]) > 1e-9]; o.c, o.o = c, T[..., :2].reshape(-1, 2).min(0) - c; a, b = ((T[..., :2].min(1) - o.o) / c).astype(int), ((T[..., :2].max(1) - o.o) / c).astype(int); d = b - a + 1; N_ = d.prod(1); t = np.repeat(np.arange(len(T)), N_); k = np.arange(len(t)) - np.repeat(np.cumsum(N_) - N_, N_); i, j = a[t, 0] + k % d[t, 0], a[t, 1] + k // d[t, 0]
        o.W = int(b[:, 0].max()) + 2; key = j * o.W + i; q = np.argsort(key, kind="stable"); o.key, o.t, o.T = key[q], t[q], T
    def __call__(o, Q, top=None):
        """highest surface under each (x, y), not above top; -inf where there is nothing"""
        ij = np.floor((Q[:, :2] - o.o) / o.c).astype(int); key = np.where((ij >= 0).all(1) & (ij[:, 0] < o.W), ij[:, 1] * o.W + ij[:, 0], -1); a, b = np.searchsorted(o.key, key), np.searchsorted(o.key, key, "right"); n = b - a; p = np.repeat(np.arange(len(Q)), n); t = o.T[o.t[np.arange(len(p)) - np.repeat(np.cumsum(n) - n, n) + np.repeat(a, n)]]
        A, B, C, X = t[:, 0], t[:, 1] - t[:, 0], t[:, 2] - t[:, 0], Q[p, :2] - t[:, 0, :2]; D_ = B[:, 0] * C[:, 1] - B[:, 1] * C[:, 0]; u = (X[:, 0] * C[:, 1] - X[:, 1] * C[:, 0]) / D_; v = (B[:, 0] * X[:, 1] - B[:, 1] * X[:, 0]) / D_; z = A[:, 2] + u * B[:, 2] + v * C[:, 2]; k = (u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6); k &= (z <= top[p]) if top is not None else True; H = np.full(len(Q), -np.inf); np.maximum.at(H, p[k], z[k]); return H
G = {}
def add_slab(Q, h0, tilt, g):
    W, Zz, T, Vu = slab(Q, h0, tilt, 1); p = xy(W[:, 0], W[:, 1]); zz = plan.z(*p.T) - low(*p.T) + Zz; G.setdefault(g, []).append((np.c_[p, zz], T, np.c_[Vu[:, 0], Vu[:, 1] + 11]))
for f in D["flags"]: v0, v1 = sorted((f["side"] * f["v"][0], f["side"] * f["v"][1])); add_slab(ring(f["u"][0] + .0008, f["u"][1] - .0008, v0 + .0008, v1 - .0008), f["h"], f["tilt"], f"{'L' if f['side'] > 0 else 'R'}{int(f['u'][0] // 15)}")
if P_ == "HOME":
    for l in D["lows"]:                                                        # aprons of the drives, cast in two halves
        if l["what"] != "drive": continue
        c, h_, m = l["u"], l["hw"], l["side"]; a0, a1 = HW + .168, D["verge_end"] - .006
        for t in (-1, 1): q = np.array([(c, a0), (c + t * (h_ + .52), a0), (c + t * (h_ + .12), a1), (c, a1)]); q[:, 1] *= m; q[0, 0] += t * .004; q[3, 0] += t * .004; g = shapely.geometry.polygon.orient(Polygon(q), 1); e = np.array(g.exterior.coords)[:-1]; e = np.concatenate([np.linspace(e[i], e[(i + 1) % 4], max(2, int(math.dist(e[i], e[(i + 1) % 4]) / .09)) + 1)[:-1] for i in range(4)]); add_slab(e, .006, r.normal(0, .002, 2), "A")
for g, X in G.items(): o = np.cumsum([0] + [len(a[0]) for a in X]); put(f"{A}_walk_{g}", np.concatenate([a[0] for a in X]), np.concatenate([a[1] + k for a, k in zip(X, o)]), np.concatenate([a[2] for a in X]), A + "_walk", 30)
_o = np.cumsum([0] + [len(a[0]) for X in G.values() for a in X]); SLABS = Height(np.concatenate([a[0] for X in G.values() for a in X]), np.concatenate([a[1] + k for a, k in zip([a for X in G.values() for a in X], _o)]))
for m in (1, -1):                                                             # earth in the joints, a finger's breadth under the flags
    a0, a1 = [f for f in D["flags"] if f["side"] == m][0]["v"][0], D["back"]; us, vs = np.linspace(0, L, 881), np.r_[a0 - .007, a0 + .006, np.linspace(a0 + .03, a1 - .002, 28)] * m; U, V = np.meshgrid(us, vs, indexing="ij"); kj = (np.abs(V.ravel()) < a0 + .01) * (P_ == "STORE"); q = xy(U.ravel(), V.ravel()); zr = .010 - .0085 + .0015 * plan.noise(q[:, 0], q[:, 1], .4) + kj * (.0055 + .0035 * plan.noise(q[:, 0], q[:, 1], .23))
    for f in D["flags"]:                                                       # sunk or tilted flags: the earth stays 9 mm under them (it lay in one plane with 26 of them and flickered)
        if f["side"] != m: continue
        k = (U.ravel() > f["u"][0] - .06) & (U.ravel() < f["u"][1] + .06) & (np.abs(V.ravel()) > f["v"][0] - .17) & (np.abs(V.ravel()) < f["v"][1] + .17); c_ = np.array([np.mean(f["u"]), m * np.mean(f["v"])]); zr[k] = np.minimum(zr[k], f["h"] + (np.c_[U.ravel()[k], V.ravel()[k]] - c_) @ np.array(f["tilt"]) - .009 + .004 * kj[k])
    z = plan.z(*q.T) - low(*q.T) + zr
    hs = SLABS(np.c_[q, z]); hs = np.where(np.isfinite(hs), hs, np.inf).reshape(U.shape); e_ = np.pad(hs, 1, mode='edge'); hs = np.min([e_[1 + i:e_.shape[0] - 1 + i, 1 + j:e_.shape[1] - 1 + j] for i in (-1, 0, 1) for j in (-1, 0, 1)], 0).ravel(); z = np.minimum(z, hs - .006 + .003 * kj)      # a flag is flat, the ground under it bends at a dropped kerb: the earth came through (98.05 -291.44)
    put(f"{A}_bed_{'L' if m > 0 else 'R'}", np.c_[q, z], grid(881, 30, m < 0), np.c_[U.ravel(), m * (np.abs(V.ravel()) + .008 * np.clip(1 - (np.abs(V.ravel()) - a0 + .007) / .037, 0, 1)) + 11], A + "_walk", 80)
if P_ == "STORE":                                                             # between the last flags and the shop fronts: a strip of poured cement up to the walls (the ground showed there 5 cm lower, an open slit of 10 to 25 cm)
    for m in (1, -1):
        b0 = D["back"]; us, vs = np.linspace(0, L, 881), np.r_[b0 - .012, b0 + .004, np.linspace(b0 + .03, b0 + .62, 9)] * m; U, V = np.meshgrid(us, vs, indexing="ij"); q = xy(U.ravel(), V.ravel()); e = np.abs(V.ravel()) - b0
        z = plan.z(*q.T) - low(*q.T) - .0040 + .0010 * ss(0, .45, e) + .0016 * plan.noise(q[:, 0], q[:, 1], .7) + .0008 * plan.noise(q[:, 0], q[:, 1], .16); hs = SLABS(np.c_[xy(U.ravel(), m * np.minimum(np.abs(V.ravel()), b0 - .02)), z]); k = np.isfinite(hs); z[k] = np.minimum(z[k], hs[k] - .0022 + .0014 * ss(.05, .5, e[k]))      # never above the flag beside it
        sf = f"{os.path.dirname(os.path.abspath(__file__))}/soil_{A}_fill_{'L' if m > 0 else 'R'}.npy"
        if os.path.exists(sf):                                                # gaps between the shops: my own soil ran through the strip at a hair's breadth. There the strip dives under it (list from inspect/fillcheck.py)
            so = np.pad(np.load(sf), ((0, 0), (2, 0)), constant_values=np.nan); Z_ = z.reshape(U.shape); near = (so - Z_ > -.0035) & (so - Z_ < .006); w_ = near.astype(float); w_ = np.max([np.roll(np.roll(w_, i, 0), j, 1) for i in range(-3, 4) for j in (-1, 0, 1)], 0); w_[:, :2] = 0; w_ = np.mean([np.roll(w_, i, 0) for i in (-1, 0, 1)], 0); w_[near] = 1
            z = np.minimum(Z_, np.where(np.isfinite(so), so, Z_) * w_ + Z_ * (1 - w_) - .008 * w_).ravel(); print("strip", 'L' if m > 0 else 'R', "goes under the soil at", int(near.sum()), "points")
        put(f"{A}_fill_{'L' if m > 0 else 'R'}", np.c_[q, z], grid(881, len(vs), m < 0), np.c_[U.ravel(), m * (b0 - .35 + e * .48) + 11], A + "_walk", 80)
def line(cu, cv, nu, nv, off, dep, ref):
    """a narrow strip along the points (cu, cv): rows at off (across), each dep under the lower of the two sides"""
    k = len(off); U = cu[:, None] + nu * np.asarray(off); V = cv[:, None] + nv * np.asarray(off); q = xy(U.ravel(), V.ravel()); return np.c_[q, (ref[:, None] - dep).ravel()], np.c_[U.ravel(), np.abs(V.ravel()) * np.sign(cv[0]) + 11]
def soil():
    """earth, dust and moss in the joints of the flags: nearly flush here, washed out there (one even depth made black lines of all joints), and the crumbled edge of the asphalt on the gutter pan"""
    h = Height(np.concatenate([o[1] for o in OUT]), np.concatenate([o[2] + k for o, k in zip(OUT, np.cumsum([0] + [len(o[1]) for o in OUT]))])); step = .009; OF = np.array((-.0160, -.0095, -.0068, -.0040, -.0012, .0016, .0042, .0069, .0095, .0160)); LO = np.array([.0034, .0010, .0004, 0, 0, .0001, .0002, .0005, .0011, .0036])      # the outer rows run in under both flags: 9.5 mm left a black slit where an edge is crumbled
    for m in (1, -1):
        F_ = [f for f in D["flags"] if f["side"] == m]; a0 = min(f["v"][0] for f in F_); J = []
        for f in F_:
            if .05 < f["u"][1] < L - .05: v = np.arange(f["v"][0] + .004, f["v"][1] - .003, step); J.append((np.full(len(v), f["u"][1]), v, 1, 0, .10))
            if f["v"][1] < D["back"] - .02: u = np.arange(max(f["u"][0] - .013, 0) + .001, min(f["u"][1] + .013, L) - .001, step); J.append((u, np.full(len(u), f["v"][1]), 0, 1, .10))      # over the crossings too
        if ST_: u = np.arange(.05, L - .05, step); J += [(u, np.full(len(u), a0 - .0015), 0, 1, -.05), (u, np.full(len(u), D["back"] + .001), 0, 1, .22)]
        P, I, T, o = [], [], [], 0
        for cu, cv, nu, nv, bias in J:
            if len(cu) < 4: continue
            cv = cv * m; w1 = .0013 * plan.noise(cu * 1., cv + 3, .21) + .0007 * plan.noise(cu, cv + 8, .05); cu, cv = cu + nu * w1, cv + nv * w1; g = np.min([h(np.c_[xy(cu + nu * t, cv + nv * t), np.zeros(len(cu))]) for t in (-.024, .024)], 0); e2 = np.hypot(cu - cu[0], cv - cv[0]); e2 = np.minimum(e2, e2[-1] - e2) < .024; gi = np.isfinite(g) & ~e2
            if gi.sum() > 3: k9 = e2 & (np.abs(np.arange(len(g)) - np.interp(np.arange(len(g)), np.where(gi)[0], np.where(gi)[0])) < 6); g = np.where(k9, np.interp(np.arange(len(g)), np.where(gi)[0], g[gi]), g)      # at a crossing the flags beside are missing: the earth keeps the height it had before it
            q0 = xy(cu, cv); n_ = plan.noise(q0[:, 0], q0[:, 1], .47) * .75 + plan.noise(q0[:, 0] + 9, q0[:, 1], .13) * .45 + bias + (.22 if not ST_ else .0); fi = ss(-.28, .30, n_); dep = .0125 * (1 - fi) + .0013 * fi + .0007 * plan.noise(q0[:, 0], q0[:, 1] + 5, .035)
            X_ = cu[:, None] + nu * OF; Y_ = cv[:, None] + nv * OF; cr = plan.noise(X_.ravel(), Y_.ravel() + 21, .011).reshape(X_.shape) * .0011 + np.maximum(0, plan.noise(X_.ravel() + 5, Y_.ravel(), .026).reshape(X_.shape) - .25) * .0030      # crumbs and little clods: a smooth strip looked like a slat of wood
            q, uv = line(cu, cv, nu, nv, OF, np.maximum(dep[:, None] + LO - cr, .0004), g); k8 = len(OF); ok = np.repeat(np.isfinite(g), k8); t = grid(len(cu), k8, (m < 0) != (nu > 0)); t = t[ok[t].all(1)]; q[~ok] = [*q0[0], 0]; P.append(q); T.append(uv); I.append(t + o); o += len(q)
        P, I, T = np.concatenate(P), np.concatenate(I), np.concatenate(T); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])[:, 2] < 0; I[f] = I[f][:, ::-1]; put(f"{A}_soil_{'L' if m > 0 else 'R'}", P, I, T, A + "_walk", 80); print("soil", 'L' if m > 0 else 'R', len(J), "joints", len(I), "triangles")
        u = np.arange(.03, L - .03, step); pit = np.array([d["u"] for d in D["drains"] if d["side"] == m] or [-9.]); w = np.clip(.0075 + .0055 * plan.noise(u, u * 0 + 3 * m, .38) + .0045 * plan.noise(u, u * 0 + 5 * m, .09) + .0025 * plan.noise(u, u * 0 + 7 * m, .035), .0005, .0175); dk = np.stack([.436 + 0 * u, .4205 + 0 * u, .420 - w * .55, .420 - w], 1); U = np.repeat(u[:, None], 4, 1); V = m * (HW - dk); q = xy(U.ravel(), V.ravel()); zr = road_z(*q.T, np.maximum(dk, .42).ravel()).reshape(dk.shape) + np.array([-.0008, .0006, -.0008, 0]); hp = h(np.c_[q, np.zeros(len(q))]).reshape(dk.shape); hp = np.where(np.isfinite(hp), hp, zr); zr[:, 3] = hp[:, 3] - .0012; zr[:, 2] = np.maximum(zr[:, 2], hp[:, 2] + .0006); t = grid(len(u), 4, m < 0); no = np.repeat(np.abs(u[:, None] - pit[None]).min(1) < .43, 4); t = t[~no[t].any(1)]; P = np.c_[q, zr.ravel()]
        f = np.cross(P[t[:, 1]] - P[t[:, 0]], P[t[:, 2]] - P[t[:, 0]])[:, 2] < 0; t[f] = t[f][:, ::-1]; put(f"{A}_lip_{'L' if m > 0 else 'R'}", P, t, np.c_[U.ravel(), V.ravel() + 11], A + "_road", 80)
ST_ = P_ == "STORE"; soil()
# ---------- what lies about: grit in the gutter, twigs, scraps of leaves, cigarette ends. Colours per corner
LO = dict(P=[], I=[], C=[]); CNT = [0]; COL = {}
for name, P, I, N, UV, mat in OUT:                                            # painted kerb: how yellow, in the first colour channel
    if mat.endswith("_kerb"): y_ = sum((ss(a - .03, a + .03, UV[:, 0]) * (1 - ss(b - .03, b + .03, UV[:, 0])) * ((UV[:, 1] > 11) == (sd > 0)) for sd, a, b in D["yellow"]), np.zeros(len(UV))); COL[name] = np.c_[y_, np.ones((len(UV), 3))]
def loose(P, I, C): LO["P"].append(P); LO["I"].append(I + CNT[0]); LO["C"].append(np.broadcast_to(C, (len(P), 4))); CNT[0] += len(P)
def top(u, v):
    """height of what one walks on at (u, v)"""
    q = xy(u, v); a = np.abs(v); zt = plan.z(*q.T) - low(*q.T); return q, np.where(a < HW - .42, road_z(*q.T, HW - a), np.where(a < HW, plan.z(*q.T) + (lambda zp: zp + (-.143 - zp) * ss(0, .36, a - HW + .42))(-.115 * (1 - .42 / HW) ** 1.7) + .0012, np.where(a < HW + .16, zt + .002, np.where(a > (D["verge_end"] if P_ == "HOME" else HW), zt + .011, zt + .006))))
g_ = (1 + 5 ** .5) / 2; ICO = np.array([(-1, g_, 0), (1, g_, 0), (-1, -g_, 0), (1, -g_, 0), (0, -1, g_), (0, 1, g_), (0, -1, -g_), (0, 1, -g_), (g_, 0, -1), (g_, 0, 1), (-g_, 0, -1), (-g_, 0, 1)]) / 1.902; ICF = np.array([(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)])
def spread(n, where):
    """n places (u, v): gutter = washed together in drifts, all = thin everywhere, foot = along walls and kerb backs"""
    if where == "gutter": c = r.uniform(0, L, max(16, n // 30)); u = r.choice(c, n) + r.normal(0, .55, n) * r.random(n); v = HW - .03 - np.abs(r.normal(0, .10, n)) - (r.random(n) < .12) * r.uniform(0, .8, n)
    elif where == "foot": c = r.uniform(0, L, max(3, n // 12)); u = r.choice(c, n) + r.normal(0, .5, n); v = np.where(r.random(n) < .6, D["back"] - .03 - np.abs(r.normal(0, .10, n)), HW + .19 + np.abs(r.normal(0, .08, n)))
    elif where == "drift":                                                     # what the last rain left: tongues against the kerb, thick at the head, running out to nothing
        k = r.choice(len(DRIFT), n, p=DRIFT[:, 1] / DRIFT[:, 1].sum()); t = r.beta(1.15, 2.3, n); c_, l_, d_, sd = DRIFT[k].T; w_ = (.018 + .062 * (1 - t) ** 1.4) * (.8 + .35 * np.sin(c_ * 7 + t * l_ * 9))
        return np.clip(c_ + d_ * t * l_ + r.normal(0, .07, n) * (1.2 - t), .05, L - .05), (HW - .008 - np.abs(r.normal(0, 1, n)) * w_) * sd
    elif where == "joint":                                                     # in the joints of the flags, washed together in places: nobody sweeps there
        J = [((f["u"][1], f["v"][0]), (f["u"][1], f["v"][1])) for f in D["flags"] if .05 < f["u"][1] < L - .05] + [((max(f["u"][0], 0), f["v"][1]), (min(f["u"][1], L), f["v"][1])) for f in D["flags"] if f["v"][1] < D["back"] - .02]; sd = np.array([f["side"] for f in D["flags"] if .05 < f["u"][1] < L - .05] + [f["side"] for f in D["flags"] if f["v"][1] < D["back"] - .02])
        J = np.array(J); l_ = np.linalg.norm(J[:, 1] - J[:, 0], axis=1); w = l_ * np.exp(r.normal(0, 1.0, len(J))); c = r.choice(len(J), max(8, n // 14), p=w / w.sum()); k = r.choice(len(c), n); t = np.clip(r.uniform(0, 1, len(c))[k] + r.normal(0, .10, n) / l_[c[k]], .01, .99); e = r.normal(0, .0045, n) + (r.random(n) < .15) * r.normal(0, .02, n); q = J[c[k], 0] * (1 - t)[:, None] + J[c[k], 1] * t[:, None]; al_ = (J[c[k], 1, 0] - J[c[k], 0, 0]) > .01
        return np.clip(q[:, 0] + np.where(al_, 0, e), .05, L - .05), (q[:, 1] + np.where(al_, e, 0)) * sd[c[k]]
    else: u = r.uniform(0, L, n); v = np.where(r.random(n) < .75, r.uniform(HW + .17, D["back"] - .05, n), r.uniform(1.5, HW - .5, n))
    return np.clip(u, .05, L - .05), v * r.choice((-1, 1), n)
def rot(a): return np.stack([np.stack([np.cos(a), -np.sin(a)], -1), np.stack([np.sin(a), np.cos(a)], -1)], -2)
ST = P_ == "STORE"; pal = np.array([(.20, .185, .165), (.13, .125, .118), (.30, .285, .25), (.16, .115, .08), (.07, .068, .066), (.40, .385, .35)])
def stones(n, wh, s0, s1):
    u, v = spread(n, wh); q, z = top(u, v); s = np.exp(r.uniform(math.log(s0), math.log(s1), n)); sh = ICO[None] * r.uniform(.72, 1.25, (n, 12, 1)) * np.stack([r.uniform(.8, 1.4, n), r.uniform(.7, 1.1, n), r.uniform(.5, .85, n)], -1)[:, None] * s[:, None, None]; sh[..., :2] = np.einsum("nij,nkj->nki", rot(r.uniform(0, 6.3, n)), sh[..., :2]); P0 = sh + np.c_[q, z + s * .42][:, None]; c = pal[r.choice(6, n, p=[.28, .24, .14, .13, .13, .08])] * r.uniform(.7, 1.2, (n, 1)); loose(P0.reshape(-1, 3), (ICF[None] + 12 * np.arange(n)[:, None, None]).reshape(-1, 3), np.c_[np.repeat(c, 12, 0), np.full(n * 12, .88)])
for q_ in ((5200 if ST else 4400, "gutter", .0016, .0050), (520, "gutter", .004, .0095), (2600, "gutter", .0025, .0065), (230, "gutter", .0065, .0135), (1100, "all", .0014, .0038), (900, "foot", .0015, .0042), (60, "all", .004, .008)): stones(*q_)
def tube(p, rad, c, k=5):
    p = np.asarray(p, float); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; a = np.cross(t, (0, 0, 1.)); a /= np.maximum(np.linalg.norm(a, axis=1), 1e-6)[:, None]; b = np.cross(t, a); an = np.arange(k) * 2 * math.pi / k; P = (p[:, None] + (a[:, None] * np.cos(an)[None, :, None] + b[:, None] * np.sin(an)[None, :, None]) * np.asarray(rad)[:, None, None]).reshape(-1, 3); I = []
    for i in range(len(p) - 1):
        for j in range(k): j2 = (j + 1) % k; I += [(i * k + j, (i + 1) * k + j, (i + 1) * k + j2), (i * k + j, (i + 1) * k + j2, i * k + j2)]
    e = (len(p) - 1) * k; I += [(0, j, j + 1) for j in range(1, k - 1)] + [(e, e + j + 1, e + j) for j in range(1, k - 1)]; loose(P, np.array(I)[:, ::-1], np.asarray(c))
def twigs(n, wh, l0=.022, l1=.13):
    for u, v in zip(*spread(n, wh)): l = float(np.exp(r.uniform(math.log(l0), math.log(l1)))); a = r.uniform(0, 6.3); t = np.linspace(-.5, .5, 6); w_ = np.cumsum(r.normal(0, .05, 6)) * l; q, z = top(np.array([u]), np.array([v])); R_ = max(.0007, l * .012) * r.uniform(.8, 1.4); p = np.c_[q[0, 0] + math.cos(a) * t * l - math.sin(a) * w_, q[0, 1] + math.sin(a) * t * l + math.cos(a) * w_, z[0] + R_ + np.abs(r.normal(0, .0012, 6))]; tube(p, R_ * np.linspace(1.2, .6, 6), (*(np.array((.105, .078, .052)) * r.uniform(.6, 1.7)), .85), 4)
for q_ in ((220 if ST else 260, "gutter"), (70 if ST else 150, "foot"), (44 if ST else 120, "all")): twigs(*q_)
OUTL = np.array([(-1, 0), (-.62, .34), (-.2, .5), (.3, .42), (.72, .2), (1, 0), (.72, -.22), (.3, -.44), (-.2, -.46), (-.62, -.32)]); lp = np.array([(.17, .098, .040), (.115, .070, .034), (.235, .155, .062), (.075, .052, .030), (.10, .125, .030), (.20, .185, .06)])
def scraps(n, wh):
    u, v = spread(n, wh); q, z = top(u, v); s = np.exp(r.uniform(math.log(.0045), math.log(.013), n)); a = rot(r.uniform(0, 6.3, n)); o_ = OUTL[None] * r.uniform(.6, 1.15, (n, 10, 1)) * s[:, None, None]; cu = r.uniform(-.2, .75, n)[:, None]; e2 = np.einsum("nij,nkj->nki", a, o_); dz = cu * (np.abs(o_[..., 1]) * .75 + .16 * np.abs(o_[..., 0])) + o_[..., 0] * r.normal(0, .14, (n, 1)); dz = dz - dz.min(1, keepdims=True) + .0009; mid = np.array([0., 0])
    P0 = np.concatenate([np.c_[e2.reshape(-1, 2), dz.ravel()].reshape(n, 10, 3), np.stack([np.zeros(n), np.zeros(n), np.clip(-cu[:, 0], 0, 1) * s * .3 + .0012], -1)[:, None]], 1) + np.c_[q, z][:, None]; f = np.array([(10, i, (i + 1) % 10) for i in range(10)]); c = lp[r.choice(6, n, p=[.27, .26, .13, .2, .09, .05])] * r.uniform(.65, 1.3, (n, 1)); c = np.repeat(c[:, None], 11, 1) * r.uniform(.8, 1.15, (n, 11, 1)); loose(P0.reshape(-1, 3), (np.concatenate([f, f[:, ::-1]])[None] + 11 * np.arange(n)[:, None, None]).reshape(-1, 3), np.concatenate([c, np.full((n, 11, 1), .7)], -1).reshape(-1, 4))
for q_ in ((900 if ST else 1000, "gutter"), (240 if ST else 380, "foot"), (120 if ST else 260, "all")): scraps(*q_)
if ST:
    for k in range(72):                                                       # cigarette ends: white paper, tan filter, most trodden flat
        w = "gutter" if k < 44 else "foot"; u, v = spread(1, w); q, z = top(u, v); a, l = r.uniform(0, 6.3), r.uniform(.020, .034); d = np.array([math.cos(a), math.sin(a), 0]); p0 = np.array([*q[0], z[0] + .0036]); w = r.uniform(.65, 1.); f = .013 / l; tube([p0, p0 + d * .013], [.0036, .0037], (.36 * w, .20 * w, .085 * w, .75), 8); tube([p0 + d * .013, p0 + d * l * .7, p0 + d * l], [.0037, .0035, .0028], (.62 * w, .60 * w, .55 * w, .8), 8)
    for k in range(12):                                                        # crown caps and a few coins of foil
        u, v = spread(1, "gutter" if k < 5 else "all"); q, z = top(u, v); an = np.arange(21) * 2 * math.pi / 21; rr = .0155 + .0008 * (np.arange(21) % 2); c = [(.35, .02, .02), (.40, .38, .34), (.05, .09, .03), (.42, .30, .05)][k % 4]; P0 = np.concatenate([np.c_[np.cos(an) * rr, np.sin(an) * rr, np.zeros(21)], np.c_[np.cos(an) * .0128, np.sin(an) * .0128, np.full(21, .0058)], [[0, 0, .0062]]]) + [*q[0], z[0] + .0005]; I0 = np.concatenate([[(i, (i + 1) % 21, 21 + (i + 1) % 21), (i, 21 + (i + 1) % 21, 21 + i), (42, 21 + i, 21 + (i + 1) % 21)] for i in range(21)]); loose(P0, I0, (*c, .45))
_q = np.random.default_rng(91 + ST); DRIFT = []                                # u of the head, length, direction, side; never on a drain
for _ in range(400):
    c_, l_, d_, s_ = _q.uniform(1, L - 1), _q.uniform(.45, 1.9), _q.choice((-1, 1)), _q.choice((-1, 1))
    if len(DRIFT) < 13 and .1 < c_ + d_ * l_ < L - .1 and all(x[3] != s_ or abs(x[0] - c_) > 2.6 for x in DRIFT) and all(x["side"] != s_ or min(abs(x["u"] - c_), abs(x["u"] - c_ - d_ * l_ * .6)) > .75 for x in D["drains"]): DRIFT.append((c_, l_, d_, s_))
DRIFT = np.array(DRIFT)
keep = r.bit_generator.state; stones(4600 if ST else 4400, "joint", .0014, .0046); stones(380, "joint", .004, .0075); scraps(1500 if ST else 1900, "joint"); twigs(260 if ST else 380, "joint", .012, .06); stones(7800, "drift", .0011, .0036); stones(1500, "drift", .0032, .0072); scraps(1500, "drift"); twigs(210, "drift", .014, .085); r.bit_generator.state = keep      # its own turn of the dice: everything else stays where it lay
PL, IL, CL = np.concatenate(LO["P"]), np.concatenate(LO["I"]), np.concatenate(LO["C"])
def settle():
    """every loose bit goes down (or up) until its lowest point touches what is really under it; bits over a drain or a gap fall in = are left out"""
    global PL, IL, CL
    from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
    n = len(PL); nc, lb = connected_components(coo_matrix((np.ones(2 * len(IL)), (IL[:, [0, 1]].ravel(), IL[:, [1, 2]].ravel())), (n, n)), directed=False); o = 0; Ps, Is = [], []
    for name, P, I, N, UV, mat in OUT: Ps.append(P); Is.append(I + o); o += len(P)
    zc = np.full(nc, np.inf); np.minimum.at(zc, lb, PL[:, 2]); h = Height(np.concatenate(Ps), np.concatenate(Is))(PL, zc[lb] + .05); g = np.full(nc, np.inf); np.minimum.at(g, lb, np.where(np.isfinite(h), PL[:, 2] - h, np.inf)); ok = np.isfinite(g) & (g < .03); bad = ~ok; PL[:, 2] -= (np.where(ok, g, 0) + .0004 * ok)[lb]; IL = IL[~bad[lb[IL[:, 0]]]]; print("settle", nc, "bits, moved", int(ok.sum()), "by up to", round(float(np.abs(g[ok]).max()) * 1000, 1), "mm, left out", int(bad.sum()), ", on soil", int((~ok & ~bad).sum()))
settle()
def put_loose():
    c = PL[IL].mean(1); sd = np.where(np.arange(len(IL)) >= 0, 0, 0); us_ = np.array(plan.where(LINE[KEY], *PL[IL[0, 0], :2])); s_ = np.zeros(len(IL)); d0 = xy(np.array([0., 1.]), np.zeros(2)); s_ = (c[:, :2] - d0[0]) @ (d0[1] - d0[0])
    for k in range(4): m = (np.clip(s_, 0, L - .01) // 11).astype(int) == k; t, inv = np.unique(IL[m], return_inverse=True); nm = f"{A}_loose_{k}"; put(nm, PL[t], inv.reshape(-1, 3), np.zeros((len(t), 2)), "vc", 60); COL[nm] = CL[t][inv.ravel()]
def litter():
    """a few scanned pieces (scans.py) by hand: where from the kerb face they lie, how they are turned; each goes down until it touches, then 1.5 mm more"""
    import scans; Z = np.load(scans.O + "shapes.npz"); h = Height(np.concatenate([o[1] for o in OUT]), np.concatenate([o[2] + k for o, k in zip(OUT, np.cumsum([0] + [len(o[1]) for o in OUT]))])); global LIT; LIT = {}
    for i, (k, u, v, rz, lie, sc) in enumerate([("news", 26.55, HW - .175, 1.9, 0, 1.), ("cup0", 14.2, -(HW - .085), .5, 1, 1.), ("cup1", 9.4, HW - .12, 2.3, 0, 1.), ("cup0", 35.8, D["back"] - .16, 2.2, 1, .97), ("bag0", 38.9, HW - .12, .7, 0, 1.), ("bag1", 20.3, -(HW - .11), 2., 0, 1.), ("cup2", 31.2, HW - .10, 1.1, 0, 1.), ("tray", 33.1, -(HW - .15), .3, 0, 1.)] if P_ == "STORE" else [("cup1", 29.7, -(HW - .13), 4.1, 0, 1.), ("bag0", 12.4, HW - .13, 2.6, 0, 1.)]):
        P, N, U = (Z[f"{k}_{c}"].astype(float) for c in "PNU"); c, s_ = math.cos(rz), math.sin(rz); R = np.array([[c, -s_, 0], [s_, c, 0], [0, 0, 1.]]) @ (np.array([[1., 0, 0], [0, .035, -1], [0, 1, .035]]) if lie else np.eye(3)); P = (P.reshape(-1, 3) * sc) @ R.T; N = N.reshape(-1, 3) @ R.T; q = xy(np.array([u]), np.array([v]))[0]; P[:, :2] += q - (P[:, :2].min(0) + P[:, :2].max(0)) / 2; P[:, 2] += 1.; g = P[:, 2] - h(P); P[:, 2] -= g[np.isfinite(g)].min() + .0015
        OUT.append((f"{A}_lit_{i}", P, np.arange(len(P)).reshape(-1, 3), N, U.reshape(-1, 2), f"{A}_lit_{k}")); LIT[f"{A}_lit_{k}"] = scans.mat(k); print("litter", k, np.r_[q, P[:, 2].min()].round(2))
def fall():
    """scanned leaves, twigs and crumbs (leaves.py): each follows the ground under it point by point and curls up from there, so it always lies on something"""
    import scans; Z = np.load(HH + "/leaves.npz"); w = np.random.default_rng(31 + (P_ == "HOME")); h = Height(np.concatenate([o[1] for o in OUT]), np.concatenate([o[2] + k for o, k in zip(OUT, np.cumsum([0] + [len(o[1]) for o in OUT]))])); k_ = Z["kind"]; got = {}; n_ = [0, 0, 0, 0]
    for wh, cnt in (("gutter", (75, 50, 460) if ST else (95, 75, 460)), ("foot", (15, 11, 130) if ST else (26, 20, 170)), ("all", (5, 5, 60) if ST else (10, 14, 90)), ("drift", (46, 40, 620) if ST else (70, 55, 620))):
        for kind, n in enumerate(cnt):
            for u, v in zip(*spread(n, wh)):
                i = w.choice(np.nonzero(k_ == kind)[0]); a, b = Z["ps"][i:i + 2]; c, d = Z["ts"][i:i + 2]; Q = Z["P"][a:b].copy() * w.uniform(.72, 1.02); l = max(np.ptp(Q[:, 0]), .004); an = w.uniform(0, 6.3); zc = Q[:, 2] + (np.clip(w.normal(.05, .07), 0, .2) * l * (Q[:, 1] / (.5 * l)) ** 2 + np.clip(w.normal(.03, .06), 0, .16) * l * (Q[:, 0] / (.5 * l)) ** 2 + (.012 * l * (1 + np.sin(Q[:, 0] / l * 9 + an) * np.sin(Q[:, 1] / l * 11 + 2 * an)) if kind == 0 else 0))
                q = xy(np.array([u]), np.array([v]))[0] + Q[:, :2] @ np.array([[math.cos(an), math.sin(an)], [-math.sin(an), math.cos(an)]]); hz = h(np.c_[q, np.zeros(len(q))])
                if not np.isfinite(hz).all() or np.ptp(hz) > max(.004, .10 * l) + .02 * l: n_[3] += 1; continue      # half over the kerb, a gap or a cup
                sec = min(int(u // 22), 1); g = got.setdefault((int(Z["pic"][i]), sec), [[], [], [], [], 0]); t = Z["I"][c:d]; g[0].append(np.c_[q, hz + .0006 + zc]); g[1].append(t + g[4]); g[2].append(Z["U"][a:b]); g[3].append(np.full(len(q), w.uniform(.62, 1.0) if wh == "gutter" else w.uniform(.75, 1.05))); g[4] += len(q); n_[kind] += 1
    for (p, sec), (P, I, U, C, _) in got.items():
        P, I, U, C = np.concatenate(P), np.concatenate(I), np.concatenate(U), np.concatenate(C); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])[:, 2] < 0; I[f] = I[f][:, ::-1]; nm = f"{A}_leaf_{p}{sec}"; put(nm, P, I, U, f"{A}_lit_leaf{p}", 60); COL[nm] = np.c_[np.repeat(np.clip(C[I.ravel()], 0, 1)[:, None], 3, 1), np.ones(len(I) * 3)]; LIT[f"{A}_lit_leaf{p}"] = scans.mat(f"leaf{p}")
    print("fallen: leaves, twigs, crumbs, left out", n_, "triangles", sum(len(np.concatenate(g[1])) for g in got.values()))
litter(); fall(); put_loose(); print("loose", len(IL), "triangles")
# ---------- write
sys.path.insert(0, HH); import mats; F_ = mats.files(P_); f = open(f"{ROOT}/unreal/export/{A}_WORLD.bin", "wb"); J = dict(area=f"{A}_WORLD", meshes=[], leaf={}, cls={}, glass={}, tile={})
for k in ("road", "walk", "kerb"):
    import xmat; B = xmat.HL(); o_ = mats.ALL[f"{A}_{k}"](B); J["tile"][f"{A}_{k}"] = dict(parent=f"/Game/{A}_WORLD/Materials/{mats.master(A + chr(95) + k)}", tex={nm: F_[nm] for (kd, nm, *_ ) in B.T})
J["tile"].update(LIT)
for name, P, I, N, UV, mat in OUT:
    lo_, hi = P.min(0), P.max(0); ct = (lo_ + hi) / 2; J["meshes"].append(dict(name=name, nv=len(P), nt=len(I), off=f.tell(), slots=[["tile", mat] if mat != "vc" else ["vc", "vc"]], cscale=1, size=(hi - lo_).tolist(), at=[float(ct[0] * 100), float(-ct[1] * 100), float(ct[2] * 100)]))
    for a in ((P - ct) * 100 * np.array([1, -1, 1]), I, N * np.array([1, -1, 1]), UV * [1, -1] + [0, 1], COL.get(name, np.ones((len(I) * 3, 4))), np.zeros(len(I), int)): f.write(np.ascontiguousarray(a, dtype=np.int32 if a is I or a.ndim == 1 else np.float32).tobytes())
f.close(); json.dump(J, open(f"{ROOT}/unreal/export/{A}_WORLD.json", "w")); np.savez(f"{HH}/geo_{P_}.npz", **{f"{n}|{m}|{k}": v for n, P, I, N, UV, m in OUT for k, v in (("P", P), ("I", I), ("N", N), ("U", UV), ("C", COL.get(n, np.zeros(0))))}); print(P_, len(OUT), "meshes", sum(len(o[2]) for o in OUT), "triangles")
