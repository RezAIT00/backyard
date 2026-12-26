"""inner.py key ...   inside measures of scanned boxes and baskets (plain Python, no Blender): outer size, floor height, inside width and depth low / middle / top, rim height. assets/WORLD_py/Scripts/python.exe inner.py KEYS"""
import sys, re, numpy as np, trimesh, os
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(H + "/../../.."); T = open(H + "/models.py", encoding="utf8").read()
def load(k):
    id = re.search(r'"%s": MS\("([^"]+)"' % k, T)[1]; s = trimesh.load(f"{ROOT}/assets/ms/{id}/{id}.glb", force="mesh"); v = s.vertices.copy(); v = np.c_[v[:, 0], -v[:, 2], v[:, 1]]; v *= .01 if np.ptp(v, axis=0).max() > 4 else 1; lo, hi = v.min(0), v.max(0); v -= [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]; return trimesh.Trimesh(v, s.faces, process=False)
if __name__ == "__main__":
    for k in sys.argv[1:]:
        m = load(k); d = np.ptp(m.vertices, axis=0); R = m.ray
        def hit(o, q):
            p, i, _ = R.intersects_location(np.atleast_2d(np.array(o, float)), np.atleast_2d(np.array(q, float)), multiple_hits=False); return p
        g = [(x * d[0], y * d[1], 5) for x in np.linspace(-.3, .3, 7) for y in np.linspace(-.3, .3, 7)]; p = hit(g, [(0, 0, -1)] * len(g)); fl = np.median(p[:, 2]) if len(p) else 0; out = []
        for f in (.15, .5, .85):
            z = fl + (d[2] - fl) * f; q = []
            for a in ((1, 0, 0), (0, 1, 0)):
                w = []
                for s in (-1, 1):
                    o = [(t * d[0] * a[1], t * d[1] * a[0], z) for t in np.linspace(-.3, .3, 13)]; h = hit(o, [tuple(s * c for c in a)] * len(o)); w.append(np.percentile(np.abs(h @ np.array(a)), 15) if len(h) else np.nan)
                q.append(sum(w))
            out.append("%.3f x %.3f" % tuple(q))
        e = [(x, 0, 5) for x in np.linspace(-d[0] / 2, d[0] / 2, 60)]; r = hit(e, [(0, 0, -1)] * 60); rx = r[:, 2].max() if len(r) else 0; e = [(0, y, 5) for y in np.linspace(-d[1] / 2, d[1] / 2, 60)]; r = hit(e, [(0, 0, -1)] * 60); ry = r[:, 2].max() if len(r) else 0
        print(f"{k:28s} outer {d[0]:.3f} {d[1]:.3f} {d[2]:.3f}  floor {fl:.3f}  inside {' | '.join(out)}  rim ends {rx:.3f} sides {ry:.3f}  tris {len(m.faces)}")
