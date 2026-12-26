"""WORLD: the 2D shapes everything is cut from. Carriageways, kerb lines, pavements, paint, drives. Film metres. Shared by geo.py and build.py (numpy + shapely in pylib)"""
import sys, os, json, math, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(os.path.dirname(H))).replace("\\", "/"); sys.path[:0] = [ROOT + "/world", H + "/pylib"]
import plan, shapely
from shapely.geometry import LineString, Polygon, Point, MultiLineString, box
from shapely.ops import unary_union, linemerge
HOME, REAR, SIDE, MILL, MAIN = plan.HOME, plan.REAR, plan.SIDE, plan.MILL, plan.MAIN; ss = plan.ss
THRU = plan.ROADS[HOME]["line"] + plan.ROADS[MILL]["line"][1:]; S_MILL = plan.length(plan.ROADS[HOME]["line"])     # home street and Mill Road are one line
LINE = {"thru": THRU, MAIN: plan.ROADS[MAIN]["line"], SIDE: plan.ROADS[SIDE]["line"], REAR: plan.ROADS[REAR]["line"]}; LEN = {k: plan.length(v) for k, v in LINE.items()}
def lims(key, s):
    """(kerb, pavement front, pavement back) offsets at station s"""
    s = np.asarray(s, float)
    if key == "thru": a, b, k = plan.edge(HOME), plan.edge(MILL), ss(S_MILL - 6, S_MILL + 12, s); return tuple(a[n] * (1 - k) + b[n] * k for n in ("kerb", "verge_end", "back"))
    e = plan.edge(key); return tuple(np.full(s.shape, e[n]) for n in ("kerb", "verge_end", "back"))
_C = {}
def frame(key, s):
    """points on the centre line and unit normals (to the left), vectorised, normals rounded over the joints of the polyline"""
    if key not in _C: _C[key] = plan._along(LINE[key])
    P, cs = _C[key]; s = np.asarray(s, float); f = lambda t: np.stack([np.interp(t, cs, P[:, 0]), np.interp(t, cs, P[:, 1])], -1); a, b = f(np.clip(s - 1.2, 0, cs[-1])), f(np.clip(s + 1.2, 0, cs[-1])); d = b - a; d /= np.hypot(d[..., 0], d[..., 1])[..., None]; return f(s), np.stack([-d[..., 1], d[..., 0]], -1)
def pt(key, s, off): p, n = frame(key, s); return p + n * np.asarray(off)[..., None]
def band(key, fa, fb, s0=0., s1=None, step=1.5):
    s1 = LEN[key] if s1 is None else s1; s = np.linspace(s0, s1, max(2, int((s1 - s0) / step) + 1)); return Polygon(np.concatenate([pt(key, s, fa(s) if callable(fa) else np.full(len(s), fa)), pt(key, s, fb(s) if callable(fb) else np.full(len(s), fb))[::-1]]))
K = lambda key, i, m=1: (lambda s: m * lims(key, s)[i])
CW = {k: band(k, K(k, 0), K(k, 0, -1)) for k in LINE}                       # carriageway of each road
C = unary_union(list(CW.values())).buffer(4.5, quad_segs=24).buffer(-4.5, quad_segs=24)      # joints get rounded corners of 4.5 m
def pave(k, m): return band(k, K(k, 1, m), K(k, 2, m))
WEST = Polygon([tuple(pt(MAIN, LEN[MAIN] - .1, 8.7)), tuple(pt(MAIN, LEN[MAIN] - .1, -8.7)), *[tuple(np.array(plan.at(MAIN, LEN[MAIN], o)[:2]) + d * np.array([math.cos(plan.at(MAIN, LEN[MAIN])[2]), math.sin(plan.at(MAIN, LEN[MAIN])[2])])) for o, d in ((-8.7, 3.4), (8.7, 3.4))]])   # pavement round the end of Main Street
STRIPS = [(k, m) for k in ("thru", MAIN, SIDE) for m in (1, -1)]
PV = unary_union([pave(k, m) for k, m in STRIPS] + [WEST]).difference(C.buffer(.155))
HOLE = box(-8.2, -9.4, 8.2, 17.2).difference(box(7.9, -9.4, 8.3, .02))                                            # HOUSE and YARD have their own ground here
def _end(k, s, w=3.): return LineString([tuple(pt(k, s, -w - 4)), tuple(pt(k, s, w + 4))]).buffer(.3)
OPEN = unary_union([CW[REAR].buffer(.6), _end("thru", 0), _end(MAIN, 0)])    # where the edge of the road has no kerb
def ccw(p): return shapely.geometry.polygon.orient(p, 1)
def lines(g): return [l for l in (g.geoms if hasattr(g, "geoms") else [g]) if l.geom_type == "LineString" and l.length > .3]
KERB = lines(linemerge(lines(LineString(ccw(C).exterior.coords).difference(OPEN))) if True else None)      # kerb lines, road on the LEFT
EDGE = lines(LineString(ccw(C).exterior.coords).intersection(OPEN))
# ------------------------------------------------------------------ paint: (kind, polygon corners a-b-c-d with a-b the long edge)
def bar(key, s0, s1, o0, o1): return [tuple(q) for q in (pt(key, s0, o0), pt(key, s1, o0), pt(key, s1, o1), pt(key, s0, o1))]
def sx(x): return plan.where(MAIN, x, -270.)[0]                              # station on Main Street next to a given x
ZEBRA = [(MAIN, sx(150.) - 1.6, sx(150.) + 1.6)]
PAINT, BAYS = [], []
def _main_drives():
    """openings in Main Street's kerb: (station, half width, side)"""
    try: D = [d for d in json.load(open(ROOT + "/world/drives.json")) if d["road"] == MAIN]
    except Exception: return []
    o = []
    for d in D: q = plan.where(MAIN, d["x"], d["y"]); o.append((float(q[0]), d.get("w", 3.) / 2, 1 if q[1] > 0 else -1))
    return o
