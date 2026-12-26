"""plantings.py PART ...   FLORA's own plantings with scatter.py: front street town creek joints. Then ./ue.sh ue_flora.py plant FL_X"""
import sys, json, math, numpy as np, scatter, plan; from scatter import along, disc, rd, noise
A = np.array; do = sys.argv[1:]; d_ = lambda line, x, y: plan.dist(line, x, y)[0]
_G = {}
def dmap(key, f, step=1.):
    """a slow function of x, y as a map with 1 m steps, looked up from then on"""
    if key not in _G:
        gx, gy = np.meshgrid(np.arange(scatter.X0, scatter.X1 + step, step), np.arange(scatter.Y0, scatter.Y1 + step, step)); _G[key] = f(gx, gy).astype("f4")
    M = _G[key]
    def g(x, y):
        u, v = (np.asarray(x, float) - scatter.X0) / step, (np.asarray(y, float) - scatter.Y0) / step; i, j = np.clip(np.floor(u).astype(int), 0, M.shape[1] - 2), np.clip(np.floor(v).astype(int), 0, M.shape[0] - 2); a, b = np.clip(u - i, 0, 1), np.clip(v - j, 0, 1); return (M[j, i] * (1 - a) + M[j, i + 1] * a) * (1 - b) + (M[j + 1, i] * (1 - a) + M[j + 1, i + 1] * a) * b
    return g
def inside(p, x, y):
    p = A(p, float); x, y = np.asarray(x, float), np.asarray(y, float); o = np.zeros(np.shape(x), bool)
    for (a, b), (c, d) in zip(p, np.roll(p, -1, 0)): o ^= ((b > y) != (d > y)) & (x < (c - a) * (y - b) / ((d - b) if d != b else 1e-9) + a)
    return o
def gaps(P, where, kind="wild", dist=30.):
    """rough grass wherever nobody has planted within `dist` of the walk. where(x, y) -> bool"""
    import cover; own = {scatter.OUT + "/plant/" + P.name}; c = cover.cover((P.name,)); dl = dmap("loop", lambda x, y: d_(plan.LOOP, x, y)); lots = [l["poly"] for l in rd("world/src/STREET/plants.json", {}).get("lawns", [])]; beds = [b["poly"] for b in rd("world/src/STREET/plants.json", {}).get("beds", [])]
    def f(x, y): i, j = ((x - scatter.X0) / cover.R).astype(int).clip(0, cover.W - 1), ((y - scatter.Y0) / cover.R).astype(int).clip(0, cover.H - 1); return (~c[j, i] & (dl(x, y) < dist) & where(x, y) & ~((np.abs(x) < 9) & (y > -17) & (y < 18))).astype(float)
    r0, P.r = P.r, np.random.default_rng(P.seed + 77); P.lawn(f, kind, avoid=lots + beds, clear=.04); P.r = r0      # its own dice: what others plant must not move my trees
def weeds(P, area, much=1., avoid=(), clover=1.):
    """what grows by itself in a mown lawn: carpets of clover, dandelion and plantain in groups, longer tufts where the mower does not reach (walls, posts, edges, tree feet)"""
    if clover: P.scatter("G_clov", area, .66, clump=0., clear=.38, avoid=avoid, size=(.7, 1.15), most=int(6000 * clover), cond=lambda x, y: np.clip((noise(x, y, 3.1, 77) - .66) * 7, 0, .9) * clover)
    P.scatter({"dandelion": 3, "plantain": 2, "clover": 1}, area, .62 / much ** .5, clump=.9, grain=2.6, clear=.07, avoid=avoid, size=(.55, .95), tilt=True)
    h = scatter.hard(); P.scatter({"tuft": 5, "G_edge": 1, "dandelion": .7, "plantain": .5}, area, .22, clump=.75, grain=1.1, clear=.03, avoid=avoid, size=(.42, .85), tilt=True, cond=lambda x, y: (scatter.look(h, x, y) < .20) * .8)
