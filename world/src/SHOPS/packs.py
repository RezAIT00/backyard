"""Packages of the grocer as meshes, once each (instances in the shop). pk(key, var) -> [mesh], origin middle of the bottom, front towards -y. size(key) -> (width, depth, height) in metres.
Bags come from a cloth simulation with air inside (made once, kept in tex/BAGS.npz), tins have rims, rings and dents, cartons bulge and have crushed corners."""
import sys; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); from room import *; import kit, mats; J = json.load(open(TEX + "PAKS.json")); TG = json.load(open(TEX + "TAG.json")); TG.update(json.load(open(TEX + "POSTER.json")))
_M = {}
def pm(i):
    k = f"SH_PAK{i}"
    if k not in _M: _M[k] = uemat.use_col(uemat.tile(k, files=dict(base=f"{TEX}PAK{i}_base.png", orm=f"{TEX}PAK{i}_orm.png", n=f"{TEX}PAK{i}_n.png"), size=1, var=.02)); _M[k]["grain"] = "u"
    return _M[k]
def tg():
    if "T" not in _M: _M["T"] = uemat.use_col(uemat.tile("SH_TAG", files=dict(base=TEX + "TAG_base.png", orm=TEX + "TAG_orm.png"), size=1, var=.02)); _M["T"]["grain"] = "u"
    return _M["T"]
def tm(k):
    """posters lie on their own sheet (posters.py), all other printed things on TAG"""
    if k[:6] != "poster": return tg()
    if "P" not in _M: _M["P"] = uemat.use_col(uemat.tile("SH_POSTER", files=dict(base=TEX + "POSTER_base.png", orm=TEX + "POSTER_orm.png", n=TEX + "POSTER_n.png"), size=1, var=.0, bump=.6)); _M["P"]["grain"] = "u"
    return _M["P"]
def cable(b, pts, r, col=(.02, .02, .02), n=9, mat=None):
    """cable through points without corners"""
    p = [np.array(q, float) for q in pts]; p = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(p) - 2):
        for t in np.linspace(0, 1, n, endpoint=False): a, c, d, e = p[i - 1:i + 3]; out.append(tuple(.5 * (2 * c + (d - a) * t + (2 * a - 5 * c + 4 * d - e) * t ** 2 + (3 * c - a - 3 * d + e) * t ** 3)))
    b.tube(out + [tuple(p[-2])], r, mat or gloss(), seg=6, col=col)
TKJ = json.load(open(TEX + "TICKS.json"))
def tkm():
    if "K" not in _M: _M["K"] = uemat.use_col(uemat.tile("SH_TICKS", files=dict(base=TEX + "TICKS_base.png", orm=TEX + "TICKS_orm.png"), size=1, var=.02)); _M["K"]["grain"] = "u"
    return _M["K"]
def enamel():
    if "E" not in _M: _M["E"] = uemat.use_col(uemat.tile("SH_shelfboard", files=dict(base=TEX + "SHELF_base.png", orm=TEX + "SHELF_orm.png", n=TEX + "SHELF_n.png"), size=1, var=.03)); _M["E"]["grain"] = "u"
    return _M["E"]
RJ = json.load(open(TEX + "RAIL.json"))
def rails():
    if "R" not in _M: _M["R"] = uemat.use_col(uemat.tile("SH_rails", files=dict(base=TEX + "RAIL_base.png", orm=TEX + "RAIL_orm.png", n=TEX + "RAIL_n.png"), size=1, var=.02)); _M["R"]["grain"] = "u"
    return _M["R"]
def gun(b, key, var):
    """sticker of the price gun, a little crooked: on the lid of a tin, in a corner or on top of a carton, on the shoulder of a paper bag"""
    q = random.Random(key + "g" + str(var)); kd = J[key]["kind"]; uv = tuple(RJ["gun"][sum(map(ord, key)) % len(RJ["gun"])]); w, h = .0215, .0122; k = J[key]["size"] if kd == "can" else ""; an = q.gauss(0, 9)
    if kd == "can" and k in CANR and k != "soda":
        r, H = CANR[k]
        if var == 1 or H < .06: z = H - .0032; b.sheet(lambda a, e: ((a - .5) * w, (e - .5) * h - r * .30, z), 1, 1, rails(), uv, rot=(0, 0, an)) if r > .03 else None      # lid
        elif var == 3: z = H * q.uniform(.72, .82); a0 = math.radians(-90 + q.uniform(-34, 34)); t_ = math.radians(an); f = lambda a, e: (lambda x, y: ((r + .0011) * math.cos(a0 + x / r), (r + .0011) * math.sin(a0 + x / r), z + y))((a - .5) * w * math.cos(t_) - (e - .5) * h * math.sin(t_), (a - .5) * w * math.sin(t_) + (e - .5) * h * math.cos(t_)); b.sheet(f, 5, 1, rails(), uv)
    elif kd == "box" and var == 1 and min(size0(b)) > .03:
        P = np.concatenate(b.P); hw = [v / 1000 for v in J[key]["dims"]]; P = P[P[:, 2] < (hw[1] - hw[2] * .36 - .002 if KIND.get(key) is gable_ else hw[1] + .002)]; lo, hi = P.min(0), P.max(0); x, z = hi[0] - .020 - q.uniform(0, .012), hi[2] - .016 - q.uniform(0, .02); g = P[(abs(P[:, 0] - x) < .02) & (abs(P[:, 2] - z) < .02) & (P[:, 1] < (lo[1] + hi[1]) / 2)]; y = (g[:, 1].min() if len(g) else lo[1]) - .0004; b.card(w, h, (x, y, z), rails(), rot=(0, an, 0), uv=uv, t=.0002)
def size0(b): P = np.concatenate(b.P); return np.ptp(P, axis=0)
def boards():
    if "W" not in _M: _M["W"] = uemat.use_col(uemat.tile("SH_wallboard", files=dict(base=TEX + "BOARD_base.png", orm=TEX + "BOARD_orm.png", n=TEX + "BOARD_n.png"), size=1, var=.03)); _M["W"]["grain"] = "u"
    return _M["W"]
def drape(name, w, h, nx, ny, solids, z0, frames=55, seed=1, bend=1.2, shift=(0, 0), rot=0):
    """cloth falling on cylinders [(x, y, r, top)], kept in tex/CLOTH_name.npy -> grid of points [ny+1][nx+1][3]"""
    f = f"{TEX}CLOTH_{name}.npy"
    if os.path.exists(f): return np.load(f)
    k = 5.; rn = np.random.default_rng(seed); P = np.array([((i / nx - .5) * w, (j / ny - .5) * h, 0) for j in range(ny + 1) for i in range(nx + 1)]); a = math.radians(rot); P = np.stack([P[:, 0] * math.cos(a) - P[:, 1] * math.sin(a) + shift[0], P[:, 0] * math.sin(a) + P[:, 1] * math.cos(a) + shift[1], z0 + .03 + .02 * np.sin(P[:, 0] * 21 + seed) * np.sin(P[:, 1] * 17) + rn.normal(0, .001, len(P))], 1) * k; F = [(j * (nx + 1) + i, j * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i + 1, (j + 1) * (nx + 1) + i) for j in range(ny) for i in range(nx)]; sc = bpy.context.scene; ob_ = []
    for x, y, r_, top in solids:
        g = 28; V = [(x + r_ * q * math.cos(2 * math.pi * i / g), y + r_ * q * math.sin(2 * math.pi * i / g), zz) for q, zz in ((1, top - .25), (1, top - .012), (.95, top)) for i in range(g)] + [(x, y, top + .004)]; Q = [(i + t * g, (i + 1) % g + t * g, (i + 1) % g + (t + 1) * g, i + (t + 1) * g) for t in range(2) for i in range(g)] + [(2 * g + i, 2 * g + (i + 1) % g, 3 * g) for i in range(g)]; me = bpy.data.meshes.new("c"); me.from_pydata((np.array(V) * k).tolist(), [], Q); o = bpy.data.objects.new("c", me); sc.collection.objects.link(o); md = o.modifiers.new("c", "COLLISION"); o.collision.thickness_outer = .02; o.collision.cloth_friction = 40; ob_.append(o)
    me = bpy.data.meshes.new("sim"); me.from_pydata(P.tolist(), [], F); ob = bpy.data.objects.new("sim", me); sc.collection.objects.link(ob); md = ob.modifiers.new("c", "CLOTH"); c = md.settings; c.quality = 8; c.mass = .3; c.tension_stiffness = c.compression_stiffness = 14; c.shear_stiffness = 6; c.bending_stiffness = bend; c.air_damping = 2; md.collision_settings.collision_quality = 4; md.collision_settings.distance_min = .02; md.collision_settings.use_self_collision = True; md.collision_settings.self_distance_min = .02; sc.frame_start = 1; sc.frame_end = frames; md.point_cache.frame_end = frames
    for t in range(1, frames + 1): sc.frame_set(t)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q = np.empty(len(P) * 3); e.data.vertices.foreach_get("co", Q); G = Q.reshape(ny + 1, nx + 1, 3) / k; [bpy.data.objects.remove(o) for o in ob_ + [ob]]; np.save(f, G); print("BY cloth", name, G.reshape(-1, 3).min(0).round(3), G.reshape(-1, 3).max(0).round(3)); return G
