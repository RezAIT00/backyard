"""The four geometry checks on what load.py brings. Every finding: dict(kind, at (film metres), size, text, score, a, b)"""
import numpy as np, time
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
rng = np.random.default_rng(3)
class Scene:
    def __init__(s, W, t, say=print):
        s.W, s.t, s.say = W, t, say; s.pi, s.pc, s.np = W["pi"], W["pc"], W["np"]; s.mesh = t.tmesh[s.pi]; s.glass = np.array([all(k == "glass" for k, _ in x) for x in W["slots"]]); s.gl = s.glass[t.tmesh]; s.pl = W["plant"][t.tmesh]
        # triangles of every mesh sorted by loose part: part p of mesh m = s.to[s.ps[P0[m]+p] : s.ps[P0[m]+p+1]]
        nm = len(t.off) - 1; s.P0 = np.r_[0, np.cumsum(W["nc"])]; key = s.P0[np.repeat(np.arange(nm), np.diff(t.off))] + t.tc; s.to = np.argsort(key, kind="stable"); n = np.bincount(key, minlength=s.P0[-1]); s.ps = np.r_[0, np.cumsum(n)]; s.nt = n
        T = t.T.reshape(-1, 3, 3)[s.to]; a, b = T.min(1), T.max(1); q = s.ps[:-1]; s.plo, s.phi = np.minimum.reduceat(a, q), np.maximum.reduceat(b, q)
        g = s.P0[s.mesh] + s.pc; s.g = g; c, h = (s.plo[g] + s.phi[g]) / 2., (s.phi[g] - s.plo[g]) / 2.; M = t.M[s.pi]; w = np.einsum("nij,nj->ni", M[:, :, :3], c) + M[:, :, 3]; e = np.einsum("nij,nj->ni", abs(M[:, :, :3]), h); s.lo, s.hi = w - e, w + e
        s.name = lambda p: f"{W['area'][s.mesh[p]]}:{W['names'][s.mesh[p]]}"
    def tris(s, p): g = s.g[p]; return s.to[s.ps[g]:s.ps[g + 1]]
    def corners(s, p): q = s.tris(p); return s.t.corners(q, np.full(len(q), s.pi[p]))
    def slot(s, tri, mesh): L = s.W["slots"][mesh]; return "|".join(L[min(int(s.W["sl"][tri]), len(L) - 1)]) if L else "?"
def edgepts(X, step, cap=20000):
    """points along the edges of triangles X (n,3,3) and inside big ones"""
    a, b = X[:, [0, 1, 2]].reshape(-1, 3), X[:, [1, 2, 0]].reshape(-1, 3); n = np.clip(np.ceil(np.linalg.norm(b - a, axis=1) / step), 1, 400).astype(int)
    if n.sum() > cap: n = np.maximum(1, (n * (cap / n.sum())).astype(int))
    i = np.repeat(np.arange(len(n)), n); f = (np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)) / n[i]; P = a[i] + (b - a)[i] * f[:, None]; A = np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2; m = np.minimum((A / step ** 2).astype(int), 400)
    if m.sum() > cap: m = (m * (cap / m.sum())).astype(int)
    j = np.repeat(np.arange(len(X)), m); r = rng.random((len(j), 2)); k = r.sum(1) > 1; r[k] = 1 - r[k]; return np.concatenate([P, X[j, 0] + (X[j, 1] - X[j, 0]) * r[:, :1] + (X[j, 2] - X[j, 0]) * r[:, 1:]])
