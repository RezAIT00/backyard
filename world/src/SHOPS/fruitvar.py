"""fruitvar.py   repaints scans so that no two pieces are alike: KEY_v0.. in assets/conv, used by produce.py through vary().   ./bl.sh - ../../world/src/SHOPS/fruitvar.py [key ...]
Every texel knows where on the fruit it sits (the UVs are drawn once with positions), so streaks run from stalk to blossom end and flour lies on top."""
import bpy, sys, os, json, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import bring, uemat; from mathutils import Matrix
D = bring.CONV + "/tex/"; L = np.array([.2126, .7152, .0722], np.float32)
def rd(f):
    im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[..., :3].copy()
def lin(a): return np.where(a < .04045, a / 12.92, ((np.maximum(a, 0) + .055) / 1.055) ** 2.4).astype(np.float32)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a < .0031308, a * 12.92, 1.055 * np.maximum(a, 1e-7) ** (1 / 2.4) - .055).astype(np.float32)
def posmap(me, n):
    """object position for every texel, holes filled from their neighbours"""
    me.calc_loop_triangles(); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].uv.foreach_get("vector", uv); uv = uv.reshape(-1, 2); co = bring._co(me); vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); P = np.zeros((n, n, 3), np.float32); M = np.zeros((n, n), bool)
    for t in me.loop_triangles:
        l = list(t.loops); a = uv[l] * n - .5; p = co[vi[l]]; x0, y0 = np.floor(a.min(0)).astype(int) - 1; x1, y1 = np.ceil(a.max(0)).astype(int) + 2; x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, n), min(y1, n); d = (a[1, 1] - a[2, 1]) * (a[0, 0] - a[2, 0]) + (a[2, 0] - a[1, 0]) * (a[0, 1] - a[2, 1])
        if abs(d) < 1e-9 or x1 <= x0 or y1 <= y0: continue
        X, Y = np.meshgrid(np.arange(x0, x1), np.arange(y0, y1)); u = ((a[1, 1] - a[2, 1]) * (X - a[2, 0]) + (a[2, 0] - a[1, 0]) * (Y - a[2, 1])) / d; v = ((a[2, 1] - a[0, 1]) * (X - a[2, 0]) + (a[0, 0] - a[2, 0]) * (Y - a[2, 1])) / d; w = 1 - u - v; k = np.minimum(np.minimum(u, v), w) > -.02; q = np.stack([u, v, w], -1) @ p; s = P[y0:y1, x0:x1]; s[k] = q[k]; M[y0:y1, x0:x1] |= k
    for _ in range(24):
        if M.all(): break
        S = np.zeros_like(P); N = np.zeros((n, n), np.float32)
        for ax, sh in ((0, 1), (0, -1), (1, 1), (1, -1)): m = np.roll(M, sh, ax); S += np.roll(P, sh, ax) * m[..., None]; N += m
        f = ~M & (N > 0); P[f] = S[f] / N[f][:, None]; M |= f
    return P
from concurrent.futures import ThreadPoolExecutor; POOL = ThreadPoolExecutor(8)
def noise(Q, seed, f=1., n=28, oct=3):
    """smooth random field over any coordinates, about 0 +- 1"""
    r = np.random.default_rng(seed); o = np.zeros(Q.shape[:-1], np.float32); A = 0
    for i in range(oct):
        a = .55 ** i; K = r.normal(0, f * 2 ** i, (n, Q.shape[-1])).astype(np.float32); ph = r.uniform(0, 6.283, n)
        def part(j): z = np.zeros_like(o); [np.add(z, a * np.cos(Q @ K[m] + np.float32(ph[m])), out=z) for m in range(j, n, 8)]; return z
        for z in POOL.map(part, range(8)): o += z
        A += a * a
    return o / math.sqrt(n / 2 * A)
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def blur(a, s):
    k = int(s * 3); w = np.exp(-.5 * (np.arange(-k, k + 1) / s) ** 2); w /= w.sum()
    for ax in (0, 1): a = np.apply_along_axis(lambda v: np.convolve(np.pad(v, k, "wrap"), w, "valid"), ax, a)
    return a.astype(np.float32)
