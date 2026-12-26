"""STREET lot plan. Pure python + numpy. import lots; lots.L = {id: dict}; python lots.py writes lots.json + checks/STREET/lots.png
House frame: origin = middle of the front wall on the ground, +X right when you stand INSIDE looking out of the back, front looks along local -Y, depth goes to +Y. world = (x, y) + R(rz) local.
drive = (local x centre, width, how far it reaches past the front wall (m), surface); path = local x of the front door; walk = front door to pavement."""
import sys, os, math, json
sys.path.insert(0, r"C:/Backyard/world"); import plan, numpy as np
L = {}
def lot(id, x, y, rz, w, d, st, lotx, kind, wall, roof, trim, drive=None, path=0.0, fence="", back=16, **k): L[id] = dict(id=id, x=x, y=y, rz=rz, w=w, d=d, st=st, lot=lotx, kind=kind, wall=wall, roof=roof, trim=trim, drive=drive, path=path, fence=fence, back=back, **k)
HL = plan.ROADS["home_street"]["line"][1][1]; HB = plan.edge("home_street")["back"]; N, S = HL + HB, HL - HB        # inner pavement edges of the home street (-16.9, -29.6)
W_, CR, BL = (.80, .79, .75), (.72, .66, .52), (.09, .10, .11)      # trims: white, cream, near black
# ---- home street, north side (shady fronts). lot = extent left/right of the house axis in local x
lot("N1", -72.5, N + 7.3, 0, 11.0, 8.6, 2, (-11, 10), "saltbox", (.50, .47, .38), (.13, .12, .115), W_, (8.2, 3.0, 6, "asphalt"), 0, "picket")
lot("N2", -52.0, N + 6.4, 0, 13.2, 8.2, 1, (-10.5, 9.0), "ranch", (.36, .42, .38), (.17, .13, .10), CR, (-8.5, 3.0, .5, "concrete"), 1.2, "")
lot("N3", -34.4, N + 8.2, 0, 9.0, 9.4, 1.5, (-8.6, 9.0), "cape", (.60, .60, .57), (.085, .09, .10), W_, (6.9, 2.8, 8, "gravel"), 0, "picket")
lot("A", -17.6, -6.8, 1.2, 12.8, 8.8, 1, (-7.8, 9.3), "film_a", (.34, .33, .28), (.21, .195, .18), (.62, .61, .57), None, -1.0, "", 14, film=1)
lot("B", 19.6, 6.8, 88.3, 12.4, 10.0, 2, (-18, 10), "film_b", (.50, .52, .455), (.125, .10, .085), (.62, .61, .57), None, 0, "", 14, film=1)
lot("N5", 41.0, N + 7.1, 0, 10.6, 8.8, 2, (-11.5, 11.0), "colonial", (.16, .21, .26), (.10, .10, .105), W_, (8.0, 3.0, 7, "asphalt"), 0, "hedge")
lot("N6", 63.0, N + 8.7, 0, 9.2, 11.0, 1.5, (-11, 11), "bungalow", (.24, .27, .18), (.14, .10, .08), CR, (-7.6, 2.7, 9, "strips"), .9, "")
lot("N7", 85.5, N + 6.7, 0, 14.4, 8.0, 1, (-11.5, 11.5), "ranch_brick", (.42, .33, .27), (.16, .145, .135), W_, (9.1, 3.0, .5, "concrete"), -1.0, "")
lot("N8", 108.5, N + 8.0, 0, 9.6, 8.6, 2, (-11.5, 11), "garrison", (.31, .10, .075), (.12, .115, .11), CR, (7.6, 3.0, 9, "asphalt"), 0, "board")
lot("N9", 131.0, N + 6.5, 0, 10.0, 9.0, 1.5, (-11.5, 11), "cape", (.66, .58, .36), (.12, .12, .125), W_, (-8.0, 2.8, 8, "asphalt"), 0, "picket")
lot("N10", 153.5, N + 8.4, 0, 12.4, 9.0, 2, (-11.5, 11), "split", (.45, .43, .37), (.19, .165, .14), W_, (4.0, 5.2, 0, "concrete"), -1.6, "")
lot("N11", 176.0, N + 7.0, 0, 9.0, 11.4, 1.5, (-11.5, 12), "bungalow", (.52, .40, .24), (.10, .095, .09), (.35, .17, .09), (8.0, 2.8, 9, "gravel"), -.8, "")
lot("N12", 200.0, N + 8.0, 0, 11.4, 8.8, 2, (-12, 11.5), "colonial", (.63, .62, .58), (.115, .12, .13), W_, (8.6, 3.2, 8, "asphalt"), 0, "hedge")
lot("N13", 249.0, -9.5, -34, 12.6, 8.4, 2, (-15, 17), "farm", (.72, .71, .67), (.24, .25, .26), W_, (11.0, 3.0, 14, "gravel"), 0, "rail", 26)
# ---- home street, south side (sunny fronts)
lot("S1", -90.0, S - 1.1, 180, 11.0, 12.5, 2, (-8, 7.6), "store", (.46, .22, .15), (.10, .10, .10), CR, None, 0, "", 20)
lot("S2", -67.0, S - 6.0, 180, 9.4, 9.4, 2, (-11.5, 12), "foursquare", (.40, .43, .40), (.15, .13, .12), W_, (7.4, 2.8, 9, "asphalt"), -1.2, "")
lot("S3", -45.5, S - 7.0, 180, 13.0, 8.2, 1, (-10, 9.5), "ranch", (.62, .56, .42), (.12, .11, .10), W_, (8.4, 3.0, .5, "concrete"), -1.2, "picket")
lot("S4", -24.5, S - 5.6, 180, 10.4, 8.8, 2, (-11.5, 11), "garrison", (.28, .33, .37), (.17, .155, .15), W_, (-7.9, 3.0, 8, "asphalt"), 0, "")
lot("S5", -1.0, S - 6.4, 180, 9.8, 11.2, 1.5, (-12, 12), "bungalow", (.70, .62, .42), (.13, .10, .085), W_, (8.0, 2.8, 10, "strips"), 1.0, "picket")
IV = dict(curc=(.78, .74, .63)); CU = dict(IV, cur="curtain", curp=.31)            # S6 stands 7 m from the walk: ivory curtains instead of nine black holes
lot("S6", 22.5, S - 5.4, 180, 10.8, 8.8, 2, (-11, 11.5), "colonial", (.86, .835, .81), (.11, .11, .115), W_, (-8.2, 3.0, 7, "asphalt"), 0, "hedge", brick=1, curs=[CU, CU, dict(cur="sheer"), dict(cur="shade"), CU, dict(IV, cur="closed"), CU, dict(cur="shade"), dict(cur="shade")])
lot("S7", 50.0, S - 11.5, 180, 26, 20, 0, (-13.5, 14), "playground", (0, 0, 0), (0, 0, 0), W_, None, 6, "rail", 12)
lot("S8", 76.0, S - 6.4, 180, 9.2, 9.6, 1.5, (-11, 11.5), "cape", (.34, .44, .50), (.15, .145, .14), W_, (7.6, 2.8, 8, "asphalt"), 0, "picket")
lot("S9", 98.8, S - 5.7, 180, 13.6, 8.4, 1, (-11.5, 11.5), "ranch_brick", (.50, .27, .19), (.19, .15, .12), CR, (-8.7, 3.0, .5, "concrete"), 1.4, "")
lot("S10", 122.0, S - 7.4, 180, 9.6, 9.6, 2, (-11.5, 11.5), "foursquare", (.58, .56, .50), (.12, .115, .115), W_, (7.8, 3.0, 8, "gravel"), 1.2, "", reno=1)
lot("S11", 146.0, S - 6.0, 180, 10.2, 8.8, 2, (-12, 12), "dutch", (.67, .66, .61), (.10, .115, .11), W_, (-7.9, 3.0, 9, "asphalt"), 0, "")
lot("S12", 170.0, S - 6.6, 180, 12.6, 9.0, 2, (-12, 11.5), "split", (.33, .30, .24), (.13, .10, .08), CR, (-4.1, 5.2, 0, "concrete"), 1.7, "board")
lot("S13", 194.0, S - 5.6, 180, 9.0, 10.8, 1.5, (-12, 11.5), "bungalow", (.21, .12, .10), (.12, .12, .115), CR, (7.6, 2.8, 9, "gravel"), .8, "")
lot("S14", 236.5, -41.6, 135, 9.6, 16.5, 1, (-14, 24), "hall", (.76, .75, .71), (.12, .125, .13), W_, (14.0, 12, 10, "gravel"), 0, "", 6)
# ---- Mill Road, all on the east side (west is WORLD's open field with the view of the town roofs). y on the centre line, distance house to pavement
def M(id, y, sb, *a, **k):
    P = np.array([plan.at("mill_road", q) for q in np.arange(0, plan.length(plan.ROADS["mill_road"]["line"]), .1)]); i = int(np.abs(P[:, 1] - y).argmin()); x0, y0, h = P[i]; x, yy, _ = plan.at("mill_road", i * .1, plan.edge("mill_road")["back"] + sb); lot(id, round(x, 2), round(yy, 2), round(math.degrees(h), 1) , *a, road="mill", **k)
