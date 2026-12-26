"""TOWN block plan. Pure python + numpy, import it from anywhere:  sys.path.insert(0, r"C:/Backyard/world/src/TOWN"); import block
Every building has its own frame, seen from the street in front of it: u = to the right, v = into the building, w = up from its ground floor.
  B["cafe"].world(u, v, w) -> film x, y, z        B["cafe"].fz = ground floor height       block.LIST = all buildings
python block.py writes shells.json (for SHOPS), signs.json (for SHOPS), footprints.json (for WORLD, FLORA, STREET) and block.png"""
import os, sys, math, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(os.path.dirname(H))); import plan
R = plan.ROADS["main_street"]; W = R["w"] / 2 + R["walk"]; LN = sorted(R["line"])
def cy(x): return float(np.interp(x, [a for a, b in LN], [b for a, b in LN]))
def tang(x, d=3.): a = np.array([x - d, cy(x - d)]); b = np.array([x + d, cy(x + d)]); t = (b - a) / np.linalg.norm(b - a); return t
def edge(x, side, off=W):
    """point on the building line at street position x (x is the x of the building line itself)"""
    s = 1 if side == "N" else -1; k = x
    for _ in range(4): t = tang(k); n = np.array([-t[1], t[0]]) * s; k += x - (k + n[0] * off)
    return np.array([k, cy(k)]) + n * off
class Bld:
    def __init__(s, id, x0, x1, side, depth, floors, **k):
        s.id, s.side, s.D, s.floors, s.k = id, side, depth, floors, k; s.x0, s.x1 = x0, x1; sb = k.get("setback", 0.)
        if side in "NS":
            a, b = edge(x0, side, W + sb), edge(x1, side, W + sb)
            if side == "S": a, b = b, a
            s.p0 = a; s.eu = (b - a) / np.linalg.norm(b - a); s.W = float(np.linalg.norm(b - a))
        else: s.p0 = np.array(k["p0"], float); g = math.radians(k["ang"]); s.eu = np.array([math.cos(g), math.sin(g)]); s.W = x1 - x0       # free standing: x0..x1 = its width, p0 = front left corner, ang = direction of u
        s.ev = np.array([-s.eu[1], s.eu[0]]); dx = k.get("door"); s.du = float(np.dot(edge(dx, side, W + sb) - s.p0, s.eu)) if dx else k.get("du", s.W / 2)
        s.gz = lambda u, v=-.15: plan.z(*(s.p0 + s.eu * u + s.ev * v)); s.fz = k["fz"] if "fz" in k else round(s.gz(s.du) + k.get("step", .03), 3)
        s.top = sum(floors)
    def xy(s, u, v): return s.p0 + s.eu * u + s.ev * v
    def world(s, u, v, w=0.): p = s.xy(u, v); return [round(float(p[0]), 4), round(float(p[1]), 4), round(float(s.fz + w), 4)]
    @property
    def rot(s): return math.atan2(s.eu[1], s.eu[0])
    def poly(s, v0=0., v1=None, m=0.): v1 = s.D if v1 is None else v1; return [s.world(u, v)[:2] for u, v in ((-m, v0), (s.W + m, v0), (s.W + m, v1), (-m, v1))]
