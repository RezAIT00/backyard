"""faultcams.py OUT.json [numbers]   a camera in front of every open SHOPS number of board/faults/STORE.md: standing on free floor, about a metre away, with a clear line past the furniture. -> checks/SHOPS/flt/NNN.png"""
import json, re, sys, math, os, numpy as np
R = "C:/Backyard"; J = json.load(open(R + "/world/src/TOWN/shells.json"))["grocer"]; M = np.array(J["matrix_uvw_to_film"]); I = np.linalg.inv(M); BX = [(np.array(a), np.array(c)) for a, c in json.load(open(R + "/world/src/SHOPS/tex/GROCER_boxes.json"))]
s = open(R + "/board/faults/STORE.md", encoding="utf-8").read(); s = s[s.index("## SHOPS"):]; s = s[:s.index("\n## ", 5)]; want = [int(x) for x in sys.argv[2:] if x.isdigit()]; F = []
for l in s.splitlines():
    c = [x.strip() for x in l.split("|")]
    if len(c) > 4 and c[1].isdigit() and "~~" not in c[2] and (not want or int(c[1]) in want): F.append((int(c[1]), c[2], [float(x) for x in re.findall(r"-?\d+\.\d+", c[3])[:3]]))
u0, u1 = J["interior"]["u"]; v0, v1 = J["interior"]["v"]
def free(p, m=.16): return u0 + m < p[0] < u1 - m and v0 + m < p[1] < v1 - m and not any((a[:2] - m < p[:2]).all() and (p[:2] < c[:2] + m).all() and c[2] > .35 for a, c in BX)
def hits(p, q):
    n = 0
    for t in np.linspace(.05, .88, 40): x = p + (q - p) * t; n += any((a + .01 < x).all() and (x < c - .01).all() for a, c in BX)
    return n
out = []
for n, w, P in F:
    q = (I @ (*P, 1))[:3]; best = None
    for d in np.arange(.55, 2.4, .1):
        for an in np.arange(0, 360, 10):
            for z in ((1.5, 1.68) if q[2] > .9 else (1.1, 1.5)):
                p = np.array([q[0] + d * math.cos(math.radians(an)), q[1] + d * math.sin(math.radians(an)), z])
                if not free(p): continue
                c = hits(p, q) * .25 + abs(d - 1.0) * .8 + abs(z - q[2]) * .15
                if best is None or c < best[0]: best = (c, p)
    if best is None: print("no place for", n, q.round(2)); continue
    p = best[1]; f = M[:3, :3] @ (q - p); f /= np.linalg.norm(f); out.append(dict(name=f"{n:03d}", pos=[round(float(x), 4) for x in (M @ (*p, 1))[:3]], fwd=[round(float(x), 5) for x in f], up=[0, 0, 1], hfov=62)); print(n, "at", q.round(2), "from", p.round(2), "cost %.2f" % best[0], w[:60])
json.dump(dict(out=R + "/checks/SHOPS/flt", settle=240, measure=5, shots=[dict(out[0], name="_warm")] + out), open(sys.argv[1], "w"), indent=1)
