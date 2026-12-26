"""./bl.sh - ../../world/src/STREET/cars.py        raw free models -> world/src/STREET/cars.blend (meshes CAR_type_solid / CAR_type_glass): front looks to -y, real size, on the ground, no badges, no plates, no police or taxi parts
used by build.py: cars.park(...)"""
import bpy, sys, os, math, json, numpy as np; from mathutils import Matrix, Vector; from mathutils.bvhtree import BVHTree
H = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); [sys.path.insert(0, p) for p in (ROOT + "/unreal/tools", ROOT + "/world/src/SHOPS", ROOT + "/world", H)]
OV = ROOT + "/assets/other/objaverse/"; TX = ROOT + "/assets/STREET/"
S = {   # type: uid, length, turn, dropped parts, material rules (first match on "object|material"), plate heights front / rear
 "pickup90": ("6c48c94be8974dc7a5932f697c0ba68f", 4.95, 90, "Numberplate|Bullbar|rollcage", [("|body", "paint"), ("Riverside", "lens"), ("GLASS", "glass")], (.46, .62)),
 "crewcab": ("ca1962844c344c048d5dd90d5750a610", 5.15, 90, "trunk_bars|bumper_bars", [("|body_secondary_0", "black"), ("|body_secondary", "paint2"), ("|body", "paint"), ("|doorshut", "paint"), ("|plastic", "black"), ("|void", "black"), ("|chrome", "chrome"), ("krm_", "chrome"), ("headlights", "lens"), ("|glass", "glass")], (.50, .62)),
 "sedan60": ("9e8f92a215784f3d8aaaaeab1bef54c4", 4.95, 90, "rooflight|Numberplate", [("Taxi_old", "paint60"), ("LIGHT_GLASS", "lens"), ("GLASS_CLEAN", "glass")], (.40, .58)),
 "sedan80": ("9eff77e9c5974c0d91418339eedccccd", 4.85, 90, "police_pack|DECALS", [("body_body", "paint"), ("bumpers_body", "black"), ("|glass", "glass"), ("|chrome", "chrome"), ("interior", "seat")], (.42, .60)),
 "hatch": ("ebfcbe8a80464f2aa65fb19c90070647", 4.05, 0, "", [("prim_env", "paint"), ("etcwheels", "rubber"), ("FF808080__env_3", "alloy"), ("etcdiamant", "alloy"), ("trans_|B2333C33", "glass"), ("|Matte__B2", "glass"), ("jhacker", "seat"), ("interior", "seat"), ("farois__env", "clear"), ("farois", "clear"), ("stop__", "red"), ("_RR", "red"), ("_RL", "red"), ("_FL", "clear"), ("_FR", "clear"), ("AC33", "amber"), ("FFFF0000", "red"), ("|", "black")], (.36, .62)),
 "stepside": ("679354c151984747bb74310ec5af8995", 4.85, 0, "", [("|Body", "paint63"), ("|Glass", "glass"), ("|Interior", "keep")], (.44, .50)),
 "van": ("2856dd3c61f940909dced9a5c0379484", 5.45, 90, "Lightbar|Numberplate|adge|Pushbar|Roofrack|Sidestep", [("|Body", "paint"), ("SHVAN95", "lens"), ("GLASS_CLEAN", "glass")], (.50, .62)),
 "suv": ("6f2f754c78794734b794237913ba97cc", 4.58, 0, "", [("Object_3|", "paint"), ("Object_10|", "paint2"), ("Object_12|", "rubber"), ("Object_6|", "alloy"), ("Object_8|", "black"), ("Object_13|", "glass"), ("Object_14|", "red"), ("Object_11|", "seat"), ("Object_5|", "seat"), ("|", "black")], (.52, .92))}
