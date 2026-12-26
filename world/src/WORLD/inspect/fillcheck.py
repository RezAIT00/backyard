"""fillcheck.py: does the new cement strip before the STORE shop fronts come up through a shop floor? (run before the import)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C
Z = np.load(load.ROOT + "/world/src/WORLD/hero/geo_STORE.npz"); K = [k[:-2] for k in Z.files if "_fill_" in k and k.endswith("|P")]
for k in K:
    P = Z[k + "|P"]; lo, hi = P.min(0) - .3, P.max(0) + .5; lo[2] -= .5; W, t = load.load("STORE", (lo, hi)); 
    n = 11; G = P.reshape(881, 11, 3)[:, 2:]; O = G.reshape(-1, 3) + [0, 0, .30]; D = np.tile([0., 0., -1.], (len(O), 1)); d, tr, ins = t.ray(O, D, .8); top = np.where(np.isfinite(d), O[:, 2] - d, np.nan); g = (top - G.reshape(-1, 3)[:, 2]).reshape(881, -1) * 1000
    print(k, "highest thing over the strip, mm: per row across", [f"{np.nanmedian(g[:, j]):.0f} ({np.mean(np.isfinite(g[:, j])) * 100:.0f}%)" for j in range(g.shape[1])]); bad = (g < 1) & (g > -60)
    s = C.Scene(W, t); nm = {}; so = np.full(len(O), np.nan); O2 = O.copy(); live = np.ones(len(O), bool)                    # so: height of my own soil under each point, whatever lies over it. hgeo.py keeps the strip clear of it
    for _ in range(8):
        i = np.nonzero(live)[0]
        if not len(i): break
        d2, tr2, in2 = t.ray(O2[i], D[i], .8); h = np.isfinite(d2); live[i[~h]] = False
        for q, dd, a_, b_ in zip(i[h], d2[h], tr2[h], in2[h]):
            z_ = O2[q, 2] - dd; pc = t.base[b_] + t.tc[a_]
            if "WORLD_ground" in s.name(pc): so[q] = z_; live[q] = False
            else: O2[q, 2] = z_ - .0004
    np.save(f"{load.ROOT}/world/src/WORLD/hero/soil_{k.split('|')[0]}.npy", so.reshape(881, -1)); dz = (so - G.reshape(-1, 3)[:, 2]) * 1000; print("  soil known at", int(np.isfinite(so).sum()), "of", len(so), "points, nearer than 3 mm to the strip:", int((np.abs(dz) < 3).sum()))
    for q in np.nonzero(bad.ravel())[0]:
        a, j = divmod(q, g.shape[1]); pc = t.base[ins[q]] + t.tc[tr[q]]; nm.setdefault((s.name(pc), s.slot(tr[q], s.mesh[pc])), []).append((a * .05, j, g[a, j], *O[q][:2]))
    for (a, b), L in sorted(nm.items(), key=lambda z: -len(z[1])): L = np.array(L); print("  under the strip:", a, b, len(L), "places, u", L[:, 0].min().round(1), "..", L[:, 0].max().round(1), "rows", int(L[:, 1].min()), "..", int(L[:, 1].max()), "mm", L[:, 2].min().round(1), L[:, 2].max().round(1), "at", L[len(L) // 2, 3:].round(2))
