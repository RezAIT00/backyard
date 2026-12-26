"""ue_world.py x [mats] [only=...]   WORLD: own master materials (if new or asked), then ue_area WORLD in the same run"""
import sys, os; T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T); import unreal as U, ue_world_materials as W
a = sys.argv[1:]; f = U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()) + "WORLD/Materials/M_WRoad.uasset"
if "mats" in a or not os.path.exists(f) or os.path.getmtime(f) < os.path.getmtime(T + "/ue_world_materials.py"): W.make()
if "matsonly" not in a: sys.argv = ["ue_area.py", "WORLD"] + [x for x in a if "=" in x]; exec(compile(open(T + "/ue_area.py", encoding="utf-8").read(), T + "/ue_area.py", "exec"), {"__name__": "__main__", "__file__": T + "/ue_area.py"})
