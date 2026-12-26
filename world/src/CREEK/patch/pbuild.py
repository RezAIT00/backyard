"""hero patch around the old footbridge -> world/blend/CREEKP.blend (area CREEKP).   ./bl.sh - ../../world/src/CREEK/patch/pbuild.py
order: python pg.py; python pstones.py; python pplants.py; this; look.py for Cycles pictures"""
import bpy, sys, os, math, time, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); [sys.path.insert(0, p) for p in (os.path.dirname(H), H)]
import ck, uemat, pg, pmat, plan, cground as g; from pg import F, at, HZ; from plan import ss, noise; from mathutils import Matrix
t0 = time.time(); say = lambda *a: print("BY", *a, f"[{time.time()-t0:.0f}s]", flush=True); ck.A = "CREEKP"; ck.start(); rng = np.random.default_rng(3); T = ck.T
cr = lambda s, u: tuple(float(q) for q in g.creek_at(s, u)); hz = lambda x, y: float(HZ(np.array([x]), np.array([y]))[0])
# ---------------------------------------------------------------- ground
def over(x, y):
    """the lip of a washed out bank hangs over: sideways shift of the skin"""
    hw = at("h", x, y) - at("wl", x, y); c = at("cut", x, y) * (.6 + .5 * noise(x, y, 1.1)); sl = ss(.5, 1.1, at("slope", x, y)); k = .26 * c * sl * (np.exp(-((hw - .50) / .16) ** 2) - .45 * np.exp(-((hw - .16) / .13) ** 2)); gx, gy = at("gx", x, y), at("gy", x, y); l = np.maximum(np.hypot(gx, gy), 1e-6); return x - gx / l * k, y - gy / l * k
def ground():
    ms = [pmat.ground(n) for n in ("CREEKP_leaves_floor", "CREEKP_dirt_path", "CREEKP_mud_bank", "CREEKP_gravel_bed")]; nx, ny = pg.NX + 1, pg.NY + 1; X, Y = np.meshgrid(pg.X0 + pg.ST * np.arange(nx), pg.Y0 + pg.ST * np.arange(ny), indexing="ij"); x, y = over(X.ravel(), Y.ravel()); V = np.stack([x, y, F["h"].ravel()], 1); C = np.stack([F["path"], F["mud"], F["grav"]], -1).reshape(-1, 3); U = np.stack([F["moss"], np.ones_like(F["moss"])], -1).reshape(-1, 2)
    P = V.reshape(nx, ny, 3); a, b = np.gradient(P, axis=0), np.gradient(P, axis=1); N = np.cross(a, b).reshape(-1, 3); N /= np.linalg.norm(N, axis=1, keepdims=True); id_ = np.arange(nx * ny).reshape(nx, ny); n = 0
    for i in range(0, nx - 1, 95):
        for j in range(0, ny - 1, 95):
            q = id_[i:i + 96, j:j + 96]; f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); u, inv = np.unique(f, return_inverse=True); fw = C[f].mean(1); sl = np.argmax(np.concatenate([1 - fw.max(1, keepdims=True), fw], 1), 1); use, mi = np.unique(sl, return_inverse=True); me = ck.mesh(f"CREEKP_ground_{i//95:02d}{j//95:02d}", V[u], inv.reshape(-1, 4), uv=U[u], col=C[u], mats=[ms[k] for k in use], mi=mi, nrm=N[u]); ck.obj(me.name, me, solo=1); n += len(f) * 2
    import b_ground; q = b_ground.grid(); m = (np.hypot(q["x"] - pg.BC[0], q["y"] - pg.BC[1]) < 85) & ~pg.inside(q["x"], q["y"], .45); I, J = q["I"], q["J"]; id2 = np.full(tuple(q["n"]), -1, np.int32); id2[I[m], J[m]] = np.arange(m.sum()); a, b, c, d = id2[:-1, :-1], id2[1:, :-1], id2[1:, 1:], id2[:-1, 1:]; ok = (a >= 0) & (b >= 0) & (c >= 0) & (d >= 0); f = np.stack([a[ok], b[ok], c[ok], d[ok]], 1); w = q["w"][m]; x, y, z = q["x"][m], q["y"][m], q["z"][m]; z = z - .05 * pg.inside(x, y, -.3); ch = (np.nonzero(ok)[0] // 96) * 1000 + np.nonzero(ok)[1] // 96
    for k in np.unique(ch): ff = f[ch == k]; u, inv = np.unique(ff, return_inverse=True); me = ck.mesh(f"CREEKP_outer_{k}", np.stack([x, y, z], 1)[u], inv.reshape(-1, 4), uv=np.stack([w[u, 3], w[u, 4]], 1), col=w[u, :3], mats=[ms[0]]); ck.obj(me.name, me, solo=1); n += len(ff) * 2
    say("ground tris", n)
# ---------------------------------------------------------------- stones
S = pg.stones()
def deckhit(x, y, top, r=0.):
    """would something with this top come through the boards of the footbridge? (their underside, as in pbridge.py)"""
    b = plan.BRIDGES[1]; c, s = math.cos(b["heading"]), math.sin(b["heading"]); dx, dy = x - b["c"][0], y - b["c"][1]; t, o = dx * c + dy * s, -dx * s + dy * c; L = b["span"] / 2 + .25; hx = np.array([-L, L]); hz_ = plan.z(b["c"][0] + c * hx, b["c"][1] + s * hx) + .035
    return abs(t) < L + r * .8 and abs(o) < .66 + r * .8 and top > float(np.interp(t, hx, hz_)) + .10 * (1 - min(1, abs(t) / L) ** 2) - .06
def norm(me):
    """scan -> radius 1 (half of its longest side seen from above), lying on its flat side, base at 0, slightly less detail for small ones"""
    v = ck.co(me); d = v.max(0) - v.min(0); o = np.argsort(-d); v = v[:, o]; v[:, 1] *= 1 if np.linalg.det(np.eye(3)[o]) > 0 else -1; lo, hi = v.min(0), v.max(0); v = (v - [(lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]]) * 2 / (hi[0] - lo[0]); me = me.copy(); me.vertices.foreach_set("co", v.astype(np.float32).ravel()); me.update(); return me
def worn(me, k):
    """water has rounded it: towards the ellipsoid that fills the same box"""
    v = ck.co(me); lo, hi = v.min(0), v.max(0); c, e = (lo + hi) / 2, (hi - lo) / 2; q = (v - c) / e; l = np.linalg.norm(q, axis=1, keepdims=True); q = q * (1 - k) + q / np.maximum(l, 1e-6) * k * .96; me.vertices.foreach_set("co", (q * e + c - [0, 0, 0]).astype(np.float32).ravel()); a = me.attributes.get("custom_normal"); a and me.attributes.remove(a); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update(); return me
def fine(me, amp=.016):
    """two steps of subdivision and the small chips and pits of a real stone (amp = share of its radius): stones of a hand and more must not show the flat triangles of a scan's far version"""
    o = bpy.data.objects.new("t", me); bpy.context.scene.collection.objects.link(o); m = o.modifiers.new("s", "SUBSURF"); m.levels = m.render_levels = 2; m.boundary_smooth = "PRESERVE_CORNERS"; q = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); a = q.attributes.get("custom_normal"); a and q.attributes.remove(a); q.polygons.foreach_set("use_smooth", np.ones(len(q.polygons), bool)); q.name = me.name + "_f"; q.update(); v = ck.co(q).astype(float); N = np.empty(len(v) * 3, np.float32); q.vertices.foreach_get("normal", N); N = N.reshape(-1, 3); r_ = np.ptp(v[:, :2], axis=0).max() / 2; p = v / r_ + len(me.name) * 1.7; f = lambda s_: noise(p[:, 0] + .7 * p[:, 2], p[:, 1] - .6 * p[:, 2], s_); d = f(.22) * .9 + f(.09) * .55 + f(.035) * .35; q.vertices.foreach_set("co", (v + N * (d * amp * r_)[:, None]).astype(np.float32).ravel()); q.update(); return q