def gloss():
    if "g" not in _M: _M["g"] = uemat.use_col(W_ := uemat.tile("SH_pk_gloss", files=dict(orm=TEX + "w_plastic_orm.png", n=TEX + "w_plastic_n.png"), size=.16, tint=(1, 1, 1), rough_mul=.45, rough_add=.06, bump=.22, var=.03)); W_["grain"] = "u"
    return _M["g"]
def clear():
    if "c" not in _M: _M["c"] = uemat.glass("SH_pk_clear", .04, (.97, .98, .98))
    return _M["c"]
def TT(k): return tuple(TG[k][:4])
def face_(key, f):
    F = J[key]["faces"]; q = F.get(f) or F.get({"back": "front", "side": "back"}.get(f, "front")) or F.get("front") or next(iter(F.values())); return pm(q[0]), tuple(q[1:])
hx = mats.hexl; Rn = random.Random(11)
def deform(b, fn, h=2e-4):
    """moves points by fn(P)->P and turns the normals with it"""
    k0 = 0
    for i, (P, L) in enumerate(zip(b.P, b.L)):
        Q = P[L - k0]; f0 = fn(Q); Jc = np.stack([(fn(Q + np.eye(3)[a] * h) - f0) / h for a in range(3)], 2); N = np.linalg.solve(np.transpose(Jc, (0, 2, 1)) + np.eye(3) * 1e-6, b.N[i][..., None])[..., 0]; b.N[i] = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9); k0 += len(P)
    b.P = [fn(P) for P in b.P]; return b
def dent(c, r, d):
    """fn for deform: pushes a round dent of radius r, depth d around point c towards the axis"""
    c = np.array(c, float)
    def f(P): q = np.clip(1 - np.linalg.norm(P - c, axis=1) / r, 0, 1); q = q * q * (3 - 2 * q); n = P * np.array([1, 1, 0]); n = n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-6); return P - n * (q * d)[:, None]
    return f
def rbox(b, size, uv, r=.0016, bulge=(0, 0, 0), n=(8, 4, 10), shape=None, col=(1, 1, 1), edge=.9):
    """carton standing on z=0. uv(face) -> material, rect ; faces front back left right top bottom. shape(face, a, b, P) moves points of a face along its normal"""
    h = np.array(size) / 2; r = min(r, h.min() * .8)
    def ln(H, k): core = np.linspace(-(H - r), H - r, k + 1); return np.concatenate([[-H, -H + r * .45], core, [H - r * .45, H]])
    AX = [ln(h[i], n[i]) for i in range(3)]
    for f, (a, sg, i, j) in dict(front=(1, -1, 0, 2), back=(1, 1, 0, 2), left=(0, -1, 1, 2), right=(0, 1, 1, 2), top=(2, 1, 0, 1), bottom=(2, -1, 0, 1)).items():
        A, C_ = np.meshgrid(AX[i], AX[j]); q = np.zeros((*A.shape, 3)); q[..., i] = A; q[..., j] = C_; q[..., a] = sg * h[a]; inn = np.clip(q, -(h - r), h - r); d = q - inn; N = d / np.maximum(np.linalg.norm(d, axis=2, keepdims=True), 1e-9); P = inn + N * r; ta, tb = (A / h[i] + 1) / 2, (C_ / h[j] + 1) / 2; k = bulge[a]
        w = 16 * ta * (1 - ta) * tb * (1 - tb); s = k * w
        if shape is not None: s = s + shape(f, ta, tb) * np.clip(w * 6, 0, 1)
        P[..., a] += sg * s; du = np.gradient(s, axis=1) / np.maximum(np.gradient(A, axis=1), 1e-5); dv = np.gradient(s, axis=0) / np.maximum(np.gradient(C_, axis=0), 1e-5); N[..., i] -= du; N[..., j] -= dv; N /= np.linalg.norm(N, axis=2, keepdims=True); P[..., 2] += h[2]
        mir = f in ("back", "left"); u = 1 - ta if mir else ta; m_, rc = uv(f); U = np.stack([rc[0] + u * (rc[2] - rc[0]), rc[1] + tb * (rc[3] - rc[1])], 2); ny, nx = A.shape; F = []
        for y in range(ny - 1):
            for x in range(nx - 1): t = (y * nx + x, y * nx + x + 1, (y + 1) * nx + x + 1, (y + 1) * nx + x); F.append(t if f in ("front", "right", "top") else t[::-1])
        fl = np.array(F).ravel(); e = np.minimum.reduce([ta, 1 - ta, tb, 1 - tb]); c = np.array(col) * np.where(e < .001, edge, 1)[..., None]; b.raw(P.reshape(-1, 3), F, N.reshape(-1, 3)[fl], U.reshape(-1, 2)[fl], m_, c.reshape(-1, 3)[fl])
    return b
# ---------------------------------------------------------------- tins
CANR = dict(can15=(.0376, .1115), can28=(.0502, .118), can10=(.033, .1015), paste=(.0268, .088), tuna=(.0427, .0365), pet=(.0427, .0405), tin=(.0765, .165), soda=(.033, .1225))
def tin_(key, var):
    k = J[key]["size"]; r, H = CANR[k]; m_, rc = face_(key, "wrap"); b = B(); t = m("tin"); sg = 40 if r > .03 else 32
    if k == "soda":
        b.lathe([(0, .010), (.016, .008), (.0235, 0), (.0255, .0008), (r * .97, .010)], t, seg=sg); n = 7; b.lathe([(r * .97, .010), (r, .016)] + [(r, .016 + i / n * (H - .016 - .020)) for i in range(1, n + 1)] + [(r * .985, H - .014), (.0268, H - .0035)], m_, seg=sg, uvr=rc, rot=210); b.lathe([(.0268, H - .0035), (.0272, H - .0015), (.0262, H), (.0252, H - .002), (.0245, H - .006), (0, H - .006)], t, seg=sg); b.box((.011, .020, .0012), (0, .004, H - .0048), t, b=.0005); b.box((.012, .010, .0006), (0, -.013, H - .0056), t, b=.0002, col=(.4, .4, .4))
    else:
        e = .0052 if k not in ("tuna", "pet") else .0035; rim = [(r - .0045, .0035), (r - .0032, .0002), (r + .0006, 0), (r + .0013, .0014), (r + .0009, e - .0008), (r - .0005, e)]; b.lathe([(0, .003)] + rim, t, seg=sg); n = 40 if k in ("can15", "can28") else 12 if H > .08 else 3; rib = .00042 if k in ("can15", "can28") else 0; b.lathe([(r - rib * (1 - math.cos(max(0, min(1, (i / n - .20) / .60)) * math.pi * 2 * 7)) / 2, e + i / n * (H - 2 * e)) for i in range(n + 1)], m_, seg=sg, uvr=rc, rot=210, sharp=60)
        lid = [(r - .0005, H - e), (r + .0009, H - e + .0008), (r + .0013, H - .0014), (r + .0006, H), (r - .0032, H - .0002), (r - .0042, H - .0045), (r * .84, H - .0045), (r * .82, H - .0038), (r * .78, H - .0038), (r * .76, H - .0046), (r * .5, H - .0046), (r * .48, H - .0040), (0, H - .0040)]; b.lathe(lid, t if k != "tin" else gloss(), seg=sg, col=(1, 1, 1) if k != "tin" else hx("#1c1a1a"))
        if k in ("can15", "tuna", "pet") and var % 2 == 0: b.tube([(.0085 * math.cos(a) , r * .42 + .010 * math.sin(a), H - .0030) for a in np.linspace(0, 2 * math.pi, 13)[:-1]], .0011, t, seg=5, closed=True); b.box((.010, .016, .0012), (0, r * .42 + .016, H - .0034), t, b=.0004)
    if var == 5: a = math.radians(-90 + [38, -30, 55][sum(map(ord, key)) % 3]); deform(b, dent((r * math.cos(a), r * math.sin(a), H * [.62, .3, .5][var % 3]), H * .30, r * .16))
    return b
