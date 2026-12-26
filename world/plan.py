"""The map of the whole walk, one source of truth. Film metres: origin = back door threshold, +X right, +Y out into the back yard, Z up. Pure python + numpy, works in and out of Blender.
  sys.path.insert(0, r"C:/Backyard/world"); import plan
  plan.z(x, y)          ground height (scalars or arrays). EVERYTHING stands on this
  plan.surface(x, y)    height you really stand on: like z, but with the crown and gutter of the roads (kerb top = pavement = verge = z)
  plan.at(road, s, off) point `off` metres LEFT of the centre line, `s` metres along it -> x, y, heading (radians). plan.where(road, x, y) -> s, off
  plan.edge(road)       offsets from the centre line: dict(kerb, verge_end = pavement front, back = pavement back)
  plan.LOOP             the walk, over a mile, closed: front door -> home street -> Mill Road -> Main Street -> creek path -> rear street -> side street -> home
  plan.ROADS plan.CREEK plan.WATER(x,y) plan.zone(x,y) plan.dist(line, x, y)
Owner after v1: WORLD. Changing z or a road after v1 breaks other people's work: ask them first through msg.py."""
import math, numpy as np
HOME, REAR, SIDE, MILL, MAIN = "home_street", "rear_street", "side_street", "mill_road", "main_street"
def smooth(p, step=5.0, tol=.03):
    """round curve through the points p (tangents by chord length), sampled about every `step` metres, straight pieces reduced to their ends"""
    p = np.array(p, float); l = np.hypot(*np.diff(p, axis=0).T); t = np.concatenate([[0], np.cumsum(l)]); m = np.zeros_like(p); d = np.diff(p, axis=0) / l[:, None]
    m[1:-1] = (d[:-1] * l[1:, None] + d[1:] * l[:-1, None]) / (l[1:] + l[:-1])[:, None]; m[0], m[-1] = 2 * d[0] - m[1] if len(p) > 2 else d[0], 2 * d[-1] - m[-2] if len(p) > 2 else d[-1]; o = [p[0]]
    for i in range(len(l)):
        for k in range(1, max(1, round(l[i] / step)) + 1): u = k / max(1, round(l[i] / step)); a, b = p[i], p[i + 1]; o.append(a * (2 * u**3 - 3 * u**2 + 1) + m[i] * l[i] * (u**3 - 2 * u**2 + u) + b * (3 * u**2 - 2 * u**3) + m[i + 1] * l[i] * (u**3 - u**2))
    r = [o[0]]
    for i in range(1, len(o) - 1):
        a, b = r[-1], o[i + 1]; n = np.hypot(*(b - a))
        if abs((b[0] - a[0]) * (o[i][1] - a[1]) - (b[1] - a[1]) * (o[i][0] - a[0])) / n > tol: r.append(o[i])
    return [(round(float(x), 3), round(float(y), 3)) for x, y in r + [o[-1]]]
ROADS = {   # centre line, carriageway width, pavement (sidewalk) width each side, verge between kerb and pavement
    HOME: dict(line=[(-200, -23.25), (-90, -23.25), (0, -23.25), (120, -23.25), (215, -23.25)], w=7.5, walk=1.5, verge=1.1),
    MILL: dict(line=smooth([(215, -23.25), (232, -24.6), (247, -31), (258, -43), (265, -60), (270, -85), (275.5, -120), (283.5, -170), (292.5, -220), (300, -262)]), w=7.0, walk=1.5, verge=1.1),
    MAIN: dict(line=smooth([(480, -186), (430, -219), (380, -243), (330, -257.2), (300, -262), (230, -270), (150, -279), (60, -289), (-22, -298)]), w=10.6, walk=3.4, verge=0.0),
    SIDE: dict(line=[(-90, -23.25), (-90, 50.8)], w=6.5, walk=1.5, verge=1.0),
    REAR: dict(line=[(-200, 50.8), (-90, 50.8), (0, 50.8), (120, 50.8), (200, 50.8)], w=4.3, walk=0.0, verge=0.0)}
