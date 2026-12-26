"""small kit for CREEK's build scripts (inside Blender): meshes from numpy, materials with our own masters, Poly Haven models"""
import bpy, sys, os, math, json, numpy as np
R = "C:/Backyard"
for p in (R + "/unreal/tools", R + "/world", R + "/world/src/CREEK", R + "/world/src/SHOPS"): p in sys.path or sys.path.insert(0, p)
import uemat, plan, bring; from mathutils import Matrix, Vector, Euler
A = "CREEK"; COL = None
def start():
    global COL
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    COL = bpy.data.collections.new(A); bpy.context.scene.collection.children.link(COL); return COL
def obj(name, me, M=None, **props):
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if M is not None: o.matrix_world = M
    for k, v in props.items(): o[k] = v
    return o
def mesh(name, V, F, uv=None, col=None, mats=(), mi=None, nrm=None, smooth=True):
    """V n,3. F m,3 or m,4 or a list of such arrays. uv per vertex n,2 or per corner. col per vertex n,3 (linear). nrm per vertex"""
    me = bpy.data.meshes.new(name); V = np.asarray(V, np.float32); Fs = [np.asarray(f, np.int32) for f in (F if isinstance(F, list) else [F]) if len(f)]; idx = np.concatenate([f.ravel() for f in Fs]); lt = np.concatenate([np.full(len(f), f.shape[1], np.int32) for f in Fs]); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.ravel()); me.loops.add(len(idx)); me.loops.foreach_set("vertex_index", idx); me.polygons.add(len(lt)); me.polygons.foreach_set("loop_start", np.concatenate([[0], np.cumsum(lt)[:-1]]).astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.full(len(lt), smooth)); [me.materials.append(m) for m in mats]
    if mi is not None: me.polygons.foreach_set("material_index", np.asarray(mi, np.int32))
    if uv is not None: uv = np.asarray(uv, np.float32); l = me.uv_layers.new(name="UVMap"); l.uv.foreach_set("vector", (uv[idx] if len(uv) == len(V) else uv).ravel())
    if col is not None: c = np.ones((len(V), 4), np.float32); c[:, :3] = col; a = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT"); a.data.foreach_set("color", c.ravel())
    me.update(calc_edges=True)
    if nrm is not None: me.normals_split_custom_set_from_vertices(np.asarray(nrm, np.float32).tolist())
    me.validate(clean_customdata=False); return me
def own(m, parent, tex=None, num=None, vec=None):
    """tile material m gets a master of ours in Unreal"""
    j = json.loads(m["tile"]); j["parent"] = "/Game/CREEK/" + parent; j.setdefault("tex", {}).update(tex or {}); j.setdefault("num", {}).update(num or {}); j.setdefault("vec", {}).update(vec or {}); m["tile"] = json.dumps(j); return m
def prop(name, id=None, size=2., tint=(1, 1, 1), moss=.5, wet=.42, desat=0., bump=1., rough_mul=1., rough_add=0., files=None, thin=False):
    """tiling texture on our prop master: moss on top, wet at the water line"""
    return own(uemat.tile(name, id, size=size, tint=tint, bump=bump, rough_mul=rough_mul, rough_add=rough_add, metal=0, files=files), "M_CreekPropThin" if thin else "M_CreekProp", num=dict(moss=moss, wet_dark=wet, desat=desat))
def model(key, id, moss=.6, tint=(1, 1, 1), desat=0., name=None, **o):
    """Poly Haven model at real size, origin at the middle of its base, on our prop master -> mesh datablocks"""
    size = o.pop("size", 0); mode = o.pop("mode", "r" if not size else "m"); bring.M[key] = ("ph", id, size, mode, o); ms = bring.get(key)
    for me in ms:
        for m in me.materials:
            if m and m.get("ue") == "tile" and "parent" not in json.loads(m["tile"]): own(m, "M_CreekProp", num=dict(moss=moss, desat=desat, metal=0), vec=dict(tint=[*tint, 1])); m.name = (name or "CREEK_" + key) + m.name[-2:]
    return ms
def T(x, y, z, rz=0., s=1., tilt=(0, 0), order="XYZ"):
    s = s if hasattr(s, "__len__") else (s,) * 3; return Matrix.Translation((float(x), float(y), float(z))) @ Matrix.Rotation(float(rz), 4, "Z") @ Euler((float(tilt[0]), float(tilt[1]), 0)).to_matrix().to_4x4() @ Matrix.Diagonal((*[float(q) for q in s], 1))