def edgemany(s, q, step, cap, tris=1500, box=None, keep=600):
    """edgepts for many parts q in one go -> (points, number in q of each). step: per part. box = (lo, hi) per entry: only triangles that reach into it, at most keep of them"""
    PO, OO = [], []; g = s.g[q]; c = s.nt[g] if box is not None else np.minimum(s.nt[g], tris); e = np.cumsum(c); a = 0; step = np.broadcast_to(np.asarray(step, float), (len(q),))
    while a < len(q):
        b = max(a + 1, int(np.searchsorted(e, (e[a - 1] if a else 0) + 1500000, side="right"))); k = c[a:b]; o = np.repeat(np.arange(a, b), k); X = s.t.corners(s.to[np.repeat(s.ps[g[a:b]], k) + np.arange(len(o)) - np.repeat(np.cumsum(k) - k, k)], s.pi[q[o]]); a = b
        if box is not None:
            m = ((X.max(1) > box[0][o] - .01) & (X.min(1) < box[1][o] + .01)).all(1); X, o = X[m], o[m]
            if not len(o): continue
            st = np.r_[True, o[1:] != o[:-1]]; m = np.arange(len(o)) - np.maximum.accumulate(np.where(st, np.arange(len(o)), 0)) < keep; X, o = X[m], o[m]
        A, B, w = X[:, [0, 1, 2]].reshape(-1, 3), X[:, [1, 2, 0]].reshape(-1, 3), np.repeat(o, 3); n = np.clip(np.ceil(np.linalg.norm(B - A, axis=1) / step[w]), 1, 400); N = np.bincount(w, n, len(q)); n = np.maximum(1, n * np.minimum(1, cap / np.maximum(N, 1))[w]).astype(int)
        i = np.repeat(np.arange(len(n)), n); PO.append(A[i] + (B - A)[i] * ((np.arange(len(i)) - np.repeat(np.cumsum(n) - n, n)) / n[i])[:, None]); OO.append(w[i])
        m = np.minimum(np.linalg.norm(np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]), axis=1) / 2 / step[o] ** 2, 400); M = np.bincount(o, m, len(q)); m = (m * np.minimum(1, cap / np.maximum(M, 1))[o]).astype(int); j = np.repeat(np.arange(len(X)), m); r = rng.random((len(j), 2)); h = r.sum(1) > 1; r[h] = 1 - r[h]
        PO.append(X[j, 0] + (X[j, 1] - X[j, 0]) * r[:, :1] + (X[j, 2] - X[j, 0]) * r[:, 1:]); OO.append(o[j])
    if not PO: return np.zeros((0, 3)), np.zeros(0, int)
    P, O = np.concatenate(PO), np.concatenate(OO)
    if box is not None: m = ((P > box[0][O] - .01) & (P < box[1][O] + .01)).all(1); P, O = P[m], O[m]
    return P, O
