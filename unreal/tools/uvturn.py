"""uvturn.py  Blender's island packer (5.2, rotate, AABB) gives a patch the box of its turned shape but stretches the picture into it instead of turning it: a wall 8 x 2.6 m came out 10 x finer one way than the other, streaky and soft.
get(obs) = UVs of the layer before packing (right after smart_project); mend(obs, before) turns every squashed patch properly into the box it got. Measured 25 Dec on the real walls (SHELL): packer 61.75 m2 squashed, after mend 0. Owner: HOUSE. Test: world/src/HOUSE/packtest.py AREA, check of an export: world/src/HOUSE/aniso.py AREA"""
import numpy as np
def get(obs, layer="BK"):
    r = []
    for o in obs: u = np.empty(len(o.data.loops) * 2, np.float32); o.data.uv_layers[layer].uv.foreach_get("vector", u); r.append(u.reshape(-1, 2).astype(np.float64))
    return r
def islands(me, u):
    """island number of every corner: faces that share a point with the same UV"""
    n = len(me.loops); v = np.empty(n, np.int32); me.loops.foreach_get("vertex_index", v); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); ls = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_start", ls); assert (ls[1:] == ls[:-1] + lt[:-1]).all()
    sp = max(np.ptp(u, axis=0).max(), 1e-9); q = np.round((u - u.min(0)) / sp * 1e6).astype(np.uint64); assert len(me.vertices) < 1 << 24; _, k = np.unique((v.astype(np.uint64) << np.uint64(40)) | (np.minimum(q[:, 0], np.uint64((1 << 20) - 1)) << np.uint64(20)) | np.minimum(q[:, 1], np.uint64((1 << 20) - 1)), return_inverse=True); k = k.ravel(); m = k.max() + 1; l = np.arange(m); f = np.repeat(np.arange(len(lt)), lt)
    while True:
        a = np.minimum.reduceat(l[k], ls); b = l.copy(); np.minimum.at(b, k, a[f]); b = b[b]
        if (b == l).all(): break
        l = b
    return np.unique(l[k], return_inverse=True)[1].ravel()
def fit(u, w, i):
    """how the map u -> w stretches in each island: larger / smaller factor"""
    n = np.bincount(i); c = lambda a: np.bincount(i, a) / n; mu = np.stack([c(u[:, 0]), c(u[:, 1])], 1); mw = np.stack([c(w[:, 0]), c(w[:, 1])], 1); a, b = u - mu[i], w - mw[i]
    xx, xy, yy = c(a[:, 0] ** 2), c(a[:, 0] * a[:, 1]), c(a[:, 1] ** 2); d = xx * yy - xy * xy; ok = d > 1e-9 * (xx + yy) ** 2; d = np.where(ok, d, 1.); J = []
    for j in (0, 1): p, q = c(b[:, j] * a[:, 0]), c(b[:, j] * a[:, 1]); J.append(((p * yy - q * xy) / d, (q * xx - p * xy) / d))
    E, F, G = J[0][0] ** 2 + J[1][0] ** 2, J[0][0] * J[0][1] + J[1][0] * J[1][1], J[0][1] ** 2 + J[1][1] ** 2; q = np.sqrt(((E - G) / 2) ** 2 + F * F); s1, s2 = np.sqrt((E + G) / 2 + q), np.sqrt(np.maximum((E + G) / 2 - q, 1e-30)); return np.where(ok, s1 / s2, 1.)
def mend(obs, before, layer="BK", tol=1.06):
    bad = tot = 0; worst = 1.; left = 0
    for o, u in zip(obs, before):
        me = o.data
        if not len(me.polygons): continue
        w = get([o], layer)[0]; i = islands(me, u); r = fit(u, w, i); b = r > tol; tot += len(r)
        if not b.any(): continue
        bad += int(b.sum()); worst = max(worst, float(r.max())); N = len(r)
        def box(a): lo = np.full((N, 2), 1e30); hi = -lo; np.minimum.at(lo, i, a); np.maximum.at(hi, i, a); return lo, hi - lo
        l0, s0 = box(u); l1, s1 = box(w); s0 = np.maximum(s0, 1e-12); turn = np.minimum(s1[:, 0] / s0[:, 1], s1[:, 1] / s0[:, 0]); stay = np.minimum(s1[:, 0] / s0[:, 0], s1[:, 1] / s0[:, 1]); t = turn >= stay; k = np.where(t, turn, stay) * .9999; a = u - l0[i] - s0[i] / 2; c = l1 + s1 / 2; T = t[i][:, None]; z = np.where(T, np.stack([a[:, 1], -a[:, 0]], 1), a) * k[i][:, None] + c[i]
        w = np.where(b[i][:, None], z, w); left += int((fit(u, w, i) > tol).sum()); me.uv_layers[layer].uv.foreach_set("vector", w.astype(np.float32).ravel()); me.update()
    return dict(patches=tot, squashed=bad, worst=round(worst, 1), left=left)
