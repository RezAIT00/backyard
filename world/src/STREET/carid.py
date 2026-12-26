"""objects in random colours with a printed legend: ./bl.sh - carid.py OUTPREFIX uidprefix..."""
import bpy, sys, math, os, numpy as np, random; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; out = a[0]; R = os.path.expanduser("~/demos/backyard-pov/assets/other/objaverse/")
for u in a[1:]:
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; f = next(R + x for x in os.listdir(R) if x.startswith(u)); bpy.ops.import_scene.gltf(filepath=f); O = [o for o in s.objects if o.type == "MESH"]; random.seed(4); bpy.context.view_layer.update(); pal = [(.9, .1, .1), (.1, .8, .1), (.1, .2, .9), (.9, .8, .1), (.8, .1, .8), (.1, .8, .8), (.95, .5, .1), (.5, .3, .1), (.95, .6, .7), (.5, .5, .5), (.1, .1, .1), (.95, .95, .95), (.3, .5, .2), (.4, .2, .6)]; M = {}
    for i, o in enumerate(sorted(O, key=lambda o: o.name)):
        P = np.array([o.matrix_world @ Vector(c) for c in o.bound_box]); 
        for sl in o.material_slots:
            k = (sl.material.name if sl.material else "-") if len(O) > 20 else o.name
            if k not in M: M[k] = len(M)
            m = bpy.data.materials.new("x"); m.diffuse_color = (*pal[M[k] % 14], 1); sl.link = "OBJECT"; sl.material = m
        print("BY", u, o.name[:40], [k[:22] for k in [list(M)[-1]]], "colour", M[k] % 14, "lo", P.min(0).round(2), "hi", P.max(0).round(2))
    P = np.array([o.matrix_world @ Vector(c) for o in O for c in o.bound_box]); lo, hi = P.min(0), P.max(0); c = Vector((lo + hi) / 2); d = float(np.linalg.norm(hi - lo)); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.lens = 60; cam.data.clip_end = d * 20; cam.data.clip_start = d / 100; s.render.engine = "BLENDER_WORKBENCH"; s.display.shading.light = "STUDIO"; s.display.shading.color_type = "MATERIAL"; s.render.resolution_x, s.render.resolution_y = 900, 560
    for i, az in enumerate((35, 215)): v = Vector((math.cos(math.radians(az)), math.sin(math.radians(az)), .25)).normalized(); cam.location = c + v * d * 1.6; cam.rotation_euler = (-v).to_track_quat("-Z", "Y").to_euler(); s.render.filepath = f"{out}_{u[:6]}_{i}.png"; bpy.ops.render.render(write_still=True)
