"""Two-level search tree over all placed meshes of a patch (numba, all cores). Meshes once, instances by matrix.
near(points, radius)  -> up to K other pieces within radius of each point;   ray(o, d, tmax) -> nearest hit (t, triangle, instance)"""
import numpy as np, numba as nb
from numba import njit, prange
F = np.float32; J = dict(cache=True, fastmath=False, nogil=True); LEAF = 4

@njit(**J)
def _build(c, lo, hi, order, a0, a1, nlo, nhi, left, cnt, n0):
    """median split over order[a0:a1]; nodes from n0 on. left = first child (children lie side by side) or first triangle; cnt = 0 for inner nodes. returns nodes used"""
    st = np.empty((128, 3), np.int64); st[0, 0] = n0; st[0, 1] = a0; st[0, 2] = a1; sp = 1; nn = n0 + 1
    while sp:
        sp -= 1; n, a, b = st[sp, 0], st[sp, 1], st[sp, 2]
        l0 = l1 = l2 = np.float32(1e30); h0 = h1 = h2 = np.float32(-1e30); k0 = k1 = k2 = np.float32(1e30); m0 = m1 = m2 = np.float32(-1e30)
        for i in range(a, b):
            q = order[i]
            l0 = min(l0, lo[q, 0]); l1 = min(l1, lo[q, 1]); l2 = min(l2, lo[q, 2]); h0 = max(h0, hi[q, 0]); h1 = max(h1, hi[q, 1]); h2 = max(h2, hi[q, 2])
            k0 = min(k0, c[q, 0]); k1 = min(k1, c[q, 1]); k2 = min(k2, c[q, 2]); m0 = max(m0, c[q, 0]); m1 = max(m1, c[q, 1]); m2 = max(m2, c[q, 2])
        nlo[n, 0] = l0; nlo[n, 1] = l1; nlo[n, 2] = l2; nhi[n, 0] = h0; nhi[n, 1] = h1; nhi[n, 2] = h2
        if b - a <= LEAF: left[n] = a; cnt[n] = b - a; continue
        e0, e1, e2 = m0 - k0, m1 - k1, m2 - k2; ax = 0 if e0 >= e1 and e0 >= e2 else 1 if e1 >= e2 else 2
        # quickselect around the middle
        m = (a + b) // 2; i, j = a, b - 1
        while i < j:
            p = c[order[(i + j) // 2], ax]; x, y = i, j
            while x <= y:
                while c[order[x], ax] < p: x += 1
                while c[order[y], ax] > p: y -= 1
                if x <= y: t = order[x]; order[x] = order[y]; order[y] = t; x += 1; y -= 1
            if m <= y: j = y
            elif m >= x: i = x
            else: break
        left[n] = nn; cnt[n] = 0; st[sp, 0] = nn; st[sp, 1] = a; st[sp, 2] = m; st[sp + 1, 0] = nn + 1; st[sp + 1, 1] = m; st[sp + 1, 2] = b; sp += 2; nn += 2
    return nn - n0

@njit(parallel=True, **J)
def _blas(T, off, nlo, nhi, left, cnt, order):
    nt = len(T); c = np.empty((nt, 3), np.float32); lo = np.empty((nt, 3), np.float32); hi = np.empty((nt, 3), np.float32)
    for t in prange(nt):
        for k in range(3):
            a, b, d = T[t, k], T[t, 3 + k], T[t, 6 + k]; lo[t, k] = min(a, b, d); hi[t, k] = max(a, b, d); c[t, k] = (lo[t, k] + hi[t, k]) * np.float32(.5)
    m = len(off) - 1; big = np.argsort(-(off[1:] - off[:-1]))
    for q in prange(m):
        i = big[q]
        if off[i + 1] > off[i]: _build(c, lo, hi, order, off[i], off[i + 1], nlo, nhi, left, cnt, 2 * off[i])

@njit(**J)
def _pt_tri(px, py, pz, ax, ay, az, bx, by, bz, cx, cy, cz):
    """nearest point on a triangle (Ericson), returns squared distance"""
    abx, aby, abz = bx - ax, by - ay, bz - az; acx, acy, acz = cx - ax, cy - ay, cz - az; apx, apy, apz = px - ax, py - ay, pz - az
    d1 = abx * apx + aby * apy + abz * apz; d2 = acx * apx + acy * apy + acz * apz
    if d1 <= 0 and d2 <= 0: return apx * apx + apy * apy + apz * apz
    bpx, bpy, bpz = px - bx, py - by, pz - bz; d3 = abx * bpx + aby * bpy + abz * bpz; d4 = acx * bpx + acy * bpy + acz * bpz
    if d3 >= 0 and d4 <= d3: return bpx * bpx + bpy * bpy + bpz * bpz
    vc = d1 * d4 - d3 * d2
    if vc <= 0 and d1 >= 0 and d3 <= 0:
        v = d1 / (d1 - d3) if d1 != d3 else 0.; x, y, z = apx - v * abx, apy - v * aby, apz - v * abz; return x * x + y * y + z * z
    cpx, cpy, cpz = px - cx, py - cy, pz - cz; d5 = abx * cpx + aby * cpy + abz * cpz; d6 = acx * cpx + acy * cpy + acz * cpz
    if d6 >= 0 and d5 <= d6: return cpx * cpx + cpy * cpy + cpz * cpz
    vb = d5 * d2 - d1 * d6
    if vb <= 0 and d2 >= 0 and d6 <= 0:
        w = d2 / (d2 - d6) if d2 != d6 else 0.; x, y, z = apx - w * acx, apy - w * acy, apz - w * acz; return x * x + y * y + z * z
    va = d3 * d6 - d5 * d4
    if va <= 0 and d4 - d3 >= 0 and d5 - d6 >= 0:
        q = (d4 - d3) + (d5 - d6); w = (d4 - d3) / q if q != 0 else 0.; x, y, z = bpx - w * (cx - bx), bpy - w * (cy - by), bpz - w * (cz - bz); return x * x + y * y + z * z
    q = va + vb + vc
    if q == 0: return apx * apx + apy * apy + apz * apz
    v, w = vb / q, vc / q; x, y, z = apx - v * abx - w * acx, apy - v * aby - w * acy, apz - v * abz - w * acz; return x * x + y * y + z * z

@njit(parallel=True, **J)
def _near(P, own, grp, R, K, par, NRM, cosmin, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, M, IM, isc, base, tmesh, skip, out, dist):
    """par: only triangles whose plane is parallel to NRM[i] and lies over the point (z-fighting). grp: pieces of the same grp value as own are left out"""
    for i in prange(len(P)):
        px, py, pz = P[i, 0], P[i, 1], P[i, 2]; r = R[i]; r2 = r * r; o = own[i]; go = grp[o] if o >= 0 else -1; k = 0; st = np.empty(64, np.int64); s2 = np.empty(64, np.int64); st[0] = 0; sp = 1
        while sp:
            sp -= 1; n = st[sp]
            if px < tlo[n, 0] - r or px > thi[n, 0] + r or py < tlo[n, 1] - r or py > thi[n, 1] + r or pz < tlo[n, 2] - r or pz > thi[n, 2] + r: continue
            if tcnt[n] == 0: st[sp] = tleft[n]; st[sp + 1] = tleft[n] + 1; sp += 2; continue
            for q in range(tleft[n], tleft[n] + tcnt[n]):
                I = tord[q]
                if skip[I]: continue
                m = tmesh[I]; A = IM[I]; B = M[I]; lr = r * isc[I]; b0 = base[I]
                x = A[0, 0] * px + A[0, 1] * py + A[0, 2] * pz + A[0, 3]; y = A[1, 0] * px + A[1, 1] * py + A[1, 2] * pz + A[1, 3]; z = A[2, 0] * px + A[2, 1] * py + A[2, 2] * pz + A[2, 3]
                s2[0] = noff[m]; s = 1
                while s:
                    s -= 1; v = s2[s]
                    if x < nlo[v, 0] - lr or x > nhi[v, 0] + lr or y < nlo[v, 1] - lr or y > nhi[v, 1] + lr or z < nlo[v, 2] - lr or z > nhi[v, 2] + lr: continue
                    if cnt[v] == 0: s2[s] = left[v]; s2[s + 1] = left[v] + 1; s += 2; continue
                    for u in range(left[v], left[v] + cnt[v]):
                        t = order[u]; pc = b0 + tc[t]
                        if pc == o or (go >= 0 and grp[pc] == go): continue
                        w = T[t]
                        ax, ay, az = B[0, 0] * w[0] + B[0, 1] * w[1] + B[0, 2] * w[2] + B[0, 3], B[1, 0] * w[0] + B[1, 1] * w[1] + B[1, 2] * w[2] + B[1, 3], B[2, 0] * w[0] + B[2, 1] * w[1] + B[2, 2] * w[2] + B[2, 3]
                        bx, by, bz = B[0, 0] * w[3] + B[0, 1] * w[4] + B[0, 2] * w[5] + B[0, 3], B[1, 0] * w[3] + B[1, 1] * w[4] + B[1, 2] * w[5] + B[1, 3], B[2, 0] * w[3] + B[2, 1] * w[4] + B[2, 2] * w[5] + B[2, 3]
                        cx, cy, cz = B[0, 0] * w[6] + B[0, 1] * w[7] + B[0, 2] * w[8] + B[0, 3], B[1, 0] * w[6] + B[1, 1] * w[7] + B[1, 2] * w[8] + B[1, 3], B[2, 0] * w[6] + B[2, 1] * w[7] + B[2, 2] * w[8] + B[2, 3]
                        d = _pt_tri(px, py, pz, ax, ay, az, bx, by, bz, cx, cy, cz)
                        if d > r2: continue
                        if par:
                            e1, e2, e3 = bx - ax, by - ay, bz - az; f1, f2, f3 = cx - ax, cy - ay, cz - az; g1, g2, g3 = e2 * f3 - e3 * f2, e3 * f1 - e1 * f3, e1 * f2 - e2 * f1; L = (g1 * g1 + g2 * g2 + g3 * g3) ** .5
                            if L < 1e-12: continue
                            co = (g1 * NRM[i, 0] + g2 * NRM[i, 1] + g3 * NRM[i, 2]) / L; h = abs((px - ax) * g1 + (py - ay) * g2 + (pz - az) * g3) / L
                            if (co if par == 2 else abs(co)) < cosmin or d > h * h + 1e-9: continue
                        hit = False
                        for j in range(k):
                            if out[i, j] == pc:
                                hit = True; dist[i, j] = min(dist[i, j], d ** .5); break
                        if not hit:
                            if k < K: out[i, k] = pc; dist[i, k] = d ** .5; k += 1
                            else:
                                j = 0
                                for g in range(1, K):
                                    if dist[i, g] > dist[i, j]: j = g
                                if d ** .5 < dist[i, j]: out[i, j] = pc; dist[i, j] = d ** .5

@njit(**J)
def _ray1(ox, oy, oz, dx, dy, dz, best, o, st, s2, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, M, IM, base, tmesh, skip):
        bt = -1; bi = -1
        ix = 1 / dx if dx != 0 else 1e30; iy = 1 / dy if dy != 0 else 1e30; iz = 1 / dz if dz != 0 else 1e30
        st[0] = 0; sp = 1
        while sp:
            sp -= 1; n = st[sp]
            a, b = (tlo[n, 0] - ox) * ix, (thi[n, 0] - ox) * ix; e, f = min(a, b), max(a, b); a, b = (tlo[n, 1] - oy) * iy, (thi[n, 1] - oy) * iy; e, f = max(e, min(a, b)), min(f, max(a, b)); a, b = (tlo[n, 2] - oz) * iz, (thi[n, 2] - oz) * iz; e, f = max(e, min(a, b)), min(f, max(a, b))
            if f < max(e, 0.) or e > best: continue
            if tcnt[n] == 0: st[sp] = tleft[n]; st[sp + 1] = tleft[n] + 1; sp += 2; continue
            for q in range(tleft[n], tleft[n] + tcnt[n]):
                I = tord[q]
                if skip[I]: continue
                A = IM[I]; x = A[0, 0] * ox + A[0, 1] * oy + A[0, 2] * oz + A[0, 3]; y = A[1, 0] * ox + A[1, 1] * oy + A[1, 2] * oz + A[1, 3]; z = A[2, 0] * ox + A[2, 1] * oy + A[2, 2] * oz + A[2, 3]
                ux = A[0, 0] * dx + A[0, 1] * dy + A[0, 2] * dz; uy = A[1, 0] * dx + A[1, 1] * dy + A[1, 2] * dz; uz = A[2, 0] * dx + A[2, 1] * dy + A[2, 2] * dz
                jx = 1 / ux if ux != 0 else 1e30; jy = 1 / uy if uy != 0 else 1e30; jz = 1 / uz if uz != 0 else 1e30
                s2[0] = noff[tmesh[I]]; s = 1
                while s:
                    s -= 1; v = s2[s]
                    a, b = (nlo[v, 0] - x) * jx, (nhi[v, 0] - x) * jx; e, f = min(a, b), max(a, b); a, b = (nlo[v, 1] - y) * jy, (nhi[v, 1] - y) * jy; e, f = max(e, min(a, b)), min(f, max(a, b)); a, b = (nlo[v, 2] - z) * jz, (nhi[v, 2] - z) * jz; e, f = max(e, min(a, b)), min(f, max(a, b))
                    if f < max(e, 0.) or e > best: continue
                    if cnt[v] == 0:
                        c0 = left[v]; ax = 0 if abs(ux) > abs(uy) and abs(ux) > abs(uz) else 1 if abs(uy) > abs(uz) else 2; dd = ux if ax == 0 else uy if ax == 1 else uz
                        if (nlo[c0, ax] < nlo[c0 + 1, ax]) == (dd > 0): s2[s] = c0 + 1; s2[s + 1] = c0
                        else: s2[s] = c0; s2[s + 1] = c0 + 1
                        s += 2; continue
                    for u in range(left[v], left[v] + cnt[v]):
                        t = order[u]
                        if o >= 0 and base[I] + tc[t] == o: continue
                        w = T[t]; e1, e2, e3 = w[3] - w[0], w[4] - w[1], w[5] - w[2]; f1, f2, f3 = w[6] - w[0], w[7] - w[1], w[8] - w[2]
                        p1, p2, p3 = uy * f3 - uz * f2, uz * f1 - ux * f3, ux * f2 - uy * f1; de = e1 * p1 + e2 * p2 + e3 * p3
                        if abs(de) < 1e-14: continue
                        iv = 1 / de; t1, t2, t3 = x - w[0], y - w[1], z - w[2]; U = (t1 * p1 + t2 * p2 + t3 * p3) * iv
                        if U < -1e-6 or U > 1.000001: continue
                        q1, q2, q3 = t2 * e3 - t3 * e2, t3 * e1 - t1 * e3, t1 * e2 - t2 * e1; V = (ux * q1 + uy * q2 + uz * q3) * iv
                        if V < -1e-6 or U + V > 1.000001: continue
                        h = (f1 * q1 + f2 * q2 + f3 * q3) * iv
                        if h > 0 and h < best: best = h; bt = t; bi = I
        return (best if bt >= 0 else np.inf), bt, bi

@njit(parallel=True, **J)
def _ray(O, D, tmax, own, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, M, IM, base, tmesh, skip, tt, tri, ins):
    n = len(O); C = 2048
    for c in prange((n + C - 1) // C):
        st = np.empty(64, np.int64); s2 = np.empty(64, np.int64)
        for i in range(c * C, min(n, c * C + C)): tt[i], tri[i], ins[i] = _ray1(O[i, 0], O[i, 1], O[i, 2], D[i, 0], D[i, 1], D[i, 2], tmax[i], own[i], st, s2, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, M, IM, base, tmesh, skip)

@njit(**J)
def _seg(ox, oy, oz, dx, dy, dz, best, o, I, s2, T, tc, order, nlo, nhi, left, cnt, noff, IM, base, tmesh):
    """a short ray against one placed mesh"""
    A = IM[I]; x = A[0, 0] * ox + A[0, 1] * oy + A[0, 2] * oz + A[0, 3]; y = A[1, 0] * ox + A[1, 1] * oy + A[1, 2] * oz + A[1, 3]; z = A[2, 0] * ox + A[2, 1] * oy + A[2, 2] * oz + A[2, 3]
    ux = A[0, 0] * dx + A[0, 1] * dy + A[0, 2] * dz; uy = A[1, 0] * dx + A[1, 1] * dy + A[1, 2] * dz; uz = A[2, 0] * dx + A[2, 1] * dy + A[2, 2] * dz
    ex, ey, ez = x + ux * best, y + uy * best, z + uz * best; a0, a1 = min(x, ex), max(x, ex); b0, b1 = min(y, ey), max(y, ey); c0, c1 = min(z, ez), max(z, ez); bt = -1; s2[0] = noff[tmesh[I]]; s = 1
    while s:
        s -= 1; v = s2[s]
        if a1 < nlo[v, 0] or a0 > nhi[v, 0] or b1 < nlo[v, 1] or b0 > nhi[v, 1] or c1 < nlo[v, 2] or c0 > nhi[v, 2]: continue
        if cnt[v] == 0: s2[s] = left[v]; s2[s + 1] = left[v] + 1; s += 2; continue
        for u in range(left[v], left[v] + cnt[v]):
            t = order[u]
            if base[I] + tc[t] == o: continue
            w = T[t]; e1, e2, e3 = w[3] - w[0], w[4] - w[1], w[5] - w[2]; f1, f2, f3 = w[6] - w[0], w[7] - w[1], w[8] - w[2]; p1, p2, p3 = uy * f3 - uz * f2, uz * f1 - ux * f3, ux * f2 - uy * f1; de = e1 * p1 + e2 * p2 + e3 * p3
            if abs(de) < 1e-14: continue
            iv = 1 / de; t1, t2, t3 = x - w[0], y - w[1], z - w[2]; U = (t1 * p1 + t2 * p2 + t3 * p3) * iv
            if U < 0 or U > 1: continue
            q1, q2, q3 = t2 * e3 - t3 * e2, t3 * e1 - t1 * e3, t1 * e2 - t2 * e1; V = (ux * q1 + uy * q2 + uz * q3) * iv
            if V < 0 or U + V > 1: continue
            h = (f1 * q1 + f2 * q2 + f3 * q3) * iv
            if h > 0 and h < best: best = h; bt = t
    return best, bt

@njit(parallel=True, **J)
def _edges(pcs, pinst, ts, te, to, plo, phi, same, K, minlen, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, ilo, ihi, M, IM, base, tmesh, skip, n_, hp, htri, hins, hu):
    """every edge of the pieces pcs as a ray against the placed meshes whose box touches the piece; up to K hits per piece. same[i]=1: also against its own mesh"""
    for i in prange(len(pcs)):
        o = pcs[i]; I0 = pinst[i]; B = M[I0]; st = np.empty(64, np.int64); s2 = np.empty(64, np.int64); C = np.empty(400, np.int64); nc = 0; k = 0; seen = 0; st[0] = 0; sp = 1
        while sp:
            sp -= 1; n = st[sp]
            if plo[i, 0] > thi[n, 0] or phi[i, 0] < tlo[n, 0] or plo[i, 1] > thi[n, 1] or phi[i, 1] < tlo[n, 1] or plo[i, 2] > thi[n, 2] or phi[i, 2] < tlo[n, 2]: continue
            if tcnt[n] == 0: st[sp] = tleft[n]; st[sp + 1] = tleft[n] + 1; sp += 2; continue
            for q in range(tleft[n], tleft[n] + tcnt[n]):
                I = tord[q]
                if skip[I] or (I == I0 and not same[i]) or nc >= 400: continue
                if plo[i, 0] > ihi[I, 0] or phi[i, 0] < ilo[I, 0] or plo[i, 1] > ihi[I, 1] or phi[i, 1] < ilo[I, 1] or plo[i, 2] > ihi[I, 2] or phi[i, 2] < ilo[I, 2]: continue
                C[nc] = I; nc += 1
        if nc == 0: n_[i] = 0; continue
        for q in range(ts[i], te[i]):
            w = T[to[q]]
            for e in range(3):
                a = 3 * e; b = 3 * ((e + 1) % 3)
                if w[a] + 1.37 * w[a + 1] + 1.91 * w[a + 2] >= w[b] + 1.37 * w[b + 1] + 1.91 * w[b + 2]: continue          # the neighbour triangle has it too
                x = B[0, 0] * w[a] + B[0, 1] * w[a + 1] + B[0, 2] * w[a + 2] + B[0, 3]; y = B[1, 0] * w[a] + B[1, 1] * w[a + 1] + B[1, 2] * w[a + 2] + B[1, 3]; z = B[2, 0] * w[a] + B[2, 1] * w[a + 1] + B[2, 2] * w[a + 2] + B[2, 3]
                X = B[0, 0] * w[b] + B[0, 1] * w[b + 1] + B[0, 2] * w[b + 2] + B[0, 3]; Y = B[1, 0] * w[b] + B[1, 1] * w[b + 1] + B[1, 2] * w[b + 2] + B[1, 3]; Z = B[2, 0] * w[b] + B[2, 1] * w[b + 1] + B[2, 2] * w[b + 2] + B[2, 3]
                u, v, r = X - x, Y - y, Z - z; L = (u * u + v * v + r * r) ** .5
                if L < minlen: continue
                u /= L; v /= L; r /= L; best = L; bt = -1; bi = -1
                for c in range(nc):
                    I = C[c]
                    if max(x, X) < ilo[I, 0] or min(x, X) > ihi[I, 0] or max(y, Y) < ilo[I, 1] or min(y, Y) > ihi[I, 1] or max(z, Z) < ilo[I, 2] or min(z, Z) > ihi[I, 2]: continue
                    h, t = _seg(x, y, z, u, v, r, best, o, I, s2, T, tc, order, nlo, nhi, left, cnt, noff, IM, base, tmesh)
                    if t >= 0: best = h; bt = t; bi = I
                if bt < 0 or best < .0005 or best > L - .0005: continue
                seen += 1
                if k < K: s = k; k += 1
                else:
                    s = (seen * 2654435761 % 4294967296) % seen
                    if s >= K: continue
                hp[i, s, 0] = x + u * best; hp[i, s, 1] = y + v * best; hp[i, s, 2] = z + r * best; htri[i, s] = bt; hins[i, s] = bi; hu[i, s, 0] = u; hu[i, s, 1] = v; hu[i, s, 2] = r
        n_[i] = k

@njit(parallel=True, **J)
def _touch(pcs, pinst, vs, ve, V, R, K, cap, T, tc, order, nlo, nhi, left, cnt, noff, tlo, thi, tleft, tcnt, tord, M, IM, isc, base, tmesh, skip, out):
    """pieces within R of the corners of each piece -> out (n, K) ids"""
    for i in prange(len(pcs)):
        o = pcs[i]; B = M[pinst[i]]; n0 = vs[i]; m = ve[i] - n0; step = max(1, m // cap); st = np.empty(64, np.int64); s2 = np.empty(64, np.int64); k = 0; r = R[i]; r2 = r * r
        for g in range(0, m, step):
            if k >= K: break                                                  # enough neighbours known
            w0, w1, w2 = V[n0 + g, 0], V[n0 + g, 1], V[n0 + g, 2]; px = B[0, 0] * w0 + B[0, 1] * w1 + B[0, 2] * w2 + B[0, 3]; py = B[1, 0] * w0 + B[1, 1] * w1 + B[1, 2] * w2 + B[1, 3]; pz = B[2, 0] * w0 + B[2, 1] * w1 + B[2, 2] * w2 + B[2, 3]
            st[0] = 0; sp = 1
            while sp:
                sp -= 1; n = st[sp]
                if px < tlo[n, 0] - r or px > thi[n, 0] + r or py < tlo[n, 1] - r or py > thi[n, 1] + r or pz < tlo[n, 2] - r or pz > thi[n, 2] + r: continue
                if tcnt[n] == 0: st[sp] = tleft[n]; st[sp + 1] = tleft[n] + 1; sp += 2; continue
                for q in range(tleft[n], tleft[n] + tcnt[n]):
                    I = tord[q]
                    if skip[I]: continue
                    A = IM[I]; b0 = base[I]; lr = r * isc[I]; x = A[0, 0] * px + A[0, 1] * py + A[0, 2] * pz + A[0, 3]; y = A[1, 0] * px + A[1, 1] * py + A[1, 2] * pz + A[1, 3]; z = A[2, 0] * px + A[2, 1] * py + A[2, 2] * pz + A[2, 3]; ir2 = (lr * lr); s2[0] = noff[tmesh[I]]; s = 1
                    while s:
                        s -= 1; v = s2[s]
                        if x < nlo[v, 0] - lr or x > nhi[v, 0] + lr or y < nlo[v, 1] - lr or y > nhi[v, 1] + lr or z < nlo[v, 2] - lr or z > nhi[v, 2] + lr: continue
                        if cnt[v] == 0: s2[s] = left[v]; s2[s + 1] = left[v] + 1; s += 2; continue
                        for u in range(left[v], left[v] + cnt[v]):
                            t = order[u]; pc = b0 + tc[t]
                            if pc == o: continue
                            hit = False
                            for j in range(k):
                                if out[i, j] == pc: hit = True; break
                            if hit or k >= K: continue
                            w = T[t]
                            if _pt_tri(x, y, z, w[0], w[1], w[2], w[3], w[4], w[5], w[6], w[7], w[8]) <= ir2: out[i, k] = pc; k += 1

class Tree:
    """T (nt,9) local corners of all meshes, off mesh->first triangle, tc piece-in-mesh of each triangle, M (ni,3,4) local->film metres, tmesh instance->mesh, base first piece number of each instance"""
    def __init__(s, T, off, tc, M, tmesh, base):
        s.T, s.off, s.tc, s.tmesh, s.base = T, off.astype(np.int64), tc.astype(np.int32), tmesh.astype(np.int32), base.astype(np.int64); nt = len(T)
        s.nlo = np.zeros((2 * nt + 2, 3), F); s.nhi = np.zeros((2 * nt + 2, 3), F); s.left = np.zeros(2 * nt + 2, np.int32); s.cnt = np.zeros(2 * nt + 2, np.uint8); s.order = np.arange(nt, dtype=np.int32); s.noff = 2 * s.off[:-1]
        _blas(T, s.off, s.nlo, s.nhi, s.left, s.cnt, s.order); s.place(M)
    def place(s, M):
        s.M = M.astype(np.float64); ni = len(M); L = np.zeros((ni, 4, 4)); L[:, :3] = s.M; L[:, 3, 3] = 1; s.IM = np.linalg.inv(L)[:, :3]; s.isc = np.linalg.norm(s.IM[:, :, :3], axis=(1, 2), ord=2) * 1.0001
        a, b = s.nlo[s.noff[s.tmesh]].astype(float), s.nhi[s.noff[s.tmesh]].astype(float); c, h = (a + b) / 2, (b - a) / 2; w = np.einsum("nij,nj->ni", s.M[:, :, :3], c) + s.M[:, :, 3]; e = np.einsum("nij,nj->ni", abs(s.M[:, :, :3]), h) + 1e-5
        s.ilo, s.ihi = (w - e).astype(F), (w + e).astype(F); s.tlo = np.zeros((2 * ni + 2, 3), F); s.thi = np.zeros((2 * ni + 2, 3), F); s.tleft = np.zeros(2 * ni + 2, np.int32); s.tcnt = np.zeros(2 * ni + 2, np.uint8); s.tord = np.arange(ni, dtype=np.int32)
        _build(w.astype(F), s.ilo, s.ihi, s.tord, 0, ni, s.tlo, s.thi, s.tleft, s.tcnt, 0); s.skip = np.zeros(ni, np.uint8)
    def near(s, P, r, own=None, K=6, grp=None, nrm=None, cosmin=.9995, skip=None, same=False):
        n = len(P); out = np.full((n, K), -1, np.int64); dist = np.full((n, K), np.inf, F); own = np.full(n, -1, np.int64) if own is None else own.astype(np.int64); grp = np.zeros(1, np.int64) - 1 if grp is None else grp.astype(np.int64)
        if len(grp) == 1: grp = np.broadcast_to(grp, (int(s.base[-1]) + 10 ** 7,)).copy() if False else -np.ones(s.np, np.int64)
        _near(P.astype(np.float64), own, grp, np.broadcast_to(np.asarray(r, np.float64), (n,)).copy(), K, 0 if nrm is None else 2 if same else 1, np.zeros((1, 3)) if nrm is None else nrm.astype(np.float64), cosmin, s.T, s.tc, s.order, s.nlo, s.nhi, s.left, s.cnt, s.noff, s.tlo, s.thi, s.tleft, s.tcnt, s.tord, s.M, s.IM, s.isc, s.base, s.tmesh, s.skip if skip is None else skip.astype(np.uint8), out, dist)
        return out, dist
    def ray(s, O, D, tmax=1e9, own=None, skip=None):
        n = len(O); tt = np.empty(n); tri = np.empty(n, np.int64); ins = np.empty(n, np.int64); own = np.full(n, -1, np.int64) if own is None else own.astype(np.int64)
        _ray(O.astype(np.float64), D.astype(np.float64), np.broadcast_to(np.asarray(tmax, np.float64), (n,)).copy(), own, s.T, s.tc, s.order, s.nlo, s.nhi, s.left, s.cnt, s.noff, s.tlo, s.thi, s.tleft, s.tcnt, s.tord, s.M, s.IM, s.base, s.tmesh, s.skip if skip is None else skip.astype(np.uint8), tt, tri, ins)
        return tt, tri, ins
    def _a(s, iso=False): return (s.T, s.tc, s.order, s.nlo, s.nhi, s.left, s.cnt, s.noff, s.tlo, s.thi, s.tleft, s.tcnt, s.tord, s.M, s.IM) + ((s.isc,) if iso else ()) + (s.base, s.tmesh)
    def touch(s, pcs, pinst, vs, ve, V, R, K=24, cap=4000, skip=None):
        out = np.full((len(pcs), K), -1, np.int32); _touch(pcs.astype(np.int64), pinst.astype(np.int64), vs.astype(np.int64), ve.astype(np.int64), V, np.broadcast_to(np.asarray(R, float), (len(pcs),)).copy(), K, cap, *s._a(True), s.skip if skip is None else skip.astype(np.uint8), out); return out
    def edges(s, pcs, pinst, ts, te, to, plo, phi, same, K=32, minlen=.002, skip=None):
        n = len(pcs); n_ = np.zeros(n, np.int64); hp = np.zeros((n, K, 3), F); ht = np.zeros((n, K), np.int32); hi = np.zeros((n, K), np.int32); hu = np.zeros((n, K, 3), F)
        _edges(pcs.astype(np.int64), pinst.astype(np.int64), ts.astype(np.int64), te.astype(np.int64), to.astype(np.int64), plo.astype(np.float64), phi.astype(np.float64), same.astype(np.uint8), K, minlen, s.T, s.tc, s.order, s.nlo, s.nhi, s.left, s.cnt, s.noff, s.tlo, s.thi, s.tleft, s.tcnt, s.tord, s.ilo, s.ihi, s.M, s.IM, s.base, s.tmesh, s.skip if skip is None else skip.astype(np.uint8), n_, hp, ht, hi, hu)
        i, k = np.nonzero(np.arange(K)[None] < n_[:, None]); return pcs[i], hp[i, k].astype(float), ht[i, k].astype(np.int64), hi[i, k].astype(np.int64), hu[i, k].astype(float)
    def corners(s, tri, ins): return np.einsum("nij,nkj->nki", s.M[ins][:, :, :3], s.T[tri].reshape(-1, 3, 3).astype(np.float64)) + s.M[ins][:, None, :, 3]
