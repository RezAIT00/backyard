"""python shotgen.py AREA shell name:u,v,w,yaw,pitch,ev[,hfov] ... -> checks/SHOPS/AREA/shots.json (first shot is doubled as a warm-up)"""
import sys, json, math, os
import numpy as np
R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); A, sh = sys.argv[1:3]; W = np.array(json.load(open(R + "/world/src/TOWN/shells.json"))[sh]["matrix_uvw_to_film"]) if sh != "-" else np.eye(4); L = []
for s in sys.argv[3:]:
    n, q = s.split(":"); q = [float(x) for x in q.split(",")]; u, v, w, ya, pi, ev = q[:6]; y, p = math.radians(ya), math.radians(pi); d = np.array([math.sin(y) * math.cos(p), math.cos(y) * math.cos(p), math.sin(p)]); L.append(dict(name=n, pos=[round(float(x), 4) for x in (W @ [u, v, w, 1])[:3]], fwd=[round(float(x), 5) for x in W[:3, :3] @ d], up=[0, 0, 1], hfov=q[6] if len(q) > 6 else 78, ev=ev))
o = f"{R}/checks/SHOPS/{A}"; os.makedirs(o, exist_ok=True); json.dump(dict(out=o, settle=240, measure=30, shots=[dict(L[0], name="warm")] + L), open(o + "/shots.json", "w"), indent=1); print(o)
