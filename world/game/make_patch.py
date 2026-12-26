"""a map that is only a piece of the world, as a game of its own: walk, places, texts and edge -> world/game/MAPNAME.json (read by FByLoop::Load when that map is open).   python -P world/game/make_patch.py
walk = corners in film metres (x, y, z of the ground), every half metre one point is written. edge = line around the piece, counterclockwise, nobody crosses it; soft = metres before it where the way out gets slower.
Walk it with the robot: walk.sh ... -ByPath=map"""
import json, os, math
H = os.path.dirname(os.path.abspath(__file__))
G, F, S = -.19, -.27, -.25      # height of the garden, the street, the other side
HOME = dict(
    title="Backyard", about="The house, the garden and a piece of Linden Street", edgeline="Better turn round here, the house is the other way.", soft=2.5,
    walk=[(-1.3, -3.45, 0), (-.6, -3.6, 0), (.25, -3.4, 0), (.2, -1.6, 0), (0, -.6, 0), (0, 1.2, G), (-1.2, 4.2, G), (-4.8, 6.2, G), (-5.2, 12.6, G), (-1.5, 15.2, G), (1.4, 14.2, G), (1.2, 9.5, G), (.4, 5.5, G), (0, 2.6, G), (0, 1.2, G), (0, -.9, 0), (.3, -1.5, 0), (.2, -3.4, 0),
          (-.2, -5.2, 0), (-.1, -6.6, 0), (.2, -7.35, 0), (1.0, -7.35, 0), (1.2, -7.9, 0), (1.2, -10.3, F), (1.2, -16.4, F), (1.2, -17.6, F), (13.3, -17.65, F), (14.3, -19.2, F), (15.1, -23.25, F), (15.9, -28.6, F),
          (4, -28.5, S), (-1.1, -28.6, S), (-1.1, -33.4, S), (-.9, -34.8, S), (2.4, -34.6, S), (3.9, -32.8, S), (1.5, -30.4, S), (-1.1, -30.6, S), (-1.1, -28.6, S), (-9, -28.4, S), (-15.3, -28.6, F), (-16.1, -23.25, F), (-16.9, -19.2, F), (-15.5, -17.65, F),
          (.6, -17.6, F), (1.2, -16.4, F), (1.2, -12.5, F), (-3.5, -12.2, F), (-6.4, -10.6, F), (-6.4, -5, F), (-6.4, -1, G), (-6.4, 1.4, G), (-3.2, 3.2, G), (0, 2.6, G), (0, 1.2, G), (0, -.9, 0), (.2, -2.4, 0), (-.6, -3.6, 0)],
    places=[("Home, armchair", (-1.75, -3.45, 0), 82), ("Back yard", (0, 2.2, G), 95), ("Front of the house", (1.2, -16.2, F), 90), ("Linden Street", (-15, -17.65, F), 0), ("The house across the street", (-1.1, -27.6, F), -90)],
    edge=[(-19.5, -40.5), (19.5, -40.5), (19.5, 17.5), (-19.5, 17.5)],
    way=lambda x, y: "Living room" if -5.7 < y < 0 and abs(x) < 4.5 else "Hall" if -9.3 < y <= -5.7 and abs(x) < 5 else "Back yard" if y >= 0 else "The house across the street" if y < -29.8 else "Linden Street" if y < -16.6 else "Front of the house")