def front():
    P = scatter.Planting("FL_FRONT", 11); r = P.r; b1 = [(-5.95, -10.42), (-4.9, -10.5), (-3.2, -10.38), (-1.52, -10.44), (-1.45, -9.42), (-5.95, -9.42)]; b2 = [(2.45, -10.95), (3.95, -10.95), (3.95, -10.25), (2.45, -10.25)]; lw = [(-8.1, -16.93), (8.05, -16.93), (8.05, -9.4), (-8.1, -9.4)]
    path = [(3.9, -13.6), (2.6, -12.6), (1.9, -11.9)]; P.lawn(lw, "mown", avoid=[b1, b2], worn=lambda x, y: np.clip(1.1 - d_(path, x, y) / .8, 0, .8) + np.clip(1.2 - np.hypot(x + 5.2, y + 14.2) / 1.7, 0, .6)); weeds(P, lw, 1., [b1, b2])
    P.hedge([(-7.75, -16.6), (.35, -16.6)], h=.92); P.hedge([(2.05, -16.6), (3.85, -16.6)], h=.92); P.hedge([(-7.95, -16.4), (-7.95, -13.2)], h=1.1)
    for y, k, s in ((-12.6, "viburnum", .62), (-11.6, "azalea_b", 1.), (-10.9, "spirea", .8)): P.put(k, -7.55, y, s=s)
    for y, k, s in ((-16., "viburnum", .6), (-14.9, "rose", 1.), (-13.7, "azalea_a", 1.05), (-12.5, "spirea", .85), (-11.2, "laurel", .5), (-10.1, "rose", .95)): P.put(k, 7.6, y, s=s)
          # the film's maple stands here: hero_home()
    # the bed under the windows, after a photograph (checks/STREET/photos/h_blue_cape.jpg): azaleas on the wall, a mass of hosta in front, nothing above .55 m under the study window x -3.05..-1.35
    for x, y, k, s in ((-5.38, -9.95, "rhodo_a", .60), (-4.5, -9.92, "rhodo_b", .66), (-3.62, -9.80, "azalea_c", .62), (-2.85, -9.72, "azalea_b", .46), (-2.25, -9.76, "box_b", .66), (-1.8, -9.74, "azalea_b", .42), (2.95, -10.0, "box_c", .62)): P.put(k, x, y, s=s)
    x = -5.75
    while x < -1.6: lo = x > -3.2; P.put("hosta", x, -10.24 + r.normal(0, .06), s=r.uniform(.62, .78) if lo else r.uniform(.78, 1.02)); x += r.uniform(.30, .42)
    P.scatter({"geranium": 3, "tulip_pink": 1}, [(-5.9, -10.05), (-1.6, -10.05), (-1.6, -9.6), (-5.9, -9.6)], .34, clump=.6, grain=.8, clear=.03, size=(.7, .95)); P.scatter({"tuft": 3, "dandelion": 1, "G_edge": .4}, b1, .25, clump=.7, grain=.9, clear=.03, size=(.4, .7), cond=lambda x, y: y < -10.3)
    for x, y, k, s in ((2.75, -10.55, "hosta", .75), (3.2, -10.62, "hosta", .9), (3.65, -10.5, "azalea_b", .55), (2.62, -10.8, "geranium", .9), (3.5, -10.82, "geranium", 1.)): P.put(k, x, y, s=s)
    P.scatter({"tulip_red": 2, "daffodil": 2, "bluebell": 1}, b2, .24, clump=.4, grain=.8, clear=.03, size=(.75, 1.)); P.save()
def boards(P):
    """rough grass right up to the outside of the film garden's fences. Called last, so nothing before it changes its place"""
    r = np.random.default_rng(1212); r0, P.r = P.r, r
    y = np.arange(-.1, 17.2, .22); [P.put("G_wild_q", x0 + r.normal(0, .02, len(y)), y, s=r.uniform(.8, 1.1, len(y)), sink=.01) for x0 in (8.40, -8.40)]
    P.lawn([(-9.2, 17.2), (9.2, 17.2), (9.2, 18.3), (-9.2, 18.3)], "wild", rim=False); x = np.arange(-9., 9., .24); P.put("G_wild_q", x, 17.30 + r.normal(0, .02, len(x)), s=r.uniform(.8, 1.15, len(x)), sink=.01); P.scatter({"tuft": 5, "W_nettle": .6, "W_dock": 1, "dandelion": 1}, [(-9., 17.22), (9., 17.22), (9., 17.62), (-9., 17.62)], .3, clump=.6, grain=1.2, clear=-1, size=(.6, 1.)); P.r = r0
