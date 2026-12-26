"""stretch.py EXPORT.json NAMEPART [x y r]: where is a texture pulled? length on the surface against length in the uv, per triangle (tile materials: uv in metres, so 1 = right)"""
import json, sys, numpy as np
E = "C:/Backyard/unreal/export/"; a = sys.argv; J = json.load(open(E + a[1] + ".json")); f = open(E + a[1] + ".bin", "rb"); q = [float(v) for v in a[3:6]]
for r in J["meshes"]:
    if a[2] not in r["name"] or "inst" in r: continue
    at = np.array(r["at"]) * (.01, -.01, .01)
    if q and max(abs(at[0] - q[0]) - r["size"][0], abs(at[1] - q[1]) - r["size"][1]) > q[2] + 5: continue
    f.seek(r["off"]); rd = lambda n, t: np.frombuffer(f.read(n * 4), t); nv, nt = r["nv"], r["nt"]; P = rd(nv * 3, "<f4").reshape(-1, 3) * (.01, -.01, .01) + at; I = rd(nt * 3, "<i4").reshape(-1, 3); rd(nt * 9, "<f4"); U = rd(nt * 6, "<f4").reshape(-1, 3, 2).astype(float); T = P[I]; e1, e2 = T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]; u1, u2 = U[:, 1] - U[:, 0], U[:, 2] - U[:, 0]; dt = u1[:, 0] * u2[:, 1] - u1[:, 1] * u2[:, 0]; ar = np.linalg.norm(np.cross(e1, e2), axis=1); dt = np.where(np.abs(dt) < 1e-12, 1e-12, dt); du = (e1 * u2[:, 1:] - e2 * u1[:, 1:]) / dt[:, None]; dv = (e2 * u1[:, :1] - e1 * u2[:, :1]) / dt[:, None]; lu, lv = np.linalg.norm(du, axis=1), np.linalg.norm(dv, axis=1); s = np.maximum(np.maximum(lu, 1 / np.maximum(lu, 1e-9)), np.maximum(lv, 1 / np.maximum(lv, 1e-9))); c = T.mean(1); k = (s > 3) & (ar > 1e-5)
    if q: k &= np.hypot(c[:, 0] - q[0], c[:, 1] - q[1]) < q[2]
    i = np.where(k)[0]; i = i[np.argsort(-ar[i])][::max(1, len(i) // 14)][:16]; print(r["name"], nt, "triangles, pulled", int(k.sum()), "area m2", round(float(ar[k].sum() / 2), 3))
    for t in i: print("   at", c[t].round(3), "size mm", (np.ptp(T[t], axis=0) * 1000).round(), "m per uv", round(lu[t], 2), round(lv[t], 2))