# floors = storey heights bottom to top (floor to floor). front = kind of shopfront, see facade.py. trade = what is in the window. brick = material. par = parapet above the last ceiling
N, S = "N", "S"; L = []; A = lambda *a, **k: L.append(Bld(*a, **k))
# --- north side, from the square westwards
A("bank", 104.4, 116.2, N, 20, (5.2, 4.2), style="bank", brick="stone", corner="R", trade="bank", name="Harrow Valley Savings", no="141", yr=1915)
A("bookshop", 95.4, 104.4, N, 17, (4.35, 3.6), style="ital", brick="red", front="center", door=100, trade="SHOP", name="", no="137", yr=1898, paint="green", shop=dict(H=3.75))
A("toys", 84.6, 95.4, N, 18, (4.3, 3.5, 3.3), style="roman", brick="brown", front="center", trade="toys", name="Pinwheel Toys", no="133", yr=1909, paint="oxblood", up="R", fire="alleyL")
A("florist", 71.6, 80.4, N, 15, (4.1, 3.4), style="ital", brick="painted_cream", front="left", trade="florist", name="Dell & Daughter Florists", no="127", yr=1893, paint="sage", awn="stripe_green")
A("radio", 61.8, 71.6, N, 16, (4.0,), style="deco", brick="tile_green", front="modern", trade="radio", name="Bramble Radio & TV Repair", no="123", yr=1936, paint="alu")
A("tailor", 51.0, 61.8, N, 18, (4.3, 3.5, 3.4), style="corbel", brick="orange", front="double", trade="tailor", name="Ostrow & Sons Tailors", no="119", yr=1902, paint="black", up="C")
A("barber", 42.6, 51.0, N, 14, (4.0, 3.3), style="wood", brick="clap_blue", front="center", trade="barber", name="Corner Chair Barbers", no="115", yr=1888, paint="white")
A("laundry", 27.4, 37.6, N, 15, (4.1,), style="modern", brick="buff", front="modern", trade="laundry", name="Suds & Duds Coin Laundry", no="107", yr=1957, paint="alu")
# --- north side, from the square eastwards
A("hotel", 174.4, 185.6, N, 19, (4.6, 3.6, 3.5), style="hotel", brick="red", front="hotel", corner="L", trade="hotel", name="Linden House", no="155", yr=1911, paint="cream", par=1.2)
A("shoes", 185.6, 191.2, N, 14, (4.1, 3.4), style="corbel", brick="buff", front="left", trade="shoes", name="Quick Heel Shoe Repair", no="157", yr=1904, paint="navy")
A("cafe", 191.2, 200.8, N, 16, (4.3, 3.6), style="ital", brick="orange", front="center", door=196, trade="SHOP", name="", no="161", yr=1896, paint="teal", shop=dict(H=3.7), awn="plain_rust")
A("antiques", 200.8, 211.4, N, 18, (4.2, 3.5), style="roman", brick="brown", front="double", trade="antiques", name="Attic & Cellar Antiques", no="165", yr=1907, paint="black", up="C")
A("music", 214.0, 224.6, N, 18, (4.3, 3.5, 3.4), style="ital", brick="red2", front="center", trade="music", name="Halfstep Music", no="171", yr=1901, paint="oxblood", up="L", fire="front")
A("bakery", 224.6, 233.2, N, 15, (4.1, 3.3), style="corbel", brick="painted_white", front="right", trade="bakery", name="Morning Loaf Bakery", no="175", yr=1899, paint="mustard", awn="stripe_red")
A("drygoods", 233.2, 244.4, N, 17, (4.2, 3.5), style="roman", brick="buff2", front="center", trade="clothes", name="Fenn's Dry Goods", no="179", yr=1912, paint="green", up="R")
A("paper", 244.4, 253.8, N, 16, (4.1, 3.4), style="corbel", brick="brown", front="left", trade="newspaper", name="The Valley Clarion", no="183", yr=1905, paint="navy")
A("pharmacy", 275.6, 288.8, N, 18, (4.4, 3.6, 3.5), style="hotel", brick="red2", front="cornerR", corner="R", trade="pharmacy", name="Millroad Pharmacy", no="201", yr=1908, paint="green", step=.05)
# --- south side, from the east end westwards
A("feed", 281.6, 293.4, S, 18, (4.4, 3.5), style="corbel", brick="red2", front="double", corner="L", trade="bikes", name="Two Wheels Cycles", no="202", yr=1900, paint="navy", up="C")
A("vacant", 272.4, 281.6, S, 15, (4.1,), style="deco", brick="tile_cream", front="center", trade="vacant", name="", no="198", yr=1931, paint="cream")
A("fabric", 261.4, 272.4, S, 17, (4.2, 3.5), style="ital", brick="painted_grey", front="center", trade="fabric", name="Thimble & Thread", no="194", yr=1894, paint="teal")
A("tavern", 252.6, 261.4, S, 16, (4.1, 3.4), style="roman", brick="brown", front="tavern", trade="tavern", name="The Copper Kettle", no="190", yr=1906, paint="oxblood")
A("lodge", 238.6, 249.2, S, 18, (4.4, 3.6, 3.7), style="ital", brick="orange", front="double", trade="travel", name="Farther Travel", no="184", yr=1891, paint="black", up="C", fire="alleyR")
A("records", 229.2, 238.6, S, 15, (4.1, 3.3), style="corbel", brick="red", front="right", trade="records", name="Side B Records", no="180", yr=1903, paint="mustard")
A("dentist", 219.6, 229.2, S, 14, (3.9,), style="modern", brick="buff", front="modern", trade="optician", name="Clearwater Opticians", no="176", yr=1954, paint="alu")
A("cinema", 203.4, 219.6, S, 24, (5.0, 6.0), style="cinema", brick="buff2", front="cinema", trade="cinema", name="ORIEL", no="170", yr=1928, paint="cream")
A("flowers2", 193.6, 203.4, S, 16, (4.2, 3.5), style="ital", brick="red2", front="center", trade="kitchen", name="Pots & Pans", no="164", yr=1897, paint="sage", awn="plain_green")
A("hardware", 169.4, 183.2, S, 20, (4.4, 3.6), style="roman", brick="red", front="wide", door=176, trade="SHOP", name="", no="156", yr=1904, paint="green", shop=dict(H=3.8))
A("insurance", 183.2, 193.6, S, 17, (4.3, 3.5, 3.4), style="corbel", brick="buff", front="left", trade="insurance", name="Prudence & Lake Insurance", no="160", yr=1910, paint="navy", up="R")
A("music2", 158.6, 169.4, S, 18, (4.4, 3.6, 3.5), style="ital", brick="brown", front="center", trade="furniture", name="Hearth & Hall Furniture", no="150", yr=1895, paint="oxblood")
A("camera", 149.2, 158.6, S, 15, (4.1, 3.4), style="roman", brick="orange", front="right", trade="camera", name="Lumen Camera Shop", no="146", yr=1908, paint="black", awn="plain_navy")
A("lawyer", 138.6, 149.2, S, 17, (4.3, 3.5, 3.4), style="roman", brick="red2", front="double", trade="sweets", name="Marrow's Sweets", no="142", yr=1899, paint="cream", up="C", fire="front")
A("dime", 125.2, 138.6, S, 20, (4.3, 3.6), style="deco2", brick="buff2", front="wide", trade="dime", name="Penny & Dime", no="136", yr=1929, paint="crimson")
A("grocer", 112.2, 125.2, S, 18, (4.2, 3.5), style="corbel", brick="orange", front="wide", door=118, trade="SHOP", name="", no="130", yr=1901, paint="green", shop=dict(H=3.65), awn="stripe_green", ghost="R")
A("workwear", 76.6, 87.8, S, 18, (4.3, 3.5, 3.4), style="ital", brick="red", front="center", trade="workwear", name="Tarrant Work Clothes", no="116", yr=1890, paint="navy", ghost="L", up="R")
A("printer", 66.8, 76.6, S, 16, (4.1, 3.4), style="corbel", brick="buff", front="left", trade="printer", name="Inkwell Printers", no="112", yr=1906, paint="black")
A("firehouse", 53.8, 66.8, S, 20, (4.9, 3.7), style="fire", brick="red2", front="fire", trade="fire", name="Engine Company No. 1", no="108", yr=1913, paint="crimson")
A("garage", 41.6, 53.8, S, 18, (4.6,), style="garage", brick="painted_white", front="garage", trade="garage", name="Westend Motor Repair", no="104", yr=1924, paint="green")
# --- round the square (their own frames) and the free standing ones
sq = plan.SQUARE; mid = (sq["x"][0] + sq["x"][1]) / 2; g0 = math.degrees(math.atan2(*(tang(mid)[::-1])))
A("townhall", 0, 23, "T", 14, (5.0, 4.6), p0=(mid - 11.5, -229.5), ang=0, step=1.35, style="townhall", brick="red", trade="townhall", name="Town Hall", no="1", yr=1897, du=11.5)
A("library", 0, 15, "W", 11, (5.0,), p0=(123.0, -250.0), ang=90, step=.9, style="library", brick="buff", trade="library", name="Free Library", no="3", yr=1912, du=7.5)
A("post", 0, 15, "E", 11, (4.8,), p0=(167.4, -228.6), ang=-90, step=.45, style="post", brick="red", trade="post", name="Post Office", no="2", yr=1934, du=7.5)
LIST = L; B = {b.id: b for b in L}
STATION = dict(x=(-9, 35), side="S"); CHAPEL = dict(x=(297, 325), side="S"); HOUSE2 = dict(x=(255.5, 274), side="N"); CARPARK = dict(x=(88.2, 103.6), side="S"); ALLEYS = dict(north=(80.4, 84.6, "N"), south=(249.2, 252.6, "S"), slip=(211.4, 214.0, "N"))
SHOPS4 = ["cafe", "bookshop", "hardware", "grocer"]; T_SIDE, T_BACK = .30, .30
# ---------- shopfront geometry of the enterable four, in (u, v). glass line from left to right. Everybody else uses the same function
def front_plan(b):
    """returns the plan line of a shopfront: list of pieces (kind, u0, v0, u1, v1) from left to right. kind: pier, glass, side (closed return), door, flat (door to the flats above), post"""
    f, W_, d = b.k.get("front"), b.W, b.du; up = b.k.get("up"); p = .45; q = []; g = .12; xa, xb = (1.75 if up == "L" else p), (W_ - 1.75 if up == "R" else W_ - p)
    if not b.k.get("door"): d = (xa + xb) / 2
    if f in ("center", "wide", "cornerR", "tavern", "hotel"):
        rd = dict(tavern=.6, hotel=.7).get(f, 1.25); half = .92 if f == "hotel" else .52; sp = dict(wide=.95, tavern=.3, hotel=.25).get(f, .75); L0, R0 = d - half - sp, d + half + sp
        q = [("glass", xa, g, L0, g), ("glass" if f != "hotel" else "side", L0, g, d - half, g + rd), ("door", d - half, g + rd, d + half, g + rd), ("glass" if f != "hotel" else "side", d + half, g + rd, R0, g), ("glass", R0, g, xb, g)]
    elif f in ("left", "right", "modern"):
        rd = .65 if f == "modern" else 1.05; sp = .15 if f == "modern" else .55; q = [("side", xa, g, xa + .02, g + rd), ("door", xa + .02, g + rd, xa + 1.06, g + rd), ("glass", xa + 1.06, g + rd, xa + 1.06 + sp, g), ("glass", xa + 1.06 + sp, g, xb, g)]
        if f != "left": q = [(k, xa + xb - u1, v1, xa + xb - u0, v0) for k, u0, v0, u1, v1 in q[::-1]]
    elif f == "double":
        rd = 1.15; c = (xa + xb) / 2; q = [("glass", xa, g, c - 1.85, g), ("glass", c - 1.85, g, c - 1.26, g + rd), ("door", c - 1.26, g + rd, c - .22, g + rd), ("post", c - .22, g + rd, c + .22, g + rd), ("flat", c + .22, g + rd, c + 1.26, g + rd), ("glass", c + 1.26, g + rd, c + 1.85, g), ("glass", c + 1.85, g, xb, g)]
    return ([("pier", 0, 0, xa, 0)] + q + [("pier", xb, 0, W_, 0)]) if q else []