def link(n, A, B): return connected_components(coo_matrix((np.ones(len(A), np.int8), (A, B)), shape=(n, n)), directed=False)[1]
def floating(s, tol=.003, ptol=.012):
    """parts that touch (corner of one within tol of a face of the other) hang together; a group without a link to the ground or to something that goes on outside the box floats"""
    W, t = s.W, s.t; t0 = time.time(); n = s.np; allp = np.arange(n); R = np.where(s.pl[s.pi], ptol, tol); A, B = [], []; size = (s.hi - s.lo).max(1); K = 24; full = 0
    pl = s.pl[s.pi]; V0, V1 = W["VS"][s.g], W["VS"][s.g + 1]
    def go(q, e):
        nonlocal full
        for a in range(0, len(q), 200000): p = q[a:a + 200000]; o = t.touch(p, s.pi[p], V0[p], e[p], W["V"], R[p], K); i, j = np.nonzero(o >= 0); A.append(p[i]); B.append(o[i, j].astype(np.int64)); full += (o[:, -1] >= 0).sum()
    go(allp, np.where(pl, np.minimum(V1, V0 + 40), V1)); got = np.zeros(n, bool); [got.__setitem__(x, True) for x in A + B]; f = np.nonzero(pl & ~got)[0]; go(f, V1); s.say(f"  plants and heaps: {pl.sum()}, by their lowest 40 points {pl.sum() - len(f)}, looked at closely {len(f)}, {time.time() - t0:.0f} s", flush=True)      # a clump of grass stands on its lowest points; 400 points each for 100 000 clumps took 5 minutes
    A, B = np.concatenate(A), np.concatenate(B); s.say(f"  touch: {n} parts, {len(A)} links ({full} parts with more than {K}), {time.time() - t0:.0f} s", flush=True); lab = link(n, A, B)
    edge = ((s.lo < W["lo"] + .02) | (s.hi > W["hi"] - .02)).any(1); root = np.zeros(n, bool); root[edge] = True
    def loose(lab): ok = np.zeros(lab.max() + 1, bool); ok[lab[root]] = True; ok[np.bincount(lab).argmax()] = True; return ~ok[lab]
    for rnd in range(2):                                                    # everything still loose: points along its edges and faces, then the edges of its neighbours against it
        f = np.nonzero(loose(lab))[0]; s.say(f"  loose {len(f)}, {time.time() - t0:.0f} s", flush=True)
        if not len(f): break
        f = f[np.argsort(-size[f])][:40000]
        def hang(x, o_):
            nonlocal A, B
            for c in range(0, len(x), 3000000): o, d = t.near(x[c:c + 3000000], R[o_[c:c + 3000000]], o_[c:c + 3000000], K=6); i, j = np.nonzero(o >= 0); A, B = np.r_[A, o_[c:c + 3000000][i]], np.r_[B, o[i, j]]
        x, o_ = edgemany(s, f, np.where(size[f] < .6, .004, .01), 600 if rnd == 0 else 3000); hang(x, f[o_])
        lab = link(n, A, B); f = np.nonzero(loose(lab))[0]; u, inv = np.unique(lab[f], return_inverse=True)
        if rnd == 0 and len(u) < 6000:
            from scipy.spatial import cKDTree
            glo, ghi = np.full((len(u), 3), 1e9), np.full((len(u), 3), -1e9); np.minimum.at(glo, inv, s.lo[f]); np.maximum.at(ghi, inv, s.hi[f]); big = np.nonzero((size < 8))[0]; kd = cKDTree((s.lo[big] + s.hi[big]) / 2); H, Q = [], []
            hs = np.argsort(-(ghi - glo).max(1))[:3000]; nn = kd.query((glo[hs] + ghi[hs]) / 2, k=24)
            for h, dd, ii in zip(hs, *nn):
                q = big[ii[dd < np.linalg.norm(ghi[h] - glo[h]) / 2 + .15]]; q = q[((s.hi[q] > glo[h] - .01) & (s.lo[q] < ghi[h] + .01)).all(1) & (lab[q] != u[h])][:8]; H += [h] * len(q); Q += list(q)
            if H: H, Q = np.array(H), np.array(Q); x, o_ = edgemany(s, Q, .004, 800, box=(glo[H], ghi[H])); hang(x, Q[o_]); lab = link(n, A, B)
    s.lab = lab; f = np.nonzero(loose(lab))[0]; out = []; s.eyes = getattr(s, 'eyes', None); s.say(f"  loose parts {len(f)} in {len(np.unique(lab[f]))} groups, {time.time() - t0:.0f} s", flush=True)
    if not len(f): return out
    f = f[np.argsort(lab[f], kind="stable")]; G = np.split(f, np.nonzero(np.diff(lab[f]))[0] + 1); G.sort(key=lambda q: -(s.hi[q].max(0) - s.lo[q].min(0)).max()); q6 = [q[np.argsort(-size[q])][:6] for q in G]; X, O = edgemany(s, np.concatenate(q6), .01, 200, 800); O = np.repeat(np.arange(len(G)), [len(q) for q in q6])[O]
    i = rng.permutation(len(X)); i = i[np.argsort(O[i], kind="stable")]; X, O = X[i], O[i]; st = np.r_[True, O[1:] != O[:-1]]; i = np.arange(len(O)) - np.maximum.accumulate(np.where(st, np.arange(len(O)), 0)) < 400; X, O = X[i], O[i]; rep = np.array([q[np.argmax(size[q])] for q in G]); gap = np.full(len(G), np.inf); nb = np.full(len(G), -1)
    for r in (.012, .05, .2, 1.):
        m = ~np.isfinite(gap[O])
        if not m.any(): break
        o, d = t.near(X[m], r, rep[O[m]], K=1, grp=lab); i = np.lexsort((d[:, 0], O[m])); g1, k = np.unique(O[m][i], return_index=True); gap[g1] = d[i[k], 0]; nb[g1] = np.where(np.isfinite(d[i[k], 0]), o[i[k], 0], -1)
    sv, sd = np.ones(len(G)), np.ones(len(G))
    if s.eyes is not None: v, dd = visible(s, X, s.eyes, 6, far=9.); sv = np.zeros(len(G)); sd = np.full(len(G), np.inf); np.maximum.at(sv, O, v); np.minimum.at(sd, O, dd)
    for gi, q in enumerate(G):
        a, b = s.lo[q].min(0), s.hi[q].max(0); p = rep[gi]; big_ = float((b - a).max()); g_ = float(min(gap[gi], 9.)); out.append(dict(kind="FLOAT", at=(a + b) / 2, size=b - a, gap=float(min(gap[gi], 9.)), a=s.name(p), b=s.name(nb[gi]) if nb[gi] >= 0 else "nothing within 1 m", parts=len(q), plant=bool(s.pl[s.pi[p]]), seen=float(sv[gi]), near=float(sd[gi]), score=0. if sv[gi] == 0 else 1000 * min(g_, .1) / max(sd[gi], .5) * float(np.clip(big_ / .1, .15, 1)), pid=int(p), mat=s.slot(s.tris(p)[0], s.mesh[p])))
    s.say(f"  seen by a visitor: {sum(r['score'] > 0 for r in out)}, {time.time() - t0:.0f} s", flush=True); return out
