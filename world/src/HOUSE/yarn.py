"""rug yarn, rug fringe and throw fringe (curves in the film) as real mesh. Used by prep.py"""
import bpy, math, numpy as np
col = None
def curves(o):
    c = o.data; n = len(c.curves); k = len(c.points) // n; P = np.empty(len(c.points) * 3, np.float32); c.points.foreach_get("position", P); r = np.empty(len(c.points), np.float32); c.points.foreach_get("radius", r); t = None
    if "tint" in c.attributes: t = np.empty(n * 4, np.float32); c.attributes["tint"].data.foreach_get("color", t); t = t.reshape(n, 4)[:, :3]
    return P.reshape(n, k, 3) + np.array(o.location, np.float32), r.reshape(n, k), t
def vcmat(name, rough):
    """colour straight from the mesh, no bake: the exporter's vertex colour path reads what the shader emits"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); a = t.nodes.new("ShaderNodeAttribute"); a.attribute_name = "yarn"; t.links.new(a.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough; b.inputs["Specular IOR Level"].default_value = .08; m["ue"] = "vc"; return m
def tubes(name, P, R, sides, tint, shade, mat, tip=True, up=0.):
    """P (n,k,3) paths, R (n,k) radii -> open tubes with a closed tip. shade = brightness per ring (k)"""
    n, k = R.shape; T = np.gradient(P, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True) + 1e-9; ref = np.where(np.abs(T[..., 2:3]) > .8, np.array([1., 0, 0]), np.array([0, 0, 1.])); U = np.cross(T, ref); U /= np.linalg.norm(U, axis=2, keepdims=True) + 1e-9; V = np.cross(T, U)
    rot = np.random.default_rng(1).uniform(0, 6.283, n)[:, None]; an = rot + np.arange(sides)[None] * 2 * math.pi / sides; ring = P[:, :, None, :] + R[:, :, None, None] * (np.cos(an)[:, None, :, None] * U[:, :, None, :] + np.sin(an)[:, None, :, None] * V[:, :, None, :]); nr = ring - P[:, :, None, :]; nr /= np.linalg.norm(nr, axis=3, keepdims=True) + 1e-9
    vs = [ring.reshape(n, -1, 3)]; ns = [nr.reshape(n, -1, 3)]; sh = [np.repeat(np.asarray(shade, float), sides)]; m = k * sides
    if tip: vs.append(P[:, -1:] + T[:, -1:] * R[:, -1:, None] * .6); ns.append(T[:, -1:]); sh.append([shade[-1]]); m += 1
    V_ = np.concatenate(vs, 1); N_ = np.concatenate(ns, 1); N0 = N_; sh = np.concatenate(sh); f = []
    for j in range(k - 1):
        for i in range(sides): a, b = j * sides + i, j * sides + (i + 1) % sides; f += [(a, b, b + sides), (a, b + sides, a + sides)]
    if tip: f += [((k - 1) * sides + i, (k - 1) * sides + (i + 1) % sides, k * sides) for i in range(sides)]
    f = np.array(f, np.int32); F = (f[None] + (np.arange(n) * m)[:, None, None]).reshape(-1, 3); a, b, c = V_.reshape(-1, 3)[F[:3000]].transpose(1, 0, 2); 
    if (np.cross(b - a, c - a) * N0.reshape(-1, 3)[F[:3000, 0]]).sum(1).mean() < 0: F = F[:, ::-1]
    if up: N_ = N_ * (1 - up) + np.array([0, 0, up]); N_ = N_ / (np.linalg.norm(N_, axis=2, keepdims=True) + 1e-9)      # normals bent upwards: light goes back and forth between the fibres in the film, a game light only meets their sides and the rug was 6 x too dark in the shade
    me = bpy.data.meshes.new(name); me.vertices.add(n * m); me.vertices.foreach_set("co", V_.astype(np.float32).ravel()); me.loops.add(len(F) * 3); me.loops.foreach_set("vertex_index", F.ravel().astype(np.int32)); me.polygons.add(len(F)); me.polygons.foreach_set("loop_start", np.arange(0, len(F) * 3, 3, dtype=np.int32)); me.update(calc_edges=True)
    me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); C = np.ones((n, m, 4), np.float32); C[..., :3] = np.asarray(tint)[:, None, :] * sh[None, :, None]; me.attributes.new("yarn", "FLOAT_COLOR", "POINT").data.foreach_set("color", C.ravel()); me.normals_split_custom_set_from_vertices(N_.reshape(-1, 3).astype(np.float32)); me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.data.collections["LIVING"].objects.link(o); o["ue_col"] = 0; print("P", name, n, "strands", len(F), "tris", flush=True); return o
def run():
    # rug: 280k tufts, each a three-sided stub. The bottom is hidden between its neighbours
    o = bpy.data.objects["LIVING_rug_pile"]; P, R, t = curves(o); lo, mid, tip = P[:, 0], P[:, 1], P[:, 2]; Q = np.stack([lo * .55 + mid * .45, mid * .35 + tip * .65], 1); rr = np.stack([R[:, 0] * .55 + R[:, 1] * .45, R[:, 1] * .5 + R[:, 2] * .5], 1)
    tubes("LIVING_rug_pile_mesh", Q, rr * 1.08, 3, t, (.67, .93), vcmat("LIVING_rug_wool", .95), up=.47).data.attributes["yarn"]; bpy.data.objects.remove(o)
    g = np.random.default_rng(5); o = bpy.data.objects["LIVING_rug_fringe"]; P, R, _ = curves(o); k = g.random((len(P), 1)); c = np.array([.42, .36, .26]) * (1 - k) + np.array([.58, .52, .40]) * k; tubes("LIVING_rug_fringe_mesh", P, R, 4, c, np.ones(P.shape[1]), vcmat("LIVING_rug_cotton", .95), up=.4); bpy.data.objects.remove(o)
    o = bpy.data.objects["LIVING_throw_fringe"]; P, R, t = curves(o); tubes("LIVING_throw_fringe_mesh", P, R, 4, t, np.ones(P.shape[1]), vcmat("LIVING_throw_wool", .9)); bpy.data.objects.remove(o)
    for o in list(bpy.data.objects):
        if o.name.endswith("_fuzz"): bpy.data.objects.remove(o)          # 0.02 mm fibres, thinner than a pixel at any distance: the sheen in the Unreal material stands in for them
    for n in ("LIVING_rug_base",): bpy.data.objects[n]["ue_col"] = 0      # the floor under it is walked on, so nothing trips
