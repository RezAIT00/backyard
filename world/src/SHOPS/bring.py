"""Loads downloaded models (Objaverse glb, Poly Haven blend) at real size, with 'tile' materials that need no baking and work as instances.
In a build script:   sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import bring
    meshes = bring.get("croissant_a")                       a key of models.py (add yours to your own dict: bring.M.update(...))
    meshes = bring.get("ov:UID", size=.15)  or  bring.get("ph:wooden_ladder")       no list needed. size = longest side in metres, mode="h" = height
    -> list of 1-3 mesh datablocks (solid part, leaves, glass). Origin = middle of the base, z up. Make objects from them: same mesh = instances
Converted models are kept in assets/conv/KEY.blend, so the second time takes milliseconds.
Options: rot=(x,y,z) degrees, tex=1024 (largest texture side), tris=20000 (thins out scans), only= / drop= part of an object name
Test sheet:  ./bl.sh - ../../world/src/SHOPS/bring.py sheet OUT.jpg key key ...      only convert:  ... conv key key ..."""
import bpy, os, sys, math, json, numpy as np, subprocess
from mathutils import Matrix, Euler, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); CONV = ROOT + "/assets/conv"
for p in (HERE, ROOT + "/unreal/tools"): p in sys.path or sys.path.insert(0, p)
import uemat
try: from models import M
except Exception as e: M = {}; print("no models list", e)
def _pow2(n, cap): return min(cap, 2 ** int(math.log2(max(n, 1)) + .3))
def _read(im, cap):
    """picture as float array, at most cap wide, sides a power of two"""
    if im.size[0] == 0: return None
    w, h = im.size; W, H = max(4, _pow2(w, cap)), max(4, _pow2(h, cap)); k = 1
    while W * k * 2 <= w * 1.01: k *= 2
    kh = 1
    while H * kh * 2 <= h * 1.01: kh *= 2
    if (w, h) != (W * k, H * kh): im = im.copy(); im.scale(W * k, H * kh)
    a = np.empty(W * k * H * kh * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, kh, W, k, 4).mean((1, 3)); return a
def _fit(a, W, H):
    if a.shape[1] == W and a.shape[0] == H: return a
    y = (np.arange(H) * a.shape[0] // H); x = (np.arange(W) * a.shape[1] // W); return a[y][:, x]
def _save(a, path, srgb):
    h, w = a.shape[:2]; im = bpy.data.images.new("tmp", w, h, alpha=False); im.colorspace_settings.name = "sRGB" if srgb else "Non-Color"; b = np.ones((h, w, 4), np.float32); b[..., :a.shape[2] if a.ndim == 3 else 1] = np.clip(a, 0, 1) if a.ndim == 3 else np.clip(a, 0, 1)[..., None]; b[..., 3] = 1
    im.pixels.foreach_set(b.ravel()); im.filepath_raw = path; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)
def _up(sock, want=("TEX_IMAGE", "VERTEX_COLOR", "ATTRIBUTE")):
    """first picture or vertex colour that feeds a socket -> (node, channel or None, colour factor)"""
    fac = np.ones(3); ch = None; seen = 0
    while sock.is_linked and seen < 40:
        seen += 1; l = sock.links[0]; n = l.from_node
        if n.type in want: return n, (3 if l.from_socket.name == "Alpha" else ch), fac
        if n.type == "SEPARATE_COLOR": ch = list(n.outputs).index(l.from_socket); sock = n.inputs[0]; continue
        if n.type == "GROUP": return None, None, fac
        ins = [i for i in n.inputs if i.is_linked]
        if n.type in ("MIX", "MIX_RGB", "MATH", "HUE_SAT", "BRIGHTCONTRAST", "GAMMA", "CURVE_RGB", "INVERT", "NORMAL_MAP", "VALTORGB", "REROUTE", "CLAMP", "MAP_RANGE", "BUMP"):
            if n.type in ("MIX", "MIX_RGB") and (n.blend_type == "MULTIPLY"):
                for i in n.inputs:
                    if not i.is_linked and i.type == "RGBA" and i.enabled: fac = fac * np.array(i.default_value[:3])
            if n.type == "MATH" and n.operation == "MULTIPLY":
                for i in n.inputs[:2]:
                    if not i.is_linked: fac = fac * i.default_value
            pics = [i for i in ins if _up(i, want)[0] is not None]
            if not pics: return None, None, fac
            pics.sort(key=lambda i: 0 if i.type == "RGBA" or n.type != "MIX" else 1); sock = pics[0]; continue
        return None, None, fac
    return None, None, fac
