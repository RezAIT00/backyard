"""fillcheck.py: does the new cement strip before the STORE shop fronts come up through a shop floor? (run before the import)"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C
Z = np.load(load.ROOT + "/world/src/WORLD/hero/geo_STORE.npz"); K = [k[:-2] for k in Z.files if "_fill_" in k and k.endswith("|P")]
for k in K:
    P = Z[k + "|P"]; lo, hi = P.min(0) - .3, P.max(0) + .5; lo[2] -= .5; W, t = load.load("STORE", (lo, hi)); 
    n = 11; G = P.reshape(881, 11, 3)[:, 2:]; O = G.reshape(-1, 3) + [0, 0, .30]; D = np.tile([0., 0., -1.], (len(O), 1)); d, tr, ins = t.ray(O, D, .8); top = np.where(np.isfinite(d), O[:, 2] - d, np.nan); g = (top - G.reshape(-1, 3)[:, 2]).reshape(881, -1) * 1000
    print(k, "highest thing over the strip, mm: per row across", [f"{np.nanmedian(g[:, j]):.0f} ({np.mean(np.isfinite(g[:, j])) * 100:.0f}%)" for j in range(g.shape[1])]); bad = (g < 1) & (g > -60)
    s = C.Scene(W, t); nm = {}
    for q in np.nonzero(bad.ravel())[0]:
        a, j = divmod(q, g.shape[1]); pc = t.base[ins[q]] + t.tc[tr[q]]; nm.setdefault((s.name(pc), s.slot(tr[q], s.mesh[pc])), []).append((a * .05, j, g[a, j], *O[q][:2]))
    for (a, b), L in sorted(nm.items(), key=lambda z: -len(z[1])): L = np.array(L); print("  under the strip:", a, b, len(L), "places, u", L[:, 0].min().round(1), "..", L[:, 0].max().round(1), "rows", int(L[:, 1].min()), "..", int(L[:, 1].max()), "mm", L[:, 2].min().round(1), L[:, 2].max().round(1), "at", L[len(L) // 2, 3:].round(2))
