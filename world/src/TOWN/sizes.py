import sys; sys.path.insert(0, r"C:/Backyard/world/src/TOWN"); from display import *; import re
for k in sorted(set(re.findall(r'"([a-z_]+)"', open(RT + "/world/src/TOWN/display.py").read()))):
    if os.path.exists(RT + f"/assets/conv/{k}.blend"): lo, hi = bsize(k); print("SZ", k, np.round(hi - lo, 2), "tris", sum(len(me.loop_triangles) or len(me.polygons) for me in get(k)), len(get(k)))
