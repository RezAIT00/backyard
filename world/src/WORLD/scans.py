"""scans.py: Megascans pieces for WORLD (assets/ms, Fab Standard licence: never into a public place, so the pictures made from them stay inside assets/ms too).
scans.py  makes the pictures (assets/ms/_made/WORLD/NAME_b.png, _orm.png, _n.png) and the shapes (shapes.npz). props.py and merge.py read them.
Their normal pictures are OpenGL, ours are DirectX: green is turned here. orm = AO, roughness, metal 0"""
import os, glob, json, struct, io, numpy as np
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))).replace("\\", "/"); MS = ROOT + "/assets/ms/"; O = MS + "_made/WORLD/"
LID = dict(lid0=("round_manhole_cover_ukfoedrcw_2k", 1032, 1004, 870, .335, 826), lid1=("round_manhole_cover_uh4jedeg_2k", 1016, 1030, 850, .372, 667))   # picture, centre, radius that is used, that radius in metres, radius of the gap round the lid
THING = dict(hyd0="urban_street_components_hydrant_metal_weathered_vlwjdbbs_mid", hyd1="fire_hydrant_uiuhbegfa_mid", cone0="traffic_cone_vgkwebl_mid", cone1="traffic_cone_vgkxcf3_mid", drain="metal_drain_cover_wcvodge_mid",
             cup0="urban_trash_cup_dirty_paper_old_yjfkaiq_mid", cup1="urban_trash_cup_paper_crumpled_01_ylumejf_mid", news="urban_trash_newspaper_crumpled_01_yeilajv_mid", bag0="urban_trash_bag_paper_crumpled_01_ycwndcg_mid", bag1="urban_trash_bag_paper_crushed_01_ycjodci_mid", cup2="urban_trash_cup_paper_crumpled_02_ylukffq_mid", tray="urban_trash_plate_used_paper_dirty_02_yjjibbg_mid")      # litter in the gutters of the two patches: hero/hgeo.py
def load(name):
    """GLB -> points (m, z up, foot at 0), corner normals (T,3,3), corner uv (v up), pictures"""
    b = open(glob.glob(f"{MS}{name}/*.glb")[0], "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[20 + n + 8:]; from PIL import Image
    def acc(i): a = J["accessors"][i]; v = J["bufferViews"][a["bufferView"]]; t = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}[a["componentType"]]; k = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); st = v.get("byteStride", 0) or np.dtype(t).itemsize * k; return np.stack([np.frombuffer(B, t, k, o + i * st) for i in range(a["count"])])
    P, T, N, U, o = [], [], [], [], 0
    for m in J["meshes"]:
        for q in m["primitives"]: a = q["attributes"]; x = acc(a["POSITION"]); P.append(x); N.append(acc(a["NORMAL"])); U.append(acc(a["TEXCOORD_0"])); T.append(acc(q["indices"]).reshape(-1, 3).astype(int) + o); o += len(x)
    P, N, U, T = (np.concatenate(x) for x in (P, N, U, T)); r = lambda v: np.stack([v[:, 0], -v[:, 2], v[:, 1]], 1); P = r(P).astype(float) * (.01 if np.ptp(P, axis=0).max() > 3 else 1.); N = r(N).astype(float); c = (P.min(0) + P.max(0)) / 2; P -= [c[0], c[1], P[:, 2].min()]
    def im(t): v = J["bufferViews"][J["images"][J["textures"][t["index"]]["source"]]["bufferView"]]; a = v.get("byteOffset", 0); return np.asarray(Image.open(io.BytesIO(B[a:a + v["byteLength"]])).convert("RGB"))
    M = J["materials"][0]; p = M["pbrMetallicRoughness"]; return P[T], N[T], U[T] * [1, -1] + [0, 1], im(p["baseColorTexture"]), im(p["metallicRoughnessTexture"]), im(M["normalTexture"])
