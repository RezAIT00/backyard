"""./bl.sh - ../../world/src/STREET/build.py [ids]   -> world/blend/STREET.blend"""
import sys, os, time, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np
from mathutils import Matrix
import lots, mats, pickle, gc
from mb import *
T0 = time.time(); arg = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; OUT = next((a[4:] for a in arg if a.startswith("out=")), mats.ROOT + "/world/blend/STREET.blend"); ids = [a for a in arg if "=" not in a]
bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.data.collections.new("STREET"); bpy.context.scene.collection.children.link(COL); MT = mats.make(); say = lambda *a: print("BY", *a, f"{time.time() - T0:.0f}s", flush=True)
def gone(name, M):
    """places that belong to other levels now: house S5 with its garden (HH_S5), the brick letter box in front of it, and Main Street before the grocer, where the cars of HS_CARS stand"""
    x, y = (0, 0) if M is None else (float(M[0][3]), float(M[1][3])); return "_S5_" in name or name.endswith("_S5") or (-12.9 < x < 10.95 and -50.4 < y < -29.62) or ("mailbox" in name and -12.9 < x < 10.95 and -29.62 <= y < -25.6) or (("car_town" in name or "plate_town" in name) and 84 < x < 142 and -293 < y < -274)
def put(name, me, M=None, **k):
    o = bpy.data.objects.new(name, me); gone(name, M) or COL.objects.link(o); o.matrix_world = Matrix(np.eye(4) if M is None else M); [o.__setitem__(a, b) for a, b in k.items()]; return o
def text(m, items):
    """raised letters and numbers -> triangles in builder m"""
    for M, s, x, y, z, size, col in items:
        cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size * 1.38; cu.extrude = .004; cu.bevel_depth = .0015; cu.bevel_resolution = 0; cu.resolution_u = 4; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles])
        if len(t):
            P = np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)[t]; nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
            with m.at(M=M @ trans(x, y - .004, z)): m.quads(P, "brass" if col[0] > .5 and col[2] < .5 and size < .2 else "iron" if size < .2 else "smooth", col, out=nr)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(cu)
def houses():
    n = 0
    for id, l in lots.L.items():
        if l["kind"] == "playground" or (ids and id not in ids): continue
        h = pickle.load(open(f"{os.path.dirname(os.path.abspath(__file__))}/cache/{id}.pkl", "rb")); text(h.B, h.text); M = trans(l["x"], l["y"], h.z0) @ rotz(math.radians(l["rz"]))
        for k, m, col in (("base", h.B, 1), ("wall", h.W, 0), ("roof", h.R, 0)):
            g = m.split()
            if g.q or g.t: put(f"STREET_{id}_{k}_glass", g.mesh(f"STREET_{id}_{k}_glass", MT), M, ue_col=col, ue_shadow=0, solo=1); n += g.tris()
            if m.q or m.t: put(f"STREET_{id}_{k}", m.mesh(f"STREET_{id}_{k}", MT), M, ue_col=col, solo=1, **(dict(ue_prec=8) if id in ("A", "B", "S4", "S6") and k != "roof" else {})); n += m.tris()
        h.B = h.W = h.R = None; HS[id] = h
    say("houses", len(HS), "triangles", n)
HS = {}; houses()
import garden; garden.build(HS, MT, put, say, ids, text)
import rooms; say('rooms', *rooms.build(HS, MT, put)[:2])
import cars; say('cars', cars.park(MT, put, text, ids))
bpy.data.orphans_purge(do_recursive=True); bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=False); say("saved", len(COL.objects), "objects")
