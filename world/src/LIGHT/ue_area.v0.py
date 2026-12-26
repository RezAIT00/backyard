"""Turns export/AREA.{json,bin} into /Game/AREA/* and the sublevel /Game/Maps/AREA, then adds that level to /Game/Maps/Main.
UnrealEditor-Cmd.exe Backyard.uproject -run=pythonscript -script="ue_area.py AREA [only=WILDCARD]" """
import sys, os, json, math, unreal as U
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); import ue_materials as M; EA = U.EditorAssetLibrary; ME = U.MaterialEditingLibrary
a = [x for x in sys.argv[1:] if "=" not in x]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x); EXP = os.path.join(os.path.dirname(T), "export").replace("\\", "/")
if not EA.does_asset_exist("/Game/Core/M_Tile") or "mats" in kv: M.default_orm(); M.make()
def clean(s): return "".join(c if c.isalnum() or c == "_" else "_" for c in s)
def mi(area, name, parent):
    q = f"/Game/{area}/Materials/{name}"; m = EA.load_asset(q) if EA.does_asset_exist(q) else M.AT.create_asset(name, f"/Game/{area}/Materials", U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m, EA.load_asset(parent if parent.startswith("/") else "/Game/Core/" + parent)); return m
def options(x, o):
    """custom properties on the Blender object: ue_col=0 no collision (1 = collision for instances too), ue_move=1 movable, ue_tags="door,x" actor tags, ue_pivot=(x,y,z) film metres (origin of the mesh, for things that turn), ue_shadow=0"""
    if not o: return
    C = x.root_component if isinstance(x.root_component, U.PrimitiveComponent) else x.get_component_by_class(U.PrimitiveComponent)
    if "col" in o: C.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS if o["col"] else U.CollisionEnabled.NO_COLLISION); C.set_collision_profile_name("BlockAll" if o["col"] else "NoCollision")
    if o.get("move"): C.set_mobility(U.ComponentMobility.MOVABLE)
    if o.get("hidden"): x.set_actor_hidden_in_game(True)          # ue_hidden=1: collision only, never drawn in the game
    if "shadow" in o: C.set_editor_property("cast_shadow", bool(o["shadow"]))
    if o.get("tags"): x.tags = ["by"] + [t.strip() for t in o["tags"].split(",")]
def extra(m, L):
    """own master material: m["tile"] / m["own"] JSON may hold tex={param: file}, num={param: x}, vec={param: [r,g,b,a]}. Texture role by param name: n* = normal, orm* = masks, h* = linear, else colour"""
    for p, f in L.get("tex", {}).items():
        t = M.texture(f, "/Game/Shared/Textures", "n" if p[0] == "n" else "orm" if p.startswith("orm") else "h" if p[0] == "h" else "base")
        if t: ME.set_material_instance_texture_parameter_value(m, p, t)
    for p, v in L.get("num", {}).items(): ME.set_material_instance_scalar_parameter_value(m, p, float(v))
    for p, v in L.get("vec", {}).items(): ME.set_material_instance_vector_parameter_value(m, p, U.LinearColor(*(list(v) + [1])[:4]))