TEES = [(SIDE, 0, HOME), (SIDE, -1, REAR), (MILL, -1, MAIN)]      # which end of a road runs into which other road. HOME and MILL are one road that bends
def edge(road): r = ROADS[road]; return dict(kerb=r["w"] / 2, verge_end=r["w"] / 2 + r["verge"], back=r["w"] / 2 + r["verge"] + r["walk"])
def _ln(r): return ROADS[r]["line"] if isinstance(r, str) else r
def _along(line): P = np.array(line, float); return P, np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))])
def at(road, s, off=0.):
    P, cs = _along(_ln(road)); i = int(np.clip(np.searchsorted(cs, s, "right") - 1, 0, len(cs) - 2)); d = (P[i + 1] - P[i]) / (cs[i + 1] - cs[i]); q = P[i] + d * (s - cs[i]); return float(q[0] - d[1] * off), float(q[1] + d[0] * off), math.atan2(d[1], d[0])
def where(road, x, y):
    L = _ln(road); d, s = dist(L, x, y); X, Y, h = at(L, float(s)); return float(s), float(d) * (1 if -(x - X) * math.sin(h) + (y - Y) * math.cos(h) >= 0 else -1)
def offset(line, off, s0=None, s1=None, step=12.):
    """parallel line, `off` metres to the left, as points"""
    P, cs = _along(line); q = [c for c in cs if (s0 or 0) < c < (s1 or cs[-1])]; q = [s0 or 0] + q + [s1 or cs[-1]]; o = []
    for a, b in zip(q, q[1:]): o += list(np.linspace(a, b, max(1, int((b - a) / step)) + 1)[:-1])
    n = []
    for a in o + [q[-1]]: x0, y0, h0 = at(line, max(a - .5, 0), off); x1, y1, h1 = at(line, min(a + .5, cs[-1]), off); n.append(((x0 + x1) / 2, (y0 + y1) / 2) if 0 < a < cs[-1] else at(line, a, off)[:2])
    return [(round(x, 2), round(y, 2)) for x, y in n]
