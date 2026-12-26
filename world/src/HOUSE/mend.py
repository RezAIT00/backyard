"""mend.py  repairs of single things in the film's own models that nobody saw from the film's camera path (WORLD's faults HOME 2 to 6 and 8). Called by prep.py. Test: bl.sh PUBLISH.blend mend.py AREA (prints only)"""
import bpy, bmesh, sys, os, re, math, numpy as np; from mathutils import Vector; from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from edge import unfold
def say(*a): print("P mend", *a, flush=True)
def world(o): v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def put_back(o, w): assert not o.data.shape_keys, o.name + ": shape keys win over moved points, call bare() first"; Mi = np.linalg.inv(np.array(o.matrix_world)); o.data.vertices.foreach_set("co", (w @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32).ravel()); o.data.update()
def parts(me):
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); l = np.arange(n)
    while True:
        m = np.minimum(l[e[:, 0]], l[e[:, 1]]); k = l.copy(); np.minimum.at(k, e[:, 0], m); np.minimum.at(k, e[:, 1], m); k = k[k]
        if (k == l).all(): return np.unique(l, return_inverse=True)[1]
        l = k
def of(me, mat):                                                                 # points of all faces with this material
    i = {j for j, m in enumerate(me.materials) if m and m.name == mat}; assert i, mat; k = np.zeros(len(me.vertices), bool); [k.__setitem__(list(f.vertices), True) for f in me.polygons if f.material_index in i]; return k
def knobs(name, turn):
    """the film's knobs start behind the drawer fronts: 1 to 31 mm sunk. Every knob's foot now touches the wood in front of it. turn: knobs with y above this look to -y, the others to -x"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o); k = of(me, "KITCHEN_knob"); l = parts(me); F = [tuple(f.vertices) for f in me.polygons if not k[f.vertices[0]]]; T = BVHTree.FromPolygons([Vector(p) for p in w.tolist()], F); d_ = []
    for i in np.unique(l[k]):
        q = l == i; lo, hi = w[q].min(0), w[q].max(0); c = (lo + hi) / 2; ax = 1 if c[1] > turn else 0
        if (hi - lo).max() > .046 or (hi - lo).min() < .024: continue                # hinges have the same metal
        o_ = [0, 0, 0]; o_[ax] = -1.; h = []
        for a, b in ((0, 0), (.007, 0), (-.007, 0), (0, .007), (0, -.007)):
            p = c.copy(); p[ax] -= .12; p[1 - ax] += a; p[2] += b; hit = T.ray_cast(Vector(p), Vector([-x for x in o_]), .2)
            if hit[0]: h.append(hit[0][ax])
        assert len(h) == 5, (name, c); s = float(np.median(h)); d = s + .0008 - hi[ax]; w[q, ax] += d; d_.append(-d * 1000)
    put_back(o, w); say(name, "knobs", len(d_), "came forward by mm", np.round(sorted(d_), 1).tolist()); assert 8 < len(d_) < 40 and -12 < min(d_) and max(d_) < 40
def under(name, cloth, mat, edge=.045):
    """piping of a seat cushion that comes out through the blanket on it: pushed in until it is under the cloth, softly along the seam"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o).astype(float); k = np.nonzero(of(me, mat))[0]; dg = bpy.context.evaluated_depsgraph_get(); e = bpy.data.objects[cloth].evaluated_get(dg); m = e.to_mesh(); M = np.array(e.matrix_world); v = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", v); v = v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    T = BVHTree.FromPolygons([Vector(p) for p in v.tolist()], [tuple(f.vertices) for f in m.polygons]); lo, hi = w.min(0), w.max(0); p = w[k]; inn = np.zeros_like(p); inn[:, 0] = np.where(hi[0] - p[:, 0] < edge, -1., 0) + np.where(p[:, 0] - lo[0] < edge, 1., 0); inn[:, 1] = np.where(hi[1] - p[:, 1] < edge, -1., 0) + np.where(p[:, 1] - lo[1] < edge, 1., 0); inn[:, 2] = np.where(p[:, 2] > (lo[2] + hi[2]) / 2, -.9, .9); inn /= np.linalg.norm(inn, axis=1, keepdims=True)
    need = np.zeros(len(p))
    for i in range(len(p)):
        a, n = Vector(p[i]), Vector(inn[i]); h = T.ray_cast(a, n, .022)
        if not h[0] or T.ray_cast(a - n * .0002, -n, .06)[0]: continue            # cloth outside of it: already covered
        t = h[3]; g = T.ray_cast(h[0] + n * .0002, n, .012); need[i] = (t + g[3] + .0002 if g[0] else t) + .002
    c = (lo + hi) / 2; u = np.arctan2(p[:, 1] - c[1], p[:, 0] - c[0]); top = p[:, 2] > c[2]; n_ = 720; b = np.floor((u + math.pi) / (2 * math.pi) * n_).astype(int) % n_; g = np.arange(-9, 10); G = np.exp(-.5 * (g / 3.) ** 2); G /= G.sum()
    for up in (True, False):
        z = top == up; d = np.zeros(n_); np.maximum.at(d, b[z], need[z]); d = np.max([np.roll(d, i) for i in range(-7, 8)], 0); d = sum(np.roll(d, int(i)) * f for i, f in zip(g, G)); p[z] += inn[z] * d[b[z], None]; say(name, "upper" if up else "lower", "piping: points outside the blanket", int((need[z] > 0).sum()), "of", int(z.sum()), "deepest mm", round(float(d.max() * 1000), 1))
    w[k] = p; r = 0; no = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("normal", no); no = no.reshape(-1, 3) @ np.linalg.inv(np.array(o.matrix_world)[:3, :3]); no /= np.linalg.norm(no, axis=1, keepdims=True) + 1e-9; s = np.ones(len(w), bool); s[k] = False
    for i in np.nonzero(s)[0]:                                                   # the cushion itself
        a, n = Vector(w[i]), Vector(-no[i]); h = T.ray_cast(a, n, .010)
        if h[0] and not T.ray_cast(a - n * .0002, -n, .06)[0]: w[i] += -no[i] * (h[3] + .004); r += 1
    say(name, "cushion points outside", r); put_back(o, w); e.to_mesh_clear()
