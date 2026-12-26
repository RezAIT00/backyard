"""up.py PATCH box=x0,y0,z0,x1,y1,z1 x,y,z[:dx,dy,dz] ...   what a ray from this point meets, both ways (default up and down), distance in mm"""
import sys, os, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C
P = sys.argv[1]; b = [float(x) for x in sys.argv[2][4:].split(",")]; W, t = load.load(P, (b[:3], b[3:])); s = C.Scene(W, t)
for a in sys.argv[3:]:
    q = a.split(":"); p = np.array([[float(x) for x in q[0].split(",")]]); d = np.array([[float(x) for x in q[1].split(",")]]) if len(q) > 1 else np.array([[0, 0, 1.]]); d = d / np.linalg.norm(d)
    for sg in (1, -1):
        far = 0; out = []
        for _ in range(6):
            h, tr, ins = t.ray(p + d * sg * (far + 1e-4), d * sg, 6.)
            if not np.isfinite(h[0]): break
            far += float(h[0]) + 1e-4; pc = t.base[ins[0]] + t.tc[tr[0]]; out.append(f"{far*1000:.0f} {s.name(pc)}")
        print(a, "+" if sg > 0 else "-", " | ".join(out))
