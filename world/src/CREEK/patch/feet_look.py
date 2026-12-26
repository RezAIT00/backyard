"""first look at scanned tree feet: imports each glb, prints its size, one picture from 2 sides. ./bl.sh - ../../world/src/CREEK/patch/feet_look.py -- """
import bpy, sys, os, math, numpy as np
R = "C:/Backyard"; O = R + "/assets/other/objaverse/"; K = dict(t07="5741fb8e4fe6430f95b41f2e50066fee", t08="6d790f49abe145a29ddb30e3f082d6a2", t09="79e169c9dea74e6b9905d5cfb4b433ca", t15="eedbce8757f54374a5f1b7f34c3feead", t25="a4701fddd2a248bd87c38e1aecf90526", beech="370e9dc12784494f9166f8be12c44ef6", mossy="f2bebd100dc94f9c8745a47dcf004661", pine="481dec023faa4edd900784f7862e9e1a", birch="6fdbf160d2ee4e058da7b16d4443f33c", hon="420e9076623e4806bbe4d30853bb3bff")
w = [a for a in sys.argv[sys.argv.index("--") + 1:]] or list(K); S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x = 700; S.render.resolution_y = 700; S.view_settings.view_transform = "Standard"
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", d.type != "CPU") for d in p.devices]; S.cycles.device = "GPU"
W = bpy.data.worlds.new("w"); S.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.8, .85, .9, 1); W.node_tree.nodes["Background"].inputs[1].default_value = .8
su = bpy.data.objects.new("sun", bpy.data.lights.new("sun", "SUN")); su.data.energy = 2.5; su.rotation_euler = (.8, .3, .6); S.collection.objects.link(su); c = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); S.collection.objects.link(c); S.camera = c
for k in w:
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=O + K[k] + ".glb"); n = [o for o in bpy.data.objects if o not in b]; ms = [o for o in n if o.type == "MESH"]; P = []
    for o in ms: a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); m = np.array(o.matrix_world); P.append(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    P = np.concatenate(P); lo, hi = P.min(0), P.max(0); print("BY", k, "size", np.round(hi - lo, 2).tolist(), "verts", len(P), "mats", [(m.name, [(i.image.name, tuple(i.image.size)) for i in m.node_tree.nodes if i.type == "TEX_IMAGE" and i.image]) for o in ms for m in o.data.materials if m], flush=True); q = (lo + hi) / 2; r = float(np.linalg.norm(hi - lo))
    for i, a in enumerate((.4, 2.5)):
        d = np.array([math.cos(a) * .92, math.sin(a) * .92, .30]); e = q + d * r * 1.15; c.location = e; from mathutils import Vector; c.rotation_euler = Vector((q - e).tolist()).to_track_quat("-Z", "Y").to_euler(); c.data.angle = math.radians(46); S.render.filepath = f"{R}/checks/CREEK/crops/foot_{k}_{i}.png"; c.data.clip_end = r * 10; bpy.ops.render.render(write_still=True)
    for o in n: bpy.data.objects.remove(o)
