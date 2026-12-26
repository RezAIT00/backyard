# intrude.py -- FILE... : faces of my areas that reach into the film's living room (x -3.58..4.38, y -5.64..-.18, z .02..2.53), door opening of the hall excepted
import bpy, sys, numpy as np
for f in sys.argv[sys.argv.index('--') + 1:]:
    bpy.ops.wm.open_mainfile(filepath=f); n = 0
    for o in bpy.context.scene.objects:
        if o.type != 'MESH' or o.name.startswith(('SHELL_', 'LIVING_', 'KITCHEN_', 'PROPS_', 'DOOR_')): continue
        me = o.data; P = np.empty(len(me.vertices) * 3); me.vertices.foreach_get('co', P); M = np.array(o.matrix_world); P = P.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
        k = 0
        for p in me.polygons:
            q = P[list(p.vertices)]; lo, hi = q.min(0), q.max(0)
            if hi[0] > -3.58 and lo[0] < 4.38 and hi[1] > -5.64 and lo[1] < -.18 and hi[2] > .02 and lo[2] < 2.53: k += 1
        if k: print('INTRUDE', o.name, k, [m.name for m in me.materials if m]); n += 1
    print('INTRUDE sum', f.split('/')[-1], n)