_PATH = [(-22, -298), (-38, -297.5), (-55, -296), (-70, -290.5), (-84, -284), (-100, -277), (-118, -266), (-134, -252), (-150, -238), (-164, -222), (-176, -204), (-187, -186), (-195, -166), (-200, -146), (-206, -128), (-216, -114), (-228, -105), (-235, -95), (-239, -84), (-244, -71), (-250, -54), (-254, -32), (-255.5, -10), (-252, 12), (-245.5, 33), (-237.5, 53), (-232, 72), (-228, 90), (-223, 108), (-218.5, 122), (-210, 132.5), (-196, 135.8), (-179, 135.5), (-162, 131), (-146, 125), (-129, 117), (-115, 106), (-103, 88), (-95, 70), (-90, 50.8)]
PATH = smooth(_PATH, 2.5, .01)      # the walk through the woods: creek on the right as far as the footbridge, on the left from there to the pond
_CREEK = [(-300, 190), (-276, 168), (-258, 148), (-249, 128), (-246, 108), (-243, 91), (-239.5, 75), (-251, 56), (-262, 37), (-263, 16), (-262, -2), (-270, -20), (-268, -40), (-261, -58), (-256.5, -73), (-249, -86), (-237, -91), (-223, -93), (-207, -105), (-196, -122), (-191, -140), (-183, -156), (-180, -171), (-179, -185), (-167, -199), (-152, -210), (-144, -226), (-135, -239), (-121, -246), (-106, -254), (-92, -267), (-77, -269), (-63, -274), (-57, -285), (-54.5, -297), (-49, -314), (-44, -330), (-30, -400)]
CREEK = smooth(_CREEK, 2.5, .01)    # flows from the first point to the last, 2 to 6 m wide. BRIDGES (below) = where PATH crosses it
POND = dict(c=(-196, 158), r=(26, 17))       # mill pond north-west, reeds, a bench, ducks. Seen from the path at (-176, 122)
SQUARE = dict(x=(118, 172), y=(-270, -226))  # town green: open to Main Street on its south side, town hall with a clock at the north end, big oak, bandstand or fountain, benches
SHOPS = dict(cafe=(196, "N"), bookshop=(100, "N"), hardware=(176, "S"), grocer=(118, "S"))     # x of the doorway along Main Street and the side of the street. These four can be entered
HOUSE = dict(x=(-8.2, 8.2), y=(-9.4, 0.0)); YARD = dict(x=(-8.12, 8.12), y=(0, 17.12)); FRONT_DOOR = (1.2, -9.4)
_c = lambda r, k=1: k * (edge(r)["verge_end"] + edge(r)["back"]) / 2          # middle of the pavement
def _loop(): m = offset(ROADS[MILL]["line"], _c(MILL)); return [(1.2, -9.4), (1.2, -16.9)] + [(x, -23.25 + _c(HOME)) for x in (3, 20, 60, 110, 160)] + m[:-2] + [at(MILL, length(ROADS[MILL]["line"]) - 9.5, _c(MILL))[:2]] + offset(ROADS[MAIN]["line"], -_c(MAIN), where(MAIN, 293, -255)[0], length(ROADS[MAIN]["line"]) - 4) + PATH[1:] + [(-90 + _c(SIDE), 46), (-90 + _c(SIDE), -14), (-83, -23.25 + _c(HOME)), (-40, -23.25 + _c(HOME)), (-1, -23.25 + _c(HOME)), (1.2, -16.9), (1.2, -9.4)]
_H = [(0, 0, 0), (60, 0, 0), (-60, 0, 0), (0, 60, .2), (60, 60, .3), (-60, 60, 0), (0, -50, -.3), (80, -50, -.6), (-60, -50, -.5), (140, -18, -.2), (215, -18, -.8), (150, 60, .5), (235, -25, -1.0), (258, -43, -1.6), (270, -85, -2.5), (275, -120, -3.2), (284, -170, -4.1), (292, -215, -4.7), (300, -262, -5.0), (330, -257, -4.6), (238, -80, -4.6), (240, -120, -5.6), (246, -165, -6.0), (200, -120, -4.6), (205, -165, -5.4), (230, -270, -5.0), (150, -279, -5.1), (150, -230, -4.6), (150, -200, -4.0), (60, -289, -5.4), (-22, -298, -6.2), (60, -230, -4.6), (60, -340, -6.0), (200, -340, -5.4), (-80, -286, -7.0), (-118, -262, -7.2), (-150, -240, -7.1), (-176, -205, -6.7), (-205, -138, -6.2), (-222, -102, -5.9), (-246, -70, -5.4), (-262, -34, -4.8), (-258, 4, -4.1), (-240, 40, -3.4), (-224, 74, -2.8), (-206, 104, -2.2), (-176, 122, -1.7), (-142, 124, -1.0), (-114, 108, -.5), (-90, 51, -.1), (-90, -18, -.2), (-150, -18, -1.5), (-150, 50, -1.3), (-200, -18, -3.2), (-200, 51, -2.6), (-120, -120, -3.2), (-60, -160, -3.0), (40, -140, -2.2), (150, -120, -2.8), (0, -230, -4.8),
      (-320, 0, 1), (-340, 120, 4), (-340, -120, 2), (-280, -220, 2), (-200, -320, 3), (-120, -380, 1), (0, -400, -2), (150, -400, 0), (320, -360, 0), (380, -243, -1.5), (430, -219, 1.5), (480, -186, 4), (400, -300, 3), (320, -170, -1.5), (380, -100, 5), (310, -60, .5), (360, 0, 5), (300, 120, 7), (150, 180, 7), (0, 180, 5), (-120, 220, 4), (-260, 230, 2)]
