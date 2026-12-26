"""packtest.py AREA   which step of the exporter's unwrapping squashes the pictures: measured on the area's real objects after every step"""
import bpy, math, sys, numpy as np; sys.path.insert(0, "C:/Backyard/unreal/tools"); import uvturn
A = sys.argv[sys.argv.index("--") + 1]; bpy.ops.wm.open_mainfile(filepath=f"C:/Backyard/world/blend/{A}.blend"); dg = bpy.context.evaluated_depsgraph_get(); C = bpy.data.collections.new("T"); bpy.context.scene.collection.children.link(C); obs = []
for o in [o for o in bpy.data.objects if o.type == "MESH" and o.visible_get() and len(o.data.polygons) < 60000]:
    me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world)
    if not len(me.polygons): continue
    q = bpy.data.objects.new("T_" + o.name, me); C.objects.link(q); l = me.uv_layers.new(name="BK", do_init=False); me.uv_layers.active = l; obs.append(q)
bpy.ops.object.select_all(action="DESELECT"); [q.select_set(True) for q in obs]; bpy.context.view_layer.objects.active = obs[0]; print("PT", A, len(obs), "objects", flush=True)
geo = []
for o in obs: me = o.data; me.calc_loop_triangles(); L = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", L); T = np.empty(len(L), np.int32); me.loop_triangles.foreach_get("vertices", T); c = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", c); geo.append((L.reshape(-1, 3), c.reshape(-1, 3).astype(float)[T.reshape(-1, 3)]))
def an(tag):
    tot = bad = 0; W = []
    for o, (L, t), u in zip(obs, geo, uvturn.get(obs)):
        w = u[L]; a, b = t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]; x = np.linalg.norm(a, axis=1) + 1e-12; e = a / x[:, None]; bx = (b * e).sum(1); by = np.linalg.norm(b - e * bx[:, None], axis=1) + 1e-12; ar = x * by / 2; d1 = (w[:, 1] - w[:, 0]) / x[:, None]; d2 = ((w[:, 2] - w[:, 0]) - d1 * bx[:, None]) / by[:, None]; E, F, G = (d1 * d1).sum(1), (d1 * d2).sum(1), (d2 * d2).sum(1); q = np.sqrt(((E - G) / 2) ** 2 + F * F); r = np.sqrt((E + G) / 2 + q) / np.sqrt(np.maximum((E + G) / 2 - q, 1e-14)); k = r > 3; tot += ar.sum(); bad += ar[k].sum(); W.append((ar[k].sum(), o.name, float(np.median(r[k])) if k.any() else 1))
    W.sort(key=lambda z: -z[0]); print("PT", tag, f"squashed {bad:.2f} of {tot:.1f} m2", [(n, round(a, 2), round(r, 1)) for a, n, r in W[:3]], flush=True)
def ed(f): bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); f(); bpy.ops.object.mode_set(mode="OBJECT")
def sm(): bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False)
def av(): bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale()
def pk(ro, mm, mg, me="AABB", rm="AXIS_ALIGNED"): return lambda: (bpy.ops.uv.select_all(action="SELECT"), bpy.ops.uv.pack_islands(rotate=ro, rotate_method=rm, scale=True, margin_method=mm, margin=mg, shape_method=me))
ed(sm); an("smart_project"); ed(av); an("average_islands_scale"); B = uvturn.get(obs)
for t in ((True, "ADD", 6.5 / 4096), (True, "SCALED", 16 / 4096), (False, "ADD", 6.5 / 4096), (True, "ADD", 6.5 / 4096, "CONCAVE")):
    for o, u in zip(obs, B): o.data.uv_layers["BK"].uv.foreach_set("vector", u.astype(np.float32).ravel())
    ed(pk(*t)); an(f"pack {t}"); print("PT mend", uvturn.mend(obs, B), flush=True); an("  mended")