MAIN_DRIVES = _main_drives()
def clear_of_drive(s, side, r=.6):
    """station moved out of a drive opening on Main Street"""
    for c, h, m in MAIN_DRIVES:
        if m == side and abs(s - c) < h + r: return c + (h + r) * (1 if s >= c else -1)
    return s
def stripe(kind, key, s0, s1, off, w=.11, dash=None, seg=9.):
    s = s0
    while s < s1 - .2:
        e = min(s1, s + (dash[0] if dash else seg)); PAINT.append((kind, bar(key, s, e, off - w / 2, off + w / 2))); s = e + (dash[1] if dash else 0)
def build_paint():
    L = LEN[MAIN]; z0, z1 = ZEBRA[0][1] - 1.2, ZEBRA[0][2] + 1.2; mouth = plan.where(MAIN, 300, -262)[0]
    for a, b in ((30, mouth - 7), (mouth + 7, z0), (z1, L - 14)): [stripe("yellow", MAIN, a, b, o) for o in (-.11, .11)]
    n = 10.6 - 1.0; k = int(n / 1.2)
    for i in range(k): o = -4.8 + .3 + i * 1.2; PAINT.append(("white", bar(MAIN, ZEBRA[0][1], ZEBRA[0][2], o, o + .6)))
    for m in (1, -1):                                                        # parallel parking: a T between two bays
        s = mouth + 14
        while s < L - 24:
            a, b = s, s + 6.3
            if not (a < z1 + 4 and b > z0 - 4) and not any(m == m2 and a < c + h + .8 and b > c - h - .8 for c, h, m2 in MAIN_DRIVES):
                BAYS.append((MAIN, (a + b) / 2, m * 4.1))
                for e in (a, b): PAINT.append(("white", bar(MAIN, e - .05, e + .05, m * 3.05, m * 5.0)))
                for e in (a, b): PAINT.append(("white", bar(MAIN, e - .45, e + .45, m * 2.95, m * 3.05)))
            s = b
    [stripe("yellow", "thru", S_MILL + 14, LEN["thru"] - 15.5, o) for o in (-.10, .10)]
    PAINT.append(("white", bar("thru", LEN["thru"] - 14.6, LEN["thru"] - 14.15, .25, 3.2)))          # stop bar, driving side = right of travel (off < 0 is right) -> see below
    q = PAINT.pop(); PAINT.append(("white", bar("thru", LEN["thru"] - 14.6, LEN["thru"] - 14.15, -3.05, -.25)))
    for i in range(5): o = -2.9 + i * 1.25; PAINT.append(("white", bar("thru", LEN["thru"] - 12.9, LEN["thru"] - 10.3, o, o + .6)))   # crossing over the mouth of Mill Road
    PAINT.append(("white", bar(SIDE, 6.6, 7.05, .3, 2.8)))                   # stop bar of the side street at home street (comes from the north, keeps to its right = west)
build_paint()
_seen = {}; _P = []
for kind, q in PAINT:                                                        # neighbouring T marks share a bar: keep one
    c = tuple(np.round(np.mean(q, 0), 1)); 
    if c in _seen: continue
    _seen[c] = 1; _P.append((kind, q))