def textures():
    """the two cars whose panel lines live in a picture: lettering and stickers painted out, colour made neutral so that Col can colour it"""
    import subprocess
    code = f'''
import sys, os, json, struct, io, numpy as np, cv2; from PIL import Image
def tex(u, k):
    b = open("{OV}" + u + ".glb", "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]; m = next(m for m in J["materials"] if m["name"].startswith(k)); im = J["images"][J["textures"][m["pbrMetallicRoughness"]["baseColorTexture"]["index"]]["source"]]; v = J["bufferViews"][im["bufferView"]]; o = v.get("byteOffset", 0); return np.array(Image.open(io.BytesIO(B[o:o + v["byteLength"]])).convert("RGB").resize((1024, 1024)))
def paint(a, rects): m = np.zeros(a.shape[:2], np.uint8); [m.__setitem__((slice(y0, y1), slice(x0, x1)), 255) for x0, y0, x1, y1 in rects]; return cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA)
a = paint(tex("{S['stepside'][0]}", "Body"), [(22, 530, 50, 645), (22, 868, 50, 1024), (52, 244, 80, 272), (450, 232, 478, 258), (72, 0, 94, 78), (494, 0, 572, 22)]).astype(float) / 255; mx, mn = a.max(2), a.min(2); sat = (mx - mn) / np.maximum(mx, .02); teal = ((sat > .22) & (a[..., 1] > a[..., 0] * 1.12) & (a[..., 2] > a[..., 0] * 1.1)); g = np.clip(a[..., 1] / .66, 0, 1.25) * .80; k = cv2.GaussianBlur(teal.astype(np.float32), (0, 0), .8)[..., None]
Image.fromarray((np.clip(a * (1 - k) + g[..., None] * k, 0, 1) * 255).astype(np.uint8)).save("{TX}car63_base.png"); Image.fromarray((np.stack([k[..., 0] * 0 + 1, .5 - .30 * k[..., 0], k[..., 0] * 0], 2) * 255).astype(np.uint8)).save("{TX}car63_orm.png"); Image.fromarray((k[..., 0] * 255).astype(np.uint8)).save("{TX}car63_mask.png")
a = tex("{S['sedan60'][0]}", "Taxi"); R = [(65, 132, 330, 158), (338, 138, 672, 158), (680, 134, 972, 154), (36, 400, 322, 422), (326, 402, 664, 424), (670, 400, 934, 424), (372, 60, 462, 126), (550, 84, 646, 126), (376, 350, 466, 386), (538, 326, 628, 392), (572, 530, 626, 558), (20, 700, 50, 764), (292, 878, 352, 918), (436, 884, 480, 904)]; a = paint(a, R).astype(float) / 255; y = np.array([.76, .55, .02]); l = a @ np.array([.4, .5, .1]); rust = np.clip((.40 - l) / .22, 0, 1); lum = np.clip(l / .60, .8, 1.12) * .80; lum = cv2.GaussianBlur(lum, (0, 0), 1.2); c = np.stack([lum] * 3, 2) * (1 - rust[..., None]) + np.array([.30, .17, .10]) * rust[..., None]
Image.fromarray((np.clip(c, 0, 1) * 255).astype(np.uint8)).save("{TX}car60_base.png"); Image.fromarray((np.clip(np.stack([lum * 0 + 1, .24 + .55 * rust + .10 * (1 - lum), lum * 0], 2), 0, 1) * 255).astype(np.uint8)).save("{TX}car60_orm.png")
'''
    subprocess.run(["C:/Python314/python.exe", "-c", code], check=True)
def materials():
    import uemat as U; f = lambda n, c, r, m=0., v=.02: U.flat("STREET_car_" + n, c, r, m, v)
    return dict(paint=f("paint", (1, 1, 1), .20), paint2=f("lower_paint", (1, 1, 1), .42), paint60=U.tile("STREET_car_paint60", files=dict(base=TX + "car60_base.png", orm=TX + "car60_orm.png"), size=1, var=.02), trim63=U.tile("STREET_car_trim63", files=dict(base=TX + "car63_base.png", orm=TX + "car63_orm.png"), size=1, var=.02), paint63=U.tile("STREET_car_paint63", files=dict(base=TX + "car63_base.png", orm=TX + "car63_orm.png"), size=1, var=.02), black=f("trim_plastic", (.035, .035, .037), .55), chrome=f("chrome", (.75, .75, .74), .14, 1.), alloy=f("alloy", (.50, .50, .50), .32, .8), rubber=f("tyre_rubber", (.028, .028, .028), .82), seat=f("seat_fabric", (.10, .095, .09), .9), red=f("red_lens", (.32, .012, .010), .10), amber=f("amber_lens", (.55, .16, .012), .10), clear=f("clear_lens", (.55, .56, .55), .08), plate=f("plate_metal", (1, 1, 1), .35), glass=U.glass("STREET_car_glass", .02))
