"""cyc.py: my plants in Cycles under the film's sun and sky, straight from the packs, no .blend in between.
  cd unreal/tools; ./bl.sh - ../../world/src/FLORA/cyc.py JOB.json [w=1280] [s=96] [NAME ...]
JOB = {"out": DIR, "world": ["WORLD","WPAV",..], "box": [x0,y0,x1,y1], "plant": ["FL_FRONT",..], "far": 40, "put": [["T_oak_a",x,y,z,turn,scale],..], "ground": "lawn"|"soil"|null, "shots": [ByShots shots]}
world = exports of others (unreal/export/X.bin), box keeps what touches it. plant = plantings of scatter.py. A mesh is only loaded when something uses it."""
import bpy, sys, json, os, math, time, numpy as np; from mathutils import Matrix, Vector
ROOT = "C:/Backyard"; OUT = ROOT + "/assets/flora/out"; EXP = ROOT + "/unreal/export"; TEX = ROOT + "/assets/flora/tex"; PH = ROOT + "/assets/ph"; t0 = time.time(); 
def peak():
    import ctypes, ctypes.wintypes as W
    class P(ctypes.Structure): _fields_ = [("cb", W.DWORD), ("f", W.DWORD)] + [(n, ctypes.c_size_t) for n in ("pw", "w", "qp", "q", "qn", "qnn", "pf", "pp")]
    p = P(); p.cb = ctypes.sizeof(P); k = ctypes.windll.kernel32; k.GetCurrentProcess.restype = W.HANDLE; k.K32GetProcessMemoryInfo.argtypes = [W.HANDLE, ctypes.c_void_p, W.DWORD]; k.K32GetProcessMemoryInfo(k.GetCurrentProcess(), ctypes.byref(p), p.cb); return f"{p.pf/1e9:.1f} GB, peak {p.pp/1e9:.1f}"