PAINT = _P
_pan = MultiLineString([l.coords for l in KERB]).buffer(.56)                 # no paint on the gutter pan: the bay marks ran 12 cm into it, their net points pulled the asphalt down into every drain that stood at one (r9 dr2)
for _i, (kind, q) in enumerate(PAINT):
    _g = Polygon(q)
    if not _g.intersects(_pan): continue
    _g = _g.difference(_pan); _g = max(_g.geoms, key=lambda a: a.area) if hasattr(_g, "geoms") and len(_g.geoms) else _g
    if _g.is_empty or _g.area < .01: PAINT[_i] = None; continue
    _q = np.array(ccw(_g.minimum_rotated_rectangle).exterior.coords)[:-1]; PAINT[_i] = (kind, _q)
PAINT = [p for p in PAINT if p]
def _json(p, d):
    try: return json.load(open(p, encoding="utf-8"))
    except Exception: return d
DRIVES = _json(ROOT + "/world/drives.json", []); PAVING = _json(ROOT + "/world/paving.json", []); FOOT = _json(ROOT + "/world/src/TOWN/footprints.json", {})
# ------------------------------------------------------------------ places where the kerb is let down: drives, and where people cross. (point on the kerb, outward normal, half width, length of the slope, what)
KML = MultiLineString([l.coords for l in KERB])
def _low(x, y, hw, what, maxd=3.):
    p = Point(x, y); l = min(KERB, key=lambda l: l.distance(p))
    if l.distance(p) > maxd: return None
    s = l.project(p); q = l.interpolate(s); a, b = l.interpolate(max(s - .4, 0)), l.interpolate(min(s + .4, l.length)); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); n = (float(d[1]), float(-d[0])); f = plan.dist(LINE[MAIN], q.x, q.y)[0] < 6.5
    return dict(p=(q.x, q.y), n=n, hw=hw, L=1.7 if f or what == "ramp" else 1.05, what=what)
LOWS = [q for q in (_low(d["x"], d["y"], d.get("w", 3.) / 2, "drive") for d in DRIVES if d["road"] != REAR) if q]
for k_, m_ in STRIPS:                                                        # a pavement that meets a kerb
    s_ = np.arange(0, LEN[k_] + .1, 1.); mid = LineString(pt(k_, s_, m_ * (lims(k_, s_)[1] + lims(k_, s_)[2]) / 2)); x_ = mid.intersection(KML)
    for g_ in (x_.geoms if hasattr(x_, "geoms") else [x_]):
        if g_.geom_type == "Point": LOWS.append(_low(g_.x, g_.y, .65, "ramp"))
q_ = pt("thru", 464.95, -3.6); LOWS.append(_low(q_[0], q_[1], 1.6, "gate"))      # field gate of YARD on Mill Road, 48.2 to 51.7 m on the field side (inside the bend, so 3.2 m of kerb)
for k_, a_, b_ in ZEBRA:
    for m_ in (1, -1): q_ = pt(k_, (a_ + b_) / 2, m_ * 5.3); LOWS.append(_low(q_[0], q_[1], 1.2, "ramp"))
def low(x, y, what=None):
    """how far kerb, pavement and soil are let down at (x, y)"""
    o = np.zeros(len(x))
    for l in LOWS:
        if what and l["what"] != what: continue
        dx, dy = x - l["p"][0], y - l["p"][1]; m = np.abs(dx) + np.abs(dy) < 9
        if not m.any(): continue
        n = l["n"]; t, a = np.abs(-dx[m] * n[1] + dy[m] * n[0]), dx[m] * n[0] + dy[m] * n[1]; o[m] = np.maximum(o[m], .09 * (1 - ss(l["hw"], l["hw"] + 1.05, t)) * (1 - ss(.15, l["L"], a)) * (a > -3))      # a > -3: not the kerb across the street (it dipped 9 cm, with a sharp step at both ends, opposite every drive)
    return o
