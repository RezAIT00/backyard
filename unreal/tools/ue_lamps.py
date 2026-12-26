"""ue_lamps.py AREA [lamps.json]    replaces only the lamps of the level /Game/Maps/AREA (seconds instead of a whole import). Without a file: world/lights/AREA.json. The other file is a test: the next import of the area brings world/lights/AREA.json back. LIGHT"""
import sys, os, json, math, unreal as U
T = os.path.dirname(os.path.abspath(__file__)); A = sys.argv[1]; F = sys.argv[2] if len(sys.argv) > 2 else ""
s = open(T + "/ue_area.py", encoding="utf-8").read(); s = s[s.index("def lamps(A, AS):"):s.index("def changed(")]            # the import's own function, so both can never differ
if F: s = s.replace('f = os.path.join(os.path.dirname(os.path.dirname(T)), "world", "lights", A + ".json")', "f = F"); assert "f = F" in s
exec(s); LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); LS.load_level(f"/Game/Maps/{A}")
old = [x for x in AS.get_all_level_actors() if "lamp" in [str(t) for t in x.tags]]; AS.destroy_actors(old); n = lamps(A, AS); ok = LS.save_current_level(); U.log(f"BY {A} lamps {len(old)} -> {n} saved {ok}")