say = lambda *a: print("CY", *a, f"[{time.time()-t0:.0f}s, {peak()}]", flush=True)
av = sys.argv[sys.argv.index("--") + 1:]; J = json.load(open(av[0])); kv = dict(a.split("=", 1) for a in av[1:] if "=" in a); want = [a for a in av[1:] if "=" not in a]; J.update({k: json.loads(v) for k, v in kv.items() if k in ("plant", "world", "put", "box")})
[bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; sc = bpy.context.scene; sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices()
for d in p.devices: d.use = d.type == "OPTIX"
cy = sc.cycles; cy.device = "GPU"; cy.samples = int(kv.get("s", 96)); cy.use_adaptive_sampling = True; cy.adaptive_threshold = .02; cy.use_denoising = True; cy.max_bounces = 8; cy.transmission_bounces = 8; cy.transparent_max_bounces = 12; sc.render.use_persistent_data = len(J['shots']) > 1; sc.render.use_simplify = True; cy.texture_limit_render = kv.get('tex', '1024')
with bpy.data.libraries.load(ROOT + "/scene/backyard-pov-scene/publish/LIGHT.blend") as (a, b): b.worlds = ["LIGHT_world"]; b.objects = ["LIGHT_sun"]
sc.world = b.worlds[0]; sc.collection.objects.link(b.objects[0]); sc.view_settings.view_transform = "AgX"
# ---------------------------------------------------------------- materials (the same numbers as ue_flora.py)
import importlib.util; exec(open(ROOT + "/world/src/FLORA/mats.py").read())
sys.path.insert(0, ROOT + "/unreal/tools"); import uemat
MATS = {}
def N(t, typ, **k):
    n = t.nodes.new("ShaderNode" + typ)
    for a, v in k.items(): setattr(n, a, v)
    return n
def mix(t, a, b, f=1., mode="MULTIPLY"):
    x = N(t, "Mix", data_type="RGBA", blend_type=mode); s = [i for i in x.inputs if i.type == "RGBA"]
    for q, v in zip([x.inputs[0]] + s, (f, a, b)):
        if hasattr(v, "is_linked"): t.links.new(v, q)
        else: q.default_value = v if not isinstance(v, (tuple, list)) else (*v[:3], 1)
    return next(o for o in x.outputs if o.type == "RGBA")
def img(t, f, cs="sRGB", uv=None):
    i = N(t, "TexImage"); i.image = bpy.data.images.load(f, check_existing=True); i.image.colorspace_settings.name = cs
    if uv: t.links.new(uv, i.inputs[0])
    return i.outputs[0]
def dxn(t, c, k=1.):
    s = N(t, "SeparateColor"); t.links.new(c, s.inputs[0]); q = N(t, "Math", operation="SUBTRACT"); q.inputs[0].default_value = 1; t.links.new(s.outputs[1], q.inputs[1]); j = N(t, "CombineColor"); t.links.new(s.outputs[0], j.inputs[0]); t.links.new(q.outputs[0], j.inputs[1]); t.links.new(s.outputs[2], j.inputs[2]); n = N(t, "NormalMap"); t.links.new(j.outputs[0], n.inputs[1])
    if hasattr(k, "is_linked"): t.links.new(k, n.inputs[0])
    else: n.inputs[0].default_value = k
    return n.outputs[0]
def rnd(t, k):
    """per instance: lightness and yellow/blue shift"""
    o = N(t, "ObjectInfo"); a = N(t, "MapRange"); a.inputs[3].default_value = 1 - k; a.inputs[4].default_value = 1 + k; t.links.new(o.outputs["Random"], a.inputs[0]); return a.outputs[0]
def scale(t, c, f):
    v = N(t, "VectorMath", operation="SCALE"); t.links.new(c, v.inputs[0]); t.links.new(f, v.inputs["Scale"]) if hasattr(f, "is_linked") else setattr(v.inputs["Scale"], "default_value", f); return v.outputs[0]
def flora(kind, name, small):
    k = (kind, name, small)
    if k in MATS: return MATS[k]
    m = MATS[k] = bpy.data.materials.new("_".join(map(str, k))); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links; o = N(t, "OutputMaterial"); P = N(t, "BsdfPrincipled"); at = N(t, "Attribute", attribute_name="Col"); col, A = at.outputs[0], at.outputs["Alpha"]
    if kind == "tile":
        b = name[5:]; q, tint = BARK[b]; f = (f"{TEX}/FL_birchbark_col.jpg", f"{TEX}/FL_birchbark_nor.png", f"{TEX}/FL_birchbark_rough.jpg") if q is None else tuple(f"{PH}/{q}/{q}_{s}_2k.jpg" for s in ("Diffuse", "nor_dx", "Rough"))
        c = mix(t, (.2, .2, .2), mix(t, img(t, f[0]), tint), A, "MIX"); c = scale(t, mix(t, c, col), rnd(t, .11)); L.new(c, P.inputs["Base Color"]); L.new(dxn(t, img(t, f[1], "Non-Color"), A), P.inputs["Normal"]); r = N(t, "Mix", data_type="FLOAT"); L.new(A, r.inputs[0]); r.inputs[2].default_value = .72; L.new(img(t, f[2], "Non-Color"), r.inputs[3]); L.new(r.outputs[0], P.inputs["Roughness"]); P.inputs["Specular IOR Level"].default_value = .3; L.new(P.outputs[0], o.inputs[0]); return m
    if kind == "leaf": c = mix(t, scale(t, img(t, f"{TEX}/FL_{name}_col.jpg"), 4.), col); ro, sp, va, ss = RO.get(name, .52), .35, .10, SSS["leaf"]; L.new(dxn(t, img(t, f"{TEX}/FL_{name}_nor.jpg", "Non-Color")), P.inputs["Normal"])
    else: v = VC.get(name, {}); c = col; ro, sp, va, ss = v.get("rough", .6), v.get("spec", .3), v.get("vary", .06), v.get("sss", SSS["vc"])
    c = scale(t, c, rnd(t, 0. if kind == "blade" else va))
    if kind == "blade":                                                     # patches by place only
        g = N(t, "NewGeometry"); z = 1.
        for s_, a_ in ((.45, .5), (2.2, .4)):
            n = N(t, "TexNoise"); n.inputs["Scale"].default_value = s_; L.new(g.outputs["Position"], n.inputs["Vector"]); mr = N(t, "MapRange"); mr.inputs[1].default_value = .3; mr.inputs[2].default_value = .7; mr.inputs[3].default_value = 1 - a_ * .3; mr.inputs[4].default_value = 1 + a_ * .3; L.new(n.outputs[0], mr.inputs[0]); c = scale(t, c, mr.outputs[0])
    L.new(c, P.inputs["Base Color"]); P.inputs["Roughness"].default_value = ro; P.inputs["Specular IOR Level"].default_value = sp; tr = N(t, "BsdfTranslucent"); L.new(scale(t, mix(t, c, ss), A), tr.inputs[0]); ad = N(t, "AddShader"); L.new(P.outputs[0], ad.inputs[0]); L.new(tr.outputs[0], ad.inputs[1]); L.new(ad.outputs[0], o.inputs[0]); return m
def other(A, D, kind, name):
    """materials of the other areas, near enough to judge my plants in front of them"""
    k = (A, kind, name)
    if k in MATS: return MATS[k]
    q = D.get("tile", {}).get(name) or {}
    try:
        if kind == "glass": m = uemat.glass("g_" + name, .03)
        elif q.get("parent"):
            x = q.get("tex", {}); gr = "ground" in name or "asphalt" in name; i = dict(meadow_soil=1, leaves=2, gravel=3, mud=4).get(name.replace("WORLD_ground_", ""), 0); g = lambda s: x.get(f"{s}{i}") or x.get({"b": "base", "orm": "orm", "n": "n"}[s]) or next((v for kk, v in x.items() if kk.startswith(s)), None); m = uemat.tile("w_" + name, files=dict(base=g("b"), orm=g("orm"), n=g("n")), size=2.2, tint=(.75, .72, .62) if "ground" in name else (.55, .55, .56) if "asphalt" in name else (1, 1, 1))
            if gr: t = m.node_tree; ge = t.nodes.new("ShaderNodeNewGeometry"); vm = t.nodes.new("ShaderNodeVectorMath"); vm.operation = "SCALE"; vm.inputs["Scale"].default_value = 1 / 2.2; t.links.new(ge.outputs["Position"], vm.inputs[0]); [t.links.new(vm.outputs[0], n.inputs[0]) for n in t.nodes if n.type == "TEX_IMAGE"]
        elif kind == "tile" and q: m = uemat.tile("o_" + name, files={a: q.get(a) for a in ("base", "orm", "n")}, size=1 / q.get("tile", 1), tint=q.get("tint", (1, 1, 1)), rough_mul=q.get("rough_mul", 1), rough_add=q.get("rough_add", 0), metal=q.get("metal", 1), bump=q.get("bump", 1)); uemat.use_col(m)
        elif kind == "atlas": f = f"{EXP}/tex/{name}_"; m = uemat.tile("a_" + name, files=dict(base=f + "base.png", orm=f + "orm.png", n=f + "n.png"), size=1)
        else: m = uemat.flat("f_" + name, (.3, .3, .3))
    except Exception as e: say("material", k, str(e)[:120]); m = bpy.data.materials.get("bad") or bpy.data.materials.new("bad")
    MATS[k] = m; return m
# ---------------------------------------------------------------- meshes
def build(name, r, f, mat, leafy=False):
    nv, nt = r["nv"], r["nt"]; g = lambda n, t: np.fromfile(f, t, n); f.seek(r["off"]); V = g(nv * 3, "f4").reshape(-1, 3) * [.01, -.01, .01]; T = g(nt * 3, "i4"); No = g(nt * 9, "f4").reshape(-1, 3) * [1, -1, 1]; U = g(nt * 6, "f4").reshape(-1, 2) * [1, -1] + [0, 1]; C = g(nt * 12, "f4"); S = g(nt, "i4")
    me = bpy.data.meshes.new(name); me.vertices.add(nv); me.vertices.foreach_set("co", V.astype("f4").ravel()); me.loops.add(nt * 3); me.loops.foreach_set("vertex_index", T); me.polygons.add(nt); me.polygons.foreach_set("loop_start", np.arange(0, nt * 3, 3, "i4")); me.polygons.foreach_set("material_index", S); me.polygons.foreach_set("use_smooth", np.ones(nt, bool)); me.uv_layers.new(name="UVMap").uv.foreach_set("vector", U.astype("f4").ravel()); c = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); c.data.foreach_set("color", C)
    for k, n in r["slots"]: me.materials.append(mat(k, n))
    me.update(); me.validate(); 
    if len(me.loops) == len(No): me.normals_split_custom_set(No.astype("f4"))
    return me