M("E1", -57, 7.0, 10.6, 9.2, 2, (-10, 11), "dutch", (.36, .39, .33), (.14, .12, .105), W_, (7.7, 2.8, 8, "gravel"), 0, "rail")
M("E2", -78, 6.2, 9.8, 10.0, 2, (-10, 10.4), "foursquare", (.68, .63, .50), (.12, .115, .11), W_, (-7.6, 2.6, 10, "strips"), 0, "hedge")
M("E3", -99, 6.0, 8.6, 11.0, 2, (-10.5, 10.3), "folk", (.74, .73, .69), (.16, .15, .15), W_, (6.9, 2.6, 9, "gravel"), 1.2, "picket")
M("E4", -120, 5.6, 10.6, 11.0, 2.5, (-10.5, 10.5), "queen", (.27, .33, .25), (.13, .10, .09), CR, (8.2, 2.7, 10, "gravel"), -1.4, "iron")
M("E5", -141, 4.8, 11.6, 9.4, 2.5, (-10.5, 10.5), "federal", (.50, .22, .155), (.09, .092, .10), W_, (8.5, 2.7, 9, "gravel"), 0, "picket")
M("E6", -162, 4.0, 10.4, 11.0, 2.5, (-10.5, 10.5), "italianate", (.66, .55, .38), (.10, .10, .10), (.30, .15, .09), (-7.6, 2.6, 10, "cobble"), 1.6, "iron")
M("E7", -182, 3.4, 13.4, 10.0, 2, (-9.8, 9.7), "duplex", (.44, .47, .50), (.13, .125, .12), W_, None, 0, "")
M("E8", -201, 2.6, 13.0, 10.4, 3, (-9.2, 9.4), "mansard", (.47, .24, .17), (.11, .12, .135), CR, None, 0, "iron")
# ---- side street, east side
lot("K1", -78.2, 13.5, -90, 10.0, 8.8, 1.5, (-10, 8.5), "cape", (.56, .50, .44), (.16, .12, .10), W_, (7.2, 2.8, 7, "asphalt"), 0, "")
lot("K2", -77.6, 36.0, -90, 9.6, 9.4, 2, (-10, 11), "garrison", (.60, .60, .55), (.14, .14, .14), W_, (-7.6, 3.0, 8, "gravel"), 0, "board")
# ---- rear street, south side: their garden sides look at the film garden. film position and shape, front door on local +Y
for id, x, y, rz, w, d, st, wall, roof in (("C1", -20.0, 36.0, 7, 9.2, 11.2, 2, (.48, .43, .35), (.085, .085, .092)), ("C2", 3.4, 36.2, -3, 11.6, 7.8, 2, (.40, .375, .315), (.165, .155, .15)), ("C3", 19.2, 37.4, 4.5, 15.2, 9.0, 1, (.40, .26, .19), (.17, .115, .08)), ("C0", -37.5, 37.0, 3, 11.8, 8.4, 2, (.36, .28, .19), (.12, .13, .12)), ("C4", 36.0, 38.5, -3, 12.4, 8.4, 2, (.42, .36, .22), (.13, .09, .075)), ("C5", 53.0, 36.5, 0, 12.0, 8.4, 1, (.44, .43, .38), (.10, .10, .105))):
    lot(id, x, y, rz, w, d, st, (-w / 2 - 3, w / 2 + 3), "film_" + id.lower(), wall, roof, (.62, .61, .57), None, 0, "", 14, film=1)
