"""what stands at a pixel? bl.sh CREEKP.blend pick.py SHOT x y [SHOT x y ..]   (pixels of a 1120 x 630 picture)"""
import bpy, sys, json, math, numpy as np; from mathutils import Vector
R = "C:/Backyard"; C = {c["name"]: c for c in json.load(open(R + "/checks/CREEK/patch_cams.json"))["shots"]}; a = sys.argv[sys.argv.index("--") + 1:]; dg = bpy.context.evaluated_depsgraph_get()
for n, x, y in zip(a[::3], a[1::3], a[2::3]):
    c = C[n]; f, u = Vector(c["fwd"]), Vector(c["up"]); r = f.cross(u); t = math.tan(math.radians(c["hfov"]) / 2); d = (f + r * ((float(x) / 560 - 1) * t) + u * ((1 - float(y) / 315) * t * 630 / 1120)).normalized(); p = Vector(c["pos"]); l = []
    for _ in range(4):
        h, q, nn, i, o, m = bpy.context.scene.ray_cast(dg, p, d)
        if not h: break
        l.append(f"{o.name} ({o.data.name}, {o.data.materials[o.data.polygons[i].material_index].name}) at {tuple(round(v,2) for v in q)} size {round(max(o.dimensions),2)}"); p = q + d * .01
    print("PICK", n, x, y, l, flush=True)