PACK = {}; import glob
for q in sorted(glob.glob(OUT + "/*.json"), key=lambda f: "pit.json" in f or "quick" in f):
    d = json.load(open(q))
    if isinstance(d, dict) and "meshes" in d:
        for r in d["meshes"]: PACK[r["name"]] = (q[:-5] + ".bin", r, os.path.basename(q)[:-5])
hid = bpy.data.collections.new("protos"); PROTO = {}; NT = {}
def gn(name, ob, X, extra=None):
    """object that puts ob at the matrices X (n,4,4)"""
    s = np.linalg.norm(X[:, :3, 0], axis=1); R = X[:, :3, :3] / np.maximum(np.linalg.norm(X[:, :3, :3], axis=1, keepdims=True), 1e-9); sc3 = np.linalg.norm(X[:, :3, :3], axis=1); me = bpy.data.meshes.new(name); me.vertices.add(len(X)); me.vertices.foreach_set("co", X[:, :3, 3].astype("f4").ravel()); q = me.attributes.new("rot", "QUATERNION", "POINT"); Q = quat(R); q.data.foreach_set("value", Q[:, [3, 0, 1, 2]].astype("f4").ravel()); q = me.attributes.new("sca", "FLOAT_VECTOR", "POINT"); q.data.foreach_set("vector", sc3.astype("f4").ravel())
    o = bpy.data.objects.new(name, me); g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); n = lambda t: g.nodes.new(t); i, u, p_, oi = n("NodeGroupInput"), n("NodeGroupOutput"), n("GeometryNodeInstanceOnPoints"), n("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = ob; oi.inputs["As Instance"].default_value = True
    a, b = n("GeometryNodeInputNamedAttribute"), n("GeometryNodeInputNamedAttribute"); a.data_type = "QUATERNION"; a.inputs[0].default_value = "rot"; b.data_type = "FLOAT_VECTOR"; b.inputs[0].default_value = "sca"; g.links.new(i.outputs[0], p_.inputs["Points"]); g.links.new(oi.outputs["Geometry"], p_.inputs["Instance"]); g.links.new(a.outputs[0], p_.inputs["Rotation"]); g.links.new(b.outputs[0], p_.inputs["Scale"]); g.links.new(p_.outputs[0], u.inputs[0]); m = o.modifiers.new("gn", "NODES"); m.node_group = g; return o
def quat(m):
    t = np.stack([1 + m[:, 0, 0] - m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] + m[:, 1, 1] - m[:, 2, 2], 1 - m[:, 0, 0] - m[:, 1, 1] + m[:, 2, 2], 1 + m[:, 0, 0] + m[:, 1, 1] + m[:, 2, 2]], 1); k = t.argmax(1); q = np.empty((len(m), 4)); A = [[None, (0, 1, 1), (0, 2, 1), (2, 1, -1)], [(0, 1, 1), None, (1, 2, 1), (0, 2, -1)], [(0, 2, 1), (1, 2, 1), None, (1, 0, -1)], [(2, 1, -1), (0, 2, -1), (1, 0, -1), None]]
    for i in range(4):
        s = k == i
        for j in range(4): q[s, j] = t[s, i] if i == j else m[s, A[i][j][0], A[i][j][1]] + A[i][j][2] * m[s, A[i][j][1], A[i][j][0]]
    return q / np.linalg.norm(q, axis=1, keepdims=True)
