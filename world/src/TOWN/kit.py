"""TOWN mesh kit. Everything is drawn in a building's own frame: x right, y into the wall, z up, metres. m.T moves what is drawn next.
One M = one Blender mesh with many materials. Colour per vertex goes to the attribute Col, which multiplies the texture (see uemat.py), so few neutral materials serve everything."""
import bpy, sys, os, math, json, numpy as np
RT = r"C:/Backyard"; sys.path[:0] = [RT + "/unreal/tools", RT + "/world", RT + "/world/src/TOWN"]; import uemat, plan, block
AR = "TOWN"; COL = {}; TW = RT + "/assets/town/town_"; C = .07                    # C = height of one brick course
def area(name):
    global AR; AR = name; c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c); COL["c"] = c; return c
# ---------- materials, made when first used
def own(n, size, **k): return lambda nm: uemat.tile(nm, files=dict(base=TW + n + "_base.jpg", orm=TW + n + "_orm.jpg", n=TW + n + "_n.jpg"), size=size, **k)
def ph(id, size, **k): return lambda nm: uemat.tile(nm, id, size=size, **k)
def fl(rough, metal=0., **k): return lambda nm: uemat.flat(nm, (1, 1, 1), rough=rough, metal=metal, var=0., **k)
MD = dict(red=own("brick_red", 2.8, bump=1.2), orange=own("brick_orange", 2.8, bump=1.2), buff=own("brick_buff", 2.8, bump=1.2), brown=own("brick_brown", 2.94), red2=ph("red_bricks_04", 2.8, tint=(1.5, 1.35, 1.3)), buff2=ph("brick_wall_09", 2.03, tint=(1.08, 1.0, .92)), common=ph("brick_wall_006", 3.2, tint=(.82, .80, .78)), pbrick=own("paintbrick", 1.55),
    stone=own("stone", 1.6), concrete=own("concrete", 2.2), wood=own("paintwood", 1.3), metal=own("paintmetal", 1.5), iron=own("ironrust", 2.2), galv=own("galv", 1.4), brass=own("brass", .9), plaster=own("plaster", 2.2), stucco=own("stucco", 2.), gtile=own("tileglaze", 1.0), cloth=own("cloth", .5), linen=own("linen", .6),
    peel=ph("wood_peeling_paint_weathered", 1.6), rust=ph("rusty_metal_04", 1.8), tar=ph("bitumen", 3.), gravel=ph("tarred_gravel", 2.5), slate=ph("roof_slates_03", 2.4), marble=ph("marble_01", 1.6), mahog=ph("dark_wood", 1.2), oak=ph("oak_veneer_01", 1.2), floor=ph("wood_floor_worn", 2.2), planks=ph("brown_planks_03", 2.), wtile=ph("long_white_tiles", 1.1), checker=ph("floor_tiles_06", 1.8), terrazzo=ph("terrazzo_tiles", 2.), corr=ph("worn_corrugated_iron", 1.8), granite=ph("granite_tile", 2.4), blocks=ph("stone_block_wall", 2.4, tint=(3.2, 3.1, 2.9)), ply=ph("plywood", 1.5),
    matte=fl(.88), satin=fl(.5), gloss=fl(.16), chrome=fl(.12, 1.), rubber=fl(.75))
MS = {}
def mat(k):
    if k in MS: return MS[k]
    if k == "glass": m = uemat.glass("TOWN_window", rough=.02)
    elif k.startswith("emit"): m = emit(k)
    elif k in MD: m = MD[k]("TOWN_" + k); uemat.use_col(m)
    else: raise KeyError(k)
    MS[k] = m; return m
