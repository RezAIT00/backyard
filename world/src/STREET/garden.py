"""drives, paths, and everything that stands in the gardens"""
import sys, math, numpy as np; sys.path.insert(0, r"C:/Backyard/world")
import plan, lots
from mb import *
from parts import tone, rail, post
import kits, boards, zlib, json, os, random
def strip(m, line, w, mat, col=(1, 1, 1), dz=.02, step=.45, edge=.05, nx=3, wob=0., ends=None):
    """paved strip that follows the ground, with a small rounded edge. ends = (normal at the start, normal at the end) of a straight one: cut along the steps and along the pavement, else a slanting path sticks out over the pavement with one corner"""
    P = [np.array(line[0], float)]
    for a, b in zip(line, line[1:]): a, b = np.array(a, float), np.array(b, float); n = max(1, math.ceil(np.linalg.norm(b - a) / step)); P += [a + (b - a) * i / n for i in range(1, n + 1)]
    P = np.array(P); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); nr = np.stack([t[:, 1], -t[:, 0]], 1); s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); off = np.concatenate([[-w / 2 - edge, -w / 2], np.linspace(-w / 2, w / 2, nx + 1)[1:-1], [w / 2, w / 2 + edge]]); dzs = np.array([-.05, dz] + [dz] * (nx - 1) + [dz, -.05])
    k = np.ones(len(off)); X = P[:, None, 0] + nr[:, None, 0] * off + 0; Y = P[:, None, 1] + nr[:, None, 1] * off
    if ends is not None:
        L_ = s[-1]; cut = [-(nr[0] @ np.asarray(q, float)) / (t[0] @ np.asarray(q, float)) * off for q in ends]; go = (cut[0] + np.outer(s / L_, L_ + cut[1] - cut[0])) - s[:, None]; X = X + t[0, 0] * go; Y = Y + t[0, 1] * go
    if wob: j = (fbm(np.stack([X, Y, X * 0], -1).reshape(-1, 3) * 1.3, 2).reshape(X.shape) - .5) * wob * (np.abs(off) > w / 2 - .01); X += nr[:, None, 0] * j * np.sign(off); Y += nr[:, None, 1] * j * np.sign(off)
    Z = plan.z(X.ravel(), Y.ravel()).reshape(X.shape) + dzs; V = np.stack([X, Y, Z], -1); Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3); uv = np.stack([np.broadcast_to(off, X.shape), np.broadcast_to(s[:, None], X.shape)], -1); uv = np.stack([uv[:-1, :-1], uv[:-1, 1:], uv[1:, 1:], uv[1:, :-1]], 2).reshape(-1, 4, 2)
    c = fbm(Q.reshape(-1, 3) * .9, 3, 3).reshape(-1, 4, 1); e = np.abs(uv[..., :1]) / (w / 2); m.quads(Q, mat, np.clip(np.array(col) * (1.08 - .35 * c - .22 * ss(.8, 1.05, e)), 0, 1), uv=uv, out=(0, 0, 1))
def pathends(l, ln):
    """directions square to the house front and square to the pavement at the end of a garden path"""
    a = math.radians(l["rz"]); u = np.array(ln[1], float) - ln[0]; u /= np.linalg.norm(u)
    if abs(-math.sin(a) * u[0] + math.cos(a) * u[1]) < .7: return u, u                # film houses: their plan is turned, the path does not start at its front
    R = plan.ROADS[lots.road(l)]["line"]; x, y = ln[1]; d = lambda u, v: float(plan.dist(R, np.array([u]), np.array([v]))[0][0]); n = np.array([d(x + .3, y) - d(x - .3, y), d(x, y + .3) - d(x, y - .3)]); return np.array([-math.sin(a), math.cos(a)]), n / np.linalg.norm(n)
def ground(HS, MT, put, ids):
    for d in lots.drives():
        if ids and d["id"] not in ids: continue
        p = np.array(d["poly"]); a, b = (p[0] + p[1]) / 2, (p[3] + p[2]) / 2; m = MB(len(d["id"]) + int(abs(p[0][0]))); sf = d["surface"]; u = (b - a) / np.linalg.norm(b - a); r = np.array([u[1], -u[0]])
        if sf == "strips": [strip(m, [a + r * q, b + r * q], .75, "concrete", (.92, .90, .86), .025) for q in (-.78, .78)]
        else: strip(m, [a, b], d["width"], {"asphalt": "asphalt", "concrete": "concrete", "gravel": "gravel", "cobble": "cobble"}[sf], (.95, .94, .92), .02 if sf != "gravel" else .012, wob=.35 if sf == "gravel" else 0)
        put(f"STREET_drive_{d['id']}", m.mesh("drive_" + d["id"], MT), ue_col=1, solo=1)
    for i, q in enumerate(lots.paths()):
        if ids and q["id"] not in ids: continue
        m = MB(i + 77); h = HS.get(q["id"]); ln = np.array(q["line"], float); st = getattr(h, "stepat", None)
        if st: ln[0] = np.array(lots.world(h.l, st[0], st[1] - .5), float)
        mt = ("concrete", "pavebrick", "flag", "concrete")[i % 4]; strip(m, [tuple(ln[0]), tuple(ln[1])], q["width"], mt, (.95, .94, .92), ends=pathends(h.l, ln) if h else None); put(f"STREET_path_{q['id']}", m.mesh("path_" + q["id"], MT), ue_col=1, solo=1)

Z = lambda x, y: float(plan.z(x, y))
class Lot:
    def __init__(q, l, h, put, MT):
        q.l, q.h, q.id = l, h, l["id"]; q.r = random.Random(zlib.crc32(l["id"].encode()) + 5); q.W = l["w"] / 2; q.D = l["d"]; q.fm = bool(l.get("film")); q.y0 = -q.D / 2 if q.fm else 0; q.a = math.radians(l["rz"]); q.put, q.MT = put, MT; q.x0, q.x1 = l["lot"]
    def e(q, x): return lots.edge(q.l, x) + .28
    def w(q, x, y): X, Y = lots.world(q.l, x, y); return float(X), float(Y)
    def M(q, x, y, rz=0., dz=0., tilt=True):
        X, Y = q.w(x, y); return trans(X, Y, Z(X, Y) + dz) @ rotz(q.a + rz)
