import bpy, json, numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)); J = json.load(open(D + "/../TOWN/shells.json", encoding="utf-8"))["grocer"]; W = np.linalg.inv(np.array(J["matrix_uvw_to_film"]))
o = bpy.data.objects["GROCER_COLLIDER"]; n = len(o.data.vertices); P = np.empty(n * 3); o.data.vertices.foreach_get("co", P); P = P.reshape(-1, 3); M = np.array(o.matrix_world); P = (W @ M @ np.c_[P, np.ones(n)].T).T[:, :3]
k = 29; print("BY verts", n, n / k); G = P.reshape(k, -1, 3); json.dump([[g.min(0).tolist(), g.max(0).tolist()] for g in G], open(D + "/tex/GROCER_boxes.json", "w"))
from collections import Counter
c = Counter(); t = Counter()
for o in bpy.data.objects:
    if o.type == "MESH":
        for s in o.material_slots: c[s.material.name] += 1
for m in bpy.data.meshes:
    n = np.empty(len(m.polygons), int); m.polygons.foreach_get("material_index", n); k = np.empty(len(m.polygons), int); m.polygons.foreach_get("loop_total", k)
    for i, q in enumerate(m.materials):
        if q: t[q.name] += int((k[n == i] - 2).sum())
[print("BY mat", k, "objects", v, "tris", t[k]) for k, v in sorted(c.items(), key=lambda x: t[x[0]])]