for i, (x, y, w, d, st, kind, wall, roof) in enumerate(((-67, 59.5, 10.0, 8.8, 2, "garrison", (.36, .30, .22), (.13, .12, .11)), (-48.5, 61.0, 12.6, 8.2, 1, "ranch", (.50, .53, .50), (.15, .13, .12)), (-29, 62.2, 11.0, 8.6, 2, "colonial", (.17, .22, .27), (.10, .10, .105)), (-10.5, 64.5, 9.6, 9.2, 1.5, "cape", (.55, .54, .51), (.16, .11, .08)), (7.5, 61.7, 10.8, 8.6, 2, "garrison", (.42, .36, .22), (.12, .13, .12)), (26, 64.0, 10.4, 8.6, 2, "saltbox", (.27, .12, .09), (.19, .18, .17)), (45, 62.6, 13, 8.2, 1, "ranch", (.44, .43, .38), (.13, .09, .075)))):
    lot(f"D{i}", x, y, (i * 37 % 7) - 3, w, d, st, (-9.2, 9.2), kind, wall, roof, W_, ((-1) ** i * (w / 2 + 2.2), 2.8, 6, "asphalt" if i % 2 else "gravel"), 0, "", 14, road="rear")
# ---- west stub of the home street, on CREEK's ground (asked). seen from the junction
lot("X1", -117.0, N + 7.5, 0, 11.0, 8.8, 2, (-10, 10), "garrison", (.47, .46, .42), (.12, .12, .12), W_, (7.8, 3.0, 8, "gravel"), 0, "")
lot("X2", -143.0, N + 6.6, 2, 12.6, 8.2, 1, (-11, 10), "ranch", (.30, .20, .14), (.14, .12, .10), CR, (8.2, 3.0, .5, "gravel"), -1, "")
lot("X3", -119.0, S - 6.2, 180, 9.8, 9.2, 1.5, (-10, 11), "cape", (.62, .61, .56), (.11, .115, .12), W_, (7.4, 2.8, 7, "asphalt"), 0, "rail")
def R(l): a = math.radians(l["rz"]); return math.cos(a), math.sin(a)
def world(l, x, y): c, s = R(l); return l["x"] + c * np.asarray(x) - s * np.asarray(y), l["y"] + s * np.asarray(x) + c * np.asarray(y)
def local(l, X, Y): c, s = R(l); dx, dy = np.asarray(X) - l["x"], np.asarray(Y) - l["y"]; return c * dx + s * dy, -s * dx + c * dy
def road(l): return {"mill": "mill_road", "rear": "rear_street"}.get(l.get("road"), "side_street" if l["id"][0] == "K" else "mill_road" if l["id"] in ("N13", "S14") else "home_street")
def edge(l, x, k="back"):
    """local y (negative) where the pavement's inner edge (or k = verge_end, kerb) crosses the line local x = const"""
    W = plan.edge(road(l))[k]; y = np.arange(0, -45, -.05); X, Y = world(l, np.full_like(y, x), y); d = plan.dist(plan.ROADS[road(l)]["line"], X, Y)[0]; i = np.where(d < W)[0]; return float(y[i[0]]) if len(i) else -8.0
