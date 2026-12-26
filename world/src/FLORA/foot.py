"""foot.py    everything a planting needs to stand on the ground the game REALLY has (groundmap.py measures it: ground_HOME.npz, ground_STORE.npz). scatter.save() calls stand(P):
1. grass squares: no two plantings on one spot (ORDER decides who keeps it), nothing on paving, walls, cars. A square that is only partly free is cut into smaller ones.
2. every plant is moved to the real height below its foot and leaned with the real slope (squares), small plants on paving go (not the joint weeds, not fallen leaves).
P.fixed = [(x, y, r), ...] : leave alone what stands there (tree pit). Outside the measured patches only rule 1 works."""
import os, re, glob, json, math, numpy as np
OUT = "C:/Backyard/assets/flora/out"
SOIL = re.compile(r"WORLD_ground|^LAWN_|soil|_beds?(_|$)|^HH_bed|PLANTS_chips|TREES_fallen|verge|_ground|mulch", re.I)
OPEN = re.compile(r"WORLD_ground|verge", re.I)
ORDER = ["FL_HERO_HOME", "FL_HERO_STORE", "FL_FRONT", "FL_STREET", "FL_TOWN", "FL_CREEKP", "FL_CREEK", "FL_WORLD", "FL_WFIELD", "HS_FAR"]
SIZE = lambda m: 0. if "rim" in m or "clov" in m else 2. if m.startswith("G_meadow") else .5 if m.startswith(("G_mown_h", "G_edge")) else .25 if "_q" in m else 1.
SMALL = lambda m: ["G_mown_hd0", "G_mown_hd2"] if m.startswith("G_mown_dry") else ["G_mown_h0", "G_mown_h1"] if SIZE(m) == 1. and "mown" in m else ["G_mown_q0", "G_mown_q1"] if "mown" in m else ["G_wild_a", "G_wild_b", "G_wild_c", "G_wild_d"] if m.startswith("G_meadow") else ["G_edge_a", "G_edge_b"] if m.startswith("G_wild_") and "_q" not in m else ["G_wild_q0", "G_wild_q1"]
class Ground:
    def __init__(s):
        s.M = []
        for f in sorted(glob.glob(OUT + "/ground_*.npz")):
            q = np.load(f); ok = np.array([bool(SOIL.search(str(n))) for n in q["names"]] + [False]); s.M.append((float(q["x0"]), float(q["y0"]), float(q["st"]), q["z"], ok[q["n"]], q["n"], [str(n) for n in q["names"]]))
    def at(s, x, y):
        """height (nan = not measured), soil yes/no"""
        x, y = np.asarray(x, float), np.asarray(y, float); z = np.full(x.shape, np.nan); so = np.ones(x.shape, bool)
        for x0, y0, st, Z, S, N, _ in s.M:
            i, j = np.round((x - x0) / st).astype(int), np.round((y - y0) / st).astype(int); k = (i >= 0) & (j >= 0) & (i < Z.shape[1]) & (j < Z.shape[0]); z[k] = Z[j[k], i[k]]; so[k] = S[j[k], i[k]] | np.isnan(Z[j[k], i[k]])
        return z, so
    def inside(s, x, y):
        o = np.zeros(np.shape(x), bool)
        for x0, y0, st, Z, *_ in s.M: o |= (x > x0 + .1) & (y > y0 + .1) & (x < x0 + st * Z.shape[1] - .1) & (y < y0 + st * Z.shape[0] - .1)
        return o
    def name(s, x, y):
        for x0, y0, st, Z, S, N, W in s.M:
            i, j = int(round((x - x0) / st)), int(round((y - y0) / st))
            if 0 <= i < Z.shape[1] and 0 <= j < Z.shape[0]: return W[N[j, i]] if N[j, i] >= 0 else "-"
        return "-"
def inst(f):
    M = np.fromfile(f, "f4").reshape(-1, 4, 4); F = np.diag([1., -1, 1, 1]); M = M.copy(); M[:, :3, 3] /= 100; return F @ M @ F