def convert():
    import bring, bmesh; out = []
    for t, (u, L, rz, drop, rules, zp) in S.items():
        for o in list(bpy.data.objects): bpy.data.objects.remove(o)
        MT = MATS; bpy.ops.import_scene.gltf(filepath=OV + u + ".glb", merge_vertices=False); bpy.context.view_layer.update(); conv = {}; parts = {"solid": bmesh.new(), "glass": bmesh.new()}; slots = {"solid": [], "glass": []}; O = [o for o in bpy.data.objects if o.type == "MESH" and not any(d and d in o.name for d in drop.split("|"))]; P = np.concatenate([np.array([o.matrix_world @ v.co for v in o.data.vertices]) for o in O]); lo, hi = P.min(0), P.max(0); T = Matrix.Scale(L / max((hi - lo)[:2]), 4) @ Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Translation(-Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))); log = {}
        for o in O:
            me = o.data.copy(); me.transform(T @ o.matrix_world)
            if (T @ o.matrix_world).determinant() < 0: me.flip_normals()
            for x in [x.name for x in me.uv_layers][1:]: me.uv_layers.remove(me.uv_layers[x])
            if me.uv_layers: me.uv_layers[0].name = "UVMap"
            else: me.uv_layers.new(name="UVMap")
            for x in [x.name for x in me.color_attributes]: me.color_attributes.remove(me.color_attributes[x])
            idx = []
            for sl in (o.material_slots or [None]):
                m = sl.material if sl else None; nm = f"{o.name}|{m.name if m else '-'}"; r = next((k for p, k in rules if any(q in nm for q in ([p] if not p.endswith("B2333C33") else p.split("|")))), "keep")
                if r in ("keep", "lens"):
                    key = m.name if m else "-"
                    if key not in conv:
                        if r == "lens": p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); [m.node_tree.links.remove(l) for l in list(p.inputs["Alpha"].links)]; p.inputs["Alpha"].default_value = 1; p.inputs["Metallic"].default_value = 0; p.inputs["Roughness"].default_value = .09
                        q, k, _ = bring._conv(m, f"car_{t}", len(conv), 1024); q.name = "STREET_car_" + t + "_" + str(len(conv)); conv[key] = (q, "glass" if k == "glass" else "solid")
                    q, g = conv[key]
                else: q, g = MT[r], "glass" if r == "glass" else "solid"
                log[nm.split("|")[1][:18]] = r; idx.append((q, g))
            for g in {g for _, g in idx}:
                c = me.copy(); b = bmesh.new(); b.from_mesh(c); kill = [f_ for f_ in b.faces if idx[min(f_.material_index, len(idx) - 1)][1] != g]; bmesh.ops.delete(b, geom=kill, context="FACES")
                uvl = b.loops.layers.uv.active
                for f_ in b.faces:
                    q = idx[min(f_.material_index, len(idx) - 1)][0]
                    if q.name == "STREET_car_paint63":                           # bumpers, grille and wheel arches of that pickup are not body colour
                        uv = np.mean([l[uvl].uv[:] for l in f_.loops], 0) % 1; q = q if MASK[min(1023, int(uv[1] * 1024)), min(1023, int(uv[0] * 1024))] > .5 else MT["trim63"]
                    if q.name not in slots[g]: slots[g].append(q.name)
                    f_.material_index = slots[g].index(q.name)
                b.to_mesh(c); b.free(); parts[g].from_mesh(c)
        if t in ("suv", "hatch"):                                               # badges, letters and old plates are small loose pieces at the front and rear
            n = 0
            for g, b in parts.items():
                seen = set(); kill = []
                bmesh.ops.remove_doubles(b, verts=b.verts, dist=.0002)
                for f0 in b.faces:
                    if f0 in seen: continue
                    st, comp = [f0], []; seen.add(f0)
                    while st:
                        q = st.pop(); comp.append(q)
                        for v in q.verts:
                            for w in v.link_faces:
                                if w not in seen: seen.add(w); st.append(w)
                    co = np.array([v.co[:] for q in comp for v in q.verts]); a_, b_ = co.min(0), co.max(0); c = (a_ + b_) / 2; d = b_ - a_; end = L / 2 - max(abs(a_[1]), abs(b_[1])); r = c[1] > 0
                    if (abs(c[0]) < .10 and d[0] < .24 and d[2] < .20 and end < .45 and .45 < c[2] < 1.15) or (r and end < .35 and d[0] < .16 and d[2] < .09 and .5 < c[2] < 1.2 and abs(c[0]) < .7) or (g == "glass" and abs(c[0]) < .12 and .2 < d[0] < .56 and d[2] < .22 and end < .35): kill += comp; n += 1
                bmesh.ops.delete(b, geom=kill, context="FACES")
            print("BY", t, "small pieces removed", n)
        r = {}
        for g, b in parts.items():
            me = bpy.data.meshes.new(f"CAR_{t}_{g}"); b.to_mesh(me); [me.materials.append(bpy.data.materials[n]) for n in slots[g]]; r[g] = me; out.append(me)
        bv = BVHTree.FromBMesh(parts["solid"]); pl = []
        for sg, z in ((-1, zp[0]), (1, zp[1])):
            h = [bv.ray_cast(Vector((x, sg * (L / 2 + 1), z + dz)), Vector((0, -sg, 0)))[0] for x in (-.18, 0, .18) for dz in (-.05, .05)]; y = [abs(q.y) for q in h if q]; pl.append([0, sg * (max(y) + .012 if y else L / 2), z])
        r["solid"]["plates"] = json.dumps(pl); [b.free() for b in parts.values()]; print("BY", t, "tris", sum(len(p.vertices) - 2 for m in r.values() for p in m.polygons), "plates", np.round(pl, 2).tolist(), log)
    bpy.data.libraries.write(H + "/cars.blend", set(out), fake_user=True); print("BY cars written")