def co(me): a = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def tube(P, R_, n=10, cap=True, twist=0.):
    """verts, quads, uv (metres) of a tube along points P with radii R_"""
    P = np.asarray(P, float); m = len(P); R_ = np.broadcast_to(np.asarray(R_, float), (m,)); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True); up = np.array([0, 0, 1.]) if abs(t[0][2]) < .9 else np.array([1., 0, 0]); a = np.cross(up, t[0]); a /= np.linalg.norm(a); V, U = [], []; L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
    for i in range(m):
        a = a - t[i] * (a @ t[i]); a /= np.linalg.norm(a); b = np.cross(t[i], a); w = np.linspace(0, 2 * np.pi, n + 1) + twist * L[i]; V.append(P[i] + R_[i] * (np.cos(w)[:, None] * a + np.sin(w)[:, None] * b)); U.append(np.stack([np.linspace(0, 1, n + 1) * 2 * np.pi * float(R_.mean()), np.full(n + 1, L[i])], 1))
    k = np.arange(m - 1)[:, None] * (n + 1) + np.arange(n)[None]; k = k.ravel(); F = [np.stack([k, k + 1, k + n + 2, k + n + 1], 1)]; V, U = np.concatenate(V), np.concatenate(U)
    if cap:
        for i, fl in ((0, 1), (m - 1, 0)): c = len(V); V = np.vstack([V, P[i]]); U = np.vstack([U, [0, 0]]); r = np.arange(n) + i * (n + 1); f = np.stack([np.full(n, c), r, r + 1], 1); F.append(f[:, ::-1] if fl else f)
    return V, F, U
def join(parts):
    """list of (V, F or [F..], UV) -> one"""
    V, F, U, k = [], [], [], 0
    for v, f, u in parts: V.append(v); U.append(u); F += [np.asarray(q) + k for q in (f if isinstance(f, list) else [f])]; k += len(v)
    q = [f for f in F if f.shape[1] == 4]; t = [f for f in F if f.shape[1] == 3]; return np.concatenate(V), [np.concatenate(l) for l in (q, t) if l], np.concatenate(U)
def box(size, bevel=.006, seed=None, warp=0., cuts=1):
    """bevelled beam or board centred at 0: size (x,y,z), metre uv along the longest side. warp bends it a little"""
    import bmesh; bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); bmesh.ops.scale(bm, vec=size, verts=bm.verts)
    ax = int(np.argmax(size)); es = [e for e in bm.edges if abs((e.verts[0].co - e.verts[1].co)[ax]) > size[ax] * .5]
    if cuts > 1: bmesh.ops.subdivide_edges(bm, edges=es, cuts=cuts - 1)
    if bevel: bmesh.ops.bevel(bm, geom=[e for e in bm.edges if len(e.link_faces) == 2 and e.calc_face_angle(0) > .5], offset=bevel, segments=2, affect="EDGES", profile=.6)
    r = np.random.default_rng(seed or 0); bm.verts.ensure_lookup_table(); V = np.array([v.co[:] for v in bm.verts])
    if warp: q = V[:, ax] / size[ax]; o = [i for i in range(3) if i != ax]; V[:, o[0]] += warp * r.normal() * (q * q * 4 - .33); V[:, o[1]] += warp * r.normal() * (q * q * 4 - .33); V[:, o[1]] += warp * r.normal() * 1.2 * q * V[:, o[0]] / max(size[o[0]], .01)
    fs = {3: [], 4: []}; UV = np.zeros((len(V), 2)); o = [i for i in range(3) if i != ax]; ou = r.uniform(0, 3, 2); tri = []
    bm.verts.index_update(); FF = []; NV, NU = [], []
    for f in bm.faces:
        ix = [v.index for v in f.verts]; n = f.normal; a = int(np.argmax(np.abs(n))); k = len(NV); c = [i for i in range(3) if i not in (a, ax)] or [o[0]]
        for i in ix: NV.append(V[i]); NU.append((V[i][c[0]] + ou[0] + (.31 * a), V[i][ax] + ou[1]) if a != ax else (V[i][o[0]] + ou[0], V[i][o[1]] + ou[1]))
        tri += [(k, k + j, k + j + 1) for j in range(1, len(ix) - 1)]
    bm.free(); return np.array(NV), [np.array(tri)], np.array(NU)
def moved(p, M):
    V, F, U = p; M = np.array(M); return V @ M[:3, :3].T + M[:3, 3], F, U
def slab(name, M, x, z, w, mat, th=.07):
    """hidden thing to walk on, under boards with gaps. x, z = profile along the frame's own x, w = width"""
    x, z = np.asarray(x, float), np.asarray(z, float); n = len(x); V = np.concatenate([np.stack([x, np.full(n, s * w / 2), z - d], 1) for d in (0, th) for s in (-1, 1)]); i = np.arange(n - 1); q = lambda a, b: np.stack([a * n + i, a * n + i + 1, b * n + i + 1, b * n + i], 1); F = np.concatenate([q(0, 1), q(3, 2), q(2, 0), q(1, 3), [[0, n, 3 * n, 2 * n], [n - 1, 3 * n - 1, 4 * n - 1, 2 * n - 1]]]); M = np.array(M); V = V @ M[:3, :3].T + M[:3, 3]
    return obj(name, mesh(name, V, F, uv=V[:, :2], mats=[mat], smooth=False), solo=1, ue_col=1, ue_hidden=1, ue_shadow=0)