def _conv(m, key, i, cap):
    """any glTF or Poly Haven material -> uemat tile, leaf or glass material"""
    nm = f"BR_{key}_{i}"; d = f"{CONV}/tex"; os.makedirs(d, exist_ok=True); f = f"{d}/{key}_{i}"
    if m is None or not m.node_tree: return uemat.flat(nm, (.5, .5, .5), rough=.7), "tile", False
    ps = [n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"]; p = ps[0] if ps else None
    if p is None:
        t = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE" and n.image), None)
        if t is None: return uemat.flat(nm, (.5, .5, .5), rough=.7), "tile", False
        _save(_read(t.image, cap)[..., :3], f + "_base.png", True); return uemat.tile(nm, files=dict(base=f + "_base.png"), size=1, var=.03), "tile", False
    S = p.inputs; al = S["Alpha"]; tr = S["Transmission Weight"]; bn, _, bf = _up(S["Base Color"]); vcol = bn is not None and bn.type != "TEX_IMAGE"; base = None
    if bn is not None and bn.type == "TEX_IMAGE" and bn.image: base = _read(bn.image, cap)
    solid = np.array(S["Base Color"].default_value[:3]) if not S["Base Color"].is_linked else bf
    if (not tr.is_linked and tr.default_value > .4) or (not al.is_linked and al.default_value < .75): return uemat.glass(nm, rough=min(.4, S["Roughness"].default_value if not S["Roughness"].is_linked else .05), col=tuple(np.clip(solid, .05, 1))), "glass", False
    kind = "tile"; alpha = None
    if al.is_linked:
        an, ac, _ = _up(al)
        if an is not None and an.type == "TEX_IMAGE" and an.image:
            a = _read(an.image, cap); a = a[..., 3 if ac == 3 else (ac or 0)]
            if (a < .5).mean() > .02 and m.get("ue") != "tile": kind = "leaf"; alpha = a
    rn, rc, rf = _up(S["Roughness"]); mn, mc, mf = _up(S["Metallic"]); nn, _, _ = _up(S["Normal"]); ns = 1.0
    nm_node = next((n for n in m.node_tree.nodes if n.type == "NORMAL_MAP"), None)
    R = _read(rn.image, cap) if rn is not None and rn.type == "TEX_IMAGE" and rn.image else None; Me = _read(mn.image, cap) if mn is not None and mn.type == "TEX_IMAGE" and mn.image else None
    N = _read(nn.image, cap) if nn is not None and nn.type == "TEX_IMAGE" and nn.image else None
    files = {}; tint = (1, 1, 1)
    if base is not None:
        _save(base[..., :3], f + "_base.png", True); files["base"] = f + "_base.png"; tint = tuple(float(x) for x in np.clip(bf, 0, 4))
    else: tint = tuple(float(x) for x in np.clip(solid if not vcol else (1, 1, 1), 0, 1))
    W = max([a.shape[1] for a in (R, Me) if a is not None] or [8]); H = max([a.shape[0] for a in (R, Me) if a is not None] or [8]); o = np.ones((H, W, 3), np.float32)
    rv = S["Roughness"].default_value if not S["Roughness"].is_linked else .6; mv = S["Metallic"].default_value if not S["Metallic"].is_linked else 0.
    o[..., 1] = np.maximum(_fit(R, W, H)[..., rc or 0] * float(np.clip(rf[0], 0, 1)), .06) if R is not None else max(rv, .06); o[..., 2] = _fit(Me, W, H)[..., mc or 0] * float(np.clip(mf[0], 0, 1)) if Me is not None else mv
    _save(o, f + "_orm.png", False); files["orm"] = f + "_orm.png"
    if N is not None: N = N[..., :3].copy(); N[..., 1] = 1 - N[..., 1]; _save(N, f + "_n.png", False); files["n"] = f + "_n.png"
    if kind == "leaf":
        _save(alpha, f + "_alpha.png", False); q = uemat._new(nm); t = q.node_tree; nd, L = t.nodes, t.links; out = nd.new("ShaderNodeOutputMaterial"); b = nd.new("ShaderNodeBsdfPrincipled"); ic = nd.new("ShaderNodeTexImage"); ic.image = bpy.data.images.load(files["base"]) if "base" in files else None; ia = nd.new("ShaderNodeTexImage"); ia.image = bpy.data.images.load(f + "_alpha.png"); ia.image.colorspace_settings.name = "Non-Color"
        L.new(ic.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = float(np.median(o[..., 1])); L.new(ia.outputs[0], b.inputs["Alpha"]); L.new(b.outputs[0], out.inputs[0]); uemat.kind(q, "leaf"); return q, "leaf", False
    return uemat.tile(nm, files=files, size=1, tint=tint, var=.03), "tile", vcol
def convert(key, spec):
    src, id, size, mode, o = spec; cap = o.get("tex", 2048 if src == "ph" else 1024); before = set(bpy.data.objects)
    if src == "ms":      # Megascans, already at real size, some files in centimetres
        bpy.ops.import_scene.gltf(filepath=f"{ROOT}/assets/ms/{id}/{id}.glb", merge_vertices=False)
    elif src == "ov":
        f = f"{ROOT}/assets/other/objaverse/{id}.glb"
        if not os.path.exists(f): subprocess.run([uemat.PY, ROOT + "/unreal/tools/objv.py", "get", id], check=True)
        bpy.ops.import_scene.gltf(filepath=f, merge_vertices=False)
    else:
        res = "1k" if o.get("tex") == 1024 else "2k"; f = f"{ROOT}/assets/ph/{id}/{id}_{res}.blend"
        if not os.path.exists(f): subprocess.run([uemat.PY, ROOT + "/unreal/tools/ph.py", "model", id, res], check=True)
        with bpy.data.libraries.load(f) as (a, b): b.objects = list(a.objects)
        for ob in b.objects:
            if ob: bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.update(); new = [x for x in bpy.data.objects if x not in before]; dg = bpy.context.evaluated_depsgraph_get(); ms = []; mats = {}
    for x in new:
        if x.type not in ("MESH", "CURVE") or (o.get("only") and not any(s in x.name for s in o["only"].split("|"))) or (o.get("drop") and any(s in x.name for s in o["drop"].split("|"))) or any(w in x.name for w in ("Icosphere", "wdg_", "background")): continue
        me = bpy.data.meshes.new_from_object(x.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
        if not len(me.polygons): continue
        me.transform(x.matrix_world)
        if x.matrix_world.determinant() < 0: me.flip_normals()
        if not me.materials: me.materials.append(x.material_slots[0].material if x.material_slots else None)
        ms.append(me)
    if not ms: raise RuntimeError("nothing in " + key)
    obs = []
    for me in ms:
        uv = me.uv_layers; keep = next((u.name for u in uv if u.active_render), None)
        for u in [u.name for u in uv if u.name != keep]: uv.remove(uv[u])
        if keep: uv[0].name = "UVMap"
        else: uv.new(name="UVMap")
        kinds = []
        for i, m in enumerate(me.materials):
            if (m.name if m else "-") not in mats: mats[m.name if m else "-"] = _conv(m, key, len(mats), cap)
            q, k, vc = mats[m.name if m else "-"]; me.materials[i] = q; kinds.append(k)
            if vc and me.color_attributes and "Col" not in me.color_attributes: me.color_attributes[0].name = "Col"
        for a in [a.name for a in me.color_attributes if a.name != "Col"]: me.color_attributes.remove(me.color_attributes[a])
        ob = bpy.data.objects.new("part", me); bpy.context.scene.collection.objects.link(ob); obs.append(ob)
    bpy.ops.object.select_all(action="DESELECT")
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    if len(obs) > 1: bpy.ops.object.join()
    j = bpy.context.view_layer.objects.active; me = j.data; n = len(me.vertices); co = np.empty(n * 3, np.float32); me.vertices.foreach_get("co", co); R = Euler([math.radians(a) for a in o.get("rot", (0, 0, 0))]).to_matrix().to_4x4(); c = co.reshape(-1, 3) @ np.array(R.to_3x3()).T
    lo, hi = c.min(0), c.max(0); k = (.01 if src == "ms" and float((hi - lo).max()) > 4. else 1.) if mode == "r" else size / float((hi - lo)[2] if mode == "h" else (hi - lo).max()); me.transform(Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))) @ R); nt = len(me.loops) - 2 * len(me.polygons)
    if o.get("tris") and nt > o["tris"]:
        import bmesh; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=(size or 1.) * 2e-5); [setattr(f, "smooth", True) for f in bm.faces]; bm.to_mesh(me); bm.free()      # joined first, or thinning opens cracks
        if me.has_custom_normals: bpy.ops.mesh.customdata_custom_splitnormals_clear()
        q = j.modifiers.new("d", "DECIMATE"); q.ratio = o["tris"] / nt; bpy.ops.object.modifier_apply(modifier="d"); me = j.data
    # split by kind: tile / leaf / glass never share a mesh with leaves
    mk = {q.name: k for q, k, _ in mats.values()}; ks = [mk.get(m.name, "tile") if m else "tile" for m in me.materials]; out = []
    for gi, g in enumerate((("tile",), ("leaf",), ("glass",))):
        if not any(k in g for k in ks): continue
        c2 = me.copy(); import bmesh; bm = bmesh.new(); bm.from_mesh(c2); bmesh.ops.delete(bm, geom=[f for f in bm.faces if ks[min(f.material_index, len(ks) - 1)] not in g], context="FACES"); bm.to_mesh(c2); bm.free()
        if len(c2.polygons):
            used = sorted({p.material_index for p in c2.polygons}); mi = np.empty(len(c2.polygons), np.int32); c2.polygons.foreach_get("material_index", mi); keep = [c2.materials[i] for i in used]; c2.materials.clear(); [c2.materials.append(q) for q in keep]; c2.polygons.foreach_set("material_index", np.searchsorted(used, mi).astype(np.int32)); c2.name = f"{key}_{'tlg'[gi]}"; out.append(c2)
    for ob in [x for x in bpy.data.objects if x not in before]: bpy.data.objects.remove(ob)
    os.makedirs(CONV, exist_ok=True); bpy.data.libraries.write(f"{CONV}/{key}.blend", set(out), fake_user=True); return out