K, B, I = -5.2, -5.2, -5.16      # STORE: height of the pavement, the road, the floor of the grocer
def south(x, d=0.): return (x, round(-289.3 + .111 * (x - 118.2) + d, 2), K)      # middle of the pavement in front of the grocer (Main Street runs 6.3 degrees off the x axis)
def north(x, d=0.): return (x, round(-275.4 + .111 * (x - 118.2) + d, 2), K)      # middle of the pavement across the street, in front of the bank
W = json.load(open(H + "/../src/TOWN/shells.json", encoding="utf-8"))["grocer"]["matrix_uvw_to_film"]
def shop(u, v): return tuple(round(W[k][0] * u + W[k][1] * v + W[k][3], 3) for k in range(2)) + (I,)      # a point of the floor plan of the grocer (checks/SHOPS/plan.png: u to the left from the right hand wall seen from the door, v into the shop), metres
IN = [shop(7.24, v) for v in (-1.2, .3, 2.3, 4.6)] + [shop(7.12, 6.6), shop(7.3, 9.02), shop(5.3, 9.02), shop(5.28, 2.6), shop(5.7, 2.78), shop(7.0, 2.78), shop(7.55, 2.7), shop(7.45, 1.9), shop(7.24, .3), shop(7.24, -1.2)]      # the open door leaf reaches to v 2.35, the shelves begin at v 3.2: out between them at 2.78
STORE = dict(
    title="Backyard", about="The grocer and a piece of Main Street", edgeline="Better turn round here, the store is the other way.", soft=2.5,
    walk=[south(117.6, .9), south(117.6, -.4), south(121, -.4), south(124, 0), south(131, .3), south(132.5, .3), south(132.5, -.7), south(131, -.7), south(121, -.5), south(114, -.5), south(110, -.6), south(109.2, -.5), south(108.8, -.15), south(109.2, .2), south(110, .3), south(112, .2), south(116, -.1)] + IN + [south(118.4, 1.6), (119.2, -284.5, B), north(120.5, -.2), north(131, -.1), north(132.5, -.1), north(132.5, .8), north(131, .8), north(118.4, .5), north(115.8, .45), north(115, 0), north(115.8, -.45), north(118.4, -.3), north(120, -.6), (119.4, -284.5, B), south(117.6, 1.4)],
    places=[("In front of the store", south(117.6, .9), -90), ("Inside the store", shop(7.24, 1.9), -85), ("Main Street, by the bank", north(121), -100)],
    edge=[(98.0, -293.17), (103.7, -292.54), (103.95, -294.67), (109.2, -294.09), (111.2, -311.5), (130.4, -309.4), (128.3, -292.69), (141.6, -290.49), (141.6, -271.32), (116.5, -274.11), (116.1, -271.69), (98.0, -273.7)],      # line of TOWN (checks/TOWN/storeline.json): 2 m behind the closed fronts, wider round the grocer so that nothing slows you between the shelves
    way=lambda x, y: "Greengage" if 110 < x < 126.5 and y < -290.9 + .111 * (x - 118.2) else "Main Street")
# where the area goes on: the town lies at the east end of Linden Street, one comes to Main Street from its east end. Pushing against the edge there shows the line, E goes on. Not in a package without the other map
HOME["on"] = [dict(name="Walk on to Main Street", map="Test_HERO_STORE", at=[19.5, -23.2, F], r=9, to=list(south(136.5)), yaw=-174)]
STORE["on"] = [dict(name="Walk back to Linden Street", map="Test_HERO_HOME", at=[141.6, -280, K], r=11, to=[14.6, -17.65, F], yaw=180)]
WORLDS = [("The house", "Test_HERO_HOME"), ("The store", "Test_HERO_STORE")]      # the places of the game, in the order of the menu. One that is not in the package is not shown
def write(name, p):
    P, W = [], []
    for a, b in zip(p["walk"], p["walk"][1:]):
        n = max(1, round(math.dist(a[:2], b[:2]) / .5)); P += [[round(a[k] + (b[k] - a[k]) * i / n, 3) for k in range(3)] for i in range(n)]
    P.append(list(p["walk"][-1])); W = [p["way"](x, y) for x, y, _ in P]; L = sum(math.dist(a[:2], b[:2]) for a, b in zip(P, P[1:]))
    x, y = zip(*p["edge"]); assert sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p["edge"], p["edge"][1:] + p["edge"][:1])) > 0, "edge must run counterclockwise"
    json.dump(dict(worlds=[dict(name=n, map=m) for n, m in WORLDS], title=p["title"], about=p["about"], edgeline=p["edgeline"], soft=p["soft"], on=p.get("on", []), edge=p["edge"], loop=P, way=W, map=[min(x), min(y), max(x), max(y)], places=[dict(name=n, pos=list(q), yaw=w) for n, q, w in p["places"]]), open(os.path.join(H, name + ".json"), "w"), separators=(",", ":")); print(name, len(P), "points,", round(L), "m")
write("Test_HERO_HOME", HOME)
write("Test_HERO_STORE", STORE)
