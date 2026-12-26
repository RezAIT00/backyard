"""swaptree.py home|mill|main [write]     puts pruned street trees where trees hang over a pavement (same place, same height), sets the film spruce back, trims bushes to the fence line. Touches only those plants: .inst, plants.json, raw.npz, trunks.json, K_trunk.
Then import the levels it names, and overhang.py ROAD for the proof."""
import sys, os, json, glob, numpy as np; R = "C:/Backyard"; sys.path[:0] = [R + "/world", R + "/world/src/FLORA"]
import plan, foot, scatter, overhang as ov; OUT = scatter.OUT; F = np.diag([1., -1, 1, 1]); LIB = json.load(open(OUT + "/lib.json"))
NEW = dict(maple=["T_stmaple_a", "T_stmaple_b"], linden=["T_stlinden_a", "T_stlinden_b"], oak=["T_stoak_a", "T_stoak_b"], cherry=["T_stcherry_a"], young=["T_styoung_a", "T_styoung_b"], hornb=["T_stmaple_b"]); TOP = dict(cherry=1.02, young=1.05)
class Level:
    def __init__(s, n): s.n = n; s.D = f"{OUT}/plant/{n}"; s.J = json.load(open(s.D + "/plants.json")); s.raw = dict(np.load(s.D + "/raw.npz")); s.I = {p["mesh"]: foot.inst(f"{s.D}/{p['mesh']}.inst") for p in s.J["plants"] if p["mesh"][:2] in ("T_", "B_", "F_", "K_")}; s.ch = set(); s.log = []
    def take(s, m, i): X = s.I[m][i].copy(); s.I[m] = np.delete(s.I[m], i, 0); s.ch.add(m); s._raw(m, X, None); return X
    def give(s, m, X): s.I[m] = np.concatenate([s.I[m], X[None]]) if m in s.I and len(s.I[m]) else X[None]; s.ch.add(m); s._raw(m, None, X)
    def _raw(s, m, old, new):
        k = "m_" + m; A = s.raw.get(k, np.zeros((0, 4, 4)))
        if old is not None and len(A): A = np.delete(A, np.hypot(A[:, 0, 3] - old[0, 3], A[:, 1, 3] - old[1, 3]).argmin(), 0)
        if new is not None: A = np.concatenate([A, new[None]])
        s.raw[k] = A
    def trunk(s, x, y, m, X):      # the hidden cylinder follows the new trunk
        if "K_trunk" not in s.I: return
        K = s.I["K_trunk"]; i = np.hypot(K[:, 0, 3] - x, K[:, 1, 3] - y).argmin()
        if np.hypot(K[i, 0, 3] - x, K[i, 1, 3] - y) > .8: return
        r, cx, cy = scatter.trunk(m); k = np.linalg.norm(X[:3, 0]); K[i, 0, 0] = K[i, 1, 1] = k * r * 1.08; K[i, :3, 3] = X[:3, :3] @ np.array([cx, cy, 0.]) + X[:3, 3]; s.ch.add("K_trunk")
        for t in s.T(): 
            if np.hypot(t[0] - x, t[1] - y) < .05: t[0], t[1] = float(X[0, 3]), float(X[1, 3])
    def T(s):
        if not hasattr(s, "tr"): s.tr = [list(t) for t in json.load(open(s.D + "/trunks.json"))]
        return s.tr
    def swap(s, m, i, new, scale, xy=None):
        X = s.take(m, i); x, y = X[0, 3], X[1, 3]; k = np.linalg.norm(X[:3, 0]); X[:3, :3] *= scale / k
        if xy is not None: X[0, 3], X[1, 3] = xy; X[2, 3] += float(plan.surface(*xy) - plan.surface(x, y))
        s.give(new, X); s.trunk(x, y, new, X) if m[:2] == "T_" else None; s.log.append(f"{s.n} {m} x{k:.2f} at {x:.2f} {y:.2f} -> {new} x{scale:.2f}" + (f" at {xy[0]:.2f} {xy[1]:.2f}" if xy is not None else ""))
    def save(s):
        for m in s.ch:
            f = f"{s.D}/{m}.inst"; X = F @ s.I[m] @ F; e = [p for p in s.J["plants"] if p["mesh"] == m]
            if not len(X): os.remove(f) if os.path.exists(f) else None; s.J["plants"] = [p for p in s.J["plants"] if p["mesh"] != m]; s.raw.pop("m_" + m, None); continue
            X[:, :3, 3] *= 100; X.astype("f4").tofile(f); e[0].update(n=len(X)) if e else s.J["plants"].append(dict(mesh=m, file=m, n=len(X)))
        if hasattr(s, "tr"): json.dump(s.tr, open(s.D + "/trunks.json", "w")); s.raw["T"] = np.array(s.tr, float).reshape(-1, 2)
        json.dump(s.J, open(s.D + "/plants.json", "w")); np.savez(s.D + "/raw.npz", **s.raw); print("written", s.n, len(s.log), "plants")
