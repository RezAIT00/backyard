"""Film area -> world/blend/AREA.blend, with what the game needs changed. bake.sh then takes this file instead of the film's.
./bl.sh ../../scene/backyard-pov-scene/publish/AREA.blend ../../world/src/HOUSE/prep.py AREA"""
import bpy, bmesh, sys, os, json, re, math, numpy as np; from mathutils import Matrix, Vector
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = "C:/Backyard"; sys.path[:0] = [HERE, ROOT + "/unreal/tools"]; import uemat
A = sys.argv[-1]; col = bpy.data.collections[A]; TEX = ROOT + "/scene/backyard-pov-scene/assets/"
def say(*a): print("P", A, *a, flush=True)
def bb(o): v = [o.matrix_world @ Vector(c) for c in o.bound_box]; return [min(p[i] for p in v) for i in range(3)], [max(p[i] for p in v) for i in range(3)]
def meshes(): return [o for o in bpy.data.objects if o.type == "MESH"]
def nocol(o): o["ue_col"] = 0
def pbsdf(m): return next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
def glass(m, parent, **k):
    """hands a material to one of my Unreal masters (tools/ue_house.py makes them)"""
    m["ue"] = "glass"; m["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/" + parent, **k))
CLEAR = dict(s=dict(rough=.03, opacity=0.), v=dict(trans=[.93, .95, .94], col=[0, 0, 0]))
def tinted(m, rgb, rough=.03): glass(m, "M_HouseGlass", s=dict(rough=rough, opacity=0., spec=.5, path=1.), v=dict(trans=rgb, col=[0, 0, 0]))
GLASSWARE = dict(s=dict(rough=.03, opacity=0., spec=.7, back=0., path=1.), v=dict(trans=[.965, .975, .97], col=[0, 0, 0]))        # things with real inner and outer walls: every face mirrors for itself
def dullmetal(m, k, dr=.06):
    """Lumen sees no light in a mirror inside a mirror, so a bare steel basin turns black: give it some plain grey"""
    b = pbsdf(m); t = m.node_tree
    for s, op, v in ((b.inputs["Metallic"], "MULTIPLY", k), (b.inputs["Roughness"], "ADD", dr)):
        if s.is_linked: n = t.nodes.new("ShaderNodeMath"); n.operation = op; n.inputs[1].default_value = v; l = s.links[0]; t.links.new(l.from_socket, n.inputs[0]); t.links.new(n.outputs[0], s)
        else: s.default_value = s.default_value * v if op == "MULTIPLY" else s.default_value + v
    say("dull metal", m.name)
def split(names):
    """glass gets its own object: Nanite cannot draw see-through parts of a mesh"""
    for o in list(meshes()):
        k = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name in names]
        if not k or len(k) == len(o.material_slots): continue
        me = o.data; g = o.copy(); g.data = me.copy(); g.name = o.name + "_glass"; [c.objects.link(g) for c in o.users_collection]
        for q, keep in ((o, False), (g, True)):
            b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b, geom=[f for f in b.faces if (f.material_index in k) != keep], context="FACES"); b.to_mesh(q.data); b.free()
        say("split", o.name, len(o.data.polygons), len(g.data.polygons)); nocol(g)
def dropf(o, test):
    b = bmesh.new(); b.from_mesh(o.data); M = o.matrix_world; f = [x for x in b.faces if test([M @ v.co for v in x.verts], x)]; bmesh.ops.delete(b, geom=f, context="FACES"); b.to_mesh(o.data); b.free(); say("dropped", len(f), "of", o.name)
