"""Everything the game has in a patch, in film metres. What stands where comes from the game's own levels (levels/LEVEL.json + .xf, written by ue_list.py inside Unreal), the shapes from the exports (unreal/export, assets/flora/out).
load(PATCH) -> W (names and tables), Tree. Cut to the patch box. Where an area was exported again after its last import (names do not fit any more) the export itself is taken, with a note."""
import sys, os, re, json, time, glob, numpy as np
from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components
from concurrent.futures import ThreadPoolExecutor
ROOT = "C:/Backyard"; EXP = ROOT + "/unreal/export"; FO = ROOT + "/assets/flora/out"; LV = ROOT + "/checks/WORLD/inspect/levels"; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
BOX = dict(STORE=((94, -310, -8), (142, -266, 6)), HOME=((-22, -44, -3), (22, 19, 9)), CREEK=((-256, -110, -9), (-218, -72, 1)))
PLANT = ("leaf", "blade", "wood", "life", "soilbit"); F = np.float32; S = np.array([[.01, 0, 0], [0, -.01, 0], [0, 0, .01]]); MAP = ROOT + "/unreal/Backyard/Content/Maps"
def levels(patch):
    f = f"{ROOT}/board/hero/.{patch}.levels"; return open(f).read().split() if os.path.exists(f) else ["CREEKP", "WORLD", "FL_CREEKP"]
def rd(f, off, dt, n): return np.fromfile(f, dt, n, offset=int(off))
def comps(P, I):
    """loose parts of a mesh: corners at the same place (0.1 mm) are one. -> part of each triangle, corners (once each) sorted by part, start of each part"""
    q = np.round(P * 100).astype(np.int64); q -= q.min(0); key = (q[:, 0] << 42) | (q[:, 1] << 21) | q[:, 2]; _, first, w = np.unique(key, return_index=True, return_inverse=True); w = w.ravel(); T = w[I]; n = len(first); a = np.r_[T[:, 0], T[:, 1]]; b = np.r_[T[:, 1], T[:, 2]]
    l = connected_components(coo_matrix((np.ones(len(a), np.int8), (a, b)), shape=(n, n)), directed=False)[1]; u, c = np.unique(l[T[:, 0]], return_inverse=True); vl = np.full(l.max() + 1, -1); vl[u] = np.arange(len(u)); vl = vl[l]; k = np.nonzero(vl >= 0)[0]; k = k[np.random.default_rng(1).permutation(len(k))]; k = k[np.argsort(vl[k], kind="stable")]
    return c.ravel().astype(np.int32), P[first[k]], np.r_[0, np.cumsum(np.bincount(vl[k], minlength=len(u)))]
def few(P, I):
    """a plant is one piece: its lowest corners and some others"""
    v = np.unique(I); z = v[np.argsort(P[v, 2])[:150]]; r = v[np.random.default_rng(1).permutation(len(v))[:250]]; return np.zeros(len(I), np.int32), P[np.r_[z, r]], np.array([0, len(z) + len(r)])
def flora():
    d = {}
    for f in glob.glob(FO + "/*.json"):
        if f.endswith(".pl.json"): continue
        J = json.load(open(f))
        if isinstance(J, dict) and "meshes" in J and os.path.exists(f[:-4] + "bin"):
            for r in J["meshes"]: d[r["name"].replace(".", "_").replace(" ", "_")] = (f[:-4] + "bin", r)
    return d
def quat(q, t, s):
    x, y, z, w = q.T; R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w), 2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w), 2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1).reshape(-1, 3, 3); M = np.zeros((len(q), 3, 4)); M[:, :, :3] = R * s[:, None]; M[:, :, 3] = t; return M
def rot(r, p, y):
    r, p, y = np.radians([r, p, y]); sr, cr, sp, cp, sy, cy = np.sin(r), np.cos(r), np.sin(p), np.cos(p), np.sin(y), np.cos(y); return np.array([[cp * cy, cp * sy, sp], [sr * sp * cy - cr * sy, sr * sp * sy + cr * cy, -sr * cp], [-(cr * sp * cy + sr * sy), cy * sr - cr * sp * sy, cr * cp]]).T
