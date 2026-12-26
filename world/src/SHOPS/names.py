import bpy, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from models import M
R = os.path.expanduser("~/demos/backyard-pov/assets/")
for k in [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]:
    s, i, *_ , o = M[k]; [bpy.data.objects.remove(x) for x in list(bpy.data.objects)]
    if s == "ph":
        with bpy.data.libraries.load(f"{R}ph/{i}/{i}_{'1k' if o.get('tex')==1024 else '2k'}.blend") as (a, b): b.objects = list(a.objects)
        for x in b.objects: bpy.context.scene.collection.objects.link(x)
    else: bpy.ops.import_scene.gltf(filepath=f"{R}other/objaverse/{i}.glb")
    bpy.context.view_layer.update(); L = []
    for x in bpy.data.objects:
        if x.type == "MESH" and len(x.data.polygons): c = [x.matrix_world @ __import__("mathutils").Vector(v) for v in x.bound_box]; L.append(f"{x.name}[{x.matrix_world.translation.x:.2f} {max(v.x for v in c)-min(v.x for v in c):.2f}x{max(v.y for v in c)-min(v.y for v in c):.2f}x{max(v.z for v in c)-min(v.z for v in c):.2f}] {'/'.join((m.name if m else '-') for m in x.data.materials)}")
    print("BY", k, len(L), " | ".join(L[:26]))