def bare(o, fr=1):
    """wind lives in shape keys, and those win over points moved by hand. Takes the shape of the exporter's frame and drops keys and drivers"""
    if not o.data.shape_keys: return
    sc = bpy.context.scene; sc.frame_set(fr); mods = [(m, m.show_viewport) for m in o.modifiers]; [setattr(m, "show_viewport", False) for m in o.modifiers]; bpy.context.view_layer.update(); e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); n = len(o.data.vertices); assert len(e.data.vertices) == n, (len(e.data.vertices), n)
    v = np.empty(n * 3, np.float32); e.data.vertices.foreach_get("co", v); b = np.empty(n * 3, np.float32); o.data.vertices.foreach_get("co", b); k = [q.name for q in o.data.shape_keys.key_blocks]; o.shape_key_clear(); o.data.animation_data_clear(); o.data.vertices.foreach_set("co", v); o.data.update(); [setattr(m, "show_viewport", s) for m, s in mods]; assert not o.data.shape_keys; say(o.name, "shape keys taken off", k, "largest move mm", round(float(np.abs(v - b).max()) * 1000, 1))
def curtain(name, rows=152):
    o = bpy.data.objects[name]; o.data = o.data.copy(); bare(o); w = world(o); assert len(w) % rows == 0; G, m = unfold(w.reshape(rows, -1, 3)); put_back(o, G.reshape(-1, 3)); say(name, "edge laid open from column", m, "x max", round(float(G[..., 0].max()), 3))