def street():
    S = rd("world/src/STREET/plants.json", {}); LT = rd("world/src/STREET/lots.json", {}); P = scatter.Planting("FL_STREET", 12); r = P.r; hs = {h["id"]: h for h in LT["houses"]}; beds = {}; look = {}
    for b in S["beds"]: beds.setdefault(b["id"], []).append(b)
    veg = A([v[:2] for v in S.get("veg", [])]) if S.get("veg") else np.zeros((0, 2)); vp = []
    if len(veg):          # the ground of the vegetable beds stays bare
        from scipy.cluster.hierarchy import fcluster, linkage
        for c in np.unique(k := fcluster(linkage(veg, "single"), 1.2, "distance")): q = veg[k == c]; a, b = q.min(0) - .25, q.max(0) + .25; vp.append([(a[0], a[1]), (b[0], a[1]), (b[0], b[1]), (a[0], b[1])])
    import zlib; h32 = lambda t: zlib.crc32(str(t).encode()); av = [b["poly"] for b in S["beds"]] + vp; K = {}
    for l in S["lawns"]: i = l["id"]; q = h32(i) % 100; look[i] = "S5" if i == "S5" else "dry" if q < 18 else "wild" if q > 95 else "mown"; K.setdefault((look[i], q % 2, i[0] == "E"), []).append(l["poly"])
    s5 = [v for k, v in K.items() if k[0] == "S5"]; K = {k: v for k, v in K.items() if k[0] != "S5"}
    if s5:       # the house across the street, after h_ewing_cape.jpg: patchy, thin, a track from the drive to the patio, open to the pavement
        tr = [(-7.6, -33.2), (-4.6, -33.6), (-1.7, -34.4)]; P.lawn(s5[0], "dry", avoid=av, high=(.85, 1.1), worn=lambda x, y: np.clip(1.15 - d_(tr, x, y) / .85, 0, .85) + np.clip(1.2 - np.hypot(x + 4.6, y + 31.6) / 1.6, 0, .6))
    # the strip between kerb and pavement along Home Street, near the film house: mown by the owners now and then, trodden, full of weeds
    vg = [[(-60, a), (60, a), (60, b), (-60, b)] for a, b in ((-19.55, -18.35), (-28.15, -26.95))]; P.lawn(vg, "dry", high=(1., 1.35), rim=True); weeds(P, vg, 1.6, clover=.8)
    for x0 in (8.12, -8.12): y = np.arange(-9.3, 0, .22); P.put("G_wild_q", x0 + r.normal(0, .02, len(y)), y, s=r.uniform(.85, 1.15, len(y)), sink=.01)      # unmown foot of the film garden's side fences
    near = [l["poly"] for l in S["lawns"] if min(math.hypot(q[0], q[1] + 22) for q in l["poly"]) < 55]; weeds(P, near, 1., av)
    for (k, tall, e), A_ in K.items(): P.lawn(A_, k, turn=math.radians(-81) if e else 0., avoid=av, high=(1.1, 1.35) if tall else (.85, 1.08))      # one call per kind: fewer cut squares at the lot lines
    P.lawn([(8.1, -16.93), (29.5, -16.93), (29.5, -10.5), (8.1, -10.5)], "mown", avoid=av + [l["poly"] for l in S["lawns"]]); gaps(P, lambda x, y: (x > -98) & (y > -205) & ((x > -58) | (y < 51)) & ~((x > 7) & (x < 30) & (y < -9.5) & (y > -17.5)) & ~((np.abs(x) < 60) & (y < -18.2) & (y > -28.4)))
    for h in S["hedge"]: P.hedge(h["line"], h=h["h"], plant="hedge" if h32(h["line"][0][1]) % 3 else "beech")
    # beds: every garden its own mood. shrubs along the wall under the window sills (.9 m), one kind of flower per group in front
    MOOD = [(("rose", "spirea", "viburnum", "lilac"), {"lavender": 2, "geranium": 3, "tulip_pink": 2, "narcissus": 1}), (("box", "box", "azalea"), {"tulip_red": 3, "tulip_white": 2, "daffodil": 1}), (("azalea", "laurel", "viburnum"), {"hosta": 2, "bluebell": 3, "fern": .5}), (("spirea", "wild", "rose"), {"geranium": 2, "daffodil": 3, "bluebell": 2, "strap": .5}), (("box", "azalea", "purple"), {"tulip_yellow": 3, "tulip_red": 1, "daffodil": 2, "tulip_dark": 1})]
    hi = {n: v["size"][2] for n, v in rd("assets/flora/out/lib.json", {}).items()}
    for i, bs in beds.items():
        sh, low = MOOD[h32(i) % 5]
        for b in bs:
            q = A(b["poly"], float); n = len(q) // 2; back, frt = q[:n], q[n:][::-1]; wall = b["side"] < 4 and len(frt) == n
            if wall:
                l = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(back, axis=0).T))]); x = r.uniform(.3, .7)
                while x < l[-1] - .3:
                    if r.random() < .82: g = lambda Q: A([np.interp(x, l, Q[:, 0]), np.interp(x, l, Q[:, 1])]); o, f = g(back), g(frt); m = P.names(sh[int(r.integers(len(sh)))]); m = m[int(r.integers(len(m)))]; c = o + (f - o) * r.uniform(.36, .46); P.put(m, c[0], c[1], s=min(r.uniform(.68, .98) / hi[m], 1.05), z=scatter.ground(c[:1], c[1:]) + .01)
                    x += r.uniform(.85, 1.5)
                fp = [*map(tuple, back * .42 + frt * .58), *map(tuple, (frt * .96 + back * .04)[::-1])]
            else: fp = b["poly"]; P.scatter({sh[0]: 1}, b["poly"], 1.7, clump=0, clear=-1, size=(.42, .55))
            P.scatter(low, fp, .23, clump=.78, grain=1.2, clear=-1, sink=-.03)
    for v in S.get("veg", []): P.put("hosta", v[0], v[1], s=r.uniform(.38, .55))
    for x, y, z in S.get("pot", []): P.put(("geranium", "tulip_red", "lavender", "box_b", "tulip_yellow", "daffodil")[int(r.integers(6))], x, y, s=.8, z=z - .02)
    for l in S["lawns"]:      # trees and shrubs of each garden: few in front, more behind, on the borders, never in a row
        if l["id"] == "S5": continue      # planted by hand: S5_plants.json
        i, q = l["id"], A(l["poly"], float); c = q.mean(0); h = hs.get(i); a = [b["poly"] for b in beds.get(i, [])]
        rg = l["poly"]; edge = lambda x, y, q=np.vstack([q, q[:1]]).tolist(): (plan.dist(q, x, y)[0] < 1.5).astype(float)
        P.scatter({"apple": 2, "cherry": 2, "young": 2, "birch": 2, "maple": 1, "hornb": 1, "spruce": .7, "linden": .6}, rg, 8.5, clump=.3, clear=3.1, tree=5.5, avoid=a, size=(.55, .82), sink=.04); P.scatter({"viburnum": 2, "lilac": 1.5, "spirea": 1, "azalea": 1, "laurel": 2, "rose": 1, "dogwood": 1, "purple": .6, "hazel": .4}, rg, 2.7, cond=edge, clump=.55, grain=7, clear=.75, tree=1.2, avoid=a, size=(.6, 1.05), sink=.02)
        P.scatter({"tuft": 3, "dandelion": 2, "nettle": .4, "dock": .7}, rg, .85, cond=edge, clump=.7, grain=3, clear=.12, avoid=a, size=(.6, 1.)); P.scatter({"dandelion": 2, "clover": 3, "plantain": 2}, rg, 1.9 if look[i] != "mown" else 2.9, clump=.8, grain=4, clear=.15, avoid=a)
    boards(P)
    P.save()
