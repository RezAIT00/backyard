"""scanned tree feet (Objaverse, CC-BY, see assets/CREDITS.md) -> assets/creek/feet/NAME.npz: a grid round the trunk and out over the root flare, trunk radius 1 at the top, scan's own ground at z = 0.
assets/WORLD_py/Scripts/python.exe feet.py [probe|make] [NAME ..]      rays with embree, no Blender"""
import sys, os, json, struct, io, numpy as np, time
from PIL import Image
R = "C:/Backyard"; OB = R + "/assets/other/objaverse/"; OUT = R + "/assets/creek/feet/"; os.makedirs(OUT, exist_ok=True)
ID = dict(t07="5741fb8e4fe6430f95b41f2e50066fee", t08="6d790f49abe145a29ddb30e3f082d6a2", t09="79e169c9dea74e6b9905d5cfb4b433ca", t15="eedbce8757f54374a5f1b7f34c3feead", t25="a4701fddd2a248bd87c38e1aecf90526", beech="370e9dc12784494f9166f8be12c44ef6", mossy="f2bebd100dc94f9c8745a47dcf004661", pine="481dec023faa4edd900784f7862e9e1a", birch="6fdbf160d2ee4e058da7b16d4443f33c", hon="420e9076623e4806bbe4d30853bb3bff")
CT = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = dict(SCALAR=1, VEC2=2, VEC3=3, VEC4=4)
def glb(p):
    """-> verts (n,3) Z up, tris, linear colour per vertex. All pieces in one"""
    b = open(p, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]
    def acc(i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); c = NC[a["type"]]; t = CT[a["componentType"]]; s = v.get("byteStride", 0); sz = np.dtype(t).itemsize * c; return (np.frombuffer(D, t, a["count"] * c, o).reshape(-1, c) if s in (0, sz) else np.stack([np.frombuffer(D, t, c, o + s * k) for k in range(a["count"])]))
    im = []
    for q in J.get("images", []): v = J["bufferViews"][q["bufferView"]]; a = np.asarray(Image.open(io.BytesIO(D[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB"), np.float32) / 255; im.append(np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4))
    W = {}
    def walk(i, M):
        q = J["nodes"][i]; L = np.eye(4)
        if "matrix" in q: L = np.array(q["matrix"], float).reshape(4, 4).T
        else:
            if "scale" in q: L = np.diag([*q["scale"], 1.])
            if "rotation" in q: x, y, z, w = q["rotation"]; Q = np.eye(4); Q[:3, :3] = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]; L = Q @ L
            if "translation" in q: T = np.eye(4); T[:3, 3] = q["translation"]; L = T @ L
        M = M @ L; "mesh" in q and W.setdefault(q["mesh"], M); [walk(c, M) for c in q.get("children", [])]
    [walk(i, np.eye(4)) for i in J["scenes"][J.get("scene", 0)]["nodes"]]; V, F, C, k = [], [], [], 0; Y = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0.]])
    for mi, M in W.items():
        for pr in J["meshes"][mi]["primitives"]:
            v = acc(pr["attributes"]["POSITION"]).astype(float) @ M[:3, :3].T + M[:3, 3]; f = acc(pr["indices"]).reshape(-1, 3).astype(np.int64) if "indices" in pr else np.arange(len(v)).reshape(-1, 3); c = np.full((len(v), 3), .1); t = J["materials"][pr.get("material", 0)].get("pbrMetallicRoughness", {}).get("baseColorTexture")
            if t and "TEXCOORD_0" in pr["attributes"]: a = im[J["textures"][t["index"]]["source"]]; u = acc(pr["attributes"]["TEXCOORD_0"]).astype(float); h, w = a.shape[:2]; c = a[np.clip((u[:, 1] % 1.0000001 * h).astype(int), 0, h - 1), np.clip((u[:, 0] % 1.0000001 * w).astype(int), 0, w - 1)]
            V.append(v @ Y.T); F.append(f + k); C.append(c); k += len(v)
    return np.concatenate(V), np.concatenate(F), np.concatenate(C)