def walkable(s, starts, step=.25):
    """starts: rooms (x0, y0, x1, y1, floor z); places where a visitor can stand: flood from start over floors, 0.35 m up or down at most, 1.7 m headroom, no wall in between -> (n,3) floor points"""
    t, W = s.t, s.W; skip = s.pl.astype(np.uint8); lo, hi = W["lo"], W["hi"]; nx, ny = ((hi - lo)[:2] / step).astype(int); D = np.array([0, 0, -1.])
    def floor(P, up=.45, dn=.5): O = P + [0, 0, up]; h, tr, i = t.ray(O, np.tile(D, (len(P), 1)), up + dn, skip=skip); return np.where(np.isfinite(h), O[:, 2] - h, np.nan)
    seen = {}; front = []
    for x0, y0, x1, y1, z0 in starts:
        g = np.array([(i, j) for i in range(int((x0 - lo[0]) / step) + 1, int((x1 - lo[0]) / step) + 1) for j in range(int((y0 - lo[1]) / step) + 1, int((y1 - lo[1]) / step) + 1)]).reshape(-1, 2); q = np.c_[lo[:2] + g * step, np.full(len(g), z0)]; z = floor(q, 1.75, .3); ok = abs(z - z0) < .12; q[:, 2] = np.where(ok, z, z0)
        for h in (.4, 1.2):
            for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0)): r, *_ = t.ray(q + [0, 0, h], np.tile(np.array(d, float), (len(q), 1)), .16, skip=skip); ok &= ~np.isfinite(r)
        for c, v in zip(g[ok], z[ok]):
            if tuple(c) not in seen: seen[tuple(c)] = v; front.append((*c, v))
    while front:
        Q, S0 = [], []
        for x, y, z in front:
            for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if (x + a, y + b) not in seen and 1 < x + a < nx - 1 and 1 < y + b < ny - 1: Q.append((x + a, y + b)); S0.append((x, y, z))
        if not Q: break
        Q, S0 = np.array(Q), np.array(S0); A = np.c_[lo[:2] + S0[:, :2] * step, S0[:, 2]]; B = np.c_[lo[:2] + Q * step, S0[:, 2]]; zz = floor(B); ok = np.isfinite(zz) & (abs(zz - A[:, 2]) < .35); B[:, 2] = np.where(ok, zz, 0)
        for h in (.5, .9, 1.4):
            o = A + [0, 0, h]; d = B - A; d[:, 2] = 0; r, *_ = t.ray(o, d / step, step + .12, skip=skip); ok &= ~np.isfinite(r)
        r, *_ = t.ray(B + [0, 0, .1], np.tile(-D, (len(B), 1)), 1.6, skip=skip); ok &= ~np.isfinite(r); front = []
        for q, z, k in zip(map(tuple, Q), B[:, 2], ok):
            if k and q not in seen: seen[q] = z; front.append((*q, z))
    # a grown up is 60 cm wide: gaps of one or two cells between houses are no way
    import cv2; G = np.zeros((nx + 2, ny + 2), np.uint8); G[tuple(np.array(list(seen)).T)] = 1; G = cv2.morphologyEx(G, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n_, L = cv2.connectedComponents(G, connectivity=4); good = {L[int((x - lo[0]) / step), int((y - lo[1]) / step)] for x0, y0, x1, y1, _ in starts for x in np.arange(x0, x1, .25) for y in np.arange(y0, y1, .25)} - {0}; seen = {k: v for k, v in seen.items() if L[k] in good}
    c = np.array([(*k, v) for k, v in seen.items()], float); return np.c_[lo[:2] + c[:, :2] * step, c[:, 2]]
def visible(s, P, eyes, n=10, far=7., nrm=None):
    """can a visitor see the points P? share of up to n eyes within reach that have a free line (glass is no wall). nrm: points shut in on both sides within 2 cm are left out first"""
    from scipy.spatial import cKDTree
    see = np.zeros(len(P)); tried = np.zeros(len(P)); dist = np.full(len(P), np.inf); live = np.ones(len(P), bool)
    if nrm is not None:
        shut = np.ones(len(P), bool)
        for g in (1, -1): h, *_ = s.t.ray(P + nrm * g * .0015, nrm * g, .02, skip=s.gl); shut &= np.isfinite(h)
        live &= ~shut
    w = np.nonzero(live)[0]
    if not len(w): return see, dist
    k = cKDTree(eyes); c = np.round(P[w] * 4).astype(np.int64); _, first, inv = np.unique(c, axis=0, return_index=True, return_inverse=True); i = k.query(P[w[first]], k=min(64, len(eyes)), distance_upper_bound=far, workers=8)[1]; inv = inv.ravel()
    for q in range(n):
        m = np.nonzero(see[w] < 3)[0]
        if not len(m): break
        e = i[inv[m], rng.integers(0, i.shape[1], len(m)) if q else 0]; ok = e < len(eyes); m, e = m[ok], e[ok]
        if not len(m): continue
        v = w[m]; V = eyes[e] - P[v]; L = np.linalg.norm(V, axis=1); u = V / np.maximum(L, 1e-9)[:, None]; h, *_ = s.t.ray(P[v] + u * .0025, u, L - .01, skip=s.gl); f = ~np.isfinite(h); tried[v] += 1; see[v[f]] += 1; dist[v[f]] = np.minimum(dist[v[f]], L[f])
    return see / np.maximum(tried, 1), dist
def sample(s, dens, keep, most=4000000):
    """points on the surface of the pieces keep, dens (per piece) points per square metre -> bits of (P, normal, piece, triangle), at most so many triangles at once: memory stays small"""
    p = np.nonzero(keep)[0]; n = s.nt[s.g[p]]; e = np.cumsum(n); a = 0
    while a < len(p):
        b = max(a + 1, int(np.searchsorted(e, (e[a - 1] if a else 0) + most, side="right"))); q = p[a:b]; g = s.g[q]; k = n[a:b]; a = b; pid = np.repeat(q, k); tri = s.to[np.repeat(s.ps[g], k) + np.arange(len(pid)) - np.repeat(np.cumsum(k) - k, k)]
        X = s.t.corners(tri, s.pi[pid]).astype(np.float32); o = X[:, 0].copy(); u = X[:, 1] - o; v = X[:, 2] - o; del X; N = np.cross(u, v); L = np.linalg.norm(N, axis=1); m = rng.poisson(L / 2 * dens[pid]); i = np.repeat(np.arange(len(m)), m); r = rng.random((len(i), 2)); k = r.sum(1) > 1; r[k] = 1 - r[k]
        P = o[i].astype(float) + u[i] * r[:, :1] + v[i] * r[:, 1:]; ok = ((P > s.W["lo"]) & (P < s.W["hi"])).all(1); yield P[ok], (N / np.maximum(L, 1e-12)[:, None])[i][ok].astype(float), pid[i][ok], tri[i][ok]
def cluster(P, r):
    from scipy.spatial import cKDTree
    e = cKDTree(P).query_pairs(r, output_type="ndarray"); return connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), shape=(len(P), len(P))), directed=False)[1]