def pebbles(l, n=7):
    """fine stuff between the cobbles: round mats of small stones, one mesh each, colours differ from stone to stone"""
    import bmesh; o = []; small = 6
    for t in range(n + small):
        R0 = .25 if t < n else .12; r = np.random.default_rng(70 + t); bm = bmesh.new(); cl = bm.verts.layers.float_color.new("Col"); P = []
        for _ in range(420 if t < n else 110):
            a, d = r.uniform(0, 6.283), R0 * math.sqrt(r.random()); s = .008 * 4.2 ** (r.random() ** 1.6); x, y = d * math.cos(a), d * math.sin(a)
            if s < .014 or d < R0 - .015 - s:
                if all((x - p[0]) ** 2 + (y - p[1]) ** 2 > (.84 * (s + p[2])) ** 2 for p in P): P.append((x, y, s))
        for x, y, s in P:
            n0 = len(bm.verts); bm.from_mesh(l[r.integers(len(l))]); bm.verts.ensure_lookup_table(); M = np.array(T(x, y, -s * r.uniform(.12, .58), r.uniform(0, 6.283), (s, s * r.uniform(.72, 1.), s * r.uniform(.7, 1.05)), (r.normal(0, .25), r.normal(0, .25)))); k = math.exp(r.normal(-.55, .38)); h = r.normal(0, .07); c = (min(1, k * (1 + h)), min(1, k), min(1, k * (1 - h * 1.3)), 1.)
            for v in bm.verts[n0:]: v.co = M[:3, :3] @ np.array(v.co) + M[:3, 3]; v[cl] = c
        me = bpy.data.meshes.new(f"CREEKP_pebbles_{t}"); bm.to_mesh(me); bm.free(); a = me.attributes.get("custom_normal"); a and me.attributes.remove(a); me.materials.clear(); me.materials.append(l[0].materials[0]); me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32)); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me["sm"] = 1; o.append(me)
    say("pebble mats", [len(m.polygons) for m in o]); c = 0; a = np.linspace(0, 2 * np.pi, 9)[:-1]; ox, oy = np.concatenate([[0], np.cos(a) * .13, np.cos(a) * .24]), np.concatenate([[0], np.sin(a) * .13, np.sin(a) * .24]); A = np.stack([ox, oy, np.ones(17)], 1); Ai = np.linalg.pinv(A)
    X, Y = np.meshgrid(np.arange(pg.X0 + .5, pg.X0 + pg.NX * pg.ST - .5, .33), np.arange(pg.Y0 + .5, pg.Y0 + pg.NY * pg.ST - .5, .30), indexing="ij"); X = (X + (np.arange(X.shape[1]) % 2)[None] * .165 + rng.uniform(-.06, .06, X.shape)).ravel(); Y = (Y + rng.uniform(-.06, .06, Y.shape)).ravel(); gv, sg, hw = at("grav", X, Y), at("s", X, Y), at("h", X, Y) - at("wl", X, Y); k = (gv > .30 + .35 * rng.random(len(X))) & (sg > 291) & (sg < 348) & (hw > -.45); X, Y = X[k], Y[k]
    def fit(X, Y, f):
        """plane under a mat (f = its size against the big one) -> slopes, height, worst height above the ground"""
        A_ = A * [f, f, 1]; H = at("h", X[:, None] + ox * f, Y[:, None] + oy * f); q = H @ np.linalg.pinv(A_).T; return q, (q @ A_.T - H).max(1)
    def put(X, Y, q, res, l):
        nonlocal c
        for x, y, (gx, gy, z), e in zip(X, Y, q, res):         # the turn comes after the tilt, so the slope has to be turned back first
            if deckhit(x, y, z + .05, .15): continue
            s, w = rng.uniform(.85, 1.2) if len(l) == n else rng.uniform(.8, 1.1), rng.uniform(0, 6.283); cw, sw = math.cos(w), math.sin(w); u, v = gx * cw + gy * sw, -gx * sw + gy * cw; ck.obj(f"CREEKP_pebble_{c}", l[rng.integers(len(l))], T(x, y, z - .001 - min(.010, max(0., e - .003)), w, (s, s, s), (math.atan(v), -math.atan(u)))); c += 1
    q, res = fit(X, Y, 1.); k = (res < .012) & (np.hypot(q[:, 0], q[:, 1]) < .7); put(X[k], Y[k], q[k], res[k], o[:n]); a6 = np.arange(6) * math.pi / 3; X2, Y2 = (X[~k][:, None] + np.r_[0, np.cos(a6) * .155]).ravel(), (Y[~k][:, None] + np.r_[0, np.sin(a6) * .155]).ravel(); X2 += rng.uniform(-.02, .02, len(X2)); Y2 += rng.uniform(-.02, .02, len(X2)); say("pebble mats big", c)
    q, res = fit(X2, Y2, .5); k = (res < .009) & (np.hypot(q[:, 0], q[:, 1]) < .75) & (at("grav", X2, Y2) > .3); put(X2[k], Y2[k], q[k], res[k], o[n:])
    say("pebble mats laid", c)