# ---------------------------------------------------------------- cartons
def tuft(b, h):
    """the paper that stood out of the tissue boxes. Not drawn any more (stacked boxes stood on it), but size() still counts it, else every shelf after the first tissue box is dealt anew"""
    b.sheet(lambda a, e: ((a - .5) * .10 * (1 + .5 * e), .012 * math.sin(a * 9 + e * 3) * (.4 + e) + .01 * math.sin(e * 5), h + .055 * e * (.75 + .25 * math.sin(a * 5))), 14, 8, m("paper"), (0, 0, .1, .06), two=.0004, col=(1, 1, 1))
def carton_(key, var):
    w, h, d = (x / 1000 for x in J[key]["dims"]); b = B(); r_ = random.Random(key + str(var)); f = {"left": "side", "right": "side", "bottom": "top"}
    big = min(w, h) > .12; rbox(b, (w, d, h), lambda q: face_(key, f.get(q, q)), .0013, ((.0065, .0045)[0] * (.6 + .3 * var) if big else .0020 * (.6 + .3 * var), .0050 if big else .0018, .0016), (8, 3, 10), col=(1,) * 3)
    if J[key]["dims"][0] > 0 and key not in ("pizza", "cloud_tis", "cloud_tis2", "bulb"): b.box((w * .96, d * .46, .0009), (0, -d * .24, h + .0005), face_(key, "top")[0], b=.0002, uv=None) if False else None
    if var:
        c = np.array([r_.choice((-1, 1)) * w / 2, -d / 2, r_.choice((.0, 1.)) * h]); R_ = r_.uniform(.03, .055) * (1 if big else .6); D_ = R_ * r_.uniform(.10, .22); v = np.array([-np.sign(c[0]), 1, 1 if c[2] == 0 else -1]) / 1.732
        deform(b, lambda P: P + v * (np.clip(1 - np.linalg.norm(P - c, axis=1) / R_, 0, 1) ** 2 * D_ * (1 + .5 * np.sin(P[:, 2] * 400)))[:, None]); g = [r_.uniform(-.5, .5) for _ in range(3)]; deform(b, lambda P: P + np.stack([P[:, 2] / h * g[0] * .006, P[:, 2] / h * g[1] * .006 + .0016 * np.sin(P[:, 0] / w * 5 + g[2] * 6) * np.sin(P[:, 2] / h * 4), 0 * P[:, 2]], 1))
    return b
def gable_(key, var):
    w, h, d = (x / 1000 for x in J[key]["dims"]); b = B(); hb = h - d * .36; f = {"left": "side", "right": "side", "bottom": "top"}
    def uv(q):
        m_, c = face_(key, f.get(q, q)); return (m_, (c[0], c[1], c[2], c[1] + (c[3] - c[1]) * hb / h)) if q not in ("top", "bottom") else (m_, c)
    rbox(b, (w, d, hb), uv, .0015, (.0012, .0018, 0), (4, 4, 8)); mf, c = face_(key, "front"); cut = c[1] + (c[3] - c[1]) * hb / h; mt, ct = face_(key, "side"); sl = d * .30
    b.sheet(lambda a, e: ((a - .5) * w, -d / 2 + (d / 2 - .001) * e, hb + sl * e), 1, 1, mf, (c[0], cut, c[2], c[3])); b.sheet(lambda a, e: ((.5 - a) * w, d / 2 - (d / 2 - .001) * e, hb + sl * e), 1, 1, mf, (c[0], cut, c[2], c[3]))
    for s in (-1, 1): b.sheet(lambda a, e: (s * (w / 2 - .022 * math.sin(e * math.pi) * (1 - abs(2 * a - 1)) - .003 * e), s * (a - .5) * d * (1 - e), hb + sl * e), 6, 3, mt, (ct[0], ct[1] + (ct[3] - ct[1]) * .9, ct[2], ct[3]))
    b.box((w - .001, .0022, .017), (0, 0, hb + sl + .0075), mf, b=.0006, uv=(c[0], cut + (c[3] - cut) * .7, c[2], c[3])); return b
# ---------------------------------------------------------------- bags from the simulation
def simulate(w, h, nx, ny, press, stiff, bend, seed, frames=46, grav=0.):
    import bmesh; P = []; F = []; idx = {}
    for s in (0, 1):
        for j in range(ny + 1):
            for i in range(nx + 1):
                if s and (i in (0, nx) or j in (0, ny)): idx[s, i, j] = idx[0, i, j]; continue
                idx[s, i, j] = len(P); P.append(((i / nx - .5) * w, (-1 if s == 0 else 1) * .0025, (j / ny) * h) if not (i in (0, nx) or j in (0, ny)) else ((i / nx - .5) * w, 0, j / ny * h))
        for j in range(ny):
            for i in range(nx): t = (idx[s, i, j], idx[s, i + 1, j], idx[s, i + 1, j + 1], idx[s, i, j + 1]); F.append(t if s == 0 else t[::-1])
    k = 10.; r_ = np.random.default_rng(seed); P = np.array(P) * k; P[:, 1] += r_.normal(0, .004, len(P)); me = bpy.data.meshes.new("sim"); me.from_pydata(P.tolist(), [], F); ob = bpy.data.objects.new("sim", me); sc = bpy.context.scene; sc.collection.objects.link(ob); md = ob.modifiers.new("c", "CLOTH"); c = md.settings; c.quality = 7; c.mass = .15; c.tension_stiffness = stiff; c.compression_stiffness = stiff; c.shear_stiffness = stiff * .6; c.bending_stiffness = bend; c.use_pressure = True; c.uniform_pressure_force = press; c.air_damping = 4; c.tension_damping = 12; c.effector_weights.gravity = grav; sc.frame_start = 1; sc.frame_end = frames; md.point_cache.frame_end = frames
    for f in range(1, frames + 1): sc.frame_set(f)
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); Q = np.empty(len(P) * 3); e.data.vertices.foreach_get("co", Q); Q = Q.reshape(-1, 3) / k; Q -= [(Q[:, 0].min() + Q[:, 0].max()) / 2, (Q[:, 1].min() + Q[:, 1].max()) / 2, Q[:, 2].min()]; bpy.data.objects.remove(ob); bpy.data.meshes.remove(me); G = np.array([[[Q[idx[s, i, j]] for i in range(nx + 1)] for j in range(ny + 1)] for s in (0, 1)]); return G
SIM = dict(chip=[(.225, .310, 32, 44, 5.5, 22, .25, 1), (.225, .310, 32, 44, 4., 22, .2, 2), (.225, .310, 32, 44, 6.5, 26, .35, 3)], pouch=[(.150, .210, 26, 36, 3., 20, .3, 4), (.150, .210, 26, 36, 2.2, 20, .2, 5)], dry=[(.135, .195, 26, 36, 4., 24, .6, 6), (.135, .195, 26, 36, 3., 22, .4, 7)], bar=[(.150, .042, 40, 12, 6., 26, .5, 8)], big=[(.380, .620, 30, 48, 3.2, 26, .8, 9), (.380, .620, 30, 48, 2.6, 24, .6, 10)])
BG = {}
def bags():
    if BG: return BG
    f = TEX + "BAGS.npz"
    if not os.path.exists(f):
        import time; t = time.time(); d = {f"{k}{i}": simulate(*a) for k, L in SIM.items() for i, a in enumerate(L)}; np.savez_compressed(f, **d); print("BY bags simulated", round(time.time() - t, 1), {k: [round(float(x), 3) for x in np.ptp(v.reshape(-1, 3), axis=0)] for k, v in d.items()})
    z = np.load(f); [BG.__setitem__(k, z[k]) for k in z.files]; return BG
