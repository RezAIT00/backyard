# executed inside geo.py: kerbs with gutter pan, pavement slabs, drive aprons. Real joints, tilted and cracked slabs, chipped kerbs
def grid_mesh(PP, NN, UU, CC, closed=False):
    """PP (n stations, m profile points, 3) -> arrays for write(); normals given per vertex"""
    n, m = PP.shape[:2]; i = np.arange((n - 1) * m).reshape(n - 1, m)[:, :-1].ravel(); q = np.stack([i, i + m, i + m + 1, i + 1], 1); I = np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]); return PP.reshape(-1, 3), I, NN.reshape(-1, 3)[I.ravel()], UU.reshape(-1, 2)[I.ravel()], CC.reshape(-1, 4)[I.ravel()]
def flat_normals(P, I): n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); return n / np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
def smooth_normals(P, I, deg=40):
    fn = flat_normals(P, I); n = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); o = np.stack([np.bincount(I.ravel(), np.repeat(n[:, i], 3), len(P)) for i in range(3)], 1); o /= np.maximum(np.linalg.norm(o, axis=1), 1e-12)[:, None]; c = o[I.ravel()]; f3 = np.repeat(fn, 3, 0); return np.where(((c * f3).sum(1) > math.cos(math.radians(deg)))[:, None], c, f3)
# ---------- kerb and gutter, cast in one piece, 3 m long
PRF = [(-.42, -.30, 0), (-.42, 0, 0), (-.40, .003, 0), (-.20, -.016, 0), (-.05, -.030, 0), (-.012, -.026, .1), (.012, -.006, .25), (.030, .070, .70), (.040, .100, .92), (.056, .1135, .99), (.080, .117, 1), (.140, .115, 1), (.152, .106, .97), (.157, .08, .9), (.157, -.30, 0)]      # out from the kerb line, height over the gutter, share of it that is let down at a drive
SH = [0]
def felt():
    """bitumen felt in the joint between the kerb of a hero patch and the old one (an open black slit before)"""
    for d in HEROES:
        for u in (0, d["L"]):
            for m in (1, -1):
                a, b, c = (np.array(pt(d["key"], d["s0"] + u + w, m * d["hw"])) for w in (-.012, .012, 0)); n = np.array(pt(d["key"], d["s0"] + u, m * (d["hw"] + 1))) - c; zt = float(plan.z(c[:1], c[1:])[0]); lo = float(low(np.array([c[0] + n[0] * .05]), np.array([c[1] + n[1] * .05]))[0]); zg = zt - .115; zp = zt - .115 * (1 - .42 / d["hw"]) ** 1.7; R_ = np.array([(o, (zg + h if i > 2 else zp + (h if i != 1 else -.004)) - lo * sh - .004) for i, (o, h, sh) in enumerate(PRF[1:-1], 1)]); P = np.concatenate([np.c_[q + n * R_[:, :1], R_[:, 1]] for q in (a, b)]); k = len(R_); i = np.arange(k - 1); I = np.concatenate([np.stack([i, i + k, i + k + 1], 1), np.stack([i, i + k + 1, i + 1], 1)]); f = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]])[:, 2] < 0; I[f] = I[f][:, ::-1]; U = np.r_[np.c_[R_.sum(1), np.zeros(k)], np.c_[R_.sum(1), np.full(k, .024)]]; write(f"WORLD_kerb_{950 + SH[0]}", P, I, smooth_normals(P, I), U[I.ravel()], np.ones((len(I) * 3, 4)), np.zeros(len(I), int), ["WP_seal"]); SH[0] += 1
