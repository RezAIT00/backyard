"""the old sedan (9e8f92). look "blue": Main Street, powder blue under dust, cream roof, a knock in the rear door that was never mended, one wheel cover lost. look "sage": the car in the drive of S5, sage green, sound, all covers on"""
from carkit import *
WH0 = [(sx * .775, y) for sx in (-1, 1) for y in (-1.665, 1.32)]
YS = np.array([-1.0125, -1.02, -1.035, -1.05, -1.07, -1.09, -1.11, -1.13, -1.17, -1.185, -1.20])[::-1]; LIP = np.array([.7025, .6995, .6955, .6915, .6895, .6875, .6865, .6855, .6855, .6865, .6875])[::-1]
YC = np.array([-1.010, -1.025, -1.035, -1.045, -1.055, -1.065, -1.125, -1.145, -1.165, -1.175, -1.185, -1.195, -1.205])[::-1]; CREST = np.array([.0095, .0095, .0115, .0135, .0148, .0155, .0152, .0138, .0122, .0112, .0098, .0085, .0075])[::-1]
def leaded(s, sx):
    """cowl and wing of this model meet in a groove 15 mm wide and 4 mm deep with a black edge (HOME 38). On a real car of that age the joint is leaded and painted over. A smooth curve from the lip of the cowl to the crest of the wing, it leaves both with their own slope and their own normals"""
    nm = list(s.m.keys); lo, hi = np.array([.640, -1.235, 1.00]), np.array([.765, -.985, 1.14])
    def tris():
        T, TN = [], []
        for P, n, uv, c, k in s.m.q + s.m.t:
            j = k == nm.index("carpaint"); P, n = P[j] * [sx, 1, 1], n[j] * [sx, 1, 1]
            for ix in ([0, 1, 2], [0, 2, 3])[:P.shape[1] - 2]: T.append(P[:, ix]); TN.append(n[:, ix])
        T, TN = np.concatenate(T), np.concatenate(TN); j = ((T.max(1) > lo) & (T.min(1) < hi)).all(1); T, TN = T[j], TN[j]; a, b, c = T[:, 0], T[:, 1], T[:, 2]; D = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1]); g = np.abs(D) > 1e-11; a, b, c, D, TN = a[g], b[g], c[g], D[g], TN[g]; return a, b, c, D, TN
    a, b, c, D, TN = tris()
    def top(x, y, normal=False):
        x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); X, Y = x.ravel()[:, None], y.ravel()[:, None]
        u = ((X - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (Y - a[:, 1])) / D; v = ((b[:, 0] - a[:, 0]) * (Y - a[:, 1]) - (X - a[:, 0]) * (b[:, 1] - a[:, 1])) / D
        z = np.where((u > -1e-6) & (v > -1e-6) & (u + v < 1 + 1e-6), a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]), -9.)
        if not normal: return z.max(1).reshape(x.shape)
        i = z.argmax(1); r = np.arange(len(i)); u, v = u[r, i][:, None], v[r, i][:, None]; return nrm(TN[i, 0] * (1 - u - v) + TN[i, 1] * u + TN[i, 2] * v).reshape(x.shape + (3,))
    y = np.linspace(-1.0100, -1.1965, 77); Y = y[:, None]; sm_ = lambda q: np.convolve(np.pad(q, 3, "edge"), np.ones(7) / 7, "valid"); g = sm_(np.interp(y, YS, LIP)) - (.002 if sx < 0 else 0)
    o0 = -.0045 - .0055 * ss(-1.040, -1.024, y) - (.0035 * ss(-1.075, -1.055, y) * ss(-1.020, -1.034, y) if sx < 0 else 0); o1 = sm_(np.interp(y, YC, CREST)) + .0060; t = np.linspace(0, 1, 23); L = (o1 - o0)[:, None]; x = (g + o0)[:, None] + L * t; e = .007
    z0, z1 = top(x[:, 0], y), top(x[:, -1], y); m0, m1 = sm_((z0 - top(x[:, 0] - e, y)) / e)[:, None] * L, sm_((top(x[:, -1] + e, y) - z1) / e)[:, None] * L; z0, z1 = z0[:, None], z1[:, None]
    her = lambda t, z0, z1, m0, m1: (2 * t ** 3 - 3 * t ** 2 + 1) * z0 + (t ** 3 - 2 * t ** 2 + t) * m0 + (3 * t ** 2 - 2 * t ** 3) * z1 + (t ** 3 - t ** 2) * m1; H = her(t, z0, z1, m0, m1); at = lambda q, y_: np.interp(-y_, -y, np.ravel(q)); sunk = 0
    for P, n, uv, c_, k in s.m.q + s.m.t:                                            # splinters of the old lip that stand up through the new skin go under it
        y_ = P[..., 1]; r = (P[..., 0] * sx - at(g + o0, y_)) / at(o1 - o0, y_); h = her(r, *(at(q, y_) for q in (z0, z1, m0, m1))); j = (k == nm.index("carpaint"))[:, None] & (r > .10) & (r < .92) & (y_ < -1.019) & (y_ > -1.196) & (P[..., 2] > h - .0004) & (P[..., 2] < h + .006); P[..., 2][j] = h[j] - .0009; sunk += j.sum()
    a, b, c, D, TN = tris(); f = top(x, Y); lift = np.maximum(f - H, 0); z = np.maximum(H, f); hold = ss(-1.0100, -1.0150, Y)
    for i in range(14): k = np.pad(z, 1, "edge"); k = (k[1:-1, :-2] + k[1:-1, 2:] + k[:-2, 1:-1] + k[2:, 1:-1] + 2 * z) / 6; k[:, (0, -1)] = z[:, (0, -1)]; k[0] = z[0]; z = np.maximum(k, f)                # what is left of the groove at the rear end is filled, never cut
    k = ss(-1.1840, -1.1950, Y) * ss(.50, .72, t); z = z * (1 - k) + f * k + .00012                                          # at the bonnet the skin runs out on the wing
    P = np.stack([x * sx, np.broadcast_to(Y, x.shape), z], -1); N = nrm(np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1))); N *= np.sign(N[..., 2:]); B = top(x, Y, True) * [sx, 1, 1]; w = (ss(0, .22, t) * ss(1, .78, t) * hold)[..., None]; N = nrm(B * (1 - w) + N * w); P[:, (0, -1), 2] -= .0002; P[0, :, 2] -= .0004
    side = lambda i, d: np.stack([P[:, i, 0] + d * sx, P[:, i, 1], top(P[:, i, 0] * sx + d, y) - .0014], -1)[:, None]; P = np.concatenate([side(0, -.0016), P, side(-1, .0016)], 1); N = np.concatenate([N[:, :1], N, N[:, -1:]], 1)      # both edges dive under the body, no slit is left
    q = lambda V: np.stack([V[:-1, :-1], V[1:, :-1], V[1:, 1:], V[:-1, 1:]], 2).reshape(-1, 4, 3); p, n = q(P), q(N); s.m.quads(p, "carpaint", s.col(p, n, None, None), n, boxuv(p, n), out=(0, 0, 1))
    e = P[-1, 1:-1]; e = e[(z - f)[-1] > .0006]; h = e - [0, 0, .014]; s.m.quads(np.stack([e[:-1], e[1:], h[1:], h[:-1]], 1), "carpaint", s.PAINT * .30, out=(0, -1, 0)); print("leaded seam", sx, "body above it mm, along", (lift.max(1) * 1000)[::8].round(2), "across", (lift.max(0) * 1000)[::2].round(2), "fill mm", ((z - f) * 1000).max().round(1), "missing", int((f < .5).sum()), "sunk", sunk)