WU = 1.17
BAGK = dict(cri_salt="chip", cri_cream="chip", cri_bbq="chip", pip_pop="chip", tru_nacho="chip", tru_ranch="chip", twi_pret="chip", candy1="pouch", candy2="pouch", candy3="pouch", cheese_m="pouch", cheese_c="bar", two_rice="dry", two_jas="dry", lub_black="dry", lub_pinto="dry", lub_lentil="dry", lub_white="dry", peas_fz="dry", nut_mix="pouch", nut_rais="pouch", nut_cookie="pouch", nut_candy="pouch", sam_pret="chip", sam_kett="chip", eg_tort="chip", pep_egg="dry", pep_rice="dry", ram_beef="pouch", ram_chick="pouch", rusty_dry="big", charcoal="big")
def bag_(key, var):
    w, h = (x / 1000 for x in J[key]["dims"]); k = BAGK.get(key, "bar"); Z = bags(); L = [q for q in Z if q[:len(k)] == k and q[len(k):].isdigit()]; G = Z[L[var % len(L)]].copy(); s0 = np.ptp(G.reshape(-1, 3), axis=0); b = B(); sx, sz = w * .97 / s0[0], h * .97 / s0[2]; sy = math.sqrt(sx * sz) * (1.05 if k in ("chip", "big") else .9 if k != "bar" else .8); G = G * [sx, sy, sz]; ny, nx = G.shape[1] - 1, G.shape[2] - 1
    if k in ("dry", "big") or key == "peas_fz":      # the contents push through
        f = 420 if k == "dry" else 90; amp = .0011 if k == "dry" else .006; e = np.minimum.reduce(np.meshgrid(np.minimum(np.arange(nx + 1), nx - np.arange(nx + 1)), np.minimum(np.arange(ny + 1), ny - np.arange(ny + 1)))) / 4.; G[..., 1] += np.sign(G[..., 1]) * amp * np.clip(e, 0, 1)[None] * (np.sin(G[..., 0] * f + 3 * np.sin(G[..., 2] * f * .4)) * np.sin(G[..., 2] * f * .9 + 2 * np.sin(G[..., 0] * f * .5)))
    for s, f in ((0, "front"), (1, "back")):
        m_, c = face_(key, f); P = G[s]; du, dv = np.gradient(P, axis=1), np.gradient(P, axis=0); N = np.cross(du, dv); N = N if s == 0 else -N; N /= np.maximum(np.linalg.norm(N, axis=2, keepdims=True), 1e-9); W = nx + 1; F = []; U = []
        for j in range(ny):
            for i in range(nx): q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; q = q if s == 0 else q[::-1]; F.append(tuple(y * W + x for x, y in q)); U += [(c[0] + min(max(((x / nx if s == 0 else 1 - x / nx) - .5) * WU + .5, .004), .996) * (c[2] - c[0]), c[1] + min(max((y / ny - .5) * 1.05 + .5, .004), .996) * (c[3] - c[1])) for x, y in q]
        fl = np.array(F).ravel(); e = np.tile((np.arange(ny + 1) / ny)[:, None], (1, W)); seam = np.where((e < .035) | (e > .965), .86 + .16 * (np.round(e * 400) % 2), 1.); b.raw(P.reshape(-1, 3), F, N.reshape(-1, 3)[fl], U, m_, np.repeat(seam.reshape(-1)[fl][:, None], 3, 1))
    return b
def brick_(key, var):
    """paper bag with a folded top: flour, sugar, coffee"""
    w, h = (x / 1000 for x in J[key]["dims"]); d = w * (.62 if "cof" not in key else .55); b = B(); r_ = random.Random(key + str(var)); p1, p2 = r_.uniform(0, 6), r_.uniform(0, 6); kf = .0045
    rbox(b, (w * .95, d, h), lambda q: face_(key, {"left": "back", "right": "back", "top": "front", "bottom": "back"}.get(q, q)) if q != "top" else (lambda a: (a[0], (a[1][0], a[1][3] - .002, a[1][2], a[1][3])))(face_(key, "front")), .011, (.004, .005, .001), (10, 6, 14), shape=lambda f, a, c: kf * (np.sin(a * 7 + p1 + 2 * np.sin(c * 5)) * np.sin(c * 9 + p2) * .5 + .3 * np.sin(a * 17 + c * 11 + p2)) if f not in ("top", "bottom") else 0 * a)
    if "cof" in key or r_.random() < .5: hh = h * .16; deform(b, lambda P: P * np.stack([np.ones(len(P)), 1 - .82 * np.clip((P[:, 2] - (h - hh)) / hh, 0, 1), np.ones(len(P))], 1))
    return b
def film_(key, var):
    """rolls or napkins in tight printed film"""
    w, h = (x / 1000 for x in J[key]["dims"]); d = dict(towels=.14, tp12=.22, napk=.09).get(key, .1); nu, nw = dict(towels=(2, 2), tp12=(3, 4), napk=(1, 1)).get(key, (1, 1)); b = B(); dd = .011 if key != "napk" else .003
    def sh(f, a, c):
        if f in ("front", "back"): return -dd * (1 - np.abs(np.sin(a * math.pi * nu)) ** .7) - .003 * (np.abs(np.sin(c * math.pi * nw)) < .10)
        if f in ("left", "right"): return -.003 * (np.abs(np.sin(c * math.pi * nw)) < .10) - dd * .4 * (1 - np.abs(np.sin(a * math.pi * (2 if key == "tp12" else 1))) ** .7)
        return -.010 * np.exp(-((np.abs(a * nu % 1 - .5) ** 2 + np.abs(c * 2 % 1 - .5) ** 2) / .02)) + .0015 * np.sin(a * 40 + 5 * np.sin(c * 20))
    rbox(b, (w, d, h), lambda q: face_(key, {"left": "back", "right": "back", "top": "back", "bottom": "back"}.get(q, q)), .022, (.001, .001, 0), (18, 10, 18), shape=sh); return b
def _facing(P, f, U, C):
    """corner normals of a welded grid, smooth, from its own faces"""
    q = P[f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]) + np.cross(q[:, 2] - q[:, 0], q[:, 3] - q[:, 0]); N = np.zeros_like(P); [np.add.at(N, f[:, k], n) for k in range(4)]; return N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