def tubs(P):
    """the finished plantings of tubs.py stand in TOWN's stone tubs and half barrels: same spots, same turn as TOWN's own export, z = the soil in the tub (stone .51, barrel .46)"""
    import foot; old = [m for m in P.I if m.startswith("F_tub_")]; [P.I.pop(m) for m in old]
    for k in range(4):
        for X in foot.inst(f"{scatter.ROOT}/unreal/export/TOWN_planter{k}_0.inst"): x, y, z = X[:3, 3]; P.add(("F_tub_a", "F_tub_b", "F_tub_c", "F_tub_d")[k], [x], [y], [z + (.46 if k % 2 else .51)], [math.atan2(X[1, 0], X[0, 0])], [1.]); P.fixed.append((float(x), float(y), .30))
def town():
    P = scatter.Planting("FL_TOWN", 13); r = P.r; q = plan.SQUARE; sq = [(q["x"][0], q["y"][0]), (q["x"][1], q["y"][0]), (q["x"][1], q["y"][1]), (q["x"][0], q["y"][1])]; st = (131.6, -258.3); bs = (145, -250)
    ring = lambda c, a, b: (lambda x, y: ((np.hypot(x - c[0], y - c[1]) > a) & (np.hypot(x - c[0], y - c[1]) < b)).astype(float)); beds = [disc(*st, 2.5)]
    P.lawn([(116, -273), (173, -273), (173, -226), (116, -226)], "mown", avoid=beds, turn=.12); P.lawn([(90, -273), (116, -273), (116, -226), (90, -226)], "wild"); gaps(P, lambda x, y: (y < -205) & (x > -58))
    oak = (163.5, -257.5); P.put("oak_big", *oak, s=1., rz=.6, sink=.05)                 # not at (128, -243): its crown is 24 m wide and would grow into the library
    for x, y, k, s in ((126.5, -230.8, "hornb_a", .95), (118.5, -229.5, "linden_a", .85), (160.3, -230.5, "birch_b", .9), (129.8, -243.2, "cherry_c", 1.05), (161.5, -245.2, "cherry_a", .95), (121.5, -264.5, "linden_b", .9), (119.5, -254., "cherry_b", .9), (149.5, -266.2, "maple_c", .72)): P.put(k, x, y, s=s, sink=.05)
    P.scatter({"tulip_red": 3, "tulip_yellow": 2, "tulip_white": 2}, ring(st, .9, 2.4), .17, clump=.35, grain=1.2, clear=.08); P.scatter({"lavender": 1}, ring(st, 2.2, 2.6), .35, clump=0, clear=.15, size=(.5, .7))
    P.scatter({"daffodil": 4, "narcissus": 2, "bluebell": 2}, ring((129.8, -243.2), .8, 3.4), .34, clump=.9, grain=1.6, clear=.2); P.scatter({"daffodil": 4, "narcissus": 2, "bluebell": 2}, ring(oak, 1.4, 4.4), .34, clump=.9, grain=1.6, clear=.2); P.scatter({"clover": 3, "dandelion": 2, "plantain": 1}, sq, 1.7, clump=.8, grain=6, clear=.15, avoid=beds); P.scatter({"L_few": 2, "twigs": 1}, disc(163.5, -257.5, 8), 1.4, clump=.5, clear=.3); P.scatter("petals", disc(161.5, -245.2, 3), .9, clump=.3, clear=-.5); P.scatter("petals", disc(119.5, -254, 3), .9, clump=.3, clear=-.5)
    M = plan.ROADS[plan.MAIN]["line"]; e = plan.edge(plan.MAIN)
    for x0, x1, side in ((88, 112, -1), (300, 328, 1), (300, 328, -1)):       # pavement trees
        s0, s1 = sorted((plan.where(plan.MAIN, x0, np.interp(x0, *A(sorted(M)).T))[0], plan.where(plan.MAIN, x1, np.interp(x1, *A(sorted(M)).T))[0]))
        for s in np.arange(s0 + 2, s1, 9.): x, y = plan.at(plan.MAIN, s, side * (e["kerb"] + .95))[:2]; P.put(("linden", "young", "linden")[int(r.integers(3))], x, y, s=r.uniform(.72, .9), sink=.03)
    tubs(P); P.save()
