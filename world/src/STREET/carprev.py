"""./bl.sh - carprev.py OUT.jpg     all cars painted, front and rear"""
import bpy, sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import cars, mats; from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; CM = cars.load(); C = list(cars.COLOURS.items()); import uemat
for i, t in enumerate(cars.S):
    for r in (0, 1):
        for g in ("solid", "glass"):
            k = f"CAR_{t}_{g}"
            if k not in CM: continue
            me = cars.tinted(CM[k], f"p{t}{g}{r}", C[(i * 2 + r) % len(C)][1], (.10, .10, .10), i + r * 7, g == "glass"); o = bpy.data.objects.new("c", me); s.collection.objects.link(o); o.location = (i % 4 * 5.2 + 0, -(i // 4) * 14 - r * 7, 0); o.rotation_euler = (0, 0, math.radians(35 if r == 0 else 215))
for m in bpy.data.materials:
    if m.get("ue") == "tile": uemat.use_col(m)
p = bpy.data.meshes.new("g"); p.from_pydata([(-20, -60, 0), (60, -60, 0), (60, 30, 0), (-20, 30, 0)], [], [(0, 1, 2, 3)]); s.collection.objects.link(bpy.data.objects.new("g", p)); w = bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.55, .7, .9, 1); L = bpy.data.objects.new("l", bpy.data.lights.new("l", "SUN")); L.data.energy = 3.5; L.rotation_euler = (.8, .1, -.7); s.collection.objects.link(L); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); s.collection.objects.link(cam); s.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = 21.5; cam.location = (7.8, -10.5 - 40, 26); cam.rotation_euler = (math.atan2(40, 26), 0, 0); cam.data.clip_end = 300
sys.path.insert(0, cars.ROOT + "/world/src/SHOPS"); import bring; bring.render(sys.argv[-1], 2000, 1330, 40); print("BY ok")