def mat(k, **o): return dict(base=f"{O}{k}_b.png", orm=f"{O}{k}_orm.png", n=f"{O}{k}_n.png", tile=1, tint=[1, 1, 1], var=.04, var_size=60, bump=1, metal=0, **o)
if __name__ == "__main__":
    import cv2; os.makedirs(O, exist_ok=True); G = {}
    def out(k, b, ao, ro, n, size=1024):
        """b, n in RGB; n still OpenGL"""
        f = lambda i: cv2.resize(i, (size, size), interpolation=cv2.INTER_AREA) if i.shape[0] != size else i; n = n.astype(np.float32) / 127.5 - 1; n = np.where((n[..., 2:] < .05) | (np.linalg.norm(n, axis=2, keepdims=True) < .5), np.float32([0, 0, 1]), n); n = f(n); n /= np.linalg.norm(n, axis=2, keepdims=True); n[..., 1] *= -1; ao, ro = f(ao), f(ro)
        cv2.imwrite(f"{O}{k}_b.png", f(b)[..., ::-1]); cv2.imwrite(f"{O}{k}_orm.png", np.stack([np.zeros_like(ao), ro, ao], 2)); cv2.imwrite(f"{O}{k}_n.png", np.clip((n[..., ::-1] + 1) * 127.5 + .5, 0, 255).astype(np.uint8)); print(k, "colour", f(b).reshape(-1, 3).mean(0).round(), "rough", ro.mean().round(), "ao", ao.mean().round())
    for k, (d, cx, cy, r, R, gap) in LID.items():
        I = {q: cv2.imread(glob.glob(f"{MS}{d}/*_{q}.jpg")[0]) for q in ("BaseColor", "AO", "Roughness", "Normal", "Displacement")}; w = min(r + 24, cx, cy, 2048 - cx, 2048 - cy); s = (slice(cy - w, cy + w), slice(cx - w, cx + w)); out(k, I["BaseColor"][s][..., ::-1], I["AO"][s][..., 0], I["Roughness"][s][..., 0], I["Normal"][s][..., ::-1])
        h = I["Displacement"][s][..., 0].astype(np.float32); y, x = np.mgrid[-w:w, -w:w]; e = np.hypot(x, y); lid = e < gap - 8; m = lid.astype(np.float32); g = lambda a: cv2.GaussianBlur(a, (0, 0), 90); low = np.where(lid, g(h * m) / np.maximum(g(m), 1e-3), np.median(h[(e > gap + 12) & (e < r)]))        # the scan lies a little hollow: flatten the lid, keep its pattern
        h = cv2.GaussianBlur(h - low, (0, 0), 2.0) * np.clip((r - e) / 14, 0, 1) / 255 * .045
        n = 176; t = np.linspace(-1, 1, n + 1); a, b = np.meshgrid(t, t); q = np.maximum(np.abs(a), np.abs(b)); l = np.maximum(np.hypot(a, b), 1e-9); a, b = a * q / l, b * q / l; H_ = cv2.remap(np.clip(h, -.012, .006), (w + a * r).astype(np.float32), (w - b * r).astype(np.float32), 1)     # square net bent into a disc
        G[k + "_P"] = np.stack([a * R, b * R, H_], 2); G[k + "_U"] = np.stack([.5 + a * r / (2 * w), .5 + b * r / (2 * w)], 2); print("  relief mm", (H_.min() * 1e3).round(1), (H_.max() * 1e3).round(1))
        if k == "lid0":                                                      # plain rough iron for grates and valve lids, sewn together from the smooth plate of this lid
            a = slice(612, 1392), slice(916, 1164); S = [I["BaseColor"][a][..., ::-1], np.dstack([I["AO"][a][..., 0], I["Roughness"][a][..., 0], I["AO"][a][..., 0]]), I["Normal"][a][..., ::-1]]; Z = np.concatenate(S, 2).astype(np.float32); mu = Z.reshape(-1, 9).mean(0); N_ = 1024; q = 176; o = np.zeros((N_, N_, 9), np.float32); W = np.zeros((N_, N_, 1), np.float32); f = np.hanning(q + 2)[1:-1]; f = np.outer(f, f)[..., None].astype(np.float32); rg = np.random.default_rng(4)
            for y0 in range(0, N_, 64):
                for x0 in range(0, N_, 64): i, j = rg.integers(0, Z.shape[0] - q), rg.integers(0, Z.shape[1] - q); yy, xx = np.ix_((y0 + np.arange(q)) % N_, (x0 + np.arange(q)) % N_); o[yy, xx] += (Z[i:i + q, j:j + q] - mu) * f; W[yy, xx] += f ** 2
            o = np.clip(o / np.sqrt(W) + mu, 0, 255).astype(np.uint8); out("iron", o[..., :3], o[..., 3], o[..., 4], o[..., 6:])
    for k, d in THING.items(): P, N, U, b, m, n = load(d); out(k, b, m[..., 0], m[..., 1], n, 512 if k in ("cup0", "cup1", "cup2", "news", "bag0", "bag1", "tray") else 1024); G[k + "_P"], G[k + "_N"], G[k + "_U"] = P, N, U; print("  size", np.ptp(P.reshape(-1, 3), axis=0).round(3), len(P))
    np.savez_compressed(O + "shapes.npz", **{k: v.astype(np.float32) for k, v in G.items()})
