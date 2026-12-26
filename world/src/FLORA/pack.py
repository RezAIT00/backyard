"""python pack.py [rough] [sprays] [trees[:NAME,..]] [lawn] [small]    makes the import packs in assets/flora/out"""
import sys, json, numpy as np, time, fl, sprays, trees
from concurrent.futures import ProcessPoolExecutor
ROUGH = dict(maple=2, oak=1, linden=1, birch=2, spruce=2, cherry=1)
def quat(R):
    """rotation matrices (n,3,3), column vectors -> x y z w"""
    m = R; t = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1); k = t.argmax(1); q = np.empty((len(m), 4))
    A = [[(None), (0, 1, 1), (0, 2, 1), (2, 1, -1)], [(0, 1, 1), None, (1, 2, 1), (0, 2, -1)], [(0, 2, 1), (1, 2, 1), None, (1, 0, -1)], [(2, 1, -1), (0, 2, -1), (1, 0, -1), None]]
    for i in range(4):
        s = k == i
        for j in range(4): q[s, j] = t[s, i] if i == j else m[s, A[i][j][0], A[i][j][1]] + A[i][j][2] * m[s, A[i][j][1], A[i][j][0]]
    return q / np.linalg.norm(q, axis=1, keepdims=True)
F = np.diag([1., -1, 1]); FB = dict(T_linden_hero=.06)      # stands in front of the shop windows: mirrors see the stand-in mesh, so every leaf keeps about 5 triangles (LIGHT)
def trs(X):
    """film matrices -> Unreal x y z cm, quaternion, scale"""
    R = F @ X[:, :3, :3] @ F; s = np.linalg.norm(R[:, :, 0], axis=1); return np.concatenate([X[:, :3, 3] * [100, -100, 100], quat(R / s[:, None, None]), s[:, None]], 1).astype("f4")
def one(q):
    nm, k, v, ov = q; m, pl, inf = trees.tree(k, v, ov); print(nm, "trunk joined", trees.join(m), flush=True); fl.write(nm, {nm: m}, {nm: dict(fallback=FB[nm])} if nm in FB else None); J = []; b = []
    for p in sorted(pl): b.append(trs(pl[p])); J.append([p, len(pl[p])])
    if b: np.concatenate(b).tofile(f"{fl.OUT}/{nm}.pl")
    inf["parts"] = J; json.dump(inf, open(f"{fl.OUT}/{nm}.pl.json", "w")); return nm, inf
def mirror(q, keep=.72, big=1.18):
    """M_x: what mirrors and light rays see of tree T_x (plant() in ue_flora.py puts it on the same spot, the real tree is hidden from rays). Same leaves in the same places, but every fourth one left out, the others a little bigger and each a WHOLE leaf of 9 to 17 triangles. The automatic stand-in melts leaves into torn shards (STORE 35, 80)"""
    nm, k, v, ov = q; _, pl, _ = trees.tree(k, v, ov); w, _, _ = trees.tree(k, v, ov, res=.09); r = np.random.default_rng(5); sp = trees.SP[k]["spray"]; m = fl.M()
    for V, T, N, U, C, S in w.p: m.add(V, T - T.min(), C[:, :3], w.slots[S[0]], U, N, C[:, 3])
    for p, X in sorted(pl.items()):
        s = sprays.leafspray(sp, int(p[-2:]), lod="xs"); V, T, N, U, C, S = s.get(); i = s.slots.index(next(x for x in s.slots if x[0] == "leaf")); T = T[S == i]; nv = len(np.unique(T[:len(T)]))
        lab = np.arange(len(V))      # one number per leaf
        for _ in range(12): lo = lab[T].min(1); np.minimum.at(lab, T.ravel(), np.repeat(lo, 3))
        ids, inv = np.unique(lab[T[:, 0]], return_inverse=True); n = len(ids); vl = np.full(len(V), -1); vl[T.ravel()] = np.repeat(inv, 3); c = np.stack([np.bincount(vl[vl >= 0], V[vl >= 0, a], n) for a in range(3)], 1) / np.bincount(vl[vl >= 0], minlength=n)[:, None]
        for M_ in X:
            on = r.random(n) < keep; t = T[on[inv]]; u, t2 = np.unique(t, return_inverse=True); cc = c[vl[u]]; P = (cc + (V[u] - cc) * big) @ M_[:3, :3].T + M_[:3, 3]; m.add(P, t2.reshape(-1, 3), C[u, :3], s.slots[i], U[u], fl.nrm(N[u] @ np.linalg.inv(M_[:3, :3])), C[u, 3])
    g = fl.M(); g.slots = m.slots      # one block per slot instead of thousands
    for i in range(len(m.slots)):
        b = [q for q in m.p if q[5][0] == i]; o = np.cumsum([0] + [len(q[0]) for q in b]); g.p.append((np.concatenate([q[0] for q in b]), np.concatenate([q[1] - q[1].min() + o[j] for j, q in enumerate(b)]) + g.n, *[np.concatenate([q[a] for q in b]) for a in (2, 3, 4, 5)])); g.n += o[-1]
    return g
