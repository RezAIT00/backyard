"""plant.py [part ...]: WORLD's planting with FLORA's tool -> levels FL_WORLD (verges, street trees) and FL_WFIELD (hollow field, belts, soft ends).   python plant.py street field"""
import sys, math, numpy as np; R = "C:/Backyard"; sys.path[:0] = [R + "/world/src/FLORA", R + "/world/src/WORLD"]
import scatter, plan, json; from scatter import along; HOME, MILL, SIDE, REAR, MAIN = plan.HOME, plan.MILL, plan.SIDE, plan.REAR, plan.MAIN
do = sys.argv[1:] or ["street", "field"]
def verge(k, m): e = plan.edge(k); return along(k, m * (e["kerb"] + .15), m * (e["verge_end"] - .0))
if "street" in do:
    P = scatter.Planting("FL_WORLD", seed=41)
    for k in (HOME, MILL, SIDE):
        for m in (1, -1): P.lawn(verge(k, m), "mown" if (k, m) != (MILL, -1) else "wild")
    # street trees: only on the side without wires (north / east), 11 to 17 m apart, not in front of drives, lamps, signs
    r = np.random.default_rng(6); Z = [z for z in json.load(open(R + "/world/zones/WORLD.json"))]; D = json.load(open(R + "/world/drives.json")); c = [np.mean(z["poly"], 0) for z in Z]
    for k, kinds in ((HOME, ("stlinden", "stmaple", "stlinden", "stcherry")), (MILL, ("stmaple", "stlinden", "stoak")), (SIDE, ("stcherry", "stlinden"))):
        e = plan.edge(k); off = (e["kerb"] + e["verge_end"]) / 2 + .05; L = plan.length(plan.ROADS[k]["line"]); s = 6.
        while s < L - 14:
            x, y = plan.at(k, s, off)[:2]
            if all(math.hypot(d["x"] - x, d["y"] - y) > 3.2 for d in D) and all(math.hypot(q[0] - x, q[1] - y) > 3. for q in c) and not (-7 < x < 13 and k == HOME) and r.random() < .74:
                q_ = (kinds[int(r.integers(len(kinds)))], x, y, float(r.uniform(.88, 1.2)))                    # st... = FLORA's street trees, pruned: nothing under 2.5 m over the pavement (HOME 99). dice first: the other trees stay where they are
                if not (k == HOME and math.hypot(x - 13.6, y + 18.9) < 1.5) and all(plan.dist(q['line'], x, y)[0] > 6 for n, q in plan.ROADS.items() if n != k): P.put(*q_, sink=.05)      # not in the mouth of another road (a cherry stood in the side street); 4 m behind FLORA's big street oak, closed the sky over the roof in the film's garden picture (FLORA, LIGHT 25 Dec)
                s += r.uniform(11, 17)
            else: s += 2.
    # what grows in a verge nobody sprays, and what lies under the street trees
    V = [verge(k, m) for k in (HOME, SIDE) for m in (1, -1)] + [verge(MILL, 1)]; T = list(P.T)
    P.scatter({"W_dandelion": 4, "W_clover": 3, "W_plantain": 4}, V, spacing=.95, clump=.8, grain=5, clear=.06, size=(.7, 1.15), sink=.01)
    P.scatter({"W_tuft": 4, "W_dock": 2, "W_dandelion": 1, "W_parsley": 2, "W_plantain": 1}, verge(MILL, -1), spacing=.9, clump=.7, grain=6, clear=.08, size=(.6, 1.0), sink=.01)
    for x, y in T: n = r.integers(5, 10); a = r.uniform(0, 6.283, n); q = r.uniform(.5, 3.4, n); u, v = x + q * np.cos(a), y + q * np.sin(a); z = [plan.surface(*c) for c in zip(u, v)]; P.put("L_few", u, v, r.uniform(.7, 1.1, n), z=np.array(z), sink=.004)
    P.save()