MATS = MASK = None
# ---------------------------------------------------------------- used by build.py
COLOURS = dict(cream=(.62, .56, .42), sage=(.22, .29, .21), navy=(.035, .055, .11), red=(.28, .035, .025), white=(.70, .70, .68), silver=(.42, .43, .43), black=(.025, .025, .028), beige=(.42, .35, .25), blue=(.10, .21, .33), green=(.04, .10, .065), brown=(.14, .08, .05), mustard=(.45, .27, .05), grey=(.16, .17, .18), teal=(.08, .26, .25))
def load():
    with bpy.data.libraries.load(H + "/cars.blend") as (a, b): b.meshes = [m for m in a.meshes if m.startswith("CAR_")]
    return {m.name: m for m in b.meshes if m}
def tinted(me, name, col, col2, seed, glass=False, dirt=1.):
    from mb import fbm, ss
    m = me.copy(); m.name = name; n = len(m.loops); vi = np.empty(n, np.int32); m.loops.foreach_get("vertex_index", vi); co = np.empty(len(m.vertices) * 3, np.float32); m.vertices.foreach_get("co", co); P = co.reshape(-1, 3)[vi].astype(float); no = np.empty(n * 3, np.float32); m.corner_normals.foreach_get("vector", no); N = no.reshape(-1, 3); mi = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("material_index", mi); lt = np.empty(len(m.polygons), np.int32); m.polygons.foreach_get("loop_total", lt); mi = np.repeat(mi, lt); C = np.ones((n, 3)); nm = [q.name.split(".")[0] for q in m.materials]
    for i, q in enumerate(nm):
        if q in ("STREET_car_paint", "STREET_car_paint60", "STREET_car_paint63"): C[mi == i] = np.array(col) * (1 if q == "STREET_car_paint" else 1.25)
        elif q == "STREET_car_lower_paint": C[mi == i] = col2
    if glass: C[:] = (.55, .62, .58)
    else:
        big = fbm(P * 2.3 + seed, 3, seed); fine = fbm(P * 11 + seed, 2, seed + 3); k = np.clip(ss(.95, .18, P[:, 2] + (big - .5) * .35) * .55 + ss(.55, .95, N[:, 2]) * .10 * fine * 2 + .05 * big, 0, .8) * dirt; pt = np.isin(mi, [i for i, q in enumerate(nm) if "paint" in q]); dust = np.array([.27, .225, .17]); C[pt] = C[pt] * (1 - k[pt, None]) + dust * k[pt, None]; C[~pt] *= 1 - .3 * k[~pt, None]
    a = m.color_attributes.new("Col", "FLOAT_COLOR", "CORNER"); a.data.foreach_set("color", np.concatenate([np.clip(C, 0, 1), np.ones((n, 1))], 1).astype(np.float32).ravel()); m.color_attributes.active_color = a; return m
