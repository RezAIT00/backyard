"""Bakes one area of the film scene for Unreal.  blender -b -Y --factory-startup publish/AREA.blend --python export_area.py -- AREA OUTDIR [--frame N] [--dry]
Solid surfaces -> shared texture atlases (base, translucency/roughness/metal, normal). Leaves and grass -> own texture x vertex tint. Dense small things -> vertex colour only.
Writes OUT/AREA.bin (geometry), OUT/AREA.json (meshes, slots, placements), OUT/tex/*.png"""
import bpy, sys, os, json, math, time, collections, numpy as np
from mathutils import Matrix, Vector
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import uvturn
av = sys.argv[sys.argv.index("--") + 1:]; AREA, OUT = av[0], av[1]; FR = int(av[av.index("--frame") + 1]) if "--frame" in av else 1; DRY = "--dry" in av
os.makedirs(OUT + "/tex", exist_ok=True); T0 = time.time()
def say(*a): print("X", AREA, f"{time.time()-T0:6.1f}s", *a, flush=True)
DENS = dict(SHELL=800, EXTERIOR=620, DOOR=1500, LIVING=1100, KITCHEN=950, PROPS=1400, YARD=560, PLANTS=600, LAWN=420, TREES=800, HORIZON=90, LIFE=900, BODY=900).get(AREA, float(bpy.context.scene.get("dens", 600)))
SCALE = {"SHELL_ceiling": .5, "EXTERIOR_patio": 1.55, "EXTERIOR_shingle": .45, "EXTERIOR_siding": .75, "SHELL_floor": 1.15, "HORIZON_ground": .25}
sc = bpy.context.scene; vl = bpy.context.view_layer; sc.frame_set(FR)
p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices()
for d in p.devices: d.use = d.type == "OPTIX"
sc.render.engine = "CYCLES"; sc.cycles.device = "GPU"; sc.cycles.use_denoising = False; sc.cycles.use_adaptive_sampling = False
if AREA not in [c.name for c in sc.collection.children]: sc.collection.children.link(bpy.data.collections[AREA])
def allc(l):
    yield l
    for c in l.children: yield from allc(c)
for l in allc(vl.layer_collection): l.exclude = False; l.hide_viewport = False; l.collection.hide_viewport = False
dg = bpy.context.evaluated_depsgraph_get()
# ---------- materials
def shader_nodes(m): return collections.Counter(n.type for t in [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree] for n in t.nodes)
def images(m):
    r = []
    for t in [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]:
        for n in t.nodes:
            if n.type == "TEX_IMAGE" and n.image: r.append(n)
    return r