if "field" in do:       # open ground, belts of trees and the soft ends of the world: where nobody else plants
    P = scatter.Planting("FL_WFIELD", seed=42); have = scatter.lib(); RD = lambda f, d: json.load(open(R + "/" + f)) if __import__("os").path.exists(R + "/" + f) else d
    lots = [np.array(l["poly"], float) for l in RD("world/src/STREET/plants.json", {}).get("lawns", [])] + [np.array(f["poly"], float) for f in RD("world/src/TOWN/footprints.json", []) if isinstance(f, dict) and "poly" in f] + [np.array(f["pts"], float) for f in RD("world/paving.json", []) if "pts" in f]
    def grow(q, m): c = q.mean(0); d = q - c; return c + d * (1 + m / np.maximum(np.hypot(*d.T), .1))[:, None]
    lots.append(np.array(scatter.disc(128, -128, 21)))                       # far.py's barn and silo
    lots0 = [q.tolist() for q in lots]; lots3 = [grow(q, 4.).tolist() for q in lots]
    def dloop(x, y): return plan.dist(plan.LOOP, x, y)[0]
    droad = lambda x, y: np.min([plan.dist(plan.ROADS[k]["line"], x, y)[0] for k in (HOME, MILL, REAR, MAIN)], 0)
    def mine(x, y):     # 1 where WORLD plants: not the creek woods (CREEK), not the back yard (YARD), not the square (TOWN)
        w = (x < -58) & (y > -300) | (x < 0) & (y < -62) & (y > -300) & (x < -20 + (y + 300) * -.1); yard = (np.abs(x) < 24) & (y > -20) & (y < 47); sq = (x > 92) & (x < 172) & (y > -272) & (y < -228); return ~(w | yard | sq)
    inner = lambda x, y: (y < -58) & (y > -262) & (x < np.interp(y, [-290, -90], [292, 268])) & (x > -60)
    near = lambda x, y: np.min([plan.dist(plan.ROADS[k]['line'], x, y)[0] / w for k, w in ((HOME, 22), (MILL, 36), (REAR, 13), (MAIN, 23))], 0)
    # rough grass where you can see it from the road: up to 34 m from a road, thinner cover beyond comes from the ground's own colour
    P.lawn(lambda x, y: (mine(x, y) & (near(x, y) < 1 + .25 * plan.noise(x, y, 14)) & (droad(x, y) > 5.2)).astype(float), "meadow", avoid=lots0, clear=.05)
    # woods: outside the loop, from the back of the gardens outwards, open edge with bushes and young trees
    wood = lambda x, y: (mine(x, y) & ~inner(x, y) & (dloop(x, y) < 112) & (droad(x, y) > 17)) * np.clip((droad(x, y) - 15) / 22, .12, 1.)
    P.scatter({k: w for k, w in dict(maple=3, oak=2, birch=2, linden=2, spruce=1.2, hornb=1).items() if k in have}, wood, spacing=9.5, clump=.45, grain=38, clear=3.2, tree=5.5, avoid=lots3, size=(.72, 1.2), sink=.08)
    for k, sp, w0, w1 in (("hazel", 6.5, 13, 34), ("young", 9, 12, 45), ("lilac", 15, 13, 26)):
        if k in have: P.scatter(k, lambda x, y: (mine(x, y) & ~inner(x, y) & (droad(x, y) > w0) & (droad(x, y) < w1)).astype(float), spacing=sp, clump=.7, grain=16, clear=1.6, tree=2.2, avoid=lots3, size=(.7, 1.25), sink=.04)
    # the hollow between gardens and shops: pasture with old field hedges and a few single trees
    for line in ([(-30, -118), (40, -124), (102, -121)], [(152, -132), (190, -128), (262, -124)], [(96, -64), (102, -121)], [(176, -128), (170, -196)]):
        P.scatter({k: w for k, w in dict(hazel=5, young=2, hornb=1, maple=.5, oak=.6).items() if k in have}, scatter.along(line, -1.6, 1.6), spacing=2.6, clump=.35, grain=18, clear=1.5, avoid=lots3, size=(.75, 1.2), sink=.04)
    P.scatter({k: 1 for k in ("oak", "maple", "linden") if k in have}, lambda x, y: (mine(x, y) & inner(x, y) & (droad(x, y) > 24)).astype(float) * .8, spacing=19, clump=.6, grain=60, clear=5, tree=9, avoid=lots3, size=(.85, 1.2), sink=.08)
    # the wild edge: brambles and nettles along the field hedges and the wood, cow parsley and docks in the meadow beside Mill Road
    west = along(MILL, -(plan.edge(MILL)["back"] - 1.2), -(plan.edge(MILL)["back"] + 9)); P.scatter({"W_parsley": 4, "W_dock": 2, "W_nettle": 2, "W_sedge": 1}, west, spacing=1.15, clump=.8, grain=7, clear=.15, avoid=lots0, size=(.7, 1.05), sink=.02)
    for line in ([(152, -132), (190, -128), (262, -124)], [(176, -128), (170, -196)]): P.scatter({"W_bramble": 3, "W_nettle": 3, "W_parsley": 2}, along(line, -3.2, 3.2), spacing=1.9, clump=.5, clear=.3, avoid=lots3, size=(.7, 1.1), sink=.03)
    P.scatter({"W_bramble": 3, "W_fern": 3, "W_nettle": 2}, lambda x, y: (mine(x, y) & ~inner(x, y) & (droad(x, y) > 11) & (droad(x, y) < 24) & (dloop(x, y) < 34)).astype(float), spacing=2.4, clump=.8, grain=11, clear=.5, avoid=lots3, size=(.7, 1.1), sink=.03)
    # soft limits: hedges and thickets where the roads stop. Behind the closed field gates of the lane, behind the turning place of the home street, both sides of Main Street behind the road works
    if "hedge" in have:
        for x in (-198.5, 198.5): P.hedge([(x, 53.4), (x, 66)], h=1.7); P.hedge([(x, 48.1), (x, 38)], h=1.7)
        P.hedge([(-203, -33.5), (-211, -30), (-213.5, -23), (-211, -15), (-203, -11.5)], h=1.6)
    thick = {k: w for k, w in dict(hazel=5, lilac=1, viburnum=1, young=1.5, elder=2, hawthorn=2).items() if k in have}
    for a in ([(-216, -36), (-205, -36), (-214, -28), (-216, -12), (-205, -9), (-216, -4), (-226, -20)], [(-201, 53), (-201, 70), (-213, 70), (-213, 30), (-201, 30), (-201, 48)], [(201, 53), (201, 72), (214, 72), (214, 30), (201, 30), (201, 48)]):
        P.scatter(thick, a, spacing=2.6, clump=.25, clear=.8, tree=1.2, size=(.75, 1.2), sink=.04); P.scatter({k: 1 for k in ("maple", "birch", "oak") if k in have}, a, spacing=6.5, clump=.2, clear=2, tree=3, size=(.7, 1.05), sink=.08)
    P.save()