RC = .125
class Cover:
    """who has grass where, cells of 12.5 cm"""
    def __init__(s, X0, X1, Y0, Y1): s.o = (X0, Y0); s.c = np.zeros((int((Y1 - Y0) / RC), int((X1 - X0) / RC)), bool)
    def cells(s, M, a, fine=1):
        """cells inside squares of size a, (n, k) flat indices"""
        n = max(1, round(a / RC)) * fine; g = (np.arange(n) + .5) / n * a - a / 2; u, v = [q.ravel() for q in np.meshgrid(g, g)]; d = M[:, :2, :2] / np.maximum(np.linalg.norm(M[:, :3, 0], axis=1), 1e-6)[:, None, None]; x, y = M[:, None, 0, 3] + d[:, 0, 0, None] * u + d[:, 0, 1, None] * v, M[:, None, 1, 3] + d[:, 1, 0, None] * u + d[:, 1, 1, None] * v
        i, j = ((x - s.o[0]) / RC).astype(int).clip(0, s.c.shape[1] - 1), ((y - s.o[1]) / RC).astype(int).clip(0, s.c.shape[0] - 1); return j * s.c.shape[1] + i, x, y
def _rot(a, b):
    """rotation that takes unit vectors a to b"""
    v = np.cross(a, b); c = (a * b).sum(1); K = np.zeros((len(a), 3, 3)); K[:, 0, 1], K[:, 0, 2], K[:, 1, 0], K[:, 1, 2], K[:, 2, 0], K[:, 2, 1] = -v[:, 2], v[:, 1], v[:, 2], -v[:, 0], -v[:, 1], v[:, 0]; return np.eye(3) + K + K @ K / (1 + c)[:, None, None]