def creek():
    P = scatter.Planting("FL_CREEK", 14); r = P.r; PA, CR = plan.PATH, plan.CREEK; Z = rd("world/src/STREET/plants.json", {}); lots = [l["poly"] for l in Z.get("lawns", [])]; HOME, REAR = plan.HOME, plan.REAR
    def mine(x, y): return ((x < -58) & (y > -300) | (x < -20 + (y + 300) * -.1) & (y < -62) & (y > -300)) & ~((x > -58) & (y > -62))
    dp = dmap('dp', lambda x, y: d_(PA, x, y)); dc = dmap('dc', lambda x, y: np.minimum(d_(CR, x, y), d_(plan.OUTLET, x, y))); dr = dmap('dr', lambda x, y: np.minimum(d_(plan.ROADS[HOME]["line"], x, y), d_(plan.ROADS[REAR]["line"], x, y))); pe = plan.pond_e; ps = dmap('ps', lambda x, y: plan.dist(PA, x, y)[1]); view = lambda x, y: (ps(x, y) > 545) & (ps(x, y) < 593) & (pe(x, y) < 2.6) & (dp(x, y) < 14)
    sun = lambda x, y: np.clip((noise(x, y, 34, 7) - .60) * 6, 0, 1)                                   # clearings
    P.put("oak_big", -197.67, -142.10, s=1., rz=math.radians(93.6))                                   # CREEK's rope swing
    swing = [(-197.67, -148.1), (-204.5, -148.1), (-204.5, -136.1), (-197.67, -136.1)]
    # what follows the water: alder, willow, a few birches leaning over it
    bank = lambda x, y: (mine(x, y) & (dc(x, y) < 8.5) & (dp(x, y) > 1.9) & ~view(x, y)) * .85; P.scatter({"alder": 5, "willow": 1.3, "birch": 1.2, "hazel": 1.5}, bank, 5.2, clump=.45, grain=16, clear=1.25, tree=2.6, avoid=[swing], size=(.75, 1.2), sink=.06)
    P.scatter({"willow": 2, "alder": 2, "birch": 1}, lambda x, y: ((pe(x, y) > 1.18) & (pe(x, y) < 1.9) & ~view(x, y)) * .8, 7.5, clump=.4, clear=2.2, tree=4, size=(.85, 1.2), sink=.06)
    wood = lambda x, y: (mine(x, y) & (dr(x, y) > 12) & (dp(x, y) > 1.75) & (dc(x, y) > 6) & ~view(x, y)) * np.clip(1.15 - dp(x, y) / 95, 0, 1) * (1 - .85 * sun(x, y))
    P.scatter({"maple": 2.4, "oak": 2.2, "birch": 2.2, "hornb": 2.2, "linden": 1.2, "spruce": .8, "snag": .16}, wood, 6.1, clump=.35, grain=22, clear=1.7, tree=2.9, avoid=lots + [swing], size=(.72, 1.22), sink=.08)
    P.scatter({"young": 3, "hazel": 3, "hornb": .6}, lambda x, y: (mine(x, y) & (dr(x, y) > 9) & (dp(x, y) > 1.6) & (dp(x, y) < 46) & ~view(x, y)).astype(float), 5.4, clump=.6, grain=12, clear=1.35, tree=1.5, avoid=lots + [swing], size=(.55, 1.15), sink=.04)
    U = lambda x, y: (mine(x, y) & (dp(x, y) < 38) & (dr(x, y) > 6)).astype(float); N = lambda w: (lambda x, y: (U(x, y) > 0) * (dp(x, y) < w).astype(float)); open_ = lambda x, y: np.clip(.25 + sun(x, y), 0, 1); shade = lambda x, y: np.clip(1.1 - sun(x, y), 0, 1)
    P.scatter({"wild": 2, "bramble": 3, "dogwood": 1, "hazel": .6}, lambda x, y: U(x, y) * (dp(x, y) > 1.9), 3.6, clump=.75, grain=9, clear=1.0, tree=.7, avoid=lots + [swing], size=(.65, 1.1), sink=.03)
    P.scatter({"fern": 1}, lambda x, y: N(26)(x, y) * shade(x, y), 1.15, clump=.85, grain=7, clear=.45, tree=.35, avoid=lots, size=(.7, 1.25), tilt=True); P.scatter({"nettle": 3, "parsley": 2, "dock": 1}, lambda x, y: N(16)(x, y) * open_(x, y), .8, clump=.9, grain=6, clear=.3, tree=.3, avoid=lots, size=(.7, 1.2))
    P.scatter({"bluebell": 6, "geranium": .5}, lambda x, y: N(15)(x, y) * shade(x, y) * (noise(x, y, 42, 9) > .5), .36, clump=1., grain=8, clear=.25, tree=.25, avoid=lots, size=(.8, 1.15), most=24000); P.scatter({"ivyground": 1}, lambda x, y: N(15)(x, y) * shade(x, y), 1.1, clump=.95, grain=9, clear=.35, avoid=lots, tilt=True, most=7000)
    P.scatter({"L_oak": 3, "L_maple": 2, "L_few": 2, "twigs": 1}, lambda x, y: N(13)(x, y) * shade(x, y), .92, clump=.25, clear=-.55, avoid=lots, tilt=True, size=(.85, 1.2)); P.scatter({"branch": 1}, N(16), 4.5, clump=.5, clear=.6, avoid=lots, tilt=True); P.scatter({"moss": 1}, N(10), 1.5, clump=.85, grain=5, clear=.05, avoid=lots, tilt=True, size=(.7, 1.5))
    P.scatter({"tuft": 3, "G_edge": 2, "sedge": 1}, lambda x, y: N(15)(x, y) * np.clip(.35 + sun(x, y) + (dp(x, y) < 2.2) * .5, 0, 1), .52, clump=.7, grain=4, clear=.06, avoid=lots, size=(.6, 1.2), tilt=True, most=60000)
    P.lawn(lambda x, y: N(26)(x, y) * np.clip(.5 + (sun(x, y) - .55) * 2 + (noise(x, y, 2.6, 21) - .5) * 1.5 - np.clip(dp(x, y) - 18, 0, 9) * .12, 0, 1), "wild", rim=False, avoid=lots, clear=.05); P.lawn(lambda x, y: mine(x, y) * np.clip(.5 + (13 - dr(x, y)) * .16 + (noise(x, y, 4, 22) - .5) * 1.4, 0, 1), "wild", avoid=lots, clear=.05); P.save()