def looks(s, P, tri, ins):
    """texture position and vertex colour of the points P on the triangles tri: read from the export only for these"""
    X = s.t.corners(tri, ins); a, b, c = X[:, 0], X[:, 1], X[:, 2]; n = np.cross(b - a, c - a); d = np.maximum((n * n).sum(1), 1e-30); u = (np.cross(c - b, P - b) * n).sum(1) / d; v = (np.cross(a - c, P - c) * n).sum(1) / d; B = np.stack([u, v, 1 - u - v], 1); out = np.full((len(P), 6), np.nan)
    for i in range(len(P)):
        m = s.t.tmesh[ins[i]]; L = s.W["look"][m]
        if L is None: continue
        f, off, nt, nu, kept = L; k = int(kept[tri[i] - s.W["t0"][m]]); uv = np.fromfile(f, np.float32, 6, offset=int(off + 24 * k)).reshape(3, 2); co = np.fromfile(f, np.float32, 12, offset=int(off + 24 * nu * nt + 48 * k)).reshape(3, 4); out[i] = np.r_[B[i] @ uv, B[i] @ co]
    return out
def pair(s, P, N, tri, p, o, mo):
    """the two faces of a pair: material of the other one, and do both show the same picture? then nothing can flicker"""
    h, t2, i2 = s.t.ray(P + N * .0015, -N, .003, p); ok = np.isfinite(h) & (t2 >= 0); ok[ok] = s.t.base[i2[ok]] + s.t.tc[t2[ok]] == o[ok]
    if not ok.any(): return None, "?"
    P, tri, p, t2, i2 = P[ok][:12], tri[ok][:12], p[ok][:12], t2[ok][:12], i2[ok][:12]; m1, m2 = s.slot(tri[0], s.mesh[p[0]]), s.slot(t2[0], s.t.tmesh[i2[0]])
    if m1 != m2: return m2, "two materials"
    a, b = looks(s, P, tri, s.pi[p]), looks(s, P, t2, i2); d = a - b; d[:, :2] -= np.round(d[:, :2]) if m1.startswith("tile") else 0; return m2, "same picture" if np.nanmax(abs(d)) < .004 else "same material, moved"