EM = dict(emitwarm=((1., .72, .42), 7.), emitcool=((.86, .95, 1.), 9.), emitred=((1., .10, .05), 12.), emitblue=((.12, .35, 1.), 12.), emitgreen=((.1, 1., .35), 9.), emitamber=((1., .45, .08), 10.))
def emit(k): return uemat.glow("TOWN_tv", (1, 1, 1), 5., tex=TW + "printB_base.jpg", size=1.) if k == "emittv" else uemat.glow("TOWN_" + k, *EM[k])
LAMPS = []
def lamp(m, x, y, z, lumens=700, kelvin=3000, reach=5., mw=None, **k):
    """a real light, written to world/lights/TOWN.json. position in the frame of m (plus mw)"""
    T = (np.eye(4) if mw is None else mw) @ m.T; p = T[:3, :3] @ np.array([x, y, z]) + T[:3, 3]; LAMPS.append(dict(dict(type="point", pos=[round(float(q), 3) for q in p], dir=[0, 0, -1], lumens=lumens, kelvin=kelvin, reach=reach, radius=.05, shadow=False), **k))
# ---------- noise on vertices
def _h(i, j, k, s): n = (i * 374761393 + j * 668265263 + k * 2147483647 + s * 1274126177) & 0xffffffff; n = ((n ^ (n >> 13)) * 1274126177) & 0xffffffff; return ((n ^ (n >> 16)) & 0xffff) / 65535.
def vn(P, f=1., s=0):
    """smooth value noise 0..1 at points (n,3)"""
    P = np.asarray(P, float) * f + 1000.; I = np.floor(P).astype(np.int64); t = P - I; t = t * t * (3 - 2 * t); r = 0.
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + _h(I[:, 0] + a, I[:, 1] + b, I[:, 2] + c, s) * np.where(a, t[:, 0], 1 - t[:, 0]) * np.where(b, t[:, 1], 1 - t[:, 1]) * np.where(c, t[:, 2], 1 - t[:, 2])
    return r
def fb(P, f=1., s=0, o=3): return sum(vn(P, f * 2.1 ** i, s + i) * .5 ** i for i in range(o)) / sum(.5 ** i for i in range(o))
def Tm(x=0, y=0, z=0, rz=0, rx=0, ry=0, s=1.):
    a, b, c = (math.radians(q) for q in (rx, ry, rz)); X = np.array([[1, 0, 0], [0, math.cos(a), -math.sin(a)], [0, math.sin(a), math.cos(a)]]); Y = np.array([[math.cos(b), 0, math.sin(b)], [0, 1, 0], [-math.sin(b), 0, math.cos(b)]]); Z = np.array([[math.cos(c), -math.sin(c), 0], [math.sin(c), math.cos(c), 0], [0, 0, 1]]); m = np.eye(4); m[:3, :3] = Z @ Y @ X * (np.array(s) if hasattr(s, "__len__") else s); m[:3, 3] = x, y, z; return m
def seg(a, b, z=0.):
    """frame whose x runs from plan point a to b, y to its left (into the building when walking left to right)"""
    d = np.subtract(b, a); l = float(np.hypot(*d)); e = d / l; m = np.eye(4); m[:2, 0] = e; m[:2, 1] = -e[1], e[0]; m[:3, 3] = a[0], a[1], z; return m, l
BOX = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]])      # bottom top front right back left
def _cb():      # chamfered box: 24 vertices, one per (corner, axis)
    cs = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]); id = lambda c, a: c * 3 + a; F, T = [], []; idx = {tuple(c): i for i, c in enumerate(cs)}
    for a in range(3):
        b, c = (a + 1) % 3, (a + 2) % 3
        for s in (-1, 1):
            q = []
            for sb, sc in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k = [0, 0, 0]; k[a], k[b], k[c] = s, sb, sc; q.append(id(idx[tuple(k)], a))
            F.append(q if s > 0 else q[::-1])
    for a in range(3):                                                             # edges along axis a
        b, c = (a + 1) % 3, (a + 2) % 3
        for sb in (-1, 1):
            for sc in (-1, 1):
                k0, k1 = [0, 0, 0], [0, 0, 0]; k0[a], k1[a] = -1, 1; k0[b] = k1[b] = sb; k0[c] = k1[c] = sc; i0, i1 = idx[tuple(k0)], idx[tuple(k1)]; q = [id(i0, b), id(i1, b), id(i1, c), id(i0, c)]; F.append(q if sb * sc < 0 else q[::-1])
    for i, c in enumerate(cs): q = [id(i, 0), id(i, 1), id(i, 2)]; T.append(q if np.prod(c) > 0 else q[::-1])
    return cs, np.array(F), np.array(T)
