"""which mesh of the patch is at a pixel of a fault picture?   WORLD_py whatis.py NAME fx fy [fx fy ..]   (fx fy = 0..1 from top left; cameras of checks/CREEK/fault_cams.json and patch_cams.json). Reads the exports CREEKP and the feet/plants of FL_CREEKP"""
import sys, json, os, math, numpy as np, trimesh, pg; sys.path.insert(0, pg.R + "/world/src/WORLD/inspect"); import load
C = {}; [C.update({c["name"]: c for c in (lambda j: j["shots"] if isinstance(j, dict) else j)(json.load(open(pg.R + "/checks/CREEK/" + f)))}) for f in ("patch_cams.json", "fault_cams.json")]; c = C[sys.argv[1]]; o = np.array(c["pos"], float); f = np.array(c["fwd"], float); f /= np.linalg.norm(f); r = np.cross(f, c.get("up", [0, 0, 1])); r /= np.linalg.norm(r); u = np.cross(r, f); t = math.tan(math.radians(c["hfov"] / 2)); a = [float(q) for q in sys.argv[2:]]; D = np.array([f + r * t * (2 * x - 1) + u * t * 9 / 16 * (1 - 2 * y) for x, y in zip(a[::2], a[1::2])]); D /= np.linalg.norm(D, axis=1, keepdims=True); out = [[] for _ in D]; RD = 6.
def test(name, P, I, M):
    lo, hi = P.min(0), P.max(0); q = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])])
    for i, m in enumerate(M):
        b = q @ m[:, :3].T + m[:, 3]
        if (b.min(0) > o + RD).any() or (b.max(0) < o - RD).any(): continue
        X = P @ m[:, :3].T + m[:, 3]; g = trimesh.Trimesh(X, I, process=False); l, k, _ = g.ray.intersects_location(np.repeat(o[None], len(D), 0), D, multiple_hits=False)
        for p, j in zip(l, k): out[j].append((float(np.linalg.norm(p - o)), name, i, p.round(3).tolist()))
E = pg.R + "/unreal/export/"
for J_, B, base in ((json.load(open(E + "CREEKP.json"))["meshes"], E + "CREEKP.bin", E),):
    for r_ in J_:
        P = np.fromfile(B, "f4", r_["nv"] * 3, offset=int(r_["off"])).reshape(-1, 3); I = np.fromfile(B, "i4", r_["nt"] * 3, offset=int(r_["off"]) + r_["nv"] * 12).reshape(-1, 3); n = r_["name"]; M = np.fromfile(base + n + ".inst", "f4").reshape(-1, 4, 4)[:, :3].astype(float) if os.path.exists(base + n + ".inst") else np.concatenate([np.eye(3), np.array(r_["at"], float)[:, None]], 1)[None]; test(n + " " + str([s[1] for s in r_["slots"]]), P, I, np.einsum("ij,njk->nik", load.S, M))
import pfeet as pf; J = json.load(open(pf.DST + "plants.json"))
for r_ in J["plants"]:
    if r_["mesh"] not in pf.SCAN: continue
    X = np.fromfile(pf.DST + r_["file"] + ".inst", "f4").reshape(-1, 4, 4).astype(float); X = pf.Y @ X @ pf.Y; X[:, :3, 3] *= .01
    for M in X[np.hypot(X[:, 0, 3] - o[0], X[:, 1, 3] - o[1]) < 6]: V, T, N, U, C_, slot, k, _ = pf.one(r_["mesh"], M, 2); test(f"foot {r_['mesh']} {k} {M[:2, 3].round(2)}", V, T, np.eye(4)[None, :3])
for (x, y), l in zip(zip(a[::2], a[1::2]), out): print(sys.argv[1], x, y); [print("    %.3f m  %s #%d %s" % q) for q in sorted(l)[:4]]