# ------------------------------------------------------------------ repairs in the asphalt: (polygon corners, height step, sealed edge?)
def _patches():
    r = np.random.default_rng(31); o = []
    def put(key, s, off, L, W, turn=0.):
        w = float(lims(key, s)[0]) - .55
        if abs(off) + W / 2 > w: off = math.copysign(max(w - W / 2, 0), off)
        if W / 2 > w: W = 2 * w
        c, s_ = math.cos(turn), math.sin(turn); q = [(s + a * c - b * s_, off + a * s_ + b * c) for a, b in ((-L / 2, -W / 2), (L / 2, -W / 2), (L / 2, W / 2), (-L / 2, W / 2))]; q = [(a + r.normal(0, .04), b + r.normal(0, .03)) for a, b in q]; P = [tuple(pt(key, a, b)) for a, b in q]; g = Polygon(P)
        if not g.is_valid or any(g.buffer(.25).intersects(h) for h, *_ in o) or not C.buffer(-.44).contains(g): return
        o.append((g, float(r.uniform(-.006, .010)), bool(r.random() < .6)))
    for key, step, wide in (("thru", 23., 1.), (MAIN, 17., 1.3), (SIDE, 16., .9), (REAR, 11., .7)):
        s = 9.
        while s < LEN[key] - 9:
            u = r.random(); off = r.uniform(-2.6, 2.6) * wide
            if u < .55: put(key, s, off, r.uniform(.9, 3.2), r.uniform(.7, 1.9), r.normal(0, .04))
            elif u < .75: put(key, s, r.choice((-1, 1)) * 1.7 * wide, r.uniform(.6, .9), 3.1 * wide, r.normal(0, .06))        # trench to a house
            elif u < .87: put(key, s + 7, off * .6, r.uniform(9, 17), r.uniform(.6, .8), 0.)                                    # trench along the road
            s += step * r.uniform(.5, 1.5)
    return o
PATCH = _patches()
DRAINS = [("thru", s, m_) for s, m_ in ((30, 1), (104, -1), (107.5, 1), (150, 1), (190, -1), (219, 1), (258, -1), (300, 1), (300, -1), (345, 1), (380, -1), (410, 1), (447, -1), (470, 1), (505, 1), (505, -1), (540, 1), (575, -1), (590, 1), (636, 1), (636, -1), (672, 1))] + [(MAIN, sx(x), m_) for x, m_ in ((285, 1), (285, -1), (232, 1), (205, -1), (162, 1), (141, -1), (112, 1), (75, -1), (52, 1), (12, -1), (-5, 1))] + [(SIDE, 24, 1), (SIDE, 24, -1), (SIDE, 62, 1)]
def drain_spots():
    """x, y, angle of every gutter grate. Used by geo.py too"""
    o = []
    for k, s, m_ in DRAINS:
        p = pt(k, s, m_ * float(lims(k, s)[0])); l = min(KERB, key=lambda l: l.distance(Point(p))); t = l.project(Point(p)); a, b = l.interpolate(max(t - .3, 0)), l.interpolate(min(t + .3, l.length)); q = l.interpolate(t); d = np.array([b.x - a.x, b.y - a.y]); d /= np.hypot(*d); n = np.array([d[1], -d[0]])       # n = out of the road
        if any(abs(l_["p"][0] - q.x) + abs(l_["p"][1] - q.y) < l_["hw"] + 1.6 for l_ in LOWS): continue
        o.append((q.x - n[0] * .215, q.y - n[1] * .215, math.atan2(d[1], d[0]) + math.pi, float(n[0]), float(n[1])))
    return o
if __name__ == "__main__":
    print("kerb lines", [round(l.length) for l in KERB], "open edges", [round(l.length) for l in EDGE], "pavement m2", round(PV.area), "road m2", round(C.area), C.geom_type, "holes", len(C.interiors), "paint", len(PAINT), "bays", len(BAYS), "patches", len(PATCH), "drives", len(DRIVES), "paving", len(PAVING), "lows", len(LOWS), [tuple(round(v, 1) for v in l["p"]) for l in LOWS if l["what"] == "ramp"]); print(str(FOOT)[:600])

# ------------------------------------------------------------------ hero patches (hero/layout_*.json): there hero/hgeo.py makes road, kerb and flags, the old ground leaves a hole
HEROES = [d for d in (_json(f"{H}/hero/layout_{n}.json", None) for n in ("STORE", "HOME")) if d] if "nohero" not in sys.argv else []
def hero_box(d, u0, u1, v0, v1): return Polygon([tuple(pt(d["key"], d["s0"] + a, b)) for a, b in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))])
HERO_ROAD = unary_union([hero_box(d, 0, d["L"], -d["hw"] + .4, d["hw"] - .4) for d in HEROES]); HERO_ALL = unary_union([hero_box(d, 0, d["L"], -d["back"] - .2, d["back"] + .2) for d in HEROES])
HERO_WALK = unary_union([hero_box(d, min(f["u"][0] for f in d["flags"] if f["side"] == m), max(f["u"][1] for f in d["flags"] if f["side"] == m), m * (d["hw"] - .5), m * (d["back"] + .3)) for d in HEROES for m in (1, -1)])
def in_hero(x, y): return bool(HEROES) and bool(shapely.contains_xy(HERO_ALL, float(x), float(y)))