CS, CF, CT = _cb()
class M:
    def __init__(s): s.V, s.C, s.F, s.n, s.T, s.st = [], [], [], 0, np.eye(4), []
    def push(s, T): s.st.append(s.T); s.T = s.T @ T          # returns None, so `push(..) or (.., pop())` works in one line
    def pop(s): s.T = s.st.pop()
    def add(s, V, F, mt, uv=None, col=(1, 1, 1), sm=False, grain=-1, uo=(0, 0)):
        """V n x 3, F faces x 3 or 4. uv per vertex, or None = metre box mapping. grain = axis (0 1 2) the wood grain follows"""
        V = np.asarray(V, float).reshape(-1, 3); F = np.asarray(F, np.int64)
        if not len(F): return
        k = F.shape[1]; P = V[F]
        if uv is None:
            no = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]) if k == 3 else np.cross(P[:, 2] - P[:, 0], P[:, 3] - P[:, 1]); ax = np.abs(no).argmax(1)
            if grain < 0: a, b = np.array([1, 0, 0])[ax], np.array([2, 2, 1])[ax]
            else: b = np.where(ax == grain, (grain + 1) % 3, grain); a = 3 - ax - b
            q = np.arange(len(F))[:, None]; e = np.arange(k)[None]; U = np.stack([P[q, e, a[:, None]], P[q, e, b[:, None]]], 2) + np.array(uo)
        else: U = np.asarray(uv, float); U = U[F] if U.ndim == 2 else U
        W = V @ s.T[:3, :3].T + s.T[:3, 3]
        if np.linalg.det(s.T[:3, :3]) < 0: F, U = F[:, ::-1], U[:, ::-1]
        c = np.broadcast_to(np.asarray(col, float), (len(V), 3)); s.V.append(W); s.C.append(c); s.F.append((F + s.n, U, mt, sm)); s.n += len(V)
    # --- solids
    def box(s, x0, x1, y0, y1, z0, z1, mt, col=(1, 1, 1), b=.004, grain=None, uo=(0, 0)):
        d = (abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)); g = int(np.argmax(d)) if grain is None else grain; g = g if mt in GRAIN else -1; c = np.array([(x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2]); h = np.array(d) / 2; b = min(b, min(h) * .6)
        if b <= 0: V = c + np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]]) * h; s.add(V, BOX, mt, col=col, grain=g, uo=uo); return
        V = np.repeat(CS, 3, 0) * (h - b) + (np.repeat(CS, 3, 0) * np.tile(np.eye(3), (8, 1))) * b + c; s.add(V, CF, mt, col=col, grain=g, uo=uo); s.add(V, CT, mt, col=col, uo=uo)
    def quad(s, a, b, c, d, mt, col=(1, 1, 1), uv=None, n=(1, 1), sm=False):
        """bilinear patch a b c d (counter clockwise from the visible side), cut n[0] x n[1]"""
        a, b, c, d = (np.asarray(q, float) for q in (a, b, c, d)); u, v = np.meshgrid(np.linspace(0, 1, n[0] + 1), np.linspace(0, 1, n[1] + 1)); u, v = u.ravel()[:, None], v.ravel()[:, None]; V = a * (1 - u) * (1 - v) + b * u * (1 - v) + c * u * v + d * (1 - u) * v
        if uv is not None: x0, y0, x1, y1 = uv; uv = np.c_[x0 + (x1 - x0) * u, y0 + (y1 - y0) * v]
        s.add(V, gridf(n[0] + 1, n[1] + 1), mt, uv=uv, col=col(V) if callable(col) else col, sm=sm)
    def tube(s, P, r, mt, col=(1, 1, 1), n=8, cap=True, closed=False):
        P = np.asarray(P, float); L = len(P); r = np.broadcast_to(np.asarray(r, float), (L,)); D = np.gradient(P, axis=0) if not closed else np.roll(P, -1, 0) - np.roll(P, 1, 0); D /= np.linalg.norm(D, axis=1, keepdims=True) + 1e-12; a = np.array([0, 0, 1.]) if abs(D[0][2]) < .9 else np.array([1., 0, 0]); u = np.cross(D[0], a); u /= np.linalg.norm(u); t = np.arange(n) / n * 2 * np.pi; V = []
        for i in range(L): u = u - D[i] * (u @ D[i]); u /= np.linalg.norm(u) + 1e-12; w = np.cross(D[i], u); V.append(P[i] + r[i] * (np.cos(t)[:, None] * u + np.sin(t)[:, None] * w))
        al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V = np.concatenate(V); uv = np.c_[np.tile(t / 6.2832 * 6.2832 * r.mean(), L), np.repeat(al, n)]; F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % L) * n + (j + 1) % n, ((i + 1) % L) * n + j) for i in range(L if closed else L - 1) for j in range(n)]; U = uv[np.array(F)]; q = np.arange(len(F)) % n == n - 1; U[q, 1:3, 0] = 6.2832 * r.mean()           # the last strip ends where the first begins: no picture squeezed backwards into it
        if closed: U[-n:, 2:4, 1] = al[-1] + np.linalg.norm(P[0] - P[-1])
        s.add(V, F, mt, uv=U, col=col, sm=True)
        if cap and not closed: s.fan(V[:n][::-1], mt, col); s.fan(V[-n:], mt, col)
    def fan(s, R, mt, col=(1, 1, 1), uv=None): R = np.asarray(R, float); n = len(R); V = np.r_[R, R.mean(0, keepdims=True)]; s.add(V, [(i, (i + 1) % n, n) for i in range(n)], mt, col=col, uv=uv)
    def lathe(s, prof, mt, col=(1, 1, 1), n=16, at=(0, 0, 0), sm=True, a0=0., cap=True, flute=0):
        """prof = [(r, z)] from bottom to top"""
        p = np.asarray(prof, float); L = len(p); n = n if not flute else flute * 6; t = np.arange(n) / n * 2 * np.pi + a0; k = np.ones(n) if not flute else 1 - .055 * np.clip(np.sin(t * flute) * 1.3, 0, 1); V = np.concatenate([np.c_[r * k * np.cos(t), r * k * np.sin(t), np.full(n, z)] for r, z in p]) + np.array(at); F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(L - 1) for j in range(n)]
        al = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; uv = np.c_[np.tile(t * p[:, 0].max(), L), np.repeat(al, n)]; U = uv[np.array(F)]; U[np.arange(len(F)) % n == n - 1, 1:3, 0] = (a0 + 2 * np.pi) * p[:, 0].max(); c = np.asarray(col, float); c = np.repeat(c, n, 0) if c.ndim == 2 else c; s.add(V, F, mt, uv=U, col=c, sm=sm)
        if cap:
            if p[0, 0] > 1e-3: s.fan(V[:n][::-1], mt, c if c.ndim == 1 else c[0])
            if p[-1, 0] > 1e-3: s.fan(V[-n:], mt, c if c.ndim == 1 else c[-1])
    def sweep(s, prof, path, mt, col=(1, 1, 1), closed=False, up=(0, 0, 1), cap=True, sm=False, step=0.):
        """profile [(out, up)] swept along a path with mitred corners. `out` points to the right of the walking direction (outside when walking left to right along a front, seen from the street)"""
        P = np.asarray(path, float); up = np.asarray(up, float)
        if step: Q = [P[0]]; [Q.extend(P[i] + (P[i + 1] - P[i]) * t for t in np.linspace(0, 1, max(1, int(np.linalg.norm(P[i + 1] - P[i]) / step)) + 1)[1:]) for i in range(len(P) - 1)]; P = np.array(Q)
        p = np.asarray(prof, float); L, K = len(P), len(p); d = np.diff(P, axis=0, append=P[:1]); d = d / (np.linalg.norm(d, axis=1, keepdims=True) + 1e-12); V = []
        for i in range(L):
            a = d[i - 1] if (i or closed) else d[0]; b = d[i] if (i < L - 1 or closed) else d[i - 1]; na, nb = np.cross(a, up), np.cross(b, up); na /= np.linalg.norm(na); nb /= np.linalg.norm(nb); m = na + nb; m = m / (np.linalg.norm(m) + 1e-9); m = m / max(m @ na, .25); V.append(P[i] + p[:, :1] * m + p[:, 1:] * up)
        V = np.concatenate(V); al = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pl = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; uv = np.c_[np.tile(pl, L), np.repeat(al, K)]; F = [(i * K + j, ((i + 1) % L) * K + j, ((i + 1) % L) * K + j + 1, i * K + j + 1) for i in range(L if closed else L - 1) for j in range(K - 1)]; U = uv[np.array(F)]
        if closed: U[-(K - 1):, 1:3, 1] = al[-1] + np.linalg.norm(P[0] - P[-1])
        s.add(V, F, mt, uv=U, col=col(V) if callable(col) else col, sm=sm)
        if cap and not closed and K > 2: s.poly(V[:K], mt, col if not callable(col) else (1, 1, 1)); s.poly(V[-K:][::-1], mt, col if not callable(col) else (1, 1, 1))
    def poly(s, R, mt, col=(1, 1, 1), uv=None):
        """flat polygon of any shape"""
        from mathutils.geometry import tessellate_polygon; from mathutils import Vector
        R = np.asarray(R, float); F = tessellate_polygon([[Vector(q) for q in R]])
        if not len(F): return
        F = np.array(F); n = np.zeros(3)
        for i in range(len(R)): n += np.cross(R[i] - R[0], R[(i + 1) % len(R)] - R[0])
        t = np.cross(R[F[0][1]] - R[F[0][0]], R[F[0][2]] - R[F[0][0]]); F = F if t @ n > 0 else F[:, ::-1]; s.add(R, F, mt, col=col, uv=uv)
    def prism(s, pts, y0, y1, mt, col=(1, 1, 1), back=False):
        """polygon in x z (counter clockwise seen from the front), front face at y0, thickness to y1"""
        p = np.asarray(pts, float); n = len(p); f = np.c_[p[:, 0], np.full(n, y0), p[:, 1]]; b = np.c_[p[:, 0], np.full(n, y1), p[:, 1]]; s.poly(f, mt, col); s.add(np.r_[f, b], [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], mt, col=col)
        if back: s.poly(b[::-1], mt, col)
    def merge(s, o, T=None, tint=None):
        """draws another M into this one"""
        X = s.T if T is None else s.T @ T; fl = np.linalg.det(X[:3, :3]) < 0; V = np.concatenate(o.V) @ X[:3, :3].T + X[:3, 3]; c = np.concatenate(o.C); s.V.append(V); s.C.append(c if tint is None else c * np.array(tint))
        for F, U, mt, sm in o.F: s.F.append((F[:, ::-1] + s.n if fl else F + s.n, U[:, ::-1] if fl else U, mt, sm))
        s.n += len(V)
    def tris(s): return sum(len(f[0]) * (f[0].shape[1] - 2) for f in s.F)
    def data(s, name, only=None):
        """Blender mesh out of the parts whose material passes `only`"""
        fs = [f for f in s.F if only is None or only(f[2])]
        if not fs: return None
        V, Cc = np.concatenate(s.V), np.clip(np.concatenate(s.C), 0, 1); ms = list(dict.fromkeys(f[2] for f in fs)); used = np.zeros(len(V), bool)
        for f in fs: used[f[0].ravel()] = True
        mp = np.cumsum(used) - 1; V, Cc = V[used], Cc[used]; vi = mp[np.concatenate([f[0].ravel() for f in fs])]; lt = np.concatenate([np.full(len(f[0]), f[0].shape[1]) for f in fs]); mi = np.concatenate([np.full(len(f[0]), ms.index(f[2])) for f in fs]); sm = np.concatenate([np.full(len(f[0]), bool(f[3])) for f in fs]); U = np.concatenate([f[1].reshape(-1, 2) for f in fs])
        me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set("co", V.astype(np.float32).ravel()); me.loops.add(len(vi)); me.loops.foreach_set("vertex_index", vi.astype(np.int32)); me.polygons.add(len(lt)); me.polygons.foreach_set("loop_start", (np.cumsum(lt) - lt).astype(np.int32)); me.polygons.foreach_set("material_index", mi.astype(np.int32)); me.update(calc_edges=True); me.polygons.foreach_set("use_smooth", sm)
        for k in ms: me.materials.append(mat(k))
        me.uv_layers.new(name="UVMap", do_init=False).uv.foreach_set("vector", U.astype(np.float32).ravel()); me.color_attributes.new("Col", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.c_[Cc, np.ones(len(Cc))].astype(np.float32).ravel())
        if sm.any(): me.set_sharp_from_angle(angle=math.radians(38))
        so = np.concatenate([np.full(len(f[0]) * f[0].shape[1], f[3] == 2 and f[3] is not True) for f in fs])          # sm = 2: round everywhere, also when the faces are few (small balls)
        if so.any() and "sharp_edge" in me.attributes: e = np.empty(len(vi), np.int32); me.loops.foreach_get("edge_index", e); q = np.empty(len(me.edges), bool); me.attributes["sharp_edge"].data.foreach_get("value", q); q[e[so]] = False; me.attributes["sharp_edge"].data.foreach_set("value", q)
        return me