def cable(name, ring=8, z=.0009, below=.02):
    """rings of a cable that lies on the floor and dipped under it"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); w = world(o); n = len(w) // ring; assert n * ring == len(w), len(w); R = w.reshape(n, ring, 3); assert np.linalg.norm(R - R.mean(1, keepdims=True), axis=2).max() < .006, name
    up = np.maximum(z - R[:, :, 2].min(1), 0) * (R[:, :, 2].mean(1) < below); u = up.copy()
    for i in range(1, 6): u = np.maximum(u, np.maximum(np.pad(up, (i, 0))[:n], np.pad(up, (0, i))[i:]) * (1 - i / 6))
    R[:, :, 2] += u[:, None].astype(np.float32); put_back(o, R.reshape(-1, 3)); say(name, "rings", n, "lifted", int((up > 0).sum()), "most mm", round(float(up.max() * 1000), 1))
def thermostat():
    """display 0.1 mm over its frame and digits 0.05 mm over the display: they flickered through each other. The digits also ran together. New: 71 and a degree sign"""
    o = bpy.data.objects["SHELL_fittings"]; o.data = o.data.copy(); me = o.data; w = world(o); l = parts(me); ink, lcd = of(me, "SHELL_ink"), of(me, "SHELL_lcd"); box = np.array([[.42, -5.66, 1.46], [.58, -5.60, 1.60]]); near = ((w > box[0]) & (w < box[1])).all(1)
    d = [i for i in np.unique(l[ink & near]) if np.ptp(w[l == i], axis=0).max() < .012]; f = [i for i in np.unique(l[ink & near]) if i not in d]; s = np.unique(l[lcd & near]); assert len(d) == 15 and len(s) == 1 and len(f) == 1, (len(d), len(s), len(f)); w[l == s[0], 1] += .0005; w[l == f[0], 1] += .00025; put_back(o, w); q = w[l == s[0]]; c = (q.min(0) + q.max(0)) / 2; y1 = q[:, 1].max(); say("display", q.min(0).round(4), q.max(0).round(4))
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); kill = [v for v in b.verts if l[v.index] in d]; bmesh.ops.delete(b, geom=kill, context="VERTS"); mi = me.materials.find("SHELL_ink"); Mi = o.matrix_world.inverted()
    def bar(x, z, w_, h_):                                                       # x to the right as you look at the wall (that is -x of the film), corners cut
        e = min(w_, h_) * .45; P = [(-w_ + e, -h_), (w_ - e, -h_), (w_, -h_ + e), (w_, h_ - e), (w_ - e, h_), (-w_ + e, h_), (-w_, h_ - e), (-w_, -h_ + e)]; r = []
        for y in (y1 + .0006, y1 - .0002): r.append([b.verts.new(Mi @ Vector((c[0] - (x + px), y, c[2] + z + pz))) for px, pz in P])
        fs = [b.faces.new(r[0])] + [b.faces.new((r[0][i], r[1][i], r[1][(i + 1) % 8], r[0][(i + 1) % 8])) for i in range(8)]
        for g in fs: g.material_index = mi; g.normal_update()
        if (o.matrix_world.to_3x3() @ fs[0].normal).y < 0: [g.normal_flip() for g in fs]
    seg = dict(a=(0, 1, 1), d=(0, -1, 1), g=(0, 0, 1), f=(-1, .5, 0), b=(1, .5, 0), e=(-1, -.5, 0), c=(1, -.5, 0)); H, W = .0072, .0040
    for x0, n in ((-.0100, "abc"), (.0030, "bc")):
        for k in n: sx, sz, flat = seg[k]; bar(x0 + sx * W, -.0005 + sz * H, *((W - .0010, .0008) if flat else (.0008, H / 2 - .0010)))
    for sx, sz, fl in ((0, 1, 1), (0, -1, 1), (-1, 0, 0), (1, 0, 0)): bar(.0125 + sx * .0014, .0052 + sz * .0014, *((.0010, .0004) if fl else (.0004, .0010)))
    b.to_mesh(me); b.free(); me.update(); say("thermostat: new digits, removed parts", len(d))
def joints(name, lo=.02, hi=.03, out=.0011):
    """bands round the gutter joints were one open sheet, 0 to 3 mm off the gutter and under its lip: dark slits. New from the gutter's own section at that place: out metres outside it all round, over the lip, closed at the sides"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o).astype(float); l = parts(me); Mi = np.linalg.inv(np.array(o.matrix_world)); n = 0; GG = []; old = []
    for i in np.unique(l):
        q = np.nonzero(l == i)[0]; d = w[q].max(0) - w[q].min(0)
        if d[0] > 4 and .10 < d[1] < .14 and len(q) % 14 == 0 and np.ptp(w[q[:14], 0]) < 1e-4: G = w[q].reshape(-1, 14, 3); GG.append(G[np.argsort(G[:, 0, 0])])      # gutter: 14 points a station, back edge, bottom, front, lip
        elif lo < d[0] < hi and .10 < d[1] < .15 and .09 < d[2] < .15 and len(q) < 60: old.append(q)
    assert GG and old, (name, len(GG), len(old)); b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); kill = []; fresh = []
    for q, v0 in [(q, [b.verts[int(j)] for j in q]) for q in old]:
        fx = v0[0].link_faces[0]; c = w[q, 0].mean(); G = next(g for g in GG if g[0, 0, 0] < c - .02 and g[-1, 0, 0] > c + .02); sg = np.sign(G[0, 9, 1] - G[0, 1, 1]); xs = (c - .012, c + .012); S = []
        for x in xs:
            j = int(np.clip(np.searchsorted(G[:, 0, 0], x), 1, len(G) - 1)); t = (x - G[j - 1, 0, 0]) / (G[j, 0, 0] - G[j - 1, 0, 0]); P = ((1 - t) * G[j - 1] + t * G[j])[1:, 1:]; e = np.diff(P, axis=0); e /= np.linalg.norm(e, axis=1)[:, None]; N = np.c_[e[:, 1], -e[:, 0]] * sg
            m = np.r_[N[:1], N[:-1] + N[1:], N[-1:]]; m /= np.linalg.norm(m, axis=1)[:, None]; k = 1 / np.clip((m * np.r_[N[:1], N]).sum(1), .5, 1); S += [P + m * (out * k)[:, None], P - m * .0004]
        A = [[b.verts.new((np.r_[x, p] @ Mi[:3, :3].T + Mi[:3, 3]).tolist(), v0[0]) for p in R] for x, R in zip((xs[0], xs[0], xs[1], xs[1]), S)]; m = len(S[0]); want = []
        for j in range(m - 1): want += [([A[0][j], A[2][j], A[2][j + 1], A[0][j + 1]], 0), ([A[0][j], A[0][j + 1], A[1][j + 1], A[1][j]], -1), ([A[2][j], A[2][j + 1], A[3][j + 1], A[3][j]], 1)]
        want += [([A[0][j], A[2][j], A[3][j], A[1][j]], 2) for j in (0, m - 1)]
        for F, s in want:
            f = b.faces.new(F, fx); f.normal_update(); u = Vector(((1. if s == 1 else -1.), 0, 0)) if abs(s) == 1 else None; a_ = np.array(f.normal)
            if u is None: j = A[0].index(F[0]); r = np.array(A[0][j].co) - np.array(A[1][j].co); r = r if s == 0 else np.array(A[0][j].co) - np.array(A[0][1 if j == 0 else m - 2].co); good = a_ @ r > 0
            else: good = a_ @ np.array(u) > 0
            if not good: f.normal_flip()
            fresh.append(f)
        kill += v0; n += 1
    bmesh.ops.delete(b, geom=kill, context="VERTS"); b.normal_update()
    for e in {e for f in fresh for e in f.edges}: e.smooth = e.calc_face_angle(3.) < .5
    b.to_mesh(me); b.free(); me.update(); say(name, "gutter joints new", n); return n