def plate(MT, txt, style):
    from mb import MB; m = MB(5); bg, fg = [((.74, .73, .68), (.04, .07, .20)), ((.60, .55, .36), (.05, .05, .05)), ((.70, .73, .70), (.05, .17, .10))][style]; m.bx(-.152, .152, -.004, .004, -.076, .076, "plate", bg, .002); m.boxes([(-.146, .146, -.0052, -.004, z, z + .003) for z in (-.071, .068)], "plate", fg, 0); [m.lathe([(0, 0), (.006, 0), (.004, .003), (0, .003)], "chrome", (.5, .5, .5), 8, x, -.004, .058, axis="-y") for x in (-.09, .09)]; m.txt = (txt, fg); return m
def letters(m, text, tx, fg):
    """pressed letters: 1 mm high, always 24 cm wide and 55 mm tall, so they stay inside the edge of the plate"""
    from mb import MB; t = MB(1); text(t, [(np.eye(4), tx, 0, 0, 0, .050, fg)]); P = np.concatenate([e[0] for e in t.t]); a, b = P.reshape(-1, 3).min(0), P.reshape(-1, 3).max(0); P = (P - (a + b) / 2) * np.array([.240, .0016, .055]) / (b - a) + [0, -.0044, -.004]; fn = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); o = np.cross(*[(lambda Q: (Q[:, 1] - Q[:, 0], Q[:, 2] - Q[:, 0]))(np.concatenate([e[0] for e in t.t]))][0]); m.quads(P, "plate", fg, out=np.where((fn * o).sum(1, keepdims=True) < 0, -fn, fn))
# where they stand: lot (its drive) or road, type, colour, nose to the street?, distance from the garage end / position along the road
DRIVE = [("N1", "sedan60", "cream", 0, 2.4), ("N3", "stepside", "teal", 0, 3.4), ("N5", "suv", "navy", 0, 2.2), ("N6", "pickup90", "red", 1, 3.0), ("N8", "hatch", "blue", 0, 4.4), ("N9", "sedan80", "brown", 0, 3.2), ("N10", "suv", "silver", 0, -4.0), ("N12", "crewcab", "grey", 1, 2.0), ("N13", "stepside", "cream", 0, 5.2), ("S2", "sedan80", "sage", 0, 3.1), ("S3", "hatch", "red", 0, -3.4), ("S4", "crewcab", "green", 0, 3.0), ("S5", "sedan60", "sage", 1, 1.8),
         ("S6", "suv", "beige", 0, 2.0), ("S8", "hatch", "white", 1, 3.0), ("S9", "pickup90", "navy", 0, -3.6), ("S11", "sedan80", "navy", 0, 4.0), ("S12", "suv", "red", 0, -4.2), ("S13", "sedan60", "blue", 0, 3.6), ("E1", "crewcab", "beige", 0, 3.0), ("E2", "hatch", "mustard", 0, 4.6), ("E3", "sedan80", "cream", 0, 3.4), ("E4", "sedan60", "black", 0, 4.6), ("E5", "suv", "green", 0, 3.2), ("E6", "stepside", "sage", 0, 4.0), ("K1", "pickup90", "white", 0, 2.8), ("K2", "hatch", "silver", 1, 3.2), ("X1", "sedan80", "grey", 0, 3.), ("D0", "suv", "white", 0, 0.), ("D2", "hatch", "navy", 0, 0.), ("D4", "sedan80", "red", 0, 0.), ("D6", "crewcab", "white", 0, 0.)]
