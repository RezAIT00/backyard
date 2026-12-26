"""python uvover.py AREA   finds meshes that share the same place in an atlas (wrong patches of another thing's texture)"""
import json, sys, numpy as np; R = "C:/Backyard/unreal/export/"; A = sys.argv[1]; d = json.load(open(R + A + ".json")); f = np.memmap(R + A + ".bin", np.uint8, "r"); N = 2048; T = {}
for mi, m in enumerate(d["meshes"]):
    nv, nt, o = m["nv"], m["nt"], m["off"]; u = np.frombuffer(f[o + nv * 12 + nt * 12 + nt * 36:][:nt * 24].tobytes(), "f4").reshape(nt, 3, 2); s = np.frombuffer(f[o + nv * 12 + nt * 12 + nt * 36 + nt * 24 + nt * 48:][:nt * 4].tobytes(), "i4")
    for si, (c, n) in enumerate(m["slots"]):
        if c.startswith("atlas"): q = u[s == si]; b = np.array([(1, 1, 1), (4, 1, 1), (1, 4, 1), (1, 1, 4)], float); b /= b.sum(1, keepdims=True); p = np.einsum("kj,tjc->ktc", b, q).reshape(-1, 2); e = (np.clip(p, 0, .99999) * N).astype(int); k = np.unique(e[:, 1] * N + e[:, 0]); T.setdefault(n, []).append((mi, k, (p.min(0), p.max(0)) if len(p) else None))
for n, L in T.items():
    own = np.full(N * N, -1, np.int32); P = {}
    for mi, k, bb in L:
        h = own[k]; w = h[h >= 0]; [P.__setitem__((int(x), mi), int(c)) for x, c in zip(*np.unique(w, return_counts=True)) if c > 60]; own[k] = mi
    print(n, "cells used", int((own >= 0).sum()), "overlaps", [(d["meshes"][a]["name"], d["meshes"][b]["name"], c) for (a, b), c in sorted(P.items(), key=lambda q: -q[1])[:12]])