def unq(q):
    x, y, z, w = q.T; return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], 1), np.stack([2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], 1), np.stack([2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)], 1)], 1)
F = np.diag([1., -1, 1])
def proto(name):
    """object of one of my meshes; a tree brings its sprays along"""
    if name in PROTO: return PROTO[name]
    if name not in PACK: say("missing", name); PROTO[name] = None; return None
    b, r, pk = PACK[name]; me = build(name, r, open(b, "rb"), lambda k, n: flora(k, n, pk.startswith(("small", "quick")))); o = bpy.data.objects.new(name, me); hid.objects.link(o); NT[name] = r["nt"]
    if name[0] == "T" and os.path.exists(f"{OUT}/{name}.pl"):
        P = np.fromfile(f"{OUT}/{name}.pl", "f4").reshape(-1, 8); inf = json.load(open(f"{OUT}/{name}.pl.json")); off = 0; g = bpy.data.node_groups.new(name, "GeometryNodeTree"); g.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); g.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); jn = g.nodes.new("GeometryNodeJoinGeometry"); u = g.nodes.new("NodeGroupOutput"); i = g.nodes.new("NodeGroupInput"); g.links.new(jn.outputs[0], u.inputs[0]); g.links.new(i.outputs[0], jn.inputs[0])
        for s, n in inf["parts"]:
            q = P[off:off + n]; off += n; X = np.tile(np.eye(4), (n, 1, 1)); X[:, :3, :3] = (F @ unq(q[:, 3:7]) @ F) * q[:, 7:8, None]; X[:, :3, 3] = q[:, :3] * [.01, -.01, .01]; so = proto(s)
            if so is None: continue
            go = gn(name + s, so, X); hid.objects.link(go); oi = g.nodes.new("GeometryNodeObjectInfo"); oi.inputs["Object"].default_value = go; g.links.new(oi.outputs["Geometry"], jn.inputs[0]); NT[name] += NT[s] * n
        o.modifiers.new("tree", "NODES").node_group = g
    PROTO[name] = o; return o
