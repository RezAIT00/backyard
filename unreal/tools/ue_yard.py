"""Puts my own exports into Unreal with my own materials: ue_yard.py AREA[+AREA2...] [only=WILDCARD] [mesh=0]    AREA+AREA2 share one level /Game/Maps/AREA
export/AREA.json slots [kind, name] -> material by MAT below."""
import sys, os, json, time; T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
import unreal as U, ue_yard_materials as YM
EA = U.EditorAssetLibrary; EXP = os.path.join(os.path.dirname(T), "export").replace("\\", "/"); AR = lambda x: ":" in x.split("=")[0]; a = [x for x in sys.argv[1:] if "=" not in x or AR(x)]; kv = dict(x.split("=", 1) for x in sys.argv[1:] if "=" in x and not AR(x))      # @YARD:only=YARD_shed_*,mats=0 = options for one area alone
SH = U.ShadowCacheInvalidationBehavior
def comp(kind, C, name):
    """what each kind of thing costs: wind only near the camera, no ray tracing for grass, shadows cached"""
    s = lambda k, v: C.set_editor_property(k, v)
    if kind == "blade": s("world_position_offset_disable_distance", 1500); s("shadow_cache_invalidation_behavior", SH.RIGID); s("visible_in_ray_tracing", False); s("affect_distance_field_lighting", False); s("affect_dynamic_indirect_lighting", False)
    if kind == "ms": s("world_position_offset_disable_distance", 1500); s("shadow_cache_invalidation_behavior", SH.RIGID); s("visible_in_ray_tracing", False); s("affect_distance_field_lighting", False)
    if kind in ("soilbit", "chip", "mulch"): s("visible_in_ray_tracing", False); s("affect_distance_field_lighting", False)
    # every third maple piece stays out of the ray tracing world: leaves count as closed there, all of them made the crown .7 x too dark, none 1.6 x too light
    if kind == "bark": C.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)      # the invisible TREES_maple_trunk stops people
    if kind == "leaf": s("world_position_offset_disable_distance", 4500); s("shadow_cache_invalidation_behavior", SH.ALWAYS if "TREES_" in name and "fallen" not in name else SH.RIGID); s("visible_in_ray_tracing", name.startswith("TREES_") and "fallen" not in name and not (name.startswith(("TREES_mshoot", "TREES_mleaf")) and name[-2:].isdigit() and int(name[-2:]) % 3 == 2)); s("affect_distance_field_lighting", False)
    if kind == "wood": s("world_position_offset_disable_distance", 4500); C.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS)
    if name.startswith("LIFE_"):
        s("shadow_cache_invalidation_behavior", SH.ALWAYS); s("visible_in_ray_tracing", False); s("affect_distance_field_lighting", False); s("bounds_scale", dict(LIFE_bee=90., LIFE_hoverfly=60., LIFE_white=300., LIFE_crow=500., LIFE_gnat=400., LIFE_seed=900.).get(name, 60. if "fall" in name else 1.)); s("cast_shadow", any(k in name for k in ("finch", "fall", "white"))); s("world_position_offset_disable_distance", 0)
        if name in ("LIFE_bee", "LIFE_hoverfly", "LIFE_gnat"): C.set_cull_distances(1200, 1500)
    if name == "LAWN_walk" or name.endswith("_trunk"): s("visible", False); s("hidden_in_game", True); s("cast_shadow", False); C.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS)
    if name == "LAWN_soil": C.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