def stones():
    small = dict(moss=.12, tint=(.66, .60, .50), desat=.78, vary=.85, wet=.42); K = {}
    K["cob"] = [worn(norm(m), .62) for i, n in enumerate("abcde") for m in pmat.scan(f"ckp_s1{n}", "namaqualand_stones_01", f"namaqualand_stones_01_{n}_LOD2", "CREEKP_stone_cobble", **small)] + [worn(norm(m), .3) for m in pmat.scan("ckp_s2", "stone_01", "stone_01_LOD3", "CREEKP_stone_cobble2", moss=.12, tint=(.68, .62, .52), desat=.78, vary=.85, wet=.42)]
    K["flat"] = [worn(norm(m), .70) for n in "abcd" for m in pmat.scan(f"ckp_r1{n}", "namaqualand_rocks_01", f"namaqualand_rocks_01_{n}_LOD2", "CREEKP_stone_slab", **{**small, "moss": .30})] + [worn(norm(m), .35) for m in pmat.scan("ckp_r9", "rock_09", "rock_09_LOD2", "CREEKP_stone_slate", **{**small, "moss": .3})] + [worn(norm(m), .35) for m in pmat.scan("ckp_r7", "rock_07", "rock_07_LOD2", "CREEKP_stone_slate2", **{**small, "moss": .45})]
    K["mid"] = [norm(m) for n in "ab" for m in pmat.scan(f"ckp_b1{n}", "namaqualand_boulders_01", f"namaqualand_boulders_01_{n}_LOD1", "CREEKP_stone_mid", moss=.62, tint=(.66, .61, .52), desat=.76, vary=.6, wet=.42)]
    K["big"] = [norm(m) for n in ("rock08", "rock09", "rock10", "rock12") for m in pmat.scan("ckp_m2" + n, "rock_moss_set_02", n, "CREEKP_stone_boulder", moss=.62, tint=(.92, .90, .82), desat=.30, vary=.25, wet=.45)] + [norm(m) for m in pmat.scan("ckp_n6", "namaqualand_boulder_06", "LOD2", "CREEKP_stone_boulder2", moss=.7, tint=(.70, .69, .64), desat=.62, vary=.3, wet=.42)] + [norm(m) for m in pmat.scan("ckp_n5", "namaqualand_boulder_05", "LOD1", "CREEKP_stone_boulder3", moss=.7, tint=(.42, .42, .39), desat=.62, vary=.3, wet=.42)] + [norm(m) for m in pmat.scan("ckp_bo1", "boulder_01", "LOD2", "CREEKP_stone_boulder4", moss=.75, tint=(.8, .8, .78), desat=.5, vary=.3, wet=.42)]
    slate = [fine(worn(norm(m), .55)) for m in pmat.scan("ckp_r9", "rock_09", "rock_09_LOD2", "CREEKP_stone_slate", **{**small, "moss": .3})] + [fine(worn(norm(m), .55)) for m in pmat.scan("ckp_r7", "rock_07", "rock_07_LOD2", "CREEKP_stone_slate2", **{**small, "moss": .45})]
    gran = pmat.msrock("xjijbgx", name="CREEKP_stone_granite", moss=.25, tint=(1.15, 1.10, 1.05), desat=.12, vary=.25, wet=.45); K["cobL"] = [fine(m) for m in K["cob"]] * 2 + slate + [fine(worn(norm(gran), .30))] * 3; K["midL"] = [fine(worn(norm(m), .25)) for m in K["mid"]] + K["cobL"][:len(K["cob"])] + [fine(norm(gran))] * 3; g2 = msglb("ckp_msgran", "granite_rock_pkeem_high", "CREEKP_stone_granite2", moss=.35, tint=(1.1, 1.06, 1.0), desat=.15, vary=.2, wet=.45, grain=.4)[0]; K["big"] = K["big"] + [fine(norm(gran)), fine(norm(g2)), fine(norm(g2))]      # 13 to 25 cm: river stones and granite. The spiky desert rocks (faults 10, 12) only stay as small ones, worn round
    hgt = {id(m): float(ck.co(m)[:, 2].max()) for l in K.values() for m in l}; c = gone = wall = sunk = 0; low3 = {}; ring = np.array([[math.cos(q), math.sin(q)] for q in np.arange(8) * math.pi / 4])
    for m in {id(m): m for l in K.values() for m in l}.values(): v = ck.co(m); v = v[np.random.default_rng(1).permutation(len(v))[:240]]; low3[id(m)] = v[np.argsort(v[:, 2])[:len(v) // 3]]
    [me.__setitem__("sm", 1) for l in K.values() for me in l]; say("stone kinds", {k: [round(hgt[id(m)], 2) for m in l] for k, l in K.items()})
    for x, y, z, r, yaw, tx, ty, fl, cl in S:
        cl = int(cl); kind = "big" if cl == 0 and r > .3 else "mid" if cl == 0 else ("mid" if rng.random() < .6 else "big") if cl == 1 else ("mid" if rng.random() < .4 else "flat") if cl == 2 else ("cob" if rng.random() < .55 else "flat") if cl in (3, 5) else ("cob" if rng.random() < .75 else "flat"); kind = {"cob": "cobL", "flat": "cobL", "mid": "midL"}.get(kind, kind) if r > .10 else kind; l = K[kind]; me = l[rng.integers(len(l))]; h_ = hgt[id(me)]; w_ = float(np.clip(fl * 1.7 / h_ if cl != 1 else .62 * fl / h_ * 2, .55, 1.15)); wide = r * rng.uniform(.86, 1.12)      # a flat scan pulled up to twice its height had torn, streaky sides
        if deckhit(x, y, z + hgt[id(me)] * r * w_ + .04, r): c += 1; gone += 1; continue
        e_ = at("h", x + ring[:, 0] * r, y + ring[:, 1] * r)
        if cl > 1 and r < .16 and e_.max() - e_.min() > 2.3 * r: c += 1; wall += 1; continue       # on a wall over 50 degrees a small stone looks as if it hung in the air
        Q = np.array(T(x, y, z, yaw, (r, wide, r * w_), (tx, ty))); X_ = low3[id(me)] @ Q[:3, :3].T + Q[:3, 3]; up = float(np.median(X_[:, 2] - at("h", X_[:, 0], X_[:, 1]))) - .10 * hgt[id(me)] * r * w_
        if up > 0: z -= up; sunk += 1
        ck.obj(f"CREEKP_st{cl}_{c}", me, T(x, y, z, yaw, (r, wide, r * w_), (tx, ty)), **(dict(ue_col=1) if r > .12 else {})); c += 1
    say("stones", c, "left out under the bridge deck", gone, "on walls", wall, "sunk", sunk); low = [worn(norm(m), .35) for i, n in enumerate("abcde") for m in pmat.scan(f"ckp_pb{n}", "namaqualand_stones_01", f"namaqualand_stones_01_{n}_LOD2", "CREEKP_stone_pebble", tris=110, **{**small, "moss": 0, "vary": .35})]; say("pebble tris", [len(m.polygons) for m in low]); pebbles(low)
# ---------------------------------------------------------------- water
def water():
    import b_water; m = pmat.water(); ds, du = .035, .04; s0, s1 = 289., 352.; ex = 2.4; nU = int(2 * (3.1 + ex) / du) + 1; s = np.arange(s0, s1, ds); u = np.linspace(-(3.1 + ex), 3.1 + ex, nU); Sg, Ug = np.meshgrid(s, u, indexing="ij"); x, y, _ = g.creek_at(Sg, Ug); wl = plan._water_s(Sg); h = HZ(x.ravel(), y.ravel()).reshape(x.shape); dep = np.clip(wl - h, 0, 1.2); A = dep.sum(1) * du; A = np.convolve(np.pad(A, 20, "edge"), np.ones(41) / 41, "valid"); v = .11 / np.maximum(A, .06); prof = (dep / np.maximum(dep.max(1, keepdims=True), .02)) ** .55; sp = np.clip(v[:, None] * prof * 1.35, 0, 1.6)
    st = S[(S[:, 3] > .055)]; su, ss_ = plan.creek_uv(st[:, 0], st[:, 1]); j = np.array([.22 * noise(np.array([q * 1.]), np.array([4.]), .8)[0] for q in u]); z = np.zeros_like(Sg); foam = np.zeros_like(Sg); churn = np.zeros_like(Sg)
    for f, d in plan.FALLS:                       # water bends over the edge, the edge is ragged
        if f < s0 - 2 or f > s1 + 2: continue
        q = Sg - (f + j[None, :]); wl_ = d * np.clip((Sg - f) + .5, 0, 1); z += wl_ - d * ss(-.16, .30, q); k = min(1.2, d / .30); tg = ss(-.30, .30, noise(Ug * 1. + f, Ug * 0 + 3., .34) + .12); foam = np.maximum(foam, k * tg * (.40 * np.exp(-((q - .10) / .16) ** 2) + 1.0 * np.exp(-((q - .38) / .13) ** 2))); foam = np.maximum(foam, .80 * k * (.35 + .65 * tg) * np.exp(-np.clip(q - .38, 0, 99) / (.30 + .55 * k)) * (q > .34) * (.75 + .5 * noise(Sg, Ug, .16))); churn = np.maximum(churn, np.clip(ss(.20, .36, q) * (1 - ss(.55, 1.2, q)), 0, 1)); sp = np.maximum(sp, 1.3 * k * np.exp(-((q - .2) / .5) ** 2)); z += .030 * k * np.exp(-((q - .55) / .4) ** 2) * noise(Sg * 1., Ug * 1., .21) + .008 * k * np.exp(-((q - .5) / .35) ** 2) * noise(Sg + 5, Ug, .10)      # waves shorter than three grid steps come out as pyramids
    wv = sp ** 1.3; warp = .25 * noise(Sg, Ug, .9); z += wv * (.012 * np.sin((Sg + warp) * 15.5 + 2.4 * noise(Sg, Ug, .55)) * (.5 + .5 * noise(Sg, Ug, .7)) + .012 * noise(Sg * .8, Ug * 1.5, .16) + .006 * noise(Sg, Ug * 1.6, .07)) + .0012 * noise(Sg, Ug, .3)
    for (px, py, pz, r, yaw, *_r), a, b in zip(st, su, ss_):
        if not (s0 + 1 < b < s1 - 1.5) or abs(a) > 5: continue
        i0, i1 = int((b - s0 - 3 * r - .1) / ds), int((b - s0 + 7 * r + .3) / ds); k0, k1 = int((a + 3.1 + ex - 2.4 * r) / du), int((a + 3.1 + ex + 2.4 * r) / du) + 1; sl = (slice(max(i0, 0), i1), slice(max(k0, 0), k1)); q, w = (Sg[sl] - b) / r, (Ug[sl] - a) / r
        if q.size == 0: continue
        V = min(float(sp[min(int((b - s0 - r) / ds), len(s) - 1), np.clip(int((a + 3.1 + ex) / du), 0, nU - 1)]), 1.2); lv = float(plan._water_s(np.array([b]))[0]); top = pz + r * .7 * float(_r[2]) - lv
        if V < .10 or top < -.07: continue
        e = np.hypot(q, w); bow = np.exp(-((e - 1.05) / .22) ** 2) * np.clip(-q / np.maximum(e, .1), 0, 1); wk = np.exp(-((np.abs(w) - .55 - .16 * np.clip(q, 0, 9)) / .20) ** 2) * (q > -.2) * np.exp(-np.clip(q, 0, 9) / 2.2); hol = np.exp(-(w / .6) ** 2) * np.exp(-((q - 1.25) / .5) ** 2); am = min(V, 1.) * min(r, .4); z[sl] += am * (.13 * bow + .06 * wk - .12 * hol); fs = np.clip((V - .28) * 1.5, 0, 1) * min(1, r / .12) * (1 if top > -.02 else .5); foam[sl] = np.maximum(foam[sl], fs * np.maximum(.55 * bow, np.maximum(.62 * wk * (q > .3), .62 * np.exp(-(w / .75) ** 2) * np.exp(-np.clip(q - 1., 0, 9) / 1.3) * (q > .9))))
    foam = np.maximum(foam, .55 * ss(.40, .85, sp) * np.clip(.35 + .9 * noise(Sg, Ug, .45) + .5 * noise(Sg, Ug * 2, .16), 0, 1)); Z = wl + z + .002; V = np.stack([x, y, Z], -1).reshape(-1, 3); wetm = (Z > h - .04); n, k = Sg.shape; i = (np.arange(n - 1)[:, None] * k + np.arange(k - 1)[None]).ravel(); f = np.stack([i, i + k, i + k + 1, i + 1], 1); f = f[wetm.ravel()[f].any(1)]; uu, inv = np.unique(f, return_inverse=True); f = inv.reshape(-1, 4); a_, b_ = V[uu][f[:, 1]] - V[uu][f[:, 0]], V[uu][f[:, 3]] - V[uu][f[:, 0]]; f = f if np.cross(a_, b_)[:, 2].mean() > 0 else f[:, ::-1]
    churn = np.maximum(churn, .55 * (foam > .3)); arc = np.concatenate([np.zeros((1, Sg.shape[1])), np.cumsum(np.hypot(ds, np.diff(Z, axis=0)), 0)]) + s0; arc = np.stack([np.convolve(np.pad(r_, 6, "edge"), np.ones(13) / 13, "valid") for r_ in arc]); C = np.stack([np.clip(foam, 0, 1), np.clip(sp / 2, 0, 1), np.clip(churn, 0, 1)], -1).reshape(-1, 3); me = ck.mesh("CREEKP_water", V[uu], f, uv=np.stack([arc, Ug], -1).reshape(-1, 2)[uu], col=C[uu], mats=[m]); ck.obj("CREEKP_water", me, solo=1, ue_col=0, ue_shadow=0); say("water verts", len(uu), "speed", np.round(np.percentile(sp[dep > .03], [5, 50, 95]), 2).tolist())
    zz = lambda s, u: b_water.surface(s) + .004
    for nm, a, b in (("up", 235., s0 + .02), ("down", s1 - .06, 400.)): b_water.ribbon("CREEKP_water_" + nm, g.creek_at, zz, plan.creek_hw, a, b, .2, 20, m, lambda s, u: .25 + 0 * s, lambda s, u: sum(.9 * np.exp(-((s - f - .3) / .4) ** 2) for f, d in plan.FALLS) + 0 * u)
# ---------------------------------------------------------------- wood: roots, logs, sticks
def msglb(key, id, name, **o):
    """Megascans GLB on our prop material (never into a public place)"""
    ck.bring.M[key] = ("ms", id, 0, "r", dict(tex=2048)); ms = ck.bring.get(key)
    for me in ms:
        for m in me.materials:
            if m and m.get("ue") == "tile" and not m.get("crk"): pmat.dress(m, **o); m["crk"] = 1; m.name = name
    return ms
def wood():
    dead = dict(moss=.55, tint=(1.25, 1.12, .95), vary=.3, wet=.45); W = {}
    def kit(key, id, names, **o): W[key] = [m for i, n in enumerate(names) for m in pmat.scan(f"ckp_{key}{i}", id, n, "CREEKP_wood_" + key, **{**dead, **o})]
    kit("rootc", "root_cluster_02", [f"root_cluster_02_{c}" for c in "b"], tint=(1.5, 1.3, 1.05), moss=.2); kit("rootbig", "root_cluster_02", ["root_cluster_02_a"], tint=(1.5, 1.3, 1.05), moss=.4); kit("root1", "single_root", ["LOD2"], tint=(1.4, 1.2, 1.0), moss=.35); kit("pine", "pine_roots", ["pine_roots_a", "pine_roots_b"], tint=(1.2, 1.1, .95), moss=.25); kit("log", "dead_tree_trunk", ["dead_tree_trunk"], moss=.85); kit("log2", "dead_tree_trunk_02", ["LOD2"], moss=.8); kit("br", "dry_branches_medium_01", ["_a", "_b", "_c"], moss=.15, tint=(1.1, 1.0, .88)); say("wood kinds", {k: [np.round(ck.co(m).max(0) - ck.co(m).min(0), 2).tolist() for m in l] for k, l in W.items()})
    W["rot"] = [m for m in msglb("ckp_mslog", "mossy_log_tjrtcibda_mid", "CREEKP_wood_rot", moss=.3, tint=(1.1, 1.05, .95), vary=.2, wet=.5)]
    def laidin(name, me, x, y, yaw, s, tree):
        """scanned piece with its own soil round it. The soil goes under mine: every point as high over my ground as it was over the scan's. tree: a stump keeps standing upright"""
        me = me.copy(); v = ck.co(me).astype(float); top = v[v[:, 2] > .8 * v[:, 2].max()][:, :2].mean(0) if tree else (v[:, :2].min(0) + v[:, :2].max(0)) / 2; h_ = np.ptp(v[:, :2], axis=0) / 2; d = np.hypot(*(v[:, :2] - top).T) if tree else np.hypot(*((v[:, :2] - top) / h_).T); q = d > .62 * np.percentile(d, 98)
        for _ in range(4 if tree else 8): A = np.c_[v[:, :2], np.ones(len(v))]; p = np.linalg.lstsq(A[q], v[q, 2], rcond=None)[0]; e = v[:, 2] - A @ p; q = q & (np.abs(e) < 2 * np.std(e[q])) & (e < (9 if tree else 1.2 * np.std(e[q])))
        ov = v[:, 2] - A @ p; w = (v[:, :2] - top) * s; c_, s_ = math.cos(yaw), math.sin(yaw); X_ = x + w[:, 0] * c_ - w[:, 1] * s_; Y_ = y + w[:, 0] * s_ + w[:, 1] * c_; k = ss(.35, .75, d) if tree else 1.; Z_ = HZ(X_, Y_) * (.35 + .65 * k) + hz(x, y) * (.65 - .65 * k) + ov * s - (.045 + .10 * ss(.75, 1.0, d) if tree else .035 + .09 * ss(.72, 1.05, d)); Q_ = np.stack([X_, Y_, Z_], 1)
        if not tree:      # rocks lie in the plane of the bank (pushed up and down only, they were pulled long on a steep one), what is left of the ground's shape comes on top
            e_ = .4; gx = (hz(x + e_, y) - hz(x - e_, y)) / (2 * e_); gy = (hz(x, y + e_) - hz(x, y - e_)) / (2 * e_); nn = np.array([-gx, -gy, 1.]) / math.sqrt(1 + gx * gx + gy * gy); bx = np.array([1, 0, gx]) / math.hypot(1, gx); by = np.cross(nn, bx); wx, wy = X_ - x, Y_ - y; f_ = np.array([x, y, hz(x, y)]) + wx[:, None] * bx + wy[:, None] * by; Q_ = f_ + (ov * s)[:, None] * nn; Q_[:, 2] += np.clip(HZ(f_[:, 0], f_[:, 1]) - f_[:, 2], -.22, .12) - .035 - .09 * ss(.72, 1.05, d)
        me.vertices.foreach_set("co", Q_.astype(np.float32).ravel()); a = me.attributes.get("custom_normal"); a and me.attributes.remove(a); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.update(); ck.obj(f"{name}_{n[0]}", me, solo=1, **({} if tree else dict(ue_col=1))); n[0] += 1
    STUMP = msglb("ckp_msstump", "mossy_stump_ti3mdirda_mid", "CREEKP_wood_stump", moss=.25, tint=(1.1, 1.05, .95), vary=.1, wet=.5); BANK = [fine(pmat.msrock("xjijdiz", name="CREEKP_stone_bank", moss=.2, tint=(1.15, 1.12, 1.05), desat=.1, vary=.15, wet=.45))]
    n = [0]
    def lay(k, x, y, yaw, s=1., z=None, sink=.3, pitch=0., roll=0.): me = W[k][rng.integers(len(W[k]))]; v = ck.co(me); hh = (v[:, 2].max() - v[:, 2].min()) * s; zz = (hz(x, y) if z is None else z) - sink * hh; M = Matrix.Translation((x, y, zz)) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(pitch, 4, "X") @ Matrix.Rotation(roll, 4, "Y") @ Matrix.Scale(s, 4); ck.obj(f"CREEKP_wood_{k}_{n[0]}", me, M); n[0] += 1
    bark = pmat.prop("CREEKP_wood_rootbark", "bark_brown_02", size=.6, moss=.30, tint=(.92, .88, .80), vary=.2); RT = {}; KIND = dict(maple=("tree_bark_03", (.45, .45, .53)), oak=("bark_willow_02", (.58, .56, .54)), beech=("bark_platanus", (1.20, 1.44, 1.63)), hem=("pine_bark", (.80, .80, .80)))      # the bark of the tree the root belongs to, with its brightness (ue_crk.py bark, FLORA mats.py)
    def root(P, r0, r1, n_=9, up=6, kind="fine"):
        P = np.asarray(P, float); t = np.linspace(0, 1, len(P)); q = np.linspace(0, 1, up * len(P)); from_ = np.stack([np.interp(q, t, P[:, i]) for i in range(3)], 1); kern = np.array([1, 4, 6, 4, 1]) / 16
        for _ in range(3): from_[1:-1] = np.stack([np.convolve(np.pad(from_[:, i], 2, "edge"), kern, "valid") for i in range(3)], 1)[1:-1]
        ln = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(from_, axis=0), axis=1))]); r = r0 + (r1 - r0) * q ** .7; r = r * (1 + .16 * np.sin(ln * 17 + P[0, 0] * 7) + .10 * np.sin(ln * 41 + P[0, 1] * 5)); V, F_, U = ck.tube(from_, np.maximum(r, .003), n_); c = from_[np.minimum(np.arange(len(V)) // (n_ + 1), len(from_) - 1)]; V = c + (V - c) * (1 + (.09 * noise(V[:, 0] * 1. + V[:, 2], V[:, 1] - V[:, 2], .11) + .04 * noise(V[:, 0] * 1. + V[:, 2] + 5, V[:, 1] - V[:, 2], .05)))[:, None]; RT.setdefault(kind, []).append((V, F_, U))
    # roots of the bank trees: they leave the trunk thick, wander, dive into the ground and come out again, over the lip and down the washed out bank
    import json; trees = json.load(open(pg.R + "/checks/CREEK/ptrees.json")); nb = 0
    def crawl(x, y, a, L, r0, r1, down=None, wig=.55, dive=.05, out=0., kind="fine"):
        L = L + out; m = max(5, int(L / .11)); st = L / m; free = np.clip((np.arange(m) * st - out) / .25, 0, 1); th_ = a + np.cumsum(rng.normal(0, wig, m) * .55 * free) * .6; X, Y = [x], [y]      # straight out of the trunk first (out = metres still inside it), then it may wander
        for q, fr in zip(th_, free):
            if down is not None and fr > .5: dx, dy = down(X[-1], Y[-1]); q = math.atan2(math.sin(q) * .55 + dy, math.cos(q) * .55 + dx)
            X.append(X[-1] + math.cos(q) * st); Y.append(Y[-1] + math.sin(q) * st)
        X, Y = np.array(X), np.array(Y); z = HZ(X, Y); q = np.linspace(0, 1, m + 1); r = r0 + (r1 - r0) * q ** .8; v_ = q * L - out; z = z + r * .12 + r0 * .55 * np.exp(-np.maximum(v_, 0) / (r0 * 3.2)) * (out > 0) - dive * np.clip(np.sin(q * L * rng.uniform(2.2, 4.2) + rng.uniform(0, 6)) + .25, 0, 2) * np.clip((v_ - .10) / .15, 0, 1) - (.05 + r0) * np.clip((q - .72) / .28, 0, 1) ** 2 - (.04 + 1.6 * r0) * np.clip(1 - q / .22, 0, 1) ** 2 * (out <= 0); z = np.minimum.accumulate(np.maximum(z, z[0] - 9)) if False else z; root(np.stack([*over(X, Y), z], 1), r0, r1, 14 if r0 > .02 else 9, 6, kind)      # half sunk all along, the tip goes into the ground
    for tx, ty, tr_, sp_ in []:      # was: trees. Off since 25 Dec 16:30: every tube beside a scanned foot looks like a log leaned on the trunk (WORLD 1 2, picture h_ground)
        kd = sp_ if sp_ in KIND else "fine"
        if tr_ < .080: continue      # a whip as thick as a thumb has no roots like arms
        u, s = plan.creek_uv(np.array([tx]), np.array([ty])); u, s = float(u[0]), float(s[0]); hw = float(plan.creek_hw(np.array([s]))[0]); sd = np.sign(u); gap = abs(u) - hw; d_ = float(at("d", tx, ty)); near_ = 296 < s < 346 and gap < 4.2
        if not near_ and (d_ > 6 or math.hypot(tx - pg.BC[0], ty - pg.BC[1]) > 20): continue
        nb += near_; _, _, h = cr(s, 0); toc = math.atan2(-sd * math.cos(h), sd * math.sin(h)); dn = lambda x, y, c=(math.cos(toc), math.sin(toc)): (c[0] * .7, c[1] * .7)
        in_ = tr_ * .22; thick = float(np.clip(tr_ / .25, .35, 1.25)); a0 = rng.uniform(0, 6.283); nr = int(rng.integers(5, 8))
        for k in range(nr):      # the trunk has the root flare of a scan (pfeet.py). What comes up again further out: short backs of roots, both ends in the soil
            if rng.random() < .45: continue
            a = a0 + (k + rng.uniform(-.28, .28)) * 6.283 / nr; f_ = tr_ * rng.uniform(3.6, 6.); crawl(tx + f_ * math.cos(a), ty + f_ * math.sin(a), a, rng.uniform(.35, .95) * thick ** .5, tr_ * rng.uniform(.06, .11), .004, None, .55, .02, 0., kd)
        if near_:
            for k in range(rng.integers(4, 7)): a = toc + rng.normal(0, .55); f_ = min(tr_ * rng.uniform(2.6, 3.8), max(gap * .5, tr_ * 2.4)); crawl(tx + f_ * math.cos(a), ty + f_ * math.sin(a), a, max(.45, gap - f_ + rng.uniform(.1, .7)), tr_ * rng.uniform(.07, .14), .004, dn, .8, .03, 0., kd)
    X, Y = np.meshgrid(np.arange(pg.X0 + 1, pg.X0 + pg.NX * pg.ST - 1, .13), np.arange(pg.Y0 + 1, pg.Y0 + pg.NY * pg.ST - 1, .13), indexing="ij"); X, Y = X.ravel(), Y.ravel(); hw_ = at("h", X, Y) - at("wl", X, Y); c = (at("cut", X, Y) > .4) & (at("slope", X, Y) > .7) & (hw_ > .32) & (hw_ < .66); X, Y = X[c], Y[c]
    nf = 0
    for i in rng.permutation(len(X))[:170]:                     # fine roots at the lip, in bunches: they come out of the soil, lie on the washed out bank, wander down and go back in. Never free in the air: single arcs looked like staples
        for _ in range(int(rng.integers(2, 6))):
            x, y = X[i] + rng.normal(0, .10), Y[i] + rng.normal(0, .10); L = rng.uniform(.18, .85) * rng.uniform(.5, 1); m = max(5, int(L / .035)); st = L / m; tn = rng.normal(0, .5); Q = [(x, y)]
            for k in range(m): gx, gy = float(at("gx", x, y)), float(at("gy", x, y)); tn = tn * .86 + rng.normal(0, .34); a = math.atan2(-gy, -gx) + float(np.clip(tn, -1.5, 1.5)); x += math.cos(a) * st; y += math.sin(a) * st; Q.append((x, y))
            Q = np.array(Q); t = np.linspace(0, 1, m + 1); r0 = float(np.exp(rng.normal(-5.75, .42))); st_ = np.hypot(1, at("slope", Q[:, 0], Q[:, 1])); z = HZ(Q[:, 0], Q[:, 1]) + st_ * (r0 * (.45 - .6 * t) - .016 * (1 - np.clip(t / .12, 0, 1)) - .020 * np.clip((t - .72) / .28, 0, 1) - r0 * 1.5 * np.clip(np.sin(t * L * rng.uniform(9, 20) + rng.uniform(0, 6)) - .25, 0, 1)); root(np.c_[np.stack(over(Q[:, 0], Q[:, 1]), 1), z], r0, r0 * .15, 6, 3); nf += 1
    say("fine roots", nf)
    # roots across the path: polished on top
    for s in (307.4, 308.6, 311.2, 312.0, 313.4, 326.2, 327.1, 328.7, 329.4, 331.8, 333.0): x0, y0, h = (float(q) for q in g.path_at(s, .75 * (1 if rng.random() < .5 else -1))); a = math.atan2(float(g.path_at(s + rng.normal(0, .4))[1]) - y0, float(g.path_at(s + rng.normal(0, .4))[0]) - x0); crawl(x0, y0, a, rng.uniform(1.0, 2.0), rng.uniform(.022, .042), .008, None, .45, .03)
    for kd, R_ in RT.items(): V, F_, U = ck.join(R_); nm = "CREEKP_wood_roots" + ("" if kd == "fine" else "_" + kd); ck.obj(nm, ck.mesh(nm, V, F_, uv=U, mats=[bark if kd == "fine" else pmat.prop("CREEKP_wood_rootbark_" + kd, KIND[kd][0], size=.6, moss=.30, tint=KIND[kd][1], vary=.15)]), solo=1, ue_col=0); say("root tubes", kd, len(R_), "trees at the bank", nb, "verts", len(V))
    # scanned roots along the foot of the cut bank
    done = []; X2, Y2 = X, Y
    for i in rng.permutation(len(X2)):
        x, y = X2[i], Y2[i]
        break      # the scanned roots are slabs with soil on them and look like cardboard
        if any((x - a) ** 2 + (y - b) ** 2 < 1.0 for a, b in done) or math.hypot(*(np.array([x, y]) - pg.BC)) < 2.2: continue
        done.append((x, y)); gx, gy = float(at("gx", x, y)), float(at("gy", x, y)); lay("rootc" if rng.random() < .75 else "root1", x, y, math.atan2(gy, gx) + math.pi / 2 + rng.normal(0, .5) + (math.pi / 2 if rng.random() < .5 else 0), rng.uniform(.8, 1.5), None, .45, 0, 0)
    # logs: one across the creek above the step, old and green; one caught at the step; one lying in the wood
    x, y, h = cr(306.2, .35); lay("log2", x, y, h + math.pi / 2 + .32, 1.55, float(plan._water_s(np.array([306.]))[0]) + .62, .5, 0, .06); x, y, h = cr(313.7, .55); lay("log", x, y, h + 1.1, .95, float(plan._water_s(np.array([313.]))[0]) + .10, .5, .10, .05); x, y, h = cr(330.8, -5.2); lay("log", x, y, h + .5, 1.3, None, .28); x, y, h = cr(309.5, 5.6); lay("log2", x, y, h + .2, .9, None, .22); [laidin("CREEKP_wood_stump" if kd == "stump" else "CREEKP_bankrocks", me, x, y, a, k, kd == "stump") for kd, x, y, a, k, _ in __import__("placed").PLACED for me in (STUMP if kd == "stump" else BANK)]
    for s, u, a, k in [(311.0, 4.1, .4, 2.1), (324.6, -3.9, 1.9, 2.5), (337.0, -3.4, 1.0, 1.8), (305.2, 5.2, 2.6, 2.3), (329.3, 5.0, .9, 1.7), (316.2, -4.4, 2.2, 2.0)]: x, y, h = cr(s, u); at("tread", x, y) < .05 and lay("rot", x, y, h + a, k, None, .22, rng.normal(0, .06), rng.normal(0, .05))      # rotten pieces of a log
    for s, u, a, k in [(313.2, -.9, .5, 1.3), (313.5, 1.5, 1.4, 1.1), (314.1, -.1, 2.4, 1.), (304.6, 1.4, .2, 1.2), (316.6, 1.7, .9, 1.), (318.4, -1.2, 2.0, 1.1), (326.0, -1.1, .4, 1.2), (329.4, 1.9, 1.1, 1.), (333.3, 1.1, 2.6, 1.1), (300.2, 2.3, .7, 1.2)]: x, y, h = cr(s, u); w0 = float(plan._water_s(np.array([s]))[0]); lay("br", x, y, h + a, k, max(hz(x, y), w0) + .05, .45, rng.normal(0, .15), rng.normal(0, .1))
    m = 0
    while m < 30:
        x, y = rng.uniform(pg.X0 + 2, pg.X0 + pg.NX * pg.ST - 2), rng.uniform(pg.Y0 + 2, pg.Y0 + pg.NY * pg.ST - 2)
        if at("tread", x, y) > .05 or at("d", x, y) < 1.7 or at("grav", x, y) > .5 or at("h", x, y) - at("wl", x, y) < .1 or math.hypot(x - pg.BC[0], y - pg.BC[1]) > 17: continue
        lay("br", x, y, rng.uniform(0, 6.28), rng.uniform(.7, 1.3), None, .2); m += 1
    say("wood pieces", n[0])
def bridge():
    import pbridge; pbridge.build(); say("bridge ok")
parts = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else []
for f in (ground, stones, water, wood, bridge):
    if not parts or f.__name__ in parts: f()
for o in ck.COL.objects:                                   # the Cycles look needs to know which meshes carry a colour
    if o.type == "MESH" and "Col" not in o.data.color_attributes and not o.data.get("cc"):
        o.data["cc"] = 1; a = o.data.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", np.ones(len(o.data.vertices) * 4, np.float32))
bpy.ops.wm.save_as_mainfile(filepath=pg.R + "/world/blend/CREEKP.blend", compress=False); say("saved", len(ck.COL.objects), "objects")