GRAIN = {"wood", "mahog", "oak", "floor", "planks", "peel", "ply"}
def gridf(nx, ny): i = (np.arange(nx - 1)[None] + np.arange(ny - 1)[:, None] * nx).ravel(); return np.stack([i, i + 1, i + 1 + nx, i + nx], 1)
isg = lambda k: k == "glass"
def obj(name, me, mw=None, solo=False, **k):
    if me is None: return None
    o = bpy.data.objects.new(f"{AR}_{name}", me); COL["c"].objects.link(o)
    if mw is not None: from mathutils import Matrix; o.matrix_world = Matrix(np.asarray(mw).tolist())
    if solo: o["solo"] = 1
    for a, v in k.items(): o[a] = v
    return o
def finish(m, name, mw=None, solo=False, **k):
    """solid part and glass part become two objects, because glass cannot be Nanite"""
    a = obj(name, m.data(f"{AR}_{name}", lambda q: not isg(q)), mw, solo, **k); g = obj(name + "_glass", m.data(f"{AR}_{name}_glass", isg), mw, solo, **k); return a, g
class Proto:
    """a thing placed many times. put() makes objects that share the mesh = instances in Unreal"""
    def __init__(s, m, name): s.a, s.g, s.name, s.n = m.data(f"{AR}_{name}", lambda q: not isg(q)), m.data(f"{AR}_{name}_glass", isg), name, 0; s.tris = m.tris()
    def put(s, mw, **k):
        for me, x in ((s.a, ""), (s.g, "g")):
            if me: obj(f"{s.name}{x}_{s.n}", me, mw, **k)
        s.n += 1
