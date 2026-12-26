"""boxes.py [AREA ...]   finds plain boards whose faces lie in one plane (nearer than 0.6 mm, looking the same way, more than 2 cm2 on top of each other): strips of other wood, flicker. Reads the exports, no Blender."""
import sys, json, numpy as np, geo
E = 6e-4
for a in sys.argv[1:] or ["KITCHEN", "LIVING", "SHELL", "DOOR", "PROPS", "EXTERIOR", "HALL", "FRONT"]:
    J = json.load(open(f"{geo.R}/unreal/export/{a}.json")); L, H, N = [], [], []
    for m in J["meshes"]:
        if m["nt"] > 400000: continue
        try: t, c, s = geo.T(m["name"], a)
        except Exception: continue
        k = c.max() + 1; n = np.bincount(c, minlength=k); lo = np.full((k, 3), 1e9); hi = -lo; np.minimum.at(lo, c, t.min(1)); np.maximum.at(hi, c, t.max(1))
        # box-like: the flat sides fill nearly all of the hull's surface
        x = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2; ar = np.linalg.norm(x, axis=1); flat = np.abs(x).max(1) > .999 * np.maximum(ar, 1e-12); A = np.bincount(c, ar * flat, minlength=k); d = hi - lo; S = 2 * (d[:, 0] * d[:, 1] + d[:, 1] * d[:, 2] + d[:, 0] * d[:, 2])
        g = (n <= 140) & (A > .8 * S) & (A < 1.1 * S) & (d.max(1) > .03); L.append(lo[g]); H.append(hi[g]); N += [(m["name"], int(i)) for i in np.nonzero(g)[0]]
    if not N: continue
    L, H = np.concatenate(L), np.concatenate(H); out = []
    for ax in range(3):
        o = [i for i in range(3) if i != ax]
        for P, sg in ((L, -1), (H, 1)):
            r = np.argsort(P[:, ax]); v = P[r, ax]
            for i in range(len(r)):
                j = i + 1
                while j < len(r) and v[j] - v[i] < E:
                    p, q = r[i], r[j]; w = np.minimum(H[p][o], H[q][o]) - np.maximum(L[p][o], L[q][o])
                    if w.min() > .002 and w.prod() > 2e-4: out.append((w.prod(), ax, sg, abs(v[j] - v[i]), p, q, np.maximum(L[p], L[q]), np.minimum(H[p], H[q])))
                    j += 1
    print(a, "boards", len(N), "pairs", len(out))
    for w, ax, sg, d, p, q, l, h in sorted(out, key=lambda z: -z[0])[:30]: print(f"   {w * 1e4:7.1f} cm2 {'-+'[sg > 0]}{'xyz'[ax]} apart {d * 1000:.2f} mm  {N[p][0]}:{N[p][1]}  {N[q][0]}:{N[q][1]}  at {((l + h) / 2).round(2)}")