def probe(k):
    V, F, C = glb(OB + ID[k] + ".glb"); lo, hi = V.min(0), V.max(0); H = hi[2] - lo[2]; print(k, "size", (hi - lo).round(2).tolist(), "tris", len(F))
    for f in np.arange(.05, 1, .075):
        q = V[np.abs(V[:, 2] - lo[2] - f * H) < .008 * H]
        if len(q) < 20: continue
        c = np.median(q[:, :2], 0); r = np.hypot(*(q[:, :2] - c).T); print("   ", round(float(f), 3), len(q), "c", ((c - lo[:2]) / H).round(3).tolist(), "r10/50/90 of H", (np.percentile(r, [10, 50, 90]) / H).round(3).tolist())
# join = height (share of the scan) where the generated trunk takes over; the scan is cut there. axis = heights the trunk's line is fitted to
CUT = dict(t07=(.62, .30, .62), t08=(.62, .32, .62), t09=(.62, .32, .62), t15=(.60, .30, .60), t25=(.60, .30, .60), mossy=(.76, .45, .76), pine=(.93, .35, .93), hon=(.80, .40, .85), beech=(.36, .26, .36))
NT, NR = 288, 210                                         # round, down
def circle(q):
    """centre and radius of the best circle through 2D points, outliers dropped"""
    k = np.ones(len(q), bool)
    for _ in range(4): A = np.c_[2 * q[k], np.ones(k.sum())]; s = np.linalg.lstsq(A, (q[k] ** 2).sum(1), rcond=None)[0]; c = s[:2]; r = np.sqrt(max(s[2] + c @ c, 1e-9)); e = np.abs(np.hypot(*(q - c).T) - r); k = e < max(np.percentile(e, 75), 1e-6) * 1.6
    return c, r