ONE = {}
def onecoil(me):
    """the hose model holds the same coil twice, the second one stands in the air above the hook: take it out"""
    if me.name not in ONE:
        import bmesh; b = bmesh.new(); b.from_mesh(me); left = set(b.verts); parts = []
        while left:
            q = [left.pop()]; c = [q[0]]
            while q:
                for e in q.pop().link_edges:
                    for w in e.verts:
                        if w in left: left.discard(w); q.append(w); c.append(w)
            parts.append(c)
        top = max(v.co.z for v in b.verts); bad = [c for c in parts if len(c) > 1000 and max(v.co.z for v in c) > top - 1e-4]; assert len(bad) == 1 and len(parts) >= 4, [len(c) for c in parts]; bmesh.ops.delete(b, geom=bad[0], context="VERTS"); n = me.copy(); b.to_mesh(n); b.free(); print("BY hose coil", len(me.vertices), "->", len(n.vertices)); ONE[me.name] = n
    return ONE[me.name]
KIT, PL = {}, []; import real; CRATE = ("plastic_crate_vifpcdyaw", "plastic_crate_vifpccsaw", "plastic_crate_vifpceyaw"); LIE = np.array(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bikelie.json")))["1"])       # the way the bicycle lies on its pedal, bars and wheel
def kit(name, f, MT):
    if name not in KIT:
        m = f()
        if hasattr(m, "txt"): TEXT(m, [(np.eye(4), t, x, y, z, s, c) for t, x, y, z, s, c in m.txt]); m2 = MB(1); m2.merge(m, rotz(math.pi)); TEXT(m2, []); 
        KIT[name] = m.mesh("kit_" + name, MT)
    return KIT[name]
def place(q, name, f, M, col=1):
    if name == "bench": SEATS.append((M, 1))
    q.put(f"STREET_{name}_{len(PL)}", kit(name, f, q.MT), M, ue_col=col); PL.append((name, q.id))
# ---- fences. line in world coordinates, follows the ground
def pts(line, step):
    P = [np.array(p, float) for p in line]; out = []
    for a, b in zip(P, P[1:]): L = np.linalg.norm(b - a); n = max(1, round(L / step)); out += [(a + (b - a) * i / n) for i in range(n)]
    return out + [P[-1]]
def fence(m, line, kind, col, h=None):
    if kind == "board": bc = np.array(col, float); return boards.boards(m, line[0], line[1], h or 1.70, Z, 1 + .55 * (bc / bc.mean() - 1), math.hypot((line[0][0] + line[1][0]) / 2, (line[0][1] + line[1][1]) / 2 + 20) < 38)      # nails only near the film house
    r = m.rng; L = math.dist(line[0], line[1]); a = math.atan2(line[1][1] - line[0][1], line[1][0] - line[0][0]); step = dict(picket=2.35, board=2.4, rail=2.7, iron=2.2, wire=2.8)[kind]; n = max(1, round(L / step)); X = [L * i / n for i in range(n + 1)]; g = lambda s: Z(line[0][0] + math.cos(a) * s, line[0][1] + math.sin(a) * s)
    with m.at(line[0][0], line[0][1], 0, a):
        gz = [g(s) for s in X]
        if kind == "picket":
            H = h or .95
            for s, z in zip(X, gz): post(m, s, 0, z - .25, z + H + .10, col, "box", .095); m.lathe([(.07, 0), (.075, .02), (.05, .03), (.045, .06), (.03, .085), (0, .095)], "smooth", col, 10, s, 0, z + H + .10)
            for s0, s1, z0, z1 in zip(X, X[1:], gz, gz[1:]):
                [m.beam((s0 + .04, .03, z0 + q), (s1 - .04, .03, z1 + q), .032, .075, "smooth", tone(col, .96)) for q in (.24, H - .22)]; k = max(3, round((s1 - s0 - .1) / .118)); sag = m.style_ if hasattr(m, "style_") else 0
                for i in range(k):
                    t = (i + .5) / k; s = s0 + .05 + (s1 - s0 - .1) * t; z = z0 + (z1 - z0) * t; j = r.uniform(-.004, .004); w = .036; top = z + H - .02 + j - sag * .10 * math.sin(t * math.pi); c = tone(col, r.uniform(.93, 1.02)); lean = r.uniform(-.006, .006); y0, y1 = -.006, .013; b = z + .055
                    P = np.array([(s - w, b), (s + w, b), (s + w + lean, top - .05), (s + lean, top), (s - w + lean, top - .05)]); f = lambda y: np.stack([P[:, 0], P[:, 0] * 0 + y, P[:, 1]], 1); u = r.uniform(0, 5); uv = np.stack([P[:, 1] + u, P[:, 0] + u], 1); m.poly(f(y0), "smooth", c, out=(0, -1, 0), uv=uv); m.poly(f(y1), "smooth", c, out=(0, 1, 0), uv=uv); Q = np.roll(P, -1, 0); m.quads(np.stack([f(y0), np.stack([Q[:, 0], Q[:, 0] * 0 + y0, Q[:, 1]], 1), np.stack([Q[:, 0], Q[:, 0] * 0 + y1, Q[:, 1]], 1), f(y1)], 1), "smooth", tone(c, .95), out=np.stack([Q[:, 1] - P[:, 1], P[:, 0] * 0, P[:, 0] - Q[:, 0]], 1))
        elif kind == "rail":
            for s, z in zip(X, gz): m.bx(s - .065, s + .065, -.055, .055, z - .3, z + 1.08, "rawwood", tone(col, r.uniform(.85, 1.05)), .018)
            for s0, s1, z0, z1 in zip(X, X[1:], gz, gz[1:]): [m.beam((s0 - .08, r.uniform(-.02, .02), z0 + q + r.uniform(-.02, .02)), (s1 + .08, r.uniform(-.02, .02), z1 + q + r.uniform(-.02, .02)), .05, .115, "rawwood", tone(col, r.uniform(.8, 1.1)), bev=.016) for q in (.32, .66, .98)]
        elif kind == "iron":
            H = h or 1.05; c = (.30, .30, .31)
            for s, z in zip(X, gz): m.bx(s - .028, s + .028, -.028, .028, z - .3, z + H + .10, "iron", c, .004); m.lathe([(.03, 0), (.045, .03), (.03, .07), (.012, .09), (0, .14)], "iron", c, 10, s, 0, z + H + .10)
            for s0, s1, z0, z1 in zip(X, X[1:], gz, gz[1:]):
                [m.beam((s0, 0, z0 + q), (s1, 0, z1 + q), .012, .034, "iron", c) for q in (.12, H - .16)]; k = round((s1 - s0) / .125)
                for i in range(1, k): t = i / k; s = s0 + (s1 - s0) * t; z = z0 + (z1 - z0) * t; m.cyl(s, 0, z + .06, z + H, .0075, "iron", c, 6); m.lathe([(.0075, 0), (.019, .025), (.010, .055), (0, .10)], "iron", c, 6, s, 0, z + H - .01)
        elif kind == "wire":
            for s, z in zip(X, gz): m.cyl(s, 0, z - .3, z + 1.22, .024, "galv", (.62, .63, .62), 8); m.lathe([(.028, 0), (.03, .02), (.0, .035)], "galv", (.6, .6, .6), 8, s, 0, z + 1.21)
            for s0, s1, z0, z1 in zip(X, X[1:], gz, gz[1:]):
                m.tube([(s0, 0, z0 + 1.19), (s1, 0, z1 + 1.19)], .019, "galv", (.62, .63, .62), 7); k = round((s1 - s0) / .075)
                for sg in (1, -1): A0 = np.arange(-16, k) * .075 if sg > 0 else np.arange(0, k + 16) * .075; [m.beam((s0 + max(0, x) if sg > 0 else s0 + min(s1 - s0, x), .0, z0 + .05 + (max(0, -x) if sg > 0 else max(0, x - (s1 - s0)))), (s0 + min(s1 - s0, x + 1.15) if sg > 0 else s0 + max(0, x - 1.15), 0, z0 + .05 + min(1.15, (s1 - s0 - x) if sg > 0 else x)), .0032, .0032, "galv", (.55, .56, .55), bev=0) for x in A0 if (x < s1 - s0 if sg > 0 else x > 0)]
def gate(m, q, x, w, kind, col, y, ang):
    """garden gate that the player can swing (world/doors/STREET.json): hinge at x, w wide, built closed"""
    X, Y = q.w(x, y); z = Z(X, Y); s = MB(9); s.bx(0, .06, -.02, .02, .06, .98, "smooth", col, .005); s.bx(w - .06, w, -.02, .02, .06, .98, "smooth", col, .005); [s.bx(.06, w - .06, .0, .03, z_, z_ + .07, "smooth", col, .004) for z_ in (.18, .72)]; s.beam((.07, .015, .22), (w - .07, .015, .74), .025, .06, "smooth", col); n = round((w - .1) / .115)
    [s.bx(.05 + (w - .1) * (i + .5) / n - .033, .05 + (w - .1) * (i + .5) / n + .033, -.022, -.002, .06, .93 - .07 * math.sin((i + .5) / n * math.pi), "smooth", tone(col, s.rng.uniform(.94, 1.02)), .003) for i in range(n)]; [s.bx(-.05, .20, -.028, -.022, z_, z_ + .03, "iron", (.035, .033, .031), .001) for z_ in (.20, .74)]
    s.bx(w - .10, w + .02, .02, .034, .80, .83, "iron", (.030, .029, .028), .002); s.lathe([(0, 0), (.014, .004), (.018, .016), (.012, .028), (0, .031)], "iron", (.030, .029, .028), 12, w - .045, -.022, .815, axis="-y")
    n = f"STREET_{q.id}_gate"; q.put(n, s.mesh(f"gate_{q.id}", q.MT), trans(X, Y, z) @ rotz(q.a), ue_col=1, solo=1); GATES.append(dict(id=n, hinge=[round(v, 3) for v in (X, Y, z + .06)], open=round(math.degrees(ang)), parts=[n], kind="gate", weight=.6, start=round(math.degrees(ang) * .92) if ang > 1.6 else 0))
GATES, READ = [], []
BELL = ["You ring. Nobody comes.", "You ring. A dog barks twice, then thinks better of it.", "The bell works. The house stays quiet.", "Somewhere inside a radio is playing. Nobody answers.", "You ring. A curtain upstairs moves, or it does not.", "No answer. There is a smell of toast.", "You ring. A clock ticks behind the door.", "A note on the door frame: back at six.", "You ring. A child shouts that somebody is at the door. Nobody opens.", "No answer. The kettle inside clicks off."]
def interact(HS):
    """doorbells, benches, the sale sign -> world/interact/STREET.json; gates -> world/doors/STREET.json"""
    T = []; nb = 0
    for id, h in HS.items():
        l = lots.L[id]; M = trans(l["x"], l["y"], h.z0) @ rotz(math.radians(l["rz"]))
        for i, p in enumerate(getattr(h, "bells", [])[:2]):
            w = M @ np.array(p); t = "The shop has been shut for a long time." if l["kind"] == "store" else "A list of times for the choir and the jumble sale. The door is locked." if l["kind"] == "hall" else "Mind the wet paint." if l.get("reno") else BELL[(nb := nb + 1) * 3 % len(BELL)]; T.append(dict(id=f"STREET_bell_{id}_{i}", type="read", at=[round(float(v), 2) for v in w[:3]], text=t, reach=1.7, **(dict(prompt="Ring", sound="/Game/SOUND/Doors/S_bell_01") if l["kind"] not in ("store", "hall") and not l.get("reno") else dict(prompt="Look"))))
    for i, (M, w) in enumerate(SEATS):
        for j, x in enumerate((-.42, .42) if w else (0,)): e = M @ np.array([x, .0, 1.19, 1]); s = M @ np.array([x, -.75, 0, 1]); d = M[:3, :3] @ np.array([0, -1, 0]); T.append(dict(id=f"STREET_seat{i}_{j}", type="sit", eye=[round(float(v), 2) for v in e[:3]], yaw=round(math.degrees(math.atan2(d[1], d[0]))), pitch=-3, stand=[round(float(v), 2) for v in s[:2]]))
    os.makedirs(plan_root + "/interact", exist_ok=True); json.dump({"things": T}, open(plan_root + "/interact/STREET.json", "w"), indent=0); json.dump({"doors": GATES}, open(plan_root + "/doors/STREET.json", "w"), indent=0); print("BY things to do", len(T), "gates", len(GATES))
plan_root = "C:/Backyard/world"; SEATS = []
def bed(m, q, x0, x1, y0, y1, r, free=False):
    """planting bed with bark mulch, slightly raised, wavy front edge. y1 = at the wall"""
    n = max(3, round((x1 - x0) / .3)); xs = np.linspace(x0, x1, n + 1); wv = .10 * np.sin(xs * 2.1 + r.uniform(0, 6)) + .06 * np.sin(xs * 5 + r.uniform(0, 6)); e = np.minimum(xs - x0, x1 - xs); wv += .35 * np.clip(1 - e / .5, 0, 1) ** 2; T = np.linspace(0, 1, 6); V = np.zeros((6, n + 1, 3))
    for i, t in enumerate(T): Y = y1 + (y0 + wv - y1) * t; X, W_ = lots.world(q.l, xs, Y); V[i, :, 0], V[i, :, 1] = X, W_; V[i, :, 2] = plan.z(X, W_) + (np.where(np.minimum(np.arange(n + 1), n - np.arange(n + 1)) < 1, -.03, .055 - .03 * t) if i < 5 and not (free and i == 0) else -.03) + (0 if i == 5 else .015 * (fbm(np.stack([X * 4, W_ * 4, X * 0], 1), 2) - .5))
    Q = np.stack([V[:-1, :-1], V[:-1, 1:], V[1:, 1:], V[1:, :-1]], 2).reshape(-1, 4, 3); m.quads(Q, "mulch", (1, 1, 1), uv=Q[..., :2], out=(0, 0, 1))
    return [tuple(round(float(v), 2) for v in p[:2]) for p in list(V[0]) + list(V[4][::-1])]
def yard(q, FL):
    l, h, r = q.l, q.h, q.r; id = q.id; fk = l["fence"]; m = MB(zlib.crc32(id.encode()) % 9999); m.style_ = r.choice((0, 1)); W, D = q.W, q.D; p = l["path"]; dr = l["drive"]; col = l.get("fcol") or (r.choice([(.80, .79, .75), (.78, .77, .72), (.62, .62, .58)]) if fk == "picket" else (.62, .54, .44)); x0, x1 = q.x0 + .15, q.x1 - .15
    if q.fm or l["kind"] in ("store", "hall", "playground"): fk = ""
    st = getattr(h, "stepat", None) if h else None; px = st[0] if st else p
    if fk and l["id"][0] not in "D":
        gaps = sorted([(px - .72, px + .72)] + ([(dr[0] - dr[1] / 2 - .25, dr[0] + dr[1] / 2 + .25)] if dr else [])); s = [x0]; [s.extend(g) for g in gaps]; s.append(x1); front = [(a, b) for a, b in zip(s[::2], s[1::2]) if b - a > .7]
        for a, b in front:
            if fk == "hedge": FL["hedge"].append(dict(line=[q.w(a + .1, q.e(a) + .35), q.w(b - .1, q.e(b) + .35)], h=round(r.uniform(1.0, 1.25), 2)))
            elif fk == "board": fence(m, (q.w(a, q.e(a)), q.w(b, q.e(b))), "picket", (.62, .56, .47), 1.0)
            else: fence(m, (q.w(a, q.e(a)), q.w(b, q.e(b))), fk, col)
        if fk == "picket": gate(m, q, px - .68, 1.30, fk, col, q.e(px), 1.75 if r.random() < .5 else 1.5)
        for x in (x0, x1):
            if fk == "hedge": FL["hedge"].append(dict(line=[q.w(x, q.e(x) + .5), q.w(x, D * .25)], h=1.15)) if x == x0 or r.random() < .5 else None
            else: fence(m, (q.w(x, q.e(x)), q.w(x, D * .30)), "picket" if fk == "board" else fk, (.62, .56, .47) if fk == "board" else col, 1.0 if fk == "board" else None)
    if not q.fm and l["kind"] not in ("store", "hall", "playground"):        # side fences: from the house to the edge of the lot, shut off the back garden on most lots
        bc = r.choice([(.62, .52, .40), (.55, .50, .44), (.70, .60, .46), (.48, .45, .42)]); by = D * .30
        for sg in (-1, 1):
            xl = x0 if sg < 0 else x1; dn = dr and (dr[0] > 0) == (sg > 0); g = (dr[0] - sg * (dr[1] / 2 + .15)) if dn else None; a = sg * (W + .03)
            if dn and dr[2] > by: a = dr[0] + sg * (dr[1] / 2 + .2)              # the drive runs on beside the house: only behind it
            if l["kind"] in ("ranch", "ranch_brick") and dn: a = sg * (W + 3.62)
            if abs(xl - a) < .6 or (xl - a) * sg < 0: continue
            k = "wire" if r.random() < .22 else "board"; A, B = (a, xl) if sg > 0 else (xl, a); fence(m, (q.w(A, by), q.w(B, by)), k, bc); fence(m, (q.w(xl, by), q.w(xl, min(l["back"], D + 9))), k, bc)
    if m.q or m.t: q.put(f"STREET_{id}_fence", m.mesh(f"fence_{id}", q.MT), None, ue_col=1, solo=1)
BC = [(.06, .10, .075), (.05, .07, .12), (.13, .13, .13), (.105, .072, .052)]; LC = [None, (.085, .120, .185), (.30, .235, .075), (.050, .115, .068)]
FLAGS = [((.10, .24, .40), (.78, .74, .62)), ((.62, .22, .10), (.82, .62, .20), (.35, .42, .20)), ((.72, .70, .64), (.20, .38, .36), (.72, .70, .64)), ((.60, .16, .20), (.78, .76, .70), (.15, .24, .40))]
def things(q, FL):
    l, h, r, MT = q.l, q.h, q.r, q.MT; id = q.id; W, D = q.W, q.D; dr = l["drive"]; k = l["kind"]; P = lambda n, f, x, y, rz=0., dz=0., col=1: place(q, n, f, q.M(x, y, rz, dz), col)
    st = getattr(h, "stepat", None); px = st[0] if st else l["path"]; s = 1 if dr and dr[0] > 0 else -1
    if q.fm or k in ("playground",): return
    e = lots.edge(l, px)
    if k not in ("store", "hall"):                                           # letterbox at the pavement, beside the drive or path
        i = r.randrange(5); c, kd, wd = [((.10, .11, .12), 0, (.62, .54, .42)), ((.62, .63, .62), 0, (.55, .48, .40)), ((.78, .77, .72), 2, (.78, .77, .72)), ((.11, .20, .15), 1, (.70, .69, .64)), ((.32, .07, .06), 2, (.20, .22, .22))][i]; mx = px + 1.15 * (1 if l["path"] <= 0 else -1); ex = lots.edge(l, mx, "verge_end"); P(f"mailbox{i}", lambda: kits.mailbox(c, kd, i, wd), mx, e + .22 if l["fence"] in ("", "hedge") else e + .10, r.uniform(-.05, .05))
        n = r.choice((2, 2, 3)); bx = s * (W + .55); by = r.uniform(1.6, 3.0)
        if k in ("ranch", "ranch_brick", "split"): bx, by = dr[0] + (dr[1] / 2 + .45) * (1 if k != "split" else s), -.45 if k != "split" else -.9
        out = id in ("N6", "S4", "N9", "E3", "S11")                          # bin day: some already stand at the kerb
        for j in range(n):
            c = r.randrange(4); lc = r.randrange(4); y = by + j * .72
            if out and j < 2: P(f"bin{c}{lc}", lambda: kits.bin_(BC[c], LC[lc], s=c * 4 + lc), dr[0] - s * (dr[1] / 2 + .45 + j * .7), e + .45, r.uniform(-.25, .25))
            elif k in ("ranch", "ranch_brick", "split"): P(f"bin{c}{lc}", lambda: kits.bin_(BC[c], LC[lc], s=c * 4 + lc), bx + (j * .66) * (1 if bx > 0 else -1), by, r.uniform(-.12, .12))
            else: P(f"bin{c}{lc}", lambda: kits.bin_(BC[c], LC[lc], s=c * 4 + lc), bx, y, s * math.pi / 2 + r.uniform(-.15, .15))
        if r.random() < .5:                                                    # crate with old newspapers, scanned; not where the rubbish bags lie
            j = r.randrange(3); M_ = q.M(bx if not out else dr[0] - s * (dr[1] / 2 + 1.9), by - .72 if not out else e + .5, r.uniform(-.4, .4))
            if "bag" not in EX2.get(id, ""): import bring; [q.put(f"STREET_crate{j}_{id}_{i_}", me, M_, ue_col=2) for i_, me in enumerate(bring.get(f"ms:{CRATE[j]}_mid"))]; place(q, f"news{j}", lambda: real.news(4 + j), M_, 0)
    for sp in h.spots:                                                       # porch furniture, away from the steps
        (a, b, yf, y), zf, sx = sp; dep = y - yf
        if dep < 1.2: continue
        free = [(a + .45, min(b, sx - 1.05)), (max(a, sx + 1.05), b - .45)] if sx is not None else [(a + .5, b - .5)]; free = [f for f in free if f[1] - f[0] > .85]; free.sort(key=lambda f: f[0] - f[1]); z = zf - 0 + h.z0
        def pp(n, f, x, yy, rz=0., dz=0., col=1): X, Y = q.w(x, yy); place(q, n, f, trans(X, Y, z + dz) @ rotz(q.a + rz), col)
        for fi, (u, v) in enumerate(free[:2]):
            c = (u + v) / 2; j = r.randrange(5)
            if fi == 0 and v - u > 2.0 and dep > 1.9 and j < 2: pp("swing", lambda: kits.porch_swing((.78, .77, .73), 2.2), c, y - .75)
            elif fi == 0:
                cc = r.randrange(4); f = lambda: kits.adirondack([(.42, .32, .22), (.74, .73, .69), (.12, .24, .26), (.45, .12, .08)][cc], cc); pp(f"chair{cc}", f, c - .62 if v - u > 1.9 else c, y - .72, r.uniform(-.25, .1)); (pp(f"chair{cc}", f, c + .62, y - .72, r.uniform(-.1, .25)), pp("ptable", kits.table, c, y - .85)) if v - u > 1.9 else None
            else: pp("planterpot", lambda: kits.pot(.19, .34), c, y - .4); FL["pot"].append((*q.w(c, y - .4), z + .30))
        if r.random() < .55: i = r.randrange(3); pc = [(.50, .27, .18), (.62, .60, .55), (.16, .22, .26)][i]; [(pp(f"pot{i}", lambda: kits.pot(.16, .28, pc), x, yf + .32), FL["pot"].append((*q.w(x, yf + .32), z + .25))) for x in (sx - .82, sx + .82) if a + .2 < x < b - .2] if sx is not None else None
        if r.random() < .30: pp("parcel", kits.boxes, (sx or 0) + .55, y - .35, r.uniform(-.3, .3))
        if r.random() < .28 and id != "N6": j = r.randrange(4); X, Y = q.w(a + .3, yf - .08); place(q, f"pflag{j}", lambda: kits.porch_flag(FLAGS[j]), trans(X, Y, z + 1.65) @ rotz(q.a + r.uniform(-.3, .3)), 0)
    g = r.random; side = -s; gx = side * (W + 1.0)
    if k in ("store", "hall"): 
        if k == "hall": P("bench", kits.bench, 3.2, -2.6); P("bench", kits.bench, -3.2, -2.6)
        return
    ex = {"N6": "hoop", "N7": "wood", "S4": "hoop", "N9": "swing", "S2": "barrow", "N1": "bird", "S5": "bird", "S6": "bath", "N12": "tramp", "S9": "hoop", "S13": "barrow", "E1": "wood", "E3": "bird", "N13": "swing", "S8": "raised", "N11": "raised", "S12": "tramp", "K1": "wood", "E4": "bath", "E2": "flag", "N3": "flag", "N10": "hoop", "S3": "sale", "E7": "sale", "D1": "hoop", "D3": "line", "D5": "line", "C0": "line", "K2": "raised", "X2": "wood"}.get(id)
    fy = lots.edge(l, -s * 4) * .5
    if ex == "hoop": P("hoop", kits.hoop, dr[0] + s * (dr[1] / 2 + .35), -1.2 if k not in ("split",) else -2.2, -s * math.pi / 2 * .0); P("bball", kits.ball, dr[0] - s * .5, -3.1)
    if ex == "wood": P("firewood", kits.firewood, -s * (W + .55), D * .42 + 1.6 * 0 - .6, -s * math.pi / 2)
    if ex == "swing": P("swings", kits.swingset, -s * (W * .55 + 2.0), fy - .2, .25)
    if ex == "barrow": P("barrow", kits.barrow, -s * 3.4, fy, 1.1)
    if ex == "bird": P("birdhouse", kits.birdhouse, -s * (W + .9), fy * .8, .3)
    if ex == "bath": P("birdbath", kits.birdbath, -s * 3.3, fy)
    if ex == "tramp": P("tramp", kits.trampoline, -s * (W + 2.6) if abs(q.x0 if s > 0 else q.x1) - W > 4.4 else -s * (W - 1.7), D * .30 - 2.4 if abs(q.x0 if s > 0 else q.x1) - W > 4.4 else fy * .9)
    if ex == "raised": [P("raised", kits.planterbox, -s * (W * .5 + t * 2.3), fy, .02) for t in (0, 1)]; [FL["veg"].append(q.w(-s * (W * .5 + t * 2.3) + a, fy + b)) for t in (0, 1) for a in np.arange(-.7, .8, .28) for b in (-.22, .2)]
    if ex == "flag": j = r.randrange(4); P(f"gflag{j}", lambda: kits.flag(FLAGS[j]), px + .95, e + 1.0, .2, col=0)
    if ex == "sale": P("sale", kits.sale, -s * 3.6, lots.edge(l, -s * 3.6) + 1.2, .12)
    if ex == "line": P("cloth", kits.clothesline, side * 2.0, D + 5.0, .1)
    if g() < .35 and ex != "raised": P("kettle", kits.kettle, -s * (W + 1.1), D * .30 - .9)
    if id in ("N5", "S11", "N9", "E2"): P(f"kball", lambda: kits.ball(.10, (.08, .22, .45)), px - 1.8, fy * .7)
def reno(q):
    h, l = q.h, q.l; r = q.r; P = lambda n, f, x, y, rz=0., dz=0.: place(q, n, f, q.M(x, y, rz, dz)); s = 1 if l["drive"][0] > 0 else -1
    X, Y = q.w(-s * (q.W + .12), q.D * .5); place(q, "scaffold", lambda: kits.scaffold(9.0, 6.0), trans(X, Y, Z(X, Y)) @ rotz(q.a - s * math.pi / 2)); P("skip", kits.skip, l["drive"][0], -5.2, math.pi / 2 + .03, .02); P("timber", kits.timber, -s * 4.0, -4.6, .15); P("timber", kits.timber, -s * 3.6, -5.8, -.05); P("barrow", kits.barrow, -s * 1.9, -5.6, 2.2)
def playground(q, FL):
    l = q.l; P = lambda n, f, x, y, rz=0., dz=0.: place(q, n, f, q.M(x, y, rz, dz)); e = q.e(0); m = MB(71); c = (.66, .56, .44); a, b = q.x0, q.x1; g = 6.0
    for s0, s1 in ((a, g - .9), (g + .9, b)): fence(m, (q.w(s0, e), q.w(s1, e)), "rail", c)
    for x in (a, b): fence(m, (q.w(x, e), q.w(x, 9)), "rail", c)
    fence(m, (q.w(a, 9), q.w(b, 9)), "rail", c); strip(m, [q.w(g, e - .3), q.w(g, -4.5), q.w(2, -1.0)], 1.5, "gravel", (.95, .92, .86), .012, wob=.4)
    def pad(cx, cy, rx, ry, mat, col, dz=.03):                                # fall protection: bark or sand inside timber edging
        t = np.linspace(0, 2 * math.pi, 41)[:-1]; R = np.linspace(0, 1, 7); V = np.array([[(*q.w(cx + rx * k * math.cos(u) * (1 + .05 * math.sin(3 * u)), cy + ry * k * math.sin(u) * (1 + .05 * math.cos(2 * u))),) for u in t] for k in R]); z = plan.z(V[..., 0].ravel(), V[..., 1].ravel()).reshape(V.shape[:2]) + dz - .05 * (np.arange(7) == 6)[:, None]; V = np.concatenate([V, z[..., None]], -1); Q = np.stack([V[:-1], np.roll(V[:-1], -1, 1), np.roll(V[1:], -1, 1), V[1:]], 2).reshape(-1, 4, 3); m.quads(Q, mat, col, uv=Q[..., :2], out=(0, 0, 1)); FL["hard"].append([[round(float(v), 2) for v in p[:2]] for p in V[-1]]); [m.beam(tuple(V[-1][i] + [0, 0, .06]), tuple(V[-1][(i + 1) % 40] + [0, 0, .06]), .10, .14, "rawwood", tone(c, m.rng.uniform(.8, 1.05)), ext=.02) for i in range(40)]
    pad(-6.5, -2.5, 4.6, 3.1, "soil", (1, .9, .8)); pad(2.5, 3.2, 5.2, 3.4, "soil", (1, .9, .8)); pad(8.6, -1.2, 2.0, 1.8, "gravel", (1.0, .93, .78))
    P("swings", kits.swingset, -6.5, -2.5, .1); P("slide", kits.slide, 4.6, 4.6, .3); P("climber", kits.climber, .6, 3.4, .2); P("seesaw", kits.seesaw, -1.6, -7.2, .9); P("shorse", kits.spring_horse, 8.2, -1.6, 2.2); P("shorse", kits.spring_horse, 9.4, -.8, 2.9); [P("bench", kits.bench, x, y, a_) for x, y, a_ in ((-1.5, .6, .2), (9.6, -5.2, -.5), (-11.2, 2.5, 1.4))]; P("bin00", lambda: kits.bin_(BC[0], None), 7.6, -7.4, .1); P("bball", kits.ball, 1.2, -5.0)
    q.put("STREET_S7_ground", m.mesh("playground", q.MT), None, ue_col=1, solo=1)
def props(HS, q):
    for n, M in q.h.inst:
        b = trans(q.l["x"], q.l["y"], q.h.z0) @ rotz(q.a) @ M
        try:
            import bring
            for me in bring.get({"ac_unit": "ph:exterior_aircon_unit", "hose": "ph:garden_hose_wall_mounted_01"}[n]) if n != "ac_unit" else []: q.put(f"STREET_{n}_{len(PL)}", onecoil(me) if n == "hose" else me, b, ue_col=0)
        except Exception as ex: print("BY prop", n, ex)
        if n == "ac_unit": place(q, "acunit", acunit, b)
        PL.append((n, q.id))
BR = dict(bike1=("ov:3bde1ab67c6448169b604dedad6828d8", 1.72, 0), bike2=("ov:c0e5f00e1f3f47d2b19088ced9b85932", 1.74, 1), bike3=("ov:d518e2ce054541e6b329dc2343307462", 1.76, 1), bmx=("ov:2cbadb89676245de801b4d68de8201ec", 1.46, 0), mower=("ov:0b63793c9cc44cd589938f940f9a0df6", 1.45, 0), reel=("ov:c21be071cbe44b96abf7046507305c97", 1.22, 0), wagon=("ov:2c8b8737e70544a1925e69620b2c0ce2", 1.25, 0), gnome=("ph:garden_gnome", None, 0), covered=("ph:covered_car", None, 0), pbench=("ph:painted_wooden_bench", None, 0), bag=("ph:trashbag", None, 0))
EX2 = dict(N1="reel", N2="bmx bag", N3="bike2", N5="wagon", N7="bike1", N8="bike3", N10="bmx", N11="gnome covered", N12="bike2", S2="bike3", S3="gnome", S4="bmx bag", S5="bike3 gnome", S6="bike1", S8="wagon mower", S11="gnome bike2", S12="bike1", E1="bike3", E3="reel", E5="bike2", E7="bike1 bag", K1="bmx", X1="bike1", D4="bmx", D2="bike2", N9="bag")
def extras(q):
    """bicycles, toys and tools from free models"""
    l, r = q.l, q.r; dr = l["drive"]; s = 1 if dr and dr[0] > 0 else -1; W, D = q.W, q.D
    try: import bring
    except ImportError: return
    for i, n in enumerate(EX2.get(q.id, "").split()):
        if n[:4] in ("bike", "bmx"):
            kd = {"1": "red", "2": "blue", "3": "green"}.get(n[-1], ("red", "blue", "green")[(len(q.id) + ord(q.id[-1])) % 3]); f_ = lambda: real.bike(kd)[0]
            if n == "bmx": x = -s * r.uniform(1.9, 3.2); place(q, "bike" + kd, f_, q.M(x, lots.edge(l, x) * .55, r.uniform(0, 6.2)) @ trans(0, 0, -.008) @ LIE, 0)          # dropped on the lawn
            else: X, Y = q.w(-s * (W + .455), min(D * r.uniform(.12, .22) + .9, D * .30 - 1.02)); place(q, "bike" + kd, f_, trans(X, Y, Z(X, Y) + .001) @ rotz(q.a) @ roty(s * .14) @ rotz(math.pi / 2 * r.choice((1, -1)) + math.pi / 2), 0)     # leans on the side wall with the end of its bars
            continue
        k, size, turn = BR[n]; long_ = rotz(math.pi / 2 * turn)              # after this the long side lies along x
        if n.startswith("bike"): x, y = -s * (W + .30), D * r.uniform(.12, .22) + .9; X, Y = q.w(x, y); M = trans(X, Y, Z(X, Y) + .01) @ rotz(q.a) @ roty(s * .14) @ rotz(math.pi / 2 * r.choice((1, -1))) @ long_     # leans on the side wall
        elif n == "bmx": x = -s * r.uniform(1.9, 3.2); M = q.M(x, lots.edge(l, x) * .55, r.uniform(0, 6.2)) @ trans(0, 0, .11) @ rotx(1.50) @ long_                                                          # dropped on the lawn
        elif n == "gnome": x = -s * r.uniform(1.6, 2.6); M = q.M(x, (getattr(q.h, "porchy", None) or 0) - 1.55, r.uniform(-.3, .3))
        elif n == "covered":
            if not dr: continue
            M = q.M(dr[0], -1.2 if dr[2] < 2 else 1.0, .02, .02)
        elif n == "bag" and not dr: continue
        elif n == "bag": e = lots.edge(l, dr[0]); [q.put(f"STREET_bag{j}_{q.id}", me, q.M(dr[0] - s * (dr[1] / 2 + 1.75 + j * .5), e + .5 + j * .12, r.uniform(0, 6)), ue_col=0) for j in (0, 1) for me in bring.get(k)]; continue
        else: x = -s * r.uniform(2.6, 3.8); M = q.M(x, lots.edge(l, x) * .42, r.uniform(-1, 1) + (math.pi if n == "mower" else 0))
        L_ = bring.get(k)
        if size and L_:                                                            # models come in any unit: longest side -> size
            P_ = np.array([c for me in L_ for c in (lambda a: (me.vertices.foreach_get("co", a), a.reshape(-1, 3))[1])(np.empty(len(me.vertices) * 3, np.float32))]); f = size / float((P_.max(0) - P_.min(0)).max()); M = M @ scale(f)
        for j, me in enumerate(L_): q.put(f"STREET_{n}_{q.id}_{j}", me, M, ue_col=1 if n == "covered" else 0)
        PL.append((n, q.id))
def acunit():
    m = MB(3); c = (.58, .57, .52); a = .38; H = .72; m.bx(-a, a, -a, a, 0, .05, "matte", tone(c, .8), .01); [m.bx(x - .02, x + .02, y - .02, y + .02, .05, H, "matte", c, .005) for x in (-a + .02, a - .02) for y in (-a + .02, a - .02)]; m.bx(-a, a, -a, a, H, H + .035, "matte", c, .012); m.bx(-a + .05, a - .05, -a + .05, a - .05, .05, H, "dark", (.10, .10, .10), 0)
    for z in np.arange(.08, H - .02, .032): [m.bx(-a + .03, a - .03, y - .004, y + .004, z, z + .018, "matte", c, 0) for y in (-a + .012, a - .012)]; [m.bx(x - .004, x + .004, -a + .03, a - .03, z, z + .018, "matte", c, 0) for x in (-a + .012, a - .012)]
    m.lathe([(0, H + .041), (.30, H + .041), (.30, H + .030)], "dark", (.08, .08, .08), 24); [m.tube([(rr_ * math.cos(t), rr_ * math.sin(t), H + .05) for t in np.linspace(0, 6.283, 25)], .003, "iron", (.040, .038, .036), 4, False) for rr_ in np.arange(.06, .32, .03)]; [m.beam((.05 * math.cos(t), .05 * math.sin(t), H + .046), (.31 * math.cos(t), .31 * math.sin(t), H + .046), .006, .006, "iron", (.040, .038, .036)) for t in np.arange(0, 6.2, .785)]; return m
TEXT = None
def build(HS, MT, put, say, ids, text=None):
    global TEXT; TEXT = text or (lambda m, i: None); ground(HS, MT, put, ids); say("drives and paths"); FL = dict(hedge=[], pot=[], veg=[], hard=[], beds=[], lawns=[]); import sys; sys.path.insert(0, "C:/Backyard/world/src/SHOPS")
    for id, l in lots.L.items():
        if ids and id not in ids: continue
        q = Lot(l, HS.get(id), put, MT)
        if l["kind"] == "playground": playground(q, FL); continue
        yard(q, FL); things(q, FL); extras(q); props(HS, q)
        if l.get("reno"): reno(q)
        st = getattr(q.h, "stepat", None); gap = (st[0] if st else l["path"]); yb = getattr(q.h, "porchy", None); FL["lawns"].append(dict(id=id, poly=[q.w(x, y) for x, y in ((q.x0, lots.edge(l, q.x0)), (q.x1, lots.edge(l, q.x1)), (q.x1, l["back"]), (q.x0, l["back"]))]))
        bm = MB(3); yf = min([s_[0][2] for s_ in q.h.spots] + [q.y0]) if not q.fm else q.y0
        for a, b in ((-q.W + .1, gap - 1.35), (gap + 1.35, q.W - .1)):
            if b - a > 1.0 and l["kind"] not in ("store",) and not l.get("reno"): FL["beds"].append(dict(id=id, side=len(FL["beds"]) % 4, poly=bed(bm, q, a, b, yf - 1.15 - q.r.uniform(0, .35), yf - .02, q.r)))
        if l["kind"] not in ("store",) and not q.fm and q.r.random() < .6 and not l.get("reno"):   # a round bed in the front lawn or one along the path
            sg = 1 if q.r.random() < .5 else -1; e_ = lots.edge(l, gap + sg * 1.6); FL["beds"].append(dict(id=id, side=4, poly=bed(bm, q, *sorted((gap + sg * .75, gap + sg * 1.5)), e_ + 1.0, min(yf, st[1] if st else 0) - 1.6, q.r, True))) if (min(yf, st[1] if st else 0) - 1.6) - (e_ + 1.0) > 1.2 else None
        if bm.q: q.put(f"STREET_{id}_beds", bm.mesh(f"beds_{id}", MT), None, ue_col=0, solo=1)
    if not ids: interact(HS); json.dump(FL, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "plants.json"), "w")); os.makedirs("C:/Backyard/world/zones", exist_ok=True); json.dump([dict(poly=p, kind="hard") for p in FL["hard"]], open("C:/Backyard/world/zones/STREET.json", "w"))
    say("gardens", len(PL), "things of", len(KIT), "kits")