def sel(rough): return [q for q in trees.names() if not rough or q[2] < ROUGH.get(q[1], 0) and q[3] is None]
if __name__ == "__main__":
    a = sys.argv[1:]; rough = "rough" in a; t0 = time.time(); L = sel(rough)
    for x in a:
        if x.startswith("trees:"): w = x[6:].split(","); L = [q for q in L if any(k in q[0] for k in w)]
    if "sprays" in a:
        sp = sorted({trees.SP[q[1]]["spray"] for q in L}); o = {}
        for s in sp: o.update({f"S_{s}_{i:02d}": m for i, m in enumerate(sprays.make(s))})
        fl.write("sprays", o)
    if any(x.startswith("trees") for x in a):
        with ProcessPoolExecutor(8) as ex: R = dict(ex.map(one, L))
        json.dump({k: v for k, v in R.items()}, open(f"{fl.OUT}/trees_last.json", "w")); print(sum(v["wood"] for v in R.values()), "wood tris")
    for x in a:
        if x.startswith("mirror:"): W_ = x[7:].split(","); o = {"M_" + q[0][2:]: mirror(q, *(() if "hero" in q[0] else (.36, 1.6))) for q in trees.names() if q[0] in W_}; [print(k, m.nt) for k, m in o.items()]; fl.write("quickmirror", o, {k: dict(shape="off", fallback=1., resid=0) for k in o})
    if "lawn" in a: import lawn; fl.write("lawn", lawn.make(rough))
    if "trunk" in a:       # the hidden cylinder: radius 1 m, height 1 m
        t = np.arange(20) / 20 * 6.28319; V = np.concatenate([np.stack([np.cos(t), np.sin(t), t * 0 + z], 1) for z in (-.1, 1.)] + [np.array([[0, 0, 1.]])]); i = np.arange(20); j = (i + 1) % 20; m = fl.M(); m.add(V, np.concatenate([np.stack([i, j, j + 20], 1), np.stack([i, j + 20, i + 20], 1), np.stack([i + 20, j + 20, i * 0 + 40], 1)]), np.full((41, 3), .1), ("vc", "stone"), np.zeros((41, 2))); fl.write("trunk", {"K_trunk": m})
        f = f"{fl.OUT}/trunk.json"; J = json.load(open(f)); q = J["meshes"][0]; q.pop("nocol", None); q.update(shape="none", opt=dict(col=1)); json.dump(J, open(f, "w"))
    if "pit" in a: import small; fl.write("pit", {"L_pit_a": small.pit(611)}, {"L_pit_a": dict(shape="none", fallback=.04)})      # alone: 2 s instead of the 1.6 GB pack
    if "small" in a: import small; fl.write("small", small.make())
    import glob, os; J = {}
    for f in glob.glob(fl.OUT + "/*.json"):
        d = json.load(open(f))
        for r in (d["meshes"] if "meshes" in d else ()):
            if r["name"][0] != "S":
                q = fl.OUT + "/" + r["name"] + ".pl.json"; i = json.load(open(q)) if os.path.exists(q) else None; J[r["name"]] = dict(size=r["size"] if not i else [2 * i["r"], 2 * i["r"], i["h"]], nt=r["nt"], sprays=i and i.get("sprays", 0))
    json.dump(J, open(fl.OUT + "/lib.json", "w")); print(len(J), "plants in lib"); print(f"{time.time()-t0:.1f}s")