def _free(x, y, r):
    """no wall within r of a trunk"""
    return float(scatter.look(scatter.hard(), A([x]), A([y]))[0]) > r
def hero_store():
    P = scatter.Planting("FL_HERO_STORE", 22); r = P.r; M = plan.ROADS[plan.MAIN]["line"]; e = plan.edge(plan.MAIN); m = A(sorted(map(tuple, M))); at = lambda x, off: plan.at(plan.MAIN, plan.where(plan.MAIN, x, np.interp(x, *m.T))[0], off)[:2]
    x, y = at(106.6, e["kerb"] + .92); a, b = at(105.6, e["kerb"] + .92), at(107.6, e["kerb"] + .92); tn = math.atan2(b[1] - a[1], b[0] - a[0]); z = float(scatter.ground(A([x]), A([y]))[0]); c, q = math.cos(tn), math.sin(tn); at2 = lambda u, v: (x + u * c - v * q, y + u * q + v * c)
    P.fixed.append((x, y, .95)); import foot; G_ = foot.Ground(); gz = lambda a_, b_: float(np.nan_to_num(G_.at(A([a_]), A([b_]))[0], nan=z)[0])
    P.put("L_pit", x, y, rz=tn, z=z + .010); P.put("T_linden_hero", x, y, rz=2.1, z=z + .040)      # the slab below climbs 17 mm from one side to the other: the soil lies above its highest corner
    # inside the pit: what nobody weeds. outside: along the foot of the setts
    for k, u, v, s in (("tuft", -.40, .33, .55), ("tuft", -.31, .41, .42), ("tuft", .41, -.37, .6), ("tuft", .36, .40, .4), ("dandelion", -.38, -.30, .8), ("dandelion", .22, .38, .62), ("plantain", .40, .12, .62), ("plantain", -.12, -.42, .7), ("clover", .05, .33, .8), ("clover", -.28, .10, .7), ("G_mown_q", .30, -.20, 1.), ("G_mown_q", -.22, -.33, .9), ("moss", .47, .30, .6), ("moss", -.47, -.44, .5)): X = at2(u, v); P.put(k, *X, s=s, z=z + .042)
    for _ in range(26): t = r.uniform(-.62, .62); sd = int(r.integers(4)); u, v = [(t, .645), (t, -.645), (.645, t), (-.645, t)][sd]; X = at2(u, v); P.put(("tuft", "dandelion", "clover", "plantain", "tuft")[int(r.integers(5))], *X, s=r.uniform(.22, .42), z=gz(*X) - .003)
    for u, v in ((.1, -.1), (-.2, .2), (.34, .25), (1.4, .3), (-1.3, .5)): X = at2(u, v); P.put("L_few", *X, s=.55 if abs(u) < 1 else 1., z=z + .046 if abs(u) < 1 else gz(*X) + .003)
    # crowns above the roofs and at both ends of the street
    big = {"maple": 3, "oak": 2, "linden": 2, "hornb": 1.5, "birch": .7, "spruce": .5}
    for ar, sp in (([(62, -345), (178, -345), (178, -306), (62, -306)], 8.5), ([(205, -308), (330, -300), (330, -276), (205, -282)], 7.5), ([(215, -255), (290, -250), (290, -225), (215, -232)], 8), ([(-75, -330), (30, -330), (30, -302), (-75, -308)], 8), ([(-80, -286), (20, -276), (20, -250), (-80, -262)], 8)): P.scatter(big, ar, sp, clump=.35, grain=26, clear=2.6, tree=5., size=(.8, 1.12), sink=.05)
    P.save()
