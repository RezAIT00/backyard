"""small mesh helpers shared by HALL and FRONT"""
import bpy, bmesh, numpy as np; from mathutils import Vector
def split_mixed(col):
    """an object with both tiled (or glass) and baked materials becomes two: the exporter takes only one way per mesh"""
    n = 0
    for o in list(col.objects):
        if o.type != "MESH": continue
        w = ["t" if m and m.get("ue") in ("tile", "glass") else "b" for m in o.data.materials]
        if len(set(w)) < 2: continue
        g = o.copy(); g.data = o.data.copy(); g.name = o.name + "_b"; col.objects.link(g); n += 1
        for q, keep in ((o, "t"), (g, "b")):
            b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b, geom=[f for f in b.faces if w[min(f.material_index, len(w) - 1)] != keep], context="FACES"); b.to_mesh(q.data); b.free(); used = sorted({p.material_index for p in q.data.polygons}); ms = [q.data.materials[i] for i in used]; ix = np.empty(len(q.data.polygons), np.int32); q.data.polygons.foreach_get("material_index", ix); q.data.materials.clear(); [q.data.materials.append(m) for m in ms]; q.data.polygons.foreach_set("material_index", np.searchsorted(used, ix).astype(np.int32))
            if not len(q.data.polygons): bpy.data.objects.remove(q)
    print("split mixed objects", n)
def cut_above(o, co, no):
    """throws away what lies on the side the normal points to"""
    b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.bisect_plane(b, geom=list(b.verts) + list(b.edges) + list(b.faces), plane_co=o.matrix_world.inverted() @ Vector(co), plane_no=Vector(no), clear_outer=True); b.to_mesh(o.data); b.free()

def lamp_domes(col, where, mat="SHELL_frost"):
    """cuts the frosted glass of the ceiling lamps out of the fittings, one object per lamp, so that the game can switch each of them on. where = {object name: (x, y)}"""
    import json, sys; sys.path.insert(0, "C:/Backyard/unreal/tools"); import uemat
    k = uemat.flat("HOUSE_lampglass", (.78, .76, .72), rough=.32, var=0); d = json.loads(k["tile"]); d["parent"] = "/Game/HOUSE/M_HouseLamp"; k["tile"] = json.dumps(d)
    for o in list(col.objects):
        if o.type != "MESH": continue
        ix = [i for i, m in enumerate(o.data.materials) if m and m.name.split(".")[0] == mat]
        if not ix: continue
        W = o.matrix_world; near = lambda f: min(where, key=lambda n: (W @ f.calc_center_median() - Vector((*where[n], 0))).xy.length); hit = lambda f, n: (W @ f.calc_center_median() - Vector((*where[n], 0))).xy.length < .3
        for n in where:
            b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if not (f.material_index in ix and hit(f, n))], context="FACES")
            if len(b.faces):
                g = o.copy(); g.data = o.data.copy(); g.name = n; b.to_mesh(g.data); g.data.materials.clear(); g.data.materials.append(k); g.data.polygons.foreach_set("material_index", np.zeros(len(g.data.polygons), np.int32)); g["ue_col"] = 0; g["ue_shadow"] = 0; col.objects.link(g); print("lamp", n, len(g.data.polygons))
            b.free()
        b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.material_index in ix and any(hit(f, n) for n in where)], context="FACES"); b.to_mesh(o.data); b.free()
