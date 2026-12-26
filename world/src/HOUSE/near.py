# near.py -- FILE x0 x1 y0 y1 z0 z1 : objects whose box touches this box
import bpy, sys
from mathutils import Vector
a = sys.argv[sys.argv.index('--') + 1:]; f = a[0]; b = [float(v) for v in a[1:7]]
bpy.ops.wm.open_mainfile(filepath=f)
for o in bpy.context.scene.objects:
    if o.type not in ('MESH', 'CURVE'): continue
    P = [o.matrix_world @ Vector(c) for c in o.bound_box]; lo = [min(p[i] for p in P) for i in range(3)]; hi = [max(p[i] for p in P) for i in range(3)]
    if all(hi[i] >= b[2 * i] and lo[i] <= b[2 * i + 1] for i in range(3)): print('NEAR', o.name, [round(v, 2) for v in lo], [round(v, 2) for v in hi], [m.name for m in o.data.materials if m][:4], 'hidden' if o.hide_render else '')
