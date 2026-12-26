"""split.py EXPORTDIR AREA [min=3.0]    cuts joined meshes of rooms into real pieces before the import (ue_area.py calls it for the areas in its SPLIT list).
Why: Lumen remembers the light of every mesh on a few flat cards (12 per mesh). All furniture or all walls of a room in ONE mesh -> most of it has no card, counts as black for bounced light and mirrors, the room comes out 2 to 3 times too dark.
How: loose parts that touch belong together (a table, a shelf unit); groups longer than min metres are cut in 1.5 m cells, long single parts stay alone; a connected shell (walls) is cut by the side it faces. Nothing moves, no triangle changes. Pieces are called NAME_p00..; running it twice does nothing."""
import sys, os, json, numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
def groups(P, I, big):
    """number of the piece for every triangle"""
    w = np.unique(np.round(P, 1), axis=0, return_inverse=True)[1].ravel(); T = w[I]; n = w.max() + 1; one = np.ones(len(T) * 2)
    l = connected_components(coo_matrix((one, (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), shape=(n, n)), directed=False)[1][T[:, 0]]; l = np.unique(l, return_inverse=True)[1].ravel(); k = l.max() + 1
    X = P[I]; lo = np.full((k, 3), 1e9, np.float32); hi = -lo; np.minimum.at(lo, l, X.min(1)); np.maximum.at(hi, l, X.max(1)); s = hi - lo; long = s.max(1) > big; shell = (np.sort(s, 1)[:, 1] > big)
    key = np.empty(len(I), object); fn = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); ax = np.abs(fn).argmax(1); sg = np.sign(fn[np.arange(len(fn)), ax]).astype(int); d = X.mean(1)[np.arange(len(fn)), ax]
    m = np.where(~long)[0]                                    # small parts: touching ones together
    if len(m):
        a, b = lo[m] - 1, hi[m] + 1; hit = np.ones((len(m), len(m)), bool)
        for i in range(3): hit &= (a[:, None, i] <= b[None, :, i]) & (b[:, None, i] >= a[None, :, i])
        g = connected_components(coo_matrix(hit), directed=False)[1]; gl = np.full((g.max() + 1, 3), 1e9, np.float32); gh = -gl; np.minimum.at(gl, g, lo[m]); np.maximum.at(gh, g, hi[m]); wide = (gh - gl).max(1) > big; cen = (lo[m] + hi[m]) / 2; of = {}
        for i, q in enumerate(m): of[q] = ("g", int(g[i])) + (tuple(np.floor((cen[i, :2] - gl[g[i], :2]) / 150).astype(int).tolist()) if wide[g[i]] else ())
    for t in range(len(I)):
        c = l[t]; key[t] = of[c] if not long[c] else ("s", int(c), int(ax[t]), int(sg[t]), int(round(d[t] / 60))) if shell[c] and s[c].min() > 30 else ("l", int(c))
    u = {}; out = np.array([u.setdefault(x, len(u)) for x in key]); return out, len(u)
def tidy(P, I, g, n):
    """crumbs (under 40 triangles and small) go to the nearest bigger piece"""
    X = P[I]; cnt = np.bincount(g, minlength=n); c = np.stack([np.bincount(g, X.mean(1)[:, i], n) for i in range(3)], 1) / cnt[:, None]; lo = np.full((n, 3), 1e9, np.float32); hi = -lo; np.minimum.at(lo, g, X.min(1)); np.maximum.at(hi, g, X.max(1)); sz = (hi - lo).max(1); sm = (cnt < 40) & (sz < 60); bg = np.where(~sm & (sz < 300))[0]; to = np.arange(n)
    if len(bg):
        for i in np.where(sm)[0]:
            dd = np.linalg.norm(np.maximum(0, np.maximum(lo[bg] - c[i], c[i] - hi[bg])), axis=1); to[i] = bg[dd.argmin()] if dd.min() < 60 else i
    return np.unique(to[g], return_inverse=True)[1].ravel()
def split(exp, A, big=3.0):
    J = json.load(open(f"{exp}/{A}.json"))
    if J.get("split"): print("BY split: already done"); return
    src, dst = f"{exp}/{A}.bin", f"{exp}/{A}.bin.new"; out = []; tris = [0, 0]
    with open(src, "rb") as f, open(dst, "wb") as o:
        def rd(n, t, s): return np.frombuffer(f.read(n * 4), t).reshape(s)
        for r in J["meshes"]:
            f.seek(r["off"]); nv, nt, nu = r["nv"], r["nt"], r.get("nuv", 1); P, I, N, U, C, S = rd(nv * 3, "<f4", (nv, 3)), rd(nt * 3, "<i4", (nt, 3)), rd(nt * 9, "<f4", (nt, 9)), rd(nt * 6 * nu, "<f4", (nu, nt, 6)), rd(nt * 12, "<f4", (nt, 12)), rd(nt, "<i4", (nt,)); tris[0] += nt; g = None
            if "at" in r and max(r["size"]) > big and not (r.get("opt") or {}).get("hidden") and any(k != "glass" for k, _ in r["slots"]):
                g, n = groups(P, I, big * 100); g = tidy(P, I, g, n); n = g.max() + 1
            if g is None or n < 2: q = [(dict(r), P, I, N, U, C, S)]
            else:
                q = []
                for i in range(n):
                    m = np.where(g == i)[0]; v, j = np.unique(I[m], return_inverse=True); us, sj = np.unique(S[m], return_inverse=True); p = P[v]; q.append((dict(r, name=f"{r['name']}_p{i:02d}", nv=len(v), nt=len(m), slots=[r["slots"][k] for k in us], size=((p.max(0) - p.min(0)) / 100).tolist(), cards=24), p, j.reshape(-1, 3).astype("<i4"), N[m], U[:, m], C[m], sj.ravel().astype("<i4")))
                print("BY split", r["name"], "->", n, "pieces, longest", round(max(max(x[0]["size"]) for x in q), 1), "m")
            for h, *arr in q:
                h["off"] = o.tell(); tris[1] += h["nt"]; out.append(h)
                for a in arr: o.write(np.ascontiguousarray(a).tobytes())
    assert tris[0] == tris[1], tris
    J["meshes"] = out; J["split"] = 1; json.dump(J, open(f"{exp}/{A}.json.new", "w")); os.replace(dst, src); os.replace(f"{exp}/{A}.json.new", f"{exp}/{A}.json"); print("BY split", A, "meshes now", len(out), "triangles", tris[1])
if __name__ == "__main__": split(sys.argv[1], sys.argv[2], *[float(x[4:]) for x in sys.argv[3:] if x.startswith("min=")])
