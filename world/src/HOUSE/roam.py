"""roam.py make OUT.json GROUP [seed]   the owner who does not follow the path: from every few metres of the walk (and from corners of the rooms) he runs off in 8 directions, jumping, then turns at random. Keys as a real player presses them
roam.py read LOG...                     what happened: trapped, fell, thrown back, out of the area, and a picture of every place he got to"""
import sys, json, math, random, re, os, numpy as np
R = "C:/Backyard"; PIECE = os.environ.get("PIECE", "HOME"); G = json.load(open(R + f"/world/game/Test_HERO_{PIECE}.json")); P = np.array([p[:3] for p in G["loop"]], float)
ROOM = [(-2, -7.2, 0), (-.95, -8.6, 0), (2.7, -8.3, 0), (1.2, -6.9, 0), (-.1, -6.2, 0), (2.9, -1.4, 0), (3.1, -4.7, 0), (-1.2, -1.0, 0), (.2, -2.2, 0), (-.7, -4.9, 0), (-3.0, -7.0, 0), (1.9, -8.6, 0), (2.72, -5.2, 2.75), (2.72, -7.0, 1.4)]
OUT = [(6.4, -11, -.27), (8.4, -14, -.27), (-8.5, -13, -.27), (-6.4, -3, -.1), (5.9, -3, -.1), (4, 3, -.19), (-7, 12, -.19), (6, 14, -.19), (7.5, 5, -.19), (0, 16, -.19), (-18, -23, -.4), (18, -23, -.4), (0, -23, -.4), (9, -23, -.4), (-9, -23, -.4), (12, -13, -.27), (-13, -13, -.27), (17, -14, -.27), (-17.5, -12, -.27), (12, -32, -.27), (-12, -32, -.27), (17.5, -32, -.27), (-17.5, -32, -.27), (6, -35, -.27), (-7, -35, -.27), (7, -39, -.27), (-7, -39, -.27)]
def starts(g):
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); L = [P[int(np.argmin(np.abs(s - d)))] for d in np.arange(1, s[-1], 4.5)]; ins = lambda p: -9.2 < p[1] < -.1 and abs(p[0]) < 4.7
    seen = []; [seen.append(tuple(map(float, p))) for p in L if not any(math.dist(p, q) < 2.2 for q in seen)]
    return [p for p in seen if ins(p)] + ROOM if g == "in" else [p for p in seen if not ins(p) and p[1] > -12.5] + [p for p in OUT if p[1] > -12] if g == "yard" else [p for p in seen if not ins(p) and p[1] <= -12.5] + [p for p in OUT if p[1] <= -12]
def store(g):
    """the store map, off its path. shop: inside the grocer, walk: the pavement in front and the car park side, main: the street and the other pavement"""
    s = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]); seen = []; box = lambda p: "shop" if p[1] < -292.6 and 109 < p[0] < 130.5 else "walk" if p[1] < -284 else "main"
    [seen.append(tuple(map(float, p))) for p in (P[int(np.argmin(np.abs(s - d)))] for d in np.arange(1, s[-1], 1.5 if g == "shop" else 4.5)) if box(p) == g and not any(math.dist(p, q) < (1.3 if g == "shop" else 2.5) for q in seen)]
    return seen