def principled(m):
    return next((n for t in [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree] for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
CLS = {}
def cls(m):
    if m is None: return "solid"
    if m.name in CLS: return CLS[m.name]
    if m.get("ue"): CLS[m.name] = m["ue"]; return m["ue"]          # new areas say it themselves: tile, atlas, vc, leaf, glass (see uemat.py)
    ts = shader_nodes(m); b = principled(m); ims = [n.image.name.lower() for n in images(m)]; c = "solid"
    alpha = b is not None and (b.inputs["Alpha"].is_linked or b.inputs["Alpha"].default_value < .99)
    tr = b is not None and not b.inputs["Transmission Weight"].is_linked and b.inputs["Transmission Weight"].default_value > .5
    if "glass" in m.name.lower() and (tr or ts["BSDF_TRANSPARENT"] or ts["BSDF_GLASS"]) or ts["BSDF_GLASS"] or tr: c = "glass"
    elif AREA in ("LAWN", "TREES", "PLANTS", "HORIZON", "LIFE") and (ts["BSDF_TRANSLUCENT"] or alpha or any("alpha" in i for i in ims)): c = "leaf"
    elif AREA == "PROPS" and any("alpha" in i for i in ims): c = "leaf"
    elif ts["BSDF_TRANSLUCENT"]: c = "cloth"
    CLS[m.name] = c; return c
def new(t, kind, **k):
    n = t.nodes.new(kind)
    for a, v in k.items(): setattr(n, a, v)
    return n
def const(t, v):
    n = new(t, "ShaderNodeCombineXYZ")
    for i in range(3): n.inputs[i].default_value = v[i] if hasattr(v, "__len__") else v
    return n.outputs[0]
def src(t, s):   # what feeds an input socket, as an output socket
    if s.is_linked: return s.links[0].from_socket
    v = s.default_value; return const(t, tuple(v)[:3] if hasattr(v, "__len__") else v)
def vec(t, op, a, b):
    n = new(t, "ShaderNodeVectorMath", operation=op); t.links.new(a, n.inputs[0]); t.links.new(b, n.inputs[1]); return n.outputs[0]
def lerp(t, f, a, b):
    n = new(t, "ShaderNodeMix", data_type="VECTOR", clamp_factor=True); t.links.new(f, n.inputs["Factor"])
    v = [i for i in n.inputs if i.type == "VECTOR" and i.name in "AB"]; t.links.new(a, v[0]); t.links.new(b, v[1]); return next(o for o in n.outputs if o.type == "VECTOR")
SEEN, NEED, FED = {}, collections.defaultdict(dict), set()
def real(t, r, P):
    """a group's own shader input that gets mixed inside the group becomes an extra colour input of that group"""
    if not isinstance(r, tuple): return r
    i = r[1]; g = next(g for g in bpy.data.node_groups if g == t)
    if i not in NEED[(g.name, P)]: NEED[(g.name, P)][i] = g.interface.new_socket(f"zi_{P}_{i}", in_out="INPUT", socket_type="NodeSocketVector").name
    return next(n for n in t.nodes if n.type == "GROUP_INPUT").outputs[NEED[(g.name, P)][i]]
def prop(t, s, P):
    """socket s carries a shader. Returns an output socket in tree t with property P of it (base, trans, orm), ("in", i) if it is the group's own input i, or None for see-through"""
    if s is None: return None
    n = s.node
    if n.type == "REROUTE": return prop(t, n.inputs[0].links[0].from_socket, P) if n.inputs[0].is_linked else None
    if n.type == "GROUP_INPUT": return ("in", list(n.outputs).index(s))
    if n.type == "GROUP":
        g = n.node_tree; o = next(q for q in g.nodes if q.type == "GROUP_OUTPUT"); i = list(n.outputs).index(s); key = (g.name, i, P)
        if key not in SEEN:
            q = o.inputs[i]; r = prop(g, q.links[0].from_socket, P) if q.is_linked else None
            if r is not None and not isinstance(r, tuple):
                it = g.interface.new_socket(f"zz_{P}_{i}", in_out="OUTPUT", socket_type="NodeSocketVector"); g.links.new(r, next(x for x in o.inputs if x.name == it.name)); r = it.name
            SEEN[key] = r
        r = SEEN[key]
        for i2, sk in list(NEED[(g.name, P)].items()):
            if (t.name, t.is_embedded_data and id(t), n.name, P, i2) in FED: continue
            FED.add((t.name, t.is_embedded_data and id(t), n.name, P, i2)); q = n.inputs[i2]; v = prop(t, q.links[0].from_socket, P) if q.is_linked else None
            if v is not None: t.links.new(real(t, v, P), n.inputs[sk])
        if r is None: return None
        if isinstance(r, tuple): q = n.inputs[r[1]]; return prop(t, q.links[0].from_socket, P) if q.is_linked else None
        return n.outputs[r]
    if n.type == "MIX_SHADER":
        a, b = (prop(t, q.links[0].from_socket, P) if q.is_linked else None for q in (n.inputs[1], n.inputs[2])); f = src(t, n.inputs[0]); a, b = real(t, a, P), real(t, b, P)
        if a is None: return b
        if b is None: return a
        return lerp(t, f, a, b)
    if n.type == "ADD_SHADER":
        a, b = (prop(t, q.links[0].from_socket, P) if q.is_linked else None for q in n.inputs[:2]); a, b = real(t, a, P), real(t, b, P)
        if a is None: return b
        if b is None: return a
        return vec(t, "MAXIMUM" if P == "orm" else "ADD", a, b)
    Z = const(t, 0.)
    if n.type == "BSDF_PRINCIPLED":
        if P == "base": return src(t, n.inputs["Base Color"])
        if P == "trans": return Z
        c = new(t, "ShaderNodeCombineXYZ"); t.links.new(src(t, n.inputs["Roughness"]), c.inputs[1]); t.links.new(src(t, n.inputs["Metallic"]), c.inputs[2]); c.inputs[0].default_value = 0; return c.outputs[0]
    if n.type == "BSDF_TRANSLUCENT": return dict(base=Z, trans=src(t, n.inputs["Color"]), orm=const(t, (1, .8, 0)))[P]
    if n.type in ("BSDF_DIFFUSE", "SUBSURFACE_SCATTERING"): return dict(base=src(t, n.inputs["Color"]), trans=Z, orm=const(t, (0, .9, 0)))[P]
    if n.type in ("BSDF_GLOSSY", "BSDF_METALLIC"): return dict(base=src(t, n.inputs[0]), trans=Z, orm=const(t, (0, .25, 1)))[P]
    if n.type in ("BSDF_SHEEN", "EMISSION", "BSDF_GLASS"): return dict(base=src(t, n.inputs["Color"]), trans=Z, orm=const(t, (0, .5, 0)))[P]
    return None      # transparent, holdout
ORIG, EMI = {}, {}
def outnode(m): return next((n for n in m.node_tree.nodes if n.type == "OUTPUT_MATERIAL" and n.is_active_output), None)
def show(m, P):
    """makes material m emit property P (or restores it with None)"""
    t = m.node_tree; o = outnode(m)
    if m.name not in ORIG: ORIG[m.name] = o.inputs["Surface"].links[0].from_socket if o.inputs["Surface"].is_linked else None
    if P is None:
        if ORIG[m.name]: t.links.new(ORIG[m.name], o.inputs["Surface"])
        return
    k = (m.name, P)
    if k not in EMI:
        r = prop(t, ORIG[m.name], P); r = const(t, 0.) if r is None or isinstance(r, tuple) else r
        e = new(t, "ShaderNodeEmission"); t.links.new(r, e.inputs["Color"]); EMI[k] = e.outputs[0]
    t.links.new(EMI[k], o.inputs["Surface"])
# ---------- gather objects
insts = collections.defaultdict(list)      # object name -> [(matrix, custom)]
geo_inst = [o for o in bpy.data.objects if o.type == "MESH" and any(m.type == "NODES" for m in o.modifiers) and o.name in vl.objects]
col_inst = [o for o in vl.objects if o.instance_type == "COLLECTION" and o.instance_collection]
singles = []
for o in list(vl.objects):
    if o.type != "MESH" or o.hide_render: continue
    singles.append(o)
say("objects", len(singles), "geometry-nodes", len(geo_inst), "collection instances", len(col_inst))
protos = {}      # name -> object
def proto(ob):
    protos.setdefault(ob.name, ob); return ob.name
GN = {}
for o in geo_inst:
    e = o.evaluated_get(dg); g = e.evaluated_geometry()
    try: pc = g.instances_pointcloud()
    except Exception as x: pc = None; say("no instances", o.name, x)
    if pc is None: continue
    refs = g.instance_references(); n = len(pc.points); at = {a.name: a for a in pc.attributes}
    if n == 0: continue
    M = np.empty(n * 16, np.float32); at["instance_transform"].data.foreach_get("value", M); M = M.reshape(n, 4, 4).transpose(0, 2, 1); R = np.empty(n, np.int32); at[".reference_index"].data.foreach_get("value", R)
    cu = None
    if "tint" in at:
        a = at["tint"]; k = {"FLOAT_VECTOR": ("vector", 3), "FLOAT_COLOR": ("color", 4), "FLOAT": ("value", 1)}[a.data_type]; cu = np.empty(n * k[1], np.float32); a.data.foreach_get(k[0], cu); cu = cu.reshape(n, k[1])
    W = np.array(o.matrix_world, np.float32); names = []
    for r in refs: names.append(proto(bpy.data.objects[r.name]) if isinstance(r, bpy.types.Object) else None)
    for i in range(n):
        nm = names[R[i]]
        if nm: insts[nm].append((W @ M[i], cu[i].tolist() if cu is not None else None))
    GN[o.name] = (n, sorted({type(r).__name__ for r in refs}), sorted(at)); say("GN", o.name, n, "refs", len(refs), GN[o.name][1], [k for k in at if not k.startswith(".")])
trees = {}
for o in col_inst: trees.setdefault(o.instance_collection.name, []).append(np.array(o.matrix_world @ Matrix.Translation(-o.instance_collection.instance_offset), np.float32))
say("collections", {k: (len(v), len(bpy.data.collections[k].all_objects)) for k, v in trees.items()})
say("classes", collections.Counter(cls(m) for m in bpy.data.materials if m.node_tree and m.users), "leaf", [m for m, c in CLS.items() if c == "leaf"][:60], "glass", [m for m, c in CLS.items() if c == "glass"], "cloth", [m for m, c in CLS.items() if c == "cloth"])
if DRY: sys.exit()
# ---------- plain meshes with everything applied, in world space
RID = {}
for i in dg.object_instances:
    if not i.is_instance: RID[i.object.name] = i.random_id & 0xffffffff
work = bpy.data.collections.new("WORK"); sc.collection.children.link(work); items = []
FILM = os.path.exists(os.path.expanduser("~/demos/backyard-pov/scene/backyard-pov-scene/publish/" + AREA + ".blend"))
if not FILM:
    by = collections.defaultdict(list)
    for o in singles: by[o.data.name].append(o)
    for k, l in by.items():
        if len(l) > 1 and not any(o.modifiers for o in l) and all([x.material for x in o.material_slots] == [x.material for x in l[0].material_slots] for o in l) and not any(o.get("solo") for o in l):
            protos[l[0].name] = l[0]; insts[l[0].name] = [(np.array(o.matrix_world, np.float32), None) for o in l]
            for o in l[1:]: singles.remove(o)
    say("shared meshes", len(protos), "placements", sum(len(v) for v in insts.values()))
def flat(ob, M, name):
    e = ob.evaluated_get(dg); me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    if len(me.polygons) == 0: return None
    if not me.materials:
        for s in ob.material_slots: me.materials.append(s.material)
    nv = len(me.vertices); lc = np.empty(nv * 3, np.float32); me.vertices.foreach_get("co", lc); me.attributes.new("zlco", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", lc)
    bb = np.array(e.bound_box, np.float32); g = (lc.reshape(-1, 3) - bb.min(0)) / np.maximum(bb.max(0) - bb.min(0), 1e-6); me.attributes.new("zgen", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", g.astype(np.float32).ravel())
    if M is not None: me.transform(M)
    if M is not None and M.determinant() < 0: me.flip_normals()
    q = bpy.data.objects.new("W_" + name, me); work.objects.link(q); q["src"] = name; q["rnd"] = RID.get(ob.name, 0) / 4294967295.; q["ocol"] = list(ob.color); return q
inst_only = set(protos) | {o.name for k in trees for o in bpy.data.collections[k].all_objects}
for o in singles:
    if o.name in inst_only: continue
    q = flat(o, o.matrix_world.copy(), o.name)
    if q: items.append(q)
for n, o in protos.items():
    if n in insts:
        q = flat(o, None, n)
        if q: q["proto"] = 1; items.append(q)
for k in trees:
    for o in bpy.data.collections[k].all_objects:
        if o.type != "MESH": continue
        q = flat(o, o.matrix_world.copy(), o.name)
        if q: q["tree"] = k; items.append(q)
for l in allc(vl.layer_collection):
    if l.collection is not work and l.collection is not sc.collection and l.name != "WORK": l.exclude = True
vl.update(); say("flattened", len(items), "tris", sum(len(q.data.loops) - 2 * len(q.data.polygons) for q in items))
# ---------- decide: atlas or vertex colour
def area(me):
    a = np.empty(len(me.polygons), np.float32); me.polygons.foreach_get("area", a); return float(a.sum())
atl, ver = [], []
for q in items:
    me = q.data; cs = {cls(m) for m in me.materials}; nt = len(me.loops) - 2 * len(me.polygons); a = area(me); k = next((v for s, v in SCALE.items() if q["src"].startswith(s)), float((bpy.data.objects.get(q["src"]) or {}).get("dens_k", 1.))); q["k"] = k; q["px"] = a * (DENS * k) ** 2
    dense = q["px"] / max(nt, 1) < 6
    want = {c for c in cs if c in ("vc", "atlas")}
    if cs <= {"tile", "glass"}: continue                                  # needs no bake
    if "tile" in cs: say("WARN tile mixed with", cs, q["src"], "- only its tile and glass slots come out right"); continue
    (ver if "leaf" in cs or "vc" in want or (dense and "atlas" not in want) or (("proto" in q or "tree" in q) and "atlas" not in want) else atl).append(q)
say("atlas objects", len(atl), "Mpx", round(sum(q["px"] for q in atl) / 1e6), "vertex objects", len(ver))
def usedmats(obs): return {m.name: m for q in obs for m in q.data.materials if m}.values()
def pick(obs):
    bpy.ops.object.select_all(action="DESELECT")
    for q in obs: q.select_set(True)
    vl.objects.active = obs[0]
sc.render.bake.use_selected_to_active = False; sc.render.bake.use_clear = True; sc.render.bake.normal_g = "NEG_Y"
def rewire(m, done=set()):
    """object-space inputs become mesh attributes, so a material looks the same after its objects are joined"""
    for t in [m.node_tree] + [n.node_tree for n in m.node_tree.nodes if n.type == "GROUP" and n.node_tree]:
        if t.name + "|" + str(t.is_embedded_data) + (m.name if t.is_embedded_data else "") in done: continue
        done.add(t.name + "|" + str(t.is_embedded_data) + (m.name if t.is_embedded_data else ""))
        def swap(o, name, out):
            if not o.is_linked: return
            if out == "UV": k = new(t, "ShaderNodeUVMap", uv_map="ACT")
            else: k = new(t, "ShaderNodeAttribute", attribute_name=name, attribute_type="GEOMETRY")
            for l in list(o.links): t.links.new(k.outputs[out], l.to_socket)
        for n in list(t.nodes):
            if n.type == "TEX_COORD":
                if n.object is None: swap(n.outputs["Object"], "zlco", "Vector")
                swap(n.outputs["Generated"], "zgen", "Vector"); swap(n.outputs["UV"], "", "UV")
            elif n.type == "OBJECT_INFO": swap(n.outputs["Random"], "zrnd", "Fac" if "Fac" in [o.identifier for o in n.outputs] else "Factor"); swap(n.outputs["Color"], "zcol", "Color")
            elif n.type == "TEX_IMAGE" and not n.inputs["Vector"].is_linked and n.name != "ZBAKE": t.links.new(new(t, "ShaderNodeUVMap", uv_map="ACT").outputs[0], n.inputs["Vector"])
            elif n.type in ("NORMAL_MAP", "TANGENT") and not n.uv_map: n.uv_map = "ACT"
def joined(obs, name):
    """one temporary mesh out of many. face attribute zoid = index in obs, corner attribute zol = corner index in that object"""
    cp = []
    for i, q in enumerate(obs):
        c = q.copy(); c.data = me = q.data.copy(); work.objects.link(c); cp.append(c); nf, nl, nv = len(me.polygons), len(me.loops), len(me.vertices)
        me.attributes.new("zoid", "INT", "FACE").data.foreach_set("value", np.full(nf, i, np.int32)); me.attributes.new("zol", "INT", "CORNER").data.foreach_set("value", np.arange(nl, dtype=np.int32))
        me.attributes.new("zrnd", "FLOAT", "POINT").data.foreach_set("value", np.full(nv, q["rnd"], np.float32)); me.attributes.new("zcol", "FLOAT_COLOR", "POINT").data.foreach_set("color", np.tile(np.array(q["ocol"], np.float32), nv))
        uv = me.uv_layers; r = next((u for u in uv if u.active_render and u.name != "BK"), None) or next((u for u in uv if u.name != "BK"), None); d = np.zeros(nl * 2, np.float32)
        if r: r.uv.foreach_get("vector", d)
        l = uv.new(name="ACT", do_init=False); l.uv.foreach_set("vector", d); l.active_render = True
        for u in [u.name for u in uv if u.name not in ("ACT", "BK") and u.name not in NAMED]: uv.remove(uv[u])
    pick(cp)
    if len(cp) > 1: bpy.ops.object.join()
    j = vl.objects.active; j.name = name; say("joined", name, len(obs), "uv layers", [u.name for u in j.data.uv_layers]); return j
NAMED = {n.uv_map for m in bpy.data.materials if m.node_tree for t in [m.node_tree] + [g.node_tree for g in m.node_tree.nodes if g.type == "GROUP" and g.node_tree] for n in t.nodes if n.type in ("UVMAP", "NORMAL_MAP", "TANGENT") and n.uv_map} - {"BK"}
for m in usedmats(atl + ver): rewire(m)
def rest(on):
    for q in items: q.hide_render = on; q.hide_set(on)
# ---------- atlases
def overlap(obs, N=2048):
    """share of the used atlas where two objects lie on each other"""
    own = np.full(N * N, -1, np.int32); n = 0
    for i, q in enumerate(obs):
        me = q.data; me.calc_loop_triangles(); l = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("loops", l); u = np.empty(len(me.loops) * 2, np.float32); me.uv_layers["BK"].uv.foreach_get("vector", u); e = (np.clip(u.reshape(-1, 2)[l].reshape(-1, 3, 2).mean(1), 0, .9999) * N).astype(int); k = np.unique(e[:, 1] * N + e[:, 0]); n += int((own[k] >= 0).sum()); own[k] = i
    return n / max(int((own >= 0).sum()), 1)
CAP = int(os.environ.get("ATLAS", sc.get("atlas", 8192))) ** 2 * .62; bins = []      # ATLAS=4096: more and smaller atlases, a quarter of the memory while baking
for q in sorted(atl, key=lambda q: -q["px"]):
    b = next((b for b in bins if b[0] + q["px"] <= CAP), None)
    if b is None: b = [0, []]; bins.append(b)
    b[0] += q["px"]; b[1].append(q)
HALF = ("DOOR", "SHELL", "LIVING", "KITCHEN", "PROPS", "EXTERIOR", "HALL", "FRONT")
for bi, (px, obs) in enumerate(bins):
    size = next(s for s in (1024, 2048, 4096, 8192) if s == 8192 or px <= s * s * .62); tag = f"{AREA}_{bi}"
    for q in obs:
        uv = q.data.uv_layers
        for m in [u for u in uv]: pass
        l = uv.new(name="BK", do_init=False); uv.active = l
        # textures that rely on "the active UV" keep the original one
        r = next((u for u in uv if u.name != "BK"), None)
        if r: r.active_render = True
    pick(obs); bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(62), island_margin=0.0, area_weight=0.0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode="OBJECT")
    for q in obs:                                                                # crumbs of a chipped edge into the patch around them; only where the scene asks for it (sc["joinuv"] = "conc patio")
        if any(w in q["src"] for w in sc.get("joinuv", "").split()): say("joined crumbs", q["src"], uvturn.join(q))
    bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode="OBJECT")
    for q in obs:
        if q["k"] != 1:
            l = q.data.uv_layers["BK"]; a = np.empty(len(q.data.loops) * 2, np.float32); l.uv.foreach_get("vector", a); l.uv.foreach_set("vector", a * q["k"])
    before = uvturn.get(obs)
    for mm, mg, ro in (("ADD", 6.5 / size, True), ("SCALED", 16 / size, True), ("ADD", 6.5 / size, False), ("FRACTION", 6 / size, False)):      # Blender's packer sometimes lays islands on top of each other: check, and pack in another way
        bpy.ops.object.mode_set(mode="EDIT"); bpy.ops.mesh.select_all(action="SELECT"); bpy.ops.uv.select_all(action="SELECT"); bpy.ops.uv.pack_islands(rotate=ro, rotate_method="AXIS_ALIGNED", scale=True, margin_method=mm, margin=mg, shape_method="AABB"); bpy.ops.object.mode_set(mode="OBJECT"); say("turned", tag, uvturn.mend(obs, before)); ov = overlap(obs)      # Blender squashes patches it turns: uvturn.py
        if ov <= .0005: break
        say("overlap", tag, mm, ro, round(ov, 4))
    say("unwrapped", tag, len(obs), "objects", size, "px", round(px / 1e6), "Mpx wanted")
    SX = SY = size                                                               # one long wall fills a third of its sheet: then the sheet gets half as wide or high (HOUSE)
    if AREA in HALF:
        U = uvturn.get(obs); mu, mv = max(float(u[:, 0].max()) for u in U if len(u)), max(float(u[:, 1].max()) for u in U if len(u)); cu, cv = (2 if mu < .497 else 1), (2 if mv < .497 else 1)
        if cu * cv > 1:
            SX, SY = size // cu, size // cv
            for q, u in zip(obs, U): q.data.uv_layers["BK"].uv.foreach_set("vector", (u * (cu, cv)).astype(np.float32).ravel())
        say("sheet", tag, SX, "x", SY, "used", round(mu, 3), round(mv, 3))
    ms = list(usedmats(obs)); nodes = []; J_ = joined(obs, "J_" + tag); rest(True)
    for m in ms: n = new(m.node_tree, "ShaderNodeTexImage", name="ZBAKE"); nodes.append((m, n))
    for P, cs, smp in (("base", "sRGB", 8), ("orm", "Non-Color", 4), ("n", "Non-Color", 4)):
        im = bpy.data.images.new(f"{tag}_{P}", SX, SY, alpha=False, float_buffer=False); im.colorspace_settings.name = cs
        if P == "n": im.generated_color = (.5, .5, 1, 1)
        for m, n in nodes:
            n.image = im; m.node_tree.nodes.active = n
            for x in m.node_tree.nodes: x.select = x == n
            show(m, None if P == "n" else P)
        J_.data.uv_layers.active = J_.data.uv_layers["BK"]; sc.cycles.samples = smp; pick([J_])
        try: bpy.ops.object.bake(type="NORMAL" if P == "n" else "EMIT", margin=5, margin_type="EXTEND", uv_layer="BK")
        except RuntimeError as x: say("BAKE FAILED", tag, P, str(x)[:300]); continue
        im.filepath_raw = f"{OUT}/tex/{tag}_{P}.png"; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); say("baked", tag, P)
    for m, n in nodes: m.node_tree.nodes.remove(n)
    for q in obs: q["atlas"] = tag
    rest(False); me = J_.data; bpy.data.objects.remove(J_); bpy.data.meshes.remove(me)
# ---------- vertex colours. Leaf textures are swapped for their mean colour, so the bake holds only the tint
LEAF = {}
def mean_col(im):
    w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(-1, 4)[::7]; c = a[:, :3]; k = (a[:, 3] > .5) & (c.max(1) > .02); c = c[k] if k.sum() > 50 else c
    if im.colorspace_settings.name == "sRGB" and not im.is_float: c = np.where(c > .04045, ((c + .055) / 1.055) ** 2.4, c / 12.92)
    return np.clip(np.median(c, 0), .004, 1)
if ver:
    for m in usedmats(ver):
        if cls(m) != "leaf": continue
        inf = dict(tex={}); 
        for n in images(m):
            nm = n.image.name.lower(); r = "nor" if "nor" in nm else "rough" if "rough" in nm else "alpha" if "alpha" in nm or "mask" in nm else "trans" if "trans" in nm else "disp" if "disp" in nm else "col"
            if r == "col" and "col" in inf["tex"]: r = "col2"
            fp = bpy.path.abspath(n.image.filepath); inf["tex"][r] = os.path.normpath(fp)
            if r in ("col", "trans"):
                c = mean_col(n.image); inf["mean_" + r] = [float(x) for x in c]; k = const(n.id_data, tuple(c))
                for l in list(n.outputs["Color"].links): n.id_data.links.new(k, l.to_socket)
        LEAF[m.name] = inf
    chunks = [[]]; w = 0
    for q in ver:
        if w > 9e6: chunks.append([]); w = 0
        chunks[-1].append(q); w += len(q.data.loops)
    for ci, ch in enumerate(chunks):
        jo = joined(ch, f"V_{ci}"); rest(True); me = jo.data; nl = len(me.loops); lo_ = np.empty(nl, np.int32); me.attributes["zol"].data.foreach_get("value", lo_)
        fo = np.empty(len(me.polygons), np.int32); me.attributes["zoid"].data.foreach_get("value", fo); lt_ = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt_); oi = np.repeat(fo, lt_); order = np.lexsort((lo_, oi)); cut = np.cumsum([0] + [len(q.data.loops) for q in ch])
        for P in ("base", "trans", "orm"):
            for m in usedmats(ch): show(m, P)
            at = me.color_attributes.new("V_" + P, "FLOAT_COLOR", "CORNER"); me.color_attributes.active_color = at; sc.cycles.samples = 4; pick([jo])
            try: bpy.ops.object.bake(type="EMIT", target="VERTEX_COLORS")
            except RuntimeError as x: say("VBAKE FAILED", P, str(x)[:300])
            c = np.empty(nl * 4, np.float32); me.color_attributes["V_" + P].data.foreach_get("color", c); c = c.reshape(-1, 4)[order]
            for i, q in enumerate(ch): q.data.color_attributes.new("V_" + P, "FLOAT_COLOR", "CORNER").data.foreach_set("color", c[cut[i]:cut[i + 1]].ravel())
            me.color_attributes.remove(me.color_attributes["V_" + P])
        rest(False); bpy.data.objects.remove(jo); bpy.data.meshes.remove(me); say("vertex colours", ci + 1, "of", len(chunks), nl, "corners")