def loaf_(key, var):
    """sliced bread in a printed bag. The closed end looks to the front: the bag is folded over it like a parcel, sides first, then top, then bottom, with the name on it; the twisted tail lies at the back"""
    w, h, L = .115, .118, .27 * 1.10; b = B(); r_ = random.Random(key + str(var)); m_, c = face_(key, "front"); ph = [r_.uniform(0, 6.28) for _ in range(12)]; K = 84; RC = .024; RE = .013; sm = lambda q: np.clip(q, 0, 1) ** 2 * (3 - 2 * np.clip(q, 0, 1))
    th = np.linspace(0, 1, 9)[:-1] * math.pi / 2; o = []                   # outline: straight sides close together at the corners, 4 x (corner 8 + side 13)
    for i, (cx, cz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        Rr = RC if cz > 0 else .012; cx2, cz2 = ((-1, 1), (-1, -1), (1, -1), (1, 1))[i]; Rn_ = RC if cz2 > 0 else .012; a0 = i * math.pi / 2; X0, Z0 = cx * (w / 2 - Rr), cz * (h / 2 - Rr); o += [(X0 + Rr * math.cos(a0 + t), Z0 + Rr * math.sin(a0 + t)) for t in th]; a1 = a0 + math.pi / 2; e0 = (X0 + Rr * math.cos(a1), Z0 + Rr * math.sin(a1)); e1 = (cx2 * (w / 2 - Rn_) + Rn_ * math.cos(a1), cz2 * (h / 2 - Rn_) + Rn_ * math.sin(a1)); o += [(e0[0] + (e1[0] - e0[0]) * q / 13, e0[1] + (e1[1] - e0[1]) * q / 13) for q in range(13)]
    O = np.array(o); n_ = len(O); s_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(O, -1, 0) - O, axis=1))][:-1]; per = s_[-1] + np.linalg.norm(O[0] - O[-1]); D = np.roll(O, -1, 0) - np.roll(O, 1, 0); Nn = np.stack([D[:, 1], -D[:, 0]], 1); Nn /= np.linalg.norm(Nn, axis=1, keepdims=True); av = 2 * math.pi * s_ / per
    crown = np.where(O[:, 1] > .02, 1., 0.) * (.0035 * np.cos(O[:, 0] / w * math.pi)); O = O + np.c_[np.zeros(n_), crown]
    # ---- body, tail
    T = np.r_[np.linspace(RE / L, .80, 88), np.linspace(.80, 1, 34)[1:]]; q = np.where(T > .80, np.maximum(1 - (np.clip((T - .80) / .10, 0, 1)) ** 1.25, .10), 1.); fl = np.where(T < .92, 1, 1 + (T - .92) * 32)
    G, A = np.meshgrid(T, av, indexing="ij"); x_ = G * L; near = np.exp(-(G * L - RE) / .020); tail = sm((G - .70) / .12)
    rib = -.00042 * np.abs(np.sin(math.pi * x_ / .0125 + ph[0])) ** 6                                       # slices under a tight bag
    dia = lambda k, m, p, e: (1 - np.abs(np.sin(k * x_ / L + m * A + p + .9 * np.sin(2 * A + ph[1]) + .7 * np.sin(5 * x_ / L + ph[2])))) ** e      # one sided folds
    wr = .0016 * dia(5, 2, ph[3], 5) * (.35 + .65 * np.sin(A * 1.5 + ph[4]) ** 2) + .0010 * dia(9, -3, ph[5], 7) + .0004 * dia(21, 5, ph[6], 4) + .0016 * near * dia(1, 11, ph[7], 3) + .0030 * tail * dia(2, 9, ph[8], 2) + rib * (1 - tail)
    R = (q * fl)[:, None]; Y = O[None, :, 0] * R + Nn[None, :, 0] * wr * np.maximum(R, .25); Z = O[None, :, 1] * R + Nn[None, :, 1] * wr * np.maximum(R, .25); low = (1 - q)[:, None] * h * .22
    P = np.stack([x_, Y, Z + h / 2 - low], 2); P[..., 2] = np.maximum(P[..., 2], .0002)
    # art: once along each side, the plain strip above the name goes on (to and fro) over the top
    n0 = len(T); V0 = P.reshape(-1, 3); vv = O[:, 1] / h + .5; u_ = G
    def quadgrid(rows, cols_): I = np.arange(rows - 1)[:, None] * n_ + np.asarray(cols_)[None]; J_ = np.arange(rows - 1)[:, None] * n_ + (np.asarray(cols_)[None] + 1) % n_; return np.stack([I, J_, J_ + n_, I + n_], 2).reshape(-1, 4)
    f = quadgrid(n0, range(n_)); N = _facing(V0, f, None, None)
    if (N[n_ * 20:n_ * 60] * (V0[n_ * 20:n_ * 60] - np.array([0, 0, h / 2])) * np.array([0, 1, 1])).sum(1).mean() < 0: f = f[:, ::-1]; N = -N
    yq = O[(f % n_), 0].mean(1); left = yq < 0; zq = O[f % n_, 1]; row = f // n_; ut = T[row]; ut = np.where(left[:, None], ut, 1 - ut)     # both sides read from left to right
    tri = lambda q_, a_, b_: a_ + (b_ - a_) * np.abs((q_ % 2) - 1); top = (zq.mean(1) > h / 2 - RC * .9)[:, None]; v = np.clip(.045 + .87 * (zq + h / 2) / (h - RC * .9), .02, .915); sy = O[f % n_, 0] + np.sign(O[f % n_, 0]) * np.maximum(0, h / 2 - zq); uu = .012 + .976 * np.clip(ut * 1.17 - .085, 0, 1); uu = np.where(top, tri(T[row] * L / .086 + .3, .64, .985), uu); v = np.where(top, tri(sy / .026 + .4, .795, .985), v)      # the top: the plain corner of the print, to and fro
    U = np.stack([c[0] + (c[2] - c[0]) * uu, c[1] + (c[3] - c[1]) * v], 2)
    # the print is thin on top: the brown crust shows through, darkest along the middle, fading at the shoulders and towards the twisted end
    cr = sm((O[:, 1] - (h / 2 - .017)) / .012)[None, :] * (1 - sm((T - .74) / .10))[:, None] * sm((T * L - .010) / .03)[:, None] * (.80 + .20 * np.sin(A * 2 + 7 * x_ / L + ph[9]) * np.sin(19 * x_ / L + ph[10])); crust = np.array([.86, .60, .34]) if key != "loafly_w" else np.array([.74, .50, .30]); CV = (1 - cr[..., None] * .85 * (1 - crust)).reshape(-1, 3)
    b.raw(V0, [tuple(q_) for q_ in f], N[f].reshape(-1, 3), U.reshape(-1, 2), m_, CV[f.ravel()])
    # ---- the folded end
    M_ = 46; rh = np.r_[np.linspace(0, math.pi / 2, 9), np.full(M_ - 9, 9.)]; rows = []
    for i in range(M_):
        if i < 9: ins = RE * (1 - math.cos(rh[i])); xx = RE * (1 - math.sin(rh[i])); k_ = 1 - ins / (w / 2)
        else: k_ = (1 - RE / (w / 2)) * (1 - (i - 8) / (M_ - 9)); xx = 0.
        rows.append(np.c_[np.full(n_, xx), O * max(k_, .002)])
    E = np.array(rows); y = E[..., 1] / (w / 2); z = E[..., 2] / (h / 2); s1 = lambda q_, d_: sm(q_ / d_ + .5); ww = .06 * np.sin(z * 4 + ph[9]); ft = s1(.30 + .72 * z - np.abs(y + ww * .4), .05) * s1(z + .25, .04); fb = s1(.24 - .74 * z - np.abs(y + ww), .05) * s1(.16 + .05 * np.sin(y * 5 + ph[10]) - z, .035)
    an = np.arctan2(z, y); rr = np.hypot(y, z); star = (1 - np.abs(np.sin(9 * an + ph[11] + 1.5 * np.sin(3 * an)))) ** 4 * np.clip(rr - .25, 0, 1) ** 1.5; lift = np.maximum(ft * .0016, fb * .0030) + .0019 * star + .0022 * np.clip(1 - rr ** 2, 0, 1) + .0004 * np.sin(y * 9 + z * 5 + ph[0]) * np.sin(z * 11 - y * 4 + ph[2])
    g = np.clip(np.arange(M_) / 8, 0, 1)[:, None]; E[..., 0] -= lift * g; E[..., 2] = np.maximum(E[..., 2] + h / 2, .0002); E[0] = P[0]; V1 = E.reshape(-1, 3); f = quadgrid(M_, range(n_)); N = _facing(V1, f, None, None)
    if N[n_ * 12:, 0].mean() > 0: f = f[:, ::-1]; N = -N
    N[:n_] = _facing(V0, quadgrid(n0, range(n_)), None, None)[:n_]; o_ = V1[:n_] - np.array([0, 0, h / 2]); sg = np.sign((N[:n_, 1:] * o_[:, 1:]).sum(1).mean()); N[:n_] *= sg
    yy, zz = V1[:, 1] / w + .5, V1[:, 2] / h; U = np.stack([c[0] + (c[2] - c[0]) * (.045 + .555 * np.clip(1 - yy, 0, 1)), c[1] + (c[3] - c[1]) * (.14 + .84 * np.clip(zz, 0, 1))], 1)
    b.raw(V1, [tuple(q_) for q_ in f], N[f].reshape(-1, 3), U[f].reshape(-1, 2), m_, (1, 1, 1))
    b.box((.022, .003, .022), (.90 * L, -.012, h * .5 - .9 * h * .22), gloss(), b=.0008, col=hx(r_.choice(("#2a5fb0", "#e8c020", "#c83020")))); b.T and None
    for P_ in b.P: P_[:, 0] -= .42 * L                                     # the old middle: the boards count on it
    return b
# ---------------------------------------------------------------- bottles and jars
def prof_r(prof, z):
    p = sorted(prof, key=lambda q: q[1]); return float(np.interp(z, [q[1] for q in p], [q[0] for q in p]))
def wraplab(b, key, prof, z0, arc=None, sy=1., off=.0022, face="label", ang=0):
    w, h = (x / 1000 for x in J[key]["dims"][:2]); m_, c = face_(key, face); r0 = prof_r(prof, z0 + h / 2); A = min(w / r0, 2 * math.pi * .985) if arc is None else arc; nz = 14; off = off / max(sy, .3)
    b.sheet(lambda a, e: ((prof_r(prof, z0 + h * e) + off) * math.sin((a - .5) * A + ang), -(prof_r(prof, z0 + h * e) + off) * sy * math.cos((a - .5) * A + ang), z0 + h * e), 30, nz, m_, c)
def smooth(P, n=4):
    """rounds a rough profile with Catmull-Rom"""
    P = np.array(P, float); Q = [P[0]]
    for i in range(len(P) - 1):
        a, b_, c, d = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]
        for t in np.linspace(0, 1, n + 1)[1:]: Q.append(.5 * (2 * b_ + (c - a) * t + (2 * a - 5 * b_ + 4 * c - d) * t * t + (3 * b_ - a - 3 * c + d) * t ** 3))
    return [(max(x, 0), z) for x, z in Q]