def dirt_sheet(src, dy, tex, k, name):
    """the dust and smears on a pane as a second sheet, a hair in front, lit from outside"""
    o = src.copy(); o.data = src.data.copy(); o.name = name; [c.objects.link(o) for c in src.users_collection]; o.data.transform(__import__("mathutils").Matrix.Translation((0, dy, 0))); m = bpy.data.materials.new(name); m.use_nodes = True; glass(m, "M_HouseDirt", s=dict(k_r=k[0], k_g=k[1], k_b=k[2], haze=k[3], power=k[4], flip=1 if sum(q.normal.y for q in o.data.polygons) > 0 else -1), t=dict(dirt=[tex, "orm"])); o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set("material_index", np.zeros(len(o.data.polygons), np.int32)); nocol(o); o["ue_shadow"] = 0; return o
def parts(me):                                                                  # loose part of every point
    n = len(me.vertices); e = np.empty(len(me.edges) * 2, np.int32); me.edges.foreach_get("vertices", e); e = e.reshape(-1, 2); l = np.arange(n)
    while True:
        m = np.minimum(l[e[:, 0]], l[e[:, 1]]); k = l.copy(); np.minimum.at(k, e[:, 0], m); np.minimum.at(k, e[:, 1], m); k = k[k]
        if (k == l).all(): return np.unique(l, return_inverse=True)[1]
        l = k
def world(o):
    v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); M = np.array(o.matrix_world); return v.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
def put_back(o, w):
    Mi = np.linalg.inv(np.array(o.matrix_world)); o.data.vertices.foreach_set("co", (w @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32).ravel()); o.data.update()
def shrink(name):
    """boards that end in one plane flicker: every piece gets smaller by 0, .15, .3 or .45 mm on each side"""
    o = bpy.data.objects[name]; o.data = o.data.copy(); w = world(o); l = parts(o.data); n = l.max() + 1; lo = np.full((n, 3), 1e9); hi = -lo; np.minimum.at(lo, l, w); np.maximum.at(hi, l, w); c, h = (lo + hi) / 2, (hi - lo) / 2; d = (np.arange(n) * 7 % 4)[:, None] * .00015
    k = np.where(h > .004, (h - d) / np.maximum(h, 1e-6), 1.); put_back(o, (c[l] + (w - c[l]) * k[l]).astype(np.float32)); say("pieces made a hair smaller", name, n)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import mend; mend.run(A)      # single faults in the film's models: sunk knobs, piping through the blanket, curtain edge, cable, thermostat
if A == "DOOR":
    J = dict(leaf=[], lever_in=[], lever_out=[], latch=[])
    for o in meshes():
        p = o.parent.name.replace("DOOR_PIVOT_", "") if o.parent else None
        if o.name in ("DOOR_glass_in", "DOOR_glass_out"): o["solo"] = 1; o["part"] = "leaf"; glass(o.active_material, "M_HouseGlass", **CLEAR); J["leaf"].append(o.name); continue
        if p: o["solo"] = 1; o["ue_join"] = {"leaf": "DOOR_leaf_all", "latch": "DOOR_latch_all", "lever_in": "DOOR_lever_in_all", "lever_out": "DOOR_lever_out_all"}[p]; nocol(o) if p != "leaf" else None
        else:
            if any(k in o.name for k in ("crumbs", "straws", "screws", "slots", "caulk", "seal", "strike")): o["ue_join"] = "DOOR_frame_small"; nocol(o)
            elif "hinge" in o.name: o["ue_join"] = "DOOR_frame_hinges"; nocol(o)
    for n, d in (("DOOR_glaze_seal_in", -.002), ("DOOR_glaze_seal_out", .002)): bpy.data.objects[n].data.transform(__import__("mathutils").Matrix.Translation((0, d, 0)))      # the rubber lay in the plane of the glass and flickered
    dirt_sheet(bpy.data.objects["DOOR_glass_in"], -.0012, TEX + "DOOR/glass_in.png", (.42, 0, 0, .003, 1.35), "DOOR_dirt_in")["solo"] = 1; dirt_sheet(bpy.data.objects["DOOR_glass_out"], .0012, ROOT + "/assets/house/door_dirt_out.png", (.36, 0, 0, .003, 1.35), "DOOR_dirt_out")["solo"] = 1