def bmat(b):      # building frame -> film
    m = np.eye(4); m[:2, 0] = b.eu; m[:2, 1] = b.ev; m[:3, 3] = b.world(0, 0, 0); return m
# ---------- walls with holes
def arch(x0, x1, zs, rise, x):
    """height of an arch springing at zs over x0..x1"""
    if rise <= 0: return np.full_like(np.asarray(x, float), zs)
    c = (x0 + x1) / 2; a = (x1 - x0) / 2; R = (a * a + rise * rise) / (2 * rise); return zs + rise - R + np.sqrt(np.maximum(R * R - (np.asarray(x, float) - c) ** 2, 0))
def cuts(a, b, must, g):
    s = sorted({round(a, 4), round(b, 4), *[round(q, 4) for q in must if a - 1e-6 < q < b + 1e-6]}); o = [s[0]]
    for p, q in zip(s, s[1:]):
        if q - p < 1e-3: continue
        n = max(1, int(math.ceil((q - p) / g))); o += [p + (q - p) * i / n for i in range(1, n + 1)]
    return np.array(o)
def wall(m, x0, x1, z0, z1, mt, ops=(), y=0., g=.3, col=None, rev=.12, rmt=None, rcol=None, top=None):
    """sheet of wall in x z at depth y with openings ops = [dict(x0, x1, z0, z1, rise)] (z1 = springing height, the arch rises above it) and their reveals. col(P)->n x 3. top(x) lowers the upper edge (gables)"""
    mx, mz = [], []
    for o in ops:
        r = o.get("rise", 0); mx += [o["x0"], o["x1"]] + (list(np.linspace(o["x0"], o["x1"], 11)) if r else []); mz += [o["z0"], o["z1"]] + ([o["z1"] + r] if r else [])
    X, Z = cuts(x0, x1, mx, g), cuts(z0, z1, mz, g); xx, zz = np.meshgrid(X, Z); V = np.c_[xx.ravel(), np.full(xx.size, y), zz.ravel()]; cx, cz = (X[1:] + X[:-1]) / 2, (Z[1:] + Z[:-1]) / 2; ok = np.ones((len(cz), len(cx)), bool)
    for o in ops: ok &= ~((cx[None] > o["x0"]) & (cx[None] < o["x1"]) & (cz[:, None] > o["z0"]) & (cz[:, None] < o["z1"] + o.get("rise", 0)))
    if top is not None: V[:, 2] = np.minimum(V[:, 2], top(V[:, 0]))
    cf = (lambda P: np.ones((len(P), 3))) if col is None else col; m.add(V, gridf(len(X), len(Z))[ok.ravel()], mt, col=cf(V))
    for o in ops:
        r, d = o.get("rise", 0), o.get("rev", rev); q = np.array([t for t in X if o["x0"] - 1e-6 <= t <= o["x1"] + 1e-6]); h = arch(o["x0"], o["x1"], o["z1"], r, q)
        if r: n = len(q); W = np.r_[np.c_[q, np.full(n, y), h], np.c_[q, np.full(n, y), np.full(n, o["z1"] + r)]]; m.add(W, gridf(n, 2), mt, col=cf(W))
        n = len(q); R = np.r_[np.c_[q, np.full(n, y), h], np.c_[q, np.full(n, y + d), h]]; rm = o.get("rmt") or rmt or mt; rc_ = o.get("rcol", rcol); f2 = (lambda P: cf(P) * .8) if rc_ is None else (lambda P, rc_=rc_: np.tile(rc_, (len(P), 1))); m.add(R, gridf(n, 2)[:, ::-1], rm, col=f2(R))
        zc = cuts(o["z0"], o["z1"], [], g); n = len(zc)
        for xx_, fl in ((o["x0"], 0), (o["x1"], 1)): R = np.r_[np.c_[np.full(n, xx_), np.full(n, y), zc], np.c_[np.full(n, xx_), np.full(n, y + d), zc]]; F = gridf(n, 2); m.add(R, F if not fl else F[:, ::-1], rm, col=f2(R))
        if o["z0"] > z0 + .01: m.quad((o["x0"], y, o["z0"]), (o["x1"], y, o["z0"]), (o["x1"], y + d, o["z0"]), (o["x0"], y + d, o["z0"]), rm, col=f2)
