"""cut.py out.png axis value lo1 hi1 lo2 hi2 AREA...   line drawing of a cross-section through the exports (film metres). axis x: shows y,z; y: x,z; z: x,y"""
import sys; sys.path.insert(0, "C:/Backyard/world/src/HOUSE")
from geo import *
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
out, ax = sys.argv[1], "xyz".index(sys.argv[2]); v, l1, h1, l2, h2 = map(float, sys.argv[3:8]); u, w = [i for i in range(3) if i != ax]
fig, X = plt.subplots(figsize=(16, 16 * (h2 - l2) / (h1 - l1) + .6)); q = 0
for a in sys.argv[8:]:
    J = json.load(open(f"{R}/unreal/export/{a}.json")); b = f"{R}/unreal/export/{a}.bin"
    for r in J["meshes"]:
        nv, nt, o = r["nv"], r["nt"], r["off"]; P = (np.fromfile(b, np.float32, nv * 3, offset=o).reshape(-1, 3) + (np.array(r["at"]) if "at" in r else 0)) / 100 * np.array([1, -1, 1]); I = np.fromfile(b, np.int32, nt * 3, offset=o + nv * 12).reshape(-1, 3)
        if len(P) == 0 or P[:, ax].min() > v or P[:, ax].max() < v: continue
        T = P[I].astype(float); lo, hi = T.min(1), T.max(1); T = T[(lo[:, ax] <= v) & (hi[:, ax] > v) & (hi[:, u] > l1) & (lo[:, u] < h1) & (hi[:, w] > l2) & (lo[:, w] < h2)]; S = []
        for t in T:
            s = [t[i] + (t[(i + 1) % 3] - t[i]) * ((v - t[i][ax]) / (t[(i + 1) % 3][ax] - t[i][ax])) for i in range(3) if (t[i][ax] <= v) != (t[(i + 1) % 3][ax] <= v)]
            if len(s) == 2: S.append([(s[0][u], s[0][w]), (s[1][u], s[1][w])])
        if S: X.add_collection(LineCollection(S, colors=f"C{q % 10}", lw=1.6, label=r["name"])); q += 1
X.set_xlim(l1, h1); X.set_ylim(l2, h2); X.set_aspect("equal"); X.grid(alpha=.3); X.legend(loc="upper right"); plt.tight_layout(); plt.savefig(out, dpi=75)