def capr(b, r, z, h, col, ribs=True, mat=None):
    b.lathe([(r, z), (r + .0006, z + .001), (r, z + h - .0015), (r - .0015, z + h), (0, z + h)], mat or gloss(), seg=28, col=col)
    if ribs: [b.box((.0011, .0009, h * .7), ((r + .0002) * math.cos(a), (r + .0002) * math.sin(a), z + h * .46), mat or gloss(), rot=(0, 0, math.degrees(a) + 90), b=.0003, col=col) for a in np.linspace(0, 6.283, 25)[:-1]]
def pet():
    if "p" not in _M: _M["p"] = uemat.use_col(uemat.tile("SH_pk_pet", files=dict(orm=TEX + "w_plastic_orm.png", n=TEX + "w_plastic_n.png"), size=.16, tint=(1, 1, 1), rough_mul=.16, rough_add=.04, bump=.10, var=.02)); _M["p"]["grain"] = "u"
    return _M["p"]
def liquid(b, P, k, key):
    """clear bottle with something in it, painted into the plastic: bright light gathered low, dark towards the shoulder, a line where the liquid ends, empty neck above"""
    if k in ("ketchup", "mustard", "bbq", "bleach", "water"): return
    H = max(z for _, z in P); q = np.concatenate(b.P)[b.L[-1]]; z = q[:, 2] / H; lv = .86 if k in ("spice", "honey") else .91 if k in ("soda", "water", "sport") else .87; c = b.C[-1]; y = c.mean(1, keepdims=True); g = 1.35 - .75 * np.clip(z / lv, 0, 1) ** .8; body = c * g[:, None] + .02 * (1 - z)[:, None]; neck = .05 + y * .22 + c * .34; b.C[-1] = np.clip(np.where((z > lv)[:, None], neck, body), 0, 1)
def bottle_(key, var):
    b = B(); g = gloss(); w, h = (x / 1000 for x in J[key]["dims"][:2]); SP = dict(
        ketchup=([(0, 0), (.026, 0), (.030, .004), (.034, .02), (.0385, .06), (.0385, .11), (.032, .15), (.020, .172), (.015, .178)], .58, "#a81408", (.017, .178, .026, "#f2f0ea"), .048),
        mustard=([(0, 0), (.024, 0), (.027, .004), (.030, .03), (.0315, .08), (.029, .12), (.016, .148), (.012, .152)], .72, "#e8b010", (.013, .152, .034, "#e8b010"), .030),
        hot=([(0, 0), (.0215, 0), (.0228, .003), (.0228, .095), (.018, .112), (.0105, .125), (.0100, .150)], 1, "#b81c08", (.0120, .145, .018, "#1c7a30"), .012), soy=([(0, 0), (.027, 0), (.0285, .003), (.0285, .10), (.022, .125), (.0125, .145), (.0120, .165)], 1, "#140604", (.0140, .160, .018, "#b01810"), .020),
        bbq=([(0, 0), (.032, 0), (.036, .004), (.037, .03), (.0345, .075), (.036, .125), (.028, .155), (.016, .175), (.0145, .190)], .80, "#3a0e06", (.0165, .186, .022, "#1a1412"), .028),
        syrup=([(0, 0), (.032, 0), (.036, .004), (.037, .05), (.033, .10), (.036, .13), (.026, .165), (.014, .185), (.0135, .20)], .80, "#4a1c06", (.0155, .195, .022, "#c81c14"), .026), vinegar=([(0, 0), (.040, 0), (.0435, .004), (.0435, .13), (.036, .165), (.017, .200), (.0140, .235)], 1, "#c87818", (.0165, .228, .020, "#f0efe8"), .030),
        vegoil=([(0, 0), (.043, 0), (.047, .005), (.047, .06), (.043, .085), (.047, .115), (.047, .155), (.036, .200), (.0165, .232), (.0150, .245)], 1, "#e8b820", (.0175, .240, .022, "#c81c14"), .050), olive=([(0, 0), (.032, 0), (.034, .003), (.034, .170), (.028, .195), (.0140, .225), (.0130, .275)], 1, "#5a6410", (.0150, .262, .028, "#1a1a16"), .040),
        suds=([(0, 0), (.030, 0), (.034, .004), (.036, .05), (.031, .10), (.034, .14), (.026, .175), (.013, .190)], .62, None, (.0135, .190, .030, "#f0f0ec"), .035), sport=([(0, 0), (.034, 0), (.0365, .004), (.0365, .05), (.0345, .07), (.0365, .09), (.0365, .15), (.026, .185), (.0165, .200)], 1, None, (.0185, .198, .018, "#f08018"), .060),
        juice_o=([(0, 0), (.042, 0), (.045, .004), (.045, .13), (.036, .175), (.019, .205)], .92, "#f09010", (.021, .205, .018, "#1c7a30"), .030), juice_a=([(0, 0), (.044, 0), (.050, .005), (.050, .15), (.038, .205), (.019, .235)], 1, "#c8841c", (.021, .235, .018, "#c81c14"), .040),
        glassc=([(0, 0), (.040, 0), (.044, .004), (.045, .05), (.042, .11), (.034, .165), (.016, .200)], .62, "#2a8ad0", None, .035), bleach=([(0, 0), (.058, 0), (.064, .006), (.065, .15), (.056, .20), (.026, .245), (.020, .255)], .78, "#eef0f0", (.022, .255, .024, "#1a4aa8"), .035), honey=([(0, 0), (.026, 0), (.031, .004), (.033, .035), (.026, .07), (.030, .10), (.026, .13), (.013, .148)], .85, "#d07c0c", (.015, .148, .030, "#e8b010"), .010),
        spice=([(0, 0), (.0200, 0), (.0213, .002), (.0213, .076), (.0195, .084), (.0180, .088)], 1, None, (.0205, .086, .020, "#16130f"), .010),
        soda=([(0, .002), (.020, 0), (.040, .004), (.050, .022), (.0535, .06), (.0535, .20), (.050, .225), (.030, .275), (.0140, .298), (.0132, .312)], 1, None, (.0152, .308, .016, "#f2f0ea"), .105), water=([(0, .002), (.018, 0), (.030, .003), (.0325, .012), (.0325, .060), (.0315, .070), (.0325, .080), (.0325, .140), (.024, .172), (.0125, .188), (.0120, .200)], 1, None, (.0142, .197, .014, "#f2f4f6"), .078))
    k = next(q for q in sorted(SP, key=len, reverse=True) if key.startswith(q)); prof, sy, col, cap, z0 = SP[k]; col = col or dict(suds_l="#d8c810", suds_b="#1c78c8", sport_b="#1c50c0", sport_r="#c01c18", soda_cola="#160503", soda_lemon="#2a8a3a", soda_orange="#e06a08", soda_root="#1e0a04", soda_grape="#2a0a3c", water="#ffffff", spice_cin="#6a3412", spice_gar="#d8c69a", spice_pap="#a02a0c", spice_chi="#6a1a0a", spice_nut="#5a3a1e", spice_lem="#c8b04a", suds_g="#4cc020").get(key, "#888888"); col = dict(hot_v="#4a7a14", vinegar_w="#cfd4cc", soy_t="#2c1204", glassc_o="#f0780c", olive_b="#2c3a10").get(key, col); P = smooth(prof, 4); ccol = dict(soda_cola="#c81c14", soda_lemon="#1c8a38", soda_orange="#e87010", soda_root="#5a2c10", soda_grape="#5a1c8a").get(key, cap[3] if cap else "#ffffff"); mat = clear() if key == "water" else pet() if k not in ("ketchup", "mustard", "bbq", "bleach") else g
    with b.at((0, 0, 0), 0, (1, sy, 1)): b.lathe(P, mat, seg=36, col=hx(col), sharp=70); liquid(b, P, k, key); wraplab(b, key, P, z0, None if sy == 1 else (h * 0 + min(w, .11 if k not in ("bleach",) else .13)) / prof_r(P, z0 + h / 2) if k not in ("bbq", "syrup", "juice_o", "honey") else None)
    if cap: capr(b, cap[0], cap[1], cap[2] * (1 if k not in ("ketchup",) else 1.0), hx(ccol), k not in ("ketchup", "mustard", "suds", "honey"))
    if k in ("mustard", "honey", "suds"): b.lathe([(cap[0] * .75, cap[1] + cap[2] - .001), (.0035, cap[1] + cap[2] + .020), (0, cap[1] + cap[2] + .021)], g, seg=16, col=hx(ccol))
    if k == "glassc": w_ = hx("#e8e8e4"); r_ = hx("#c82818"); capr(b, .0175, .196, .0265, w_); b.box((.028, .085, .030), (0, -.012, .236), g, b=.008, col=w_); b.box((.018, .016, .018), (0, -.060, .238), g, b=.004, col=r_); b.box((.014, .010, .050), (0, -.034, .204), g, rot=(-24, 0, 0), b=.004, col=r_)
    if k == "bleach": b.tube([(.030, 0, .235), (.058, 0, .245), (.074, 0, .215), (.072, 0, .170), (.058, 0, .145)], [.012, .012, .0125, .0125, .012], g, seg=12, col=hx(col))
    return b
