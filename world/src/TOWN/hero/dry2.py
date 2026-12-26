"""runs whole parts of the store front without Blender (bpy is a dummy): finds names that do not exist, wrong shapes, materials nobody made.   python dry2.py grocer cobbler walk dimetest"""
import sys, time, traceback, json, builtins; from unittest.mock import MagicMock
for n in ("bpy", "mathutils", "mathutils.bvhtree", "mathutils.noise", "mathutils.geometry", "mathutils.kdtree", "bmesh"): sys.modules[n] = MagicMock()
import numpy as np
_cr = np.cross
def cross2(a, b, *k, **q): a, b = np.asarray(a), np.asarray(b); return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0] if a.shape[-1] == 2 and b.shape[-1] == 2 and not k and not q else _cr(a, b, *k, **q)          # Blender's numpy still takes flat vectors
np.cross = cross2
class KD:          # the nearest neighbours of Blender's kdtree, with scipy
    def __init__(s, n): s.p = np.zeros((n, 3))
    def insert(s, c, i): s.p[i] = c
    def balance(s): from scipy.spatial import cKDTree; s.t = cKDTree(s.p)
    def find_n(s, c, n): d, i = s.t.query(c, min(n, len(s.p))); return [(s.p[k], int(k), float(e)) for e, k in zip(np.atleast_1d(d), np.atleast_1d(i))]
    def find(s, c): d, i = s.t.query(c); return s.p[i], int(i), float(d)
sys.modules["mathutils.kdtree"].KDTree = KD; sys.modules["mathutils"].kdtree = sys.modules["mathutils.kdtree"]
class T:          # nothing hides anything
    @staticmethod
    def FromPolygons(*a, **k): return T()
    def ray_cast(s, *a): return (None, None, None, None)
sys.modules["mathutils.bvhtree"].BVHTree = T; sys.modules["mathutils"].Vector = lambda v: np.array(v, float); sys.modules["mathutils"].Matrix = lambda v: np.array(v, float)
sys.modules["mathutils.geometry"].tessellate_polygon = lambda L: [(0, i, i + 1) for i in range(1, sum(map(len, L)) - 1)]
H = r"C:/Backyard/world/src/TOWN/hero"; sys.path[:0] = [H + "/..", H]; ids = sys.argv[1:] or ["grocer"]; sys.argv = ["store.py", "--", *ids, "out=DRY"]
dump = json.dump; json.dump = lambda *a, **k: None          # a dry run writes nothing
op = builtins.open
def ro(f, mode="r", *a, **k):
    if any(c in mode for c in "wax+"): import io; print("  (would write", str(f)[-50:] + ")"); return io.BytesIO() if "b" in mode else io.StringIO()
    return op(f, mode, *a, **k)
import props; props.bring.get = lambda *a, **k: []          # real models are not loaded: the rest of the house is still tested
import display; display.bsize = lambda k: np.array([[0., 0, 0], [1, 1, 1]])
class Pic:          # Blender's picture, read with PIL: bottom row first, 0..1
    def __init__(s, f): from PIL import Image; s.a = np.asarray(Image.open(str(f)).convert("RGBA"), np.float32)[::-1] / 255; s.size = s.a.shape[1::-1]; s.pixels = s
    def foreach_get(s, b): b[:] = s.a.ravel()
sys.modules["bpy"].data.images.load = lambda f, **k: Pic(f) if "ad_" in str(f) else MagicMock()
src = op(H + "/store.py", encoding="utf-8").read().replace("kit.cull = cull;", "kit.cull = lambda *a: None;")          # which hidden faces go is only known with Blender's rays; without that step a dry run takes seconds
src = src; import kit; seen = set(); D = kit.M.data
def data(s, name, only=None):
    fs = [f for f in s.F if only is None or only(f[2])]
    if not fs: return None
    n = sum(map(len, s.V)); V = np.concatenate(s.V); assert np.isfinite(V).all(), name + ": not a number"; assert len(np.concatenate(s.C)) == n, name + ": colours"
    for F, U, mt, sm in fs: assert F.min() >= 0 and F.max() < n and U.shape[:2] == F.shape, (name, mt, U.shape, F.shape); seen.add(mt)
    return MagicMock()
kit.M.data = data; g = dict(__name__="dry", __file__=H + "/store.py"); builtins.open = ro; t0 = time.time()
bad = 0
try: exec(compile(src, H + "/store.py", "exec"), g); print(f"ok   {ids} {time.time() - t0:.1f}s", flush=True)          # fronts3.py calls main() itself
except Exception: bad = 1; print("BAD ", ids); traceback.print_exc(limit=-4)
import hmats as mats; lost = sorted(k for k in seen if k not in kit.MD and k != "glass" and not k.startswith("emit")); print("materials used", len(seen), "| not defined:", lost); sys.exit(bad + bool(lost))
