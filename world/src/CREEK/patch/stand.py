"""stand.py [R]   does every plant, leaf mat and tree within R (24) m of the bridge stand on something? Rays from the plants' own points straight down onto everything solid of CREEKP (ground, stones, wood, bridge). -> checks/CREEK/stand.txt"""
import sys, os, json, time, numpy as np
ROOT = "C:/Backyard"; sys.path.insert(0, ROOT + "/world/src/WORLD/inspect"); import load, mem
RAD = float(sys.argv[1]) if len(sys.argv) > 1 and sys.argv[1] != "reset" else 26.; BC = np.array([-236.64, -91.07]); t0 = time.time(); load.levels = lambda p: ["CREEKP", "WORLD"]; load.LV = "none"; load.BOX["CREEK"] = ((BC[0] - RAD - 2, BC[1] - RAD - 2, -9.), (BC[0] + RAD + 2, BC[1] + RAD + 2, 2.))
W, t = load.load("CREEK"); wat = np.array([("water" in W["names"][m]) or W["names"][m].endswith("_walk") for m in range(len(W["names"]))]); tm = np.zeros(1); skip = None
GG = [m for m in range(len(W["names"])) if "ground" in W["names"][m]]; J = {r["name"]: r for r in json.load(open(load.EXP + "/CREEKP.json"))["meshes"]}; A = np.array([[r["at"][0] / 100, -r["at"][1] / 100] for n, r in J.items() if "ground" in n and "at" in r]); GX = (A[:, 0].min() - 2.3, A[:, 0].max() + 2.3, A[:, 1].min() - 2.3, A[:, 1].max() + 2.3); print("ground", GX)
FL = load.flora(); d = f"{load.FO}/plant/FL_CREEKP"; rng = np.random.default_rng(3); out = []; D = np.array([0, 0, -1.])
def down(P, up):
    """height of each point above the first solid thing below it (looked for from `up` higher)"""
    h, tr, i = t.ray(P + [0, 0, up], np.tile(D, (len(P), 1)), 6.); a, *_ = t.ray(P + [0, 0, up], np.tile(-D, (len(P), 1)), 6.); return np.where(np.isfinite(h), h - up, np.where(np.isfinite(a), -1., 9.))      # nothing below but something above: under the ground
print("solid ready", round(time.time() - t0), mem.peak(), "water meshes inside", int(wat.sum()), flush=True); tot = {}
for q in json.load(open(d + "/plants.json"))["plants"]:
    n = q["mesh"]
    if n.startswith(("K_", "H_ckfeet")) or (n.startswith("T_ck") and "whip" not in n and "pole" not in n): continue      # big trunks are thin inside their scanned foot: feet_test.py measures those
    b, r = FL[n]; M = np.fromfile(f"{d}/{q['file']}.inst", "f4").reshape(-1, 4, 4)[:, :3].astype(float); M = np.einsum("ij,njk->nik", load.S, M); k = np.hypot(M[:, 0, 3] - BC[0], M[:, 1, 3] - BC[1]) < RAD; k &= (M[:, 0, 3] > GX[0]) & (M[:, 0, 3] < GX[1]) & (M[:, 1, 3] > GX[2]) & (M[:, 1, 3] < GX[3]); M = M[k]
    if not len(M): continue
    P = np.fromfile(b, np.float32, r["nv"] * 3, offset=int(r["off"])).reshape(-1, 3).astype(float); kind = "mat" if n.startswith(("L_ck", "L_tw", "L_br")) else "tree" if n[0] == "T" else "plant"
    if kind == "mat": S = P[rng.permutation(len(P))[:260]]
    else:                                              # lowest point in each of 12 directions
        lo = P[:, 2] < (P[:, 2].min() + (60 if kind == "tree" else 6)); L = P[lo]; c = np.median(L[:, :2], 0) if kind == "plant" else np.zeros(2); s = ((np.arctan2(L[:, 1] - c[1], L[:, 0] - c[0]) / 6.2832 * 12) % 12).astype(int); S = np.array([L[s == a][np.argmin(L[s == a][:, 2])] for a in range(12) if (s == a).any()])
    X = np.einsum("nij,mj->nmi", M[:, :, :3], S) + M[:, None, :, 3]; h = down(X.reshape(-1, 3), .06 if kind == "mat" else .5).reshape(len(M), -1)
    if kind == "mat": h = np.where(h > 8, 9, h - S[:, 2][None] * np.linalg.norm(M[:, 2, :3], axis=1)[:, None] * 1.0)      # what is left when the height of the leaf in its own mat is taken off
    v = (h > .035).mean(1) if kind == "mat" else h.max(1) if kind == "tree" else h.min(1); bad = v > (.12 if kind == "mat" else .0 if kind == "tree" else .004); tot.setdefault(n, [kind, len(M), 0, 0.]); tot[n][2] += int(bad.sum()); tot[n][3] = float(v.max())
    for i in np.nonzero(bad)[0]: dist = float(np.hypot(*(M[i, :2, 3] - BC))); out.append((v[i], kind, n, *M[i, :, 3], dist, float(np.median(h[i])), float(np.percentile(h[i], 95))))
out.sort(key=lambda r: (r[1], -r[0])); f = open(ROOT + "/checks/CREEK/stand.txt", "w")
for r in out: print(f"{r[1]:5s} {r[2]:16s} at {r[3]:8.2f} {r[4]:8.2f} {r[5]:6.2f}  value {r[0]:.3f}  median {r[7]:.3f} p95 {r[8]:.3f}  {r[6]:.1f} m", file=f)
f.close(); bf = ROOT + "/checks/CREEK/stand_bad.json"; old = json.load(open(bf)) if os.path.exists(bf) and "reset" not in sys.argv else []; json.dump(old + [[r[2], round(float(r[3]), 4), round(float(r[4]), 4)] for r in out if r[1] == "mat" or (r[1] == "plant" and r[0] > .004)] + [[r[2], round(float(r[3]), 4), round(float(r[4]), 4), round(float(r[0]), 3)] for r in out if r[1] == "tree" and "whip" not in r[2] and .004 < r[0] < 1], open(bf, "w"))      # pplants.py leaves these out; the list grows from run to run, "reset" empties it
for n, v in tot.items(): v[2] and print(f"{v[0]:5s} {n:16s} {v[1]:5d}  bad {v[2]:4d}  worst {v[3]:.3f}")
print(round(time.time() - t0), "s", mem.peak())