def jarp_(key, var):
    b = B(); S_ = dict(salsa=(.041, .118, "in_salsa", "#d8a018"), jam=(.0365, .108, None, "#c81c24"), pickle=(.046, .160, "in_pickle", "#e8e4d8"), olives=(.033, .125, "in_olive", "#1c6a30"), pb=(.042, .125, "in_pb", "#c81c14"), ves=(.045, .165, "in_sauce", "#c81c14"), mayo=(.043, .150, "in_mayo", "#1c50a8"), yog=(.044, .092, None, "#f2f2ee")); k = next(q for q in S_ if key.startswith(q)); r, h, c, lid = S_[k]; w, lh = (x / 1000 for x in J[key]["dims"][:2]); c = c or dict(jam_s="in_jams", jam_g="in_jamg", jam_p="in_jamp", jam_o="in_jamo", jam_b="in_jamg").get(key, "in_mayo"); lid = dict(pb_x="#1c4a9a", jam_g="#4a1c6a", jam_p="#e8a040", jam_o="#e87010", salsa_h="#1a1a1a", pickle_b="#c8921c", pickle_r="#1c4a8a", jam_b="#2a3a9a", salsa_v="#2a7a1c", ves_pes="#2c2018").get(key, lid)
    if k == "yog": P = [(0, .001), (.030, 0), (.0325, .002), (.040, h - .004), (.0425, h - .003)]; b.lathe(P, gloss(), seg=36, col=(.9, .9, .88)); capr(b, .0440, h - .006, .008, (.92, .92, .90), False); 
    else: P = smooth([(0, .002), (r * .86, 0), (r * .985, .004), (r, .012), (r, h * .72), (r * .97, h * .80), (r * .84, h * .88), (r * .82, h * .92)], 3); b.lathe(P, tg(), seg=36, uvr=TT(c), sharp=70, col=dict(salsa_v=(.42, .80, .22), ves_pes=(.62, .50, .36)).get(key, (1, 1, 1))); capr(b, r * .87, h * .90, h * .10 if k != "pb" else h * .13, hx(lid), k in ("pb", "mayo"), None)
    z0 = (h * .80 - lh) / 2 + .003 if k != "yog" else .014; wraplab(b, key, P, max(z0, .008)); return b
def milk_(key, var):
    b = B(); g = gloss(); c = (.93, .94, .92); n = 40
    def f(a, e):
        an = 2 * math.pi * a; z = [0, .004, .02, .165, .195, .222, .240, .252][min(int(e * 7), 7)] if False else np.interp(e, np.linspace(0, 1, 9), [0, .003, .02, .09, .160, .185, .212, .236, .252]); r = np.interp(e, np.linspace(0, 1, 9), [.066, .074, .0765, .0765, .0765, .070, .046, .022, .019]); q = np.interp(e, [0, .6, .85, 1], [.45, .45, .8, 1.]); x, y = math.cos(an), math.sin(an); return (math.copysign(abs(x) ** q, x) * r, math.copysign(abs(y) ** q, y) * r, z)
    b.sheet(f, n, 24, g, (0, 0, .4, .25), col=c); b.lathe([(0, .002), (.068, .002)], g, seg=24, col=c); b.tube([(.020, .02, .225), (.052, .046, .222), (.066, .060, .185), (.067, .062, .130), (.056, .052, .095)], [.012, .0125, .013, .013, .012], g, seg=10, col=c); capr(b, .0205, .246, .016, hx(dict(milk_w="#c81c24", milk_2="#1c50b8", milk_1="#1c8a3c")[key])); m_, rc = face_(key, "label"); b.card(.110, .095, (0, -.0780, .088), m_, uv=rc, t=.0003); return b
def jug_(key, var):
    b = B(); g = gloss(); c = hx(dict(dew_liq="#e8680c", dew_free="#e8eef4")[key]); P = smooth([(0, 0), (.095, 0), (.102, .006), (.104, .12), (.098, .185), (.070, .225), (.030, .245)], 4)
    with b.at((0, 0, 0), 0, (1, .56, 1)): b.lathe(P, g, seg=40, col=c, sharp=70); wraplab(b, key, P, .040, 1.75, off=.0026)
    b.tube([(.030, 0, .235), (.070, 0, .262), (.106, 0, .235), (.112, 0, .180), (.100, 0, .130)], [.014, .015, .0155, .0155, .015], g, seg=12, col=c); capr(b, .033, .238, .045, hx("#1c50b8" if key == "dew_liq" else "#2a90d0")); return b
KIND = dict(oj_carton=gable_, choc_carton=gable_, cream=gable_, towels=film_, tp12=film_, napk=film_, loafly=loaf_, loafly_w=loaf_, flour=brick_, sugar=brick_, cof_bag=brick_, cof_bag2=brick_, dew_liq=jug_, dew_free=jug_, milk_w=milk_, milk_2=milk_, milk_1=milk_)
JARS = ("salsa", "jam", "pickle", "olives", "pb_", "ves_mar", "ves_arr", "ves_pes", "mayo", "yog"); PK, SZ = {}, {}
NV = dict(can=6, box=3, bag=3, label=2)
def used_(b, key, var):
    """weeks in a shop: every one of the six variants has its own shade, handled lower edge, dust on top, plastics a little dull"""
    k = (1., .95, .89, .98, .92, .85)[var % 6]; tint = np.array(((1, 1, 1), (1, .99, .965), (1, .985, .95), (.985, .99, 1), (1, .98, .94), (1, .985, .955))[var % 6]) * k; P = np.concatenate(b.P); z0, z1 = P[:, 2].min(), P[:, 2].max(); s = sum(map(ord, key)) + var * 7
    for i, L in enumerate(b.L):
        q = P[L]; h = (q[:, 2] - z0) / max(z1 - z0, 1e-4); g = 1 - .13 * np.clip(1 - h * 7, 0, 1) + .035 * noise(q, 26., s); y = b.C[i].mean(1, keepdims=True); up = np.clip((b.N[i][:, 2] - .75) * 4, 0, 1) * np.clip((h - .8) * 5, 0, 1); g = g * (1 - (.10 + .05 * (var % 3)) * up); b.C[i] = (y + (b.C[i] - y) * (.96 - .12 * up[:, None])) * tint * np.clip(g, .6, 1.04)[:, None]
    return b
def pk(key, var=0, dk=0):
    """dk 1, 2: the same thing in the second row and behind, where hardly any light comes"""
    kd = J[key]["kind"]; var = var % NV[kd] if key not in ("towels", "tp12", "napk") else 0; var = 0 if kd == "can" and var == 4 else var; var = var % 2 if dk else var
    if (key, var, dk) not in PK:
        f = KIND.get(key) or (tin_ if kd == "can" else carton_ if kd == "box" else bag_ if kd == "bag" else jarp_ if key.startswith(JARS) else bottle_); b = used_(f(key, var), key, var); dk or gun(b, key, var)
        if dk: b.C = [c * (.58, .27)[dk - 1] for c in b.C]
        PK[key, var, dk] = [b.mesh(f"pk_{key}_{var}" + ("", "_b", "_c")[dk])]
    return PK[key, var, dk]
def size(key):
    if key not in SZ:
        c = np.concatenate([bring._co(q) for q in pk(key)])
        if key.startswith("cloud_tis"): t_ = B(); tuft(t_, J[key]["dims"][1] / 1000); c = np.concatenate([c, np.concatenate([np.asarray(q, float).reshape(-1, 3) for q in t_.P])])
        SZ[key] = tuple(float(x) for x in np.ptp(c, axis=0))
    return SZ[key]
