"""nudge.py   moves flat faces inside a finished export by a few millimetres, for cores that lie in a skin's plane (sources are fixed too, the next bake has it anyway). MESH axis from to, film metres"""
import json, numpy as np; R = "C:/Backyard/unreal/export/"; S = (100, -100, 100)
for m, ax, a, b in (("HALL_core", 0, 2.3, 2.286), ("SHELL_core", 1, -5.78, -5.772)):
    A = m.split("_")[0]; r = next(q for q in json.load(open(f"{R}{A}.json"))["meshes"] if q["name"] == m)
    with open(f"{R}{A}.bin", "r+b") as f:
        f.seek(r["off"]); P = np.frombuffer(f.read(r["nv"] * 12), np.float32).reshape(-1, 3).copy(); k = np.abs(P[:, ax] + r["at"][ax] - a * S[ax]) < .02; P[k, ax] = b * S[ax] - r["at"][ax]; f.seek(r["off"]); f.write(P.tobytes()); print(m, "points moved", int(k.sum()))