if "ends" in do:        # HS_FAR: what closes the view from the grocer's pavement: Main Street runs into trees in the west, tree tops stand behind the low roofs and the car park
    P = scatter.Planting("HS_FAR", seed=77); have = scatter.lib(); r = np.random.default_rng(77); ks = [k for k in ("maple", "oak", "linden", "birch", "hornb") if k in have]; done = []
    def stand(x0, x1, y0, y1, n, a, b, gap=4.6):
        for _ in range(n * 30):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if len([1 for q in done if math.hypot(q[0] - x, q[1] - y) < gap]) or n <= 0: continue
            done.append((x, y)); P.put(ks[int(r.choice(len(ks), p=np.array([4, 3, 2, 1.5, 1.5][:len(ks)]) / sum([4, 3, 2, 1.5, 1.5][:len(ks)])))], x, y, float(r.uniform(a, b)), sink=.08); n -= 1
    stand(-44, -33, -316, -276, 13, .95, 1.3); stand(-62, -46, -330, -262, 16, 1.05, 1.45, 6.); stand(70, 160, -336, -322, 17, .95, 1.35); stand(20, 96, -254, -246, 9, .9, 1.25)
    und = {k: 1 for k in ("hazel", "viburnum", "elder", "hawthorn", "lilac") if k in have}
    if und: P.scatter(und, [(-31, -318), (-31, -274), (-37, -274), (-37, -318)], spacing=2.3, clump=.2, clear=.6, tree=1.2, size=(.85, 1.3), sink=.04)
    P.save()