if A == "SHELL":
    for o in list(bpy.data.collections["SHELL_hall"].objects): bpy.data.objects.remove(o)      # area HALL builds the real hall
    sys.path.insert(0, ROOT); core = bpy.data.objects["SHELL_core"]; dropf(core, lambda v, f: all(p.y < -5.80 for p in v) and max(p.z for p in v) > 0)
    for v in core.data.vertices:                                                    # its back lay in the plane of a riser of HALL's stairs: brown patch (coplane.py finds such places)
        if abs(v.co.y + 5.78) < 2e-4: v.co.y = -5.772
    for i, s in enumerate(core.material_slots): s.material = uemat.flat("SHELL_wood_rough" if i == 0 else "SHELL_wood_gap", (.25, .19, .13) if i == 0 else (.018, .012, .008), rough=.85)
    p = bpy.data.objects["SHELL_panes"]; glass(p.active_material, "M_HouseGlass", **CLEAR); dirt_sheet(p, .0010, ROOT + "/assets/house/pane_dirt.png", (.055, .05, .09, .0025, 1.), "SHELL_dirt"); nocol(p)
    s = bpy.data.objects["SHELL_screens"]; glass(s.active_material, "M_HouseScreen", s=dict(flip=1 if sum(q.normal.y for q in s.data.polygons) > 0 else -1)); s["ue_shadow"] = 0; say("screen normals", s.data.polygons[0].normal.y, "panes", p.data.polygons[0].normal.y)
    for n in ("SHELL_crumbs", "SHELL_screens"): nocol(bpy.data.objects[n])
    sys.path.insert(0, ROOT + "/world/src/HOUSE"); import mix; mix.lamp_domes(bpy.data.objects["SHELL_fittings"].users_collection[0], dict(SHELL_lamp_living=(-1.45, -2.70), SHELL_lamp_hall=(-.20, -6.75)))
if A == "LIVING":
    import yarn; yarn.run()
    for o in meshes():
        l, h = bb(o)
        if any(k in o.name for k in ("cable", "pills", "power_strip", "lamp_", "curtain", "throw", "bulb", "knob", "tv_led", "tv_boxes", "rug")): nocol(o)
        if o.name.endswith("pills"): o["ue_join"] = "LIVING_pills"
        if o.name.startswith("LIVING_cable") or o.name == "LIVING_power_strip": o["ue_join"] = "LIVING_cables"