def make(text=None, dz=None, kind="blue"):
    PT = GC.parts(ROOT + "/assets/other/objaverse/9e8f92a215784f3d8aaaaeab1bef54c4.glb", 4.95, 90, ("rooflight", "Numberplate", "Engine")); R = .337; WH = WH0; blue, cream = (np.array([.130, .215, .270]), np.array([.55, .53, .45])) if kind == "blue" else (np.array([.115, .185, .150]), np.array([.60, .575, .48])); im = tex("car_sedan60_0")
    s = Car(23 if kind == "blue" else 31, WH, R, blue, two=lambda p, n: np.where(((p[..., 2] > 1.445) & (np.abs(p[..., 1]) < 2))[..., None], cream, blue), dust=1.15 if kind == "blue" else 1., mud=1., rust=1. if kind == "blue" else .8, arch=.385, wave=.005)
    s.dz = np.zeros(4) if dz is None else dz; s.beltz = 1.0
    s.dents = [((-.86, .62, .70), (1, 0, 0), ((0, 1, .10), (0, -.10, 1)), (.30, .085), .040, 1.), ((-.86, .40, .735), (1, 0, 0), ((0, 1, .16), (0, -.16, 1)), (.24, .016), .013, 1.), ((-.86, .82, .655), (1, 0, 0), ((0, 1, -.30), (0, .30, 1)), (.13, .014), .008, 1.), ((-.80, -2.02, .72), (1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.10, .05), .008, 1.)]
    s.fine = [((-1.1, .08, .50), (-.70, 1.02, .90), .012), ((-1.1, .10, .655), (-.70, .90, .80), .0036)]
    if kind != "blue": s.dents, s.fine = [((.86, -.55, .66), (-1, 0, 0), ((0, 1, 0), (0, 0, 1)), (.09, .05), .004, 1.)], []
    def scar(p):                                                                     # bare primer and rust where the paint cracked along the crease
        y, z = p[..., 1], p[..., 2]; d = z - .735 - .16 * (y - .40); on = (p[..., 0] < -.6) * ss(.10, .16, y) * ss(.86, .78, y); w = fbm(np.stack([y * 5, d * 210, 0 * y], -1).reshape(-1, 3), 3, 41).reshape(y.shape); v = fbm(np.stack([y * 38, d * 70, 0 * y], -1).reshape(-1, 3), 3, 43).reshape(y.shape); lines = on * ss(.036, .016, np.abs(d)) * ss(.565, .60, w); core = on * ss(.012, .004, np.abs(d) + .010 * (v - .5)) * ss(.42, .50, v); return np.maximum(lines, core), np.maximum(core * ss(.50, .56, v), on * ss(.022, .008, np.abs(d)) * ss(.64, .68, v)) * .95
    if kind == "blue": s.chips.append(scar)
    for name, mat, P, N, UV, I in PT:
        if name.startswith(("Hood_inner", "Trunkdoor_inner")):                       # maker's emblem on bonnet and boot: gone
            bad = [k for k in GC.loose(P, I) if np.ptp(P[I[k]].reshape(-1, 3), axis=0).max() < .18 and abs(P[I[k]][..., 0].mean()) < .03]; I = np.delete(I, np.concatenate(bad), 0) if bad else I
        if name.startswith("Bottom"):                                                # old window rubber (new one from seal())
            old = [c for c in comps(P[I]) if P[I[c]][..., 2].min() > 1.03 and abs(P[I[c]][..., 0].mean()) < .05 and len(c) < 260]; I = np.delete(I, np.concatenate(old), 0); print("old seals", len(old))
        if name.startswith("Interior"): g_ = P[I].mean(1); I = I[~((np.abs(g_[:, 0]) > .55) & (np.abs(g_[:, 1] - .93) < .10) & (g_[:, 2] > 1.42))]        # a corner of the lining came out beside the rear door
        p, n, u = P[I], N[I], UV[I]
        if not len(p) or "RIMSTOCK" in mat: continue
        if "bodycolour" in mat and name.startswith("Body"):                          # the line between the two colours is masked and sharp
            for sg, c_ in ((1, cream), (-1, blue)): q = clip(p, n, u, sg * (p[..., 2] - 1.445)); s.paint(*q, base=c_, bare=lambda e: np.abs(e[:, 2] - 1.445) < .002)
        elif "bodycolour" in mat: s.paint(p, n, u, panel=0. if name.startswith(("Trunk", "Hood")) else .0034)
        elif "GLASS_CLEAN" in mat:
            s.glass(p, n, u, "Windshield" in name)
            if "Windshield" in name: rubber = s.seal(p, n)
            if "Rear" in name: [s.seal(p[c], n[c]) for c in comps(p) if np.ptp(p[c][..., 0]) > .8]
        elif "INTERIOR" in mat:
            p, n, u = GC.tess(p, n, u, .011, .95) if name.startswith("Steering") else GC.tess(p, GC.crease(p, 38), u, .08, 0.)
            s.m.quads(p, "carseat", ((.36, .40, .47) if kind == "blue" else (.40, .38, .32)) if "Seats" in name else ((.42, .47, .50) if kind == "blue" else (.36, .41, .36)) if "Doorcard" in name else (.40, .40, .42), n, u)
        elif "LIGHT_GLASS" in mat:
            g_ = p.mean(1); k = ~((g_[:, 1] < -2.25) & (np.min([np.hypot(g_[:, 0] - q, g_[:, 2] - .928) for q in (-.7545, -.5945, .5945, .7545)], 0) < .078)); p, n, u = p[k], n[k], u[k]
            for c in comps(p):                                                     # small round lamps: in their rings
                if np.ptp(p[c].reshape(-1, 3), axis=0).max() < .1 and p[c][..., 1].mean() < -1.8: p[c] = p[c] + [0, .0056, 0]
            for c in comps(p): q, m_, w = GC.tess(p[c], n[c], u[c], .009, .95); s.m.quads(roundout(p[c], q) if np.ptp(p[c].reshape(-1, 3), axis=0).max() < .2 else q, "lamp", (.86, .83, .78), m_, w)
        else:
            cu = u.mean(1); b = look(im["base"], cu)[:, :3].mean(1); o = look(im["orm"], cu); chrome = (o[:, 2] > .6) & (o[:, 1] < .5) & (b > .45) & ~np.isin(name.split("_")[0], ["Suspension", "Exhaust"])
            if chrome.any():
                p = p.copy(); ic = np.nonzero(chrome)[0]
                small = np.zeros(len(p), bool); grip = np.zeros(len(p), bool)
                for c in comps(p[chrome]):                                          # rings of the rear lamps: on the skin
                    e = p[ic[c]].reshape(-1, 3); z = np.ptp(e, axis=0)
                    small[ic[c]] = z.max() < .20; grip[ic[c]] = z.max() < .34       # door handles stay round
                    if e[:, 1].mean() > 1.9 and .11 < z[0] < .17 and .11 < z[2] < .17: p[ic[c]] = p[ic[c]] - [0, .0040, 0]
                for k, L_, hard in ((chrome & ~grip, .026, name.startswith(("Door_inner", "Bottom"))), (grip & ~small, .012, False), (small, .009, False)):              # window frames and strips: flat faces, sharp edges
                    if k.any(): s.solid(p[k], GC.crease(p[k], 32) if hard else n[k], u[k], "carchrome", (.86, .84, .80), L_)
            if (~chrome).any(): s.solid(p[~chrome], n[~chrome], u[~chrome], "under", (.95, .95, .95), .07, uv="own")
    s.ends(); s.axle(); [s.roundhead(lx, -2.386, .928) for lx in (-.7545, -.5945, .5945, .7545)]
    for i, (wx, wy) in enumerate(WH): s.wheel(i, W=.185, rim=.186, style="bare" if (wx < 0 and wy > 0 and kind == "blue") else "full", steer=((-.13 if kind == "blue" else .04) if wy < 0 else 0), paint=(.05, .05, .05), white=.013)
    for sx in (-1, 1): leaded(s, sx)
    s.wipers(rubber, [(-.44, -.02, -.30), (.10, .52, .24)]); s.aerial(.66, -1.30)
    for back, y, z, be in ((0, -2.492, .405, .10), (1, 2.352, .58, 0)): s.plate(text, y, z, back, be, "RB2 0935" if kind == "blue" else "RB4 1186", "SPRINGTIME")
    if kind != "blue":
        cw = s.TP[(s.TP[:, 1] > -1.20) & (s.TP[:, 1] < -1.02) & (np.abs(s.TP[:, 0]) < .62)]
        if len(cw): s.lay(cw[s.r.integers(0, len(cw), 26)], (.025, .05), .4)
    s.leaves(14); s.tuck(); return s