def bricks_arch(m, o, mt, rows=2, y=0., proud=.012, col=None, seed=0, key=None):
    """rowlock arch over an opening, real bricks. key = (material, colour) for a keystone"""
    rg = np.random.default_rng(seed); r = o.get("rise", 0); a = (o["x1"] - o["x0"]) / 2; c = (o["x0"] + o["x1"]) / 2; bh = .100
    if r <= 0: return
    R = (a * a + r * r) / (2 * r); zc = o["z1"] + r - R; ph = math.asin(min(1, a / R)) if r <= a else math.pi - math.asin(a / R)
    for k in range(rows):
        r0 = R + k * bh; n = max(5, int(round(2 * ph * r0 / .070))); n += 1 - n % 2; w = 2 * ph / n
        for i in range(n):
            t = -ph + w * (i + .5); j = .0045 / r0; q = [(r0 + (.002 if k else 0), t - w / 2 + j), (r0 + (.002 if k else 0), t + w / 2 - j), (r0 + bh - .008, t + w / 2 - j), (r0 + bh - .008, t - w / 2 + j)]; p = [(c + rr * math.sin(tt), zc + rr * math.cos(tt)) for rr, tt in q][::-1]; b = rg.normal(1, .10); tc = np.clip(np.array(col if col is not None else (1, 1, 1)) * b, 0, 1); pr = proud + rg.random() * .004
            if key and i == n // 2 and k == rows - 1: continue
            wedge(m, p, y - pr, y + .02, mt, tc, .0035)
    if key: rr0, rr1 = R - .02, R + rows * bh + .06; p = [(c + rr * math.sin(tt), zc + rr * math.cos(tt)) for rr, tt in ((rr0, -.075 / R * 1.), (rr1, -.11 / R), (rr1, .11 / R), (rr0, .075 / R))][::-1]; wedge(m, p, y - .05, y + .02, key[0], key[1], .006)
