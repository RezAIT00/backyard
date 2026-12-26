"""look.py  prints how the objects behind WORLD's faults are built (publish files). bl.sh - look.py"""
import bpy, numpy as np
P = "C:/Backyard/scene/backyard-pov-scene/publish/"
def W(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def info(o): w = W(o); print("LOOK", o.name, "verts", len(w), "faces", len(o.data.polygons), "mods", [(m.name, m.type) for m in o.modifiers], "users", o.data.users, "mats", [m.name for m in o.data.materials][:12], w.min(0).round(3), w.max(0).round(3), flush=True); return w
out = {}
bpy.ops.wm.open_mainfile(filepath=P + "LIVING.blend")
for n in ("LIVING_curtain_R", "LIVING_curtain_L", "LIVING_sofa_seat1", "LIVING_throw", "LIVING_throw_fringe", "LIVING_curtain_rings_R"): 
    o = bpy.data.objects[n]
    if o.type == "MESH":
        w = info(o)
        if "curtain_R" in n: print("LOOK first", w[:3].round(3).tolist(), [list(p.vertices) for p in list(o.data.polygons)[:3]]); out["curt"] = w; out["curtf"] = np.array([list(p.vertices)[:3] for p in o.data.polygons])
        dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg).to_mesh(); print("LOOK   evaluated", len(e.vertices)); 
    else: print("LOOK", n, o.type)
bpy.ops.wm.open_mainfile(filepath=P + "PROPS.blend")
for o in bpy.data.objects:
    if o.type == "MESH" and any(k in o.name for k in ("strip", "plug", "charger", "cable", "usb")): info(o)
    elif o.type != "MESH" and any(k in o.name for k in ("cable", "cord")): print("LOOK", o.name, o.type)
bpy.ops.wm.open_mainfile(filepath=P + "SHELL.blend"); info(bpy.data.objects["SHELL_fittings"])
bpy.ops.wm.open_mainfile(filepath=P + "KITCHEN.blend"); info(bpy.data.objects["KITCHEN_base_cabinets"]); info(bpy.data.objects["KITCHEN_wall_cabinets"])
np.savez("C:/Backyard/world/src/HOUSE/look.npz", **out); print("LOOK done")
