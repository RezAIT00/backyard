"""SK_Body and SK_Head with materials into /Game/GAME/Body"""
import unreal as U, sys, os
sys.path.insert(0, "C:/Backyard/unreal/tools"); import ue_materials as M
R = "C:/Backyard"; P = "/Game/GAME/Body"; EA = U.EditorAssetLibrary; ME = U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); FA = R + "/scene/backyard-pov-scene/assets"
def fbx(n, skel=None):
    t = U.AssetImportTask(); t.filename = f"{R}/world/src/GAME/out/{n}.fbx"; t.destination_path = P; t.destination_name = n; t.replace_existing = True; t.automated = True; t.save = True; o = U.FbxImportUI(); o.import_mesh = True; o.import_as_skeletal = True; o.import_animations = False; o.import_materials = False; o.import_textures = False; o.create_physics_asset = False; o.mesh_type_to_import = U.FBXImportType.FBXIT_SKELETAL_MESH; o.automated_import_should_detect_type = False
    if skel: o.skeleton = skel
    d = o.skeletal_mesh_import_data; d.set_editor_property("normal_import_method", U.FBXNormalImportMethod.FBXNIM_IMPORT_NORMALS); d.set_editor_property("use_t0_as_ref_pose", False); d.set_editor_property("preserve_smoothing_groups", True); t.options = o; AT.import_asset_tasks([t]); return EA.load_asset(f"{P}/{n}")
def tex(f, role): return M.texture(f, P, role)
def mat(n, col=None, tile=1.0, flat=(.5, .5, .5), rough=.85, fabric=None, fabric_tile=12.0, mean=1.0, sss=False):
    q = f"{P}/M_{n}"
    if EA.does_asset_exist(q): EA.delete_asset(q)
    m = AT.create_asset("M_" + n, P, U.Material, U.MaterialFactoryNew()); m.set_editor_property("used_with_skeletal_mesh", True); X = lambda c, x, y: ME.create_material_expression(m, c, x, y); mp = U.MaterialProperty
    if col:
        t = X(U.MaterialExpressionTextureSample, -900, 0); t.texture = col; out = t; k = "RGB"
    else: t = X(U.MaterialExpressionConstant3Vector, -900, 0); t.constant = U.LinearColor(*flat, 1); out = t; k = ""
    if fabric:
        uv = X(U.MaterialExpressionTextureCoordinate, -1300, 300); uv.u_tiling = uv.v_tiling = fabric_tile; f = X(U.MaterialExpressionTextureSample, -1000, 300); f.texture = fabric; ME.connect_material_expressions(uv, "", f, "UVs"); d = X(U.MaterialExpressionDesaturation, -800, 300); fr = X(U.MaterialExpressionConstant, -950, 450); fr.r = 1; ME.connect_material_expressions(f, "RGB", d, ""); ME.connect_material_expressions(fr, "", d, "Fraction"); s = X(U.MaterialExpressionMultiply, -650, 300); s.set_editor_property("const_b", 1 / mean); ME.connect_material_expressions(d, "", s, "A"); a = X(U.MaterialExpressionMultiply, -400, 100); ME.connect_material_expressions(out, k, a, "A"); ME.connect_material_expressions(s, "", a, "B"); out, k = a, ""
    ME.connect_material_property(out, k, mp.MP_BASE_COLOR); r = X(U.MaterialExpressionConstant, -300, 400); r.r = rough; ME.connect_material_property(r, "", mp.MP_ROUGHNESS); sp = X(U.MaterialExpressionConstant, -300, 500); sp.r = .35; ME.connect_material_property(sp, "", mp.MP_SPECULAR); ME.recompile_material(m); EA.save_loaded_asset(m); return m
b = fbx("SK_Body"); h = fbx("SK_Head", b.skeleton if b else None); bt = FA + "/other/body_tex/"; ph = FA + "/ph/"; T = lambda f, r="col": tex(f, r) if os.path.exists(f) else (U.log_warning("BY missing " + f), None)[1]
jer, den = T(ph + "jersey_melange/jersey_melange_Diffuse_2k.jpg"), T(ph + "denim_fabric_04/denim_fabric_04_Diffuse_2k.jpg"); MT = dict(BODY_denim=mat("denim", T(bt + "BODY_jeans_col.jpg"), rough=.9), BODY_jersey=mat("jersey", None, flat=(.22, .215, .205), fabric=jer, fabric_tile=6, mean=.45, rough=.95), BODY_sock=mat("sock", None, flat=(.35, .35, .34), rough=.95), BODY_skin_plain=mat("skin", None, flat=(.50, .30, .21), rough=.5), BODY_head_hair=mat("hair", None, flat=(.05, .035, .025), rough=.6))
MT["BODY_shoe_l"] = MT["BODY_shoe_r"] = mat("shoe", T(bt + "BODY_shoe_col.png"), rough=.6)
for x in (b, h):
    if not x: U.log_error("BY body import failed"); continue
    L = x.materials
    for i, e in enumerate(L):
        n = str(e.imported_material_slot_name) if hasattr(e, "imported_material_slot_name") else str(e.material_slot_name); y = MT.get(n) or MT.get(str(e.material_slot_name))
        if y: e.material_interface = y
        L[i] = e; U.log(f"BY {x.get_name()} slot {i} {n} -> {y.get_name() if y else None}")
    x.set_editor_property("materials", L); EA.save_loaded_asset(x); B = x.get_bounds(); U.log(f"BY {x.get_name()} box {B.box_extent} origin {B.origin}")
