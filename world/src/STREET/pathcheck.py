"""C:/Python314/python.exe pathcheck.py   after the bake, before the import: does every garden path end at the pavement, does it stay as long as planned, is the gate free? Exit code 1 if not"""
import json, os, sys, numpy as np; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); sys.path.insert(0, H + "/../.."); import lots, plan
R = H + "/../../../unreal/export/STREET"; d = json.load(open(R + ".json")); M = {m["name"]: m for m in d["meshes"]}; b = np.memmap(R + ".bin", np.uint8, "r"); bad = []
def pts(n): m = M[n]; return (np.frombuffer(b[m["off"]:m["off"] + m["nv"] * 12].tobytes(), np.float32).reshape(-1, 3) + np.array(m["at"])) * [.01, -.01, .01]
for q in lots.paths():
    i = q["id"]; l = lots.L.get(i); n = f"STREET_path_{i}"
    if n not in M or not l: print("no mesh", i); continue
    p = pts(n); e, s = np.array(q["line"][-1]), np.array(q["line"][0]); u = (e - s) / np.linalg.norm(e - s); a = (p[:, :2] - e) @ u; over = plan.edge(lots.road(l))["back"] - plan.dist(plan.ROADS[lots.road(l)]["line"], p[:, 0], p[:, 1])[0].min(); lng = -a.min() - np.linalg.norm(e - s)
    if over > .10 or a.max() > .45 or lng > 1.2: bad.append((i, "over the pavement edge m", round(float(over), 2), "beyond its end m", round(float(a.max()), 2), "longer at the house m", round(float(lng), 2)))
for i in lots.GATE:
    q = [x for x in lots.paths() if x["id"] == i][0]; e, s = np.array(q["line"][-1]), np.array(q["line"][0]); u = (e - s) / np.linalg.norm(e - s); r = np.array([u[1], -u[0]]); f = pts(f"STREET_{i}_fence"); v = f[:, :2] - e; k = (np.abs(v @ u) < .6) & (np.abs(v @ r) < .55) & (f[:, 2] > plan.z(f[:, 0], f[:, 1]) + .15)
    if k.any(): bad.append((i, "fence in the gateway, points", int(k.sum())))
print("paths ok" if not bad else "PATHS BAD"); [print(" ", x) for x in bad]; sys.exit(bool(bad))
