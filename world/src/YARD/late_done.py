"""run once by the next ue_yard_materials.py: leaf meshes without 'preserve area' (it blows thin stalks up to ten times their thickness in coarse Nanite steps)"""
import unreal as U
EA=U.EditorAssetLibrary; n=0; bad=0
for f in ("/Game/TREES","/Game/LITTER"):
    for p in EA.list_assets(f,True):
        a=EA.load_asset(p)
        if not isinstance(a,U.StaticMesh): continue
        q=a.get_editor_property("nanite_settings")
        if str(q.get_editor_property("shape_preservation")).upper().find("NONE")>=0 or not q.get_editor_property("enabled"): continue
        q.set_editor_property("shape_preservation",U.NaniteShapePreservation.NONE); a.set_editor_property("nanite_settings",q); n+=1
        if not EA.save_loaded_asset(a,False): bad+=1; U.log_error("BY NOT SAVED "+p)
U.log(f"BY YARD shape none on {n} meshes, not saved {bad}")
import ue_yard_materials as YM; YM.bath()
