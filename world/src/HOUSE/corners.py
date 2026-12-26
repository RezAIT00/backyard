"""corners.py make HOME|STORE OUT.json   run and jump at every corner of the edge from 3 m inside, 5 directions, 8 s each (run it with NUL=1 walk.sh keys)
corners.py LOG                       where one ended: metres outside the edge (it is a hole if that grows past 2)"""
import sys, math, json; sys.path[:0] = ["C:/Backyard/world/src/HOUSE"]; R = "C:/Backyard"
def edge(m): return [tuple(p) for p in json.load(open(R + f"/world/game/Test_HERO_{m}.json"))["edge"]]
def inside(q, E):
    r = False
    for i in range(len(E)):
        (x1, y1), (x2, y2) = E[i - 1], E[i]
        if (y1 > q[1]) != (y2 > q[1]) and q[0] < (x2 - x1) * (q[1] - y1) / (y2 - y1) + x1: r = not r
    return r
def off(q, E):
    b = 1e9
    for i in range(len(E)): a, c = E[i - 1], E[i]; d = (c[0] - a[0], c[1] - a[1]); k = max(0, min(1, ((q[0] - a[0]) * d[0] + (q[1] - a[1]) * d[1]) / max(1e-9, d[0] ** 2 + d[1] ** 2))); b = min(b, math.dist(q, (a[0] + k * d[0], a[1] + k * d[1])))
    return -b if inside(q, E) else b
if sys.argv[1] == "make":
    m, f = sys.argv[2:4]; E = edge(m); z = -.3 if m == "HOME" else -5.2; C = [dict(t=.8, key="Down")] * (m == "STORE") + [dict(t=1.0, key="Enter")]; t = 1.8; n = 0
    for i, c in enumerate(E):
        best = max(((c[0] + 3 * math.cos(a), c[1] + 3 * math.sin(a)) for a in [k * math.pi / 18 for k in range(36)]), key=lambda q: -off(q, E)); 
        if off(best, E) > -1.2: print("corner", c, "too narrow"); continue
        a0 = math.degrees(math.atan2(c[1] - best[1], c[0] - best[0]))
        for d in (0, -20, 20, -40, 40):
            C += [dict(t=t, place=[*best, z, a0 + d], say=f"CORNER {i} {c[0]:.2f} {c[1]:.2f} {d}"), dict(t=t + .06, look=[a0 + d, -4]), dict(t=t + .1, key="W", hold=7.8), dict(t=t + .12, key="LeftShift", hold=7.7)] + [dict(t=t + .3 + .7 * k, key="SpaceBar", hold=.06) for k in range(10)] + [dict(t=t + .5 + .5 * k, say="AT") for k in range(15)] + [dict(t=t + 8, say="END")]; t += 8.1; n += 1
    C.sort(key=lambda c: c["t"]); json.dump(dict(out=R + "/checks/HOUSE/roam", cues=C), open(f, "w")); print(f, len(E), "corners", n, "runs", round(t), "s of game")
else:
    f = sys.argv[1]; sys.argv = ["x", "x"]; import roam; W = {}; k = None; m = "STORE" if "Test_HERO_STORE" in open(f, encoding="utf8", errors="ignore").read(400000) else "HOME"; E = edge(m)
    for a in roam.load(f):
        if a[2].startswith("CORNER"): k = tuple(a[2].split()[1:4]); W.setdefault(k, []).append([]) if len(a[2].split()) == 5 else None
        elif a[2] in ("AT", "END") and k in W: W[k][-1].append((off(a[5:7], E), a[5:8]))
    for k, L in W.items(): print(m, "corner", *k, "| farthest outside", " ".join("%.1f" % max(0, max(o for o, _ in r)) for r in L if r), "| at the end", " ".join("%.1f" % max(0, r[-1][0]) for r in L if r), "m | lowest z %.1f" % min(p[2] for r in L for _, p in r))
    print(m, "worst", max((round(o, 2), [round(v, 1) for v in p]) for L in W.values() for r in L for o, p in r))
