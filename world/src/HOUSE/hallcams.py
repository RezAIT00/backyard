"""hallcams.py OUT.json FOLDER    cameras of HOME 102: the very frames of the walk films h3 (place, look, exposure from eye.csv and frames.csv), and the film cameras of living room and kitchen that must stay as they are"""
import sys, csv, json, math, numpy as np
R = "C:/Backyard"; F = R + "/checks/WORLD/inspect/film/h3_"; S = []
for d, T in (("rev", (98.5, 99.5, 100.25, 100.75, 101.25, 101.75, 102.25)), ("fwd", (32.5, 33.25, 34., 35.75, 36.25))):
    E = list(csv.DictReader(open(F + d + "/eye.csv"))); V = list(csv.DictReader(open(F + d + "/frames.csv"))); t = np.cumsum([float(r["dt"]) for r in E])
    for a in T:
        j = int(np.searchsorted(t, a)); e = E[j]; p, y = math.radians(float(e["pitch"])), math.radians(float(e["yaw"])); S.append(dict(name=f"{d}_{int(a * 100)}", pos=[float(e[k]) for k in "xyz"], fwd=[math.cos(p) * math.cos(y), math.cos(p) * math.sin(y), math.sin(p)], up=[0, 0, 1], hfov=90, ev=float(V[min(j, len(V) - 1)]["ev"]), open=["HOUSE_front"] if d == "rev" or a > 36 else []))
r = json.load(open(R + "/world/src/HOUSE/film.json")); S += [s for s in r["shots"] if s["name"] in ("f0005", "f0330", "h_far", "h_kit")]
json.dump(dict(out=sys.argv[2], settle=240, measure=30, open=[], shots=S), open(sys.argv[1], "w"), indent=1); print(len(S))