def wedge(m, p, y0, y1, mt, col, b):
    """four cornered block with a chamfered front edge. p counter clockwise in x z"""
    p = np.asarray(p, float); c = p.mean(0); q = p + (c - p) / np.linalg.norm(c - p, axis=1, keepdims=True) * b * 1.4; V = np.r_[np.c_[q[:, 0], [y0] * 4, q[:, 1]], np.c_[p[:, 0], [y0 + b] * 4, p[:, 1]], np.c_[p[:, 0], [y1] * 4, p[:, 1]]]
    s = 1 if np.cross(p[1] - p[0], p[2] - p[0]) > 0 else -1; F = np.array([(0, 1, 2, 3)] + [(4 + i, 4 + (i + 1) % 4, (i + 1) % 4, i) for i in range(4)] + [(8 + i, 8 + (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)]); m.add(V, F if s > 0 else F[:, ::-1], mt, col=col)
def course(m, x0, x1, z, mt, y=0., out=.03, h=C, l=.21, dep=.10, col=(1, 1, 1), seed=0, gap=0., skip=0):
    """a row of real bricks standing proud of the wall: stretchers l long, or dentils when skip=1 (every other one missing)"""
    rg = np.random.default_rng(seed + int(z * 1000)); n = max(1, int(round((x1 - x0) / l))); w = (x1 - x0) / n
    for i in range(n):
        if skip and i % 2: continue
        t = np.clip(np.array(col) * rg.normal(1, .09), 0, 1); m.box(x0 + i * w + .004, x0 + (i + 1) * w - .004, y - out - rg.random() * .003, y + dep, z + .004, z + h - .004, mt, t, b=.003, uo=(rg.random() * 3, 0))