def save(key, v, me, B, O, N, edit=None):
    k = f"{key}_v{v}"; f = D + k + "_0"; bring._save(np.clip(B, 0, 1), f + "_base.png", True); bring._save(np.clip(O, 0, 1), f + "_orm.png", False); bring._save(np.clip(N, 0, 1), f + "_n.png", False); m = me.copy(); m.name = k + "_t"; m.materials.clear(); m.materials.append(uemat.tile(f"BR_{k}_0", files=dict(base=f + "_base.png", orm=f + "_orm.png", n=f + "_n.png"), size=1, var=.03)); edit and edit(m); p = f"{bring.CONV}/{k}.blend"; bpy.data.libraries.write(p, {m}, fake_user=True); print("BY variant", k)
def src(key, hi=None): q = bring.get(hi or key); d = json.loads(q[0].materials[0]["tile"]); assert len(q) == 1 and len(q[0].materials) == 1, (key, len(q), len(q[0].materials)); return q[0], rd(d["base"]), rd(d["orm"]), rd(d["n"])
def hexl(h): return lin(np.array([int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)], np.float32))
def apples():
    me, b, o, n = src("ms_red_apple"); S = b.shape[0]; P = posmap(me, S); C = lin(b); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); c = (lo + hi) / 2; R = float((hi - lo)[:2].max() / 2); q = (P - c) / R; th = np.arctan2(q[..., 1], q[..., 0]); z = q[..., 2]; rh = np.hypot(q[..., 0], q[..., 1]); ring = np.stack([np.cos(th), np.sin(th)], -1); Y = C @ L; fine = np.clip(Y / np.maximum(blur(Y, S / 60), 1e-4), .6, 2.2); skin = ss(b[..., 0] - b[..., 1], .10, .28)      # stalk, hollow and blossom end stay as scanned
    skin = skin * (1 - (1 - ss(rh, .10, .17)) * (z > .35))      # the stalk itself
    for v, (cover, ye, r1, r2) in enumerate(((.80, "#d6b04c", "#b0241c", "#7e1014"), (.56, "#cdb450", "#b83022", "#941a1a"), (1.15, "#c0903e", "#a01816", "#640c10"), (.66, "#b4b04a", "#aa1e1a", "#80121a"))):
        ye, r1, r2 = map(hexl, (ye, r1, r2)); sun = .36 * np.cos(th - 1.1 * v) + .16 * z; lg = noise(np.concatenate([ring * 1.2, z[..., None] * .9], -1), 10 + v, 1.) * .34; st = noise(np.concatenate([ring * 13, z[..., None] * 1.0], -1), 30 + v, 1., 44); st2 = noise(np.concatenate([ring * 30, z[..., None] * 2.2], -1), 50 + v, 1., 44); st3 = noise(np.concatenate([ring * 58, z[..., None] * 5.], -1), 60 + v, 1., 44); hol = (1 - ss(rh, .16, .62)) * (z > 0) * 1.5 + (1 - ss(rh, .10, .40)) * (z < 0) * .9
        a = np.clip(cover + sun + lg - hol + .13 * st + .17 * st2 + .13 * st3, -1, 2.5); a = ss(a, -.55, 1.05); deep = ss(cover + sun * 1.2 + lg + .25 * st, .3, 1.5); red = r1 * (1 - deep[..., None]) + r2 * deep[..., None]; red = red * (1 + .10 * np.clip(st2, -1.6, 1.6)[..., None] + .07 * np.clip(st3, -1.6, 1.6)[..., None]); g = ye * (1 + .07 * np.clip(st, -2, 2)[..., None]) * np.array([1 - .10 * (v == 3), 1, .9]); N_ = noise(q * 2.2, 70 + v)[..., None]; g = g * (1 - np.clip(N_, 0, 1) * np.array([.16, .02, .10])); x = (g * (1 - a[..., None]) + red * a[..., None]) * fine[..., None] ** .85
        r_ = np.random.default_rng(v); x = x * skin[..., None] + C * (1 - skin[..., None])
        for _ in range(r_.integers(2, 6)):      # small bruises and russet
            j = P[r_.integers(0, S), r_.integers(0, S)]; e = np.linalg.norm(P - j, axis=-1) / (R * r_.uniform(.05, .13)) + .35 * noise(q * 9, 90 + v); w = (1 - ss(e, .5, 1.1))[..., None] * .55 * skin[..., None]; x = x * (1 - w) + np.array([.22, .11, .035]) * w
        O = o.copy(); O[..., 1] = np.clip(o[..., 1] * .62 + .06 * noise(q * 3, 5 + v) - .02, .2, .8) * skin + o[..., 1] * (1 - skin); save("ms_red_apple", v, me, srgb(x), O, n)