def join(o, layer="BK", small=.0012, cosmin=.16):
    """right after smart_project: crumbs (a chip in a concrete edge, the steep wall of a crack) get a patch of their own with two or three pixels, seen as black holes and square blocks. Every patch below `small` m2 that shares an edge with a patch 8 x larger is laid into that one's projection, if it does not fold over.
    Only for objects named in the scene property "joinuv" (parts of names, with spaces)"""
    me = o.data; nl = len(me.loops)
    if not nl: return 0
    u = get([o], layer)[0]; v = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", v); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); M = np.array(o.matrix_world); co = co.reshape(-1, 3).astype(float) @ M[:3, :3].T + M[:3, 3]; p = co[v]
    nf = len(me.polygons); lt, ls = np.empty(nf, np.int32), np.empty(nf, np.int32); me.polygons.foreach_get("loop_total", lt); me.polygons.foreach_get("loop_start", ls); f = np.repeat(np.arange(nf), lt); nx = np.arange(nl) + 1; nx[ls + lt - 1] = ls
    c = np.add.reduceat(p, ls) / lt[:, None]; N = np.add.reduceat(np.cross(p - c[f], p[nx] - c[f]), ls) / 2; ar = np.linalg.norm(N, axis=1); N /= ar[:, None] + 1e-15
    a, b = np.minimum(v, v[nx]), np.maximum(v, v[nx]); od = np.lexsort((b, a)); same = (a[od][1:] == a[od][:-1]) & (b[od][1:] == b[od][:-1]); A, B = f[od][:-1][same], f[od][1:][same]; el = np.linalg.norm(co[a[od]] - co[b[od]], axis=1)[1:][same]
    i = islands(me, u)[ls]; n0 = i.max() + 1; done = 0
    for go in range(4):                                                          # crumbs beside crumbs: from the rim inwards
        w = np.bincount(i, ar, minlength=n0); x = i[A] != i[B]; P = np.r_[np.stack([i[A][x], i[B][x]], 1), np.stack([i[B][x], i[A][x]], 1)]; L = np.r_[el[x], el[x]]; k = (w[P[:, 0]] < small) & (w[P[:, 1]] > 8 * w[P[:, 0]]); P, L = P[k], L[k]
        if not len(P): break
        q, inv = np.unique(P[:, 0] * n0 + P[:, 1], return_inverse=True); L = np.bincount(inv.ravel(), L); to = {}
        for j in np.argsort(L): to[int(q[j] // n0)] = int(q[j] % n0)              # the longest common edge wins
        fits = {}; ch = 0; order = np.argsort(i, kind="stable"); st = np.searchsorted(i[order], np.arange(n0 + 1)); fi = lambda j: order[st[j]:st[j + 1]]; lo = lambda F: np.concatenate([np.arange(ls[g], ls[g] + lt[g]) for g in F]); new = i.copy(); tgt = set(to.values())
        for s, t in to.items():
            if s in tgt and w[s] < small and t in to: continue
            if t not in fits:
                F = fi(t); z = lo(F[np.linspace(0, len(F) - 1, min(len(F), 400)).astype(int)]); X = np.c_[p[z] - p[z[0]], np.ones(len(z))]; S, *_ = np.linalg.lstsq(X, u[z], rcond=1e-7); d = np.cross(S[:3, 0], S[:3, 1]); m = (N[F] * ar[F][:, None]).sum(0); m /= np.linalg.norm(m) + 1e-15
                res = np.abs(X @ S - u[z]).max() / (np.ptp(u[z], axis=0).max() + 1e-12); S[:3] -= np.outer(m, m @ S[:3]) if res < 1e-3 and np.linalg.norm(d) < 1e-9 * np.abs(S[:3]).max() ** 2 else 0; d = np.cross(S[:3, 0], S[:3, 1]); d /= np.linalg.norm(d) + 1e-30; fits[t] = (S, d * np.sign(d @ m), p[z[0]], res)
            S, d, o0, res = fits[t]; F = fi(s)
            if res > 1e-3 or (N[F] @ d).min() < cosmin: continue
            z = lo(F); u[z] = np.c_[p[z] - o0, np.ones(len(z))] @ S; new[F] = t; ch += 1
        i = new; done += ch
        if not ch: break
    me.uv_layers[layer].uv.foreach_set("vector", u.astype(np.float32).ravel()); me.update(); return done