_h = np.array(_H, float)
def ss(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def dist(line, x, y):
    """distance to a polyline, and how far along it (metres). arrays welcome"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); sh = x.shape; x, y = x.ravel(), y.ravel(); P, cs = _along(line); D = np.diff(P, axis=0); l2 = (D ** 2).sum(1); l = np.sqrt(l2); best, al = np.empty(len(x)), np.empty(len(x)); n = max(1, 4000000 // len(l))
    for c in range(0, len(x), n):
        dx, dy = x[c:c + n, None] - P[:-1, 0], y[c:c + n, None] - P[:-1, 1]; k = np.clip((dx * D[:, 0] + dy * D[:, 1]) / l2, 0, 1); d = (dx - k * D[:, 0]) ** 2 + (dy - k * D[:, 1]) ** 2; i = d.argmin(1); r = np.arange(len(i)); best[c:c + n] = np.sqrt(d[r, i]); al[c:c + n] = cs[i] + k[r, i] * l[i]
    return best.reshape(sh), al.reshape(sh)
def length(line): return sum(math.dist(a, b) for a, b in zip(line, line[1:]))
LOOP = _loop()
def _near(x, y):      # the film's own terrain just outside the fence (HORIZON gz)
    d = np.maximum(np.maximum(np.maximum(np.abs(x) - 8.1, y - 17.1), -12 - y), 0); return -.27 + ss(0, 6, d) * (.10 * np.sin(x * .13 + 1) * np.sin(y * .11) + .05 * np.sin(x * .41 + y * .3))
def _broad(x, y):
    o = np.empty(x.shape); fx, fy, fo = x.ravel(), y.ravel(), o.reshape(-1)
    for c in range(0, len(fx), 60000): d = (fx[c:c + 60000, None] - _h[:, 0]) ** 2 + (fy[c:c + 60000, None] - _h[:, 1]) ** 2; w = np.exp(-d / (2 * 42. ** 2)) + 1e-9 / (1 + d); fo[c:c + 60000] = (w * _h[:, 2]).sum(-1) / w.sum(-1)
    return o
_R = np.random.default_rng(58).uniform(-1, 1, (256, 256))
def noise(x, y, size):
    """smooth random bumps, -1..1, about `size` metres wide, no visible pattern"""
    u, v = x / size, y / size; i, j = np.floor(u).astype(int), np.floor(v).astype(int); a, b = u - i, v - j; a, b = a * a * a * (a * (a * 6 - 15) + 10), b * b * b * (b * (b * 6 - 15) + 10); g = lambda p, q: _R[(i + p) & 255, (j + q) & 255]; return (g(0, 0) * (1 - a) + g(1, 0) * a) * (1 - b) + (g(0, 1) * (1 - a) + g(1, 1) * a) * b
def base(x, y):
    """ground before roads, creek and pond are cut in"""
    x, y = np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float)); x, y = np.broadcast_arrays(x, y); b = _broad(x, y); far = np.hypot(np.maximum(np.abs(x - 15) - 345, 0), np.maximum(np.abs(y + 75) - 285, 0)); rough = .30 * noise(x, y, 31.) + .10 * noise(x + 77, y - 31, 11.) + .035 * noise(x - 13, y + 59, 4.3) + .35 * noise(x + 9, y + 200, 60.) * ss(0, 40, np.minimum(np.abs(x - 15), 999) - 60)
    home = 1 - ss(8, 40, np.hypot(np.maximum(np.abs(x) - 22, 0), np.maximum(np.abs(y - 10) - 26, 0))); return _near(x, y) * home + (b - .27 + rough) * (1 - home) + ss(0, 300, far) * 14
def _profiles():
    """height along each road's centre line, every 2 m, smoothed, joints brought to the same height"""
    o = {}
    def prof(line, n=21):
        P, cs = _along(line); q = np.linspace(0, cs[-1], int(cs[-1] / 2) + 2); c = base(np.interp(q, cs, P[:, 0]), np.interp(q, cs, P[:, 1])); return q, np.convolve(np.pad(c, n // 2, "edge"), np.ones(n) / n, "valid")
    L = length(ROADS[HOME]["line"]); q, c = prof(ROADS[HOME]["line"] + ROADS[MILL]["line"][1:]); o["through"] = [ROADS[HOME]["line"] + ROADS[MILL]["line"][1:], q, c]
    for r in (MAIN, REAR, SIDE): o[r] = [ROADS[r]["line"], *prof(ROADS[r]["line"])]
    for r, e, to in TEES:
        if r == SIDE: k = o[SIDE]
        else: k = o["through"]
        t = o["through"] if to == HOME else o[to]; P = k[0][e]; g = float(np.interp(dist(t[0], *P)[1], t[1], t[2])); u = k[1] if e == 0 else k[1][-1] - k[1]; k[2] = k[2] + (g - k[2][e]) * (1 - ss(0, 45, u))
    return o
_PROF = None
def road_ground(x, y, h, pads=True):
    """h with the roads laid in: level across the road out to the back of the pavement, then 7 m to get back to the ground"""
    global _PROF
    if _PROF is None: _PROF = _profiles()
    out = h.copy(); used = np.zeros(h.shape)                     # used = how much of a point already belongs to a main road, side roads give way to it
    for key in ("through", MAIN, REAR, SIDE):
        line, q, c = _PROF[key]; P = np.array(line); m = (x > P[:, 0].min() - 18) & (x < P[:, 0].max() + 18) & (y > P[:, 1].min() - 18) & (y < P[:, 1].max() + 18)
        if not m.any(): continue
        d, s = dist(line, x[m], y[m]); W = edge(HOME if key == "through" else key)["back"]; k = 1 - ss(W, W + 7, d); hz = np.interp(s, q, c)
        if key == "through":                                     # Mill Road gives way to Main Street
            dm = dist(ROADS[MAIN]["line"], x[m], y[m])[0]; k = k * ss(edge(MAIN)["back"], edge(MAIN)["back"] + 7, dm)
        if key == SIDE: k = k * (1 - used[m])
        out[m] = out[m] * (1 - k) + hz * k; used[m] = np.maximum(used[m], k)
    return out
# ---- creek, pond and their cuts: owner CREEK
FALLS = [(205, .22), (263, .20), (277, .24), (291, .26), (303, .24), (315, .42), (452, .22), (541, .18), (604, .22)]     # (metres along CREEK, drop): little rock steps
POOLS = [30, 134, 214, 397, 470, 512, 575, 640]                                 # deep, slow, wide places
_WS = np.array([0, 90, 134, 160, 176, 214, 234, 261, 322, 345, 365, 390, 420, 447, 480, 512, 530, 570, 622, 740], float)
_WH = np.array([-3.6, -4.0, -4.15, -4.3, -4.4, -4.95, -5.1, -5.35, -6.75, -6.95, -7.1, -7.2, -7.35, -7.7, -8.0, -8.07, -8.12, -8.33, -8.62, -9.05])
def _water_s(s):
    """creek surface along the course: gentle slope plus the steps of FALLS (each about a metre long)"""
    s = np.asarray(s, float); g = _WH.copy()
    for f, d in FALLS: g = g + d * (_WS > f)                                    # take the steps out, put them back as short ramps
    h = np.interp(s, _WS, g)
    for f, d in FALLS: h = h - d * np.clip((s - f) / 1.0 + .5, 0, 1)
    return h
def creek_uv(x, y):
    """(across, along): signed distance from the middle of the creek, + = left bank looking downstream, and metres along it"""
    d, s = dist(CREEK, x, y); P, cs = _along(CREEK); i = np.clip(np.searchsorted(cs, s, "right") - 1, 0, len(cs) - 2); D = np.diff(P, axis=0)[i]; return d * np.where(D[..., 0] * (np.asarray(y) - P[i][..., 1]) - D[..., 1] * (np.asarray(x) - P[i][..., 0]) >= 0, 1., -1.), s
def _bend():                                                                    # curvature of the creek along its length, + = bends to the left
    P, cs = _along(CREEK); q = np.arange(0, cs[-1], 2.); X, Y = np.interp(q, cs, P[:, 0]), np.interp(q, cs, P[:, 1]); a = np.unwrap(np.arctan2(np.gradient(Y), np.gradient(X))); return q, np.convolve(np.pad(np.gradient(a) / 2., 3, "edge"), np.ones(7) / 7, "valid")
_BS, _BK = _bend()
def _bump(s, L, w): return sum(np.exp(-((np.asarray(s, float) - q) / w) ** 2) for q in L)
def creek_hw(s): return np.clip(1.6 + .42 * np.sin(s * .05) + .28 * np.sin(s * .13 + 1) - .55 * _bump(s, [f for f, _ in FALLS], 3.) + .75 * _bump(s, POOLS, 6.), .85, 3.1)     # half width of the water
def creek_depth(s): return np.clip(.24 + .06 * np.sin(s * .31) + .42 * _bump(s, POOLS, 5.) + .16 * _bump(s, [f + 3 for f, _ in FALLS], 2.) - .10 * _bump(s, [f - 1.5 for f, _ in FALLS], 2.), .10, .85)
def creek_bank(s, side): return np.clip(5.2 + 42 * np.interp(s, _BS, _BK) * side, 2.0, 8.0)     # how far the bank takes to climb: steep outside a bend, a shallow beach inside. side +1 left, -1 right
def WATER(x, y):
    """height of the creek surface at the nearest point of the creek"""
    return _water_s(dist(CREEK, x, y)[1])
OUTLET = smooth([(-215.5, 149.5), (-221, 145), (-228, 139.5), (-237, 131), (-243, 122), (-247.5, 113)], 2., .01)      # from the pond over the old mill weir (5 m along) down to the creek, about 1.5 m wide
POND_Z = -2.9
def outlet_water(s): return np.interp(s, [0, 5, 5.6, 48], [POND_Z, POND_Z, POND_Z - .62, -4.02])
def pond_e(x, y):
    """1 on the shore line of the pond, less inside. An uneven ellipse"""
    ex, ey = (np.asarray(x, float) - POND["c"][0]) / POND["r"][0], (np.asarray(y, float) - POND["c"][1]) / POND["r"][1]; t = np.arctan2(ey, ex); return np.hypot(ex, ey) / (1 + .07 * np.sin(2 * t + 1) + .05 * np.sin(3 * t + .4) + .025 * np.sin(7 * t))
def creek_cut(x, y, h):
    """h with the creek, the pond outlet and the pond dug in"""
    near = dist(_CREEK, x, y)[0] < 16
    if near.any():
        X, Y, q = x[near], y[near], h[near]; u, s = creek_uv(X, Y); d = np.abs(u); wl = _water_s(s); hw, D = creek_hw(s), creek_depth(s); t = ss(2.4, 7., dist(PATH, X, Y)[0]); B = 1.7 + (creek_bank(s, np.sign(u)) - 1.7) * t      # steep and close at the two bridges
        bank = wl - D + (D + .05) * ss(hw * .35, hw + .5, d) + np.maximum(q - wl - .05, 0) * ss(hw + .3, hw + B, d); h = h.copy(); h[near] = np.where(d < hw + B, np.minimum(q, bank), q)
    d, s = dist(OUTLET, x, y); wl = outlet_water(s); h = np.where(d < 4.5, np.minimum(h, wl - .2 + .25 * ss(.25, 1.1, d) + np.maximum(h - wl - .05, 0) * ss(.9, 4.5, d)), h)
    e = pond_e(x, y); return np.where(e < 1.6, np.minimum(h, POND_Z - 1.2 + 1.25 * ss(.55, 1.02, e) + np.maximum(h - POND_Z, 0) * ss(1.0, 1.6, e)), h)
def creek_band(x, y):
    """metres inside the strip whose ground CREEK makes (path, banks, pond shore): > 0 inside, < 0 outside. WORLD's ground dives under it there"""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); b = np.maximum.reduce([5 - dist(PATH, x, y)[0], 11 - dist(CREEK, x, y)[0], 6 - dist(OUTLET, x, y)[0], (1.7 - pond_e(x, y)) * 16]); return np.minimum(np.minimum(b, -31 - x), np.where((x > -110) & (np.abs(y - 45) < 45), y - 54.5, 99.))
def _path_prof():
    P, cs = _along(PATH); q = np.linspace(0, cs[-1], 400); c = base(np.interp(q, cs, P[:, 0]), np.interp(q, cs, P[:, 1])); return q, np.convolve(np.pad(c, 4, "edge"), np.ones(9) / 9, "valid")
def _bridges():
    P, C = np.array(PATH), np.array(CREEK); q, c = _path_prof(); cs = _along(PATH)[1]; o = []
    for i in range(len(P) - 1):
        r, v, w = P[i + 1] - P[i], C[1:] - C[:-1], C[:-1] - P[i]; k = r[0] * v[:, 1] - r[1] * v[:, 0]; k = np.where(np.abs(k) < 1e-9, 1e-9, k); a, b = (w[:, 0] * v[:, 1] - w[:, 1] * v[:, 0]) / k, (w[:, 0] * r[1] - w[:, 1] * r[0]) / k
        for j in np.where((a >= 0) & (a < 1) & (b >= 0) & (b < 1))[0]:
            X = P[i] + a[j] * r; s = float(cs[i] + a[j] * np.hypot(*r)); sc = float(dist(CREEK, *X)[1]); an = math.acos(min(1, abs(float(r @ v[j])) / np.hypot(*r) / np.hypot(*v[j]))); o.append(dict(name="stone" if not o else "wood", c=(round(float(X[0]), 2), round(float(X[1]), 2)), heading=math.atan2(r[1], r[0]), s=s, z=round(float(np.interp(s, q, c)), 2), water=round(float(_water_s(sc)), 2), span=round(2 * (float(creek_hw(sc)) + 1.7) / math.sin(an) + .8, 2)))
    return o
def z(x, y):
    """final ground height, see _z. Large arrays are split over a few threads"""
    if np.isscalar(x) and np.isscalar(y): return _z(x, y)
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float))
    if x.size < 100000: return _z(x, y)
    from concurrent.futures import ThreadPoolExecutor
    f, g = x.ravel(), y.ravel(); c = list(range(0, f.size, 50000)); _z(0., 0.)
    with ThreadPoolExecutor(6) as e: return np.concatenate(list(e.map(lambda i: _z(f[i:i + 50000], g[i:i + 50000]), c))).reshape(x.shape)
