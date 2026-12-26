"""treepits.py [write]     the three young street trees on the bookshop side of Main Street stood in bare concrete: same pit of setts as round the linden opposite (L_pit_a, lies on the paving),
with the linden's weeds turned a quarter each time and thinned out. Only FL_TOWN: .inst, plants.json, raw.npz. Then import FL_TOWN."""
import sys, os, json, math, glob, numpy as np; R = "C:/Backyard"; sys.path[:0] = [R + "/world", R + "/world/src/FLORA"]
import plan, foot, scatter, swaptree as sw; OUT = scatter.OUT; A = np.array; G = foot.Ground(); SRC = f"{OUT}/plant/FL_HERO_STORE"; L0 = A([107.29, -289.89])
def gz(x, y):
    v = G.at(A([x]), A([y]))[0][0]; return float(v) if np.isfinite(v) else float(scatter.ground(A([x]), A([y]))[0]) + .014      # outside the measured patch the plan reads 11 to 17 mm low here
def tang(x, y): s = plan.where(plan.MAIN, x, y)[0]; a, b = plan.at(plan.MAIN, s - 1, 0)[:2], plan.at(plan.MAIN, s + 1, 0)[:2]; return math.atan2(b[1] - a[1], b[0] - a[0])
def rot(a): c, s = math.cos(a), math.sin(a); return A([[c, -s, 0], [s, c, 0], [0, 0, 1.]])
PIT = foot.inst(f"{SRC}/L_pit_a.inst")[0]; C0 = PIT[:3, 3]; t0 = math.atan2(PIT[1, 0], PIT[0, 0])
kit = [(os.path.basename(f)[:-5], X) for f in sorted(glob.glob(SRC + "/*.inst")) if os.path.basename(f)[0] not in "TK" and "pit" not in f for X in foot.inst(f) if np.abs(rot(-t0) @ (X[:3, 3] - C0))[:2].max() < .80]
if __name__ == "__main__":
    s = sw.Level("FL_TOWN"); r = np.random.default_rng(9); tall = []; SGN = -1.      # street direction runs west, so -v is north, away from the kerb

    for m in {k for k, _ in kit} | {"L_pit_a"}:
        f = f"{s.D}/{m}.inst"
        if m not in s.I and os.path.exists(f): s.I[m] = foot.inst(f)
    if "L_pit_a" in s.I and len(s.I["L_pit_a"]): sys.exit("the pits are already there")
    print("kit", len(kit), "plants round the linden")
    for n, (x, y, du) in enumerate(((109.32, -277.12, 0.), (100.38, -278.11, 0.), (91.43, -279.11, .10))):      # du: the third pit moves 10 cm along the street, away from the foot of a parking meter
        a = tang(x, y); q = rot(a); cx, cy = (A([x, y, 0]) + q @ A([du, 0, 0]))[:2]; c = [gz(*(A([cx, cy, 0]) + q @ A([u, v, 0]))[:2]) for u in (-.6, 0, .6) for v in (-.6, 0, .6)]; z = max(c); z0 = gz(cx, cy)
        X = np.eye(4); X[:3, :3] = q @ rot((n + 1) * math.pi / 2); X[:3, 3] = cx, cy, z - .005; s.give("L_pit_a", X); k = 0      # setts reach 75 mm down: no gap at the low corner
        for m, K in kit:
            if r.random() < .34: continue
            p = rot(-t0) @ (K[:3, 3] - C0); inn = np.abs(p[:2]).max() < .60; T = q @ rot((n + 1) * math.pi / 2) @ rot(-t0); Y = K.copy(); Y[:3, :3] = T @ K[:3, :3] * r.uniform(.8, 1.12); w = T @ (K[:3, 3] - C0); Y[0, 3], Y[1, 3] = cx + w[0], cy + w[1]
            if not inn and np.hypot(Y[0, 3] - x, Y[1, 3] - y) < .3: continue
            Y[2, 3] = z - .005 + p[2] if inn else gz(Y[0, 3], Y[1, 3]) - .003; 
            v = (rot(-a) @ (Y[:3, 3] - A([cx, cy, 0])))[1]; h = sw.LIB[m]["size"][2] * np.linalg.norm(Y[:3, 2]); side = v * SGN > .40      # the side where people walk
            if h > .09 and side: Y[:3, :3] *= .09 / h; h = .09
            if np.abs((rot(-a) @ (Y[:3, 3] - A([cx, cy, 0])))[1] + SGN * .80) < .08: continue      # not on the kerb stone
            s.give(m, Y); k += 1; tall.append((round(float(h), 3), m, "walk" if side else "in/kerb"))
        print(f"tree {x} {y}: street direction {math.degrees(a):.1f}, ground {min(c):.3f} .. {max(c):.3f}, measured {bool(np.isfinite(G.at(A([cx]), A([cy]))[0][0]))}, pit at {cx:.2f} {cy:.2f} {z - .005:.3f}, {k} plants")
    print("tallest", sorted(tall, reverse=True)[:6], "walking side", max(t for t in tall if t[2] == "walk"))
    if "write" in sys.argv: s.save()
