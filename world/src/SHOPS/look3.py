"""look3.py OUT.jpg key[:roll] ...   each model from its side and top at 330 px a cell, bright even light. For judging scans and variants close."""
import bpy, sys, math; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import bring, numpy as np; from mathutils import Matrix, Vector
a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; W = 6; i = 0
for s in a[1:]:
    k, _, ro = s.partition(":"); ms = bring.get(k); C = np.concatenate([bring._co(m) for m in ms]); mid = Vector((C.max(0) + C.min(0)) / 2); z = .90 / float((C.max(0) - C.min(0)).max()); print("BY", k, (C.max(0) - C.min(0)).round(3).tolist(), [len(m.polygons) for m in ms])
    for R in ([Matrix.Rotation(math.radians(float(ro)), 4, "X")] if ro else [Matrix.Rotation(math.radians(q), 4, "X") for q in (10, 90, 190)]):
        for m in ms: o = bpy.data.objects.new(k, m); sc.collection.objects.link(o); o.matrix_world = Matrix.Translation((i % W, 0, -(i // W) * 1.0)) @ R @ Matrix.Scale(z, 4) @ Matrix.Translation(-mid)
        i += 1
n = (i + W - 1) // W; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(W, n); cam.location = ((W - 1) / 2, -8, -(n - 1) / 2); cam.rotation_euler = (math.radians(90), 0, 0)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.8, .86, .95, 1); bg.inputs[1].default_value = .45; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "AREA")); l.data.energy = 900; l.data.size = 1.2; l.location = (-2, -5, 5); l.rotation_euler = Vector((4, 5, -5 - n / 2)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
bring.render(a[0], W * 330, n * 330, 48)