inst = lambda f: np.fromfile(f, "f4").reshape(-1, 4, 4)
def film(X): Y = np.diag([1., -1, 1, 1]) @ X @ np.diag([1., -1, 1, 1]); Y[:, :3, 3] *= .01; return Y
# ---------------------------------------------------------------- scene
cams = [s for s in J["shots"] if (not want or s["name"] in want) and s["name"] != "warm"]; CP = np.array([s["pos"] for s in cams]); far = J.get("far", 60); n0 = nt0 = 0
import re
def lead(m):
    """the variant that stands in for its sisters far away: the picture needs memory for fewer meshes"""
    if m.endswith(("_hero", "_big")): return m
    k = re.sub(r"[_]?[a-f]$|\d$", "", m); return next((n for n in sorted(PACK) if n.startswith(k) and re.sub(r"[_]?[a-f]$|\d$", "", n) == k), m)
ALL = {}
for pn in J.get("plant", []):
    D = f"{OUT}/plant/{pn}"
    for q in json.load(open(D + "/plants.json"))["plants"]:
        if q["mesh"][:2] == "K_": continue      # hidden collision cylinders
        X = film(inst(f"{D}/{q['file']}.inst")); d = np.linalg.norm(X[:, None, :2, 3] - CP[None, :, :2], axis=2).min(1); k = q["mesh"][0]; k = d < (far if k in "GLWFN" else far * 2.5 if k != "T" else 400); X, d = X[k], d[k]; nr = d < (J.get("near", 8) if q["mesh"][0] != "T" else 14)
        for m, Y in ((q["mesh"], X[nr]), (lead(q["mesh"]), X[~nr])):
            if len(Y): ALL.setdefault((pn, m), []).append(Y)
for (pn, m), Y in ALL.items():
    X = np.concatenate(Y); o = proto(m)
    if o: sc.collection.objects.link(gn(f"{pn}_{m}", o, X)); n0 += len(X); nt0 += NT[m] * len(X)
