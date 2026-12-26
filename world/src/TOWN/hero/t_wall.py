import sys; sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]
import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
from kit import *; import bw, mats, cyc, time; t = time.time()
area("T"); m = M(); op = [dict(x0=1.5, x1=2.5, z0=1.1, z1=2.5, rise=.16)]; L = bw.Lay(3); r = 2 * (.1016 + bw.J) + .006
bw.field(L, 0, 4, 0, 3.8, op, ring=r); bw.archring(L, op[0]); bw.mortar(m, 0, 4, 0, 3.8, op, col=lambda P: (1 - .25 * vn(P, 1.3, 3))[:, None] * np.ones(3)); n = L.draw(m, dict(red=.62, soft=.14, worn=.12, clinker=.07, dark=.05), tone=lambda P: (1.02 - .24 * vn(P, .9, 2))[:, None] * np.ones(3), dirt=lambda P: (1 - .45 * np.clip(fb(P * [1, 1, .4], 2.2, 5) - .45, 0, 1))[:, None] * np.array([1, .98, .95]))
finish(m, "wall", Tm(0, 0, 0, rz=180)); print("bricks", n, "tris", m.tris(), time.time() - t)
S = Tm(0, 0, 0, rz=180); f = lambda x, y, z: (S @ [x, y, z, 1])[:3].tolist()
cyc.shoot(dict(tw_a=dict(pos=f(.9, -1.0, 1.6), to=f(1.6, 0, 1.75), fov=70), tw_b=dict(pos=f(2.2, -4.5, 1.7), to=f(2., 0, 1.8), fov=52)), "C:/Backyard/checks/TOWN/h_", 40)