def runout(o, ang=38, ring=3, n=60):
    """chips in the edge of the step ended in a fold: the mesh jumps some mm inside one 3 mm row, a black block with a dead straight edge (fault 63). Only round such folds the points go to the middle of their neighbours, so the chip runs out thin"""
    me = o.data; w = world(o).astype(float); w0 = w.copy(); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); c = np.maximum(np.bincount(e.ravel(), minlength=len(w)), 1)[:, None]; first = last = None
    b = bmesh.new(); b.from_mesh(me); rim = np.array([x.is_boundary or not x.is_manifold for x in b.verts]); b.free(); u, inv, cnt = np.unique(np.round(w0 * 1e5).astype(np.int64), axis=0, return_inverse=True, return_counts=True); rim |= cnt[inv.reshape(-1)] > 1; lo, hi = w0.min(0), w0.max(0)     # the end caps and the front share no points: every open edge stays where it is, or a slit opens
    T_ = __import__("mathutils").kdtree.KDTree(int(rim.sum()) + 1); [T_.insert(Vector(x), a) for a, x in enumerate(w0[rim])]; T_.balance(); far = np.array([T_.find(Vector(x))[2] if rim.any() else 1. for x in w0]); hold = np.clip(far / .012, 0, 1); hold = hold * hold * (3 - 2 * hold)
    def folds():
        b = bmesh.new(); b.from_mesh(me); b.edges.ensure_lookup_table(); r = [(x.verts[0].index, x.verts[1].index) for x in b.edges if len(x.link_faces) == 2 and x.calc_face_angle(0) > math.radians(ang)]; b.free(); return np.array(r, int).reshape(-1, 2)
    for turn in range(6):
        f = folds(); f = f[(w0[f].mean(1)[:, 2] < -.030) & (hold[f].min(1) > .9)] if len(f) else f; last = len(f); first = last if first is None else first
        if last < 5: break
        k = np.zeros(len(w)); k[f.ravel()] = 1.
        for r in range(ring): m = k.copy(); np.maximum.at(m, e[:, 0], k[e[:, 1]] - 1 / (ring + 1)); np.maximum.at(m, e[:, 1], k[e[:, 0]] - 1 / (ring + 1)); k = m
        k *= hold
        for _ in range(n): m = np.zeros_like(w); np.add.at(m, e[:, 0], w[e[:, 1]]); np.add.at(m, e[:, 1], w[e[:, 0]]); w += .5 * k[:, None] * (m / c - w)
        put_back(o, w)
    d = np.linalg.norm(w - w0, axis=1) * 1000; say(o.name, "folds steeper than", ang, "degrees", first, "->", last, "points moved", int((d > .2).sum()), "of", len(w), "at most mm", round(float(d.max()), 1), "| open edge points", int(rim.sum()), "moved at most mm", round(float(d[rim].max()) if rim.any() else 0., 3)); assert not rim.any() or d[rim].max() < .05; return first, last
def step(name="EXTERIOR_conc", new="EXTERIOR_step"):
    """the step under the back door is part of the house's base and had a third of the patio's sharpness: its chipped edge got fewer pixels than chips. Own object, own sharpness. After everything that looks for the base by name"""
    o = bpy.data.objects[name]; w = world(o); l = parts(o.data); hit = [i for i in np.unique(l) if (lambda a, b: .5 < b[0] < .75 and -.75 < a[0] < -.5 and b[2] < 0 and b[1] < .2 and (l == i).sum() > 5000)(w[l == i].min(0), w[l == i].max(0))]; assert len(hit) == 1, hit; k = l == hit[0]
    q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = new; [c.objects.link(q) for c in o.users_collection]
    for ob, bad in ((o, k), (q, ~k)): b = bmesh.new(); b.from_mesh(ob.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(j)] for j in np.nonzero(bad)[0]], context="VERTS"); b.to_mesh(ob.data); b.free(); ob.data.update()
    q["dens_k"] = 1.55; a, z = runout(q); assert z < max(8, .1 * a), (a, z); say(new, "points", len(q.data.vertices), "left in", name, len(o.data.vertices)); return q
def flap():
    """dryer vent: the middle flap stood 2 cm out of its hood"""
    o = bpy.data.objects["EXTERIOR_pvc"]; o.data = o.data.copy(); w = world(o); l = parts(o.data); k = [i for i in np.unique(l) if (np.abs(w[l == i].min(0) - (5.317, .05, .335)) < .004).all() and (np.abs(w[l == i].max(0) - (5.483, .082, .384)) < .004).all()]; assert len(k) == 1, len(k)
    q = l == k[0]; w[q, 1] = .050 + (w[q, 1] - .050) * .38; put_back(o, w); say("dryer flap closed to", round(float(w[q, 1].max()), 4))
def frame():
    """outside frame of the back door: its picture was projected straight through, the sides across that direction showed cross stripes"""
    o = bpy.data.objects["DOOR_brick_mould"]; o.data = o.data.copy(); me = o.data; w = world(o); u = me.uv_layers.active or me.uv_layers[0]; n = 0; N = np.linalg.inv(np.array(o.matrix_world)[:3, :3]).T
    for f in me.polygons:
        a = N @ np.array(f.normal); a /= np.linalg.norm(a)
        if abs(a[1]) > .75: continue
        c = w[list(f.vertices)].mean(0); head = abs(a[2]) > abs(a[0]); n += 1
        for li in f.loop_indices:
            p = w[me.loops[li].vertex_index]; q = u.uv[li].vector; q.x = q.x + (p[1] + .01) / .06
    me.update(); say("door frame: faces with their own picture across", n, "of", len(me.polygons)); assert n > 4
def floor():
    """two board joints were only 0.2 mm wide, their edges caught the light as a bright line: every board 0.2 mm narrower on each side"""
    o = bpy.data.objects["SHELL_floor"]; o.data = o.data.copy(); w = world(o); l = parts(o.data); m = l.max() + 1; lo = np.full((m, 3), 1e9); hi = -lo; np.minimum.at(lo, l, w); np.maximum.at(hi, l, w); d = hi - lo; k = (np.minimum(d[:, 0], d[:, 1]) > .05) & (np.minimum(d[:, 0], d[:, 1]) < .12) & (d[:, 2] > .004); ax = np.argmin(d[:, :2], 1); c = (lo + hi) / 2; h = np.maximum(d / 2, 1e-6); s = np.ones((m, 2))
    for a in (0, 1): s[:, a] = np.where(k & (ax == a), 1 - .0002 / h[:, a], 1.)
    w[:, :2] = c[l][:, :2] + (w[:, :2] - c[l][:, :2]) * s[l]; put_back(o, w); say("floor boards narrower", int(k.sum()), "of", m); assert k.sum() > 300