def make(k):
    import trimesh, cv2; t0 = time.time(); V, F, C = glb(OB + ID[k] + ".glb"); lo, hi = V.min(0), V.max(0); H = hi[2] - lo[2]; V = (V - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) / H; cut, h0, h1 = CUT[k]
    for _ in range(3):                                    # turn it until the trunk stands upright
        P = []
        for h in np.linspace(h0, h1, 9):
            q = V[np.abs(V[:, 2] - h) < .012]; m = np.median(q[:, :2], 0) if not P else P[-1][:2]; q = q[np.hypot(*(q[:, :2] - m).T) < (.45 if not P else 1.7 * P[-1][3])]; c, r = circle(q[:, :2]); P.append((*c, h, r))
        P = np.array(P); d = np.array([np.polyfit(P[:, 2], P[:, 0], 1)[0], np.polyfit(P[:, 2], P[:, 1], 1)[0], 1.]); d /= np.linalg.norm(d); v = np.cross(d, [0, 0, 1.]); s_ = np.linalg.norm(v); K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]]); Rm = np.eye(3) + K + K @ K * ((1 - d[2]) / max(s_ * s_, 1e-12)); c0 = np.array([*P[-1][:2], 0]); V = (V - c0) @ Rm.T
    R0 = float(np.median(P[-3:, 3])); V /= R0; cutz = P[-1][2] / R0; T = trimesh.Trimesh(V, F, process=False); ray = trimesh.ray.ray_pyembree.RayMeshIntersector(T, scale_to_box=False)
    def shoot(O, D): hit, tri = np.full(len(O), np.nan), np.full(len(O), -1); loc, ir, it = ray.intersects_location(O, D, multiple_hits=False); hit[ir] = np.linalg.norm(loc - O[ir], axis=1); tri[ir] = it; return hit, tri
    th = np.arange(NT) / NT * 2 * np.pi; cs = np.stack([np.cos(th), np.sin(th), 0 * th], 1); far = 3.3; O = np.concatenate([np.c_[cs[:, :2] * r, np.full(NT, 40.)] for r in (2.6, 3.0, 3.4)]); h, _ = shoot(O, np.tile([0, 0, -1.], (len(O), 1))); g = np.c_[O[:, :2], 40 - h]; g = g[np.isfinite(h)]; kk = np.ones(len(g), bool)
    for _ in range(5): A = np.c_[g[:, :2], np.ones(len(g))]; pl = np.linalg.lstsq(A[kk], g[kk, 2], rcond=None)[0]; e = g[:, 2] - A @ pl; kk = np.abs(e) < 1.5 * np.median(np.abs(e)) + .02      # the scan's own ground, a tilted plane
    zg = pl[2]; rc, zc = 2.5, zg + 2.5                      # rays: level at the trunk, then a fan round a ring outside, then straight down
    L1 = max(cutz - zc, .4); L2 = np.pi / 2 * 1.9; L3 = 1.0; n1 = int(NR * L1 / (L1 + L2 + L3)); n1 = int(np.clip(n1, 40, 90)); n3 = 26; n2 = NR - n1 - n3; zz = np.linspace(cutz, zc, n1, endpoint=False); O, D = [], []
    for z in zz: O.append(np.c_[cs[:, :2] * rc, np.full(NT, z)]); D.append(-cs)
    for f in np.linspace(0, np.pi / 2, n2): O.append(np.c_[cs[:, :2] * rc, np.full(NT, zc)]); D.append(-cs * np.cos(f) + [0, 0, -np.sin(f)])
    for r in np.linspace(rc, far + .5, n3 + 1)[1:]: O.append(np.c_[cs[:, :2] * r, np.full(NT, zc)]); D.append(np.tile([0, 0, -1.], (NT, 1)))
    O, D = np.concatenate(O), np.concatenate(D); h, tri = shoot(O, D); gp = (O[:, 2] - pl[2] - O[:, :2] @ pl[:2]) / np.maximum(D[:, :2] @ pl[:2] - D[:, 2], 1e-9); gp = np.where((D[:, 2] < -.05) & (gp > 0) & (gp < 9), gp, np.nan); hole = ~np.isfinite(h) | (np.isfinite(gp) & (np.nan_to_num(h, nan=99) > gp + .35)); h = np.where(hole, gp, h)      # beyond the edge of the scan: its ground plane
    d = h.reshape(NR, NT); col = np.where((tri >= 0)[:, None], C[F[np.maximum(tri, 0)]].mean(1), np.nan).reshape(NR, NT, 3); miss = np.isnan(d).mean()
    def med(a, w): b = np.concatenate([a[:, -w:], a, a[:, :w]], 1).astype(np.float32); b = np.pad(b, ((w, w), (0, 0)), "edge"); q = b.copy(); q = np.stack([np.roll(np.roll(b, i, 0), j, 1) for i in range(-w, w + 1, max(1, w // 3)) for j in range(-w, w + 1, max(1, w // 3))]); return np.nanmedian(q, 0)[w:-w, w:-w]
    big = med(d, 12); d = np.where(np.isnan(d), big, d); big = np.where(np.isnan(big), np.nanmedian(big, 1, keepdims=True), big); d = np.where(np.isnan(d), big, d); green = (np.nan_to_num(col[..., 1]) > 1.18 * np.nan_to_num(col[..., 0], nan=1)) & (k != "mossy"); out_ = (big - d > (np.where(green, .10, .45) if k != "mossy" else .17)); out_ = cv2.dilate(out_.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0      # leaves and twigs in front of the bark: sharp steps towards the eye
    d = np.where(out_, big, d); d = med(d, 1); m_ = np.isnan(col[..., 0]) | out_; col[m_] = np.nan; cb = np.stack([med(col[..., i], 12) for i in range(3)], -1); cb = np.where(np.isnan(cb), np.nanmedian(cb, (0, 1)), cb); col = np.where(np.isnan(col), cb, col); P = (O + D * np.nan_to_num(d, nan=2.).reshape(-1, 1)).reshape(NR, NT, 3)
    w = 1 - np.clip((P[..., 2] - zg) / 2.2, 0, 1); w = w * w * (3 - 2 * w); P[..., 2] = P[..., 2] - zg - (P[..., 0] * pl[0] + P[..., 1] * pl[1]) * w; rr = np.hypot(P[..., 0], P[..., 1]); np.savez(OUT + k + ".npz", P=P.astype("f4"), C=np.clip(col, 0, 1).astype("f4")); print(k, "upright, trunk radius/scan height", round(R0, 3), "join at", round(float(P[0, :, 2].mean()), 2), "slope", pl[:2].round(2).tolist(), "missed", round(float(miss), 3), "leaves", round(float(out_.mean()), 3), "r at z=.15:", np.percentile(rr[(np.abs(P[..., 2] - .15) < .05)], [5, 50, 95]).round(2).tolist(), "top r", rr[0].min().round(2), rr[0].max().round(2), f"{time.time()-t0:.1f}s", flush=True)
if __name__ == "__main__" and sys.argv[1] == "probe":
    for k in sys.argv[2:] or ID: probe(k)
if __name__ == "__main__" and sys.argv[1] == "make":
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(3) as ex: list(ex.map(make, sys.argv[2:] or list(CUT)))
