"""bunch.make(): one scanned banana -> a hand of nine as it grows (outer row of five, inner row of four, one crown), saved as assets/conv/ms_bananas.blend, so bring.get("ms_bananas") finds it. Lies with the crown at -x end, bulge up."""
import bpy, math, random, os, numpy as np, bring
from mathutils import Matrix, Vector
def make(force=False):
    f = bring.CONV + "/ms_bananas.blend"
    if os.path.exists(f) and not force: return
    r = random.Random(3); src = bring.get("ms_banana")[0]; co = bring._co(src).astype(float); tip = co[:, 0] > co[:, 0].max() - .006; s0 = co[tip].mean(0); vi = np.empty(len(src.loops), np.int32); src.loops.foreach_get("vertex_index", vi); uv = np.empty(len(src.loops) * 2, np.float32); src.uv_layers[0].uv.foreach_get("vector", uv); tu = uv.reshape(-1, 2)[(co[:, 0] < co[:, 0].min() + .003)[vi]].mean(0)      # the crown wears the dark dry colour of the other end
    A = Matrix(((-1, 0, 0, 0), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))) @ Matrix.Translation(-Vector(s0)); K = .74; obs = []; R = lambda a, x: Matrix.Rotation(math.radians(a), 4, x)
    for row, js in ((0, (-2, -1, 0, 1, 2)), (1, (-1.5, -.5, .5, 1.5))):
        for j in js:
            X = Matrix.Translation((-.004 * row, j * .0155, -.020 * row - abs(j) * .003)) @ R(j * 8.2 + r.gauss(0, 1.4), "Z") @ R(14.6 + 13 * row + r.gauss(0, 2.), "Y") @ R(-j * 5 + r.gauss(0, 5), "X") @ Matrix.Scale(K * (1 - .07 * row) * r.uniform(.94, 1.05), 4) @ A
            me = src.copy(); me.transform(X); o = bpy.data.objects.new("f", me); bpy.context.scene.collection.objects.link(o); obs.append(o)
    n, m = 14, 9; V = [(.002 + .012 * math.cos(p) * (1 + .25 * math.sin(3 * t)), .036 * math.sin(p) * math.cos(t), -.010 + .0155 * math.sin(p) * math.sin(t) * (1 + .18 * math.sin(2 * t + 1))) for i in range(m) for p in (math.pi * i / (m - 1),) for t in (2 * math.pi * k / n for k in range(n))]
    cr = bpy.data.meshes.new("crown"); cr.from_pydata(V, [], [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m - 1) for k in range(n)]); cr.uv_layers.new(name="UVMap"); cr.uv_layers[0].uv.foreach_set("vector", np.tile(tu, len(cr.loops)).astype(np.float32)); [cr.materials.append(q) for q in src.materials]; cr.polygons.foreach_set("use_smooth", [True] * len(cr.polygons)); cr.flip_normals() if sum((p.normal.dot(p.center - Vector((-.006, 0, -.010))) for p in cr.polygons)) < 0 else None
    o = bpy.data.objects.new("c", cr); bpy.context.scene.collection.objects.link(o); obs.append(o); bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.join(); me = obs[0].data; c = bring._co(me); lo, hi = c.min(0), c.max(0); me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); me.name = "ms_bananas_t"; print("BY bunch", (hi - lo).round(3), "crown x", round(float(-.006 - (lo[0] + hi[0]) / 2), 4), "z", round(float(-.010 - lo[2]), 4), "tris", len(me.loops) - 2 * len(me.polygons))
    bpy.data.objects.remove(obs[0]); bpy.data.libraries.write(f, {me}, fake_user=True); bring.CACHE.pop("ms_bananas", None)
