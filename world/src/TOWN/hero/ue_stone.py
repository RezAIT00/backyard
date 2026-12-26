"""step:  ./hero.sh STORE - ../../world/src/TOWN/hero/ue_stone.py HS_B2 HS_B3 HS_B4        sets brightness and soft occlusion of the light stone (values from stonefix.py) on the materials that are already in the game. No mesh is touched"""
import sys, unreal as U
sys.path.insert(0, "C:/Backyard/world/src/TOWN/hero"); sys.path.insert(0, "C:/Backyard/unreal/tools")
import importlib, stonefix; importlib.reload(stonefix); import ue_materials as M
ME, EA = U.MaterialEditingLibrary, U.EditorAssetLibrary
for A in [a for a in sys.argv[1:] if a.startswith("HS_")]:
    L = [q.split(".")[0] for q in EA.list_assets(f"/Game/{A}", True) if q.split(".")[0].rsplit("/", 1)[1] in [f"MI_TOWN_{k}" for k in stonefix.STONE]]
    for q in L:
        k = q.rsplit("_", 1)[1]; m = EA.load_asset(q); old = ME.get_material_instance_vector_parameter_value(m, "tint"); t = M.texture(stonefix.orm(k), "/Game/Shared/Textures", "orm")
        ME.set_material_instance_texture_parameter_value(m, "orm", t); ME.set_material_instance_vector_parameter_value(m, "tint", U.LinearColor(*stonefix.STONE[k]["tint"], 1)); ME.update_material_instance(m)
        new = ME.get_material_instance_vector_parameter_value(m, "tint"); ok = t is not None and ME.get_material_instance_texture_parameter_value(m, "orm") == t; s = EA.save_asset(q, False); U.log(f"BY stone {q} tint {old.r:.2f} -> {new.r:.2f} orm {bool(ok)} saved {s}")
        if not s: U.log_error("BY stone NOT SAVED " + q)
    if not L: U.log_error(f"BY stone nothing found in {A}")
