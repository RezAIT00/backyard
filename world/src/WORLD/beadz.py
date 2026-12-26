"""beadz.py   measures the finished concrete round every storm drain (from the export WORLD.bin) and writes beadz.npz; props.py bead() lays the mortar on exactly that surface. Run again when kerbs or drains change: geo.py, merge.py, beadz.py, props.py, merge.py
One bead shape for all could not work: the kerbs differ by up to 12 mm, at one drain it stood out of the kerb like a tooth, at the next the kerb came through it (STORE 99)."""
import sys, os, json, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); sys.path[:0] = [H, H + "/.."]; os.chdir(H); t0 = time.time()
import props as W
D = W.drain_spots(); C = np.array([[d[0], d[1]] for d in D], float); T = [[] for _ in D]; names = set(); J = []
for a, pre in (("WORLD", "WORLD_"), ("HH_WORLD", "HH_"), ("HS_WORLD", "HS_")): J += [(f"{W.ROOT}/unreal/export/{a}.bin", r) for r in json.load(open(f"{W.ROOT}/unreal/export/{a}.json"))["meshes"] if r["name"].startswith(pre) and "inst" not in r and any(k in r["name"] for k in ("_kerb_", "_ground_", "_road_", "_pave", "_slab"))]
for b, r in J:
    with open(b, "rb") as f: f.seek(r["off"]); P = np.frombuffer(f.read(r["nv"] * 12), np.float32).reshape(-1, 3).astype(float); I = np.frombuffer(f.read(r["nt"] * 12), np.int32).reshape(-1, 3)
    P = (P + np.array(r.get("at", [0, 0, 0]))) * [.01, -.01, .01]; lo, hi = P[:, :2].min(0) - 1, P[:, :2].max(0) + 1
    for i, c in enumerate(C):
        if (c < lo).any() or (c > hi).any(): continue
        k = (np.abs(P[:, :2] - c).max(1) < 1.0)[I].any(1)
        if k.any(): T[i].append(P[I[k]]); names.add(r["name"])
OFF = np.r_[np.arange(0, .040, .001), np.arange(.040, .101, .004)]; out = []
for i, (x, y, a_, nx, ny) in enumerate(D):
    M = W.gratem(x, y, nx, ny); t = np.concatenate(T[i]); L = (t - M[:3, 3]) @ M[:3, :3]; p, s = W.beadline(); Q = p[:, None] + s[:, None] * OFF[None, :, None]; Z = np.full(Q.shape[:2], np.nan)
    a, b, c = L[:, 0], L[:, 1], L[:, 2]; d = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0]); g = np.abs(d) > 1e-10; a, b, c, d = a[g], b[g], c[g], d[g]
    for j in range(Q.shape[0]):
        q = Q[j][:, None]; u = ((q[..., 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (q[..., 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / d; v = ((b[:, 0] - a[:, 0]) * (q[..., 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (q[..., 0] - a[:, 0])) / d
        z = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6), a[:, 2] + u * (b[:, 2] - a[:, 2]) + v * (c[:, 2] - a[:, 2]), -9.); z = np.where(z > .30, -9., z).max(1); Z[j] = np.where(z > -.03, z, np.nan)
    out.append(Z); up = s[:, 1] > .5; e = np.array([OFF[np.isfinite(z)][0] if np.isfinite(z).any() else np.nan for z in Z]); print(i, round(x, 1), round(y, 1), "triangles", len(t), "| rim starts up", np.nanmin(e[up]).round(3), np.nanmax(e[up]).round(3), "rest", np.nanmin(e[~up]).round(3), np.nanmax(e[~up]).round(3), "none", int(np.isnan(e).sum()), "| height at 30 mm: up", np.nanmin(Z[up][:, 30]).round(3), np.nanmax(Z[up][:, 30]).round(3), "rest", np.nanmin(Z[~up][:, 30]).round(3), np.nanmax(Z[~up][:, 30]).round(3))
np.savez(H + "/beadz.npz", Z=np.array(out), OFF=OFF, at=C); print(sorted(names)[:20], round(time.time() - t0), "s")