def rect(l):                                                    # house footprint in local coordinates
    w, d = l["w"] / 2, l["d"]; return (-w, w, -d / 2, d / 2) if l.get("film") else (-w, w, 0, d)
def drives():
    out = []
    for l in L.values():
        if not l["drive"]: continue
        x, w, r, sf = l["drive"]; e = edge(l, x); X, Y = world(l, x, e); out.append(dict(id=l["id"], at=[round(float(X), 2), round(float(Y), 2)], width=w, rz=l["rz"], reach=round(r - e, 2), surface=sf, poly=[[round(float(v), 2) for v in world(l, a, b)] for a, b in ((x - w / 2, e), (x + w / 2, e), (x + w / 2, r), (x - w / 2, r))]))
    B_ = L["B"]; out.append(dict(id="B", at=[27.4, N], width=3.0, rz=0, reach=22, surface="asphalt", poly=[[25.9, N], [28.9, N], [28.9, 5.0], [25.9, 5.0]])); return out
def kerbs():
    """for WORLD: where the drives meet the kerb"""
    out = []
    for l in L.values():
        if l["drive"]: X, Y = world(l, l["drive"][0], edge(l, l["drive"][0], "kerb")); f = (math.sin(math.radians(l["rz"])), -math.cos(math.radians(l["rz"]))); out.append(dict(road=road(l), side=("W" if f[0] > 0 else "E") if abs(f[0]) > abs(f[1]) else ("S" if f[1] > 0 else "N"), x=round(float(X), 2), y=round(float(Y), 2), w=l["drive"][1], id=l["id"]))
    out.append(dict(road="home_street", side="N", x=27.4, y=round(HL + plan.edge("home_street")["kerb"], 2), w=3.0, id="B")); return out
