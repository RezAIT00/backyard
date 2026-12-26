"""winrooms.py HOUSE...    the rooms of a street house: size, floor, windows, curtains, in the house's own axes"""
import sys, pickle; R = "C:/Backyard"; sys.path[:0] = [R + "/world/src/STREET", R + "/world"]
import lots
for id in sys.argv[1:]:
    h = pickle.load(open(f"{R}/world/src/STREET/cache/{id}.pkl", "rb")); l = lots.L[id]; print("==", id, {k: l[k] for k in ("x", "y", "rz")}, "z0", round(float(h.z0), 3), "curt", type(getattr(h, "curt", None)).__name__, str(getattr(h, "curt", ""))[:300])
    for i, q in enumerate(h.roomlist): print(i, q["kind"], "front" if q["front"] else "", [round(float(v), 2) for v in q["r"]], "z", round(float(q["zf"]), 2), round(float(q["zc"]), 2), "ext", "".join(k for k in "NSEW" if q["ext"][k]), {k: [(round(float(o["x"]), 2), round(float(o["z0"]), 2), round(float(o["w"]), 2), round(float(o["h"]), 2), o.get("t"), {a: b for a, b in o.items() if a in ("cur", "curtain", "blind", "shade")}) for o in A] for k, A in q["ops"].items()} if i == 0 or 1 and q["ops"] is not h.roomlist[i - 1]["ops"] else "same ops")
