"""Old paint that lets go, as real flakes. peel() covers a flat strip of wood: bare grey wood below (Poly Haven rough_wood), on it cells of paint .3 to .8 mm thick, torn along the grain.
Where a neighbour is gone the edge lifts and curls, its underside and its broken edge show the older pale coat. Tile materials: no bake, sharp from 20 cm.
Needs an object of its own with ue_prec=8, else Nanite rounds to .6 mm and the flakes are gone."""
from kit import *; from mathutils import kdtree
PEEL = {"barewood"}          # material names that go into the object with the fine grid
def coat(k, top, old):
    """k = painted top, k + 'u' = underside and broken edge. Texture mean is .5, the vertex colour stays about .5: dark paint in 8 bit vertex colours would get steps"""
    MD[k] = own("oldcoat", .75, tint=tuple(np.array(top) * 4)); MD[k + "u"] = own("oldcoat", .75, tint=tuple(np.array(old) * 4)); PEEL.update((k, k + "u"))
def ss(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def blur(a, s):
    r = int(3 * s + 1); k = np.exp(-.5 * (np.arange(-r, r + 1) / s) ** 2); k /= k.sum()
    for ax in (0, 1): a = np.moveaxis(a, ax, 0); p = np.concatenate([a[:1].repeat(r, 0), a, a[-1:].repeat(r, 0)]); a = np.moveaxis(sum(p[i:i + len(a)] * k[i] for i in range(2 * r + 1)), 0, ax)
    return a
def peel(m, O, eu, ev, L, H, wear, seed, mt="coatg", cell=.0098, an=2.6, thick=.00055, lift=1., wood=(1, 1, 1), off=(0, 0), wg=.006):
    """O = corner, eu = along the grain, ev = across, eu x ev points out of the wood. wear(u, v) -> share of bare wood 0..1. cell = size across the grain, an = how much longer along it"""
    rg = np.random.default_rng(seed); O, eu, ev = (np.asarray(q, float) for q in (O, eu, ev)); nn = np.cross(eu, ev); P3 = lambda u, v, h: O + np.multiply.outer(u, eu) + np.multiply.outer(v, ev) + np.multiply.outer(h, nn); N3 = lambda u, v: np.c_[u + off[0], v + off[1], 0 * u + seed * .37]
    # seeds: a shaken grid, a third thrown out so that sizes differ
    a, b = cell * an, cell; nu, nv = max(2, int(round(L / a))) + 2, max(1, int(round(H / b))) + 2; I, J = np.meshgrid(np.arange(nu), np.arange(nv)); S = np.c_[(I.ravel() - .5 + rg.uniform(-.48, .48, I.size)) * L / (nu - 2), (J.ravel() - .5 + rg.uniform(-.48, .48, I.size)) * H / (nv - 2)]; S = S[rg.random(len(S)) > 1.05 * np.clip(vn(N3(S[:, 0], S[:, 1]), 24., 7) - .22, 0, .75)]; n = len(S); Q = S * (1 / an, 1)
    kd = kdtree.KDTree(n); [kd.insert((*q, 0), i) for i, q in enumerate(Q)]; kd.balance(); C, NB = [], []
    for i in range(n):                                                       # Voronoi cell: a box cut by the bisectors to the nearest neighbours; k = who lies behind each side
        p = Q[i]; R_ = b * 4; poly = [p + (-R_, -R_), p + (R_, -R_), p + (R_, R_), p + (-R_, R_)]; who = [-2] * 4; cut = [(np.array([1. * sx, 0]), (L / an if sx > 0 else 0.), -1) for sx in (-1, 1)] + [(np.array([0, 1. * sy]), (H if sy > 0 else 0.), -1) for sy in (-1, 1)]
        for co, j, d in kd.find_n((*p, 0), 18)[1:]: e = Q[j] - p; cut.append((e, e @ (Q[j] + p) / 2, j))
        for e, c_, j in cut:
            D = [e @ q - c_ for q in poly]
            if max(D) <= 1e-12: continue
            np_, nw = [], []
            for k in range(len(poly)):
                k2 = (k + 1) % len(poly); d0, d1 = D[k], D[k2]
                if d0 <= 0: np_.append(poly[k]); nw.append(who[k])
                if (d0 <= 0) != (d1 <= 0):
                    x = poly[k] + (poly[k2] - poly[k]) * d0 / (d0 - d1); np_.append(x); nw.append(j if d0 <= 0 else who[k])
            poly, who = np_, nw
            if len(poly) < 3: break
        C.append(np.array(poly) * (an, 1) if len(poly) > 2 else None); NB.append(who)
    cu = np.array([c.mean(0) if c is not None else (0, 0) for c in C]); f = .50 * fb(N3(cu[:, 0], cu[:, 1]) * (9, 34, 1), 1., seed % 97, 3) + .26 * vn(N3(cu[:, 0], cu[:, 1]) * (34, 150, 1), 1., 5) + .24 * rg.random(n); rk = np.empty(n); rk[np.argsort(f)] = (np.arange(n) + .5) / n; W = np.clip(wear(cu[:, 0], cu[:, 1]), 0, 1); on = (rk > W) & np.array([c is not None for c in C])
    # an edge is torn, not cut: the same field shifts the shared border of two neighbours
    def warp(p):
        q = N3(p[:, 0], p[:, 1]); d = np.c_[(vn(q * (150, 260, 1), 1., 11) - .5) * .0052 + (vn(q * (520, 700, 1), 1., 12) - .5) * .0016, (vn(q * (110, 300, 1), 1., 13) - .5) * .0034 + (vn(q * (420, 900, 1), 1., 14) - .5) * .0012]; e = p + d; tol = 1e-7
        for k, M_ in ((0, L), (1, H)): e[:, k] = np.where(p[:, k] < tol, 0, np.where(p[:, k] > M_ - tol, M_, np.clip(e[:, k], .0002, M_ - .0002)))
        return e
    TV, TF3, TF4, TC, UV_, UF3, UF4, UC = [], [], [], [], [], [], [], []; nt = nu_ = 0; loose_ = np.zeros(n, bool)
    T = lambda p: thick * (.70 + .85 * vn(N3(p[:, 0], p[:, 1]) * (9, 14, 1), 1., 21)); g = lambda r: np.clip((r - .22) / .78, 0, 1) ** 2.1
    for i in np.nonzero(on)[0]:
        c, w = C[i], NB[i]; k = len(c); B, gone = [], []
        for q in range(k):
            a_, b_ = c[q], c[(q + 1) % k]; l = np.linalg.norm(b_ - a_)
            if l < 1e-6: continue
            s = max(1, int(round(l / .0042))); fl_ = a_[0] + a_[1] * 7.1 > b_[0] + b_[1] * 7.1; t = np.arange(s) / s; B.append(a_ + (b_ - a_) * t[:, None]); g_ = 1. if w[q] >= 0 and not on[w[q]] else (.5 if w[q] == -1 else 0.); gone += [g_] * s
        B = warp(np.concatenate(B)); gone = np.array(gone); K = len(B)
        if K < 3: continue
        ctr = B.mean(0); ar = .5 * abs(np.sum(B[:, 0] * np.roll(B[:, 1], -1) - np.roll(B[:, 0], -1) * B[:, 1])); per = np.linalg.norm(B - np.roll(B, 1, 0), axis=1).sum()
        if ar / per < .00085 or ar < 6e-6: on[i] = False; continue          # slivers look like hairs
        size = math.sqrt(abs(np.sum(B[:, 0] * np.roll(B[:, 1], -1) - np.roll(B[:, 0], -1) * B[:, 1])) / 2); th = T(B); tc = T(ctr[None])[0]; torn = (gone > .9).any(); lo = torn or rg.random() < .22; loose_[i] = torn
        tone = .5 * (1 + rg.normal(0, .05)); shade = tone * (1 + .30 * (fb(N3(B[:, 0], B[:, 1]) * (14, 22, 1), 1., 31) - .5))
        if not lo:
            TV.append(np.r_[P3(B[:, 0], B[:, 1], th), P3(ctr[:1], ctr[1:], np.array([tc]))]); TC.append(np.r_[shade, tone][:, None].repeat(3, 1)); TF3.append(np.c_[np.arange(K), (np.arange(K) + 1) % K, np.full(K, K)] + nt); nt += K + 1; continue
        A = (.00025 + .0022 * gone * rg.uniform(.2, 1.) + (.0038 * gone * rg.uniform(.3, 1.) if rg.random() < .30 else 0)) * (.35 + 1.3 * vn(N3(B[:, 0], B[:, 1]) * (120, 200, 1), 1., 17)) * min(1.3, size / .013) * lift
        for _ in range(3): A = .5 * A + .25 * (np.roll(A, 1) + np.roll(A, -1))
        RR = (1., .80, .48); r_ = B - ctr; rl = np.linalg.norm(r_, axis=1, keepdims=True) + 1e-9; V, Vb, Cc = [], [], []
        for r in RR: h = A * g(r); p = ctr + r_ * r - r_ / rl * np.minimum(h * .45, rl[:, 0] * .3)[:, None] * (r > .5); tt = tc + (th - tc) * r; V.append(P3(p[:, 0], p[:, 1], tt + h)); Vb.append(P3(p[:, 0], p[:, 1], np.maximum(h, 0) + .00002)); Cc.append(shade * (1 + .22 * g(r) * np.clip(A / .002, 0, 1)))
        V.append(P3(ctr[:1], ctr[1:], np.array([tc]))); Cc.append(np.array([tone])); TV.append(np.concatenate(V)); TC.append(np.concatenate(Cc)[:, None].repeat(3, 1)); q = np.arange(K); q2 = (q + 1) % K; TF4.append(np.concatenate([np.c_[q + j * K, q2 + j * K, q2 + (j + 1) * K, q + (j + 1) * K] for j in range(2)]) + nt); TF3.append(np.c_[q + 2 * K, q2 + 2 * K, np.full(K, 3 * K)] + nt); nt += 3 * K + 1
        # broken edge and underside
        e_ = np.r_[V[0], Vb[0]]; UV_.append(np.r_[e_, *Vb[:2]]); j = np.arange(K); UF4.append(np.c_[j, j + K, q2 + K, q2] + nu_); UF4.append(np.concatenate([np.c_[j + (2 + s) * K, j + (3 + s) * K, q2 + (3 + s) * K, q2 + (2 + s) * K] for s in range(1)]) + nu_); UC.append(np.r_[np.full(K, .42 * tone / .5), np.full(K, .34), np.full(K, .30), np.full(K, .16)][:, None].repeat(3, 1)); nu_ += 4 * K
    def put(V, F, k, C_): V = np.concatenate(V); d = V - O; uv = np.c_[d @ ev + off[1] + seed * .173, d @ eu + off[0] + seed * .091]; C_ = np.concatenate(C_); [m.add(V, np.concatenate(x), k, uv=uv, col=C_, sm=True) for x in F if x]
    if TV: put(TV, (TF3, TF4), mt, TC)
    if UV_: put(UV_, (UF4,), mt + "u", UC)
    # the wood: dark under and beside the paint (sky light does not get there), washed out where it lies open
    gx, gy = max(2, int(math.ceil(L / wg)) + 1), max(2, int(math.ceil(H / wg)) + 1); u, v = np.meshgrid(np.linspace(0, L, gx), np.linspace(0, H, gy)); fu, fv = u.ravel(), v.ravel(); cov = np.array([on[kd.find((x / an, y, 0))[1]] for x, y in zip(fu, fv)], float).reshape(gy, gx); occ = blur(cov, max(.0022 / wg, .45)).ravel(); q = N3(fu, fv); st = .80 + .45 * (fb(q * (7, 16, 1), 1., 41) - .35); cw = np.array(wood) * (st * (1 - .62 * occ))[:, None]; F = gridf(gx, gy); hid = (blur(cov, .8).ravel() > .985)[F].all(1); F = F[~hid] if (~hid).any() else F[:1]
    m.add(P3(fu, fv, 0 * fu - .0001), F, "barewood", uv=np.c_[fv + off[1] + seed * .131, fu + off[0] + seed * .217], col=np.clip(cw, 0, 1), sm=True)
    return dict(cells=n, kept=int(on.sum()), torn=int(loose_.sum()))
MD["barewood"] = ph("rough_wood", .55, tint=(.86, .84, .82), var=.05)
