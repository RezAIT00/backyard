"""FLORA inside Unreal. Run through tools/ue_flora.py:  ./ue.sh ue_flora.py STEP + STEP ...   STEP = mats | mesh PACK[:WILDCARD] ... | trees [NAME..] | plant NAME [test]     Everything lands in /Game/FLORA, plantings in /Game/Maps/NAME."""
import sys, os, json, array, time, unreal as U
ROOT = "C:/Backyard"; T = ROOT + "/unreal/tools"; sys.path.insert(0, T); import ue_materials as M, ue_wind as WI
ME, EA, AT, SM, MP = M.ME, M.EA, M.AT, U.MaterialShadingModel, U.MaterialProperty; OUT = ROOT + "/assets/flora/out"; TEX = ROOT + "/assets/flora/tex"; PH = ROOT + "/assets/ph"; DM, DT, DX = "/Game/FLORA/Materials", "/Game/FLORA/Textures", "/Game/FLORA/Meshes"; t0 = time.time()
def load(n):
    q = n if n.startswith("/") else f"{DX}/{n}"; f = ROOT + "/unreal/Backyard/Content" + q[5:] + ".uasset"; return U.load_object(None, q + "." + q.rsplit("/", 1)[1]) if os.path.exists(f) else None
def say(*a): U.log("BY " + " ".join(str(x) for x in a) + f"  [{time.time()-t0:.0f}s]")
exec(open(ROOT + "/world/src/FLORA/mats.py").read())      # BARK, RO: shared with cyc.py
# masters carry a version: a running game holds their files open and Unreal cannot save over them (25 Dec: grey plants for half an hour). Changed a master? Raise MV, run "mats"
MV = "_v4"; BAD = []      # BAD: what could not be saved, makes the run fail
class G(M.G):
    """M.G for a master that lives in my own folder"""
    def done(s):
        ME.recompile_material(s.m)
        if not EA.save_asset(s.p, False): BAD.append(s.p)
        return s.m
    def __init__(s, name, shading=None, blend=None, two=False, **props):
        p = f"{DM}/{name}{MV}"; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name + MV, DM, U.Material, U.MaterialFactoryNew()); s.p = p; M.wipe(s.m); s.x = 0
        if shading: s.m.set_editor_property("shading_model", shading)
        s.m.set_editor_property("two_sided", two); [s.m.set_editor_property(k, True) for k in ("used_with_nanite", "used_with_instanced_static_meshes", "used_with_voxels")]
        for k, v in props.items(): s.m.set_editor_property(k, v)
