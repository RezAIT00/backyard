"""probe.py: what does a ray meet that comes from the street towards doors, transoms and fascias of the hero fronts?   ./bl.sh - ../../world/src/SHOPS/probe.py"""
import bpy, json, math, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
R = "C:/Backyard"; F = json.load(open(R + "/world/src/TOWN/fronts.json")); F = F if isinstance(F, list) else F.get("fronts", F); F = {f["id"]: f for f in F}; T = {}
for f_ in ("HS_TOWN", "TOWN"):
    with bpy.data.libraries.load(f"{R}/world/blend/{f_}.blend", link=False) as (x, y): y.objects = [n for n in x.objects if any(k in n for k in ("grocer", "bookshop", "dime"))]
    for o in y.objects:
        if o and o.type == "MESH":
            M = o.matrix_world if o.parent else o.matrix_basis; T[o.name] = BVHTree.FromPolygons([tuple(M @ v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
print("BY objects", sorted(T))
for i in ("grocer", "bookshop", "dime"):
    f = F[i]; s = f.get("sign") or {}; print("BY front", i, {k: v for k, v in f.items() if k in ("doors", "sign", "fascia")} if i == "grocer" else ""); d = f["doors"][0]
    a, z = (np.array(f["glass"][0][k], float) for k in "ab"); e = (z - a)[:2] / np.linalg.norm((z - a)[:2]); n = Vector((e[1], -e[0], 0))
    for nm, c in (("door card", Vector(d["film_center"]) + Vector((0, 0, 1.42))), ("door OPEN", Vector(d["film_center"]) + Vector((0, 0, 1.70))), ("transom", Vector(d["transom_center"]))):
        H = []
        for k, t in T.items():
            h = t.ray_cast(c + n * .5, -n, 1.2)[0]
            if h: H.append((round((h - c).dot(n), 4), k))
        print("BY", i, nm, sorted(H, reverse=True)[:5])