def peppers():
    for key, hi, tone in (("ms_red_bell_pepper", "ms_red_bell_hi", (((.80, .36, .26), 0), ((.64, .26, .22), .5), ((.95, .62, .22), .0))), ("ms_green_bell_pepper", "ms_green_bell_hi", (((.86, .86, .9), 0), ((.62, .72, .8), 0), ((1.0, .95, .8), .14)))):
        me, b, o, n = src(key, hi); S = b.shape[0]; P = posmap(me, S); C = lin(b); lo, hi_ = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); q = (P - (lo + hi_) / 2) / float((hi_ - lo).max() / 2); red = key[3] == "r"; skin = ss(b[..., 0] - b[..., 1], .12, .3) if red else 1 - ss(b[..., 2], .10, .22)
        for v, (t, bl) in enumerate(tone):
            f = noise(q * 1.6, 7 + v)[..., None]; x = C * np.array(t) * (1 + .13 * f); w = ss(noise(q * 1.3, 17 + v) + q[..., 2] * .8, .5, 1.6)[..., None] * bl; x = x * (1 - w) + (np.array([.055, .050, .008]) if red else np.array([.30, .10, .012])) * w; x = x * skin[..., None] + C * (1 - skin[..., None]); O = o.copy(); O[..., 1] = np.clip(o[..., 1] * .36 + .03 * noise(q * 4, 3 + v), .12, .5) * skin + o[..., 1] * (1 - skin); save(key, v, me, srgb(x), O, n)