if A == "KITCHEN":
    N = lambda n: bpy.data.materials["KITCHEN_" + n]
    for n in ("glass", "glassware"): glass(N(n), "M_HouseGlass", **GLASSWARE)
    dullmetal(N("sink"), .5)
    tinted(N("green_glass"), [.10, .30, .06]); tinted(N("oil_glass"), [.80, .74, .42]); tinted(N("drop"), [.97, .98, .98], .01)
    q = bpy.data.objects["KITCHEN_pendant"]; kn = q.data.materials.find("KITCHEN_knob"); dropf(q, lambda v, f: f.material_index == kn and all(p.z < 1.885 and ((p.x - 2.02) ** 2 + (p.y + 3.28) ** 2) ** .5 > .185 for p in v))      # wire ring in the hem of the lampshade: 1 mm thinner than the cloth, it shone through as a dotted line
    porc = uemat.flat("KITCHEN_porcelain", (.70, .685, .645), rough=.17)
    GIN, WTOP = N("glass").copy(), N("water").copy(); GIN.name, WTOP.name = "KITCHEN_glass_in", "KITCHEN_water_top"; glass(GIN, "M_HouseGlass", s=dict(rough=.03, opacity=0., spec=0.), v=dict(trans=[.985, .99, .985], col=[0, 0, 0])); tinted(WTOP, [.985, .99, .99], .01)
    glass(N("water"), "M_HouseGlass", s=dict(rough=.03, opacity=0., spec=0.), v=dict(trans=[.965, .98, .98], col=[0, 0, 0]))
    def cup(o, z=.080):                                                             # centre and inner radius of a mug at this height
        x = y = 0.
        for _ in range(12):
            h = [o.ray_cast((x, y, z), d) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0))]; assert all(q[0] for q in h), (o.name, x, y); x, y = (h[0][1].x + h[1][1].x) / 2, (h[2][1].y + h[3][1].y) / 2
        return x, y, (h[0][1].x - h[1][1].x) / 2, (h[2][1].y - h[3][1].y) / 2
    w = bpy.data.objects["KITCHEN_mug_whitetbl"]; a = cup(w); q = bpy.data.objects["KITCHEN_table_things"]; c = q.data.materials.find("KITCHEN_coffee_liquid"); assert c >= 0        # the film put the coffee 29 mm beside the middle of the cup, it came out through the wall like a black tear
    v = {k for f in q.data.polygons if f.material_index == c for k in f.vertices}; M = w.matrix_world.inverted() @ q.matrix_world; P = {k: M @ q.data.vertices[k].co for k in v}; m = Vector([(min(p[i] for p in P.values()) + max(p[i] for p in P.values())) / 2 for i in range(3)]); r = max((p - m).xy.length for p in P.values()); g = min(a[2], a[3]) * 1.012 / r
    say("coffee: points", len(v), "was at", [round(x, 4) for x in m], "radius", round(r, 4), "cup", [round(x, 4) for x in a], "scale", round(g, 3)); assert len(v) < 80 and abs(m.z - .080) < .003 and 1 < g < 1.4; M = M.inverted()
    for k, p in P.items(): q.data.vertices[k].co = M @ Vector((a[0] + (p.x - m.x) * g, a[1] + (p.y - m.y) * g, p.z))
    for n in ("KITCHEN_water_glass", "KITCHEN_counter_glass"):                      # tumblers: only the outside and the water's surface mirror
        q = bpy.data.objects[n]; me = q.data; ax = [sum(f(v.co[i] for v in me.vertices) for f in (min, max)) / 2 for i in range(2)]; gi, wi = me.materials.find(N("glass").name), me.materials.find(N("water").name); assert wi >= 0, [m.name for m in me.materials]
        if gi < 0: gi = me.materials.find(N("glassware").name)
        assert gi >= 0; i0 = len(me.materials); me.materials.append(GIN); me.materials.append(WTOP); zt = max(f.center.z for f in me.polygons if f.material_index == wi); cnt = [0, 0]; zb = min(v.co.z for v in me.vertices)
        for f in me.polygons:
            out = f.normal.x * (f.center.x - ax[0]) + f.normal.y * (f.center.y - ax[1])
            if f.material_index == gi and (out < 0 or (f.normal.z > .5 and f.center.z < zb + .02)): f.material_index = i0; cnt[0] += 1
            elif f.material_index == wi and f.center.z > zt - .001 and abs(f.normal.z) > .8: f.material_index = i0 + 1; cnt[1] += 1
        say(n, "inner faces, water top", cnt, "of", len(me.polygons)); assert min(cnt) > 20
    for o in meshes():
        if o.name.startswith(("KITCHEN_mug_white", "KITCHEN_mug_whitetbl")):       # the scan's picture has a black tear beside the handle and specks: plain glazed white instead
            for i in range(len(o.material_slots)): o.material_slots[i].material = porc
        if any(k and k.name == "KITCHEN_soap" for k in o.data.materials): o["dens_k"] = 3.; say("sharper label", o.name)
    for n in ("KITCHEN_water_glass", "KITCHEN_counter_glass"):                      # the tumblers are drawn by a material that traces the light through them (M_HouseTumbler): the mesh is only the closed outer hull
        q = bpy.data.objects[n]; w = world(q); ax = (w[:, :2].min(0) + w[:, :2].max(0)) / 2; z0, z1 = w[:, 2].min(), w[:, 2].max(); H = z1 - z0; zw = max((q.matrix_world @ f.center).z for f in q.data.polygons if q.data.materials[f.material_index].name == "KITCHEN_water_top") - z0; k = n == "KITCHEN_water_glass"; r = (.030, .0375, .0265, .0355) if k else (.029, .0355, .0255, .0335); hb = .0084
        m = N("glass").copy(); m.name = n.replace("KITCHEN_", "KITCHEN_tumbler_"); glass(m, "M_HouseTumbler", s={}, v=dict(axis=[float(ax[0] * 100), float(-ax[1] * 100), float(z0 * 100), 0.], radii=[x * 100 for x in r], heights=[float(H * 100), hb * 100, float(zw * 100), 0.])); g = 64; b = bmesh.new()
        c = [[b.verts.new((ax[0] + R_ * math.cos(2 * math.pi * i / g), ax[1] + R_ * math.sin(2 * math.pi * i / g), z)) for i in range(g)] for R_, z in ((r[0], z0 + .0004), ((r[0] + r[1]) / 2, (z0 + z1) / 2), (r[1], z1))]
        for a_, b_ in zip(c, c[1:]): [b.faces.new((a_[i], a_[(i + 1) % g], b_[(i + 1) % g], b_[i])) for i in range(g)]
        b.faces.new(c[2]); b.faces.new(c[0][::-1]); me = bpy.data.meshes.new(n + "_hull"); b.to_mesh(me); b.free(); me.uv_layers.new(name="UVMap"); me.materials.append(m); q.modifiers.clear(); q.parent = None; q.data = me; q.matrix_world = Matrix.Identity(4); nocol(q); say("tumbler", n, "axis", ax.round(4), "height", round(float(H), 4), "water", round(float(zw), 4))
    for i, (x, y, z0, H, R_) in enumerate(mend.STAND):                               # the two glasses from the dish rack: empty (water no higher than the thick bottom)
        n = f"KITCHEN_rack_glass_{i + 1}"; hb = .0084; r = (R_ - .004, R_, R_ - .0070, R_ - .0018); m = N("glass").copy(); m.name = n.replace("KITCHEN_", "KITCHEN_tumbler_"); glass(m, "M_HouseTumbler", s={}, v=dict(axis=[x * 100, -y * 100, z0 * 100, 0.], radii=[v * 100 for v in r], heights=[H * 100, hb * 100, hb * 100, 0.])); g = 64; b = bmesh.new()
        c = [[b.verts.new((x + Q * math.cos(2 * math.pi * k / g), y + Q * math.sin(2 * math.pi * k / g), z)) for k in range(g)] for Q, z in ((r[0], z0), ((r[0] + r[1]) / 2, z0 + H / 2), (r[1], z0 + H))]
        for a_, b_ in zip(c, c[1:]): [b.faces.new((a_[k], a_[(k + 1) % g], b_[(k + 1) % g], b_[k])) for k in range(g)]
        b.faces.new(c[2]); b.faces.new(c[0][::-1]); me = bpy.data.meshes.new(n); b.to_mesh(me); b.free(); me.uv_layers.new(name="UVMap"); me.materials.append(m); q = bpy.data.objects.new(n, me); bpy.data.objects["KITCHEN_counter_glass"].users_collection[0].objects.link(q); nocol(q); say("rack glass on the counter", n, round(z0, 4))
    assert len(mend.STAND) == 2
    q = bpy.data.objects["KITCHEN_crumbs"]; q.data = q.data.copy(); w = world(q); l = parts(q.data); dg = bpy.context.evaluated_depsgraph_get(); hid = [(o, o.hide_viewport) for o in meshes() if o.name.startswith("KITCHEN_crumbs")]; [setattr(o, "hide_viewport", True) for o, _ in hid]; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); down = 0        # crumbs hung 6 mm over the bread board
    for i in range(l.max() + 1):
        k = np.nonzero(l == i)[0]; c = w[k].mean(0); z = w[k, 2].min(); hit, loc, *_ = bpy.context.scene.ray_cast(dg, Vector((float(c[0]), float(c[1]), float(z) + .003)), Vector((0, 0, -1)), distance=.04)
        if hit and z - loc.z > .0008: w[k, 2] -= z - loc.z - .0001; down += 1
    put_back(q, w); [setattr(o, "hide_viewport", h) for o, h in hid]; say("crumbs let down", down)
    for n in ("KITCHEN_wall_cabinets", "KITCHEN_base_cabinets", "KITCHEN_dining_table"): shrink(n)
    def near(name, box):                                                            # loose parts of a mesh that lie in a box
        q = bpy.data.objects[name]; q.data = q.data.copy(); w = world(q); l = parts(q.data); k = [i for i in range(l.max() + 1) if ((w[l == i].min(0) > box[0]) & (w[l == i].max(0) < box[1])).all()]; return q, w, np.isin(l, k), len(k)
    q, w, k, n = near("KITCHEN_counter_right", ((4.300, -2.445, 1.12), (4.372, -2.355, 1.21))); assert n == 1, n; w[k] += (-.021, -.004, -.002); put_back(q, w); say("ladle back on its handle")
    q, w, k, n = near("KITCHEN_sink_things", ((3.09, -.63, .755), (3.285, -.535, .925))); assert n == 2, n; dg = bpy.context.evaluated_depsgraph_get(); g = []
    for x in w[k]:
        hit, loc, nn, fi, ho, _ = bpy.context.scene.ray_cast(dg, Vector((float(x[0]), float(x[1]), float(x[2]) - .0002)), Vector((0, 0, -1)), distance=.2)
        if hit and ho.name != "KITCHEN_sink_things": g.append((float(x[2]) - loc.z, ho.name))
    d = min(g); say("spoon in the sink hangs over", d); assert d[0] < .06, d; w[k, 2] -= d[0] - .0002; put_back(q, w)
    split({"KITCHEN_" + n for n in ("glass", "glassware", "green_glass", "oil_glass", "water", "drop", "glass_in", "water_top")})
    for o in meshes():
        l, h = bb(o)
        if any(k in o.name for k in ("crumbs", "drops", "cables", "papers", "DISHCLOTH", "TOWEL", "towel", "sink_mat", "bin_bag", "pendant", "chair_a_", "spoon", "apple", "lemon", "lime", "banana", "slices", "knob")): nocol(o)
