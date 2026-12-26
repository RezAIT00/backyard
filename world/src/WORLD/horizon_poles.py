"""horizon_poles.py   what the film's own scene has as power poles and wires (HORIZON.blend, only read) -> world/src/WORLD/horizon_poles.json.  unreal/tools/bl.sh scene/backyard-pov-scene/publish/HORIZON.blend world/src/WORLD/horizon_poles.py"""
import bpy, json, re, numpy as np
from mathutils import Vector
O = []; dg = bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
    if o.type not in ("MESH", "CURVE", "EMPTY"): continue
    b = np.array([list(o.matrix_world @ Vector(c)) for c in o.bound_box]) if o.type != "EMPTY" else np.array([list(o.matrix_world.translation)] * 2)
    r = dict(name=o.name, type=o.type, at=[round(v, 2) for v in o.matrix_world.translation], lo=[round(float(v), 2) for v in b.min(0)], hi=[round(float(v), 2) for v in b.max(0)], mats=[s.material.name for s in o.material_slots if s.material][:4])
    if re.search("pole|wire|cable|util|trans|cross|insul|line|power|drop", o.name + " ".join(r["mats"]), re.I):
        if o.type == "CURVE": r["pts"] = [[[round(v, 2) for v in (o.matrix_world @ (Vector(p.co[:3])))] for p in (s.bezier_points if s.type == "BEZIER" else s.points)][:: max(1, len(s.points or s.bezier_points) // 6)] for s in o.data.splines][:12]; r["bevel"] = round(o.data.bevel_depth, 4)
        elif o.type == "MESH" and len(o.data.vertices) < 60000:
            v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ np.array(o.matrix_world)[:3, :3].T + np.array(o.matrix_world)[:3, 3]; h = v[v[:, 2] > v[:, 2].max() - 1.5]; r["top"] = [np.round(h.min(0), 2).tolist(), np.round(h.max(0), 2).tolist()]; r["nv"] = len(v)
        O.append(r)
json.dump(O, open("C:/Backyard/world/src/WORLD/horizon_poles.json", "w"), indent=0); print("BY", len(O), "of", len(bpy.data.objects))
for r in O: print("BY", r["name"], r["type"], r["at"], r["lo"], r["hi"], r["mats"], r.get("top"))
