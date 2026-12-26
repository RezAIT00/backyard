"""what stands in the hall, study and laundry. Called by build.py. Film things come from the publish files, bought-in things through SHOPS' bring.py (bringlist.py)"""
import bpy, bmesh, math, re, numpy as np
from mathutils import Matrix, Vector
import bringlist; from bringlist import bring; import shellkit as K; from shellkit import kit, ROOT; from kit import MB, box, solid, sweep, lathe, rrect; import uemat, mend
R = np.random.default_rng(11); HEAVY = 25000
def run(C, g):
    HX0, HX1, HY1, EX0, SX0, SX1, EX1, FY, SE, X0, FD, HZ, STY, STZ, TR, UPZ, LY = (g[k] for k in "HX0 HX1 HY1 EX0 SX0 SX1 EX1 FY SE X0 FD HZ STY STZ TR UPZ LY".split()); named = g["named"]; cnt = {}
    def put(key, at, rz=0, name=None, col=0, s=1., rx=0, ry=0, mirror=False, fix=None):
        out = []
        for i, m in enumerate(bring.get(key)):
            if mirror or fix:
                k = f"{m.name}_{'m' if mirror else ''}{fix.__name__ if fix else ''}"; q = bpy.data.meshes.get(k)
                if q is None:
                    q = m.copy(); q.name = k
                    if mirror: q.transform(Matrix.Diagonal((-1, 1, 1, 1))); q.flip_normals()
                    if fix: fix(q)
                m = q
            n = name or key; cnt[n] = cnt.get(n, 0) + 1; o = bpy.data.objects.new(f"HALL_{n}_{cnt[n]}", m); C.objects.link(o); o.matrix_world = Matrix.Translation(at) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Rotation(math.radians(rx), 4, "X") @ Matrix.Rotation(math.radians(ry), 4, "Y") @ Matrix.Scale(s, 4); o["ue_col"] = col; o["solo"] = 1; out.append(o)
        return out
    def lay(name, to):
        """loose sheets and pads that lie in a perfect grid: each (its middle x, y) gets a new middle, height above its old one and angle"""
        o = bpy.data.objects[name]; bpy.context.view_layer.update(); o.data = o.data.copy(); w = mend.world(o).astype(float); l = mend.parts(o.data); n = 0
        for i in np.unique(l):
            k = l == i; c = (w[k].min(0) + w[k].max(0)) / 2; t = min(to, key=lambda q: math.hypot(q[0] - c[0], q[1] - c[1])); assert math.hypot(t[0] - c[0], t[1] - c[1]) < .02, (name, c); x, y, z, g = to[t]; g = math.radians(g); p = w[k] - c; w[k] = np.stack([p[:, 0] * math.cos(g) - p[:, 1] * math.sin(g) + x, p[:, 0] * math.sin(g) + p[:, 1] * math.cos(g) + y, w[k][:, 2] + z], 1); n += 1
        assert n == len(to), n; mend.put_back(o, w)
    def only(name, keep):
        """leaves of a set of loose things only those whose box (lo, hi) in the room passes keep()"""
        o = bpy.data.objects[name]; o.data = o.data.copy(); b = bmesh.new(); b.from_mesh(o.data); seen, bad, n = set(), [], 0
        for v in b.verts:
            if v in seen: continue
            q, st_ = [], [v]; seen.add(v)
            while st_:
                w = st_.pop(); q.append(w)
                for e in w.link_edges:
                    x = e.other_vert(w)
                    if x not in seen: seen.add(x); st_.append(x)
            p = [o.matrix_world @ w.co for w in q]; l, u = (Vector([f(a[i] for a in p) for i in range(3)]) for f in (min, max))
            if keep(l, u): n += 1
            else: bad += q
        bmesh.ops.delete(b, geom=bad, context="VERTS"); b.to_mesh(o.data); b.free(); print(name, "pieces kept", n); assert n
    def film(area, rx, M, col=0, join=None):
        """copies objects of the film to another place"""
        with bpy.data.libraries.load(f"{ROOT}/scene/backyard-pov-scene/publish/{area}.blend") as (a, b): b.objects = [n for n in a.objects if re.search(rx, n)]
        obs = [o for o in b.objects if o and o.type == "MESH"]; out = []; [bpy.context.scene.collection.objects.link(o) for o in obs]; bpy.context.view_layer.update()
        for o in obs:
            W = o.matrix_world.copy(); o.parent = None; o.animation_data_clear(); bpy.context.scene.collection.objects.unlink(o); C.objects.link(o); o.matrix_world = M @ W; o.name = "HALL_" + o.name.replace(area + "_", ""); o["ue_col"] = col; out.append(o)
            if join: o["ue_join"] = join
        return out
    oak = lambda n, t=(.62, .50, .40), sz=1.1: uemat.tile(n, "fine_grained_wood", size=sz, tint=t, rough_add=-.05)
    oak("HALL_top", (.66, .52, .40)); oak("HALL_darkwood", (.34, .24, .18)); T = "SHELL_trim"
    def fin(mb, n, col=1): o = named(mb.obj(C, 40), "HALL_" + n); o["ue_col"] = col; return o
    turn = lambda cx, cy: Matrix.Translation((cx, cy, 0)) @ Matrix.Rotation(math.pi, 4, "Z")
    # ------------------------------------------------ entry: peg rail, coats, shoe rack
    m = MB("pegs"); box(m, EX0, EX0 + .020, -6.52, -5.84, 1.60, 1.69, T, .003, 3, dirt=.3)
    pegs = (-6.44, -6.28, -6.12, -5.95)
    for y in pegs: lathe(m, [(0, 0), (.0115, 0), (.0105, .030), (.0085, .046), (.0135, .058), (.0145, .068), (.010, .075), (0, .077)], (EX0 + .019, y, 1.645), "HALL_oak", 20, axis=0)
    fin(m, "pegs", 0)
    def hang(me):
        """a jacket modelled with its arms out -> hanging from one point at the collar"""
        n = len(me.vertices); a = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", a); a = a.reshape(-1, 3); top = a[:, 2].max(); x, y, z = a.T.copy(); ax = np.abs(x); sg = np.sign(x); sh, sz_ = .185, top - .135; t = np.clip((ax - .15) / .13, 0, 1); t = t * t * (3 - 2 * t); th = np.radians(64) * t; dx, dz = ax - sh, z - sz_
        nx = np.where(ax > .15, sh + dx * np.cos(th) + dz * np.sin(th), ax); nz = np.where(ax > .15, sz_ - dx * np.sin(th) + dz * np.cos(th), z); dr = np.clip(nx / .32, 0, 1) ** 1.6; nz = nz - .085 * dr; nx = nx * (.80 - .10 * np.clip((sz_ - nz) / .5, 0, 1)); y = y * .72 - .035 * dr + .012 * np.sin(nx * 34 + nz * 9) * np.clip((sz_ - nz) * 3, 0, 1); a = np.stack([sg * nx, y, nz], 1); me.vertices.foreach_set("co", a.ravel()); me.update()
        if me.has_custom_normals: me.normals_split_custom_set([(0, 0, 0)] * len(me.loops))
    put("h_coat", (EX0 + .148, -6.37, .66), 90, "coat"); put("h_puff", (EX0 + .15, -6.02, .93), 84, "puffer", fix=hang); put("h_cord", (EX0 + .27, -6.13, .885), 97, "corduroy", fix=hang)
    m = MB("shoerack"); y0, y1 = -6.54, -5.82
    for y in (y0, y1 - .022): box(m, EX0 + .032, EX0 + .322, y, y + .022, 0, .40, "HALL_top", .003)
    for z in (.10, .378):
        for k in range(5): box(m, EX0 + .036 + k * .058, EX0 + .036 + k * .058 + .048, y0 + .021, y1 - .021, z, z + .016, "HALL_top", .002)
    fin(m, "shoerack")
    pair = lambda k, x, y, z, rz, d=.105, n="shoe": (put(k, (x, y - d / 2, z), rz + R.uniform(-5, 5), n), put(k, (x + R.uniform(-.015, .015), y + d / 2, z), rz + R.uniform(-7, 7), n, mirror=True))
    pair("h_shoe", EX0 + .18, -6.40, .116, 90); pair("h_sneak", EX0 + .18, -6.15, .116, 0, .115); pair("h_white", EX0 + .18, -5.93, .116, 90, .125); put("h_oldshoes", (EX0 + .17, -6.33, .394), 90, "boots"); pair("h_kid", EX0 + .15, -5.98, .394, 0, .085); pair("h_boot", .64, -8.62, .0, 60, .14)
    # ------------------------------------------------ entry: console with post, phone, keys; mirror
    m = MB("console"); x0, x1, y1, y0 = .86, 1.90, HY1 - .012, HY1 - .345; box(m, x0 - .02, x1 + .02, y0 - .02, y1, .772, .798, "HALL_top", .005, 3)
    for x in (x0, x1 - .040):
        for y in (y0, y1 - .055): solid(m, [(x, y), (x + .040, y), (x + .040, y + .040), (x, y + .040)], 0, .772, 2, T, .002, 2, dirt=.5)
    box(m, x0 + .036, x1 - .036, y0 + .006, y0 + .024, .655, .772, T, .0015); box(m, x0 + .036, x1 - .036, y1 - .035, y1 - .018, .655, .772, T, .0015); [box(m, x + .008, x + .026, y0 + .036, y1 - .05, .655, .772, T, .0015) for x in (x0, x1 - .036)]
    for a, b in ((x0 + .06, (x0 + x1) / 2 - .012), ((x0 + x1) / 2 + .012, x1 - .06)): box(m, a, b, y0 - .006, y0 + .010, .672, .758, T, .003, 3); lathe(m, [(0, 0), (.006, 0), (.006, .008), (.012, .014), (.0135, .020), (.009, .026), (0, .027)], ((a + b) / 2, y0 - .005, .715), "SHELL_brass", 24, axis=1, sgn=-1)
    fin(m, "console"); tz = .798; put("h_phone", (1.66, HY1 - .19, tz), 8, "phone"); put("bowl_a", (1.02, HY1 - .17, tz), 20, "bowl", s=.55); film("PROPS", r"^PROPS_keys$", Matrix.Translation((1.02, HY1 - .17, tz + .035)) @ Matrix.Rotation(math.radians(82), 4, "X") @ Matrix.Translation((.77, .21, -1.515)))
    film("PROPS", r"^PROPS_envelope", Matrix.Translation((1.34, HY1 - .20, tz - .919)) @ Matrix.Rotation(math.radians(64), 4, "Z") @ Matrix.Translation((-1.94, .46, 0)), join="HALL_post")
    mi = put("mirror", (1.38, HY1 - .0155, .98), 0, "mirror", s=1.12)
    for o in mi: print("mirror mats", [q.name for q in o.data.materials])
    put("plant_c", (1.86, HY1 - .20, tz), 40, "succulent", s=.72)
    # door mat from the film's back door, turned round like the door
    film("PROPS", r"^PROPS_(mat_back|coir|straw)", turn(FD, -9.4), join="HALL_doormat")
    # ------------------------------------------------ stairs: things on their way up, never tidied
    st = lambda i: STZ * (i + 1); yn = lambda i: STY + i * TR + TR * .5; xm = (SX1 + EX1) / 2
    put("h_alarm", (xm + .30, yn(2) + .02, st(2)), -20, "alarm"); pair("h_sneak", xm - .27, yn(3), st(3), 88, .11, "shoe"); put("jug_clay", (xm + .30, yn(4), st(4)), 30, "jug", s=.8)
    put("h_box", (xm + .10, -5.42, UPZ + .01), 12, "box", s=.95); put("h_box", (xm - .20, -5.17, UPZ + .01), -24, "box", s=.62); put("wicker_b", (xm + .24, yn(6), st(6)), 0, "wicker", s=.55)
    # ------------------------------------------------ wall under the stairs: pictures; corridor
    picture(C, "HALL_map", ROOT + "/assets/house/map.png", (SX0, -6.49, 1.55), (-1, 0, 0), .92, .69)
    # ------------------------------------------------ study
    m = MB("desk"); cx, d0, d1, h = -2.20, FY + .06, FY + .73, .735; w = .74; box(m, cx - w, cx + w, d0, d1, h, h + .030, "HALL_top", .004, 3)
    for x in (cx - w + .02, cx + w - .075): [solid(m, [(x, y), (x + .055, y), (x + .055, y + .055), (x, y + .055)], 0, h, 2, "HALL_darkwood", .003, 2) for y in (d0 + .02, d1 - .075)]
    box(m, cx - w + .07, cx + w - .07, d0 + .03, d0 + .05, h - .40, h, "HALL_darkwood", .002); box(m, cx - w + .07, cx + w - .07, d1 - .045, d1 - .025, h - .085, h, "HALL_darkwood", .002); [box(m, x, x + .02, d0 + .07, d1 - .07, h - .085, h, "HALL_darkwood", .002) for x in (cx - w + .03, cx + w - .05)]
    a, b = cx + w - .50, cx + w - .085; box(m, a, a + .018, d0 + .05, d1 - .03, .12, h, "HALL_darkwood", .002); box(m, a, b, d0 + .05, d1 - .03, .12, .138, "HALL_darkwood", .002)
    for i, (z0, z1) in enumerate(((.145, .37), (.378, .548), (.556, .645))): box(m, a + .004, b, d1 - .032, d1 - .010, z0, z1, "HALL_top", .003, 2); lathe(m, [(0, 0), (.006, 0), (.006, .010), (.014, .018), (.015, .024), (.009, .030), (0, .031)], ((a + b) / 2, d1 - .011, (z0 + z1) / 2), "SHELL_brass", 24, axis=1)
    fin(m, "desk"); h += .030; put("h_laptop", (cx + .06, FY + .40, h), 176, "laptop", s=.62); put("lamp_desk", (cx - .56, FY + .30, h), 215, "desklamp"); put("h_globe", (cx + .56, FY + .26, h), 60, "globe"); put("h_notes", (cx + .43, FY + .52, h + .0012), 97, "notes", s=.62); only("HALL_notes_1", lambda l, u: l.y > -8.92 and u.y < -8.50); lay("HALL_notes_1", {(-1.889, -8.638): (-1.862, -8.632, 0, -8), (-1.673, -8.612): (-1.855, -8.639, .0068, -3.5), (-1.863, -8.823): (-1.620, -8.712, .0004, 13), (-1.647, -8.796): (-1.606, -8.704, .0010, -6)}); put("h_binder", (cx - .36, FY + .55, h), 170, "binder", s=.72); film("PROPS", r"^PROPS_(mug|mug_handle|coffee)$", Matrix.Translation((cx + .36 + 1.945, FY + .24 + 2.89, h - .420)), join="HALL_mug")
    put("chair_paint_a", (cx + .10, FY + 1.02, 0), 24, "chair", col=1)
    rug = MB("rug"); kit.rng = np.random.default_rng(3); uemat.tile("HALL_rug", "quatrefoil_jacquard_fabric", size=1.5, tint=(.62, .42, .34), rough_add=.15); box(rug, -3.05, -1.25, -7.95, -6.45, .0, .009, "HALL_rug", .003); fin(rug, "studyrug", 0)
    put("bookshelf_worn", (X0 + .235, -7.73, 0), 90, "bookcase", col=1, s=.96); put("armchair_mid", (-3.02, -6.36, 0), 47, "lounge", col=1); put("plant_a", (-3.28, FY + .33, 0), 15, "plant", s=1.05); put("h_guitar", (-1.22, HY1 - .17, .02), 180, "guitar", rx=-9); put("drawer_vintage", (-2.06, HY1 - .30, 0), 0, "cards", col=1, s=.52); put("frame_d", (-2.06, HY1 - .011, 1.30), 0, "landscape", s=1.05); put("radio", (-2.18, HY1 - .27, .565), 4, "radio", s=.85); put("vase_b", (-1.78, HY1 - .27, .565), 0, "vase", s=.8)
    put("h_box", (-1.17, FY + .33, 0), 8, "box"); put("h_box", (-1.16, FY + .34, .36), -14, "box", s=.8)
    # books: the film's, in another order, spines to the room
    books = film("PROPS", r"^PROPS_book_(hard|soft)cover", Matrix.Identity(4), join="HALL_books"); up = []
    for o in books:
        c = np.array([o.matrix_world @ Vector(q) for q in o.bound_box]); lo, hi = c.min(0), c.max(0); s = hi - lo
        if s[0] < .07 and s[2] > .16: up.append((o, lo, hi))
        else: bpy.data.objects.remove(o)
    R.shuffle(up); sh = shelves(C, "HALL_bookcase"); print("shelves", sh, "books", len(up)); xw = X0 + .235; yb = -7.73; i = 0
    more = []
    for o, lo, hi in up:                                                          # each book four times, far apart: the upper shelves were half empty
        for _ in range(3): q = o.copy(); q["ue_join"] = "HALL_books"; C.objects.link(q); more.append((q, lo, hi))
    R.shuffle(more); up = up + more
    for j, (z, free) in enumerate(sh[:-1]):
        y = yb - .58 + (R.uniform(0, .10) if j != 4 else .52); stop = y + (R.uniform(.62, .95) if j < 5 else .30)
        while y < min(stop, yb + .56) and i < len(up):
            o, lo, hi = up[i]; i += 1
            if hi[2] - lo[2] > free - .015: bpy.data.objects.remove(o); continue
            c = Vector(((lo[0] + hi[0]) / 2, hi[1], lo[2])); th = hi[0] - lo[0]; o.matrix_world = Matrix.Translation((xw + .10 + R.uniform(-.012, .012), y + th / 2, z)) @ Matrix.Rotation(math.radians(-90), 4, "Z") @ Matrix.Translation(-c) @ o.matrix_world; y += th + .0012
    for o, _, _ in up[i:]: bpy.data.objects.remove(o)
    put("vase_c", (xw + .03, yb - .36, sh[4][0]), 0, "vase", s=.6); put("h_binder", (xw + .02, yb + .26, sh[5][0]), 100, "binder", s=.7); put("clock_mantel", (xw + .03, yb + .02, sh[5][0]), 90, "clock", s=.62); put("h_kid", (xw + .04, yb + .47, sh[5][0]), 30, "keepsake", s=.8)
    put("h_box", (xw, yb + .30, sh[-1][0]), 80, "box", s=.7); put("basket_oval", (xw - .01, yb - .32, sh[-1][0]), 90, "basket", s=.9)
    # curtains of the living room window, same size window
    film("LIVING", r"^LIVING_curtain", turn(-4.5, -9.4), join=None)
    # ------------------------------------------------ laundry cupboard
    put("h_washer", (-.33, FY + .385, 0), -90, "washer", col=1); m = MB("lshelf")
    for z in (1.42, 1.86): box(m, HX0 + .002, HX1 - .002, FY + .002, FY + .30, z, z + .022, T, .002, dirt=.3); [box(m, x, x + .02, FY + .004, FY + .24, z - .035, z, T, .002) for x in (-.55, .10)]
    fin(m, "lshelf"); z = 1.442
    for k, x, s in (("h_clean", -.62, 1), ("h_bleach", -.49, 1), ("h_clean5", -.33, 1), ("h_bleach", -.15, .95), ("wicker_a", .14, .6)): put(k, (x, FY + .15, z), R.uniform(-25, 25), k[2:], s=s)
    put("h_box", (-.45, FY + .16, z + .44), 88, "box", s=.55); put("h_box", (.02, FY + .16, z + .44), 95, "box", s=.6); put("h_basket", (-.33, FY + .36, 1.0), 4, "basketwash", s=.68); put("h_broom", (.20, FY + .40, 0), 200, "broom", s=1.05)
    for o in C.objects: 
        if o.name.startswith("HALL_books") or o.get("ue_join") == "HALL_books": o["ue_col"] = 0