def hm(f): return time.strftime("%H:%M", time.localtime(os.path.getmtime(f)))
def sources(patch, notes):
    """-> [(level, bin, record, matrices Unreal, plant?)]"""
    out = []; FL = flora(); EX = {}; TWO = dict(LAWN=["LAWN", "LAWN_SOIL"], TREES=["TREES", "LITTER"])
    def ex(A):
        if A not in EX: j = f"{EXP}/{A}.json"; EX[A] = {r["name"].replace(".", "_").replace(" ", "_"): r for r in json.load(open(j))["meshes"]} if os.path.exists(j) else {}
        return EX[A]
    late = {}
    for L in levels(patch):
        f = f"{LV}/{L}.json"; um = f"{MAP}/{L}.umap"; g = None
        if os.path.exists(f):
            g = json.load(open(f))["mesh"]; X = np.fromfile(f"{LV}/{L}.xf", F).reshape(-1, 10).astype(float)
            if os.path.getmtime(um) > os.path.getmtime(f): notes.append(f"{L}: imported again {hm(um)} after the list was made {hm(f)}, run inspect.sh list {L}")
            A = {r[0].split("/")[2] for r in g} - {"FLORA"}; bad = [r[0] for r in g if r[2] and r[0].split("/")[2] != "FLORA" and r[0].rsplit("/", 1)[1] not in ex(r[0].split("/")[2])]
            if len(bad) > .02 * len(g): notes.append(f"{L}: {len(bad)} of {len(g)} meshes of the game ({hm(um)}) are not in the export any more, taking the export"); g = None
        if g is not None:
            for path, label, vis, n, t, mats, at in g:
                if not vis: continue
                A, nm = path.split("/")[2], path.rsplit("/", 1)[1]; fl = A == "FLORA"; b, r = FL.get(nm, (None, None)) if fl else (f"{EXP}/{A}.bin", ex(A).get(nm))
                if r is None: notes.append("no shape for " + path); continue
                if n and at >= 0: k = X[at // 10:at // 10 + n]; M = quat(k[:, 3:7], k[:, :3], k[:, 7:])
                elif n:
                    i = f"{FO}/plant/{L}/{label}.inst" if fl else f"{EXP}/{r['name']}.inst"
                    if not os.path.exists(i): notes.append("no copies for " + label); continue
                    M = np.fromfile(i, F).reshape(-1, 4, 4)[:, :3].astype(float)
                else: M = np.zeros((1, 3, 4)); M[0, :, :3] = rot(*t[3:6]) * np.array(t[6:9]); M[0, :, 3] = t[:3]
                if not n and "at" in r and np.abs(M[0, :, 3] - r["at"]).max() > .05 and os.path.getmtime(f"{EXP}/{A}.json") > os.path.getmtime(f): M[0, :, 3] = r["at"]; late[A] = late.get(A, 0) + 1      # exported again: a new shape has a new anchor point, on the old one it stood up to 2 m beside its place
                out.append((L, b, r, M, fl))
        else:
            for A in TWO.get(L, [L]):
                if not ex(A): notes.append("no export " + A)
                for r in ex(A).values():
                    if (r.get("opt") or {}).get("hidden") or r["name"] == "LAWN_walk" or (A in ("TREES", "LIFE", "YARD") and r["name"].endswith("_trunk")): continue
                    if "at" in r: M = np.zeros((1, 3, 4)); M[0, :, :3] = np.eye(3); M[0, :, 3] = r["at"]
                    elif os.path.exists(f"{EXP}/{r['name']}.inst"): M = np.fromfile(f"{EXP}/{r['name']}.inst", F).reshape(-1, 4, 4)[:, :3].astype(float)
                    else: continue
                    out.append((L, f"{EXP}/{A}.bin", r, M, False))
    notes.extend(f"{A}: {n} meshes exported again since the level was read, taken at their new place" for A, n in late.items()); return out
FIBRE = r"coir|fibre|rug_pile|rug_fringe"                                  # tufts that are copied: one body each
CUT = []                                                                  # test: boxes (lo, hi) in which every triangle is taken out
def load(patch, box=None, extra=None, say=print):
    """extra: list of (name, triangles (n,3,3) in film metres) put in on purpose for the test"""
    t0 = time.time(); lo, hi = (np.array(x, float) for x in (box or BOX[patch])); notes = []; heaps = []
    def one(q):
        L, b, r, M, fl = q; nv, nt = r["nv"], r["nt"]
        if not nv or not nt or not os.path.exists(b) or not len(M): return None
        M = np.einsum("ij,njk->nik", S, M); c = M[:, :, 3]; sz = max(r.get("size") or [0]) * 2 * max(1, np.linalg.norm(M[0, :, 0]) * 100); m = ((c > lo - sz - 5) & (c < hi + sz + 5)).all(1) if len(M) > 1 else np.ones(1, bool)
        if not m.any(): return None
        P = rd(b, r["off"], F, nv * 3).reshape(-1, 3); a, z = P.min(0).astype(float), P.max(0).astype(float); w = np.einsum("nij,j->ni", M[:, :, :3], (a + z) / 2) + c; e = np.einsum("nij,j->ni", abs(M[:, :, :3]), (z - a) / 2); m = ((w + e > lo) & (w - e < hi)).all(1)
        if len(M) > 1: m &= ((w > lo) & (w < hi)).all(1)
        if not m.any(): return None
        I = rd(b, r["off"] + nv * 12, np.int32, nt * 3).reshape(-1, 3); nu = r.get("nuv", 1); sl = rd(b, r["off"] + nv * 12 + nt * (12 + 36 + 24 * nu + 48), np.int32, nt); k = (I[:, 0] != I[:, 1]) & (I[:, 1] != I[:, 2]) & (I[:, 0] != I[:, 2]); cut = False
        if len(M) == 1 and ((w - e < lo) | (w + e > hi)).any(): q = np.einsum("ij,nj->ni", M[0, :, :3], P) + M[0, :, 3]; t = q[I]; k &= ((t.max(1) > lo) & (t.min(1) < hi)).all(1); cut = True
        for a_, b_ in CUT if len(M) == 1 else []: t = (np.einsum('ij,nj->ni', M[0, :, :3], P) + M[0, :, 3])[I].mean(1); k &= ~((t > a_) & (t < b_)).all(1)
        I, sl = I[k], sl[k]; kept = np.nonzero(k)[0].astype(np.int32)
        if not len(I): return None
        leafy = fl or any(x[0] in PLANT for x in r["slots"]); c, v, vs = few(P, I) if leafy else comps(P, I)
        if not leafy and len(vs) > 3000 and np.median((np.maximum.reduceat(v, vs[:-1]) - np.minimum.reduceat(v, vs[:-1])).max(1)) < 2.5: heaps.append(f"{r['name']} ({len(vs) - 1})"); c, v, vs = few(P, I); leafy = True      # a heap of fibres or grit (rug, door mat): one body, like a plant. Half a million of 690 000 pieces of HOME were such fibres
        elif not leafy and re.search(FIBRE, r["name"]): c, v, vs = few(P, I); leafy = True
        return dict(T=P[I].reshape(-1, 9), c=c, v=v, vs=vs, sl=sl.astype(np.int16), name=r["name"], area=L, plant=leafy, cut=cut, slots=r["slots"] or [["vc", "?"]], M=M[m], look=(b, r["off"] + nv * 12 + nt * 48, nt, nu, kept))
    for go in range(16):                                                      # an area may write its export just now: half a file is a crash or, worse, wrong shapes. Read again when a file changed meanwhile
        del notes[:], heaps[:]; Q = None; src = []
        try:
            src = sources(patch, notes); st = lambda: {f: os.path.getmtime(f) for q in src for f in (q[1], q[1][:-4] + ".json") if os.path.exists(f)}; s0 = st(); young = [f for f in s0 if f.endswith(".bin") and time.time() - s0[f] < 90 and s0.get(f[:-4] + ".json", 9e9) < s0[f] - 1]
            if not young:
                with ThreadPoolExecutor(8) as ex: Q = [x for x in ex.map(one, src) if x]
                if st() != s0: Q = None
        except (ValueError, OSError, KeyError) as e: say(f"read a file in the middle of being written ({type(e).__name__}: {str(e)[:80]})")
        if Q is not None: break
        say("an export is being written, reading again in 15 s", flush=True); time.sleep(15)
    else: raise SystemExit("the exports never came to rest, nothing checked")
    for n, t in extra or []: t = np.asarray(t, float).reshape(-1, 3); P = (t @ np.linalg.inv(S).T).astype(F); I = np.arange(len(P)).reshape(-1, 3); c, v, vs = comps(P, I); m = np.zeros((1, 3, 4)); m[0, :, :3] = S; Q.append(dict(T=P.reshape(-1, 9), c=c, v=v, vs=vs, sl=np.zeros(len(I), np.int16), name=n, area="TESTOBJ", plant=False, cut=False, slots=[["vc", "test"]], M=m))
    from bvh import Tree
    off = np.r_[0, np.cumsum([len(q["T"]) for q in Q])]; T = np.concatenate([q["T"] for q in Q]); TC = np.concatenate([q["c"] for q in Q]); M = np.concatenate([q["M"] for q in Q]); tm = np.repeat(np.arange(len(Q)), [len(q["M"]) for q in Q]); nc = np.array([len(q["vs"]) - 1 for q in Q]); base = np.r_[0, np.cumsum(nc[tm])]; vo = np.r_[0, np.cumsum([len(q["v"]) for q in Q])]
    W = dict(names=[q["name"] for q in Q], area=[q["area"] for q in Q], plant=np.array([q["plant"] for q in Q]), cut=np.array([q["cut"] for q in Q]), slots=[q["slots"] for q in Q], sl=np.concatenate([q["sl"] for q in Q]), nc=nc, lo=lo, hi=hi, notes=notes, np=int(base[-1]), V=np.concatenate([q["v"] for q in Q]), VS=np.r_[np.concatenate([q["vs"][:-1] + o for q, o in zip(Q, vo)]), vo[-1]])
    W["look"] = [q.get("look") for q in Q]; W["t0"] = off[:-1]
    del Q; t1 = time.time(); tr = Tree(T, off, TC, M, tm, base[:-1]); tr.np = W["np"]; W["pi"] = np.repeat(np.arange(len(tm)), nc[tm]); W["pc"] = np.arange(tr.np) - base[W["pi"]]
    say(f"{patch}: {len(nc)} meshes, {len(tm)} placed, {tr.np} pieces, {len(T) / 1e6:.1f} M triangles, with copies {(off[1:] - off[:-1])[tm].sum() / 1e6:.0f} M, {t1 - t0:.0f} + {time.time() - t1:.0f} s", flush=True); heaps and say("  taken as one heap each: " + ", ".join(sorted(heaps))); [say("  note:", x) for x in sorted(set(notes))[:30]]; return W, tr
