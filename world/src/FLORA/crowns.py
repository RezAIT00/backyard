"""crowns.py: which tree crowns grow into houses, over the film's house or stand in the way of the walk?"""
import glob, os, numpy as np, scatter, plan, cv2
im = np.zeros((scatter.H, scatter.W), np.uint8)
for f in scatter.rd("world/src/STREET/lots.json", {}).get("footprints", []) + [f for f in scatter.rd("world/src/TOWN/footprints.json", []) if isinstance(f, dict) and "poly" in f]: scatter.fill(im, f["poly"])
scatter.fill(im, [(-8.2, -9.4), (8.2, -9.4), (8.2, 0), (-8.2, 0)]); D = cv2.distanceTransform(255 - im, cv2.DIST_L2, 5) * scatter.RES; L = scatter.rd("assets/flora/out/lib.json", {}); tot = bad = 0
for f in sorted(glob.glob(scatter.OUT + "/plant/FL_*/T_*.inst")):
    a, m = os.path.basename(os.path.dirname(f)), os.path.basename(f)[:-5]; X = np.fromfile(f, "f4").reshape(-1, 4, 4); x, y = X[:, 0, 3] / 100, -X[:, 1, 3] / 100
    if abs(X[:, 3, :3]).max() > 1: x, y = X[:, 3, 0] / 100, -X[:, 3, 1] / 100
    s = np.linalg.norm(X[:, :3, 0], axis=1); r = L[m]["size"][0] / 2 * s; d = scatter.look(D, x, y, False); k = (d < r * .72); tot += len(x); bad += k.sum(); dl = plan.dist(plan.LOOP, x, y)[0]
    for i in np.nonzero(k)[0]: print(f"{a:9s} {m:12s} at {x[i]:7.1f} {y[i]:7.1f}  crown {r[i]:.1f} m, wall {d[i]:.1f} m away, walk {dl[i]:.0f} m")
    for i in np.nonzero(dl < .55)[0]: print(f"IN THE WAY {a} {m} at {x[i]:.1f} {y[i]:.1f}, {dl[i]:.2f} m from the walk")
print(tot, "trees,", bad, "touch a house")
