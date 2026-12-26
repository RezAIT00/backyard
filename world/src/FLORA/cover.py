"""cover.py [out.png]: where is bare ground near the walk? Lays all planted grass (FL_*) over the map and lists open patches bigger than 3 m2 within 30 m of the loop (woods and beds excepted)."""
import sys, glob, os, json, numpy as np, cv2, scatter, plan
Q = 2; R = scatter.RES * Q; W, H = scatter.W // Q, scatter.H // Q
def cover(skip=()):
    c = np.zeros((H, W), np.uint8)
    for f in glob.glob(scatter.OUT + "/plant/FL_*/G_*.inst"):
        if os.path.basename(os.path.dirname(f)) in skip: continue
        m = os.path.basename(f)[:-5]; h = {"G_mown_h": .25, "G_mown_q": .125, "G_wild_q": .125, "G_edge_": .25, "G_meadow": 1.}.get(m[:8], .5) if "rim" not in m else .25; X = np.fromfile(f, "f4").reshape(-1, 4, 4); x, y = X[:, 0, 3] / 100, -X[:, 1, 3] / 100
        if not len(x) or abs(X[:, 3, :3]).max() > 1: x, y = X[:, 3, 0] / 100, -X[:, 3, 1] / 100
        i, j = ((x - scatter.X0) / R).astype(int), ((y - scatter.Y0) / R).astype(int); k = (i >= 0) & (j >= 0) & (i < W) & (j < H); t = np.zeros((H, W), np.uint8); t[j[k], i[k]] = 1; n = int(round(h * 1.25 / R)); c |= cv2.dilate(t, np.ones((2 * n + 1, 2 * n + 1), np.uint8))
    return c > 0
if __name__ == "__main__":
    D = scatter.hard()[::Q, ::Q][:H, :W]; c = cover(); gx, gy = np.meshgrid(scatter.X0 + (np.arange(0, W, 8) + .5) * R, scatter.Y0 + (np.arange(0, H, 8) + .5) * R); dl = cv2.resize(plan.dist(plan.LOOP, gx, gy)[0].astype("f4"), (W, H)); X, Y = np.meshgrid(scatter.X0 + (np.arange(W) + .5) * R, scatter.Y0 + (np.arange(H) + .5) * R)
    bed = np.zeros((scatter.H, scatter.W), np.uint8)
    for b in scatter.rd("world/src/STREET/plants.json", {}).get("beds", []): scatter.fill(bed, b["poly"])
    bed = bed[::Q, ::Q][:H, :W] > 0; bare = ~c & (D > .12) & (dl < 30) & ~bed & ~((X < -58) & (plan_dp := cv2.resize(plan.dist(plan.PATH, gx, gy)[0].astype("f4"), (W, H)) < 60)) & ~((np.abs(X) < 9) & (Y > -9) & (Y < 18))
    bare = cv2.morphologyEx(bare.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); n, lab, st, ce = cv2.connectedComponentsWithStats(bare); o = sorted([(st[i, 4] * R * R, *(scatter.X0 + ce[i, 0] * R, scatter.Y0 + ce[i, 1] * R), st[i, 2] * R, st[i, 3] * R) for i in range(1, n) if st[i, 4] * R * R > 3], reverse=True)
    print("bare", round(sum(q[0] for q in o)), "m2 in", len(o), "patches; lawn within 30 m", round((c & (dl < 30)).sum() * R * R), "m2"); [print(f"{a:7.0f} m2 at {x:7.1f} {y:7.1f}  {w:.0f} x {h:.0f} m") for a, x, y, w, h in o[:28]]
    im = np.full((H, W, 3), 235, np.uint8); im[c] = (150, 215, 160); im[D < 0] = (120, 120, 120); im[bed] = (90, 120, 170); im[bare > 0] = (40, 40, 230); cv2.imwrite(sys.argv[1] if len(sys.argv) > 1 else scatter.ROOT + "/checks/FLORA/cover.png", im[::-2, ::2])
