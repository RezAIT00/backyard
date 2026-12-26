import sys; sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]
import bpy; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
from kit import *; import hmats as mats, cyc
mats.paint("pgreen", (.055, .105, .075), old=(.42, .36, .24)); mats.paint("pcream", (.62, .55, .42), old=(.10, .16, .13)); mats.paint("iron1", (.055, .105, .075), old=(.40, .34, .22), under="metal", keep=.30)
area("T"); m = M(); rg = np.random.default_rng(1)
for k, mt in enumerate(("pgreen", "pcream")):
    x0 = k * 1.15
    for i, w in enumerate((.02, .15, .35, .6)): z = .1 + i * .36; m.box(x0, x0 + 1.05, -.03, 0, z, z + .30, mt, (w, .1 + .1 * i, rg.random()), b=.004); [m.box(x0 + .1, x0 + .95, -.045, -.03, z + .05, z + .25, mt, (w, .1, rg.random()), b=.006)]
m.lathe([(.075, 0), (.075, .06), (.05, .09), (.048, 1.3), (.07, 1.4), (.07, 1.5)], "iron1", (.2, .2, .3), n=24, at=(2.5, -.05, 0)); finish(m, "p", Tm(0, 0, 0, rz=180)); S = Tm(0, 0, 0, rz=180); f = lambda x, y, z: (S @ [x, y, z, 1])[:3].tolist()
cyc.shoot(dict(tp_a=dict(pos=f(1.5, -1.6, 1.1), to=f(1.3, 0, .8), fov=68), tp_b=dict(pos=f(.5, -.55, 1.0), to=f(.6, 0, .82), fov=60)), "C:/Backyard/checks/TOWN/h_", 40)