def lamps(A, AS):
    """world/lights/AREA.json {"lights":[{type point|spot|rect, pos, dir, lumens, kelvin, reach, radius, cone, size, shadow, boost}]} film metres. Real lumens become film light: the film's sun is 60, a real one 100 000 lux"""
    f = os.path.join(os.path.dirname(os.path.dirname(T)), "world", "lights", A + ".json"); c = 0
    if not os.path.exists(f): return 0
    for i, L in enumerate(json.load(open(f))["lights"]):
        k = L.get("type", "spot" if L.get("cone") else "point"); d = L.get("dir", L.get("fwd", [0, 0, -1])); p = L["pos"]; lm = L.get("lumens", 800) * 6e-4 * L.get("boost", 1); cone = L.get("cone", 70)
        x = AS.spawn_actor_from_class(dict(point=U.PointLight, spot=U.SpotLight, rect=U.RectLight)[k], U.Vector(p[0] * 100, -p[1] * 100, p[2] * 100), U.MathLibrary.make_rot_from_x(U.Vector(d[0], -d[1], d[2]))); q = x.light_component; x.tags = ["by", "lamp"]; x.set_folder_path(A); x.set_actor_label(f"{A}_lamp_{i}")
        cd = lm / (4 * math.pi) if k == "point" else lm / math.pi if k == "rect" else lm / (2 * math.pi * (1 - math.cos(math.radians(cone / 2))))
        for a, v in dict(intensity_units=U.LightUnits.CANDELAS, intensity=cd, use_temperature=True, temperature=L.get("kelvin", 3000), attenuation_radius=L.get("reach", L.get("radius_m", 6)) * 100, cast_shadows=bool(L.get("shadow", False)), max_draw_distance=L.get("far", 90) * 100, max_distance_fade_range=1500, volumetric_scattering_intensity=0).items(): q.set_editor_property(a, v)
        if k == "rect": q.set_editor_property("source_width", L.get("size", [.3, .3])[0] * 100); q.set_editor_property("source_height", L.get("size", [.3, .3])[1] * 100)
        else: q.set_editor_property("source_radius", L.get("radius", .04) * 100)
        if k == "spot": q.set_editor_property("outer_cone_angle", cone / 2); q.set_editor_property("inner_cone_angle", cone / 2 * .6)
        q.set_mobility(U.ComponentMobility.MOVABLE); c += 1
    return c
def changed(A, J, mats):
    """ue_area.py AREA inc=1: builds only meshes whose data, slots or options differ from the last inc=1 import (export/AREA.done). Everything is still placed again"""
    import hashlib; f = f"{EXP}/{A}.done"; old = json.load(open(f)) if os.path.exists(f) else {}; R = sorted(J["meshes"], key=lambda r: r["off"]); new = {}; todo = []; end = os.path.getsize(f"{EXP}/{A}.bin")
    with open(f"{EXP}/{A}.bin", "rb") as b:
        for r, q in zip(R, R[1:] + [None]):
            b.seek(r["off"]); h = hashlib.md5(b.read((q["off"] if q else end) - r["off"])); h.update(json.dumps({k: v for k, v in r.items() if k not in ("off", "at")}, sort_keys=True).encode()); nm = r["name"].replace(".", "_").replace(" ", "_"); new[nm] = h.hexdigest()
            if old.get(nm) != new[nm] or not EA.does_asset_exist(f"/Game/{A}/Meshes/{nm}"): todo.append(r)
    D = f"{A}_inc"; json.dump(dict(J, meshes=todo), open(f"{EXP}/{D}.json", "w")); g = f"{EXP}/{D}.bin"
    if os.path.exists(g): os.remove(g)
    import time; t_ = time.time(); os.link(f"{EXP}/{A}.bin", g); n = U.ByImport.build_meshes(EXP, D, f"/Game/{A}/Meshes", mats, "") if todo else 0; os.remove(g); U.log(f"BY {A} changed {len(todo)} of {len(R)}")
    for r in todo:                                                         # a file locked by a running game was not saved: only those meshes are done again next time (the count n does not show it)
        nm = r["name"].replace(".", "_").replace(" ", "_"); u = U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()) + f"{A}/Meshes/{nm}.uasset"
        if not os.path.exists(u) or os.path.getmtime(u) < t_ - 2: new.pop(nm, None); U.log(f"BY {A} not saved, again next time: {nm}")
    json.dump(new, open(f, "w"))
    return n
