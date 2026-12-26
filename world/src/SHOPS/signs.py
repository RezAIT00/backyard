"""SIGNS: fascia letters, hanging signs, gold window lettering, opening hours, house numbers for every front in world/src/TOWN/fronts.json.  ./bl.sh - ../../world/src/SHOPS/signs.py"""
import sys; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; SH = json.load(open(TEX + "SIGNS_shape.json"))
S = Shop("SIGNS", None, 3); FR = json.load(open(ROOT + "/world/src/TOWN/fronts.json")); r = S.R; G = "gold"
V = lambda n, b="[wght].ttf": n + b
# id: (font of the fascia, letter material, how thick in m, capitals, small words left, small words right, window: (lines, font))
D = dict(
 bookshop=("IMFeENrm28P.ttf", G, .012, 0, "BOOKS OLD", "& NOT SO OLD", ("Foxed Pages|SECOND-HAND BOOKS|bought, sold & argued over", "IMFeENrm28P.ttf")), cafe=("Pacifico-Regular.ttf", "enamel_cream", .014, 0, "COFFEE", "CAKES", ("The Slow Spoon|COFFEE & CAKES|since 1896", "Pacifico-Regular.ttf")), hardware=("Bevan-Regular.ttf", G, .022, 1, "TOOLS  PAINT  ROPE", "KEYS CUT WHILE YOU WAIT", ("Pike & Lathe|HARDWARE|nails by the pound", "Bevan-Regular.ttf")), grocer=("DMSerifDisplay-Regular.ttf", "enamel_cream", .018, 0, "FRUIT & VEGETABLES", "FINE GROCERIES", ("Greengage|GROCERS|fresh every morning", "DMSerifDisplay-Regular.ttf")),
 toys=("Chango-Regular.ttf", "paint_mustard", .03, 0, "", "", ("Pinwheel Toys|KITES, TRAINS & BEARS", "Chango-Regular.ttf")), florist=("GreatVibes-Regular.ttf", "paint_white", .008, 0, "", "", ("Dell & Daughter|FLORISTS|weddings, birthdays, apologies", "GreatVibes-Regular.ttf")), radio=("Audiowide-Regular.ttf", "enamel_red", .035, 1, "", "", ("Bramble|RADIO & TV REPAIR", "Audiowide-Regular.ttf")), tailor=("OldStandard-Bold.ttf", G, .01, 1, "EST. 1902", "FITTINGS UPSTAIRS", ("Ostrow & Sons|TAILORS|alterations in a day", "OldStandard-Bold.ttf")), barber=("Limelight-Regular.ttf", "enamel_red", .02, 1, "", "", ("Corner Chair|BARBERS|hot towels, no gossip", "Limelight-Regular.ttf")), laundry=("Righteous-Regular.ttf", "plastic_blue", .04, 0, "", "", ("Suds & Duds|COIN LAUNDRY", "Righteous-Regular.ttf")),
 hotel=("Cinzel[wght].ttf", "paint_green", .03, 1, "ROOMS", "BREAKFAST", ("Linden House|HOTEL", "Cinzel[wght].ttf")), shoes=("Rye-Regular.ttf", "enamel_cream", .012, 0, "", "", ("Quick Heel|SHOE REPAIR", "Rye-Regular.ttf")), antiques=("IMFeENit28P.ttf", G, .01, 0, "BOUGHT", "SOLD", ("Attic & Cellar|ANTIQUES|if it creaks, we have it", "IMFeENit28P.ttf")), music=("Playball-Regular.ttf", G, .015, 0, "PIANOS", "STRINGS", ("Halfstep Music|LESSONS & REPAIRS", "Playball-Regular.ttf")), bakery=("OleoScript-Bold.ttf", "paint_white", .018, 0, "", "", ("Morning Loaf|BAKERY|warm from six o'clock", "OleoScript-Bold.ttf")), drygoods=("GoudyBookletter1911.ttf", G, .012, 1, "LINENS", "NOTIONS", ("Fenn's|DRY GOODS", "GoudyBookletter1911.ttf")), paper=("UnifrakturCook-Bold.ttf", "enamel_cream", .012, 0, "", "", ("The Valley Clarion|PRINTED HERE DAILY", "UnifrakturCook-Bold.ttf")), pharmacy=("PlayfairDisplay[wght].ttf", G, .02, 1, "PRESCRIPTIONS", "SODA FOUNTAIN", ("Millroad|PHARMACY|remedies & ice cream", "PlayfairDisplay[wght].ttf")),
 feed=("LeagueGothic[wdth].ttf", "paint_mustard", .02, 1, "SALES", "REPAIRS", ("Two Wheels|CYCLES", "LeagueGothic[wdth].ttf")), fabric=("EmilysCandy-Regular.ttf", "enamel_cream", .014, 0, "", "", ("Thimble & Thread|FABRICS & WOOL", "EmilysCandy-Regular.ttf")), tavern=("PirataOne-Regular.ttf", "copper", .018, 0, "ALES", "SUPPERS", ("The Copper Kettle|TAVERN", "PirataOne-Regular.ttf")), lodge=("PoiretOne-Regular.ttf", G, .02, 1, "", "", ("Farther|TRAVEL|anywhere but here", "PoiretOne-Regular.ttf")), records=("Righteous-Regular.ttf", "enamel_white", .02, 0, "", "", ("Side B|RECORDS|new, old & scratched", "Righteous-Regular.ttf")), dentist=("JosefinSans[wght].ttf", "plastic_blue", .03, 1, "", "", ("Clearwater|OPTICIANS", "JosefinSans[wght].ttf")), flowers2=("LondrinaSolid-Regular.ttf", "paint_white", .02, 0, "", "", ("Pots & Pans|KITCHENWARE", "LondrinaSolid-Regular.ttf")), insurance=("LibreCaslonText[wght].ttf", G, .012, 0, "", "", ("Prudence & Lake|INSURANCE", "LibreCaslonText[wght].ttf")), music2=("CantataOne-Regular.ttf", G, .014, 0, "", "", ("Hearth & Hall|FURNITURE", "CantataOne-Regular.ttf")), camera=("FjallaOne-Regular.ttf", "enamel_white", .025, 1, "", "", ("Lumen|CAMERAS & FILM", "FjallaOne-Regular.ttf")), lawyer=("Lobster-Regular.ttf", "enamel_red", .02, 0, "", "", ("Marrow's|SWEETS|a quarter of anything", "Lobster-Regular.ttf")), dime=("AlfaSlabOne-Regular.ttf", "paint_mustard", .04, 1, "", "", ("Penny & Dime|EVERYTHING ELSE", "AlfaSlabOne-Regular.ttf")), workwear=("GermaniaOne-Regular.ttf", "enamel_cream", .015, 1, "", "", ("Tarrant|WORK CLOTHES", "GermaniaOne-Regular.ttf")), printer=("ZillaSlab-SemiBold.ttf", "enamel_white", .012, 0, "CARDS", "POSTERS", ("Inkwell|PRINTERS", "ZillaSlab-SemiBold.ttf")))