# ---------- write
f = open(f"{OUT}/{AREA}.bin", "wb"); J = dict(area=AREA, meshes=[], leaf=LEAF, cls=CLS, glass={}, tile={m.name: json.loads(m["tile"]) for m in bpy.data.materials if m.get("ue") == "tile" and m.users})
J["mat"] = {m.name: json.loads(m["ue_mat"]) for m in bpy.data.materials if m.get("ue_mat")}      # own master for a glass, tile or leaf material: {"parent": "/Game/X/M_Y", "s": {name: number}, "v": {name: [r,g,b]}, "t": {name: [file, role]}}
for m in bpy.data.materials:
    if CLS.get(m.name) == "glass":
        b = principled(m); J["glass"][m.name] = dict(json.loads(m.get("own", "{}")), rough=float(b.inputs["Roughness"].default_value) if b else .02, col=[float(x) for x in b.inputs["Base Color"].default_value[:3]] if b else [1, 1, 1])
def write(name, obs, xf, custom=None, center=True, extra=None):
    """joins obs into one mesh record. slots are keyed by how the surface is shaded"""
    slots = {}; PS, IX, NO, UV, CO, MI = [], [], [], [], [], []; base = 0
    for q in obs:
        me = q.data; me.calc_loop_triangles(); nl = len(me.loops); nt = len(me.loop_triangles); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); lt = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get("loops", lt)
        vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi); no = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get("vector", no); mi = np.empty(nt, np.int32); me.loop_triangles.foreach_get("material_index", mi)
        ul = me.uv_layers.get("BK") if "atlas" in q else next((u for u in me.uv_layers), None); uv = np.zeros(nl * 2, np.float32)
        if ul: ul.uv.foreach_get("vector", uv)
        def ca(n):
            a = np.zeros(nl * 4, np.float32)
            if n in me.color_attributes and me.color_attributes[n].domain == "CORNER": me.color_attributes[n].data.foreach_get("color", a)
            return a.reshape(-1, 4)
        col = np.ones((nl, 4), np.float32); ms = list(me.materials) or [None]; mp = np.zeros(max(len(ms), 1), np.int32); vb, vt, vo = (ca("V_" + P) for P in ("base", "trans", "orm")) if "atlas" not in q and "V_base" in me.color_attributes else (None,) * 3
        lm = np.zeros(nl, np.int32); lm[lt] = np.repeat(np.minimum(mi, len(ms) - 1), 3)
        for i, m in enumerate(ms):
            c = cls(m); k = (c, m.name) if c in ("glass", "tile") else ("atlas" if c != "cloth" else "atlascloth", q["atlas"]) if "atlas" in q else ("leaf", m.name) if c == "leaf" else ("vc", AREA)
            mp[i] = slots.setdefault(k, len(slots)); s = lm == i
            if c in ("tile", "glass") and s.any() and "Col" in me.color_attributes:      # optional dirt and tint painted on the mesh, multiplies the texture
                z = me.color_attributes["Col"]; w = np.empty(len(z.data) * 4, np.float32); z.data.foreach_get("color", w); w = w.reshape(-1, 4); col[s, :3] = (w[vi] if z.domain == "POINT" else w)[s, :3]
            if vb is None or not s.any(): continue
            if c == "leaf":
                mean = np.array(LEAF[m.name].get("mean_col", [1, 1, 1]), np.float32); t = vb[s, :3] / mean; col[s, :3] = t; col[s, 3] = vo[s, 0]; tr = vt[s, :3]; b_ = vb[s, :3]
                L = LEAF[m.name]; w = float(len(tr)); L["n"] = L.get("n", 0) + w; L["sb"] = (np.array(L.get("sb", [0, 0, 0])) + b_.sum(0)).tolist(); L["st"] = (np.array(L.get("st", [0, 0, 0])) + tr.sum(0)).tolist(); L["sr"] = L.get("sr", 0) + float(vo[s, 1].sum())
            else: col[s, :3] = vb[s, :3]; col[s, 3] = vo[s, 1]
        if extra and "Col" in me.attributes: extra(me, col, vi)
        PS.append(co.reshape(-1, 3)); IX.append(vi[lt] + base); NO.append(no.reshape(-1, 3)[lt]); UV.append(uv.reshape(-1, 2)[lt]); CO.append(col[lt]); MI.append(mp[np.minimum(mi, len(ms) - 1)]); base += len(co) // 3
    P = np.concatenate(PS); I = np.concatenate(IX).astype(np.int32); N = np.concatenate(NO); U = np.concatenate(UV); C = np.concatenate(CO); S = np.concatenate(MI).astype(np.int32); lo, hi = P.min(0), P.max(0); so = bpy.data.objects.get(obs[0].get("src", "")); opt = {k[3:]: (list(v) if hasattr(v, "__len__") and not isinstance(v, str) else v) for k, v in (so.items() if so else ()) if k.startswith("ue_")}; ct = (lo + hi) / 2 if center else np.zeros(3, np.float32); ct = np.array(opt["pivot"], np.float32) if "pivot" in opt else ct; P = P - ct     # custom properties ue_* on an object travel to Unreal: see ue_area.py
    lf = np.array([k[0] == "leaf" and k[1] != "LAWN_blade" for k in slots], bool)[S]; C[np.repeat(lf, 3), :3] /= 4; cm = 1
    r = dict(name=name, nv=len(P), nt=len(S), off=f.tell(), slots=[list(k) for k in slots], cscale=cm, size=(hi - lo).tolist(), **(dict(opt=opt) if opt else {}))
    for a in (P * 100 * np.array([1, -1, 1], np.float32), I, N * np.array([1, -1, 1], np.float32), U * np.array([1, -1], np.float32) + np.array([0, 1], np.float32), np.clip(C, 0, 1), S): f.write(np.ascontiguousarray(a, dtype=a.dtype if a.dtype == np.int32 else np.float32).tobytes())
    if xf is None: r["at"] = [float(ct[0] * 100), float(-ct[1] * 100), float(ct[2] * 100)]
    else:
        X = np.stack([x for x, _ in xf]).astype(np.float64) if isinstance(xf[0], tuple) else np.stack(xf).astype(np.float64); F = np.diag([1., -1., 1., 1.]); T = np.eye(4); T[:3, 3] = ct; X = F @ X @ T @ F; X[:, :3, 3] *= 100
        X.astype(np.float32).tofile(f"{OUT}/{name}.inst"); r["inst"] = len(X)
        if isinstance(xf[0], tuple) and xf[0][1] is not None: np.array([c for _, c in xf], np.float32).tofile(f"{OUT}/{name}.cust"); r["ncust"] = len(xf[0][1])
    J["meshes"].append(r)