def stand(P, plan_z, box, size, verbose=True):
    """P.I = {mesh: [matrices]} is changed in place"""
    G = Ground(); fx = np.array(getattr(P, "fixed", []) or np.zeros((0, 3)), float).reshape(-1, 3); rg = np.random.default_rng(P.seed + 900); C = Cover(*box); n0 = {}; log = dict(cut=0, dropped=0, doubled=0, paving=0, moved=0, high=0); mx = []; big = []
    free = lambda M: ~((np.hypot(M[:, 0, 3, None] - fx[:, 0], M[:, 1, 3, None] - fx[:, 1]) < fx[:, 2]).any(1)) if len(fx) else np.ones(len(M), bool)
    I = {m: np.concatenate(q) for m, q in P.I.items() if len(q)}
    # 1. grass squares
    me = ORDER.index(P.name) if P.name in ORDER else -1; claims = ORDER[:me] if me > 0 else []
    for f in claims:
        for q in glob.glob(f"{OUT}/plant/{f}/G_*.inst"):
            m = os.path.basename(q)[:-5]; a = SIZE(m)
            if a: C.c.ravel()[C.cells(inst(q), a)[0].ravel()] = True
    todo = {m: X for m, X in I.items() if m[0] == "G" and SIZE(m)}; out = {}
    for a in (2., 1., .5, .25):
        L = [(m, X) for m, X in todo.items() if SIZE(m) == a]
        for m, X in L:
            todo.pop(m); fr = free(X); f0, x, y = C.cells(X, a); z, so = G.at(x, y); h_ = np.isfinite(z); pz = np.zeros(x.shape); pz[h_] = plan_z(x[h_], y[h_]) if h_.any() else 0; bad = ~so | (np.nan_to_num(z - pz) > .12); keep = np.ones(len(X), bool); cut = np.zeros(len(X), bool); fl = C.c.ravel()
            for i in range(len(X)):
                if not fr[i]: continue
                dbl = fl[f0[i]]; w = (dbl | bad[i]).mean()
                if w <= (.07 if a >= 1 else .13 if a > .25 else .45): fl[f0[i]] = True; continue
                keep[i] = False; cut[i] = a > .25 and w < .98; log["dropped"] += not cut[i]; log["cut"] += cut[i]; log["doubled"] += bool(dbl.mean() > .5); log["paving"] += bool(bad[i].mean() > .5)
            if keep.any(): out.setdefault(m, []).append(X[keep])
            if cut.any():      # four squares of half the size in its place
                Y = X[cut]; N = [q for q in SMALL(m) if q in size]; s = np.linalg.norm(Y[:, :3, 0], axis=1)[:, None]
                for u in (-1, 1):
                    for v in (-1, 1):
                        Z = Y.copy(); Z[:, :3, 3] += Y[:, :3, 0] / s * u * a / 4 + Y[:, :3, 1] / s * v * a / 4; q = rg.integers(0, len(N), len(Z))
                        for j in np.unique(q): todo[N[j]] = np.concatenate([todo[N[j]], Z[q == j]]) if N[j] in todo else Z[q == j]
    # 1b. small gaps between the squares, at slab corners, where something used to stand: every bare piece of open ground under .4 m2 that grass surrounds gets quarter squares (holes.py shows them). Beds are bigger, tree pits are P.fixed
    q_ = {"mown": [m for m in ("G_mown_q0", "G_mown_q1") if m in size], "wild": [m for m in ("G_wild_q0", "G_wild_q1") if m in size]}; own = {k: np.concatenate([X[:, :3, 3] for m, L in out.items() for X in L if k in m] or [np.zeros((0, 3))]) for k in ("mown", "wild")}; n_f = 0
    if len(own["mown"]) + len(own["wild"]):
        from scipy import ndimage as nd; from scipy.spatial import cKDTree
        T = {k: cKDTree(v[:, :2]) for k, v in own.items() if len(v) and q_[k]}; H_, W_ = C.c.shape
        CC = C; C = Cover(*box)      # drawn anew and twice as fine (else every joint of two squares looks like a gap), with the edge strips, for this step only
        for m, X in [(m, X) for m, L in out.items() for X in L] + [(m, X) for m, X in I.items() if "rim" in m] + [(os.path.basename(q)[:-5], inst(q)) for f in claims for q in glob.glob(f"{OUT}/plant/{f}/G_*.inst")]:
            if len(X) and (SIZE(m) or "rim" in m): C.c.ravel()[C.cells(X, SIZE(m) or .40, 3)[0].ravel()] = True
        for x0, y0, st, Z, S, N, NM in G.M:
            i0, i1, j0, j1 = int((x0 - C.o[0]) / RC) + 1, int((x0 + st * Z.shape[1] - C.o[0]) / RC) - 1, int((y0 - C.o[1]) / RC) + 1, int((y0 + st * Z.shape[0] - C.o[1]) / RC) - 1
            if i0 < 0 or j0 < 0 or i1 > W_ or j1 > H_: continue
            gx, gy = np.meshgrid(C.o[0] + (np.arange(i0, i1) + .5) * RC, C.o[1] + (np.arange(j0, j1) + .5) * RC); op = np.array([bool(OPEN.search(n)) for n in NM] + [False]); fr = np.zeros(gx.shape)
            for a_ in (-.04, 0, .04):
                for b_ in (-.04, 0, .04): i, j = np.round((gx + a_ - x0) / st).astype(int), np.round((gy + b_ - y0) / st).astype(int); fr += op[N[j, i]] & np.isfinite(Z[j, i])
            bare = (fr >= 6) & ~C.c[j0:j1, i0:i1]; lab, n = nd.label(bare, np.ones((3, 3))); sz = nd.sum(bare, lab, range(n + 1)); near = nd.binary_dilation(C.c[j0:j1, i0:i1], iterations=3); jj, ii = np.nonzero(bare & (sz[lab] <= 26) & near); o = rg.permutation(len(jj))
            for j, i in zip(jj[o], ii[o]):
                if C.c[j0 + j, i0 + i]: continue
                x, y = gx[j, i], gy[j, i]
                if len(fx) and (np.hypot(fx[:, 0] - x, fx[:, 1] - y) < fx[:, 2] + .1).any(): continue
                d = {k: t.query((x, y))[0] for k, t in T.items()}; k = min(d, key=d.get)
                if d[k] > .95: continue      # somebody else's lawn
                x, y = x + rg.uniform(-.03, .03), y + rg.uniform(-.03, .03); a_ = rg.integers(0, 4) * math.pi / 2; X = np.eye(4, dtype="f4")[None].copy(); s_ = rg.uniform(.75, .92); X[0, :2, :2] = np.array([[math.cos(a_), -math.sin(a_)], [math.sin(a_), math.cos(a_)]]) * s_; X[0, 2, 2] = s_; X[0, :3, 3] = (x, y, plan_z(np.array([x]), np.array([y]))[0] - .004); out.setdefault(q_[k][int(rg.integers(len(q_[k])))], []).append(X); C.c.ravel()[C.cells(X, .25)[0].ravel()] = True; n_f += 1
        C = CC
    log["filled"] = n_f
    for m in [m for m in I if m[0] == "G" and SIZE(m)]: I.pop(m)
    I.update({m: np.concatenate(q) for m, q in out.items()})
    # 2. real height
    for m, X in I.items():
        if m[0] == "K" or not len(X): continue
        if P.name == "FL_JOINT":      # weeds of a joint: the new kerbs and slabs lie up to 10 cm beside the old ones. Go to the nearest spot (30 cm) that has the height the weed was made for, so it stays at the foot of the kerb
            g = np.arange(-12, 13) * .025; U, V = [q.ravel() for q in np.meshgrid(g, g)]; o = np.argsort(np.hypot(U, V)); U, V = U[o], V[o]; z0 = G.at(X[:, 0, 3, None] + U, X[:, 1, 3, None] + V)[0]; hit = np.abs(z0 - X[:, 2, 3, None]) < .02; mv = np.isfinite(z0[:, 0]) & ~hit[:, 0] & hit.any(1); j = hit.argmax(1); X[mv, 0, 3] += U[j[mv]]; X[mv, 1, 3] += V[j[mv]]; gone = np.isfinite(z0[:, 0]) & ~hit.any(1); X = X[~gone]; log["shift"] = log.get("shift", 0) + int(mv.sum()); log["gone"] = log.get("gone", 0) + int(gone.sum())
        if P.name == "FL_JOINT" and m[:2] == "L_" and len(X):      # half a metre long: when an end hangs over the kerb turn it by 90 degrees, else it goes
            e = np.linspace(-.27, .27, 13); dev = lambda c: np.nanmax(np.abs(np.nan_to_num(G.at(X[:, 0, 3, None] + X[:, 0, c, None] * e, X[:, 1, 3, None] + X[:, 1, c, None] * e)[0] - X[:, 2, 3, None])), 1); d0, d1 = dev(0), dev(1); tn = (d0 > .03) & (d1 <= .03); Y = X.copy(); Y[tn, :3, 0], Y[tn, :3, 1] = X[tn, :3, 1], -X[tn, :3, 0]; ok = np.minimum(d0, d1) <= .03; X = Y[ok]; log["ends"] = log.get("ends", 0) + int((~ok).sum()); log["turned"] = log.get("turned", 0) + int(tn.sum())
            if not len(X): I[m] = X; continue
        s = np.linalg.norm(X[:, :3, 0], axis=1); a = SIZE(m) if m[0] == "G" else 0.; k = m[:2]; w = max(size.get(m, [.3, .3])[:2]); r = .42 if a >= 1 else .2 if a else .30 if k == "T_" else min(.24, .28 * w) if k in ("B_", "W_", "F_") else .36 * w if k == "L_" else .3
        if a: r = a * .46
        g = np.linspace(-1, 1, 7); u, v = [q.ravel() for q in np.meshgrid(g, g)]
        if not a: q = u * u + v * v <= 1.05; u, v = u[q], v[q]
        d = X[:, :2, :2] / s[:, None, None]; rr = r * (s if not a else np.ones(len(X))); x, y = X[:, 0, 3, None] + (d[:, 0, 0, None] * u + d[:, 0, 1, None] * v) * rr[:, None], X[:, 1, 3, None] + (d[:, 1, 0, None] * u + d[:, 1, 1, None] * v) * rr[:, None]
        z, so = G.at(x, y); have = np.isfinite(z).mean(1) > .6; fr = free(X); have &= fr
        hole = ~np.isfinite(z).any(1) & G.inside(X[:, 0, 3], X[:, 1, 3]) & fr      # measured, and there is nothing below
        if hole.any(): log["hole"] = log.get("hole", 0) + int(hole.sum()); X = X[~hole]; I[m] = X; z, so, have, fr, x, y, d, s, rr = [q[~hole] for q in (z, so, have, fr, x, y, d, s, rr)]
        if not have.any(): continue
        pz = np.asarray(plan_z(X[:, 0, 3], X[:, 1, 3])); off = X[:, 2, 3] - pz if P.name != "FL_JOINT" else np.zeros(len(X)); off = np.where((off < -.055) | ((k == "L_") & (off < 0)), 0., off); zz = np.where(np.isfinite(z), z, np.nanmedian(np.where(have[:, None], z, 0.), axis=1)[:, None]); med = np.median(zz, 1); keep = np.ones(len(X), bool)
        c0 = G.at(X[:, 0, 3], X[:, 1, 3])[0]; high = (X[:, 2, 3] - med > .16) & (off > .10)      # its own height on purpose: in a pot, on a wall
        if P.name != "FL_JOINT" and k in ("W_", "F_", "G_"): on = (so.mean(1) < .5) & have & ~high & (np.abs(off) < .035 if P.name != "FL_HERO_HOME" else np.abs(off) < .012); keep &= ~on      # with a height of its own it was put there on purpose; log["paving"] += int(on.sum())
        if P.name != "FL_JOINT" and k in ("W_", "F_") or "rim" in m: g_ = np.array([(0, 0), (.03, 0), (-.03, 0), (0, .03), (0, -.03)]); top = np.nanmedian(np.nan_to_num(G.at(X[:, 0, 3, None] + g_[:, 0], X[:, 1, 3, None] + g_[:, 1])[0], nan=-99.), 1); un = have & ~high & (top - np.percentile(zz, 25, axis=1) > .10); keep &= ~un; log["under"] = log.get("under", 0) + int(un.sum())      # below a rail, a step, a bowl
        if P.name == "FL_JOINT": g_ = np.array([(a_, b_) for a_ in (-.05, 0, .05) for b_ in (-.05, 0, .05)]); un = have & (np.abs(np.nanmedian(np.nan_to_num(G.at(X[:, 0, 3, None] + g_[:, 0], X[:, 1, 3, None] + g_[:, 1])[0], nan=-99.), 1) - X[:, 2, 3]) > .05); keep &= ~un; log["under"] = log.get("under", 0) + int(un.sum())
        if k == "L_" and P.name != "FL_JOINT": on = have & ~high & (med - pz > .20); keep &= ~on; log["high"] += int(on.sum())
        go = have & keep & ~high; low = np.percentile(zz, 30 if k in ("T_", "B_", "H_") else 45, axis=1)
        if k in ("W_", "F_"): low = np.nanpercentile(np.where(np.hypot(u, v)[None] * rr[:, None] < .085, zz, np.nan), 10, axis=1)      # where the stem comes out of the ground
        if P.name == "FL_JOINT": c = u * u + v * v < .06; low = np.percentile(zz[:, c], 10, axis=1)      # in the joint, at the foot of the kerb, not on it
        if P.name != "FL_JOINT" and (a or "rim" in m or "clov" in m or k in ("L_", "H_")):      # lies flat: plane through the ground below it
            A = np.stack([np.ones_like(u), u, v], 1); t = np.clip(zz, med[:, None] - .06, med[:, None] + .06); co = t @ np.linalg.pinv(A).T; sl = np.clip(co[:, 1:] / rr[:, None], -.35, .35); step = np.percentile(zz, 88, axis=1) - np.percentile(zz, 12, axis=1) > .045 + .35 * r * bool(a); sl[(k == "H_") | step] = 0
            if k != "H_":
                gx, gy = d[:, 0, 0] * sl[:, 0] + d[:, 0, 1] * sl[:, 1], d[:, 1, 0] * sl[:, 0] + d[:, 1, 1] * sl[:, 1]; nn = np.stack([-gx, -gy, np.ones(len(gx))], 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; o = X[:, :3, 2] / np.linalg.norm(X[:, :3, 2], axis=1)[:, None]; R = _rot(o, nn); X[go, :3, :3] = (R @ X[:, :3, :3])[go]
            low = np.where(k == "H_", low, np.where(step, np.percentile(zz, 15, axis=1), co[:, 0]))      # half on a slab, half beside it: down to the lower ground, nothing hangs over
        dz = low + np.where(off < -.0045, np.minimum(off, 0), -.004) * (np.abs(off) < .12) - X[:, 2, 3]; keep &= ~(go & (k == "G_") & (np.abs(dz) > .15)); go &= keep; mx.append(np.abs(dz[go])); far = np.nonzero(go & keep & (np.abs(dz) > .08))[0]; big += [(m, *X[q, :3, 3].round(2), round(float(dz[q]), 2), G.name(X[q, 0, 3], X[q, 1, 3])) for q in far]; X[go, 2, 3] += dz[go]; log["moved"] += int(go.sum()); I[m] = X[keep]
    P.I.clear(); P.I.update({m: [X] for m, X in I.items() if len(X)}); mx = np.concatenate(mx) if mx else np.zeros(1)
    if verbose and big: print("  moved more than 8 cm:", len(big), [tuple(str(v) for v in b) for b in big[:12]])
    if verbose: print(f"{P.name} on the real ground: {log['moved']} moved, median {np.median(mx) * 100:.1f} cm, most {mx.max() * 100:.1f} cm; squares cut {log['cut']}, gaps filled {log.get('filled', 0)}, dropped {log['dropped']} (doubled {log['doubled']}); off paving {log['paving']}, leaves on walls {log['high']}" + f"; under something {log.get('under', 0)}, over nothing {log.get('hole', 0)}, joint weeds turned {log.get('turned', 0)}, over an edge {log.get('ends', 0)}" + (f"; joint weeds shifted {log['shift']}, no place {log['gone']}" if "shift" in log else ""))