SUN = np.degrees(np.arctan2(.695, -.434))
def turn(lv, box):      # azaleas: the side with more flowers (+x) looks to the sun
    s = Level(lv); r = np.random.default_rng(3)
    for m in [m for m in s.I if m.startswith("B_azalea")]:
        for X in s.I[m]:
            if not (box[0] < X[0, 3] < box[1] and box[2] < X[1, 3] < box[3]): continue
            k = np.linalg.norm(X[:3, :3], axis=0); a = np.radians(SUN + r.uniform(-28, 28)); old = X.copy(); X[:3, :3] = np.array([[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]) * k; s._raw(m, old, X.copy()); s.ch.add(m); s.log.append(f"{lv} {m} at {X[0, 3]:.2f} {X[1, 3]:.2f} turned to the sun")
    return s
def go(roads, keep=lambda q: True, spruce=False, write=False):
    L = {}; lv = lambda n: L.setdefault(n, Level(n)); W = ov.check(roads); n = {}
    if spruce:
        s = lv("FL_HERO_HOME"); X = s.I["T_spruce_film"][0]
        if abs(X[0, 3] - 23.5) < .2: s.swap("T_spruce_film", 0, "T_spruce_film", 12.77 / LIB["T_spruce_film"]["size"][2], (22.26, -14.83))      # 5 % nearer to the film's eye and 5 % smaller: same picture, free pavement
    for q in sorted([q for q in W if keep(q)], key=lambda q: (q["level"], q["plant"], -q["i"])):      # last number first, the others keep theirs
        s = lv(q["level"]); m = q["plant"]; kind = m.split("_")[1]
        if m[:2] == "T_" and kind in NEW and (q["n_walk"] > 60 or q["n_road"] > 400):
            c = [t for t in NEW[kind] if t in LIB]; t = c[int(abs(q["x"] * 7 + q["y"] * 3)) % len(c)]; h = LIB[m]["size"][2] * q["scale"]; s.swap(m, q["i"], t, float(np.clip(h / LIB[t]["size"][2], .88, TOP.get(kind, 1.22))))
        elif m[:2] in ("B_", "F_") and not m.startswith("F_tub") or kind == "hazel":
            if q["n_walk"] < 20: continue
            M = s.I[m][q["i"]]; p = ov.cloud(m) @ M[:3, :3].T + M[:3, 3]; e = plan.edge(q["road"]); line = plan.ROADS[q["road"]]["line"]; h = p[:, 2] - M[2, 3]; d = plan.dist(line, p[:, 0], p[:, 1])[0]; lo = np.percentile(d[h < 2.4], .3); own = abs(q["off"]); ext = own - lo; room = own - e["back"] - .06; f = float(np.clip(room / ext, .62, 1)); mv = max(0., ext * f - room); x, y, a = plan.at(q["road"], q["m"], (own + mv) * np.sign(q["off"])); s.swap(m, q["i"], m, q["scale"] * f, (x, y) if mv > .02 else None)
    for s in L.values(): print("\n".join(s.log)); s.save() if write else None
    return L
if __name__ == "__main__":
    w = "write" in sys.argv; a = sys.argv[1]
    if a == "home": go([plan.HOME], lambda q: q["plant"][:2] != "H_" and q["plant"] not in ("T_maple_hero", "T_plum_tall", "T_spruce_film"), True, w); [(lambda s: (print("\n".join(s.log)), s.save() if w else None))(turn(l, (-62, 62, -46, 12))) for l in ("FL_FRONT", "FL_HERO_HOME", "FL_STREET")]
    if a == "mill": go([plan.MILL, plan.SIDE], write=w)
    if a == "main": go([plan.MAIN], lambda q: q["level"] == "FL_TOWN", write=w)