def lead(name="KITCHEN_cables", ring=None):
    """the laptop's cable dived 18 mm into the floor and stopped in the middle of the boards (WORLD 64). One smooth lead on the floor that goes on into the gap between cabinet and fridge"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o).astype(float); l = parts(me); i = l[np.argmin(w[:, 0] + 9 * (w[:, 1] > -2.9))]; k = np.nonzero(l == i)[0]; f0 = next(f for f in me.polygons if l[f.vertices[0]] == i); mi, sm = f0.material_index, f0.use_smooth
    q = w[k]; assert q[:, 1].max() < -3 and q[:, 0].max() < 3.7, (q.min(0), q.max(0)); ring = next(n for n in (6, 8, 10, 12, 5, 7) if len(q) % n == 0 and np.ptp(np.linalg.norm(q[:n] - q[:n].mean(0), axis=1)) < 4e-4)
    P = q.reshape(-1, ring, 3).mean(1); r = float(np.linalg.norm(q[:ring] - P[0], axis=1).mean()); assert .001 < r < .005, r
    if P[0, 2] < P[-1, 2]: P = P[::-1]
    down = int(np.argmax(P[:, 2] < .012)); P[down:, 2] = r + .0004; P = P[P[:, 0] < 3.47]; P = np.r_[P, [(3.545, -3.752, 0), (3.625, -3.768, 0), (3.705, -3.754, 0), (3.79, -3.735, 0), (3.92, -3.731, 0), (4.10, -3.735, 0), (4.34, -3.732, 0)] + np.array([0, 0, r + .0004])]
    keep = np.r_[True, np.linalg.norm(np.diff(P, axis=0), axis=1) > .004]; P = P[keep]; t = np.r_[0, np.cumsum(np.sqrt(np.linalg.norm(np.diff(P, axis=0), axis=1)))]; X = [P[0]]                      # centripetal Catmull-Rom: no loops at uneven steps
    A = np.r_[[2 * P[0] - P[1]], P, [2 * P[-1] - P[-2]]]; T_ = np.r_[[t[0] - (t[1] - t[0])], t, [2 * t[-1] - t[-2]]]
    for j in range(1, len(A) - 2):
        a, b, c, d = A[j - 1:j + 3]; ta, tb, tc, td = T_[j - 1:j + 3]; n = max(2, int(np.linalg.norm(c - b) / .008))
        for u in np.linspace(tb, tc, n + 1)[1:]: A1 = (tb - u) / (tb - ta) * a + (u - ta) / (tb - ta) * b; A2 = (tc - u) / (tc - tb) * b + (u - tb) / (tc - tb) * c; A3 = (td - u) / (td - tc) * c + (u - tc) / (td - tc) * d; B1 = (tc - u) / (tc - ta) * A1 + (u - ta) / (tc - ta) * A2; B2 = (td - u) / (td - tb) * A2 + (u - tb) / (td - tb) * A3; X.append((tc - u) / (tc - tb) * B1 + (u - tb) / (tc - tb) * B2)
    X = np.array(X); fl = X[:, 2] < .012; X[fl, 2] = r + .0004; D = np.gradient(X, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = np.cross(D[0], (0, 0, 1.)); N = N if np.linalg.norm(N) > .1 else np.array((1., 0, 0)); N /= np.linalg.norm(N); Mi = o.matrix_world.inverted()
    b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(v)] for v in k], context="VERTS"); L = None; m = 12
    for x, d in zip(X, D):
        N -= d * (N @ d); N /= np.linalg.norm(N); V = np.cross(d, N); R_ = [b.verts.new(Mi @ Vector(x + r * (math.cos(a) * N + math.sin(a) * V))) for a in np.arange(m) * 2 * math.pi / m]
        for j in range(m if L else 0): g = b.faces.new((L[j], L[(j + 1) % m], R_[(j + 1) % m], R_[j])); g.material_index = mi; g.smooth = True
        if L is None: b.faces.new(R_[::-1]).material_index = mi
        L = R_
    b.faces.new(L).material_index = mi; b.to_mesh(me); b.free(); me.update(); say(name, "lead rebuilt: radius mm", round(r * 1000, 2), "old rings", len(q) // ring, "new", len(X), "length m", round(float(np.linalg.norm(np.diff(X, axis=0), axis=1).sum()), 2), "lowest z mm", round(float(X[:, 2].min() - r) * 1000, 2), "end", X[-1].round(3).tolist())
def lever(name, sides=36, n0=15, n1=26):
    """end of the door handle: the round tip had two rings only and looked cut with a knife. Same 26 rings, half of them now in the last 7 mm"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o).astype(float); assert len(w) == (n0 + n1) * sides, len(w); G = w.reshape(-1, sides, 3); sp = G[0].mean(0); hx = sp[0]; m = G[n0 + 9].mean(0); sd = np.sign(m[1] - sp[1]); y0 = m[1] - sd * .056; zc = sp[2]
    x0 = np.linspace(.024, .112, n1); x1 = np.r_[np.linspace(.024, .1035, 13), .1035 + .0085 * np.sin(np.linspace(0, math.pi / 2, 14)[1:])]; assert len(x1) == n1; ref = G[n0 + 9] - m; ref = np.stack([ref[:, 1] / .0065, ref[:, 2] / .0102], 1)
    assert abs(m[0] - hx - x0[9]) < .001, (m, hx)
    for i, x in enumerate(x1):
        t = (x - .024) / .088; c = max(0, (x - .087) / .025); bow = .0015 * math.sin(math.pi * min(1, t * 1.15)); hd, hh = .0065 - .001 * c, .0102 - .0017 * c; e = max(0, (x - .1035) / .0085); q = math.sqrt(max(0., 1 - e * e * .9995)); G[n0 + i] = np.stack([np.full(sides, hx + x), y0 + sd * (.056 - .005 * c * c) + ref[:, 0] * hd * q, zc + bow - .004 * c * c + ref[:, 1] * hh * q], 1)
    for a in me.attributes:                                                      # wear and dirt follow the rings
        if a.domain == "POINT" and a.data_type == "FLOAT": v = np.empty(len(w), np.float32); a.data.foreach_get("value", v); v = v.reshape(-1, sides); z = v[n0:].copy(); v[n0:] = np.stack([np.interp(x1, x0, z[:, j]) for j in range(sides)], 1); a.data.foreach_set("value", v.ravel())
    d = np.abs(G.reshape(-1, 3) - w).max(); put_back(o, G.reshape(-1, 3)); say(name, "tip rounded, points moved by at most mm", round(float(d) * 1000, 1), "attributes", [a.name for a in me.attributes if a.domain == "POINT"])