def footprints():
    out = []
    for l in L.values():
        if l["kind"] == "playground": continue
        a, b, c, d = rect(l); out.append(dict(id=l["id"], poly=[[round(float(v), 2) for v in world(l, x, y)] for x, y in ((a, c), (b, c), (b, d), (a, d))]))
    return out
GATE = dict(E3=-2.03, K2=1.54, N8=1.54)                          # fenced lots whose steps are not in the middle: the path goes straight through the gate (the gate follows the steps)
def paths():
    out = []
    for l in L.values():
        if l.get("film") or l["kind"] in ("store", "playground"): continue
        p = GATE.get(l["id"], l["path"]); e = edge(l, p); out.append(dict(id=l["id"], width=1.25, line=[[round(float(v), 2) for v in world(l, p, y)] for y in (0, e)]))
    out.append(dict(id="A", width=1.2, line=[[-18.6, -10.0], [-18.6, N]])); out.append(dict(id="B", width=1.2, line=[[19.0, .6], [19.0, N]])); return out
if __name__ == "__main__":
    J = dict(note="STREET lot plan, film metres. drives start at the pavement's inner edge, WORLD makes the crossing (dropped kerb). keep = no grass/trees there", houses=[{k: l[k] for k in ("id", "x", "y", "rz", "w", "d", "st", "kind", "fence")} for l in L.values()], drives=drives(), paths=paths(), footprints=footprints()); json.dump(J, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "lots.json"), "w"), indent=0); json.dump(kerbs(), open(r"C:/Backyard/world/drives.json", "w"), indent=0)
    from PIL import Image, ImageDraw
    k = 3.2; q = lambda p: ((p[0] + 210) * k, (105 - p[1]) * k); im = Image.new("RGB", (int(550 * k), int(420 * k)), (120, 140, 95)); D = ImageDraw.Draw(im)
    for r in plan.ROADS.values():
        W = r["w"] / 2 + r["verge"] + r["walk"]; [D.line([q(a), q(b)], fill=(200, 196, 188), width=int(2 * W * k)) for a, b in zip(r["line"], r["line"][1:])]
    for r in plan.ROADS.values(): [D.line([q(a), q(b)], fill=(95, 95, 98), width=int(r["w"] * k)) for a, b in zip(r["line"], r["line"][1:])]
    for d in J["drives"]: D.polygon([q(p) for p in d["poly"]], fill=(150, 150, 150))
    for d in J["paths"]: D.line([q(p) for p in d["line"]], fill=(225, 215, 195), width=4)
    for l, f in zip([l for l in L.values() if l["kind"] != "playground"], J["footprints"]): D.polygon([q(p) for p in f["poly"]], fill=tuple(int(255 * v ** .45) for v in l["wall"]), outline="black"); D.text(q((l["x"], l["y"])), l["id"] + " " + l["kind"], fill="black")
    for l in L.values(): a, b = l["lot"]; e = edge(l, 0); D.line([q(world(l, *p)) for p in ((a, e), (a, l["d"] + l["back"] - (l["d"] / 2 if l.get("film") else 0)), (b, l["d"] + l["back"] - (l["d"] / 2 if l.get("film") else 0)), (b, e))], fill=(60, 90, 40), width=1)
    D.rectangle([*q((-8.2, 17.1)), *q((8.2, -9.4))], outline="white", width=3); D.line([q(p) for p in plan.LOOP], fill=(230, 40, 40), width=2)
    im.save(r"C:/Backyard/checks/STREET/lots.png"); print(len(L), "lots", len(J["drives"]), "drives")
