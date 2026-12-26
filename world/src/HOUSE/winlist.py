"""winlist.py    the windows one really sees from the HOME loop (201 m): per house the best three, each from the nearest point of the walk, and the film house itself from outside -> win_loop.json (shots.sh, out checks/HOUSE/win/OUT)"""
import sys, json, numpy as np
OUT = sys.argv[1] if len(sys.argv) > 1 else "now"; R = "C:/Backyard"; sys.argv = ["x", "path=" + R + "/checks/WORLD/inspect/film/home_fwd.json"]
sys.path[:0] = [R + "/world/src/HOUSE"]
import streetwin as W, plan
N = dict(A=3, S6=3, S4=2, B=3, C2=2, S5=3, C1=1, C3=1, N3=1, N5=1, S3=1); O = []
def cam(n, e, at, hf, z=None):
    z = float(plan.surface(*e)) + 1.68 if z is None else z; f = np.array([at[0] - e[0], at[1] - e[1], at[2] - z], float); O.append(dict(name=n, pos=[float(e[0]), float(e[1]), z], fwd=(f / np.linalg.norm(f)).tolist(), up=[0, 0, 1], hfov=float(hf)))
for h, n in N.items():
    A = []
    for w in W.windows(h): a, i, d, f = W.best(w); w.update(big=a, i=i, d=d); A.append(w)
    A.sort(key=lambda w: -w["big"]); seen = set(); k = 0
    for w in A:
        c = (round(w["at"][0], 1), round(w["at"][1], 1), round(w["at"][2], 1))
        if c in seen: continue
        seen.add(c); e = W.Q[w["i"]]; cam(f"{h}_{k}_{w['wall']}_{w['room']}", e, w["at"], min(70, np.degrees(2 * np.arctan(max(1.6, w["w"] * .9) / w["d"])))); print(O[-1]["name"], round(w["d"], 1), "m", w["w"], w["h"], w["size"]); k += 1
        if k == n: break
for n, e, at, hf in (("film_front", (0, -14.5), (0, -8.5, 1.9), 60), ("film_frontL", (-3.2, -12), (-3.2, -8.5, 1.6), 50), ("film_frontR", (4.5, -12), (4.5, -8.5, 1.6), 50), ("film_street", (2, -24), (0, -8.5, 2.6), 40), ("film_yard", (0, 7), (0, 0, 1.7), 65), ("film_yardL", (-3.5, 4), (-3.5, 0, 1.6), 55), ("film_yardR", (4, 4), (4, 0, 1.6), 55)): cam(n, e, at, hf)
json.dump(dict(out=R + "/checks/HOUSE/win/" + OUT, settle=150, measure=20, shots=O), open(R + "/world/src/HOUSE/win_loop.json", "w"), indent=1); print(len(O))
