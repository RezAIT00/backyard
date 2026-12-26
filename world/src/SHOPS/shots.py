"""shots.py OUT.json FOLDER name:u,v,w,yaw,pitch[,hfov[,ev]] ...   camera list for hero.sh from places in the grocer (metres, u right, v into the house, w up; yaw 0 = into the house, 90 = towards larger u)"""
import json, sys, math, numpy as np
R = "C:/Backyard"; M = np.array(json.load(open(R + "/world/src/TOWN/shells.json"))["grocer"]["matrix_uvw_to_film"])
def cam(q):
    n, a = q.split(":"); a = [float(x) for x in a.split(",")]; u, v, w, y, p = a[:5]; y, p = math.radians(y), math.radians(p); f = M[:3, :3] @ (math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)); s = dict(name=n, pos=[round(float(x), 4) for x in (M @ (u, v, w, 1))[:3]], fwd=[round(float(x), 5) for x in f / np.linalg.norm(f)], up=[0, 0, 1], hfov=a[5] if len(a) > 5 else 78)
    if len(a) > 6 and a[6]: s["ev"] = a[6]
    return s
L = [cam(q) for q in sys.argv[3:]]; json.dump(dict(out=sys.argv[2], settle=240, measure=20, shots=[dict(L[0], name="_warm")] + L), open(sys.argv[1], "w"), indent=1); print(len(L), "shots")
