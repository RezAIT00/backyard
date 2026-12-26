"""what.py PATCH NAME:SHOT:x,y[:note] ...    whose is it? the things behind a pixel of a picture (NAME = shots_NAME.json, x y in a 1600 x 900 picture): first hit and what comes behind it. Start through q.py nul."""
import sys, os, json, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import load, checks as C
P = sys.argv[1]; OUT = load.ROOT + "/checks/WORLD/inspect"; bx = [x[4:] for x in sys.argv if x.startswith("box=")]; b = [float(x) for x in bx[0].split(",")] if bx else None; W, t = load.load(P, (b[:3], b[3:]) if b else None); s = C.Scene(W, t); J = {}      # box=x0,y0,z0,x1,y1,z1: small and quick, needs no queue
for q in [x for x in sys.argv[2:] if not x.startswith("box=")]:
    n, c, xy, *note = q.split(":"); J.setdefault(n, {x["name"]: x for x in json.load(open(f"{OUT}/shots_{n}.json"))["shots"]}); k = J[n][c]; x, y = map(float, xy.split(",")); f = np.array(k["fwd"], float); f /= np.linalg.norm(f); r = np.cross(f, k.get("up", [0, 0, 1])); r /= np.linalg.norm(r); u = np.cross(r, f); h = np.tan(np.radians(k["hfov"]) / 2)
    D = np.array([f + r * h * ((x + dx) / 800 - 1) - u * h * ((y + dy) / 800 - 450 / 800) for dx, dy in ((0, 0), (3, 0), (-3, 0), (0, 3), (0, -3))]); D /= np.linalg.norm(D, axis=1)[:, None]; O = np.tile(np.array(k["pos"], float), (5, 1)); hit = {}
    a = np.zeros(5)
    for deep in range(4):
        d, tr, ins = t.ray(O + D * (a[:, None] + 1e-4), D, 60.)
        for i in np.nonzero(np.isfinite(d))[0]: a[i] += d[i] + 1e-4; pc = t.base[ins[i]] + t.tc[tr[i]]; m = s.mesh[pc]; hit.setdefault((deep, s.name(pc), s.slot(tr[i], m)), (O[i] + D[i] * a[i], pc))
        a[~np.isfinite(d)] = 1e3
    print(f"## {q} eye {k['pos']}"); [print(f"   {k_[0]} {k_[1]} [{k_[2]}] at {p[0]:.2f} {p[1]:.2f} {p[2]:.2f} size {' x '.join(f'{v:.3f}' for v in (s.hi - s.lo)[pc])}") for k_, (p, pc) in sorted(hit.items(), key=lambda z: z[0][0])[:7]]