KERB = [("home_street", -1, 27.5, "hatch", "teal"), ("home_street", 1, 66.0, "sedan80", "white"), ("home_street", -1, 114.5, "van", "white"), ("home_street", 1, 141.5, "pickup90", "beige"), ("home_street", -1, -60.0, "suv", "black"), ("home_street", -1, 182.5, "sedan60", "red"), ("mill_road", 1, 118., "hatch", "grey"), ("mill_road", 1, 159., "sedan80", "blue"), ("mill_road", 1, 176., "van", "sage"), ("side_street", 1, 30., "sedan80", "mustard")]
def pose(x, y, a, dz):
    """stand on four wheels: a = direction of the nose (local -y)"""
    import plan; c, s = math.cos(a), math.sin(a); W = [(px, py, float(plan.z(x + c * px - s * py, y + s * px + c * py))) for px in (-.72, .72) for py in (-1.35, 1.35)]; A_ = np.array([[p[0], p[1], 1] for p in W]); k = np.linalg.lstsq(A_, np.array([p[2] for p in W]), rcond=None)[0]; r = max(p[2] - (k[0] * p[0] + k[1] * p[1] + k[2]) for p in W); u = np.array([-k[0], -k[1], 1]); u /= np.linalg.norm(u); f = np.array([0, 1, 0]) - u * u[1]; f /= np.linalg.norm(f); M = np.eye(4); M[:3, 0], M[:3, 1], M[:3, 2] = np.cross(f, u), f, u; T = np.eye(4); T[:3, 3] = (x, y, k[2] + dz); R = np.eye(4); R[:2, :2] = [[c, -s], [s, c]]; return T @ R @ M
def park(MT, put, text, ids):
    import lots, plan, random; MT = dict(MT, **{k: bpy.data.materials.get("STREET_car_" + n) for k, n in (("plate", "plate_metal"), ("chrome", "chrome"))}); CM = load(); MT["plate"] = bpy.data.materials.get("STREET_car_plate_metal") or materials()["plate"]; MT["chrome"] = MT["chrome"] or bpy.data.materials["STREET_car_chrome"]; r = random.Random(12); P = []
    for id, t, c, nose, y in DRIVE:
        l = lots.L[id]; x, w, reach, sf = l["drive"]; X, Y = lots.world(l, x + (r.uniform(-.12, .12)) + (1.25 * (1 if r.random() < .5 else -1) if w > 5 else 0), y - (0 if y > 0 else .3)); P.append((id, t, c, float(X), float(Y), math.radians(l["rz"]) + (0 if nose else math.pi) + r.uniform(-.02, .02), .02 if sf != "strips" else .025))
    for road, sd, s, t, c in KERB:
        k = plan.edge(road)["kerb"] - 1.12
        if road == "home_street": X, Y = s, plan.ROADS[road]["line"][1][1] + sd * k; a = math.pi / 2 if sd < 0 else -math.pi / 2
        else: X, Y, h = plan.at(road, s, sd * k); a = h + math.pi / 2 if sd < 0 else h - math.pi / 2
        P.append((f"kerb{len(P)}", t, c, float(X), float(Y), a + r.uniform(-.015, .015), .02))
    from mb import trans, rotz; n = 0
    for i, (id, t, c, X, Y, a, dz) in enumerate(P):
        if ids and id not in ids: continue
        M = pose(X, Y, a, dz); c2 = COLOURS[c] if t == "crewcab" and i % 2 else (.16, .16, .165) if t in ("suv", "crewcab") else COLOURS[c]
        for g in ("solid", "glass"):
            k = f"CAR_{t}_{g}"
            if k in CM: me = tinted(CM[k], f"STREET_car_{id}_{g}", COLOURS[c], c2, i, g == "glass", r.uniform(.6, 1.5)); put(f"STREET_car_{id}_{g}", me, M, ue_col=1 if g == "solid" else 0); n += sum(len(p.vertices) - 2 for p in me.polygons)
        L_ = "BCDFGHJKLMNPRSTVWXZ"; tx = "".join(r.choice(L_) for _ in range(3)) + " " + "".join(r.choice("0123456789") for _ in range(4)); st = r.choice((0, 0, 0, 2, 1))
        for j, (px, py, pz) in enumerate(json.loads(CM[f"CAR_{t}_solid"]["plates"])):
            m = plate(MT, tx, st); letters(m, text, tx, m.txt[1]); put(f"STREET_plate_{id}_{j}", m.mesh(f"plate_{id}_{j}", MT), M @ trans(px, py, pz) @ rotz(0 if py < 0 else math.pi), ue_col=0, solo=1)
    # Main Street and the car parks: the same bodies again, 250 m away from their twins, with other plates
    if not ids:
        B = [(b["x"], b["y"], b["heading"] + math.pi / 2) for b in json.load(open(ROOT + "/world/bays.json"))]; q = random.Random(12); B = [b for i, b in enumerate(B) if q.random() < .46]
        f = ROOT + "/world/src/TOWN/carspots.json"; B += [(b["x"], b["y"], math.radians(b["rz"])) for b in json.load(open(f)) if q.random() < .7] if os.path.exists(f) else []; pool = [p for p in P if p[0][0] in "NSDE"]; last = []
        for i, (X, Y, a) in enumerate(B):
            id, t, c = q.choice([p for p in pool if (p[1], p[2]) not in last[-7:] and p[1] not in [v[0] for v in last[-1:]]])[:3]; last.append((t, c)); M = pose(X, Y, a + q.uniform(-.02, .02), .0)
            for g in ("solid", "glass"):
                o = bpy.data.objects.get(f"STREET_car_{id}_{g}")
                if o: put(f"STREET_car_town{i}_{g}", o.data, M, ue_col=1 if g == "solid" else 0)
            tx = "".join(q.choice("BCDFGHJKLMNPRSTVWXZ") for _ in range(3)) + " " + "".join(q.choice("0123456789") for _ in range(4)); m = plate(MT, tx, i % 3); letters(m, text, tx, m.txt[1]); me = m.mesh(f"plate_town{i}", MT)
            for j, (px, py, pz) in enumerate(json.loads(CM[f"CAR_{t}_solid"]["plates"])): put(f"STREET_plate_town{i}_{j}", me, M @ trans(px, py, pz) @ rotz(0 if py < 0 else math.pi), ue_col=0)
        print("BY town cars", len(B))
    return len(P), n