def lawncol(me, col, vi):     # grass keeps its raw blade colour, Unreal mixes in the clump tint exactly as the film's material does
    a = me.attributes["Col"]; c = np.empty(len(a.data) * 4, np.float32); a.data.foreach_get("color", c); c = c.reshape(-1, 4); col[:] = c[vi] if a.domain == "POINT" else c
joins = collections.defaultdict(list)
for q in items:
    if "tree" in q: continue
    so = bpy.data.objects.get(q["src"])
    if so and so.get("ue_join") and "proto" not in q: joins[so["ue_join"]].append(q); continue      # ue_join="NAME": many small objects become one mesh called NAME
    blade = AREA == "LAWN" and any(m and m.name == "LAWN_blade" for m in q.data.materials)
    write(q["src"], [q], insts[q["src"]] if "proto" in q else None, center="proto" not in q, extra=lawncol if blade else None)
for k, obs in joins.items(): write(k, obs, None)
for k, x in trees.items():
    obs = [q for q in items if q.get("tree") == k]
    if obs: write("TREE_" + k, obs, x)
f.close(); json.dump(J, open(f"{OUT}/{AREA}.json", "w")); say("DONE meshes", len(J["meshes"]), "tris", sum(m["nt"] for m in J["meshes"]), "placements", sum(m.get("inst", 1) for m in J["meshes"]), "MB", round(os.path.getsize(f"{OUT}/{AREA}.bin") / 1e6))