def area(A):
    J = json.load(open(f"{EXP}/{A}.json")); mats = {}; tx = f"/Game/{A}/Textures"
    for r in J["meshes"]:
        for kind, name in r["slots"]:
            k = f"{kind}|{name}"
            if k in mats: continue
            if kind in ("atlas", "atlascloth"):
                m = mi(A, "MI_" + clean(name) + ("_cloth" if kind == "atlascloth" else ""), "M_AtlasCloth" if kind == "atlascloth" else "M_Atlas")
                for p in ("base", "orm", "n"):
                    f = f"{EXP}/tex/{name}_{p}.png"; t = M.texture(f, tx, p) if os.path.exists(f) else None
                    if t: ME.set_material_instance_texture_parameter_value(m, p, t)
            elif kind == "leaf":
                L = J["leaf"][name]; m = mi(A, "MI_" + clean(name), "M_Leaf"); n = max(L.get("n", 1), 1)
                for role in ("col", "alpha"):
                    f = L["tex"].get(role); t = M.texture(f, tx, "col") if f and os.path.exists(f) else None
                    if t: ME.set_material_instance_texture_parameter_value(m, role, t)
                ME.set_material_instance_vector_parameter_value(m, "mean", U.LinearColor(*L.get("mean_col", [1, 1, 1]), 1)); ME.set_material_instance_vector_parameter_value(m, "trans", U.LinearColor(*[x / n for x in L.get("st", [0, 0, 0])], 1)); ME.set_material_instance_scalar_parameter_value(m, "rough", L.get("sr", .55 * n) / n)
            elif kind == "glass":
                L = J["glass"].get(name, {}); m = mi(A, "MI_" + clean(name), L.get("parent", "M_Glass")); extra(m, L); ME.set_material_instance_scalar_parameter_value(m, "rough", max(.01, L.get("rough", .02)))
            elif kind == "tile":
                L = J["tile"][name]; m = mi(A, "MI_" + clean(name), L.get("parent", "M_Tile")); extra(m, L)
                for p in ("base", "orm", "n"):
                    f = L.get(p); t = M.texture(f, "/Game/Shared/Textures", p) if f else None
                    if t: ME.set_material_instance_texture_parameter_value(m, p, t)
                for p in ("tile", "rough_mul", "rough_add", "metal", "bump", "var", "var_size"):
                    if p in L: ME.set_material_instance_scalar_parameter_value(m, p, L[p])
                if "tint" in L: ME.set_material_instance_vector_parameter_value(m, "tint", U.LinearColor(*L["tint"][:3], 1))
            else: m = EA.load_asset("/Game/Core/M_VC")
            X = J.get("mat", {}).get(name) if isinstance(m, U.MaterialInstanceConstant) else None
            if X:                                                               # material brings its own master and values (ue_mat in Blender)
                if X.get("parent") and EA.does_asset_exist(X["parent"]): ME.set_material_instance_parent(m, EA.load_asset(X["parent"]))
                for p, v in X.get("s", {}).items(): ME.set_material_instance_scalar_parameter_value(m, p, v)
                for p, v in X.get("v", {}).items(): ME.set_material_instance_vector_parameter_value(m, p, U.LinearColor(*v[:3], v[3] if len(v) > 3 else 1))
                for p, (f, role) in X.get("t", {}).items():
                    t = M.texture(f, tx, role)
                    if t: ME.set_material_instance_texture_parameter_value(m, p, t)
            if isinstance(m, U.MaterialInstanceConstant): ME.update_material_instance(m); EA.save_asset(m.get_path_name().split(".")[0], False)
            mats[k] = m
    n = changed(A, J, mats) if "inc" in kv else U.ByImport.build_meshes(EXP, A, f"/Game/{A}/Meshes", mats, kv.get("only", "")); U.log(f"BY {A} meshes {n} materials {len(mats)}"); U.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([f"/Game/{A}"], True)
    LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); lv = f"/Game/Maps/{A}"
    if EA.does_asset_exist(lv): LS.load_level(lv); AS.destroy_actors([x for x in AS.get_all_level_actors() if "by" in [str(t) for t in x.tags]])
    else: LS.new_level(lv, False)
    W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); c = 0
    for r in J["meshes"]:
        nm = r["name"].replace(".", "_").replace(" ", "_"); me = U.load_object(None, f"/Game/{A}/Meshes/{nm}.{nm}")      # not EA.load_asset: the asset registry does not know meshes that are new since the start
        if me is None: continue
        if "at" in r: x = U.ByImport.place_mesh(W, me, U.Vector(*r["at"]), U.Rotator(0, 0, 0), U.Vector(1, 1, 1), nm, False)
        else: x = U.ByImport.place_instances(W, me, EXP, r["name"], r.get("ncust", 0), False, 0)
        if x: x.tags = ["by"]; x.set_folder_path(A); c += 1; options(x, r.get("opt"))
    n = lamps(A, AS); LS.save_current_level(); U.log(f"BY {A} actors {c} lamps {n}")
for A in a: area(A)
