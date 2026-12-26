"""./bl.sh - ../../world/src/STREET/hero/build.py [part ...]   -> world/blend/HH_S5.blend, collection HH_S5 (the house across the street, its garden, drive and car)"""
import sys, os, time; sys.path.insert(0, "C:/Backyard/world/src/STREET/hero"); from base import *
import bpy, mats, uemat as U; from mathutils import Matrix
T0 = time.time(); arg = [a for a in (sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])]; say = lambda *a: print("BY", *a, f"{time.time() - T0:.0f}s", flush=True); want = lambda p: not arg or p in arg
bpy.ops.wm.read_factory_settings(use_empty=True); COL = bpy.data.collections.new("HH_S5"); bpy.context.scene.collection.children.link(COL); MT = mats.make(); X = mats.X
MT["siding"] = U.tile("STREET_aluminium_siding", files=mats.own("siding"), size=1., var=.0); MT["alu"] = U.tile("STREET_painted_aluminium", files=mats.own("smooth"), size=.6, rough_add=.10, var=.0); MT["enamel"] = U.tile("STREET_enamel", files=mats.own("smooth"), size=.7, rough_add=.02, var=.0); MT["glossy"] = U.flat("STREET_bottle_glossy", (1, 1, 1), .10, 0., 0.)
MT["granule"] = U.tile("STREET_hero_shingle", files=mats.own("shingle"), size=.5, var=.0); MT["oldbrass"] = U.tile("STREET_old_brass_metal", files=mats.own("galv"), size=.35, rough_add=-.10, var=.0); MT["leaf_dry"] = U.tile("STREET_dead_leaf_scan", files=mats.own("leafscan"), size=1., tint=(2., 1.9, 2.1), var=.0); MT["screen"] = U.glass("STREET_insect_screen", .9, (.05, .05, .05)); MT["drive"] = U.tile("STREET_drive_concrete", "gravel_concrete_04", size=1.6, tint=(1.5, 1.5, 1.5), var=.0); MT["patio"] = U.tile("STREET_patio_concrete", "gravel_concrete", size=1.7, tint=(1.15, 1.15, 1.15), var=.0); MT["crack"] = U.flat("STREET_crack_dirt", (1, 1, 1), .98, 0., .0)
def put(name, me, M=None, **k):
    o = bpy.data.objects.new(name, me); COL.objects.link(o); o.matrix_world = Matrix(np.eye(4) if M is None else M); [o.__setitem__(a, b) for a, b in k.items()]; return o
def text(m, items, shear=.22):
    for M, s, x, y, z, size, col, mt in items:
        cu = bpy.data.curves.new("t", "FONT"); cu.body = s; cu.size = size * 1.38; cu.extrude = .003; cu.bevel_depth = .0012; cu.bevel_resolution = 1; cu.resolution_u = 6; cu.shear = shear; cu.space_character = 1.12; cu.align_x = "CENTER"; cu.align_y = "CENTER"; o = bpy.data.objects.new("t", cu); bpy.context.scene.collection.objects.link(o); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.calc_loop_triangles(); v = np.array([q.co[:] for q in me.vertices]); t = np.array([q.vertices[:] for q in me.loop_triangles]); P = np.stack([v[..., 0], -v[..., 2], v[..., 1]], -1)[t]; nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
        with m.at(M=M @ trans(x, y - .004, z)): m.quads(P, mt, col, out=nr)
        bpy.data.objects.remove(o); bpy.data.meshes.remove(me); bpy.data.curves.remove(cu)
def add(name, m, M=None, **k):
    "leaves" in name or k.setdefault("ue_prec", 8)          # points on 1/256 cm. Unreal's own choice is 1/16 cm: screws, print and door gaps get teeth from it
    if m.q or m.t: put("HH_S5_" + name, m.mesh("HH_S5_" + name, MT), M, solo=1, **k); say(name, m.tris(), "triangles")
if want("house"):
    import house1 as H; W, R, G, C = H.make(); text(W, [(M, s, 0, -.016, 0, size, (.05, .045, .04), "iron") for M, s, size in H.TXT]); add("wall", W, HM, ue_col=1); add("siding", H.B_, HM, ue_col=0, ue_shadow=0); add("roof", R, HM, ue_col=0); add("glass", G, HM, ue_col=0, ue_shadow=0); add("rooms", C, HM, ue_col=0)
if want("garden"):
    import garden1 as Y; Y.build(put, add, text, MT, say)
if want("car"):
    from cars_mats import car_mats; car_mats(MT, U, mats, ROOT); import car1; car1.build(put, add, text, MT, say)
bpy.data.orphans_purge(do_recursive=True); F_ = ROOT + "/world/blend/HH_S5.blend"; bpy.ops.wm.save_as_mainfile(filepath=F_ + ".new.blend", compress=False)
for _ in range(60):
    try: os.replace(F_ + ".new.blend", F_); break
    except OSError: time.sleep(1)
say("saved", len(COL.objects), "objects")