def hero_home():
    """the two street trees, the film's own trees behind the fences, and the tree masses that close the horizon around the first street"""
    P = scatter.Planting("FL_HERO_HOME", 41); r = P.r; F = json.load(open(scatter.ROOT + "/world/src/FLORA/film_trees.json")); size = {k: v["size"] for k, v in rd("assets/flora/out/lib.json", {}).items()}; log = []
    for f in ("FL_STREET", "FL_WORLD"):      # what stands there already
        try: log += [(x, y, 2.) for x, y in json.load(open(f"{scatter.OUT}/plant/{f}/trunks.json"))]
        except FileNotFoundError: pass
    log = [q for q in log if math.hypot(q[0] - 10, q[1] + 19) > 2]
    import shade
    def tree(n, x, y, s=1., rz=None, near=3., wall=1.2, film=False):
        if not film and -45 < x < 12 and 0 < y < 70 and shade.share(n, x, y, s).mean() > .004: return False      # the film's lawn keeps its sun
        if not _free(x, y, wall) or any(math.hypot(x - a, y - b) < near for a, b, _ in log): return False
        P.put(n, x, y, s=s, rz=rz); log.append((x, y, s)); return True
    P.put("T_maple_hero", -5.2, -14.2, s=.95, rz=2.2); P.put("T_oak_hero", 10.6, -14.7, s=.86, rz=.4); log += [(-5.2, -14.2, 1), (10.6, -14.7, 1)]
    KIND = dict(maple="maple_a maple_b", oak="oak_a oak_b", birch="birch_a", locust="locust_a", pear="hornb_a", plum="plum_a", spruce="spruce_a", young="young_a", snag="snag_a"); H = dict(maple=15.5, oak=13.6, birch=11.7, locust=12.9, pear=11.1, plum=6.1, spruce=15.3, young=9.1, snag=11.3); lost = []
    for k, L in F["trees"].items():
        k = k.split("_")[-1]
        if k not in KIND: continue
        for i, (x, y, sx, sz) in enumerate(L):
            if (abs(x + 5.2) < 2 and abs(y + 14.2) < 2) or (abs(x - 1) < 1 and abs(y + 33) < 1) or (abs(x - 9.8) < 2 and abs(y + 17) < 2) or abs(x) > 75 or abs(y) > 75: continue
            m = KIND[k].split(); m = "T_" + m[i % len(m)]; m = "T_spruce_film" if k == "spruce" and abs(x - 23.5) < 1 and abs(y + 16) < 1 and "T_spruce_film" in size else m; s = 13.35 / size[m][2] if m == "T_spruce_film" else H[k] * sz / size[m][2]      # its tip where the film (f1260) has it
            for dx, dy in ((0, 0), (1.5, 0), (-1.5, 0), (0, 1.5), (0, -1.5), (3, 0), (-3, 0), (0, 3), (0, -3), (3, 3), (-3, 3), (3, -3), (-3, -3), (5, 0), (-5, 0), (0, 5), (0, -5)):
                if tree(m, x + dx, y + dy, s, near=1.6, wall=.5 if m == "T_spruce_film" else .9 if k in ("plum", "young") else 1.4, film=True): break
            else: lost.append((k, x, y))
    print("film trees without a place", lost); n0 = len(P.T)
    P.put("T_plum_tall", -4.6, -31.6, s=1., rz=.8); log.append((-4.6, -31.6, 1.))      # STREET: red-leaved tree in front of the new Cape, its shade dapples the front wall
    for x, y, m, s in ((-8, -50, "T_oak_a", .95), (-1, -52, "T_maple_a", 1.12), (5, -49, "T_snag_a", 1.5), (9, -46.5, "T_linden_a", .98), (-14, -47, "T_oak_b", .92)): tree(m, x, y, s, near=2.)
    big = ["T_oak_a", "T_maple_a", "T_linden_a", "T_oak_b", "T_maple_b", "T_spruce_a", "T_birch_a", "T_linden_a"]; w = A([5, 5, 5, 4, 4, 2, 2, 4], float); w /= w.sum()
    def mass(x0, x1, y0, y1, step, lo=.85, hi=1.2):
        """a loose row two or three deep, tall and low mixed, never a wall"""
        x = x0
        while x < x1:
            for _ in range(5):
                if tree(big[int(r.choice(len(big), p=w))], x + r.uniform(-.4, .4) * step, r.uniform(y0, y1), r.uniform(lo, hi), near=step * .52, wall=2.): break
            x += step * r.uniform(.75, 1.3)
    mass(-75, 95, -58, -48, 8.5); mass(-75, 95, -74, -60, 9.); mass(-70, 90, 20, 29, 11., .8, 1.05); mass(-75, 95, 46, 56, 9.); mass(-75, 95, 68, 84, 10.)
    for x, y, m, s in ((37., -14., "T_linden_a", .92), (-29., -14.2, "T_oak_a", .8), (-45., -13.6, "T_birch_a", .9), (55., -14., "T_maple_b", .9), (75., -14., "T_oak_b", .85), (-61., -14., "T_maple_a", .85), (-14., -29.6, "T_birch_a", .82), (14.5, -30., "T_maple_a", .8), (-35., -30.2, "T_linden_a", .8), (34.5, -30., "T_oak_b", .8), (-56., -30., "T_oak_a", .85), (62., -31., "T_linden_a", .95), (78., -31., "T_maple_a", .95)):      # old trees in front gardens
        for dx, dy in ((0, 0), (1.2, 0), (-1.2, 0), (2.4, 0), (-2.4, 0), (0, .8), (3.6, 0), (-3.6, 0)):
            if tree(m, x + dx, y + dy, s, near=4.5, wall=1.1): break
    print("trees", len(P.T), "of them film", n0 - 2)
    # under the two trees: thinner life, moss on the roots, last year's leaves blown against hedge and kerb, twigs
    for (x, y), lf in (((-5.2, -14.2), "L_maple"), ((10.6, -14.7), "L_oak")):
        P.scatter({lf: 2, "L_few": 3, "L_twigs": 2}, scatter.disc(x, y, 5.2), 1.25, clump=.6, clear=.05, size=(.6, 1.)); P.scatter({"L_moss": 1}, scatter.disc(x, y, .95), .34, clump=.3, clear=.02, size=(.5, .9)); P.scatter({"tuft": 2, "plantain": 1, "dandelion": 1, "clover": 1}, scatter.disc(x, y, 1.15), .30, clump=.2, clear=.02, size=(.45, .8))
    [P.put(m, x, y, s=q, rz=math.radians(t), z=z) for m, x, y, z, t, q in rd("world/src/STREET/S5_plants.json", {}).get("plants", [])]      # STREET's garden of the house across the street
    P.save()
