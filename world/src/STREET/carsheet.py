"""./bl.sh - carsheet.py OUTPREFIX uid...   front and rear picture of raw glb files + list of parts"""
import bpy, sys, math, os, numpy as np; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/")
for u in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene
    try: bpy.ops.import_scene.gltf(filepath=f"{R}/assets/other/objaverse/{u}.glb")
    except Exception as e: print("BY fail", u, e); continue
    O = [o for o in s.objects if o.type == "MESH"]; bpy.context.view_layer.update(); P = np.array([o.matrix_world @ Vector(c) for o in O for c in o.bound_box]); lo, hi = P.min(0), P.max(0); c = Vector((lo + hi) / 2); d = float(np.linalg.norm(hi - lo))
    print("BY", u[:6], "size", (hi - lo).round(2), "objects", len(O), "tris", sum(len(o.data.polygons) for o in O), [(o.name[:18], len(o.data.polygons)) for o in sorted(O, key=lambda o: -len(o.data.polygons))[:14]], "mats", [m.name[:20] for m in bpy.data.materials][:16])
    w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .9, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .9; L = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); L.data.energy = 3; L.rotation_euler = (.8, .2, .6); s.collection.objects.link(L); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = d * 20; cam.data.clip_start = d / 100
    try: s.render.engine = "BLENDER_EEVEE"
    except TypeError: s.render.engine = "BLENDER_EEVEE_NEXT"
    s.render.resolution_x, s.render.resolution_y = 640, 400; s.view_settings.view_transform = "Standard"; s.eevee.taa_render_samples = 12
    for i, az in enumerate((35, 215)):
        v = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), .32)).normalized(); cam.location = c + v * d * 1.75; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); s.render.filepath = f"{out}_{u[:6]}_{i}.png"; bpy.ops.render.render(write_still=True)