def picture(C, name, img, c, n, w, h, fw=.022):
    """framed print on a wall. c = centre on the wall, n = wall normal (x or y axis), w x h of the print"""
    m = MB("picframe"); n = Vector(n); up = Vector((0, 0, 1)); r = up.cross(n); c = Vector(c); W2, H2 = w / 2 + .045, h / 2 + .045; prof = [(0, .001), (0, .020), (.004, .025), (.012, .026), (.018, .022), (.021, .016), (.021, .001)]      # mat 45 mm wide
    P = lambda a, b: c + r * a + up * b; k = kit
    for p0, p1, A in ((P(-W2, -H2), P(-W2, H2), -r), (P(W2, -H2), P(W2, H2), r), (P(-W2, -H2), P(W2, -H2), -up), (P(-W2, H2), P(W2, H2), up)): sweep(m, prof, p0, p1, A, n, "HALL_darkwood", -1, 1, closed=False)
    o = m.obj(C, 40); o.name = name + "_frame"; o["ue_col"] = 0; uemat.flat("HALL_mat", (.72, .70, .63), rough=.9)
    for nm, a, b, d, mt in ((name + "_mat", W2, H2, .006, "HALL_mat"), (name + "_print", w / 2, h / 2, .0068, None)):
        me = bpy.data.meshes.new(nm); me.from_pydata([P(-a, -b) + n * d, P(a, -b) + n * d, P(a, b) + n * d, P(-a, b) + n * d], [], [(0, 1, 2, 3)]); u = me.uv_layers.new(name="UVMap"); [setattr(l, "uv", q) for l, q in zip(u.data, ((0, 0), (1, 0), (1, 1), (0, 1)))]; q = bpy.data.objects.new(nm, me); C.objects.link(q); q["ue_col"] = 0
        me.materials.append(bpy.data.materials[mt] if mt else uemat.tile(nm, files=dict(base=img), size=1, var=0, rough_add=-.55))
def shelves(C, prefix):
    """heights of the boards of a placed bookcase and the free height above each"""
    z = []
    for o in C.objects:
        if not o.name.startswith(prefix): continue
        me = o.data
        for p in me.polygons:
            n = (o.matrix_world.to_3x3() @ p.normal).normalized()
            if n.z > .97 and p.area > .02: z.append(round((o.matrix_world @ p.center).z, 3))
    z = sorted(set(z)); out = []
    for q in z:
        if not out or q - out[-1] > .08: out.append(q)
        else: out[-1] = max(out[-1], q)
    return [(a, (b - a - .03) if b else .5) for a, b in zip(out, out[1:] + [None])]