# ---------------------------------------------------------------- shipping cartons
def ship(b, k, w, d, h, loc=(0, 0, 0), rot=0, open=0., cutf=0., col=1.):
    """kraft box with print k. open 0..1 = flaps up; cutf = front torn down to this share of the height (shelf tray)"""
    q = tg(); T_ = TT(k) if k else TT("kraft"); K_ = TT("kraft"); c = (col,) * 3; t = .004; dk = tuple(x * .55 for x in c)
    with b.at(loc, rot):
        hf = h * cutf if cutf else h; sub = lambda r, f: (r[0], r[1], r[2], r[1] + (r[3] - r[1]) * f)
        def wall(p0, du, H, rc, bow=.003):
            du = np.array(du, float); n = np.array([du[1], -du[0]]) / np.linalg.norm(du); j = Rn.uniform(-.004, .004)
            for sg, cc, mm in ((1, c, rc), (-1, dk, K_)): b.sheet(lambda a, e: ((p0[0] + du[0] * (a if sg > 0 else 1 - a) + n[0] * (sg * t / 2 + bow * math.sin(math.pi * a) * math.sin(math.pi * e) + j * e)), p0[1] + du[1] * (a if sg > 0 else 1 - a) + n[1] * (sg * t / 2 + bow * math.sin(math.pi * a) * math.sin(math.pi * e) + j * e), H * e + (.006 * math.sin(a * 23) * math.sin(a * 9) * e if cutf and H < h else 0)), 8 if cutf else 4, 4, q, mm, col=cc)
            b.sheet(lambda a, e: (p0[0] + du[0] * a + n[0] * (.5 - e) * t, p0[1] + du[1] * a + n[1] * (.5 - e) * t, H + (.006 * math.sin(a * 23) * math.sin(a * 9) if cutf and H < h else 0)), 8 if cutf else 1, 1, q, (K_[0], K_[1], K_[2], K_[1] + .002), col=tuple(1.15 * x for x in c))
        wall((-w / 2, -d / 2), (w, 0), hf, sub(T_, hf / h)); wall((w / 2, -d / 2), (0, d), h if not cutf else h, T_ if d > .2 else K_); wall((w / 2, d / 2), (-w, 0), h, T_); wall((-w / 2, d / 2), (0, -d), h, K_)
        b.box((w - .004, d - .004, t), (0, 0, t / 2), q, b=.0005, uv=K_, col=dk)
        if not open and not cutf:
            for s in (-1, 1): b.sheet(lambda a, e: ((a - .5) * w, s * (d / 2 - (d / 2 - .002) * e), h + .001 + .004 * e * (1 - e) * 4 + Rn.uniform(0, .0004)), 2, 3, q, K_ if s > 0 else (K_[2], K_[3], K_[0], K_[1]), col=c) if s < 0 else b.sheet(lambda a, e: ((.5 - a) * w, s * (d / 2 - (d / 2 - .002) * e), h + .001 + .004 * e * (1 - e) * 4), 2, 3, q, K_, col=c)
            b.box((w * 1.0, .050, .0006), (0, 0, h + .0035), gloss(), b=.0002, col=hx("#a8814e", 1.1)); [b.box((.0006, .050, .06), (s * (w / 2 + .0045), 0, h - .028), gloss(), b=.0002, col=hx("#a8814e", 1.1)) for s in (-1, 1)]
        elif open:
            for (x, y, wx, a0) in ((0, -d / 2, w, 0), (w / 2, 0, d, 90), (0, d / 2, w, 180), (-w / 2, 0, d, 270)):
                an = math.radians(open * Rn.uniform(105, 165)); L = min(d, w) * .48
                with b.at((x, y, h), a0): b.sheet(lambda a, e: ((a - .5) * (wx - .006), -math.sin(an) * L * e - .004 * math.sin(a * 3), math.cos(an) * L * e + .01 * e * math.sin(a * 2.5)), 3, 3, q, K_, col=c, two=t)
def clam(b, key, loc, rot=0, n=4, w=.19, d=.13, h=.075, gl=None):
    """clear hinged box with scanned bakery goods; gl = builder for the clear parts"""
    ms = bring.get(key); a, c, e = bring.dims(ms); gl = gl or b
    with b.at(loc, rot):
        nx = max(1, int(w * .92 / a)); ny = max(1, int(d * .92 / c)); i = 0
        for y in range(ny):
            for x in range(nx): b.add(ms, ((x + .5 - nx / 2) * a * .98, (y + .5 - ny / 2) * c * .98, .003), (0, 0, Rn.uniform(0, 360)))
        q = tg(); b.card(.062, .042, (Rn.uniform(-.02, .02), -d * .12, h + .0045), q, rot=(-90, 0, Rn.gauss(0, 8)), uv=TT(f"t{Rn.randrange(40)}"), t=.0002)
    with gl.at(loc, rot): rbox(gl, (w, d, h * .52), lambda f: (clear(), (0, 0, .1, .1)), .014, (.002, .002, 0), (4, 4, 4)); gl.lathe([(0, h), (w * .46, h), (w * .50, h * .97), (w * .53, h * .55), (w * .56, h * .53)], clear(), seg=4) if False else None
    with gl.at((*loc[:2], loc[2] + h * .53), rot): rbox(gl, (w, d, h * .47), lambda f: (clear(), (0, 0, .1, .1)), .014, (.002, .002, .001), (4, 4, 4)); gl.box((w + .018, d + .018, .0018), (0, 0, 0), clear(), b=.0005)
if __name__ == "__main__":      # contact sheet: ./bl.sh - packs.py [name part ...] -> checks/SHOPS/packs_N.jpg
    import time; t = time.time(); a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; S = Shop("PACKTEST"); keys = [k for k in J if not a or any(q in k for q in a)]; x = z = 0; row = []
    bad = []
    for k in keys:
        try: size(k); pk(k, 1); pk(k, 2)
        except Exception as e: import traceback; bad.append(k); print("BY FAILED", k, repr(e), " | ".join(q.strip()[:160] for q in traceback.format_exc().splitlines()[-7:-1]))
    keys = [k for k in keys if k not in bad]; order = sorted(keys, key=lambda k: (J[k]["kind"], -size(k)[2])); HH = 0; W_ = 2.6
    for k in order:
        w, d, h = size(k); w = max(w, .05)
        for v in range(2 if J[k]["kind"] != "label" else 1):
            if x + w > W_: x = 0; z -= HH + .03; HH = 0
            HH = max(HH, h) if HH else h; S.put(pk(k, v), (x + w / 2, 0, z - 0), 0); row.append(1); x += w + .012
    # shelves are placed after the fact: each row hangs from its own base line
    tot = -z; sc = bpy.context.scene; print("BY sizes", {k: tuple(round(q, 3) for q in size(k)) for k in order[:0]}); n = sum(len(q.polygons) for v in PK.values() for q in v); print("BY meshes", len(PK), "quads", n, round(time.time() - t, 1), "s")
    [S.obj(q) for q in []]; bg = bpy.data.worlds.new("w"); sc.world = bg; bg.use_nodes = True; nd = next(n for n in bg.node_tree.nodes if n.type == "BACKGROUND"); nd.inputs[0].default_value = (.6, .7, .8, 1); nd.inputs[1].default_value = .35; l = bpy.data.lights.new("k", "AREA"); l.energy = 60; l.size = 1.2; o = bpy.data.objects.new("k", l); sc.collection.objects.link(o); o.location = (.2, -2.2, 1.4); o.rotation_euler = (Vector((1.3, 0, -tot / 2)) - o.location).to_track_quat("-Z", "Y").to_euler(); cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; top = max(size(k)[2] for k in order[:3]); cam.location = (W_ / 2, -6, (top - tot) / 2 + 1.0); cam.rotation_euler = (Vector((W_ / 2, 0, (top - tot) / 2)) - cam.location).to_track_quat("-Z", "Y").to_euler(); H_ = tot + top + .06; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(W_ + .1, H_); sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices(); [setattr(d, "use", d.type == "OPTIX") for d in p.devices]; sc.cycles.device = "GPU"; sc.cycles.samples = 48; sc.cycles.use_denoising = True; sc.render.resolution_x = int(2400 * min(1, (W_ + .1) / H_)) if H_ > W_ else 2400; sc.render.resolution_y = int(2400 * min(1, H_ / (W_ + .1))) if H_ < W_ else 2400; sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = .6; sc.render.image_settings.file_format = "JPEG"; sc.render.filepath = ROOT + "/checks/SHOPS/packs_" + (a[0] if a else "all") + ".jpg"; bpy.ops.render.render(write_still=True); print("BY picture", round(time.time() - t, 1), "s")