def joints():
    """weeds in joints. Where jointfit.py measured the paving they stand in the real joint, turned along it, flat things on the real slope of the slabs; the rest keeps the way of the road and goes through foot.py"""
    P = scatter.Planting("FL_JOINT", 15); W = rd("world/weeds.json", []); a = A([w[:4] for w in W], float); kerb = A([w[4] == "kerb" for w in W]); keep = np.ones(len(a), bool); F = np.full((len(a), 9), np.nan)
    for k, v in rd("assets/flora/out/jointfit.json", {}).items():
        k = int(k)
        if k < len(a): keep[k] = v is not None; F[k] = v if v and len(v) == 9 else np.nan
    a, kerb, F = a[keep], kerb[keep], F[keep]; az = np.zeros(len(a)); best = np.full(len(a), 1e9); M = np.isfinite(F[:, 0])
    for k, R in plan.ROADS.items():
        d, s = plan.dist(R["line"], a[:, 0], a[:, 1])[:2]; L = A(R["line"], float); cs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(L, axis=0).T))]); j = np.clip(np.searchsorted(cs, s) - 1, 0, len(L) - 2); h = np.arctan2(*(L[j + 1] - L[j]).T[::-1]); m = d < best; az[m] = h[m]; best[m] = d[m]
    r = P.r; q = P.names("joint"); one = [n for n in q if n[-1] in "bf"]; i = r.integers(0, len(q), len(a)); az = az + np.where(kerb | (r.random(len(a)) < .35), 0, math.pi / 2)
    rr = np.random.default_rng(77); o = rr.random(len(a)); mat, poa = ~kerb & (o < .17), (o > .90); i[mat | poa] = -1; turn = rr.random(len(a)) < .5; w1 = rr.integers(0, len(one), len(a)); short = M & (F[:, 4] < .6)      # flat mats of spurge on the slabs, meadow grass with seed heads. short = no straight 34 cm of joint: only one plant
    az[M] = np.radians(F[M, 3]) + turn[M] * math.pi; a[M, :2] = F[M, :2]; nn = np.stack([-F[:, 6], -F[:, 7], np.ones(len(a))], 1); nn[~M] = (0, 0, 1); nn /= np.linalg.norm(nn, axis=1)[:, None]; soil = M & (F[:, 8] < .5); mat &= ~soil
    zf = np.where(M, F[:, 2], a[:, 2]); zs = np.where(M, F[:, 5], a[:, 2]); m = (a[:, 3] > .8) & (r.random(len(a)) < .3); ex = {k: m & g for k, g in (("dandelion", r.random(len(a)) < .5), ("tuft", np.ones(len(a), bool)))}; ex["tuft"] &= ~ex["dandelion"]; wx = {k: rr.integers(0, len(P.names(k)), len(a)) for k in ex}; sx, tx = r.uniform(.45, .8, len(a)), r.uniform(0, 6.283, len(a)); wn = {k: rr.integers(0, len(P.names(k)), len(a)) for k in ("spurge", "poa")}; jt, sc = rr.normal(0, .25, len(a)), rr.random(len(a))
    for part in (~M, M):
        for g0, k, lo, hi, z in ((mat, "spurge", .65, 1.15, zs + np.where(M, .0015, -.002)), (poa, "poa", .6, 1.05, np.where(M, np.maximum(zf, zs - .015), zf - .002))):
            for j, n in enumerate(P.names(k)): g = part & g0 & (wn[k] == j); P.add(n, a[g, 0], a[g, 1], z[g], az[g] + jt[g], lo + (hi - lo) * sc[g], nn[g] if k == "spurge" else None)
        for j, n in enumerate(q): g = part & (i >= 0) & np.where(short, A([n == one[k] for k in w1]), i == j); P.add(n, a[g, 0], a[g, 1], np.where(M, zs - .003, a[:, 2] - .004)[g], az[g], .55 + .6 * a[g, 3], nn[g])
        for k, g0 in ex.items():
            for j, n in enumerate(P.names(k)): g = part & g0 & (wx[k] == j); P.add(n, a[g, 0], a[g, 1], np.where(M, np.maximum(zf, zs - .012), a[:, 2])[g], tx[g], sx[g])
        if part is not M and not part[M].any(): import foot; foot.stand(P, plan.z, (scatter.X0, scatter.X1, scatter.Y0, scatter.Y1), {k: v["size"] for k, v in rd("assets/flora/out/lib.json", {}).items()})
    print("joint weeds:", int(M.sum()), "measured,", int(short.sum()), "without a straight joint,", int((~M).sum()), "by the road"); P.save(stand=False)
def again(n, folder=None):
    """plantings.py again:FL_STREET[,FL_FRONT]   same plants, new ground and lawn rules"""
    P = scatter.Planting(n, 900).again(folder); boards(P) if n == "FL_STREET" and folder else None; P.save()
def retub():
    """plantings.py retub   only the tubs new (TOWN moved one, or tubs.py changed): everything else in the square stays"""
    P = scatter.Planting("FL_TOWN", 900).again(); tubs(P); P.save()
for k in do: [again(*n.split('=')) for n in k[6:].split(',')] if k.startswith('again:') else globals()[k]()
