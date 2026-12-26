"""faults.py [float|zfight|poke|holes] [n]: what the inspector's tool found in the grocer, in shop coordinates (u right, v into the house, w up).  First: cd unreal/tools; ./inspect.sh STORE float zfight"""
import json, sys, collections, numpy as np; R = "C:/Backyard"; W = np.linalg.inv(np.array(json.load(open(R + "/world/src/TOWN/shells.json"))["grocer"]["matrix_uvw_to_film"])); k = sys.argv[1] if len(sys.argv) > 1 else "float"; n = int(sys.argv[2]) if len(sys.argv) > 2 else 40
L = [q for q in json.load(open(f"{R}/checks/WORLD/inspect/STORE_{k}.json")) if "GROCER:" in q["a"] + q["b"]]; c = collections.defaultdict(list); s = lambda x: x.split(":")[1].replace("GROCER_", "")
for q in L: c[s(q["a"]).rstrip("0123456789_") + (" / " + s(q["b"]) if k != "float" else ""), q["mat"].split("|")[-1]].append(q)
print(len(L), "findings,", len(c), "kinds")
for (a, m), v in sorted(c.items(), key=lambda x: -max(q["score"] for q in x[1]) * 1)[:n]:
    print(f"{a[:46]:46s} {m[:16]:16s} x{len(v):3d}", " | ".join("(%.2f %.2f %.2f) %s gap %.0f mm" % (*(W @ [*q["at"], 1])[:3], "x".join(f"{x:.2f}" for x in q["size"]), q["gap"] * 1000) for q in sorted(v, key=lambda q: -q["score"])[:3]))