ALL = starts
def starts(g): return store(g) if PIECE == "STORE" else [p for p in ALL("street") if (p[0] < 0) == (g[-1] == "W")] if g[:6] == "street" else ALL(g)
def make(f, g, seed=1, nd=8, legs=4):
    r = random.Random(seed); C = [dict(t=.8, key="Down")] * (PIECE == "STORE") + [dict(t=1.0, key="Enter")]; t = 1.8; n = 0      # STORE: the first row of its menu is the house
    for p in starts(g):
        for i in range(nd):
            a = 360 / nd * i + r.uniform(-20, 20); C.append(dict(t=t, place=[p[0], p[1], p[2], a], say=f"START {n}")); C.append(dict(t=t + .06, look=[a, -4])); T0 = t + .1; first = 3.0 if g != "in" else 1.6; end = T0 + first + legs * 1.1
            C += [dict(t=T0, key="W", hold=end - T0 - .05), dict(t=T0 + .02, key="LeftShift", hold=end - T0 - .1)]; q = T0 + r.uniform(.3, .8)
            while q < end - .3: C.append(dict(t=q, key="SpaceBar", hold=.06)); q += r.uniform(.75, 1.3)
            if i % 2 and not (g[:6] == "street" and p[0] > 3) and not (PIECE == "STORE" and p[0] > 123): C.append(dict(t=T0 + .5, key="E", hold=.06)); PIECE == "HOME" and C.append(dict(t=T0 + first + .6, key="E", hold=.06))
            for k in range(legs): a += r.choice((-1, 1)) * r.uniform(60, 170); C.append(dict(t=T0 + first + k * 1.1, look=[a, -4], say="TURN"))
            q = T0 + .2
            while q < end: C.append(dict(t=q, say=".")); q += .2
            t = end + .05; n += 1
    C.sort(key=lambda c: c["t"]); [c.update(t=round(c["t"], 3)) for c in C]; json.dump(dict(out=R + "/checks/HOUSE/roam", cues=C), open(f, "w")); print(f, len(starts(g)), "starts", n, "runs", round(t), "s of game")
if __name__ == "__main__":
    if sys.argv[1] == "make": make(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 1)
RX = re.compile(r"BYPLAY\s+([\d.]+) s key '(.*?)' shot '.*?' (.*?) \| page (\d+) prompt '(.*?)' at \(?(-?[\d.]+), (-?[\d.]+), (-?[\d.]+)\)? eye .*? speed ([\d.]+) seated (\d)")
def load(f):
    r = []
    maps = []
    for l in open(f, encoding="utf8", errors="ignore"):
        if "LogLoad: LoadMap:" in l:      # E at the crossing or Enter on the wrong row of the menu leads to the next map: what comes after it says nothing about this one
            maps.append(l.split("LoadMap:")[1].split("?")[0].strip())
            if len(maps) > 1: print("!! map change to", maps[1], "after", len(r), "lines, the rest is not read:", f); break
        m = RX.search(l)
        if m: r.append((float(m[1]), m[2], m[3].strip(), int(m[4]), m[5], float(m[6]), float(m[7]), float(m[8]), float(m[9]), int(m[10])))
    return r
def read(fs):
    E = np.array(G["edge"]); lo, hi = E.min(0), E.max(0); all_ = []; trap = []; back = []; out = []; low = []; pages = []
    for f in fs:
        A = load(f); n = -1; run = []
        for a in A + [(1e9, "", "START x", 0, "", 0, 0, 0, 0, 0)]:
            if a[2].startswith("START"):
                if len(run) > 8:
                    q = np.array([(b[0], b[5], b[6], b[7], b[9]) for b in run if b[2] in (".", "TURN")])
                    d = np.hypot(*np.diff(q[:, 1:3], axis=0).T); dt = np.diff(q[:, 0])
                    for i in np.nonzero((d > 2.4) & (dt < .45))[0]: back.append((os.path.basename(f), n, round(q[i, 0], 1), q[i, 1:4].round(2).tolist(), "->", q[i + 1, 1:4].round(2).tolist()))
                    for i in range(len(q) - 1):      # held W with at least 3 turns and stayed within 25 cm to the end
                        m = q[i:]
                        if m[-1, 0] - m[0, 0] > 3.2 and np.ptp(m[:, 1]) < .25 and np.ptp(m[:, 2]) < .25 and not m[:, 4].any(): trap.append((os.path.basename(f), n, round(m[0, 0], 1), m[-1, 1:4].round(2).tolist(), "%.1f s" % (m[-1, 0] - m[0, 0]), "from", [round(v, 1) for v in run[0][5:8]])); break
                    all_.append(q)
                n += 1; run = []
            if a[0] < 1e8: run.append(a); a[3] and pages.append((n, a[0], a[3]))
    Q = np.vstack(all_)[:, 1:4]; o = (Q[:, :2] < lo - .05).any(1) | (Q[:, :2] > hi + .05).any(1); print("points", len(Q), "runs", len(all_), "lowest", Q.min(0).round(2).tolist(), "highest", Q.max(0).round(2).tolist())
    print("outside the edge:", int(o.sum()), Q[o][:8].round(2).tolist()); print("menu pages while running:", len(pages), pages[:3])
    print("TRAPPED", len(trap)); [print("  ", *t) for t in trap]; print("THROWN BACK", len(back)); [print("  ", *t) for t in back]
    np.save(R + "/checks/HOUSE/roam/reached.npy", Q); return Q, trap, back