NAME = dict(bookshop="Foxed Pages", cafe="The Slow Spoon", hardware="Pike & Lathe", grocer="Greengage", dentist="Clearwater Opticians", camera="Lumen Camera Shop"); sv = lambda a, b: np.array(b, float) - np.array(a, float); small = ["JosefinSans[wght].ttf", "OldStandard-Bold.ttf", "BarlowCondensed-Medium.ttf"]
def seg_text(b, body, font, size, loc, mat, depth, width, tr=1.): return b.text(body, font, size, loc, m(mat), depth=depth, width=width, track=tr, res=4, valign="CENTER")
gold = B()
from mathutils.bvhtree import BVHTree
HSB, TWB = ROOT + "/world/blend/HS_TOWN.blend", ROOT + "/world/blend/TOWN.blend"
def glass_tree(i):
    """the panes of a front as TOWN really built them"""
    for f_, n_ in ((HSB, f"HS_TOWN_{i}_glass"), (TWB, f"TOWN_{i}_glass")):
        with bpy.data.libraries.load(f_, link=False) as (x, y): y.objects = [n for n in x.objects if n == n_]
        o = next((o for o in y.objects if o), None)
        if o: return BVHTree.FromPolygons([tuple(o.matrix_basis @ v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons])
def door_glass(i, c, rz):
    """how far behind the middle of the door the inner face of its glass lies (door frame: +y = into the shop)"""
    n = Vector((math.sin(math.radians(rz)), -math.cos(math.radians(rz)), 0)); c = Vector(c)
    for f_, n_ in ((HSB, f"HS_TOWN_door_{i}_glass"), (TWB, f"TOWN_door_{i}_glass"), (HSB, f"HS_TOWN_{i}_glass"), (TWB, f"TOWN_{i}_glass")):
        with bpy.data.libraries.load(f_, link=False) as (x, y): y.objects = [q for q in x.objects if q == n_]
        o = next((o for o in y.objects if o), None)
        if not o: continue
        t = BVHTree.FromPolygons([tuple(o.matrix_basis @ v.co) for v in o.data.vertices], [tuple(p.vertices) for p in o.data.polygons]); L_ = [-(h - c).dot(n) for z in (1.35, 1.42, 1.70) for h in (t.ray_cast(c + Vector((0, 0, z)) - n * .25, n, .5)[0],) if h]
        if L_: print("BY door", i, n_, "inner face", [round(q * 1000, 1) for q in L_], "mm"); return max(L_)
    print("BY door", i, "NO GLASS"); return None
def wall_tree(i):
    """the painted wood and masonry of a front as TOWN really built it, without glass and door"""
    V, F_ = [], []
    for f_, p_ in ((HSB, f"HS_TOWN_{i}"), (TWB, f"TOWN_{i}")):
        with bpy.data.libraries.load(f_, link=False) as (x, y): y.objects = [n for n in x.objects if (n == p_ or n.startswith(p_ + "_")) and "glass" not in n and "door" not in n]
        for o in y.objects:
            if o and o.type == "MESH": k = len(V); V += [tuple(o.matrix_basis @ v.co) for v in o.data.vertices]; F_ += [tuple(j + k for j in p.vertices) for p in o.data.polygons]
        if V: return BVHTree.FromPolygons(V, F_)
def seat(b, start, tree, rz, gap=.0004, most=.05):
    """solid letters: each one goes straight back until its rear side sits on the board behind it"""
    n = Vector((math.sin(math.radians(rz)), -math.cos(math.radians(rz)), 0)); na = np.array(n); mv = []
    for j in range(start, len(b.P)):
        q = np.array(b.P[j], float).reshape(-1, 3); d = [(p - h).dot(n) for p in (Vector(x) for x in q[::max(1, len(q) // 60)]) for h in (tree.ray_cast(p + n * .15, -n, .4)[0],) if h]
        if not d: continue
        g = min(d) - gap; mv.append(g)
        if -most < g < most: b.P[j] = q - na * g
    if mv: print("BY   letters set back by", round(min(mv) * 1000, 1), "to", round(max(mv) * 1000, 1), "mm,", len(mv), "parts")
def onto(b, start, tree, rz, gap=.00025):
    """gold leaf lies on the glass: every corner of the letters goes to the pane's outer face"""
    n = Vector((math.sin(math.radians(rz)), -math.cos(math.radians(rz)), 0)); P = [np.array(q, float).reshape(-1, 3) for q in b.P[start:]]; A = np.concatenate(P); d0 = float((A @ np.array(n)).min()); miss = []; far = 0.; HIT = []; na = np.array(n); sd = np.array((-n[1], n[0], 0.))
    for j, q in enumerate(P):
        for k in range(len(q)):
            p = Vector(q[k]); h = tree.ray_cast(p + n * .20, -n, .5)[0]
            if h is None: miss.append((j, k)); continue
            HIT.append((p.dot(Vector(sd)), p.z, h.dot(n))); t = h + n * (float(p.dot(n)) - d0 + gap); far = max(far, (t - p).length); q[k] = t
    if miss and HIT:      # corners in front of a glazing bar: as deep as the glass next to them, so no letter is torn
        H = np.array(HIT); H = H[::max(1, len(H) // 4000)]; M = np.array([P[j][k] for j, k in miss]); X = np.stack([M @ sd, M[:, 2]], 1); D = np.concatenate([H[((x[:, None] - H[None, :, :2]) ** 2).sum(2).argmin(1), 2] for x in np.array_split(X, len(X) // 1500 + 1)]); r_ = np.sqrt(np.concatenate([((x[:, None] - H[None, :, :2]) ** 2).sum(2).min(1) for x in np.array_split(X, len(X) // 1500 + 1)])); print("BY   over the bars up to", round(float(r_.max()) * 1000), "mm from glass")
        for (j, k), d_ in zip(miss, D): p = P[j][k]; P[j][k] = p + na * (d_ + float(p @ na) - d0 + gap - float(p @ na))
    for j, q in enumerate(P): b.P[start + j] = q
    print("BY gold", len(A), "corners, moved up to", round(far * 1000), "mm,", len(miss), "beside the glass")
def extras(f):
    """cinema reader boards and blade, garage and petrol station fascias"""
    i = f["id"]; b = B(); an = lambda a, z: math.degrees(math.atan2(z[1] - a[1], z[0] - a[0]))
    if i == "cinema":
        TX = [["THE LAST", "FERRY", "7.00 & 9.15"], ["THE LAST FERRY", "WITH IRIS VANE & TOM HOLLAR", "SAT MATINEE 2.00   ROCKET TO NOWHERE"], ["NEXT WEEK", "NIGHT TRAIN", "SOUTH"]]
        for q, L in zip(f["reader_boards"], TX):
            a, z = q["a"], q["b"]; W_ = math.hypot(z[0] - a[0], z[1] - a[1])
            for k, s_ in enumerate(L):      # loose letters standing on the rails, one by one, a little uneven
                h = .185; cw = min(.150, (W_ - .3) / max(len(s_), 1)); x = -cw * len(s_) / 2; zz = (.66, .42, .18)[k]; red = (k == 0 and len(L[0]) > 9) or s_ == "FERRY"
                with b.at(((a[0] + z[0]) / 2, (a[1] + z[1]) / 2, a[2] + zz), an(a, z)):
                    for ch in s_:
                        if ch != " ": b.text(ch, "BebasNeue-Regular.ttf", h, (x + cw / 2, -.014, .012), m("enamel_red" if red else "paint_black"), rot=(0, r.gauss(0, 1.1), 0), depth=.004, valign="BASE", width=cw * .92, res=3)
                        x += cw
        c = f["blade_faces"]; q = f["reader_boards"][1]; rz = an(q["a"], q["b"]); ck = c["film_center"]
        for sg in (-1, 1):
            with b.at(ck, rz):
                with b.at((sg * (c["thickness"] / 2 + .002), 0, 0), 90 * sg):
                    for k, ch in enumerate("ORIEL"): z_ = c["height"] * (.5 - (k + .5) / 5) * .96; b.text(ch, "Limelight-Regular.ttf", .95, (0, -.02, z_), m("enamel_red"), depth=.04, res=5); b.text(ch, "Limelight-Regular.ttf", .80, (0, -.043, z_), m("led"), depth=.004, res=5, width=.62)
    elif i in ("garage", "station"):
        c = f.get("fascia") or f["band"]; rz = -173.66      # south side of Main Street
        with b.at(c["film_center"], rz):
            if i == "garage": b.text("WESTEND MOTOR REPAIR", "Oswald[wght].ttf", .50, (0, -.012, .06), m("paint_green"), depth=.012, width=6.9, track=1.05, res=4); b.text("BRAKES   TIRES   TUNE-UPS   HONEST ESTIMATES", "JosefinSans[wght].ttf", .15, (0, -.008, -.30), m("enamel_red"), depth=.004, width=6.4, track=1.05, res=3)
            else: b.text("SERVICE   ·   TIRES   ·   OIL", "Righteous-Regular.ttf", .42, (0, -.02, 0), m("enamel_white"), depth=.03, width=6.6, track=1.05, res=4)
    if b.P: S.add(b, f"SIGNS_{i}")
for n, f in enumerate(FR):
    if "fascia" not in f or f["id"] in ("garage", "station", "cinema") or "rot_z_deg" not in f: extras(f); continue
    i = f["id"]; c = f["fascia"]; rz = f["rot_z_deg"]; w, h = c["width"], c["height"]; name = NAME.get(i) or f["name"]; b = B()
    with b.at(c["film_center"], rz):
        if i in D:
            ft, mt, dp, caps, l, rr, win = D[i]; t = name.upper() if caps else name; sidew = w * .19 if l else 0; maxw = w - 2 * sidew - .5; ww = seg_text(b, t, ft, h * (.86 if caps else 1.0), (0, -dp / 2, 0), mt, dp, min(maxw, w * .80), 1.04 if caps else 1.)
            for sg, s_ in ((-1, l), (1, rr)):
                if s_: x = sg * (ww / 2 + (w / 2 - ww / 2) / 2); av = (w / 2 - ww / 2) * .74; seg_text(b, s_, small[n % 3], h * .30, (x, -.002, 0), mt, .003, av, 1.08); [b.box((av * .5, .003, .008), (x, -.002, sg2 * h * .24), m(mt), b=.0005) for sg2 in (-1, 1)]
        elif i == "vacant": [b.lathe([(0, 0), (.006, 0), (.006, .02), (0, .022)], m("iron"), (x, 0, z), rot=(90, 0, 0), seg=8) for x in np.linspace(-w * .3, w * .3, 9) for z in (-h * .2, h * .2)]
    wt = wall_tree(i); print("BY", i, "" if wt else "NO WALL"); wt and b.P and seat(b, 0, wt, rz)
    # hanging sign: bracket and board, both sides painted
    if i in SH:
        bw = .74; o = f["blade"]["max_out"]; key = "b_" + i; q, R_ = atlas("SHOPSIGNS"); v = R_[key]; sh = SH[i]
        with b.at(f["blade"]["film_wall_point"], rz):
            ir = m("iron"); out = min(o, .92); b.box((.05, .010, .34), (0, -.005, -.02), ir, b=.002); b.tube([(0, -.01, .10), (0, -out, .10)], .011, ir, seg=8); b.lathe([(0, .0), (.016, .008), (.02, .02), (.012, .034), (0, .04)], ir, (0, -out + .011, .10), rot=(90, 0, 0), seg=12); cu = [(0, -.012 - .30 * math.sin(a) ** 1.0 * .9, -.15 + .24 * (1 - math.cos(a))) for a in np.linspace(0, math.pi / 2, 9)]; b.tube(cu, .008, ir, seg=8); b.tube([(0, -.10 - .062 * math.cos(a) * (1 - a / 12), .036 + .062 * math.sin(a) * (1 - a / 12)) for a in np.linspace(0, 9, 26)], .005, ir, seg=6)
            cy, cz = -(.12 + bw / 2), .10 - .055 - bw / 2
            for y in (cy - bw * .3, cy + bw * .3):
                yy = bw / 2 * (1 if sh != 1 else math.sqrt(max(0, 1 - .36))); b.tube([(0, y, .10), (0, y, cz + yy)], .0035, ir, seg=6); b.lathe([(.009, -.002), (.012, 0), (.009, .002)], ir, (0, y, .10), rot=(90, 0, 0), seg=10)
            T_ = .024; tilt = r.gauss(0, 1.2)
            with b.at((0, cy, cz), (0, tilt * 0, 0)):
                sc_ = lambda y, z, flip: (v[0] + (v[2] - v[0]) * ((.5 + y / bw) if flip else (.5 - y / bw)), v[1] + (v[3] - v[1]) * (.5 + z / bw))
                if sh == 1: pts = [(bw / 2 * .985 * math.cos(a), bw / 2 * .985 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 49)[:-1]]
                elif sh == 2: k = bw * .15; pts = [(sx * (bw / 2 - k) + k * math.cos(a), sz * (bw / 2 - k) + k * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 7))]
                else: k = bw / 2; pts = [(k, k), (-k, k), (-k, -k), (k, -k)]
                N_ = len(pts)
                for sg in (-1, 1): P = [(sg * T_ / 2, y, z) for y, z in pts]; o_ = list(range(N_)); o_ = o_ if sg > 0 else o_[::-1]; b.raw(P, [tuple(o_)], [(sg, 0, 0)] * N_, [sc_(pts[j][0], pts[j][1], sg > 0) for j in o_], q)
                P = [(x, y, z) for x in (-T_ / 2, T_ / 2) for y, z in pts]; F_ = [(j, (j + 1) % N_, (j + 1) % N_ + N_, j + N_) for j in range(N_)]; nn = [(0, *np.array(pts[j]) / np.hypot(*pts[j])) for j in range(N_)]; F2 = [q_[::-1] for q_ in F_]; b.raw(P, F2, [nn[j % N_] for q_ in F2 for j in q_], [(.1, .1)] * (4 * N_), m("iron"))
    S.add(b, f"SIGNS_{i}")
    # gold letters on the large panes, seen from outside; door number, opening hours
    g = B(); gt = None; gl = f["glass"]; door = f["doors"][0] if f["doors"] else None
    if i in D and gl:
        L = D[i][6][0].split("|"); ft = D[i][6][1]; panes = gl if len(gl) == 1 or r.random() < .55 else gl[:1] if r.random() < .5 else gl[1:2]
        for p in panes:
            a, z = np.array(p["a"]), np.array(p["b"]); mid = (a + z) / 2; pw = math.hypot(*(z - a)[:2]); ph = z[2] - a[2]; hi = max(a[2], z[2])
            gs = len(g.P); gt = gt or glass_tree(i)
            with g.at((mid[0], mid[1], hi - ph * .30), rz):
                sz = min(.24, ph * .13); W1 = g.text(L[0], ft, sz, (0, -.0015, .0), m(G), depth=.0006, width=pw * .72, res=4); y = -sz * .72
                for s_ in L[1:]: k = .085 if s_.isupper() else .075; g.text(s_, "JosefinSans[wght].ttf" if s_.isupper() else "PlayfairDisplay-Italic[wght].ttf", k, (0, -.0015, y), m(G), depth=.0006, width=pw * .6, track=1.1 if s_.isupper() else 1., res=3); y -= k * 1.35
                [g.box((W1 * .55 / 12 + .0002, .0006, .004), ((q_ + .5) * W1 * .55 / 12 - W1 * .275, -.0015, -sz * .47), m(G), b=.0001) for q_ in range(12)]
            onto(g, gs, gt, rz) if gt else print('BY no glass for', i)
    if door:
        g0_ = len(g.P)
        with g.at(door["transom_center"], rz): g.text(f["number"], ["PlayfairDisplay[wght].ttf", "OldStandard-Bold.ttf", "Limelight-Regular.ttf", "JosefinSans[wght].ttf"][n % 4], .20, (0, -.012, 0), m(G), depth=.0006, res=4)
        gt = gt or glass_tree(i); gt and onto(g, g0_, gt, rz)
        dg = B(); dy = door_glass(i, door["film_center"], rz); dy = 0. if dy is None else dy + .0975      # hours stick to the inside of the door glass (y = -.0975 in these numbers), OPEN hangs from a sucker on a thread. Own object: it swings with the door
        hx_, up_ = {'dime': (-.14, .09)}.get(i, (.02, 0.))      # the dime store has a paper of its own on the door (TOWN, notice 6, x 0 .. .20, z 1.42 .. 1.68): the three hang side by side
        with dg.at(door["film_center"], rz), dg.at((0, dy, 0), 0):
            if i != "vacant": hk = {'bookshop': 2, 'grocer': 1}.get(i, (n * 5 + 2) % 6); q_, R_ = atlas("SHOPSIGNS"); [dg.card(.17, .17 / R_[k_][4], (hx_, y_, 1.42), q_, rt_, tuple(R_[k_][:4]), .0004) for k_, y_, rt_ in ((f"hours{hk}", -.0967, 0), (f"hback{hk}", -.0949, 180))]
            picture(dg, "SHOPSIGNS", "open" if i != "vacant" else "closed", w=.20, loc=(0, -.0840, 1.70 + up_), t=.0016, back="paper"); picture(dg, "SHOPSIGNS", "closed" if i != "vacant" else "open", w=.20, loc=(0, -.0806, 1.70 + up_), rot=180, t=.0016, back="paper")
            dg.tube([(-.085, -.0823, 1.757 + up_), (-.002, -.0915, 1.826 + up_), (.002, -.0915, 1.826 + up_), (.085, -.0823, 1.757 + up_)], .0008, m("iron"), seg=4); dg.lathe([(0, .008), (.004, .007), (.005, .004), (.015, .0012), (.016, 0)], m("enamel_cream"), loc=(0, -.0972, 1.829 + up_), rot=(-90, 0, 0), seg=18)
        S.add(dg, f"SIGNS_door_{i}", ue_shadow=0)
    if i == "vacant" and gl:
        for p in gl: a, z = np.array(p["a"]), np.array(p["b"]); mid = (a + z) / 2; [picture(g, "SHOPSIGNS", k, w=w_, loc=None or tuple(np.array((0, 0, 0))), rot=0) if False else None for k, w_ in ()]
        for j, p in enumerate(gl):
            a, z = np.array(p["a"]), np.array(p["b"]); mid = (a + z) / 2
            with g.at((*mid[:2], mid[2]), rz): picture(g, "SHOPSIGNS", "poster4", w=.55, loc=(-.1, -.002, .2)) if j == 0 else [picture(g, "SHOPSIGNS", f"poster{k}", w=.42, loc=(x, -.002, y), rot=(0, t, 0)) for k, x, y, t in ((0, -.6, .1, 2), (1, -.1, .2, -3), (2, .42, .05, 1), (3, .95, .22, 4))]
    if i in ("laundry", "dime", "records", "hotel", "drygoods") and gl:
        p = gl[-1]; a, z = np.array(p["a"]), np.array(p["b"]); mid = (a + z) / 2; pw = math.hypot(*(z - a)[:2])
        g0_ = len(g.P); gt = gt or glass_tree(i)
        with g.at((*mid[:2], min(a[2], z[2]) + .42), rz): picture(g, "SHOPSIGNS", dict(laundry="poster3", dime="poster5", records="poster2", hotel="poster1", drygoods="poster0")[i], w=.40, loc=(pw * .30, -.002, .1), rot=(0, r.gauss(0, 2), 0))
        gt and onto(g, g0_, gt, rz, .0012)
    if g.P: S.add(g, f"SIGNS_glass_{i}", ue_shadow=0)
_st = [o for o in bpy.data.objects if not o.users_collection]; print("BY measuring objects of TOWN dropped", len(_st), sorted({o.name.split("_")[0] for o in _st})); [bpy.data.objects.remove(o) for o in _st]      # their materials would land in the export
S.save()