def zfight(s, eyes, tol=.001, dens=2500):      # only faces that look the same way: of two opposite ones the game draws one
    t0 = time.time(); keep = ~s.pl[s.pi]; big = (s.hi - s.lo).max(1) > 2.5; dn = np.where(big, dens / 4, dens); Z = []; tot = 0
    for P, N, p, tri in sample(s, dn, keep): o, d = s.t.near(P, tol, p, K=1, nrm=N, same=True); m = (o[:, 0] >= 0); m &= ~s.pl[s.pi[np.maximum(o[:, 0], 0)]]; tot += len(P); Z.append((P[m], N[m], p[m], tri[m], o[m, 0], d[m, 0]))
    P, N, p, tri, o, d = [np.concatenate(x) for x in zip(*Z)]; del Z; s.say(f"  planes: {tot / 1e6:.1f} M points, {len(P)} in one plane with another part, {time.time() - t0:.0f} s", flush=True)
    if not len(P): return []
    # seen by anybody? both sides of the pair are tried: the eye sits where the line is free
    v, dist = visible(s, P, eyes, 10, nrm=N); k = v > 0; P, N, p, tri, o, d, v, dist = P[k], N[k], p[k], tri[k], o[k], d[k], v[k], dist[k]; wt = 1e4 / dn[p] / 2; s.say(f"  seen by a visitor {len(P)}, {time.time() - t0:.0f} s"); out = []
    a, b = np.minimum(s.mesh[p], s.mesh[o]), np.maximum(s.mesh[p], s.mesh[o]); key = a.astype(np.int64) * 100000 + b
    for q in np.unique(key):
        m = np.nonzero(key == q)[0]; l = cluster(P[m], .12)
        for h in range(l.max() + 1):
            c = m[l == h]; ar = wt[c].sum()
            if len(c) < 2: continue
            out.append(dict(kind="ZFIGHT", at=P[c[np.argmax(v[c])]], size=np.ptp(P[c], axis=0), gap=float(np.median(d[c])), a=s.name(p[c[0]]), b=s.name(o[c[0]]), parts=len(c), cm2=ar, near=float(dist[c].min()), score=ar * v[c].mean() / max(dist[c].min(), .5), n=N[c[0]], mat=s.slot(tri[c[0]], s.mesh[p[c[0]]])))
            c = c[np.linspace(0, len(c) - 1, min(len(c), 24)).astype(int)]; out[-1]["matb"], out[-1]["look"] = pair(s, P[c], N[c], tri[c], p[c], o[c], None)
    n_ = {}; [n_.__setitem__(r["look"], n_.get(r["look"], 0) + 1) for r in out]; s.say(f"  {n_}; pairs that show the same picture are left out, {time.time() - t0:.0f} s", flush=True)
    out = [r for r in out if r["look"] != "same picture"]
    for r in out: r["score"] *= .3 if r["look"] == "same material, moved" else 1
    return out
from numba import njit, prange
@njit(parallel=True, cache=True)
def _sides(V, vs, ve, M, P, N, R, out, tip):
    """for each pair: how far part a reaches to both sides of the plane (P, N), looking only within R of P; and its far corner on the shorter side"""
    for i in prange(len(P)):
        B = M[i]; lo = 0.; hi = 0.; a = b = -1
        for q in range(vs[i], ve[i]):
            x = B[0, 0] * V[q, 0] + B[0, 1] * V[q, 1] + B[0, 2] * V[q, 2] + B[0, 3] - P[i, 0]; y = B[1, 0] * V[q, 0] + B[1, 1] * V[q, 1] + B[1, 2] * V[q, 2] + B[1, 3] - P[i, 1]; z = B[2, 0] * V[q, 0] + B[2, 1] * V[q, 1] + B[2, 2] * V[q, 2] + B[2, 3] - P[i, 2]
            if x * x + y * y + z * z > R[i] * R[i]: continue
            d = x * N[i, 0] + y * N[i, 1] + z * N[i, 2]
            if d < lo: lo = d; a = q
            if d > hi: hi = d; b = q
        out[i, 0] = -lo; out[i, 1] = hi; q = a if -lo < hi else b
        if q >= 0:
            for k in range(3): tip[i, k] = B[k, 0] * V[q, 0] + B[k, 1] * V[q, 1] + B[k, 2] * V[q, 2] + B[k, 3]
