"""piles.py [name part ...]   lets scanned fruit and bread fall into their boxes with real physics (Blender's Bullet) and keeps where every piece came to rest: tex/PILES.json {name: [[key, scale, x, y, z, qw, qx, qy, qz], ...]} in the box's own frame (origin = middle of its underside, y to the back).
First the box is filled behind high walls, then the walls sink away and the heap slides to its own slope; what rolls off the edge is taken away.   ./bl.sh - ../../world/src/SHOPS/piles.py [names]"""
import bpy, sys, os, time, math, json, random, zlib, numpy as np
from mathutils import Matrix, Euler, Vector, Quaternion
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import bring
OUT = HERE + "/tex/PILES.json"; K = 10.; round_ = round
from pilelist import PILES, FS
HULL = {}; C0 = {}      # Blender turns a body about its origin: that must be its middle, or everything rights itself like a tumbler
def hull(k):
    """the thing's convex hull with at most 60 corners: fast to simulate, never fatter than the scan"""
    if k not in HULL:
        c = bring._co(bring.get(k)[0]).astype(float); i = np.arange(60) + .5; p = np.arccos(1 - 2 * i / 60); t = np.pi * (1 + 5 ** .5) * i; D = np.c_[np.cos(t) * np.sin(p), np.sin(t) * np.sin(p), np.cos(p)]; q = c[np.unique((c @ D.T).argmax(0))]
        C0[k] = Vector(c.mean(0)); q = q - c.mean(0); import bmesh; bm = bmesh.new(); [bm.verts.new(v) for v in q]; bmesh.ops.convex_hull(bm, input=bm.verts); me = bpy.data.meshes.new("hull_" + k); bm.to_mesh(me); bm.free(); me.use_fake_user = True; HULL[k] = me
    return HULL[k]
