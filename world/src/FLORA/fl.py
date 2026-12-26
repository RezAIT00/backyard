"""FLORA mesh container and writer. Meshes go straight into the importer's format (ByImport.BuildMeshes), without Blender.
Film metres, Z up, triangles counter-clockwise from outside. Colours linear."""
import numpy as np, json, os
ROOT = "C:/Backyard"; OUT = ROOT + "/assets/flora/out"; os.makedirs(OUT, exist_ok=True)
nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
class M:
    """add(V, T, col, slot...) col: rgb tint (leaf: factor on the texture, may be over 1; bark: factor; blade: albedo), a: leaf/blade = translucency 0..1, bark = roughness factor"""
    def __init__(s): s.p, s.n = [], 0; s.slots = []
    def add(s, V, T, C=(1, 1, 1), slot=("leaf", "x"), U=None, N=None, a=1.):
        V = np.asarray(V, "f4").reshape(-1, 3); T = np.asarray(T, "i4").reshape(-1, 3); n = len(V)
        if not n or not len(T): return s
        if slot not in s.slots: s.slots.append(slot)
        C = np.broadcast_to(np.asarray(C, "f4"), (n, 3)); A = np.broadcast_to(np.asarray(a, "f4"), (n,)); U = np.zeros((n, 2), "f4") if U is None else np.asarray(U, "f4")
        if N is None: N = normals(V, T)
        s.p.append((V, T + s.n, N.astype("f4"), U, np.concatenate([C, A[:, None]], 1).astype("f4"), np.full(len(T), s.slots.index(slot), "i4"))); s.n += n; return s
    def merge(s, o, X=None, tint=None):
        """adds another M, moved by the 4x4 matrix X"""
        for V, T, N, U, C, S in o.p:
            base = T.min(); V2, N2 = V, N
            if X is not None: V2 = V @ X[:3, :3].T + X[:3, 3]; N2 = nrm(N @ np.linalg.inv(X[:3, :3]))
            s.add(V2, T - base, C[:, :3] if tint is None else C[:, :3] * tint, o.slots[S[0]], U, N2, C[:, 3])
        return s
    def get(s): return [np.concatenate([q[i] for q in s.p]) for i in range(6)]
    @property
    def nt(s): return sum(len(q[1]) for q in s.p)
    def bounds(s): V = np.concatenate([q[0] for q in s.p]); return V.min(0), V.max(0)
def normals(V, T):
    a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; f = np.cross(b - a, c - a); i = T.ravel(); f3 = np.repeat(f, 3, 0); return nrm(np.stack([np.bincount(i, f3[:, k], len(V)) for k in range(3)], 1))
def from_mb(mb, m=None, trans=.6, slot=None):
    """film PLANTS builder (gen.MB) -> M. leaf keys become ('leaf', key); bark/stem/petal/blade become vertex coloured"""
    d = mb.done(); m = m or M(); mats = d["mats"]
    for k, name in enumerate(mats):
        t = d["T"][d["M"] == k]; q, inv = np.unique(t, return_inverse=True); inv = inv.reshape(-1, 3); sm = d["S"][d["M"] == k]
        sl = slot(name) if slot else ("vc", "stem") if name in ("bark", "stem", "wood") else ("vc", name) if name in ("petal", "blade", "soil") else ("leaf", name)
        m.add(d["V"][q], inv, d["C"][q], sl, d["U"][q], None, trans if sl[1] != "stem" else 0.)
    return m
def wish(n, nt):
    """import settings: voxels in the distance, small stand-in mesh for light rays, collision only for trees. resid = KB that never leave the memory (-1 all), as RESID in ue_flora.py: then the import needs no second build"""
    return dict(shape="voxel", fallback=dict(G=.02, S=.06, T=.012).get(n[0], .25) if nt > 1500 else 1., df=0, resid=dict(G=2048, T=8192).get(n[0], -1), **({} if n[0] == "T" else dict(nocol=1)))
def write(pack, meshes, extra=None, only=None):
    """meshes: dict name -> M. Writes OUT/pack.bin + .json"""
    J = dict(area=pack, meshes=[], leaf={}, tile={}, glass={}); off = 0; tot = 0
    with open(f"{OUT}/{pack}.bin", "wb") as f:
        for name, m in meshes.items():
            V, T, N, U, C, S = m.get(); C = C.copy(); leafy = np.array([k[0] == "leaf" for k in m.slots]); cl = np.zeros(len(V), bool)
            for i, k in enumerate(m.slots):
                if k[0] == "leaf": cl[np.unique(T[S == i])] = True
            C[cl, :3] /= 4; i = T.ravel(); buf = [(V * [100, -100, 100]).astype("f4"), T.astype("i4"), (N[i] * [1, -1, 1]).astype("f4"), (U[i] * [1, -1] + [0, 1]).astype("f4"), np.clip(C[i], 0, 1).astype("f4"), S.astype("i4")]
            for b in buf: f.write(b.tobytes())
            J["meshes"].append(dict(name=name, nv=len(V), nt=len(T), off=off, slots=[list(k) for k in m.slots], cscale=1, inst=0, size=(V.max(0) - V.min(0)).round(3).tolist(), **{**wish(name, len(T)), **((extra or {}).get(name, {}))})); off += sum(b.nbytes for b in buf); tot += len(T)
    json.dump(J, open(f"{OUT}/{pack}.json", "w")); print(f"{pack}: {len(meshes)} meshes, {tot} tris, {off/1e6:.0f} MB", flush=True)