if A == "PROPS":
    for m in bpy.data.materials:
        b = pbsdf(m) if m.node_tree else None
        if b and m.name.startswith(("PROPS_art_", "PROPS_matboard", "PROPS_clock_face")) and b.inputs["Coat Weight"].default_value > .5:       # picture behind glass: what you see is the shine of the glass
            for l in list(b.inputs["Roughness"].links): m.node_tree.links.remove(l)
            b.inputs["Roughness"].default_value = max(.06, b.inputs["Coat Roughness"].default_value)
    tinted(bpy.data.materials["PROPS_jar"], [.86, .89, .86]); glass(bpy.data.materials["PROPS_round_spectacles_glass"], "M_HouseGlass", s=dict(rough=.03, opacity=0., spec=0.), v=dict(trans=[.985, .99, .985], col=[0, 0, 0]))
    for n, f in (("PROPS_pachira_aquatica_01_leaves", "pachira_aquatica_01"), ("PROPS_potted_plant_02_leaves", "potted_plant_02")):        # house plants: the film's gloss and relief
        q = f"{TEX}ph/{f}/textures/{f}_leaves_"; assert os.path.exists(q + "nor_gl_1k.png") and os.path.exists(q + "rough_1k.png"), q
        bpy.data.materials[n]["ue_mat"] = json.dumps(dict(parent="/Game/HOUSE/M_HousePlant", t=dict(nor=[q + "nor_gl_1k.png", "n"], rough_tex=[q + "rough_1k.png", "orm"])))
    split({"PROPS_jar", "PROPS_round_spectacles_glass"})
    low = re.compile(r"PROPS_(coir|straw|fibre|grit|toast|bunny|calwire)(\.\d+)?$")
    for o in meshes():
        l, h = bb(o); m = low.match(o.name)
        if m: o["ue_join"] = "PROPS_small_" + m[1]
        elif o.name.startswith(("PROPS_book_", "PROPS_catalogue_", "PROPS_magazine_")) and h[1] < -5.3: o["ue_join"] = "PROPS_shelf_books"
        elif o.name.startswith(("PROPS_hook", "PROPS_lead", "PROPS_cord", "PROPS_keys")): o["ue_join"] = "PROPS_on_hooks"
        elif o.name.startswith(("PROPS_strip", "PROPS_plug", "PROPS_charger", "PROPS_phone_cable", "PROPS_usb")): o["ue_join"] = "PROPS_power"
        elif o.name.startswith(("PROPS_newspaper", "PROPS_envelope")): o["ue_join"] = "PROPS_papers"
        elif o.name.startswith("PROPS_phone_"): o["ue_join"] = "PROPS_phone"
        elif re.match(r"PROPS_\w+_(frame|mat|art)$", o.name): o["ue_join"] = "PROPS_pictures"
        elif re.match(r"PROPS_(clock|umbrella|mug|rail)", o.name): o["ue_join"] = "PROPS_" + o.name.split("_")[1]
        if o.name not in ("PROPS_backpack", "PROPS_basket2", "PROPS_basket2.001", "PROPS_pot"): nocol(o)      # nothing small, soft or hanging may stop you