def _z(x, y):
    """final ground. Roads sit in it: crown at z, kerb top = verge = z of the verge, 0.11 above the gutter (WORLD models that)"""
    sc = np.isscalar(x) and np.isscalar(y); x, y = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))); h = base(x, y)
    h = road_ground(x, y, h)
    m = dist(_PATH, x, y)[0] < 9
    if m.any(): d, s = dist(PATH, x[m], y[m]); q, c = _path_prof(); k = 1 - ss(1.1, 4.5, d); h = h.copy(); h[m] = h[m] * (1 - k) + np.interp(s, q, c) * k
    h = creek_cut(x, y, h)
    return float(h[0]) if sc else h
BRIDGES = _bridges()       # [stone, wood]: dict(c=(x, y), heading of the path, s along PATH, z = path height at both ends = deck, water, span = where the path surface ends and the deck starts, centred on c)
def crown(x, y):
    """how far the road surface lies under the kerb top at (x, y): 0 off the road and in its middle, .115 in the gutter"""
    x, y = np.broadcast_arrays(np.atleast_1d(np.asarray(x, float)), np.atleast_1d(np.asarray(y, float))); o = np.full(x.shape, -1.)
    for r in ROADS.values(): o = np.maximum(o, 1 - dist(r["line"], x, y)[0] / (r["w"] / 2))
    return np.where(o > 0, .115 * (1 - np.clip(o, 0, 1)) ** 1.7, 0.)