def titles():
    """book covers with invented names instead of real ones (books.py, WORLD 66)"""
    D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/house/books/").replace("\\", "/"); n = []
    for im in bpy.data.images:
        f = os.path.basename(bpy.path.abspath(im.filepath).replace("\\", "/")) if im.filepath else im.name
        if not os.path.exists(D + f): f = re.sub(r"\.\d{3}$", "", im.name); f += "" if f.endswith(".png") else ".png"
        if os.path.exists(D + f):
            if im.packed_file: im.unpack(method="REMOVE")
            im.source = "FILE"; im.filepath = os.path.abspath(D + f); im.reload(); assert im.size[0] > 500, f; n.append(f)
    say("covers changed", len(n), sorted(set(n)))
    return n
def knot(name, spots, r=.055, n=90):
    """cloth the simulation left crumpled into a hard knot (faces bent 130 degrees against each other): smoothed round the given places, softly fading out to r"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); me = o.data; w = world(o).astype(float); say(name, "points", len(w), "modifiers", [m.type for m in o.modifiers], "keys", bool(me.shape_keys)); bare(o) if me.shape_keys else None; w = world(o).astype(float)
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); d = np.min([np.linalg.norm(w - np.array(q), axis=1) for q in spots], axis=0); k = np.clip(1.25 - d / r, 0, 1)[:, None]; k = k * k * (3 - 2 * k); c = np.maximum(np.bincount(e.ravel(), minlength=len(w)), 1)[:, None]; w0 = w.copy()
    def bend():
        b = bmesh.new(); b.from_mesh(me); a = [x.calc_face_angle(0) for x in b.edges if len(x.link_faces) == 2 and k[x.verts[0].index, 0] > .5]; b.free(); return round(math.degrees(float(np.mean(a))), 1), len(a)
    a = bend()
    for _ in range(n):
        m = np.zeros_like(w); np.add.at(m, e[:, 0], w[e[:, 1]]); np.add.at(m, e[:, 1], w[e[:, 0]]); w += .6 * k * (m / c - w)
    put_back(o, w); say(name, "knots smoothed, mean bend", a, "->", bend(), "moved at most mm", round(float(np.linalg.norm(w - w0, axis=1).max()) * 1000, 1)); return bend()[0]
def shell(name, spots, eye, look, r=.055, gap=.0022, half=.10, view=None):
    """under the arm two sheets of a double cloth lie on each other and the inner side of one comes out through the other (a zigzag of dark triangles). Inside the knot the inner side goes away (nobody sees it), the front sheet comes 2 mm forward, the back sheet goes 2 mm back. Ray test from eye to look: share of rays that meet a sheet from behind"""
    o = bpy.data.objects[name]; me = o.data; w = world(o).astype(float); n = len(w) // 2; assert len(w) % 2 == 0; tw = np.linalg.norm(w[n:] - w[:n], axis=1); assert np.median(tw) < .006, np.median(tw)      # solidify: point i + n is the inner twin of point i
    def dist(p): return np.min([np.linalg.norm(p - np.array(q), axis=1) for q in spots], axis=0)
    eye, look = np.array(eye, float), np.array(look, float); f = look - eye; f /= np.linalg.norm(f); a = np.cross(f, (0, 0, 1)); a /= np.linalg.norm(a); u = np.cross(a, f); G = np.linspace(-half, half, 160)
    def rays(png=None):
        q = world(o).astype(float); T = BVHTree.FromPolygons([Vector(x) for x in q.tolist()], [tuple(p.vertices) for p in me.polygons]); N = np.zeros((160, 160, 3)); hit = np.zeros((160, 160), bool); back = hit.copy()
        for y, gy in enumerate(-G):
            for x, gx in enumerate(G):
                d = look + a * gx + u * gy - eye; d /= np.linalg.norm(d); h = T.ray_cast(Vector(eye), Vector(d), 5.)
                if h[0] is None or dist(np.array(h[0])[None])[0] > r * .8: continue
                m = np.array(h[1]); hit[y, x] = True; back[y, x] = m @ d > 0; N[y, x] = m if m @ d < 0 else -m
        k = hit[:, 1:] & hit[:, :-1]; j = np.degrees(np.arccos(np.clip((N[:, 1:] * N[:, :-1]).sum(2), -1, 1)))[k]
        if png: np.save(png, np.dstack([N, hit, back]))
        return round(float(back.sum() / max(hit.sum(), 1)), 4), round(float((j > 25).mean()), 4)
    r0 = rays(view and view + "0.npy"); d = dist(w[:n]); k = np.clip(1.25 - d / r, 0, 1); k = k * k * (3 - 2 * k); b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); dead = [f_ for f_ in b.faces if all(v.index >= n and k[v.index - n] > .12 for v in f_.verts)]; bmesh.ops.delete(b, geom=dead, context="FACES_ONLY"); b.to_mesh(me); b.free()
    e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); e = e[(e < n).all(1)]; c = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]; F = np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 4 and max(p.vertices) < n] or [(0, 0, 0, 0)]); F3 = np.array([p.vertices[:] for p in me.polygons if len(p.vertices) == 3 and max(p.vertices) < n] or [(0, 0, 0)])
    def mid(v): m = np.zeros((n,) + v.shape[1:]); np.add.at(m, e[:, 0], v[e[:, 1]]); np.add.at(m, e[:, 1], v[e[:, 0]]); return m / c
    p = w[:n].copy(); p0 = p.copy()
    for turn in range(8):
        N = np.zeros((n, 3))
        for Q in (F, F3): x = np.cross(p[Q[:, 1]] - p[Q[:, 0]], p[Q[:, 2]] - p[Q[:, 0]]); [np.add.at(N, Q[:, j], x) for j in range(Q.shape[1])]
        N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; g = (N @ -f)[:, None]
        for _ in range(12): g = .4 * g + .6 * mid(g)
        p += k[:, None] * np.clip(g, -.6, .6) * (gap / 8 / .6) * -f
        for _ in range(3): p += .5 * k[:, None] * (mid(p) - p)
    w[:n] = p; put_back(o, w); P_ = [(q_.index, tuple(q_.vertices)) for q_ in me.polygons if max(q_.vertices) < n]; C_ = np.array([p[list(v)].mean(0) for _, v in P_]); X_ = np.array([np.cross(p[v[1]] - p[v[0]], p[v[2]] - p[v[0]]) for _, v in P_]); X_ /= np.maximum(np.linalg.norm(X_, axis=1), 1e-15)[:, None]; K_ = np.array([k[list(v)].min() for _, v in P_])
    T = BVHTree.FromPolygons([Vector(x) for x in p.tolist()], [v for (_, v), x in zip(P_, X_) if x[1] < -.1]); flat = lambda c_, x: (lambda h: h[0] is not None and np.array(h[1]) @ x < -.8)(T.find_nearest(Vector(c_), .004)); away = [i for (i, _), x, c_, q_ in zip(P_, X_, C_, K_) if x[1] > .2 and q_ > .10 and flat(c_, x)]                     # the back sheet of the web under the arm: it hangs against the wall, only the front sheet stays
    b = bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.faces[i] for i in away], context="FACES_ONLY"); b.to_mesh(me); b.free(); say(name, "faces of the back sheet taken away", len(away)); r1 = rays(view and view + "1.npy"); say(name, "inner faces taken away", len(dead), "| rays that meet the cloth from behind", r0[0], "->", r1[0], "| hard bends between neighbour rays", r0[1], "->", r1[1], "| moved at most mm", round(float(np.linalg.norm(p - p0, axis=1).max()) * 1000, 1)); return r1
def ends(name, deep=.003, E=6e-4, need=20):
    """boards of a cabinet whose END lies in the plane of the board that covers it (end of the bottom board = outside of the side panel): a strip of other wood with a stepped rim shows (fault 87). The covered end goes 3 mm in"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); w = world(o).astype(float); l = parts(o.data); n = l.max() + 1; lo = np.full((n, 3), 1e9); hi = -lo; np.minimum.at(lo, l, w); np.maximum.at(hi, l, w); cnt = np.bincount(l); g = np.nonzero((cnt <= 72) & ((hi - lo).max(1) > .03))[0]; tot = 0
    for _ in range(4):
        L, H = lo[g], hi[g]; mv = set()
        for ax in range(3):
            c = [i for i in range(3) if i != ax]
            for sg, P in ((-1, L), (1, H)):
                for i in range(len(g)):
                    for j in np.nonzero(np.abs(P[:, ax] - P[i, ax]) < E)[0]:
                        if j <= i: continue
                        u = np.minimum(H[i][c], H[j][c]) - np.maximum(L[i][c], L[j][c]); best = None
                        if u.min() < .002 or u.prod() < 2e-4: continue
                        for p, q in ((i, j), (j, i)):
                            a, b = H[p, ax] - L[p, ax], H[q, ax] - L[q, ax]
                            if u.prod() / np.prod(H[p][c] - L[p][c]) > .93 and b > deep + .0015 and a > deep * 4 and (best is None or a > best[1]): best = (p, a)
                        if best: mv.add((ax, sg, int(best[0])))
        for ax, sg, p in mv:
            i = g[p]; k = (l == i) & ((w[:, ax] - (lo[i, ax] + hi[i, ax]) / 2) * sg > 0); w[k, ax] -= sg * deep; (hi if sg > 0 else lo)[i, ax] -= sg * deep
        tot += len(mv)
        if not mv: break
    put_back(o, w); say(name, "covered ends pulled in", tot, "of", len(g), "boards"); assert tot >= need, tot