def baguettes():
    me, b, o, n = src("ms_baguette_bread", "ms_baguette_hi"); S = b.shape[0]; P = posmap(me, S); C = lin(b); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); hl = float(hi[0] - lo[0]) / 2; up = (P[..., 2] - lo[2]) / (hi[2] - lo[2]); X = (P[..., 0] - (lo[0] + hi[0]) / 2) / hl; Y = C @ L; q = P * 22.
    sat = (b[..., 0] - b[..., 2]); cut = 1 - ss(sat + .6 * (blur(Y, S / 40) - Y), .26, .36)      # pale torn insides of the slashes
    for v, (dark, gold, fl) in enumerate(((.95, 1.0, .15), (.62, .95, .30), (.80, 1.05, .75), (.48, .92, .10))):
        t = np.clip(dark + .16 * noise(q, 3 + v) - .22 * ss(np.abs(X), .72, 1.), .2, 1.1)[..., None]; crust = C * (t ** np.array([.75, 1.15, 1.7])) * np.array([1.05, .90 * gold, .72]); ridge = np.clip((blur(Y, 6) - Y) / .05, 0, 1)[..., None]; crust = crust * (1 - .45 * ridge); x = crust * (1 - cut[..., None] * .8) + C * np.array([1.08, 1.0, .86]) * cut[..., None] * .8; w = np.clip(ss(up, .45, .95) * ss(.35 * noise(q * 3.2, 40 + v, 1., 40) + .8 * noise(q * .6, 45 + v) + .30 * noise(q * 26, 47 + v, 1., 40), -.3, 2.0) * fl * (1 - .6 * cut), 0, .85)[..., None]; x = x * (1 - w) + np.array([.80, .76, .68]) * w; sp = ss(noise(q * 7, 60 + v, 1., 40), 1.6, 2.4)[..., None] * .35; x = x * (1 - sp * np.array([.7, .9, 1.]))
        L_ = (1.24, 1.42, 1.02, 1.30)[v]
        def shape(m, v=v, L_=L_):
            """longer than the scan, a little bent, one with its end broken off"""
            import bmesh; bm = bmesh.new(); bm.from_mesh(m); mx = (lo[0] + hi[0]) / 2
            if v == 2:
                cx = mx + hl * .62; g = bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(cx, 0, 0), plane_no=(1, .25, .12), clear_outer=True)["geom_cut"]; ed = [e for e in g if isinstance(e, bmesh.types.BMEdge)]; uvl = bm.loops.layers.uv[0]; ro = np.random.default_rng(9); vs = list({w_ for e in ed for w_ in e.verts}); c = sum((w_.co for w_ in vs), vs[0].co * 0) / len(vs); cu = np.argwhere(cut > .9); ring = [ed]; cen = bm.verts.new(c + type(c)((.012, 0, .003)))
                mid = {w_: bm.verts.new(c.lerp(w_.co, .55) + type(c)((float(ro.uniform(-.004, .012)), 0, 0))) for w_ in vs}; pt = P[..., :][cut > .9]; ij = cu[len(cu) // 2]; base = ((ij[1] + .5) / S, (ij[0] + .5) / S); uu = lambda p: (base[0] + (p.y - c.y) * .35, base[1] + (p.z - c.z) * .35)
                for e in ed:
                    a_, b_ = e.verts
                    for poly in ((a_, b_, mid[b_], mid[a_]), (mid[a_], mid[b_], cen)):
                        f_ = bm.faces.new(poly); f_.smooth = True
                        for l_ in f_.loops: l_[uvl].uv = uu(l_.vert.co)
                bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            for w_ in bm.verts: x_ = (w_.co.x - mx) / hl; w_.co.x = mx + (w_.co.x - mx) * L_; w_.co.y += (.010, -.014, .006, .018)[v] * (x_ * x_ - .3); w_.co.z *= (1.04, .94, 1.1, 1.)[v]; w_.co.y *= (1.0, .92, 1.06, .96)[v]
            bm.to_mesh(m); bm.free()
            if m.has_custom_normals: bpy.context.view_layer.update(); m.attributes.remove(m.attributes["custom_normal"]) if "custom_normal" in m.attributes else None
        O = o.copy(); O[..., 1] = np.clip(o[..., 1] * .72 + .10 * w[..., 0] + .12 * cut, .4, .95); save("ms_baguette_bread", v, me, srgb(x), O, n, shape)
def clementines():
    """the scans are salmon pink under warm lamps: real peel is a clear orange, some a little yellow, some deep"""
    for key, tone in (("ms_clementine2", ((1.0, 2.35, 1.), (.90, 2.75, 1.))), ("ms_clementine", ((1.22, 1.12, .40), (1.12, 1.36, .40)))):
        me, b, o, n = src(key); P = posmap(me, b.shape[0]); C = lin(b); lo, hi = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); q = (P - (lo + hi) / 2) / float((hi - lo).max() / 2); skin = ss(b[..., 0] - b[..., 1], .12, .28)[..., None]
        for v, t in enumerate(tone): f = noise(q * 1.5, 80 + v)[..., None]; x = C * np.array(t) * (1 + f * np.array([.03, .10, .10])) + np.array([0, 0, .006]); O = o.copy(); O[..., 1] = np.clip(o[..., 1] * .82, .25, .9); save(key, v, me, srgb(x * skin + C * (1 - skin)), O, n)
if __name__ == "__main__":
    a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"] or ["apples", "peppers", "baguettes", "clementines"]; [globals()[x]() for x in a]