def surface(x, y):
    """what a foot or a tyre stands on: z, minus the crown of the road"""
    v = z(x, y) - crown(x, y); return float(v[0]) if np.isscalar(x) and np.isscalar(y) else v
def zone(x, y):
    """whose ground it is: YARD HOUSE STREET TOWN CREEK WORLD(far)"""
    if -8.2 <= x <= 8.2 and 0 <= y <= 17.2: return "YARD"
    if -8.2 <= x <= 8.2 and -16.9 <= y < 0: return "HOUSE"
    if y < -205 and -30 < x < 350: return "TOWN"
    if x < -98 or (y > 80 and x < -60) or (y < -205 and x <= -30): return "CREEK"
    if -98 <= x <= 330 and -205 <= y <= 95: return "STREET"
    return "WORLD"
if __name__ == "__main__":
    import sys
    L = length(LOOP); print("loop", round(L), "m =", round(L / 1609.34, 2), "miles, walk", round(L / 1.45 / 60), "min, run", round(L / 4.2 / 60), "min"); P = np.array(LOOP); hz = np.array([z(*p) for p in LOOP]); print("heights along loop", np.round(hz, 1).tolist())
    g = np.linspace(0, 1, 1200); cs = np.concatenate([[0], np.cumsum(np.hypot(*np.diff(P, axis=0).T))]); qx, qy = np.interp(g * cs[-1], cs, P[:, 0]), np.interp(g * cs[-1], cs, P[:, 1]); zz = z(qx, qy); sl = np.abs(np.diff(zz)) / (cs[-1] / 1199); print("steepest on the loop %.2f at" % sl.max(), qx[sl.argmax()].round(), qy[sl.argmax()].round(), "| water above path anywhere:", bool((zz < WATER(qx, qy) - .0).any() and (dist(CREEK, qx, qy)[0] < 2).any()))
    d = dist(CREEK, qx, qy)[0]; i = np.where(d < 3)[0]; print("creek crossings near", sorted({(int(qx[k] // 5 * 5), int(qy[k] // 5 * 5)) for k in i}))
    try:
        from PIL import Image, ImageDraw
        X, Y = np.meshgrid(np.arange(-360, 420, 1.), np.arange(260, -420, -1.)); H = z(X, Y); gx, gy = np.gradient(H); sh = np.clip(.62 + (gx * 1.0 + gy * -.8) * 2.2, .2, 1); t = ss(-9, 12, H)[..., None]; c = (np.array([88, 120, 70]) * (1 - t) + np.array([190, 175, 130]) * t) * sh[..., None]
        for r in ROADS.values(): d = dist(r["line"], X, Y)[0]; c[(d < r["w"] / 2 + r["verge"] + r["walk"]) & (d > r["w"] / 2 + r["verge"])] = (205, 200, 190)
        for r in ROADS.values(): c[dist(r["line"], X, Y)[0] < r["w"] / 2] = (90, 90, 95)
        c[dist(PATH, X, Y)[0] < 1.2] = (225, 200, 150); c[(dist(CREEK, X, Y)[0] < 5) & (H < WATER(X, Y))] = (70, 130, 170); c[pond_e(X, Y) < 1] = (70, 130, 170); c[dist(OUTLET, X, Y)[0] < .8] = (70, 130, 170)
        im = Image.fromarray(np.clip(c, 0, 255).astype("uint8")).resize((1560, 1360)); D = ImageDraw.Draw(im); q = lambda x, y: ((x + 360) * 2, (260 - y) * 2)
        D.line([q(*p) for p in LOOP], fill=(230, 40, 40), width=3); D.rectangle([*q(-8.2, 17), *q(8.2, -9.4)], outline="white", width=3); D.rectangle([*q(SQUARE["x"][0], SQUARE["y"][1]), *q(SQUARE["x"][1], SQUARE["y"][0])], outline="yellow", width=2)
        for n, (x, s) in SHOPS.items(): D.text(q(x, -262 if s == "N" else -292), n, fill="white")
        for n, p in dict(HOME=(-20, 30), TOWN=(130, -210), CREEK=(-330, -60), POND=(-215, 185), MILL_ROAD=(292, -100)).items(): D.text(q(*p), n, fill="white")
        im.save(sys.argv[1] if len(sys.argv) > 1 else "plan.png")
    except ImportError: pass