STAND = []
def glasses(name="KITCHEN_dish_rack", to=((2.098, -.462), (2.112, -.266))):
    """the film's dish rack is full: its two glasses stood in the turquoise bowl and in the white plate (fault 93). They leave the rack and stand on the counter, in the free strip between the magazines and the rack. As thin see-through skins only their bottom was to be seen, a disc in the air: prep.py makes them with the traced glass of the other tumblers (places in STAND)"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); w = world(o).astype(float); l = parts(o.data); g = of(o.data, "KITCHEN_glassware"); q = np.unique(l[g]); assert len(q) == 2, q; dg = bpy.context.evaluated_depsgraph_get()
    for i, (x, y) in zip(q, to):
        d = np.ptp(w[l == i], axis=0); assert .10 < d[2] < .15 and d[0] < .08, d; h = bpy.context.scene.ray_cast(dg, Vector((x, y, 1.05)), Vector((0, 0, -1)), distance=.3); assert h[0] and .90 < h[1].z < .92, h; STAND.append((x, y, h[1].z + .0004, float(d[2]), float(d[0]) / 2))
    b = bmesh.new(); b.from_mesh(o.data); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[int(v)] for v in np.nonzero(np.isin(l, q))[0]], context="VERTS"); b.to_mesh(o.data); b.free(); say(name, "glasses out of the rack, new places", [tuple(round(v, 4) for v in s_) for s_ in STAND])
def acplate(name="EXTERIOR_beige", gap=.006):
    """air conditioner: behind the slats lay a black box, the dark slots (1 to 2 pixels from the lawn) broke into running dashes (fault 95). A plate in the same paint stands 6 mm behind the slats now, the slot is grey"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); w = world(o); l = parts(o.data); n = l.max() + 1; lo = np.full((n, 3), 1e9); hi = -lo; np.minimum.at(lo, l, w); np.maximum.at(hi, l, w); d = hi - lo
    sx = np.nonzero((d[:, 0] < .02) & (d[:, 1] > .6) & (d[:, 2] < .02))[0]; sy = np.nonzero((d[:, 1] < .02) & (d[:, 0] > .6) & (d[:, 2] < .02))[0]; assert len(sx) == len(sy) == 54, (len(sx), len(sy)); cx, cy = (lo[sy, 0] + hi[sy, 0]).mean() / 2, (lo[sx, 1] + hi[sx, 1]).mean() / 2
    x0, x1 = hi[sx[lo[sx, 0] < cx], 0].max() + gap, lo[sx[lo[sx, 0] > cx], 0].min() - gap; y0, y1 = hi[sy[lo[sy, 1] < cy], 1].max() + gap, lo[sy[lo[sy, 1] > cy], 1].min() - gap; z0, z1 = -.075, .640; D = bpy.data.objects["EXTERIOR_dark"]; wd = world(D); k = ((wd > (x0 - .1, y0 - .1, -.2)) & (wd < (x1 + .1, y1 + .1, .8))).all(1); assert k.sum() == 8, k.sum(); assert wd[k][:, 0].min() > x0 + .001 and wd[k][:, 0].max() < x1 - .001 and wd[k][:, 1].min() > y0 + .001 and wd[k][:, 1].max() < y1 - .001, (wd[k].min(0), wd[k].max(0), x0, x1, y0, y1)
    b = bmesh.new(); b.from_mesh(o.data); Mi = o.matrix_world.inverted(); C_ = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]; uv = list(b.loops.layers.uv); m = o.data.polygons[int(np.nonzero(l[[p.vertices[0] for p in o.data.polygons]] == sx[0])[0][0])].material_index; nz = 6
    for a_, b_ in zip(C_, C_[1:] + C_[:1]):
        for r in range(nz):
            za, zb = z0 + (z1 - z0) * r / nz, z0 + (z1 - z0) * (r + 1) / nz; P = [(*a_, za), (*b_, za), (*b_, zb), (*a_, zb)]; f = b.faces.new([b.verts.new(Mi @ Vector(p)) for p in P]); f.material_index = m
            for lp, p in zip(f.loops, P):
                for u in uv: lp[u].uv = (p[0] + p[1], p[2])
    b.normal_update(); b.to_mesh(o.data); b.free(); say("air conditioner: plate behind the slats", [round(float(v), 4) for v in (x0, x1, y0, y1)])