if A == "EXTERIOR":
    ob = bpy.data.objects
    dropf(ob["EXTERIOR_siding"], lambda v, f: min(p.y for p in v) < -.05); dropf(ob["EXTERIOR_dark"], lambda v, f: (sum(p.y for p in v) / len(v) < -.5 and max(p.z for p in v) < 3.1)); dropf(ob["EXTERIOR_conc"], lambda v, f: sum(p.y for p in v) / len(v) < -1); dropf(ob["EXTERIOR_shingle"], lambda v, f: min(p.y for p in v) < -9)
    q = ob["EXTERIOR_shingle"].data; n = 0
    for v in q.vertices:                                                            # the last ridge cap stuck out 15 cm past the gable
        if v.co.x > 7.7125: v.co.x = 7.7125; n += 1
    say("ridge caps cut at the gable, points", n); assert 0 < n < 60
    from mathutils.bvhtree import BVHTree
    def tree(names):
        V, F, k = [], [], 0
        for n in names: o = ob[n]; v = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); V.append(v @ M[:3, :3].T + M[:3, 3]); F += [tuple(i + k for i in f.vertices) for f in o.data.polygons]; k += len(v)
        return BVHTree.FromPolygons(np.concatenate(V).tolist(), F)
    sys.path.insert(0, ROOT + "/world/src/HOUSE"); import flip; [flip.outward(ob[n]) for n in ("EXTERIOR_siding", "EXTERIOR_shingle", "EXTERIOR_conc")]        # wound inwards in the film
    gr = tree(["EXTERIOR_patio", "EXTERIOR_conc"]); moved = gone = 0                    # sand: patches of 55 grains, laid flat in the film. Every grain down onto the slab, off the edge = away
    for o in [o for o in meshes() if re.match(r"EXTERIOR_grit(\.\d+)?$", o.name)]:
        o.data = o.data.copy(); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 12, 3).copy(); M = np.array(o.matrix_world); c = v.mean(1) @ M[:3, :3].T + M[:3, 3]; low = (v @ M[:3, :3].T + M[:3, 3])[..., 2].min(1); bad = []
        for i in range(len(v)):
            h = gr.ray_cast(Vector((float(c[i, 0]), float(c[i, 1]), float(c[i, 2]) + .03)), Vector((0, 0, -1)), .06)[0]
            if h is None or h.z < c[i, 2] - .012: bad.append(i); continue
            d = h.z - low[i] - .0002
            if abs(d) > .0004: v[i, :, 2] += d / M[2, 2]; moved += 1
        me.vertices.foreach_set("co", v.reshape(-1))
        if bad: gone += len(bad); q = {k for i in bad for k in range(i * 12, i * 12 + 12)}; b = bmesh.new(); b.from_mesh(me); b.verts.ensure_lookup_table(); bmesh.ops.delete(b, geom=[b.verts[k] for k in q], context="VERTS"); b.to_mesh(me); b.free()
        me.update()
    say("grit: grains laid down", moved, "taken away beyond the edge", gone); assert moved > 1000
    laid = up = 0
    for o in [o for o in meshes() if re.match(r"EXTERIOR_(leaf|moss|twig)(\.\d+)?$", o.name)]:      # leaves, moss and twigs on the slab: each piece down until it touches. In the gutter and on the lawn: as it was
        o.data = o.data.copy(); me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3); M = np.array(o.matrix_world); w = v @ M[:3, :3].T + M[:3, 3]; l = parts(me); hit = False
        for i in range(l.max() + 1):
            k = np.nonzero(l == i)[0]
            if w[k, 2].min() > .3: continue
            g = [];
            for x in w[k[np.argsort(w[k, 2])[:40]]]:
                h = gr.ray_cast(Vector((float(x[0]), float(x[1]), float(x[2]) + .02)), Vector((0, 0, -1)), .09)[0]
                if h is not None: g.append(float(x[2]) - h.z)
            if len(g) < 3: continue
            d = min(g) + .0003
            if d > .0012: w[k, 2] -= d; laid += 1; up = max(up, d); hit = True
        if hit: Mi = np.linalg.inv(M); me.vertices.foreach_set("co", (w @ Mi[:3, :3].T + Mi[:3, 3]).astype(np.float32).ravel()); me.update()
    say("leaves, moss, twigs let down", laid, "at most by", round(up, 4))
    o = ob["EXTERIOR_grey"]; q = o.copy(); q.data = o.data.copy(); q.name = q.data.name = "EXTERIOR_jbox"; [c.objects.link(q) for c in o.users_collection]          # the aerial cable ended at a bare hole in a board: it runs into a small box now (the shape of the switch box by the air conditioner)
    b = bmesh.new(); b.from_mesh(q.data); bmesh.ops.delete(b, geom=[x for x in b.verts if not (abs(x.co.x + 4.22) < .082 and -.01 < x.co.y < .095 and 1.03 < x.co.z < 1.30)], context="VERTS"); n = len(b.faces)
    for x in b.verts: x.co = Vector(((x.co.x + 4.22) * .62 - 1.243, x.co.y * .55, (x.co.z - 1.16) * .55 + .345))
    b.to_mesh(q.data); b.free(); say("junction box, faces", n); assert n > 20
    glass(bpy.data.materials["EXTERIOR_meterglass"], "M_HouseGlass", **CLEAR); low = re.compile(r"EXTERIOR_(grit|leaf|moss|tuft|twig|weed)(\.\d+)?$")
    for o in meshes():
        m = low.match(o.name)
        if m: o["ue_join"] = "EXTERIOR_small_" + m[1]
        if m and m[1] in ("weed", "tuft", "leaf"):                              # leaf cards with an alpha picture: without this they bake as cloth, the empty part of each card black
            for k in o.data.materials:
                if k and any("alpha" in i.image.name.lower() for t in [k.node_tree] + [g.node_tree for g in k.node_tree.nodes if g.type == "GROUP" and g.node_tree] for i in t.nodes if i.type == "TEX_IMAGE" and i.image): k["ue"] = "leaf"
        if m or o.name in ("EXTERIOR_web", "EXTERIOR_litter", "EXTERIOR_cable", "EXTERIOR_jar", "EXTERIOR_dark"): nocol(o)
    mend.step()
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=f"{ROOT}/world/blend/{A}.blend", compress=True); say("saved")
