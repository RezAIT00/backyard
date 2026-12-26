"""drops.py: finds, on STREET's finished house walls, the place where the power line comes in -> drops.json [[pole, x, y, z, nx, ny, ground z], ...]. Run again when STREET moves a house. ~10 s"""
import json, math, sys, os, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); import props as PR; from shapes import *
E = ROOT + "/unreal/export/"; J = json.load(open(E + "STREET.json")); f = open(E + "STREET.bin", "rb"); L = json.load(open(ROOT + "/world/src/STREET/lots.json"))["houses"]; M = {m["name"]: m for m in J["meshes"]}; PR.poles(); out = []
top = {k: v["sec"] for k, v in PR.PL.items()}
for h in L:
    m = M.get(f"STREET_{h['id']}_wall")
    if not m or "at" not in m or h["id"][0] == "D" or h["id"] in ("C1", "C2", "C3", "B", "S7"): continue
    f.seek(m["off"]); P = np.frombuffer(f.read(m["nv"] * 12), np.float32).reshape(-1, 3).astype(float) + m["at"]; P = P * [.01, -.01, .01]; a = math.radians(h["rz"]); u, v = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); q = P[:, :2] - [h["x"], h["y"]]; X, Y, Z = q @ u, q @ v, P[:, 2]; g = float(plan.z(h["x"], h["y"])); best = None
    for ax, sg in ((0, 1), (0, -1), (1, 1), (1, -1)):                        # wall faces
        A_, B_ = (X, Y) if ax == 0 else (Y, X); hw = (h["w"], h["d"]) if ax == 0 else (h["d"], h["w"]); 
        for s2 in (1, -1):
            b = s2 * (hw[1] / 2 - .55); m1 = (np.abs(B_ - b) < .55) & (np.abs(A_ - sg * hw[0] / 2) < .5)
            if m1.sum() < 6: continue
            zt = np.percentile(Z[m1], 98); m2 = m1 & (Z > zt - 1.2) & (Z < zt - .1); face = np.max(sg * A_[m2]) if m2.any() else np.max(sg * A_[m1]); lx, ly = (sg * (face + .01), b) if ax == 0 else (b, sg * (face + .01)); p = np.array([h["x"], h["y"]]) + u * lx + v * ly; n = (u if ax == 0 else v) * sg; z = min(zt - .30, g + 6.4)
            for k, t in top.items():
                d = t[:2] - p; D = np.hypot(*d)
                if D > 46 or n @ d / D < .25: continue
                # the wire must not cross the house itself
                c = D + (6 if z - g < 2.6 else 0) + 5 * (1 - n @ d / D) + (4 if s2 * 0 else 0)
                if best is None or c < best[0]: best = (c, [k, *map(float, p), float(z), *map(float, n), float(plan.z(*p))], D)
    if best: out.append(best[1]); print(h["id"], best[1][0], round(best[2], 1), "m, height", round(best[1][3] - g, 2), end=" | ")
json.dump(out, open(H + "/drops.json", "w")); print("\n", len(out), "drops")
