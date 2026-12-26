"""runs the geometry of small parts without Blender (bpy is a dummy), to find plain mistakes before a job waits in the queue:  python dry.py"""
import sys, types, time, traceback; from unittest.mock import MagicMock
for n in ("bpy", "mathutils", "mathutils.bvhtree", "bmesh", "mathutils.noise"): sys.modules[n] = MagicMock()
sys.path[:0] = [r"C:/Backyard/world/src/TOWN", r"C:/Backyard/world/src/TOWN/hero"]; sys.argv = ["dry.py"]
from props import *; import kit, display
def jars(m):
    C = ([(.62, .05, .06), (.75, .70, .62)], [(.10, .35, .12), (.65, .60, .15)], [(.14, .06, .03)]); [display.jar(m, i * .19, 0, 0, .07, .24, C[i], .8, rg=RG(i), kind=i) for i in range(3)]
def papers(m): paperstack(m, RG(1), 17, 0); paperstack(m, RG(2), 8, 2)
def awn(m): awning(m, .47, 5.752, 3.32, "stripe_green", .62, .32, y=-.06, seed=3, val=.19, ends=False, foot=.092)
bad = 0
for f in (jars, papers, awn):
    t = time.time(); m = M()
    try:
        f(m); n = sum(len(v) for v in m.V); lo, hi = np.concatenate(m.V).min(0), np.concatenate(m.V).max(0); assert np.isfinite(np.concatenate(m.V)).all(), "not a number"; assert len(np.concatenate(m.C)) == n, "colours"
        for F, U, mt, sm in m.F: assert F.min() >= 0 and F.max() < n, ("face index", mt); assert U.shape[:2] == F.shape, ("uv", mt, U.shape, F.shape)
        no = {}
        print(f"ok   {f.__name__:8s} {m.tris():7d} triangles, box {np.round(lo, 3)} {np.round(hi, 3)}, materials {sorted(set(q[2] for q in m.F))}, {time.time() - t:.1f}s")
    except Exception: bad += 1; print("BAD ", f.__name__); traceback.print_exc()
sys.exit(bad)