def twigs():
    """twigs in the gutter that stick out over its edge look like a cut off cable from below (fault 94)"""
    n = []
    for o in [o for o in bpy.data.objects if re.match(r"EXTERIOR_twig(\.\d+)?$", o.name)]:
        w = world(o)
        if w[:, 2].min() > 2.5 and w[:, 1].max() > .655: n.append(o.name); bpy.data.objects.remove(o)
    say("twigs over the edge of the gutter taken away", n); assert 0 < len(n) < 5
def run(A):
    if A == "KITCHEN": knobs("KITCHEN_base_cabinets", -.90); knobs("KITCHEN_wall_cabinets", -.60); lead(); ends("KITCHEN_wall_cabinets", need=40); ends("KITCHEN_base_cabinets", need=6); glasses()
    if A == "LIVING": curtain("LIVING_curtain_R"); under("LIVING_sofa_seat1", "LIVING_throw", "LIVING_sofa_piping")
    if A == "PROPS": cable("PROPS_phone_cable"); cable("PROPS_strip_cord"); assert titles(); R_, L_ = [(-1.044, -.216, 1.13), (-1.056, -.204, 1.09), (-1.032, -.222, 1.165)], [(-1.188, -.216, 1.13), (-1.176, -.195, 1.09), (-1.195, -.225, 1.165)]; assert knot("PROPS_hoodie", R_ + L_) < 25; assert shell("PROPS_hoodie", R_ + [(-1.02, -.215, 1.18)], (-.55, -1.55, 1.5), (-1.035, -.21, 1.12))[0] < .03; assert shell("PROPS_hoodie", L_, (-1.75, -1.45, 1.5), (-1.19, -.21, 1.12))[0] < .03
    if A == "SHELL": thermostat(); floor()
    if A == "EXTERIOR": assert joints("EXTERIOR_alu") == 3; flap(); twigs(); acplate(); bpy.context.scene["joinuv"] = "conc patio step"; (step() if __name__ == "__main__" else 0)
    if A == "DOOR": frame(); lever("DOOR_lever_in"); lever("DOOR_lever_out")
if __name__ == "__main__": 
    P = "C:/Backyard/scene/backyard-pov-scene/publish/"
    for A in sys.argv[sys.argv.index("--") + 1:]:
        bpy.ops.wm.open_mainfile(filepath=P + A + ".blend")
        try: run(A); say(A, "OK")
        except Exception as x: import traceback; traceback.print_exc(); say(A, "FAILED", x)
