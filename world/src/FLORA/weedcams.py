"""weedcams.py HOME|STORE [n]     cameras on joint weeds that stand in the sun -> job_weed_PATCH.json. Sun: no crown between (shade.py's ellipsoids), no higher ground within 8 m towards the sun (ground map)"""
import sys, glob, os, json, numpy as np, foot
R = foot.OUT + "/"; P = sys.argv[1]; n = int(sys.argv[2]) if len(sys.argv) > 2 else 2; S = np.array([-.434, .695, .574]); S /= np.linalg.norm(S); L = json.load(open(R + "lib.json")); G = np.load(R + f"ground_{P}.npz", allow_pickle=True); Z = G["z"]; x0, y0, st = float(G["x0"]), float(G["y0"]), float(G["st"])
C = []
for f in glob.glob(R + "plant/FL_*/T_*.inst"):
    m = os.path.basename(f)[:-5]; w, d, h = L[m]["size"]
    for A in foot.inst(f): k = np.linalg.norm(A[:3, 0]); C.append((*(A[:3, 3] + [0, 0, h * k * .62]), w * .5 * k, h * .42 * k))
C = np.array(C)
def sun(p):
    e = np.stack([C[:, 3], C[:, 3], C[:, 4]], 1); o = (p - C[:, :3]) / e; v = S / e; b = (o * v).sum(1); return not ((b * b - (v * v).sum(1) * ((o * o).sum(1) - 1) > 0) & (-b > 0)).any()
def z(x, y):
    i, j = int((x - x0) / st), int((y - y0) / st)
    for s in (Z,): return float(s[j, i]) if 0 <= j < s.shape[0] and 0 <= i < s.shape[1] else np.nan
r = np.random.default_rng(4); out = []
for k in ("W_spurge", "W_poa", "L_joint", "W_plantain"):
    X = np.concatenate([foot.inst(f)[:, :3, 3] for lv in ("FL_JOINT", "FL_HERO_STORE") for f in glob.glob(R + f"plant/{lv}/{k}*.inst")]); c = 0
    for p in X[r.permutation(len(X))]:
        q = z(p[0], p[1])
        if not np.isfinite(q) or abs(q - p[2]) > .08 or not sun(p) or any((z(p[0] + S[0] * t, p[1] + S[1] * t) or -99) > p[2] + S[2] * t for t in np.arange(.2, 9, .2)): continue
        a = p + [.25, -.75, .62]; out.append(dict(name=f"{k[2:]}_{c}", pos=a.round(3).tolist(), fwd=(p - a).round(3).tolist(), up=[0, 0, 1], hfov=52, ev=-2.44)); c += 1
        if c == n: break
    print(k, c)
json.dump(dict(out=f"C:/Backyard/checks/FLORA/ue/weed_{P}", settle=240, measure=20, shots=out), open(f"job_weed_{P}.json", "w"), indent=1); [print(s["name"], s["pos"]) for s in out]
