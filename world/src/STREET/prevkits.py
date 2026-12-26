"""./bl.sh - ../../world/src/STREET/prevkits.py OUT.jpg   all room pieces in a grid, quick picture"""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import bpy, numpy as np
from mathutils import Matrix
import mats, rooms; from mb import *
out = sys.argv[sys.argv.index("--") + 1:][0]; bpy.ops.wm.read_factory_settings(use_empty=True); MT = mats.make(); S = bpy.context.scene; import uemat
for m in bpy.data.materials:
    try: uemat.use_col(m)
    except KeyError: pass
L = [(n, i) for n in rooms.NV for i in range(min(2, rooms.NV[n]))]; k = 9
for j, (n, i) in enumerate(L):
    o = bpy.data.objects.new(n, rooms.piece(n, i).mesh(f"{n}{i}", MT)); S.collection.objects.link(o); o.location = ((j % k) * 2.7, (j // k) * 3.2, 1.2 if n == "picture" else 0)
me = bpy.data.meshes.new("g"); me.from_pydata([(-9, -9, 0), (40, -9, 0), (40, 40, 0), (-9, 40, 0)], [], [(0, 1, 2, 3)]); S.collection.objects.link(bpy.data.objects.new("g", me))
c = bpy.data.cameras.new("c"); c.lens = 40; co = bpy.data.objects.new("c", c); S.collection.objects.link(co); co.location = (10.5, -15, 14); co.rotation_euler = (math.radians(52), 0, 0); S.camera = co
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.7, .8, 1, 1); s = bpy.data.lights.new("s", "SUN"); s.energy = 3; so = bpy.data.objects.new("s", s); so.rotation_euler = (.8, .3, .4); S.collection.objects.link(so)
S.render.engine = "CYCLES"; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 1800, 1100; S.render.image_settings.file_format = "JPEG"; S.render.filepath = os.path.abspath(out)
try: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"
except Exception as e: print(e)
bpy.ops.render.render(write_still=True); print("BY preview", out)