def shell(b):
    H_ = b.k["shop"]["H"]; w0, w1 = T_SIDE, b.W - T_SIDE; ln = [dict(kind=k, a=[round(u0, 3), round(v0, 3)], b=[round(u1, 3), round(v1, 3)]) for k, u0, v0, u1, v1 in front_plan(b)]; m = np.eye(4); m[:2, 0] = b.eu; m[:2, 1] = b.ev; m[:3, 3] = b.world(0, 0, 0)
    return dict(id=b.id, matrix_uvw_to_film=np.round(m, 6).tolist(), rot_z_deg=round(math.degrees(b.rot), 4), floor_z=b.fz, pavement_z_at_door=round(b.gz(b.du), 3), width=round(b.W, 3), depth=b.D, storey_height=b.floors[0],
        interior=dict(u=[round(w0, 3), round(w1, 3)], v=[.24, round(b.D - T_BACK, 3)], w=[0, H_], note="this box is yours. TOWN's brick starts right outside it. Finished floor top at w=0, finished ceiling underside at w=H"),
        door=dict(center_uv=[round(b.du, 3), 1.37], width=.96, height=2.2, thickness=.045, hinge="left seen from the street", opens="inwards", film_hinge=b.world(b.du - .48, 1.37 + .0225, .008), film_threshold=b.world(b.du, 1.37, 0), note="leaf, frame, glass and transom are TOWN's, in world/doors/TOWN.json"),
        front=dict(line=ln, stall_riser=.55 if b.id != "hardware" else .45, glass_from=.62 if b.id != "hardware" else .52, glass_to=2.62, transom=[2.72, 3.35 if H_ > 3.4 else 3.2], glass_v="v of the line = outer face of the glass, frame 5 cm deep behind it", window_floor="a window board (your display floor) can sit at w = stall_riser, from the glass inwards"),
        rear_window=dict(u=round(b.W / 2 - 1.6, 3), width=1.6, sill=.9, head=2.6, v=round(b.D - T_BACK, 3), note="only cafe and bookshop, sun comes in here") if b.id in ("cafe", "bookshop") else None,
        sign_band=dict(w=[3.5 if b.floors[0] > 4.15 else 3.4, b.floors[0] - .12], u=[.5, round(b.W - .5, 3)], v=-.10, note="fascia board front face, TOWN makes the empty painted board, SHOPS puts letters on it"), back_door=dict(u=[round(b.W - 1.75, 3), round(b.W - .8, 3)], w=[0, 2.1], v=round(b.D - T_BACK, 3), note="closed steel door in the back wall, hide it or show it"))