VARY = """float3 p=P*.01; float n=sin(p.x*1.7+sin(p.y*1.3)*1.4+p.z*.9)*.5+sin(p.y*2.3+sin(p.z*1.9+p.x)*1.2)*.5; float a=frac(R*7.31)-.5, b=frac(R*23.7)-.5; float l=1+a*K*2+n*K*.55, y=b*K*1.6+n*K*.35; return float3(l*(1+y),l*(1+y*.25),l*(1-y*.8));"""
WP = lambda g: g.n("WorldPosition", world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
def vary(g, k): return g.hlsl(VARY, 3, P=WP(g), R=g.n("PerInstanceRandom"), K=g.sp("vary", k))
# grass: only by place, never by piece, or the squares show. patches of .5, 2 and 9 m, drier and greener
GVARY = """float2 p=P.xy*.01; float2 q=p+float2(sin(p.y*1.7+1),sin(p.x*1.9+2))*.35; float a=sin(q.x*.71+sin(q.y*.53)*1.7)*sin(q.y*.67+sin(q.x*.41)*1.9), b=sin(q.x*2.9+sin(q.y*2.3)*1.6)*sin(q.y*3.1+sin(q.x*1.7)*1.4), c=sin(p.x*9.7+sin(p.y*7.1)*1.5)*sin(p.y*11.3+sin(p.x*6.3)*1.5);
float d=(a*.55+b*.35+c*.18)*K; return float3(1+d*1.35,1+d*.75,1+d*.35);"""
def light(g, b, v, sss): return M.leaf_light(g, g.hlsl("return min(B*A*S.rgb,.75);", 3, B=b, A=(v, "A"), S=(g.vp("sss", *sss, 1), "")))
L4 = "float3 c=C.rgb; return 4*lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c));"
def masters():
    WIND = dict(T=lambda g: WI.tree(g, 1100., 1.), P=lambda g: WI.plant(g, 100., 1.), N=None)
    for w, f in WIND.items():
        g = G("M_FLeaf" + w, SM.MSM_TWO_SIDED_FOLIAGE, two=True); v = g.n("VertexColor"); t = g.tex("col"); n = g.tex("nor", "Normal"); b = g.op("Multiply", g.op("Multiply", (t, "RGB"), g.hlsl(L4, C=v)), vary(g, .10))
        g.out(b, "BASE_COLOR"); g.out(light(g, b, v, SSS["leaf"]), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .52), "ROUGHNESS"); g.out(g.sp("spec", .35), "SPECULAR"); g.out(g.hlsl("return normalize(float3(N.xy*K,N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1.)), "NORMAL")
        if f: g.out(f(g), "WORLD_POSITION_OFFSET")
        g.done()
        g = G("M_FVc" + w, SM.MSM_TWO_SIDED_FOLIAGE, two=True); v = g.n("VertexColor"); b = g.op("Multiply", g.hlsl(M.LIN, C=v), vary(g, .06)); g.out(b, "BASE_COLOR"); g.out(light(g, b, v, (1.3, 1.3, .8)), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .6), "ROUGHNESS"); g.out(g.sp("spec", .3), "SPECULAR")
        if f: g.out(f(g), "WORLD_POSITION_OFFSET")
        g.done()
    # grass: wind phase and weight sit in the UV (lawn.py wuv)
    g = G("M_FBlade", SM.MSM_TWO_SIDED_FOLIAGE, two=True); v = g.n("VertexColor"); uv = g.n("TextureCoordinate"); b = g.op("Multiply", g.hlsl(M.LIN, C=v), g.hlsl(GVARY, 3, P=WP(g), K=g.sp("vary", .22))); g.out(b, "BASE_COLOR"); g.out(light(g, b, v, (1.7, 1.75, .6)), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .58), "ROUGHNESS"); g.out(g.sp("spec", .28), "SPECULAR")
    g.out(WI.blade(g, g.hlsl("return 1-U.y;", 1, U=uv), g.hlsl("return U.x*6.2832+R*6.2832;", 1, U=uv, R=g.n("PerInstanceRandom")), 1.), "WORLD_POSITION_OFFSET"); g.done()
    # bark: texture on thick wood, one plain colour on thin twigs (vertex alpha)
    g = G("M_FBark", SM.MSM_DEFAULT_LIT); v = g.n("VertexColor"); b = g.tex("base"); n = g.tex("n", "Normal"); r = g.tex("rough", "LinearColor", default="/Engine/EngineResources/WhiteSquareTexture"); r.set_editor_property("sampler_type", M.ST.SAMPLERTYPE_COLOR); A = (v, "A")
    g.out(g.hlsl("float3 c=C.rgb; float3 k=lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c)); return lerp(float3(.2,.2,.2),B*T.rgb,A)*k*(1+(frac(R*5.3)-.5)*.22);", 3, C=v, B=(b, "RGB"), A=A, T=(g.vp("tint", 1, 1, 1, 1), ""), R=g.n("PerInstanceRandom")), "BASE_COLOR")
    g.out(g.hlsl("return lerp(.72,saturate(R*K),A);", 1, R=(r, "R"), K=g.sp("rough_mul", 1.), A=A), "ROUGHNESS"); g.out(g.hlsl("return normalize(float3(N.xy*K*A,N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1.), A=A), "NORMAL"); g.out(g.sp("spec", .3), "SPECULAR"); g.out(WI.tree(g, 1100., 1., 0.), "WORLD_POSITION_OFFSET"); g.done(); say("masters", MV, "ok" if not BAD else "NOT SAVED")
def inst(name, parent, tex={}, num={}, vec={}):
    if not EA.does_asset_exist(f"{DM}/M_FBark{MV}"): masters(); reparent()      # M_FBark is the last one masters() makes
    q = f"{DM}/{name}"; hf = f"{OUT}/mi/{name}.txt"; hv = json.dumps([parent, tex, num, vec], sort_keys=True)
    if EA.does_asset_exist(q) and os.path.exists(hf) and __import__("re").sub(r'_v\d+"', '"', open(hf).read(), count=1) == hv:      # same numbers: only touch it when it hangs on an old master
        m = EA.load_asset(q); o = m.get_editor_property("parent")
        if o and str(o.get_name()) == parent + MV: return m
    m = EA.load_asset(q) if EA.does_asset_exist(q) else AT.create_asset(name, DM, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m, EA.load_asset(f"{DM}/{parent}{MV}"))
    for p, (f, role) in tex.items():
        t = M.texture(f, DT, role)
        if t: ME.set_material_instance_texture_parameter_value(m, p, t)
    for p, x in num.items(): ME.set_material_instance_scalar_parameter_value(m, p, float(x))
    for p, x in vec.items(): ME.set_material_instance_vector_parameter_value(m, p, U.LinearColor(*(list(x) + [1])[:4]))
    ME.update_material_instance(m)
    if keep(q): os.makedirs(f"{OUT}/mi", exist_ok=True); open(hf, "w").write(hv)
    return m
def keep(q, n=6):
    """saves, tries again while a game reads the file, and remembers what stayed unsaved"""
    import time
    for i in range(n):
        if EA.save_asset(q, False): return True
        time.sleep(5)
    BAD.append(q); return False
def reparent():
    """hangs every instance on the masters of this version"""
    c = 0
    for f in sorted(os.listdir(ROOT + "/unreal/Backyard/Content/FLORA/Materials")):
        if not f.startswith("MI_"): continue
        q = f"{DM}/{f[:-7]}"; m = EA.load_asset(q); old = m.get_editor_property("parent"); b = str(old.get_name()).split("_v")[0] if old else ""; new = EA.load_asset(f"{DM}/{b}{MV}") if b else None
        if not new: say("no master for", q, b); BAD.append(q); continue
        ME.set_material_instance_parent(m, new); ME.update_material_instance(m); keep(q); c += 1
    say("instances on", MV, c, "voxel flag", [bool(EA.load_asset(f"{DM}/{n}{MV}").get_editor_property("used_with_voxels")) for n in ("M_FLeafT", "M_FLeafP", "M_FVcT", "M_FVcP", "M_FBlade", "M_FBark")])
def leafmat(key, w="T"): return inst(f"MI_L{w}_{key}", "M_FLeaf" + w, dict(col=(f"{TEX}/FL_{key}_col.jpg", "col"), nor=(f"{TEX}/FL_{key}_nor.jpg", "n")), dict(rough=RO.get(key, .52)))
def barkmat(b):
    p, t = BARK[b]
    if p is None: return inst("MI_bark_birch", "M_FBark", dict(base=(f"{TEX}/FL_birchbark_col.jpg", "col"), n=(f"{TEX}/FL_birchbark_nor.png", "n"), rough=(f"{TEX}/FL_birchbark_rough.jpg", "col")), {}, dict(tint=t))
    return inst("MI_bark_" + b, "M_FBark", dict(base=(f"{PH}/{p}/{p}_Diffuse_2k.jpg", "col"), n=(f"{PH}/{p}/{p}_nor_dx_2k.jpg", "n"), rough=(f"{PH}/{p}/{p}_Rough_2k.jpg", "orm")), {}, dict(tint=t))
def vcmat(name, w):
    v = dict(stem=dict(num=dict(rough=.7, vary=.04)), petal=dict(num=dict(rough=.62, vary=.03), vec=dict(sss=(.95, .90, .92))), needle=dict(num=dict(rough=.5), vec=dict(sss=(1.3, 1.4, .6))), needlefilm=dict(num=dict(rough=.60, spec=.22), vec=dict(sss=(1.9, 2.2, 1.1))), blade=dict(num=dict(rough=.55)), stone=dict(num=dict(rough=.86, spec=.35, vary=.03), vec=dict(sss=(0., 0., 0.)))).get(name, {}); w = "N" if name == "stone" else w; return inst(f"MI_V{w}_{name}", "M_FVc" + w, {}, v.get("num", {}), v.get("vec", {}))
def material(kind, name, pack):
    if kind == "leaf": return leafmat(name, "P" if pack.startswith(("small", "quick")) else "T")
    if kind == "tile": return barkmat(name[5:])
    if kind == "blade": return inst("MI_blade", "M_FBlade")
    return vcmat(name, "P" if pack.startswith(("small", "quick")) else "T")
VOX = dict(shape=U.NaniteShapePreservation.VOXELIZE)
def nanite(m, shape=None, fallback=None, **kw):
    s = m.get_editor_property("nanite_settings")
    if shape is not None: s.set_editor_property("shape_preservation", shape)
    if fallback is not None: s.set_editor_property("fallback_target", U.NaniteFallbackTarget.PERCENT_TRIANGLES); s.set_editor_property("fallback_percent_triangles", fallback)
    for k, v in kw.items(): s.set_editor_property(k, v)
    m.set_editor_property("nanite_settings", s); return m
def mesh(pack, only=""):
    J = json.load(open(f"{OUT}/{pack}.json")); mats = {}
    for r in J["meshes"]:
        for k, n in r["slots"]:
            if f"{k}|{n}" not in mats: mats[f"{k}|{n}"] = material(k, n, pack)
    n = U.ByImport.build_meshes(OUT, pack, DX, mats, only); U.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous([DX], True); say(pack, "built", n); return [r["name"] for r in J["meshes"]]
SS = lambda: U.get_editor_subsystem(U.StaticMeshEditorSubsystem)
RESID = dict(S=-1, B=-1, H=-1, W=-1, F=-1, I=-1, L=-1, G=2048, T=8192)      # KB that never leave the memory, -1 = the whole mesh. The shadows are kept (STATIC): drawn while only the coarse root is loaded they stay 4 cm squares for ever
def resid(s, nm):
    """-> True when something changed"""
    v = RESID.get(nm[0], 0); v = 2 ** 32 - 1 if v < 0 else v
    if v == 0 or s.get_editor_property("target_minimum_residency_in_kb") == v: return False
    s.set_editor_property("target_minimum_residency_in_kb", v); return True
def settle(pack, names, fallback=.02):
    """Nanite settings as the pack's json wants them. Rebuilds the mesh, so only where they differ"""
    c = 0; R_ = {r["name"]: r for r in json.load(open(f"{OUT}/{pack}.json"))["meshes"]}
    for n in names:
        m = load(n)
        if not m: continue
        s = m.get_editor_property("nanite_settings"); w = R_[n].get("shape", "voxel"); want = {"voxel": U.NaniteShapePreservation.VOXELIZE, "area": U.NaniteShapePreservation.PRESERVE_AREA, 1: U.NaniteShapePreservation.PRESERVE_AREA}.get(w, U.NaniteShapePreservation.NONE); new = resid(s, n)
        if w == "off":      # M_: a plain mesh, only for rays
            if s.get_editor_property("enabled"): s.set_editor_property("enabled", False); m.set_editor_property("nanite_settings", s); EA.save_loaded_asset(m, False); c += 1
            continue
        if s.get_editor_property("shape_preservation") != want: s.set_editor_property("shape_preservation", want); s.set_editor_property("fallback_target", U.NaniteFallbackTarget.PERCENT_TRIANGLES); s.set_editor_property("fallback_percent_triangles", R_[n].get("fallback", fallback)); new = True
        if new: m.set_editor_property("nanite_settings", s); EA.save_loaded_asset(m, False); c += 1
    c and say("nanite set on", c)
def resident(r):
    """keep B_ H_ ...: only the memory setting, for meshes that are already in the game (no import)"""
    c = 0; t = time.time()
    for f in sorted(os.listdir(ROOT + "/unreal/Backyard/Content/FLORA/Meshes")):
        n = f[:-7]
        if not f.endswith(".uasset") or not any(n.startswith(p) for p in r): continue
        m = load(n); s = m.get_editor_property("nanite_settings")
        if resid(s, n): m.set_editor_property("nanite_settings", s); EA.save_loaded_asset(m, False); c += 1
    say("kept in memory", c, "took", round(time.time() - t))
def xf(a, i): i *= 8; return U.Transform(U.Vector(a[i], a[i + 1], a[i + 2]), U.Quat(a[i + 3], a[i + 4], a[i + 5], a[i + 6]).rotator(), U.Vector(a[i + 7], a[i + 7], a[i + 7]))
ORDER = "linden_hero plum_tall maple_hero oak_hero maple_a oak_a linden_a birch_a spruce_a plum_a oak_b maple_b hornb_a young_a snag_a birch_a linden_a spruce_a cherry_a alder_a hazel_a hornb_a young_a willow_a oak_big birch_b maple_b oak_b hazel_b hornb_b alder_b young_b spruce_b linden_b apple_a cherry_b snag_a pine_a birch_c maple_c spruce_c young_c hazel_c willow_b alder_c oak_c hornb_c linden_c cherry_c pine_b birch_d maple_d".split()
RAYS = 16      # samples per far-away voxel. 64 (engine default) takes 2 to 3 minutes per tree on this busy PC
def trees(names, limit=300):
    """builds what is new or changed, the most important first, and stops after `limit` seconds so the queue is not blocked. Call again until it says 0 left"""
    os.makedirs(OUT + "/done", exist_ok=True); all_ = [f[:-8] for f in os.listdir(OUT) if f.startswith("T_") and f.endswith(".pl.json")]; all_.sort(key=lambda n: (ORDER.index(n[2:]) if n[2:] in ORDER else 99, n)); todo = []; t1 = time.time()
    for nm in all_:
        if names and not any(k in nm for k in names): continue
        d = f"{OUT}/done/{nm}"; new = max(os.path.getmtime(f"{OUT}/{nm}.{e}") for e in ("bin", "pl.json"))
        if load(nm) is None or not os.path.exists(d) or os.path.getmtime(d) < new: todo.append(nm)
    for k, nm in enumerate(todo):
        if time.time() - t1 > limit: say("TIME UP, trees left", len(todo) - k); return
        J = json.load(open(f"{OUT}/{nm}.pl.json")); t2 = time.time()
        if any(load(p) is None for p, _ in J["parts"]): say("SPRAYS NOT THERE YET", nm); continue
        mesh(nm); m = load(nm); a = array.array("f"); r = "no parts"
        if J["parts"]:
            a.frombytes(open(f"{OUT}/{nm}.pl", "rb").read()); st = m.get_editor_property("nanite_settings")
            if resid(st, nm) or st.get_editor_property("num_rays") != RAYS: st.set_editor_property("num_rays", RAYS); st.set_editor_property("shape_preservation", U.NaniteShapePreservation.VOXELIZE); m.set_editor_property("nanite_settings", st)
            b = U.NaniteAssemblyStaticMeshBuilder.begin_edit_static_mesh_assembly_build(m); i = 0
            for p, c in J["parts"]:
                if not b.add_assembly_parts(load(p), [xf(a, i + q) for q in range(c)], U.NaniteAssemblyMaterialMergeOptions()): say("PART REFUSED", nm, p)
                i += c
            r = bool(b.finish_assembly_build())
        sv = EA.save_loaded_asset(m, False); (open(f"{OUT}/done/{nm}", "w").write("ok") if sv else say("NOT SAVED", nm, "(a running game has it open), run trees again")); say(nm, "assembly", r, "parts", sum(c for _, c in J["parts"]), "rays", m.get_num_triangles(0), "took", round(time.time() - t2))
    say("trees done, 0 left")
MIRROR = ("FL_HERO_STORE", "FL_TOWN")
CULL = dict(L_joint=6000, W_spurge=5000, W_poa=6000, L_moss=7000, L_few=9000, L_twigs=7000, L_petals=8000, L_oak=11000, L_maple=11000, L_branch=9000, W_clover=7000, W_plantain=7000, W_dandelion=8000, W_ivyground=11000)      # cm. there they are one or two pixels
RAYS_SEE = lambda nm: nm[0] in "TBHI" or nm.startswith(("W_reed", "W_bramble", "F_grassy", "F_tub"))      # small things stay out of the ray tracing scene
def comp(x, nm, o):
    """what every plant component needs: no collision unless asked, wind only near, quiet shadows"""
    c = x.get_component_by_class(U.InstancedStaticMeshComponent)
    if nm[:2] == "K_": c.set_collision_enabled(U.CollisionEnabled.QUERY_AND_PHYSICS); c.set_editor_property("cast_shadow", False); c.set_editor_property("visible_in_ray_tracing", False); c.set_visibility(False); c.set_hidden_in_game(True); return
    if nm[:2] == "T_": c.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
    g = nm.startswith("G_"); t = nm.startswith("T_")
    for k, v in dict(world_position_offset_disable_distance=1800 if g else 9000 if t else 4000, shadow_cache_invalidation_behavior=U.ShadowCacheInvalidationBehavior.STATIC, visible_in_ray_tracing=RAYS_SEE(nm), affect_distance_field_lighting=False, affect_dynamic_indirect_lighting=RAYS_SEE(nm), evaluate_world_position_offset_in_ray_tracing=False, **o).items():
        try: c.set_editor_property(k, v)
        except Exception as e: say("prop", k, str(e)[:120])
DRESS = {"T_spruce_film": ("needle", "needlefilm")}      # another material on a planted tree: 20 s with the level instead of building the tree again (15 min)
def other(x, me, was, now):
    c = x.get_component_by_class(U.InstancedStaticMeshComponent); L = [str(m.material_interface.get_name()) if m.material_interface else "" for m in me.get_editor_property("static_materials")]
    I = [i for i, n in enumerate(L) if n.endswith("_" + was)]; [c.set_material(i, vcmat(now, "T")) for i in I]; say("dress", me.get_name(), L, "slots", I, "->", now)
def plant(name, test=False, light=True):
    """OUT/plant/NAME/{plants.json, MESH.inst}  ->  level /Game/Maps/NAME (test: Test_NAME with the light and a ground plane)"""
    D = f"{OUT}/plant/{name}"; J = json.load(open(D + "/plants.json")); LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); lv = "/Game/Maps/" + ("Test_" if test else "") + name
    f = ROOT + "/unreal/Backyard/Content/Maps/" + lv.rsplit("/", 1)[1] + ".umap"; mine = lambda: str(LS.get_current_level().get_outermost().get_name()) == lv
    if test or not EA.does_asset_exist(lv):
        if not LS.new_level(lv, False):
            if os.path.exists(f) and lv.startswith("/Game/Maps/Test_FL"): os.remove(f)
            if not LS.new_level(lv, False): raise RuntimeError("no new level " + lv)
    else: LS.load_level(lv); AS.destroy_actors([x for x in AS.get_all_level_actors() if "by" in [str(t) for t in x.tags] and str(x.get_outermost().get_name()) == lv])
    if not mine(): raise RuntimeError("current level is not " + lv + ", nothing planted")      # plants once went into LIGHT's level: never again
    W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); c = n = 0
    if test:
        x = AS.spawn_actor_from_class(U.StaticMeshActor, U.Vector(0, 0, 0)); x.static_mesh_component.set_static_mesh(EA.load_asset("/Engine/BasicShapes/Plane")); x.static_mesh_component.set_material(0, inst("MI_ground", "M_FVcN")); x.set_actor_scale3d(U.Vector(12000, 12000, 1)); x.tags = ["by"]; AS.spawn_actor_from_class(U.PlayerStart, U.Vector(0, 200, 100))
    for r in J["plants"]:
        me = load(r['mesh'])
        if me is None:      # not built yet: a sister of the same kind stands in
            b = r["mesh"].rsplit("_", 1)[0] + "_"; sis = sorted(f[:-7] for f in os.listdir(ROOT + "/unreal/Backyard/Content/FLORA/Meshes") if f.startswith(b)); say("MISSING", r["mesh"], "->", sis[:1])
            if not sis: continue
            me = load(sis[0])
        x = U.ByImport.place_instances(W, me, D, r["file"], 0, r["mesh"].startswith("K_"), float(r.get("cull", CULL.get(r["mesh"].rsplit("_", 1)[0], 0))))
        if x: x.tags = ["by", "flora"]; x.set_folder_path("FLORA"); comp(x, r["mesh"], r.get("opt", {})); c += 1; n += r["n"]
        if x and r["mesh"] in DRESS: other(x, me, *DRESS[r["mesh"]])
        mi = load("M_" + str(me.get_name())[2:]) if x and r["mesh"][:2] == "T_" and name in MIRROR else None
        if mi:      # in front of shop windows: rays see a mesh of whole leaves instead of the melted stand-in
            x.get_component_by_class(U.InstancedStaticMeshComponent).set_editor_property("visible_in_ray_tracing", False); y = U.ByImport.place_instances(W, mi, D, r["file"], 0, False, 0.); y.tags = ["by", "flora"]; y.set_folder_path("FLORA"); say("mirror tree", mi.get_name()); q = y.get_component_by_class(U.InstancedStaticMeshComponent); q.set_collision_enabled(U.CollisionEnabled.NO_COLLISION)
            for k_, v_ in dict(render_in_main_pass=False, render_in_depth_pass=False, cast_shadow=False, visible_in_ray_tracing=True, affect_distance_field_lighting=False, receives_decals=False, evaluate_world_position_offset=False, evaluate_world_position_offset_in_ray_tracing=False).items():
                try: q.set_editor_property(k_, v_)
                except Exception as e: say("prop", k_, str(e)[:120])
    if not mine(): raise RuntimeError("current level changed, not saved")
    LS.save_current_level(); say(name, "components", c, "instances", n)
    if test and light:       # the light comes last: adding a level makes it the current one, and whatever is placed after that lands in it
        U.EditorLevelUtils.add_level_to_world(W, "/Game/Maps/LIGHT", U.LevelStreamingAlwaysLoaded); LS.save_all_dirty_levels()
def run(a):
    k = a[0]; r = a[1:]
    if k == "mats": masters(); reparent()
    elif k == "mesh":
        for p in r:
            p, _, w = p.partition(":"); N = mesh(p, w); N = [n for n in N if not w or n.startswith(w.strip("*"))]; settle(p, N)
    elif k == "trees": trees(r)
    elif k == "keep": resident(r)
    elif k == "tone":      # tone oak maple ..   new leaf colours after leaftone.py: only the pictures, the materials hang on them already
        for q in r:
            t = M.texture(f"{TEX}/FL_{q}_col.jpg", DT, "col"); say("tone", q, t.get_name() if t else "FAILED"); None if t and keep(f"{DT}/{t.get_name()}") else BAD.append("tone " + q)
    elif k == "plant": plant(r[0], "test" in r)
# several steps in one editor start: ./ue.sh ue_flora.py mesh sprays + trees maple + plant X test
S = [[]]
for x in sys.argv[1:]:
    if x == "+": S.append([])
    else: S[-1].append(x)
for q in S: run(q)
if BAD: raise RuntimeError("NOT SAVED (not saved): " + " ".join(BAD))