NOBRAND = dict(sedan60=[((0, -2.368, .947), (.16, .034, .058)), ((0, 2.202, .98), (.16, .04, .056))], suv=[((0, -2.287, .545), (.36, .012, .175)), ((0, 2.184, .938), (.36, .032, .175)), ((.514, 2.133, .79), (.216, .070, .036))])
def clean():
    """takes brand marks out of cars.blend: every face that lies completely inside one of these boxes (middle, size)"""
    import bmesh
    for t, B in NOBRAND.items():
        me = bpy.data.meshes[f"CAR_{t}_solid"]; b = bmesh.new(); b.from_mesh(me); n = 0
        for c, d in B:
            c, d = np.array(c), np.array(d) / 2; k = [f for f in b.faces if all((np.abs(np.array(v.co) - c) <= d).all() for v in f.verts)]; n += len(k); bmesh.ops.delete(b, geom=k, context="FACES")
        b.to_mesh(me); b.free(); print("BY clean", t, "faces out", n)
    p = json.loads(bpy.data.meshes["CAR_suv_solid"]["plates"]); p[0][2], p[1][2] = .545, .938; bpy.data.meshes["CAR_suv_solid"]["plates"] = json.dumps(p)
if __name__ == "__main__" and "clean" in sys.argv:
    bpy.ops.wm.open_mainfile(filepath=H + "/cars.blend"); clean(); bpy.ops.wm.save_mainfile(compress=False)
elif __name__ == "__main__":
    bpy.ops.wm.read_factory_settings(use_empty=True); textures(); MATS = materials(); im = bpy.data.images.load(TX + 'car63_mask.png'); im.colorspace_settings.name = 'Non-Color'; MASK = np.array(im.pixels[:]).reshape(1024, 1024, 4)[..., 0]; convert()