def extra_uv(A, name, f):
    """uv sets 1..3 from a side file (float32 u,v,u,v,u,v per triangle corner), until ByImport reads nuv itself"""
    import array; a = array.array("f"); a.fromfile(open(f, "rb"), os.path.getsize(f) // 4); m = EA.load_asset(f"/Game/{A}/Meshes/{name}"); d = m.get_static_mesh_description(0); t = time.time(); n = len(a) // 6
    for i in range(n):
        v = U.VertexInstanceID(i)
        for k in range(3): d.set_vertex_instance_uv(v, U.Vector2D(a[i * 6 + k * 2], a[i * 6 + k * 2 + 1]), k + 1)
    m.build_from_static_mesh_descriptions([d], False, False); EA.save_loaded_asset(m, False); U.log(f"BY uv sets {name} corners {n} channels {m.get_num_uv_channels(0)} {time.time()-t:.0f}s")
def fresh(lv):
    """an empty, new level lv, open and current. Raises instead of going on in another level"""
    LS = U.get_editor_subsystem(U.LevelEditorSubsystem); UE = U.get_editor_subsystem(U.UnrealEditorSubsystem); f = os.path.join(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()), "Maps", lv.split("/")[-1] + ".umap"); now = lambda: UE.get_editor_world().get_path_name().split(".")[0]
    if os.path.exists(f):
        LS.load_level("/Game/Maps/Test_empty")
        if now() != "/Game/Maps/Test_empty": raise RuntimeError("could not leave the open level")
        ok = EA.delete_asset(lv) if EA.does_asset_exist(lv) else False; U.log(f"BY old {lv} deleted {ok}, file there {os.path.exists(f)}")
        if os.path.exists(f): os.remove(f)
        U.AssetRegistryHelpers.get_asset_registry().scan_modified_asset_files([f])
    LS.new_level(lv, False)
    if now() != lv: raise RuntimeError(f"no new level {lv}, open is {now()}: nothing placed, nothing saved")
def level(areas):
    L = areas[0]; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); lv = f"/Game/Maps/{'Test_' if 'test' in kv else ''}{L}"; J = {A: json.load(open(f"{EXP}/{A}.json")) for A in areas}
    if "LIFE" in areas and kv.get("mats", "1") == "1": YM.life()
    for k in {q[0] for A in areas for r in J[A]["meshes"] for q in r["slots"]}:
        if k in YM.ALL and (kv.get("mats", "1") == "1" or not all(EA.does_asset_exist(YM.material(*q)) for A in areas for r in J[A]["meshes"] for q in r["slots"] if q[0] == k)): YM.ALL[k]()
    if kv.get("mesh", "1") == "1":
        for A in areas:
            t = time.time(); m = {f"{k}|{n}": EA.load_asset(YM.material(k, n)) for r in J[A]["meshes"] for k, n in r["slots"]}; n = U.ByImport.build_meshes(EXP, A, f"/Game/{A}/Meshes", m, kv.get("only", "")); U.log(f"BY {A} meshes {n} {time.time()-t:.0f}s")
            for r in J[A]["meshes"]:
                f = f"{EXP}/{r['name']}.uvx"
                if os.path.exists(f) and "nuv" not in r: extra_uv(A, r["name"], f)
    U.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([f"/Game/{A}" for A in areas], True)
    fresh(lv)          # always an empty level of its own: actors once went into the level of the job before (08:14, a second lawn inside TREES)
    W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); c = 0
    for A in areas:
        for r in J[A]["meshes"]:
            q = f"/Game/{A}/Meshes/{r['name']}"; me = EA.load_asset(q) if EA.does_asset_exist(q) else U.load_object(None, f"{q}.{r['name']}"); kind = r["slots"][0][0]
            if me is None: U.log_error("BY missing " + r["name"]); continue
            x = U.ByImport.place_mesh(W, me, U.Vector(*r["at"]), U.Rotator(0, 0, 0), U.Vector(1, 1, 1), r["name"], False) if "at" in r else U.ByImport.place_instances(W, me, EXP, r["name"], r.get("ncust", 0), False, 0)
            if x: x.tags = ["by"]; x.set_folder_path(A); c += 1; [comp(kind, C, r["name"]) for C in x.get_components_by_class(U.StaticMeshComponent)]
    for n in kv.get("test", "").split(","):      # test=LIGHT,YARD,PLANTS: a map of its own (Test_AREA) for comparing import settings, with these levels around it
        if n: U.EditorLevelUtils.add_level_to_world(W, "/Game/Maps/" + n, U.LevelStreamingAlwaysLoaded)
    LS.save_all_dirty_levels() if "test" in kv else LS.save_current_level(); U.log(f"BY level {L} actors {c}")          # adding a level makes that one the current level
