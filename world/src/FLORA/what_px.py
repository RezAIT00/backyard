"""what_px.py PATCH JOB.json SHOT x0,y0,x1,y1 u,v ...    which meshes lie under a pixel of a game picture: every hit of the straight ray, and of the ray mirrored at the first pane. u, v = 0..1 in the picture; x0.. = box to load (small = quick)"""
import sys, json, numpy as np, math
R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/WORLD/inspect"); sys.path.insert(0, R + "/world"); import load
P, J, S, B = sys.argv[1:5]; b = [float(v) for v in B.split(",")]; q = next(s for s in json.load(open(J))["shots"] if s["name"] == S); W, t = load.load(P, box=((b[0], b[1], -7), (b[2], b[3], 6)))
nrm = lambda v: np.asarray(v, float) / np.linalg.norm(v); f = nrm(q["fwd"]); r = nrm(np.cross(f, [0, 0, 1])); u = np.cross(r, f); tx = math.tan(math.radians(q["hfov"]) / 2); o = np.array(q["pos"], float)
def go(o, d, n, tag):
    out = []; c = o.copy(); L = 0
    for _ in range(n):
        h, tri, ins = t.ray(c[None], d[None], 40.)
        if ins[0] < 0: break
        L += h[0]; m = t.tmesh[ins[0]]; k = t.corners(tri, ins)[0]; e = max(np.linalg.norm(k[a] - k[(a + 1) % 3]) for a in range(3)); sl = W["slots"][m][W["sl"][tri[0]]] if W["sl"][tri[0]] < len(W["slots"][m]) else "?"; p = c + d * h[0]; out.append((f"{L:.2f}", W["names"][m], str(sl[-1]), f"edge {e * 100:.1f} cm", p.round(2).tolist())); 
        if tag and "glass" in W["names"][m]: go(p, d * [1, -1, 1], 5, False)
        c = c + d * (h[0] + .0008); L += .0008
    print("   straight" if tag else "   mirrored", *out, sep="\n      ")
for a in sys.argv[5:]: x, y = [float(v) for v in a.split(",")]; print("pixel", a); go(o, nrm(f + r * (2 * x - 1) * tx + u * (1 - 2 * y) * tx * 9 / 16), 6, True)
