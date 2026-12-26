"""sums up the walks of porchpaths.py: which event, at which shop, how far from its door and off the wall line"""
import sys, re, glob, collections, numpy as np
R = "C:/Backyard/"; sys.path[:0] = [R + "world", R + "world/src/TOWN"]; import block
L = [b for b in block.LIST if b.side in "NS"]; C = collections.Counter()
for f in sys.argv[1:] or glob.glob(R + "checks/TOWN/porch/*/walk.txt"):
    for l in open(f, encoding="utf8", errors="ignore"):
        q = re.search(r"([A-Z]{3,})\s+(?:at\s+)?([\d.]+) m\s+\((-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)(.*)", l)
        if not q: continue
        x, y, z = (float(q[k]) for k in (3, 4, 5)); p = np.array([x, y]); best = None
        for b in L:
            o = np.array(b.xy(0, 0)[:2]); u = (p - o) @ np.array(b.eu); v = (p - o) @ np.array(b.ev)
            if -.3 < u < b.W + .3 and -6 < v < 3: best = (b, u, v)
        if best: b, u, v = best; d = [w for w in block.front_plan(b) if w[0] == "door"][0]; C[(f.replace("\\", "/").split("/")[-2], q[1], b.id, f"beside door {u - (d[1] + d[3]) / 2:+.1f}", f"before leaf {d[2] - v:.1f}", f"floor {z - b.fz:+.2f}", re.sub(r"\(.*", "", q[6]).strip()[:60])] += 1
        else: C[(f, q[1], x, y, z, q[6][:60])] += 1
[print(n, *k) for k, n in sorted(C.items(), key=lambda t: (t[0][0], str(t[0][2])))]
