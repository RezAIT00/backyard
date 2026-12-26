"""overhang.py [road ...]     which planted trees and bushes hang into the way of people (below 2.4 m over the pavement) or cars (below 3.2 m over the road). Measured with the real leaves in their real places.
prints level, plant, metre along the road, side, lowest leaf over pavement / road, how many leaves of every 1000 are too low. -> checks/FLORA/overhang_ROAD.json"""
import sys, os, json, glob, numpy as np; R = "C:/Backyard"; sys.path[:0] = [R + "/world", R + "/world/src/FLORA"]
import plan, foot; OUT = R + "/assets/flora/out"; WALK, ROAD = 2.4, 3.2; SEEN = {}; SKIP = ("FLPLOT", "FLLOOK", "FL_CREEK", "FL_CREEKP", "HS_FAR", "FL_JOINT"); PK = {}
for f in sorted(glob.glob(OUT + "/*.json"), key=os.path.getmtime):
    J = json.load(open(f)) if os.path.exists(f[:-5] + ".bin") else {}
    for m in (J["meshes"] if isinstance(J, dict) and "meshes" in J else ()): PK[m["name"]] = (f[:-5] + ".bin", m)
def verts(n, cap):      # Unreal's centimetres
    b, m = PK[n]; A = np.fromfile(b, "f4", m["nv"] * 3, offset=m["off"]).reshape(-1, 3); return A if len(A) <= cap else A[np.random.default_rng(1).choice(len(A), cap, replace=False)]
def cloud(n):
    """points of the whole plant, twigs and leaves, in its own metres"""
    if n not in SEEN:
        P = [verts(n, 30000)]
        if os.path.exists(f"{OUT}/{n}.pl"):
            X = np.fromfile(f"{OUT}/{n}.pl", "f4").reshape(-1, 8); o = 0
            for s, k in json.load(open(f"{OUT}/{n}.pl.json"))["parts"]:
                Y = X[o:o + k]; o += k; Y = Y[Y[:, 2] < 760]; v = verts(s, 90)
                if len(Y): q, w = Y[:, None, 3:6], Y[:, None, 6:7]; u = v[None] * Y[:, None, 7:8]; t = 2 * np.cross(q, u); P.append((u + w * t + np.cross(q, t) + Y[:, None, :3]).reshape(-1, 3))
        SEEN[n] = np.concatenate(P) * [.01, -.01, .01]
    return SEEN[n]
def check(roads, levels=None):
    o = []
    for lv in levels or sorted(os.path.basename(os.path.dirname(f)) for f in glob.glob(OUT + "/plant/*/plants.json")):
        if lv in SKIP: continue
        for f in glob.glob(f"{OUT}/plant/{lv}/[TBHF]_*.inst"):
            n = os.path.basename(f)[:-5]
            if n not in PK: continue
            I = foot.inst(f)
            for k in roads:
                e = plan.edge(k); L = plan.ROADS[k]["line"]; d, s = plan.dist(L, I[:, 0, 3], I[:, 1, 3]); far = e["back"] + (9 if n[0] == "T" else 3)
                for j in np.nonzero((d < far) & (s > .5) & (s < plan.length(L) - .5))[0]:
                    M = I[j]; p = cloud(n) @ M[:3, :3].T + M[:3, 3]; p = p[p[:, 2] < M[2, 3] + 3.9]; p = p[np.hypot(p[:, 0] - M[0, 3], p[:, 1] - M[1, 3]) > .45]
                    if not len(p): continue
                    dd = plan.dist(L, p[:, 0], p[:, 1])[0]; z = dd < e["back"]; p, dd = p[z], dd[z]; t = max(1, len(p) // 6000); p, dd = p[::t], dd[::t]      # only what is over pavement or road, 6000 points are plenty
                    if not len(p): continue
                    h = p[:, 2] - plan.surface(p[:, 0], p[:, 1]); w = (dd > e["verge_end"]) & (h > .35); r = (dd < e["kerb"]) & (h > .35); a, b = w & (h < WALK), r & (h < ROAD)
                    if a.sum() + b.sum() > 3: S, off = plan.where(k, M[0, 3], M[1, 3]); o.append(dict(level=lv, plant=n, i=int(j), road=k, m=round(S, 1), off=round(off, 1), x=round(float(M[0, 3]), 2), y=round(float(M[1, 3]), 2), scale=round(float(np.linalg.norm(M[:3, 0])), 2), walk=round(float(h[a].min()), 2) if a.any() else None, road_=round(float(h[b].min()), 2) if b.any() else None, n_walk=int(a.sum()) * t, n_road=int(b.sum()) * t, pts=len(cloud(n))))
    return o
if __name__ == "__main__":
    rd = [getattr(plan, a.upper()) for a in sys.argv[1:]] or [plan.MILL]; o = sorted(check(rd), key=lambda q: (q["road"], q["m"])); json.dump(o, open(R + "/checks/FLORA/overhang_" + "_".join(sys.argv[1:] or ["MILL"]) + ".json", "w"), indent=0); print(len(o), "plants in the way,", sum(q["n_walk"] > 0 for q in o), "over the pavement,", sum(q["n_road"] > 0 for q in o), "over the road")
    for q in o: print(f"{q['road'][:5]} {q['m']:6.1f} m off {q['off']:5.1f}  {q['level']:13s} {q['plant']:14s} x{q['scale']:.2f}  lowest over pavement {q['walk']} ({q['n_walk']})  road {q['road_']} ({q['n_road']})")
