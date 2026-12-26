"""./bl.sh - ../../world/src/CREEK/build.py [part part ...]   -> world/blend/CREEK.blend. No parts = all"""
import sys, os, time; sys.path.insert(0, r"C:/Backyard/world/src/CREEK"); import ck, bpy, importlib
a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; ck.start(); t = time.time()
for p in ("rocks", "wood", "bridges", "things", "life", "path", "ground", "water"):
    if (a and p not in a) or not os.path.exists(f"{ck.R}/world/src/CREEK/b_{p}.py"): continue
    importlib.import_module("b_" + p).build(); print(f"BY {p} done {time.time() - t:.0f}s", flush=True)
import json; K = [(*[round(float(v), 2) for v in (o.matrix_world @ (sum((ck.Vector(c) for c in o.bound_box), ck.Vector()) / 8))[:2]], round(max(o.dimensions[:2]) / 2 + .1, 2), o.name) for o in ck.COL.objects if any(k in o.name for k in ("bould", "wood_", "pondrock", "trunk", "stump", "sign", "den", "snag", "logbench", "firepit", "sitlog", "picnic", "cairn", "mill", "weir", "bench", "jetty", "rowboat", "gate", "bridge", "boardwalk", "trackstep", "mitten", "painted", "boots", "heron")) and max(o.dimensions[:2]) < 14]
if not a: os.makedirs(ck.R + "/world/keepout", exist_ok=True); json.dump(dict(note="CREEK's rocks, trunks and things: x, y, radius in film metres, name. No trunk of a tree or bush in here, grass is fine", circles=K), open(ck.R + "/world/keepout/CREEK.json", "w"), indent=0); print("BY keepout", len(K))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=ck.R + "/world/blend/CREEK.blend", compress=False); print("BY saved", len(ck.COL.objects), "objects")