for q in J.get("put", []):
    nm, x, y, z, a, s = (q + [0, 0, 1])[:6] if len(q) < 6 else q; o = proto(nm); X = np.eye(4); X[:3, :3] = np.array(Matrix.Rotation(math.radians(a), 3, "Z")) * s; X[:3, 3] = x, y, z
    if o: sc.collection.objects.link(gn("put_" + nm, o, X[None])); n0 += 1; nt0 += NT[nm]
say("plants", n0, "instances", f"{nt0/1e6:.0f} M triangles", len(PROTO), "meshes")
bx = J.get("box")
for A in J.get("world", []):
    D = json.load(open(f"{EXP}/{A}.json")); f = open(f"{EXP}/{A}.bin", "rb"); c = 0
    for r in D["meshes"]:
        if r["name"].startswith("WF_") or any(w in r["name"] for w in J.get("skip", [])): continue
        X = None
        if r.get("inst"): 
            g = f"{EXP}/{r['name']}.inst"; nn = 16 + r.get("ncust", 0)
            if not os.path.exists(g): continue
            X = film(np.fromfile(g, "f4").reshape(-1, nn)[:, :16].reshape(-1, 4, 4)); k = (X[:, 0, 3] > bx[0]) & (X[:, 1, 3] > bx[1]) & (X[:, 0, 3] < bx[2]) & (X[:, 1, 3] < bx[3]); X = X[k]
            if not len(X): continue
        else:
            at = np.array(r.get("at", (0, 0, 0))) * [.01, -.01, .01]; f.seek(r["off"]); V = np.fromfile(f, "f4", r["nv"] * 3).reshape(-1, 3) * [.01, -.01, .01] + at; lo, hi = V.min(0), V.max(0)
            if hi[0] < bx[0] or hi[1] < bx[1] or lo[0] > bx[2] or lo[1] > bx[3]: continue
        me = build(r["name"], r, f, lambda k, n: other(A, D, k, n)); o = bpy.data.objects.new(r["name"], me); c += 1
        if X is None: o.location = at; sc.collection.objects.link(o)
        else: hid.objects.link(o); sc.collection.objects.link(gn("i_" + r["name"], o, X))
    say(A, c, "meshes")
if J.get("ground"):
    n = 161; gx, gy = np.meshgrid(np.linspace(-80, 80, n), np.linspace(-80, 80, n)); me = bpy.data.meshes.new("ground"); i = (np.arange(n - 1)[None] + np.arange(n - 1)[:, None] * n).ravel(); me.from_pydata(np.c_[gx.ravel(), gy.ravel(), gx.ravel() * 0 - .01].tolist(), [], np.stack([i, i + 1, i + 1 + n, i + n], 1).tolist()); o = bpy.data.objects.new("ground", me); uemat.box_uv(o); q = dict(lawn="leafy_grass", soil="withered_grass", leaves="forest_leaves_04")[J["ground"]]; me.materials.append(uemat.tile("grd", q, size=2., tint=(.8, .8, .7))); sc.collection.objects.link(o)
cam = bpy.data.cameras.new("R"); o = bpy.data.objects.new("R", cam); sc.collection.objects.link(o); sc.camera = o; cam.sensor_width = 36; cam.clip_start = .02; cam.clip_end = 3000; W = int(kv.get("w", 1280)); sc.render.resolution_x, sc.render.resolution_y = W, W * 9 // 16; os.makedirs(J["out"], exist_ok=True); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93
for s in cams:
    f = Vector(s["fwd"]).normalized(); r = f.cross(Vector(s["up"])).normalized(); u = r.cross(f); M = Matrix((r, u, -f)).transposed().to_4x4(); M.translation = Vector(s["pos"]); o.matrix_world = M; cam.lens = 18 / math.tan(math.radians(s["hfov"]) / 2); sc.view_settings.exposure = s.get("ev", -2.6) + float(kv.get("ev", 0)); sc.render.filepath = f"{J['out']}/{s['name']}.jpg"; bpy.ops.render.render(write_still=True); say("shot", s["name"])
