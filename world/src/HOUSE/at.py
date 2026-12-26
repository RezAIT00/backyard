"""at.py x y z radius AREA...   which loose parts of the exports lie at a place (film metres): name, part number, box, triangles"""
import sys; sys.path.insert(0, "C:/Backyard/world/src/HOUSE")
from geo import *
p = np.array([float(v) for v in sys.argv[1:4]]); rad = float(sys.argv[4])
for a in sys.argv[5:]:
    J = json.load(open(f"{R}/unreal/export/{a}.json")); b = f"{R}/unreal/export/{a}.bin"
    for r in J["meshes"]:
        nv, nt, o = r["nv"], r["nt"], r["off"]
        if nt > 3000000: continue
        P = np.fromfile(b, np.float32, nv * 3, offset=o).reshape(-1, 3); I = np.fromfile(b, np.int32, nt * 3, offset=o + nv * 12).reshape(-1, 3); H = (P + (np.array(r["at"]) if "at" in r else 0)) / 100 * np.array([1, -1, 1])
        if ((H.min(0) - rad > p) | (H.max(0) + rad < p)).any(): continue
        c, *_ = comps(P, I); T = H[I]; hit = ((T.min(1) - rad < p) & (T.max(1) + rad > p)).all(1)
        for i in np.unique(c[hit]): z = T[c == i]; print(f"{a} {r['name']} part {i} tris {len(z)}  {z.min((0, 1)).round(3).tolist()} .. {z.max((0, 1)).round(3).tolist()}  slot {[q[:2] for q in r['slots']][:2]}")
