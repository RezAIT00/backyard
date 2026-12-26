"""footprint of the shoe repair shop + smaller car park for WORLD.  ./bl.sh - ../../world/src/TOWN/hero/fp.py"""
import sys, json; sys.path[:0] = [r"C:/Backyard/world/src/TOWN"]
import kit, block, places; from kit import RT
f = RT + "/world/src/TOWN/footprints.json"; L = [q for q in json.load(open(f)) if q["name"] != "cobbler"]; g = next(q for q in L if q["name"] == "grocer"); b = block.Bld("cobbler", 103.8, 112.2, "S", 13, (4.05,)); n = dict(g, name="cobbler")
for k in g:
    if isinstance(g[k], list) and len(g[k]) == 4 and isinstance(g[k][0], list): n[k] = b.poly()
n["floor_z"] = b.fz
L.append(n); json.dump(L, open(f, "w"), indent=1); places.footprints(); print("FP", n)
