"""step after the import: ./hero.sh STORE - ue_area.py HS_B1 inc=1 + ../../world/src/TOWN/hero/ue_bc7.py HS_B1          (area names; none = HS_TOWN)
the baked colour pictures of the hero fronts are packed as BC7: the small format (BC1) turns paint chips into 4x4 squares when you stand half a metre away"""
import sys, unreal as U
EA = U.EditorAssetLibrary; C = U.TextureCompressionSettings; n = 0; bad = []
for A in [a for a in sys.argv[1:] if a.startswith("HS_")] or ["HS_TOWN"]:
    for q in EA.list_assets(f"/Game/{A}/Textures", False):
        q = q.split(".")[0]; k = q.rsplit("/", 1)[1]
        if not (k.startswith(f"T_{A}_") and k.endswith("_base")): continue
        t = EA.load_asset(q)
        if t.get_editor_property("compression_settings") != C.TC_BC7:
            t.set_editor_property("compression_settings", C.TC_BC7); n += 1
            EA.save_asset(q, False) or bad.append(q)
if bad: U.log_error("BY bc7 NOT SAVED " + " ".join(bad))
U.log(f"BY bc7 {n} colour pictures changed")
