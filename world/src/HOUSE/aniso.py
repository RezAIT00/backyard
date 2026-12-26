"""aniso.py AREA...   which faces carry a squashed picture: pixels per metre along the two directions of every triangle. Lists loose parts whose picture is more than 3 x finer one way than the other (reads the exports, no Blender)"""
import sys; sys.path.insert(0, "C:/Backyard/world/src/HOUSE")
from geo import *
for a in sys.argv[1:]:
    J = json.load(open(f"{R}/unreal/export/{a}.json")); b = f"{R}/unreal/export/{a}.bin"; tot = bad = 0; L = []
    for r in J["meshes"]:
        if not r["slots"] or r["slots"][0][0] != "atlas" or r["nt"] > 1500000: continue
        nv, nt, o = r["nv"], r["nt"], r["off"]; P = np.fromfile(b, np.float32, nv * 3, offset=o).reshape(-1, 3); I = np.fromfile(b, np.int32, nt * 3, offset=o + nv * 12).reshape(-1, 3); U = np.fromfile(b, np.float32, nt * 6, offset=o + nv * 12 + nt * 48).reshape(-1, 3, 2) * 4096; sl = np.fromfile(b, np.int32, nt, offset=o + nv * 12 + nt * (60 + 24 * r.get("nuv", 1) - 24 + 36)); t = P[I].astype(float) / 100
        A = t[:, 1] - t[:, 0]; B = t[:, 2] - t[:, 0]; x = np.linalg.norm(A, axis=1) + 1e-12; e = A / x[:, None]; bx = (B * e).sum(1); by = np.linalg.norm(B - e * bx[:, None], axis=1) + 1e-12; ar = x * by / 2; d1 = (U[:, 1] - U[:, 0]) / x[:, None]; d2 = ((U[:, 2] - U[:, 0]) - d1 * bx[:, None]) / by[:, None]
        E, F, G = (d1 * d1).sum(1), (d1 * d2).sum(1), (d2 * d2).sum(1); q = np.sqrt(((E - G) / 2) ** 2 + F * F); s1, s2 = np.sqrt((E + G) / 2 + q), np.sqrt(np.maximum((E + G) / 2 - q, 1e-9)); k = (s1 / s2 > 3) & (ar > 2e-6) & (np.minimum(x, by) > .002); tot += ar.sum(); bad += ar[k].sum()
        if k.any():
            c, *_ = comps(P, I); w = np.bincount(c, ar * k); h = (t * 1 + (np.array(r["at"]) / 100 if "at" in r else 0)) * np.array([1, -1, 1])
            for i in np.argsort(-w)[:40]:
                if w[i] > .002: z = (c == i) & k; L.append((w[i], r["name"], i, float(np.median(s1[z])), float(np.median(s2[z])), h[z].min((0, 1)).round(2).tolist(), h[z].max((0, 1)).round(2).tolist()))
    L.sort(key=lambda q: -q[0]); print(f"== {a}: {bad:.2f} of {tot:.1f} m2 squashed more than 3 x, {len(L)} parts")
    for w, n, i, s1, s2, lo, hi in L[:14]: print(f"  {w * 1e4:7.0f} cm2 {n} part {i}  {s1:.0f} / {s2:.0f} px per m  {lo} .. {hi}")