if __name__ == "__main__":
    json.dump({b.id: shell(b) for b in L if b.id in SHOPS4}, open(H + "/shells.json", "w"), indent=1)
    sg = [dict(id=b.id, name=b.k["name"], trade=b.k["trade"], number=b.k["no"], year=b.k["yr"], paint=b.k.get("paint"), fascia=dict(film_center=b.world(b.W / 2, -.10, (3.45 + b.floors[0] - .12) / 2), width=round(b.W - 1.0, 2), height=round(b.floors[0] - .12 - 3.45, 2)), rot_z_deg=round(math.degrees(b.rot), 3), blade=dict(film_wall_point=b.world(b.W - .35, 0, b.floors[0] + .5), sticks_out_max=.95)) for b in L]
    json.dump(sg, open(H + "/signs.json", "w"), indent=1)
    fp = [dict(name=b.id, kind="building", poly=b.poly(), floor_z=b.fz, outer=b.side not in "NS") for b in L]
    json.dump(fp, open(H + "/footprints.json", "w"), indent=1)
    for b in L: print(f"{b.id:10s} {b.side} W {b.W:5.2f} D {b.D} floors {b.floors} fz {b.fz:6.2f} ground at front {b.gz(0):6.2f} {b.gz(b.W):6.2f} back {b.gz(b.W/2, b.D):6.2f} {b.gz(b.W/2, b.D+8):6.2f}")
    from PIL import Image, ImageDraw
    sc = 4.4; X0, Y1 = -40, -190; im = Image.new("RGB", (int(400 * sc), int(130 * sc)), (120, 150, 100)); D = ImageDraw.Draw(im); q = lambda p: ((p[0] - X0) * sc, (Y1 - p[1]) * sc)
    for r in plan.ROADS.values():
        for w, c in ((r["w"] / 2 + r["verge"] + r["walk"], (200, 195, 185)), (r["w"] / 2, (95, 95, 100))): D.line([q(p) for p in r["line"]], fill=c, width=int(2 * w * sc))
    D.rectangle([*q((sq["x"][0], sq["y"][1])), *q((sq["x"][1], sq["y"][0]))], outline="yellow")
    for b in L: D.polygon([q(p) for p in b.poly()], fill=(170, 90, 70) if b.id not in SHOPS4 else (220, 170, 40), outline="black"); c = b.xy(b.W / 2 - 3, b.D / 2); D.text(q(c), b.id, fill="white")
    for n, a in dict(STATION=STATION, CHAPEL=CHAPEL, HOUSE=HOUSE2, CARPARK=CARPARK).items(): s = a["side"]; k = 28; P = [edge(a["x"][0], s), edge(a["x"][1], s), edge(a["x"][1], s, W + k), edge(a["x"][0], s, W + k)]; D.polygon([q(p) for p in P], outline="blue"); D.text(q((P[0] + P[2]) / 2), n, fill="blue")
    D.line([q(p) for p in plan.LOOP], fill="red", width=2); im.save(H + "/block.png")