CACHE = {}
def get(key, size=None, mode="m", **o):
    if key in CACHE: return CACHE[key]
    k = key.replace(":", "_"); spec = M.get(key) or (key[:2], key[3:], size or 0, mode if size else "r", o); f = f"{CONV}/{k}.blend"
    if os.path.exists(f):
        with bpy.data.libraries.load(f) as (a, b): b.meshes = sorted(a.meshes, key=lambda n: "tlg".find(n.split("_")[-1][:1]))
        r = [m for m in b.meshes]
        for m in r: m.use_fake_user = False
    else: r = convert(k, spec)
    CACHE[key] = r; return r
def dims(ms):
    c = np.concatenate([np.array([v.co[:] for v in m.vertices]) if len(m.vertices) < 50 else _co(m) for m in ms]); return c.max(0) - c.min(0)
def _co(m): a = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", a); return a.reshape(-1, 3)
def sheet(out, keys, W=8):
    """each model in a 1 m cell scaled to fit, with its real size written under it"""
    sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    for i, k in enumerate(keys):
        try: ms = get(k)
        except Exception as e: print("BY FAILED", k, repr(e)[:200]); continue
        d = dims(ms); s = .78 / max(d); x, y = i % W, -(i // W) * 1.12
        for m in ms: o = bpy.data.objects.new(k, m); sc.collection.objects.link(o); o.scale = (s,) * 3; o.location = (x, 0, y); o.rotation_euler = (0, 0, math.radians(25))
        t = bpy.data.curves.new("t", "FONT"); t.body = f"{k} {d[0]:.2f}x{d[1]:.2f}x{d[2]:.2f}"; t.size = .055; t.align_x = "CENTER"; o = bpy.data.objects.new("t", t); sc.collection.objects.link(o); o.location = (x, -.6, y - .09); o.rotation_euler = (math.pi / 2, 0, 0)
        print("BY", k, "dims", np.round(d, 3).tolist(), "tris", sum(len(m.loops) - 2 * len(m.polygons) for m in ms), "mats", [q.name for m in ms for q in m.materials])
    n = (len(keys) + W - 1) // W; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = "ORTHO"; cam.data.ortho_scale = max(W, n * 1.12); cy = -(n - 1) * 1.12 / 2 + .4; cam.location = ((W - 1) / 2, -8, cy + 2.8); cam.rotation_euler = (math.radians(70.7), 0, 0)
    w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.8, .85, .9, 1); bg.inputs[1].default_value = .9; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 3; l.rotation_euler = (.7, .3, .5); sc.collection.objects.link(l)
    render(out, W * 230, int(n * 1.12 * 230), 24)
def render(out, w, h, spp=32):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.render.image_settings.file_format = "JPEG" if out.lower().endswith("jpg") else "PNG"; sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("BY saved", out)
if __name__ == "__main__" and "--" in sys.argv:
    a = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
    if a[0] == "conv":
        for k in a[1:]:
            try:
                if not os.path.exists(f"{CONV}/{k}.blend"): convert(k, M[k]); print("BY ok", k)
            except Exception as e: print("BY FAILED", k, repr(e)[:300])
            for c in (bpy.data.meshes, bpy.data.materials, bpy.data.images): [c.remove(x) for x in list(c) if x.users == 0 or c is not bpy.data.materials]
    elif a[0] == "sheet": sheet(a[1], a[2:])
