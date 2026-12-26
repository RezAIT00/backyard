"""reads a car GLB with numpy only and refines it: parts(uid, length, drop) -> [(object, material, P, N, UV, I)] nose to -y, on the ground, metres; tess() = curved refinement without cracks"""
import json, struct, math, numpy as np
CT = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4, MAT4=16); nrm = lambda v: v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def parts(f, L, rz=90, drop=()):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; out = []
    def acc(i):
        a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = NC[a["type"]]; d = np.dtype(CT[a["componentType"]]); st = v.get("byteStride", 0)
        return np.stack([np.frombuffer(B, d, c, o + k * st) for k in range(a["count"])]) if st and st != d.itemsize * c else np.frombuffer(B, d, a["count"] * c, o).reshape(-1, c)
    def mat(q):
        if "matrix" in q: return np.array(q["matrix"], float).reshape(4, 4).T
        M = np.eye(4); x, y, z, w = q.get("rotation", [0, 0, 0, 1]); M[:3, :3] = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]) * np.array(q.get("scale", [1, 1, 1])); M[:3, 3] = q.get("translation", [0, 0, 0]); return M
    YZ = lambda P: np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1)
    def walk(i, M):
        q = J["nodes"][i]; M = M @ mat(q)
        if "mesh" in q and not any(d in q.get("name", "") for d in drop):
            for p in J["meshes"][q["mesh"]]["primitives"]: at = p["attributes"]; P = acc(at["POSITION"]).astype(float) @ M[:3, :3].T + M[:3, 3]; N = nrm(acc(at["NORMAL"]).astype(float) @ np.linalg.inv(M[:3, :3])); out.append([q.get("name", ""), J["materials"][p["material"]]["name"], YZ(P), YZ(N), (acc(at["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in at else np.zeros((len(P), 2))) * [1, -1] + [0, 1], acc(p["indices"]).reshape(-1, 3).astype(int)])
        [walk(c, M) for c in q.get("children", [])]
    [walk(i, np.eye(4)) for i in J["scenes"][0]["nodes"]]; A = np.concatenate([o[2] for o in out]); lo, hi = A.min(0), A.max(0); s = L / max((hi - lo)[:2]); a = math.radians(rz); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); c = [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]
    return [(n, m, (P - c) @ R.T * s, N @ R.T, U, I) for n, m, P, N, U, I in out]
def key(P): return np.round(P * 5e4).astype(np.int64)
def edgeid(p):
    """same number for the same edge in space: (T,3) for the edges 01 12 20"""
    k = key(p); h = (k[..., 0] * 73856093) ^ (k[..., 1] * 19349663) ^ (k[..., 2] * 83492791); a, b = h, np.roll(h, -1, 1); return np.unique(np.stack([np.minimum(a, b), np.maximum(a, b)], -1).reshape(-1, 2), axis=0, return_inverse=True)[1].reshape(-1, 3)
def crease(p, deg=35.):
    """normals made new from the faces: smooth where neighbours meet at less than deg, sharp elsewhere (many free models carry one soft normal per corner, then flat strips look swollen and half of a panel falls into shadow)"""
    f = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]); fn = nrm(f); e = nrm(np.roll(p, -1, 1) - p); g = -np.roll(e, 1, 1); w = np.arccos(np.clip((e * g).sum(-1), -1, 1)); id = np.unique(key(p).reshape(-1, 3), axis=0, return_inverse=True)[1].ravel(); T = np.repeat(np.arange(len(p)), 3); o = np.argsort(id, kind="stable"); cu = np.r_[np.nonzero(np.r_[True, np.diff(id[o]) > 0])[0], len(o)]; out = np.zeros((len(o), 3)); W = w.ravel(); lim = math.cos(math.radians(deg))
    for a, b in zip(cu, cu[1:]): c = o[a:b]; F = fn[T[c]]; k = (F @ F.T) >= lim; out[c] = (k * W[c][None]) @ F + 1e-9 * F
    return nrm(out).reshape(p.shape)
def tess(p, n, u, L, alpha=.75, cap=.07, rounds=7, hold=False):
    """p (T,3,3), n (T,3,3), u (T,3,2): splits every edge longer than L (a number, or a function of the middle of the edge), new points lie on the curve given by the normals; both sides of an edge get the same point, so no cracks. hold: open edges stay straight, so two panels keep an even gap"""
    for _ in range(rounds):
        a, b = p, np.roll(p, -1, 1); na, nb = n, np.roll(n, -1, 1); ln = np.linalg.norm(b - a, axis=2); mk = ln > (L((a + b) / 2) if callable(L) else L)
        if not mk.any(): break
        m = (a + b) / 2; d = -(((m - a) * na).sum(2, keepdims=True) * na + ((m - b) * nb).sum(2, keepdims=True) * nb) / 2 * alpha; dl = np.linalg.norm(d, axis=2, keepdims=True); d *= np.minimum(1, cap * ln[..., None] / np.maximum(dl, 1e-12)); id = edgeid(p); c = np.bincount(id.ravel()); D = np.stack([np.bincount(id.ravel(), d[..., i].ravel()) / c for i in range(3)], 1); D[c == 1] *= 0 if hold else 1; m = m + D[id]; nm = nrm(na + nb); um = (u + np.roll(u, -1, 1)) / 2; k = mk.sum(1); X = np.concatenate([p, m], 1), np.concatenate([n, nm], 1), np.concatenate([u, um], 1); out = [[], [], []]
        def take(sel, T_, sh):                                                  # corners 0 1 2, middles 3 4 5 (01 12 20), turned by sh
            if not len(sel): return
            s = sh[:, None]; base = np.arange(3)[None]; ci = (base + s) % 3; ix = np.concatenate([ci, 3 + ci], 1)
            for t in T_: q = ix[:, t]; [o.append(x[sel[:, None], q]) for o, x in zip(out, X)]
        z = np.nonzero(k == 0)[0]; take(z, [[0, 1, 2]], np.zeros(len(z), int)); z = np.nonzero(k == 3)[0]; take(z, [[0, 3, 5], [3, 1, 4], [5, 4, 2], [3, 4, 5]], np.zeros(len(z), int)); z = np.nonzero(k == 1)[0]; take(z, [[0, 3, 2], [3, 1, 2]], np.argmax(mk[z], 1)); z = np.nonzero(k == 2)[0]; take(z, [[0, 3, 2], [3, 4, 2], [3, 1, 4]], (np.argmin(mk[z], 1) + 1) % 3); p, n, u = [np.concatenate(o) for o in out]
    return p, n, u
def rim(p, n):
    """open edges of a panel: returns (edges E: two points (E,2,3)), normals (E,2,3), inward direction (E,2,3) averaged at shared points"""
    id = edgeid(p); c = np.bincount(id.ravel()); T, e = np.nonzero(c[id] == 1); a, b, o = p[T, e], p[T, (e + 1) % 3], p[T, (e + 2) % 3]; N_ = np.stack([n[T, e], n[T, (e + 1) % 3]], 1); d = nrm(b - a); t = o - a; t = nrm(t - (t * d).sum(1, keepdims=True) * d); E = np.stack([a, b], 1); k = key(E).reshape(-1, 3); iv = np.unique(k, axis=0, return_inverse=True)[1].ravel(); w = np.repeat(t[:, None], 2, 1).reshape(-1, 3); s = np.stack([np.bincount(iv, w[:, i]) for i in range(3)], 1); return E, N_, nrm(s[iv]).reshape(-1, 2, 3), (T, e)
def loose(p, I):
    """triangle lists of the pieces that hang together"""
    iv = np.unique(key(p), axis=0, return_inverse=True)[1].ravel(); f = iv[I]; par = list(range(iv.max() + 1))
    def fd(a):
        while par[a] != a: par[a] = par[par[a]]; a = par[a]
        return a
    for a, b, c in f.tolist(): par[fd(a)] = fd(b); par[fd(b)] = fd(c)
    r = np.array([fd(a) for a in f[:, 0].tolist()]); return [np.nonzero(r == q)[0] for q in np.unique(r)]
