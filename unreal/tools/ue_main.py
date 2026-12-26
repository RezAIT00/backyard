"""ue_main.py MAPNAME [AREA...]   assembles a map out of area levels, every level always loaded. No areas = all of them. Light, sky and exposure live in the LIGHT level (ue_light.py)."""
import sys, os, unreal as U
EA = U.EditorAssetLibrary; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); a = sys.argv[1:]; name = a[0] if a and a[0] != "x" else "Main"; want = a[1:]
D = os.path.join(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()), "Maps"); U.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/Game/Maps"], True)
B = U.EditorLoadingAndSavingUtils; B.new_blank_map(False)      # built in memory and written ONCE, complete, at the end: before, an empty map lay on the disk for a minute and every picture taken meanwhile was black
W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); p = AS.spawn_actor_from_class(U.PlayerStart, U.Vector(0, 200, 100), U.Rotator(roll=0, pitch=0, yaw=-90))
for f in sorted(os.listdir(D)):
    n = f[:-5]
    if not f.endswith(".umap") or n == "Main" or n.startswith("Test_") or n == "TEST" or (want and n not in want + ["LIGHT"]): continue
    x = U.EditorLevelUtils.add_level_to_world(W, "/Game/Maps/" + n, U.LevelStreamingAlwaysLoaded); U.log(f"BY {name} + {n} {'ok' if x else 'FAILED'}")
import time
for i in range(40):                                                        # a running game may hold the old file for a moment
    if B.save_map(W, "/Game/Maps/" + name): U.log(f"BY {name} done"); break
    time.sleep(3)
else: raise RuntimeError(f"map {name} not saved, the old one is still there")