if __name__ == "__main__" and sys.argv[1] == "read": read(sys.argv[2:])
def exits(f, pts, nd=24):
    """from each of these spots: which directions lead out (walk + jump, 1.6 s)"""
    C = [dict(t=.8, key="Down")] * (PIECE == "STORE") + [dict(t=1.0, key="Enter")]; t = 1.8
    for j, p in enumerate(pts):
        for i in range(nd): a = 360 / nd * i; C += [dict(t=t, place=[*p, a], say=f"EXIT {j} {a:.0f}"), dict(t=t + .06, look=[a, -4]), dict(t=t + .1, key="W", hold=1.5), dict(t=t + .15, key="SpaceBar", hold=.06), dict(t=t + .85, key="SpaceBar", hold=.06), dict(t=t + 1.62, say="END")]; t += 1.75
    C.sort(key=lambda c: c["t"]); json.dump(dict(out=R + "/checks/HOUSE/roam", cues=C), open(f, "w")); print(len(pts), "spots", round(t), "s")
def exits_read(f):
    D = {}; k = None
    for a in load(f):
        if a[2].startswith("EXIT"): k = a[2].split()[1:]; s = a[5:8]
        elif a[2] == "END" and k: D.setdefault(int(k[0]), []).append((float(k[1]), math.dist(s[:2], a[5:7]), s, a[5:8]))
    for j, L in D.items(): w = [f"{a:.0f}" for a, d, *_ in L if d > .8]; print(j, [round(v, 2) for v in L[0][2]], "ways out:", len(w), "of", len(L), w, "farthest %.2f m" % max(d for _, d, *_ in L))
if __name__ == "__main__" and sys.argv[1] == "exits": exits_read(sys.argv[2])
def plot(fs, box, out, sc=60):
    """top view of every place reached (blue low, red high)"""
    from PIL import Image, ImageDraw
    x0, y0, x1, y1 = box; im = Image.new("RGB", (int((x1 - x0) * sc), int((y1 - y0) * sc)), (245, 245, 240)); d = ImageDraw.Draw(im); X = lambda x, y: ((x - x0) * sc, (y1 - y) * sc)
    for v in range(int(x0), int(x1) + 1): d.line([X(v, y0), X(v, y1)], fill=(215, 215, 215) if v % 5 else (150, 150, 150)); v % 5 or d.text(X(v, y1 - .1), str(v), fill=(0, 0, 0))
    for v in range(int(y0), int(y1) + 1): d.line([X(x0, v), X(x1, v)], fill=(215, 215, 215) if v % 5 else (150, 150, 150)); v % 5 or d.text(X(x0 + .1, v), str(v), fill=(0, 0, 0))
    d.line([X(*p[:2]) for p in P], fill=(40, 160, 60), width=2); e = [X(*p) for p in G["edge"]]; d.line(e + e[:1], fill=(200, 0, 200), width=2)
    for f in fs:
        L = None
        for a in load(f):
            if a[2].startswith("START"): L = None; continue
            if a[2] not in (".", "TURN"): continue
            q = X(a[5], a[6]); h = max(0, min(1, (a[7] + .4) / 1.6)); c = (int(40 + 215 * h), 60, int(255 - 215 * h)); L and math.dist(L, q) < 2.4 * sc and d.line([L, q], fill=c); d.ellipse([q[0] - 2, q[1] - 2, q[0] + 2, q[1] + 2], fill=c); L = q
    im.save(out)
if __name__ == "__main__" and sys.argv[1] == "plot": plot(sys.argv[8:], [float(v) for v in sys.argv[2:6]], sys.argv[6], float(sys.argv[7]))