PANP = []
def kerbs():
    k = 0
    for l in ([g for l_ in KERB for g in lines(l_.difference(HERO_ALL))] if HEROES else KERB):
        L = l.length; st = np.arange(0, L, .10 if not QUICK else .5); j = np.arange(rng.uniform(1, 3), L - .1, 3.05); j = j + rng.uniform(-.02, .02, len(j)); pit = np.array([l.project(Point(q[0], q[1])) for q in PITS if l.distance(Point(q[0], q[1])) < .3]); s = np.unique(np.concatenate([st[np.abs(st[:, None] - j[None]).min(1) > .03] if len(j) else st, j - .005, j - .003, j + .003, j + .005, [L]] + [np.array([t - .417, t - .413, t + .413, t + .417]) for t in pit])); s = s[(s >= 0) & (s <= L)]; groove = np.isin(s, np.concatenate([j - .003, j + .003])) if len(j) else np.zeros(len(s), bool)
        q = shapely.line_interpolate_point(l, s); P0 = shapely.get_coordinates(q); a, b = shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(s - .5, 0, L))), shapely.get_coordinates(shapely.line_interpolate_point(l, np.clip(s + .5, 0, L))); d = b - a; d /= np.hypot(d[:, 0], d[:, 1])[:, None]; N0 = np.stack([d[:, 1], -d[:, 0]], 1); seg = np.searchsorted(j, s) if len(j) else np.zeros(len(s), int); ns = seg.max() + 1
        zt = plan.z(P0[:, 0], P0[:, 1]); lo = low(P0[:, 0] + N0[:, 0] * .05, P0[:, 1] + N0[:, 1] * .05); hwid = np.full(len(s), 3.75); far = shapely.distance(REDGE, q); amp = .035 + .080 * ss(.3, 4., far); zg = zt - .115 * amp / .115; zp = zt - amp * (1 - .42 / hwid) ** 1.7
        tilt = rng.normal(0, .0035, ns)[seg] + rng.normal(0, .003, ns)[seg] * np.sin(s); shade = rng.uniform(.80, 1.06, ns)[seg]; warm = rng.uniform(-.03, .03, ns)[seg]; ch = np.clip((np.abs(plan.noise(s * 1., s * 0 + k * 7.7, .23)) - .42) * 3.2, 0, 1) * (plan.noise(s, s * 0 + 3 + k, 2.3) > .05); PP, CC, UU = [], [], []; pl = 0
        for i, (o, h, sh) in enumerate(PRF):
            H_ = (zg + h * (amp / .115) if i > 2 else zp + (h if i != 1 else -.004)) - lo * sh + tilt * (i > 1)
            if i == len(PRF) - 1: H_ = zt - .3
            if i in (3, 4, 5): H_ = np.minimum(H_, zg + .004)
            if 7 <= i <= 10: H_ = H_ - ch * (0, .012, .022, .014)[i - 7]; o = o + ch * (.0, .010, .012, .006)[i - 7]
            H_ = H_ - groove * .012 * (0 < i < len(PRF) - 1); PP.append(np.stack([P0[:, 0] + N0[:, 0] * o, P0[:, 1] + N0[:, 1] * o, H_], 1)); v = shade * (.45 if i in (4, 5) else .62 if i in (3, 6) else .85 if i in (2, 7) else .4 if i in (0, 14) else 1.) * (1 - .55 * groove) * (1 + .10 * plan.noise(s, s * 0 + i * 3.3, .6)); CC.append(np.stack([v * (1 + warm), v, v * (1 - warm * 1.5), np.full(len(s), .25 if 1 <= i <= 6 else .55 if i in (0, 7, 14) else .8)], 1)); pl += 0 if i == 0 else math.hypot(PRF[i][0] - PRF[i - 1][0], PRF[i][1] - PRF[i - 1][1]); UU.append(np.stack([s + seg * 1.37, np.full(len(s), pl)], 1))
        PP, CC, UU = (np.stack(v, 1) for v in (PP, CC, UU)); n = 340; KP, M = 6, len(PRF); inp = np.abs(s[:, None] - pit[None]).min(1) < .415 if len(pit) else np.zeros(len(s), bool)
        for t in pit:                                                         # shaft under a drain: own walls, the texture runs on evenly (see hero/hgeo.py)
            lo_, hi_ = np.where(s < t - .415)[0], np.where(s > t + .415)[0]
            if not len(lo_) or not len(hi_): continue
            PANP.append(PP[(np.abs(s - t) < 1.1)][:, 1:7].reshape(-1, 3)); a, b = lo_[-1], hi_[0]; UV_ = UU.copy(); UV_[..., 0] = s[:, None] + seg[a] * 1.37; dd = np.array([0, .02, .06, .14, .30, .55, .85]); P, I, U, CO, o = [], [], [], [], 0; mid = PP[a:b + 1, 2].mean(0)
            for ix, dr_ in ((np.s_[a:b + 1, KP], (0, -1)), (np.s_[a, :KP + 1], (1, 0)), (np.s_[b, :KP + 1], (-1, 0))):
                top = PP[ix]; q = np.repeat(top[:, None], len(dd), 1).copy(); q[..., 2] -= dd; q = q.reshape(-1, 3); i = np.arange((len(top) - 1) * len(dd)).reshape(-1, len(dd))[:, :-1].ravel(); e = len(dd); g = np.concatenate([np.stack([i, i + e, i + e + 1], 1), np.stack([i, i + e + 1, i + 1], 1)]); fn = np.cross(q[g[:, 1]] - q[g[:, 0]], q[g[:, 2]] - q[g[:, 0]]); f = ((mid - q[g].mean(1))[:, :2] * fn[:, :2]).sum(1) < 0; g[f] = g[f][:, ::-1]; P.append(q); I.append(g + o); o += len(q); U.append((np.repeat(UV_[ix][:, None], e, 1) + dd[None, :, None] * np.array(dr_)).reshape(-1, 2)); CO.append((np.repeat(CC[ix][:, None], e, 1) * np.array([.8, .8, .8, 1])).reshape(-1, 4))
            P, I, U, CO = np.concatenate(P), np.concatenate(I), np.concatenate(U), np.concatenate(CO); write(f"WORLD_kerb_{900 + SH[0]}", P, I, smooth_normals(P, I, 30), U[I.ravel()], CO[I.ravel()], np.zeros(len(I), int), ["WORLD_kerb_concrete"]); SH[0] += 1
        for i0 in range(0, len(s) - 1, n):
            i1 = min(i0 + n + 1, len(s)); P, I, _, U, CO = grid_mesh(PP[i0:i1], PP[i0:i1], UU[i0:i1], CC[i0:i1]); I = I[~(inp[i0:i1][I // M].any(1) & ((I % M).max(1) <= KP))]; I = I[:, ::-1]; CO = np.ones_like(CO); cc = CC[i0:i1].reshape(-1, 4); uc = UU[i0:i1].reshape(-1, 2)[I.ravel()].copy(); si = I // M + i0; uc[:, 0] = s[si].ravel() + np.repeat(seg[si.min(1)], 3) * 1.37; write(f"WORLD_kerb_{k:03d}", P, I, smooth_normals(P, I), uc, cc[I.ravel()], np.zeros(len(I), int), ["WORLD_kerb_concrete"]); k += 1
kerbs(); np.save(H + "/panpts.npy", np.concatenate(PANP) if PANP else np.zeros((0, 3))); felt(); say("kerbs")
# ---------- slabs
CB = C.buffer(.165); shapely.prepare(CB); SL = []                              # (polygon, kind, group, tilt size)
def lay(key, m, s0, s1, cut=None, pitch=1.52, across=1, tag=None, grade=1.):
    s = s0 + rng.uniform(0, .5); a_, b_ = s0, None
    while s < s1 - .3:
        e = min(s1, s + pitch * rng.uniform(.99, 1.01)); 
        if s1 - e < .5: e = s1
        q = np.array([s, e]); f, b = lims(key, q)[1], lims(key, q)[2]
        for i in range(across):
            o0, o1 = f + (b - f) * i / across, f + (b - f) * (i + 1) / across; p = Polygon(np.concatenate([pt(key, q, m * o0), pt(key, q, m * o1)[::-1]]))
            if CB.intersects(p): p = p.difference(CB)
            if cut is not None and cut.intersects(p): p = p.difference(cut)
            for g in (p.geoms if hasattr(p, "geoms") else [p]):
                if g.geom_type == "Polygon" and g.area > .06: SL.append((g, "new" if rng.random() < .05 else "old", f"{tag or key[:4]}{'L' if m > 0 else 'R'}{int(s // 45):02d}", grade))
        s = e
T_ = unary_union([pave("thru", 1), pave("thru", -1)]); M_ = unary_union([pave(MAIN, 1), pave(MAIN, -1)])
for m in (1, -1):
    lay("thru", m, 0, LEN["thru"] - 8, HERO_WALK if HEROES else None, 1.52, 1, "home"); lay("thru", m, LEN["thru"] - 8, LEN["thru"] - 5, M_, 1.5, 1, "home"); lay(MAIN, m, 120, LEN[MAIN], HERO_WALK if HEROES else None, 1.7, 2, "main", .6); lay(SIDE, m, 4.8, LEN[SIDE] - 1, T_, 1.5, 1, "side")
w0, d_ = np.array(plan.at(MAIN, LEN[MAIN])[:2]), plan.at(MAIN, LEN[MAIN])[2]; ex, nx_ = np.array([math.cos(d_), math.sin(d_)]), np.array([-math.sin(d_), math.cos(d_)])
for i in range(10):
    for j in range(2): o0, o1 = -8.7 + 1.74 * i, -8.7 + 1.74 * (i + 1); a0, a1 = 1.7 * j + .02, 1.7 * (j + 1); p = Polygon([w0 + ex * a0 + nx_ * o0, w0 + ex * a1 + nx_ * o0, w0 + ex * a1 + nx_ * o1, w0 + ex * a0 + nx_ * o1]).difference(CB); SL.append((p, "old", "west", .6))
for l in LOWS:                                                                # apron between kerb and pavement
    p0, n = np.array(l["p"]), np.array(l["n"]); t = np.array([-n[1], n[0]]); near_main = plan.dist(LINE[MAIN], *p0)[0] < 6.5
    if near_main or l["what"] != "drive" or in_hero(*(p0 + n * .8)): continue
    h_ = l["hw"]; p = Polygon([p0 + t * (h_ + .55) + n * .1, p0 - t * (h_ + .55) + n * .1, p0 - t * (h_ + .1) + n * 1.4, p0 + t * (h_ + .1) + n * 1.4]).difference(CB).difference(PV); mid = LineString([p0, p0 + n * 1.5]).buffer(.004)
    for g in (lambda q: q.geoms if hasattr(q, "geoms") else [q])(p.difference(mid) if h_ > 1.2 else p): SL.append((g, "new" if rng.random() < .3 else "old", f"apron{int(p0[0] // 60)}_{int(p0[1] // 90)}", .5))
say("slabs", len(SL)); RI = []
_HE = {d["key"]: [(g([f["u"][i] for f in d["flags"] if f["side"] == m]), sg) for m in (1, -1) for g, i, sg in ((min, 0, -1), (max, 1, 1))] for d in HEROES}
for g, kd, grp, gr in SL:
    g = ccw(g.simplify(.004)); parts = [g]; ar = g.area
    if ar > 1.2 and rng.random() < .15 * gr:                                  # a crack through the slab
        c0 = np.array(g.centroid.coords[0]) + rng.normal(0, .16, 2); an_ = rng.uniform(0, math.pi); u = np.array([math.cos(an_), math.sin(an_)]); v = np.array([-u[1], u[0]]); w_ = np.cumsum(rng.normal(0, .035, 15)); ck = LineString([c0 + u * (i - 7) * .22 + v * (w_[i] - w_[7]) for i in range(15)]); d2 = g.difference(ck.buffer(rng.uniform(.0015, .004), cap_style="flat")); parts = [ccw(q) for q in (d2.geoms if hasattr(d2, "geoms") else [d2]) if q.area > .03]
    root = rng.random() < .05 * gr
    base_t = rng.normal(0, .0030 * gr, 2) * (4 if root else 1); h0 = rng.normal(.010, .0025) + (.012 if root else 0); sh = np.clip(rng.normal(.94, .075), .72, 1.12); wm = rng.normal(0, .02)
    for q in parts:
        big = q.area > .25; P2 = resample(np.array(q.exterior.coords)[:-1], .16 if gr >= 1 and not QUICK else .3, True)
        if len(P2) < 3: continue
        for d in HEROES if grp[:4] in ("home", "main") else []:                # where a fine patch ends in the middle of a flag: a proper joint, 13 mm (the two concretes met in a hard line without one). Moved here and not cut out above, so that the dice of all other slabs stay the same
            for u_, sg_ in _HE[d["key"]]: a_, b_ = pt(d["key"], d["s0"] + u_, 0.), pt(d["key"], d["s0"] + u_ + sg_, 0.); t_ = np.array(b_) - np.array(a_); k_ = (np.abs((P2 - a_) @ t_) < .002) & (np.hypot(*(P2 - a_).T) < d["back"] + 1); P2 = P2 + k_[:, None] * t_ * .008
        n = normals(P2, True); wob = np.abs(rng.normal(0, .0016, len(P2))) + (rng.random(len(P2)) < .05) * rng.uniform(0, .010, len(P2)); c0 = np.array(q.centroid.coords[0]); t2 = base_t + rng.normal(0, .003, 2) * (len(parts) > 1); RI.append((P2, n, wob, c0, t2, h0 + rng.normal(0, .003) * (len(parts) > 1), sh, wm, big, kd, grp, rng.uniform(0, 50, 2), rng.integers(0, 4)))
def slab_meshes():
    G_ = {}
    for it in RI:
        P2, n, wob, c0, t2, h0, sh, wm, big, kd, grp, uo, rot = it; m = len(P2); rg = [(.004, -.075, .30), (.004, -.007, .50), (.008, -.0015, .66), (.014, 0., .72), (.075 if big else .03, 0., 1.)]; Q, H2, Co = [], [], []
        for a, h, cl in rg: Q.append(P2 - n * (a + wob[:, None] * (a < .02))); H2.append(np.full(m, h + h0) - wob * .4 * (h == 0) * (a < .02)); Co.append(np.full(m, cl * sh))
        Q.append(c0[None]); H2.append(np.array([h0])); Co.append(np.array([sh * 1.02])); Q, H2, Co = np.concatenate(Q), np.concatenate(H2), np.concatenate(Co); H2 = H2 + ((Q - c0) @ t2)
        i = np.arange(m); j = (i + 1) % m; T = []
        for r in range(4): b = r * m; T += [np.stack([b + i, b + j, b + m + j], 1), np.stack([b + i, b + m + j, b + m + i], 1)]
        T.append(np.stack([4 * m + i, 4 * m + j, np.full(m, 5 * m)], 1)); T = np.concatenate(T); q = (Q - c0) @ np.array([[[1, 0], [0, 1]], [[0, 1], [-1, 0]], [[-1, 0], [0, -1]], [[0, -1], [1, 0]]][rot]).T + uo; q[:m, 1] += .07
        G_.setdefault(grp, []).append((Q, H2, Co, T, q, wm, kd))
    for grp, L in sorted(G_.items()):
        Q = np.concatenate([l[0] for l in L]); zz = plan.z(Q[:, 0], Q[:, 1]) - low(Q[:, 0], Q[:, 1]) + np.concatenate([l[1] for l in L]); off = np.cumsum([0] + [len(l[0]) for l in L]); I = np.concatenate([l[3] + o for l, o in zip(L, off)]); Co = np.concatenate([np.stack([l[2] * (1 + l[5]), l[2], l[2] * (1 - 1.6 * l[5]), np.clip(l[2] * 1.35 - .35 + .1 * l[5] * 10, 0, 1)], 1) for l in L]); Co[:, :3] *= (1 + .10 * plan.noise(Q[:, 0], Q[:, 1], .8) + .10 * plan.noise(Q[:, 0], Q[:, 1], 5.))[:, None]; U = np.concatenate([l[4] for l in L]); S = np.concatenate([np.full(len(l[3]), int(l[6] == "new")) for l in L]); A = np.concatenate([Q, zz[:, None]], 1)
        for c_ in range(0, len(I), 19000):
            ii = I[c_:c_ + 19000]; u, inv = np.unique(ii, return_inverse=True); inv = inv.reshape(-1, 3); s_ = S[c_:c_ + 19000]; us = np.unique(s_); mp = np.zeros(2, int); mp[us] = np.arange(len(us)); write(f"WORLD_slab_{grp}_{c_ // 19000}", A[u], inv, smooth_normals(A[u], inv, 30), U[ii.ravel()], Co[ii.ravel()], mp[s_], [("WORLD_slab_old", "WORLD_slab_new")[i] for i in us])
slab_meshes(); say("slab meshes")

# ---------- places where weeds, moss and grass grow: joints between slabs, pavement edges, kerb backs, pole feet -> world/weeds.json for FLORA
WD = []
for g, kd, grp, gr in SL:
    if grp[:4] == "main" and rng.random() < .5: continue
    c = np.array(g.exterior.coords); l = np.hypot(*np.diff(c, axis=0).T); n = rng.poisson(l.sum() * (.55 if grp[:4] != "main" else .25)); t = rng.uniform(0, l.sum(), n); cs = np.concatenate([[0], np.cumsum(l)]); WD += [(np.interp(a, cs, c[:, 0]), np.interp(a, cs, c[:, 1]), "joint") for a in t]
for l in KERB: n = int(l.length * .9); q = shapely.get_coordinates(shapely.line_interpolate_point(l.offset_curve(-.165), rng.uniform(0, l.length, n))); WD += [(a, b, "kerb") for a, b in q]
WD = [w for w in WD if float(plan.dist(plan.LOOP, w[0], w[1])[0]) < 45] if len(WD) < 3000 else [w for w, d in zip(WD, plan.dist(plan.LOOP, np.array([w[0] for w in WD]), np.array([w[1] for w in WD]))[0]) if d < 45]
WD = [w for w in WD if not in_hero(w[0], w[1])]; sys.path.insert(0, H + "/hero"); import weeds; HW_ = [q for d in HEROES for q in weeds.points(d, pt, np.random.default_rng(6), np)]
wx, wy = np.array([w[0] for w in WD]), np.array([w[1] for w in WD]); wz = plan.z(wx, wy) - low(wx, wy); st_ = np.clip(.5 + .8 * plan.noise(wx, wy, 9.) + .4 * plan.noise(wx, wy, 2.) + rng.normal(0, .15, len(wx)), 0, 1); k_ = st_ > .42
W2 = [[round(x, 3), round(y, 3), round(float(plan.surface(x, y)) + .003 if k == "crack" else float(plan.z(np.array([x]), np.array([y]))[0] - low(np.array([x]), np.array([y]))[0]) - (.142 if inside(C, np.array([x]), np.array([y]))[0] else 0), 3), round(s, 2), "joint" if k == "crack" else k] for x, y, k, s in HW_]; say("hero weed points", len(W2))
json.dump([[round(float(a), 3), round(float(b), 3), round(float(c), 3), round(float(s_), 2), w[2]] for a, b, c, s_, w, ok in zip(wx, wy, wz, st_, WD, k_) if ok] + W2, open(ROOT + "/world/weeds.json", "w")); say("weed points", int(k_.sum()))
