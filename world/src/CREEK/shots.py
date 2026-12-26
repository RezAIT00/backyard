"""python shots.py OUT.json name=s[,off[,yaw[,pitch[,eye]]]] ...   cameras on the walk. s = metres along PATH from the town end, off = metres left, yaw = degrees left of walking direction, pitch down < 0. eye 1.68 above the ground
a name starting with x = free camera: xname=x,y,z,yaw,pitch (film degrees from +X)"""
import sys, json, math, numpy as np, cground as g, plan
L = []; ev = -2.6
for a in sys.argv[2:]:
    n, v = a.split("="); v = [float(q) for q in v.split(",")]
    if n == "ev": ev = v[0]; continue
    if n[0] == "x": x, y, z, yaw, pit = v; h = math.radians(yaw)
    else:
        s, off, yaw, pit, eye = (v + [0, 0, 0, -4, 1.68][len(v):])[:5]; x, y, h = (float(q) for q in g.path_at(s, off)); h += math.radians(yaw); z = float(g.gz(x, y)[0]) + eye
        for b in plan.BRIDGES:
            if abs(s - b["s"]) < b["span"] / 2 + .2 and abs(off) < 1.5: z = b["z"] + eye + .1
    p = math.radians(pit); L.append(dict(name=n, pos=[round(x, 3), round(y, 3), round(z, 3)], fwd=[math.cos(h) * math.cos(p), math.sin(h) * math.cos(p), math.sin(p)], up=[0, 0, 1], hfov=78, ev=ev))
json.dump(dict(out="C:/Backyard/checks/CREEK", settle=240, measure=40, shots=[dict(L[0], name='warm')] + L), open(sys.argv[1], "w"), indent=0); print(len(L), "shots")