SOFT = "leaves twigs towel tshirt sock pegs wash_line wash_hook hose string_ mat_ glass mug tea butts gloves ashtray padlock boot_ bath_water strap tennis_ball coupling".split()
def film(A):
    """a baked area of the film through the common importer, then my own touches: moving plants and washing, light on the frame time"""
    keep = sys.argv; sys.argv = ["ue_area.py"]; import ue_area as UA; sys.argv = keep; J = json.load(open(f"{EXP}/{A}.json"))
    if A == "YARD" and any(r["name"] == "YARD_gap_left" for r in J["meshes"]): J["meshes"] = [r for r in J["meshes"] if r["name"] != "YARD_gap_left"]; json.dump(J, open(f"{EXP}/{A}.json", "w"))     # YARDGATE has the same fence with a gate
    # nobody bumps into leaves, washing, hoses or litter. It has to be in the mesh: a placed mesh actor takes the mesh's own collision again when the level loads
    if A == "PLANTS": soft = [r for r in J["meshes"] if any(q[0] == "leaf" for q in r["slots"]) or any(k in r["name"] for k in ("_chips", "_leaf", "_label", "_trowel"))]
    else: soft = [r for r in J["meshes"] if any(k in r["name"] for k in SOFT)] if A == "YARD" else []
    for r in soft: r.setdefault("opt", {})["col"] = 0
    if soft: json.dump(J, open(f"{EXP}/{A}.json", "w")); U.log(f"BY {A} without collision {len(soft)} of {len(J['meshes'])}")
    if A == "PLANTS" and not EA.does_asset_exist("/Game/YARD/M_YardPlank"): YM.plank()      # over.json hangs it on the raised bed
    UA.kv.pop("only", None); UA.kv.update({k: v for k, v in kv.items() if k == "only"})      # @PLANTS:only=PLANTS_pot_* builds only those meshes, everything is placed again
    UA.area(A); AS = U.get_editor_subsystem(U.EditorActorSubsystem); LS = U.get_editor_subsystem(U.LevelEditorSubsystem); ME = U.MaterialEditingLibrary; n = 0
    if A in ("PLANTS", "YARD"): [YM.ALL[k]() for k in ("plants", "washing") if kv.get("mats", "1") == "1" or not EA.does_asset_exist("/Game/YARD/M_Washing")]
    for q in EA.list_assets(f"/Game/{A}/Materials", False):
        m = EA.load_asset(q.split(".")[0]); p = m.get_editor_property("parent").get_name().replace("M_PlantLeafCut", "M_Leaf").replace("M_PlantLeaf", "M_Leaf") if isinstance(m, U.MaterialInstanceConstant) else ""; own = {"M_Leaf": "M_PlantLeaf"} if A == "PLANTS" else {"M_AtlasCloth": "M_Washing"} if A == "YARD" else {}
        if p == "M_Leaf" and A == "PLANTS" and any("MI_" + UA.clean(k) == m.get_name() and "alpha" in v["tex"] for k, v in J["leaf"].items()): own = {"M_Leaf": "M_PlantLeafCut"}
        if p in own: ME.set_material_instance_parent(m, EA.load_asset("/Game/YARD/" + own[p])); ME.update_material_instance(m); EA.save_asset(q.split(".")[0], False); n += 1
    if A == "PLANTS":
        st = EA.load_asset("/Game/YARD/M_PlantStem"); R = {r["name"].replace(".", "_").replace(" ", "_"): r for r in J["meshes"]}
        for x in AS.get_all_level_actors():
            r = R.get(x.get_actor_label())
            if not r: continue
            for C in x.get_components_by_class(U.StaticMeshComponent):
                k = [q[0] for q in r["slots"]]
                if "leaf" in k:
                    [C.set_material(i, st) for i, q in enumerate(k) if q == "vc"]; C.set_editor_property("world_position_offset_disable_distance", 2500); C.set_editor_property("shadow_cache_invalidation_behavior", SH.RIGID); C.set_editor_property("visible_in_ray_tracing", max(r["size"]) > .8)
                if r["size"][0] < .3 and r["size"][1] < .3 and r["size"][2] < .25: C.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
    if A == "YARD": YM.bath(); YM.shedglass(); q = os.path.dirname(os.path.dirname(T)) + "/world/src/YARD/late_names.txt"; mm = open(q).read().split() if os.path.exists(q) else []; mm and os.remove(q); [YM.ALL[k]() for k in mm if k in YM.ALL]
    LS.save_current_level(); U.log(f"BY film area {A}, {n} materials now mine")