def sim(name, keys, w, d, z0, rim, fill, tilt=0., lie=None, sc=(.90, 1.10), n=None, wob=.0, frames=260, round=0, flat=0, yaw=None, odd=None, fr=.55):
    """w, d = inside of the box; z0 = its (false) floor; rim = top edge; fill = how high it is poured above the floor. lie = angle of long things (0 = pointing to the back), None = any way round; flat = lies as modelled, turned by yaw; round = round basket of width w; odd = one piece of something else"""
    t0 = time.time(); r = random.Random(zlib.crc32(name.encode())); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc_ = bpy.context.scene
    if sc_.rigidbody_world: bpy.ops.rigidbody.world_remove()
    bpy.ops.rigidbody.world_add(); W = sc_.rigidbody_world; W.collection = W.collection or bpy.data.collections.new("rb"); W.substeps_per_frame = 12; W.solver_iterations = 20; W.point_cache.frame_start = 1; W.point_cache.frame_end = frames; sc_.frame_start = 1; sc_.frame_end = frames
    g = Matrix.Rotation(math.radians(-tilt), 3, "X") @ Vector((0, 0, -9.81 * 2.4)); sc_.use_gravity = True; sc_.gravity = g
    def body(o, kind, shape, **k):
        W.collection.objects.link(o) if o.name not in W.collection.objects else None; q = o.rigid_body; q.type = kind; q.collision_shape = shape; q.use_margin = True; q.collision_margin = 0.0; q.friction = fr; q.restitution = .02
        for a, b in k.items(): setattr(q, a, b)
    def wall(x, y, z, sx, sy, sz, move=0, rz=0.):
        me = bpy.data.meshes.new("w"); v = [(a * sx / 2, b * sy / 2, c * sz / 2) for a in (-1, 1) for b in (-1, 1) for c in (-1, 1)]; me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); o = bpy.data.objects.new("wall", me); sc_.collection.objects.link(o); o.location = (x * K, y * K, z * K); o.scale = (K,) * 3; o.rotation_euler[2] = rz; body(o, "PASSIVE", "BOX", kinematic=bool(move))
        if move:
            o.keyframe_insert("location", frame=1); o.keyframe_insert("location", frame=110); o.location.z -= move * K; o.keyframe_insert("location", frame=165)
        return o
    D = {k: bring.dims(bring.get(k)) * FS.get(k, 1.) for k in set(keys)}; vol = np.mean([np.prod(D[k]) * .55 for k in keys]); n = n or max(3, int(w * d * fill * (.47 if round else .60) / vol)); big = np.max([D[k] for k in keys], axis=0) * sc[1]; L = big.max()
    if flat: sx, sy, sz = (big[1], big[0], big[2] * 1.1) if yaw in (90, -90) else (max(big[:2]),) * 2 + (big[2] * 1.1,)
    elif lie is None: sx = sy = sz = L * 1.03
    else: q = sorted(big); sx, sy, sz = (q[1] * 1.05, L * 1.02, q[1] * 1.05) if abs(lie) < 45 else (L * 1.02, q[1] * 1.05, q[1] * 1.05)
    nx, ny = max(1, int(w / sx * (.72 if round else 1))), max(1, int(d / sy * (.72 if round else 1))); obs = []; wi, di = (w * .72, d * .72) if round else (w, d)
    t = .25; H = max(fill + .9, (n // (nx * ny) + 2) * sz + .15); wall(0, 0, z0 - .25, w + .9, d + .9, .5)
    if round:
        for i in range(16): an = i * math.pi / 8; ra = (w + t) / 2; q_ = (ra * math.cos(an), ra * math.sin(an)); wall(*q_, (rim + z0) / 2, t, w * .24, rim - z0 + .02, rz=an); wall(*q_, rim + H / 2 + .012, t, w * .24, H, H + .03, rz=an)
    else:
     for s in (-1, 1): wall(s * (w + t) / 2, 0, (rim + z0) / 2, t, d + 2 * t, rim - z0 + .02); wall(0, s * (d + t) / 2, (rim + z0) / 2, w + 2 * t, t, rim - z0 + .02); wall(s * (w + t) / 2, 0, rim + H / 2 + .012, t, d + 2 * t, H, H + .03); wall(0, s * (d + t) / 2, rim + H / 2 + .012, w + 2 * t, t, H, H + .03)
    for i in range(n):
        k = keys[i % len(keys)] if len(set(keys)) < 3 else r.choice(keys); s = r.uniform(*sc); l, j = divmod(i, nx * ny); ix, iy = j % nx, j // nx; k = odd if odd and i == n - n // 4 else k; s *= FS.get(k, 1.); dx, dy = max(0, (wi - nx * sx) / 2), max(0, (di - ny * sy) / 2)
        x = (ix + .5) * sx - nx * sx / 2 + r.uniform(-dx, dx) * .8; y = (iy + .5) * sy - ny * sy / 2 + r.uniform(-dy, dy) * .8; o = bpy.data.objects.new(k, hull(k)); sc_.collection.objects.link(o); o.rotation_mode = "QUATERNION"
        if flat: qv = Euler((r.gauss(0, .10), r.gauss(0, .10), r.uniform(0, 6.283) if yaw is None else math.radians(yaw + r.gauss(0, 9)))).to_quaternion()
        elif lie is None: qv = Quaternion([r.gauss(0, 1) for _ in range(4)]).normalized()
        else:
            ax = int(np.argmax(D[k])); a = Vector((0, 0, 0)); a[ax] = 1; qv = Quaternion((0, 0, 1), math.radians(90 + lie + r.gauss(0, 7) + (180 if r.random() < .5 and wob < 1 else 0))) @ a.rotation_difference(Vector((1, 0, 0))); qv = qv @ Quaternion(a, r.uniform(0, 6.283))
        o.rotation_quaternion = qv; c = np.array([(v.co[0], v.co[1], v.co[2]) for v in o.data.vertices]); mid = Vector((c.max(0) + c.min(0)) / 2)      # origins of the models lie at their underside: centre them for the start
        o.scale = (s * K,) * 3; o.location = Vector((x, y, z0 + .02 + (l + .5) * sz)) * K - qv @ (mid * s * K); body(o, "ACTIVE", "CONVEX_HULL", mass=.2, linear_damping=.08, angular_damping=.35); obs.append((o, k, s))
    for f in range(1, frames + 1): sc_.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get(); R = []
    for o, k, s in obs:
        M = o.evaluated_get(dg).matrix_world; l, q, _ = M.decompose(); c = l / K; l = c - q @ (C0[k] * s)
        if (abs(c.x) < w / 2 + .012 and abs(c.y) < d / 2 + .012 if not round else math.hypot(c.x, c.y) < w / 2 + .01) and c.z > z0 - .005: R.append([k, round_(s, 4), *[round_(x, 5) for x in l], *[round_(x, 5) for x in q]])
    print("BY pile", name, "poured", n, "left", len(R), "top %.3f" % max(q[4] for q in R), round_(time.time() - t0), "s", flush=True); return R
if __name__ == "__main__":
    import bunch; bunch.make(); a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"] if "--" in sys.argv else []; J = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for n, p in PILES.items():
        if (a and not any(x in n for x in a)) or (not a and n in J): continue
        try: J[n] = sim(n, **p)
        except Exception as e: print("BY FAILED", n, repr(e)[:300], flush=True); continue
        json.dump(J, open(OUT, "w"))
    print("BY saved piles", len(J), sum(len(v) for v in J.values()))
