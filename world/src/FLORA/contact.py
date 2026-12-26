"""contact.py HOME|STORE [LEVEL ...]     does every plant of mine stand on the ground the game really has? Reads the plantings (before the import), casts a ray from the foot of every copy down to everything that is not a plant.
FLOAT foot above the ground, BURIED nothing left to see, ON stands on something it should not (road, roof, car). -> checks/FLORA/contact_PATCH.txt      run: cd unreal/tools; python q.py chk --max 900 -- WORLD_py/python contact.py HOME"""
import sys, os, json, collections, numpy as np
R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/WORLD/inspect"); import load
PATCH = sys.argv[1]; src0 = load.sources; load.sources = lambda p, n: [q for q in src0(p, n) if not q[4]]; W, t = load.load(PATCH); FL = load.flora(); lo, hi = [np.array(x, float) for x in load.BOX[PATCH]]; out = []; rg = np.random.default_rng(1)
LV = sys.argv[2:] or [x for x in load.levels(PATCH) if x.startswith("FL_")]; foot = {}
def feet(nm):
    if nm not in foot:
        b, r = FL[nm]; P = np.fromfile(b, np.float32, r["nv"] * 3, offset=int(r["off"])).reshape(-1, 3); z = P[:, 2]; c = np.nonzero((z < 1.2) & (z > -1.5))[0]      # the ring at the height of the soil, cm
        if nm[0] in "WF" and "patch" not in nm and "clover" not in nm: q = c[np.hypot(P[c, 0], P[c, 1]) < 6]; c = q if len(q) >= 4 else c      # where it is rooted, not the tips of a flat rosette
        if len(c) < 4: c = np.argsort(z)[:40]
        if nm[0] == "T": c = c[np.hypot(P[c, 0], P[c, 1]) < 60]
        c = rg.permutation(c)[:14]; foot[nm] = (P[c], float(z.max()))
    return foot[nm]
tot = collections.Counter()
for L in LV:
    D = f"{R}/assets/flora/out/plant/{L}"
    for q in json.load(open(D + "/plants.json"))["plants"]:
        nm = q["mesh"]
        if nm[0] == "K" or nm not in FL: continue
        M = np.einsum("ij,njk->nik", load.S, np.fromfile(f"{D}/{q['file']}.inst", np.float32).reshape(-1, 4, 4)[:, :3].astype(float)); c = M[:, :, 3]; k = np.nonzero(((c[:, :2] > lo[:2]) & (c[:, :2] < hi[:2])).all(1))[0]; M = M[k]
        if not len(M): continue
        P, top = feet(nm); X = np.einsum("nij,pj->npi", M[:, :, :3], P) + M[:, None, :, 3]; O = X.reshape(-1, 3) + [0, 0, .30]; d, tri, ins = t.ray(O, np.tile([0., 0, -1], (len(O), 1)), 4.); g = np.where(ins >= 0, d - .30, 9.).reshape(len(M), -1); sc = np.linalg.norm(M[:, :, 2], axis=1) * top
        name = np.where(ins >= 0, np.array(W["names"] + ["nothing"], object)[np.where(ins >= 0, t.tmesh[np.maximum(ins, 0)], -1)], "nothing").reshape(len(M), -1); med = np.median(g, 1); far = np.percentile(g, 85, axis=1); tot[L] += len(M)
        for i in range(len(M)):
            on = collections.Counter(name[i]).most_common(1)[0][0]; kind = "FLOAT" if med[i] > .012 or far[i] > .035 else "BURIED" if -med[i] > .8 * sc[i] and -np.percentile(g[i], 75) > .5 * sc[i] else "ok"
            out.append((kind, float(max(med[i], far[i] - .02)) if kind == "FLOAT" else float(med[i]), L, nm, on, M[i, :, 3], float(med[i]), float(far[i])))
bad = sorted([o for o in out if o[0] != "ok"], key=lambda o: -abs(o[1])); f = open(f"{R}/checks/FLORA/contact_{PATCH}.txt", "w")
for o in bad: print(f"{o[0]:6s} {o[2]:14s} {o[3]:16s} at {o[5][0]:8.2f} {o[5][1]:8.2f} {o[5][2]:6.2f}  middle {o[6]*100:6.1f} cm  worst {o[7]*100:6.1f} cm  over {o[4]}", file=f)
print("plants looked at", dict(tot), "of", sum(tot.values())); print(collections.Counter((o[0], o[2]) for o in bad)); print("what they stand on:"); [print("  ", n, k) for k, n in collections.Counter((o[2], o[4], o[3].split("_")[0] + "_" + o[3].split("_")[1]) for o in out).most_common(60)]