def free(names, sec):
    """a game that another agent runs holds its .uasset files open and nothing can be saved over them: wait for a quiet moment BEFORE loading anything here"""
    C = U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()); t = time.time()
    fs = [os.path.join(d, f) for A in names for d, _, q in os.walk(os.path.join(C, A)) for f in q if f.endswith(".uasset")] + [f"{C}/Maps/{A}.umap" for A in names if os.path.exists(f"{C}/Maps/{A}.umap")]
    while True:
        bad = []
        for f in fs:
            try: open(f, "r+b").close()
            except OSError: bad.append(os.path.basename(f))
            if len(bad) > 2: break
        if not bad or time.time() - t > sec: break
        time.sleep(3)
    U.log(f"BY files {len(fs)} waited {time.time()-t:.0f}s {'STILL OPEN ' + str(bad) if bad else 'all free'}")
if a: free(["YARD"], float(kv.get("wait", 120)))
def touch(A):
    """only the component settings of a film area again, nothing imported: bushes in the ray tracing world"""
    LS = U.get_editor_subsystem(U.LevelEditorSubsystem); LS.load_level("/Game/Maps/" + A); R = {r["name"].replace(".", "_").replace(" ", "_"): r for r in json.load(open(f"{EXP}/{A}.json"))["meshes"]}; n = 0
    for x in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        r = R.get(x.get_actor_label())
        if r and any(q[0] == "leaf" for q in r["slots"]):
            for C in x.get_components_by_class(U.StaticMeshComponent): v = max(r["size"]) > .8; C.modify(); C.set_editor_property("visible_in_ray_tracing", v); n += v
    LS.save_current_level(); U.log(f"BY touched {A}: {n} bushes shade the sky light")
if "touch" in kv: [touch(A) for A in kv["touch"].split(",")]
import traceback
def one(s):
    """one area; a mistake in it is written down and does not cost the others"""
    try:
        if s != "@YARD": free(s.lstrip("@").split("+"), float(kv.get("wait", 120)))
        film(s[1:]) if s[0] == "@" else level(s.split("+")); return True
    except Exception: U.log_error("BY FAILED " + s + " " + " | ".join(traceback.format_exc().strip().split("\n")[-7:])[-1500:]); return False
def own(L, no=()):
    """AREA or AREA:key=value,key=value: the options after the colon count for this area only"""
    keep = dict(kv)
    for s in L:
        s, _, o = s.partition(":"); kv.clear(); kv.update({k: v for k, v in keep.items() if k not in no}); kv.update(q.split("=", 1) for q in o.split(",") if q); U.log(f"BY now {s} {o}"); one(s)
    kv.clear(); kv.update(keep)
LATE = os.path.join(os.path.dirname(os.path.dirname(T)), "world/src/YARD/late.txt")      # areas added while the job was already waiting in the queue: one try each, a mistake there does not cost the run
if a and os.path.exists(LATE):          # lines like  TREES+LITTER:mesh=0,mats=0   each done once, by whichever of my jobs comes first
    todo = open(LATE).read().split(); open(LATE, "w").close(); own(todo, ("test", "main", "with"))
[YM.ALL[k]() for k in kv.get("also", "").split(",") if k in YM.ALL]      # also=plank,blade: these masters first
own(a)
if "main" in kv:
    n = kv["main"]; f = os.path.join(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()), "Maps", n + ".umap"); U.get_editor_subsystem(U.LevelEditorSubsystem).new_level("/Game/Maps/Test_empty", False)
    if os.path.exists(f): os.remove(f)
    sys.argv = ["ue_main.py", n] + kv.get("with", "").split(","); exec(compile(open(os.path.join(T, "ue_main.py")).read(), "ue_main.py", "exec"))