GROUND = ("WORLD_ground", "WORLD_pave", "HS_walk", "HS_bed", "HS_road", "HS_loose", "HS_kerb", "HS_patch", "HH_walk", "HH_bed", "HH_road", "HH_loose", "HH_kerb", "HH_patch", "WP_tar", "WP_litter", "LAWN_", "WORLD_road", "WORLD_verge", "floor_tile")
def poke(s, eyes, thin=.015, lo_=.003, hi_=.12):
    """A comes out of the far side of a thin wall of B a little (3 mm to 12 cm, less than 40 % of A): a melon through its carton, a bar out of a table. What goes far through on both sides (posts, pipes) is built like that and left out, unless A is a small loose thing and B a wall"""
    t0 = time.time(); nc = s.W["nc"]; many = nc[s.mesh] > 6000; copies = np.bincount(s.t.tmesh, minlength=len(nc)); gr = np.array([any(k in n for k in GROUND) for n in s.W["names"]]); skip = (s.pl | s.gl | gr[s.t.tmesh]).astype(np.uint8)
    keep = ~s.pl[s.pi] & ~many & ~gr[s.mesh] & ((s.hi - s.lo).max(1) < 6) & ((s.lo < s.W["hi"]) & (s.hi > s.W["lo"])).all(1); pp = np.nonzero(keep)[0]; pp = pp[np.argsort(-s.nt[s.g[pp]], kind="stable")]; g = s.g[pp]; same = copies[s.mesh[pp]] == 1
    p, P, tr, ins, u = s.t.edges(pp, s.pi[pp], s.ps[g], s.ps[g + 1], s.to, s.lo[pp], s.hi[pp], same, K=24, skip=skip); o = s.t.base[ins] + s.t.tc[tr]; ext = (s.hi - s.lo).max(1); k = ext[p] < ext[o] * 1.2; p, P, tr, ins, u, o = p[k], P[k], tr[k], ins[k], u[k], o[k]; s.say(f"  {s.nt[g].sum() / 1e6:.1f} M triangles, {len(P)} edges cross another part, {time.time() - t0:.0f} s", flush=True)
    X = s.t.corners(tr, ins); N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]
    lim = np.where((ext[o] > 1.5) & (s.mesh[p] != s.mesh[o]), .25, thin)
    def thick(sg): h, t2, i2 = s.t.ray(P + N * sg * 1e-4, N * sg, lim, None, skip); ok = np.isfinite(h) & (np.where(t2 >= 0, s.t.base[np.maximum(i2, 0)] + s.t.tc[np.maximum(t2, 0)], -1) == o); return np.where(ok, h, 0.)
    w1, w2 = thick(1), thick(-1); w = np.where((w1 > 0) & (w2 > 0), np.minimum(w1, w2), np.maximum(w1, w2)); key = p * s.np + o; od = np.lexsort((-w, key)); K, first, cnt = np.unique(key[od], return_index=True, return_counts=True); c = od[first]; med = od[first + cnt // 2]        # the pair's crossing with the clearest wall
    a, b, w = p[c], o[c], w[c]; vs, ve = s.W["VS"][s.g[a]], s.W["VS"][s.g[a] + 1]; R = np.minimum(np.maximum(ext[a], .05), 1.5); out = np.zeros((len(c), 2)); tip = P[c].copy(); _sides(s.W["V"], vs, ve, s.t.M[s.pi[a]], P[c], N[c], R, out, tip); pr = out.min(1) - w; full = out.sum(1); wall = (ext[b] > 1.5) & (ext[a] < 2) & (s.mesh[a] != s.mesh[b])
    k = (pr > lo_) & (((pr < hi_) & (pr < .4 * full)) | wall); a, b, w, pr, tip, c, cnt = a[k], b[k], w[k], pr[k], tip[k], c[k], cnt[k]; s.say(f"  {len(k)} pairs, {k.sum()} come out a little, {time.time() - t0:.0f} s", flush=True)
    # open sheet or closed body? a body without a second face near by is solid there: things stand in it, nothing comes out
    closed = {}
    def sheet(g):
        if g not in closed: T = np.round(s.t.T[s.to[s.ps[g]:s.ps[g + 1]][:4000]].reshape(-1, 3) * 100).astype(np.int64); q = (T[:, 0] << 42) + (T[:, 1] << 21) + T[:, 2]; I = np.unique(q, return_inverse=True)[1].reshape(-1, 3); e = np.sort(np.r_[I[:, :2], I[:, 1:], I[:, [2, 0]]], 1); closed[g] = (np.unique(e[:, 0] * 10 ** 7 + e[:, 1], return_counts=True)[1] == 1).mean() > .02
        return closed[g]
    k = np.array([w[i] > 0 or sheet(s.g[b[i]]) for i in range(len(a))], bool); a, b, w, pr, tip, c, cnt = a[k], b[k], w[k], pr[k], tip[k], c[k], cnt[k]
    if not len(a): return []
    v, dist = visible(s, tip, eyes, 12); R_ = []
    for i in np.nonzero(v > 0)[0]: R_.append(dict(kind="POKE", at=tip[i], size=s.hi[a[i]] - s.lo[a[i]], gap=float(pr[i]), a=s.name(a[i]), b=s.name(b[i]), parts=int(cnt[i]), wall=float(w[i]), near=float(dist[i]), score=float(min(pr[i], .1) * 1000 * v[i] / max(dist[i], .5)), n=N[c[i]], pid=int(a[i]), ib=int(s.pi[b[i]]), mat=s.slot(s.tris(a[i])[0], s.mesh[a[i]]), matb=s.slot(tr[c[i]], s.mesh[b[i]])))
    built = np.array([(r["wall"] == 0 and s.pi[r["pid"]] == r["ib"]) or "mortar" in r["matb"] for r in R_], bool); s.say(f"  built like that (one mesh without a wall between, bricks in mortar): {built.sum()} of {len(R_)} left out", flush=True); R_ = [r for r, q in zip(R_, built) if not q]
    s.say(f"  through thin walls {len(a)}, seen {len(R_)}, {time.time() - t0:.0f} s", flush=True); return R_
def holes(s, floor, neye=400, nray=6000):
    """eyes over the walkable ground: a ray that finds nothing below the horizon, or first the back of a closed body"""
    t0 = time.time(); q = floor[rng.permutation(len(floor))[:neye]]; E = q + np.c_[np.zeros((len(q), 2)), rng.choice([.25, .8, 1.3, 1.65], len(q))]; O = np.repeat(E, nray, 0); D = rng.normal(size=O.shape); D[:, 2] -= .35; D /= np.linalg.norm(D, axis=1)[:, None]; h, tr, ins = s.t.ray(O, D, 200., skip=(s.gl | s.pl).astype(np.uint8)); miss = ~np.isfinite(h) & (D[:, 2] < -.02); out = []
    # a ray without a hit that still is over the box floor height when it leaves the box sideways says nothing
    lo, hi = s.W["lo"], s.W["hi"]; tx = np.min(np.where(D[:, :2] > 0, (hi[:2] - O[:, :2]) / D[:, :2], (lo[:2] - O[:, :2]) / D[:, :2]), 1); near_ = floor[:, 2].min() - .6; zout = O[:, 2] + D[:, 2] * tx; miss &= zout < near_; P = O[miss] + D[miss] * ((near_ + .6 - O[miss, 2]) / D[miss, 2])[:, None]; s.say(f"  {len(O) / 1e6:.1f} M looks, {miss.sum()} into nothing, {time.time() - t0:.0f} s")
    if miss.sum() > 1:
        l = cluster(P, .25)
        for c in range(l.max() + 1):
            m = np.nonzero(l == c)[0]; w = np.nonzero(miss)[0][m]; i = np.linalg.norm(P[m] - O[w], axis=1).argmin()
            if len(m) > 1: out.append(dict(kind="HOLE", at=np.median(P[m], 0), size=np.ptp(P[m], axis=0), gap=0., a="nothing below the horizon", b="", parts=len(m), eye=O[w[i]], score=float(len(m)), near=float(np.linalg.norm(P[m[i]] - O[w[i]]))))
    k = np.isfinite(h) & (h < 12); X = s.t.corners(tr[k], ins[k]); N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); bk = (N * D[k]).sum(1) * s.front > 1e-3 * np.linalg.norm(N, axis=1); i = np.nonzero(k)[0][bk]; P = O[i] + D[i] * h[i, None]; me = s.t.tmesh[ins[i]]; pc = s.t.base[ins[i]] + s.t.tc[tr[i]]; s.say(f"  backs of faces {len(i)} of {k.sum()}, {time.time() - t0:.0f} s")
    for u, n in zip(*np.unique(pc, return_counts=True)):
        if n < 6: continue
        m = np.nonzero(pc == u)[0]; j = m[h[i[m]].argmin()]; al = (s.t.base[ins[k.nonzero()[0]]] + s.t.tc[tr[k.nonzero()[0]]] == u).sum() if False else 0
        out.append(dict(kind="BACK", at=P[j], size=np.ptp(P[m], axis=0), gap=0., a=s.name(u), b="seen from behind", parts=int(n), eye=O[i[j]], near=float(h[i[j]]), score=float(n), pid=int(u), mat=s.slot(tr[i[j]], me[j])))
    return out
def facing(s):
    """which winding is the front: the corner normals of the exports say so (sign for all meshes)"""
    return 1.
