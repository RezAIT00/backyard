"""ue_main.py MAPNAME [AREA...]   assembles a map out of area levels, every level always loaded. No areas = all of them. Light, sky and exposure live in the LIGHT level (ue_light.py)."""
import sys, os, unreal as U
EA = U.EditorAssetLibrary; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); a = sys.argv[1:]; name = a[0] if a and a[0] != "x" else "Main"; want = a[1:]
D = os.path.join(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()), "Maps"); U.AssetRegistryHelpers.get_asset_registry().scan_paths_synchronous(["/Game/Maps"], True)
old = os.path.join(D, name + ".umap")
if not LS.new_level("/Game/Maps/" + name, False):                          # an old map of that name is in the way (main.sh removes it before, ue_chain.py cannot)
    if os.path.exists(old): os.remove(old)
    if not LS.new_level("/Game/Maps/" + name, False):
        if U.EditorAssetLibrary.does_asset_exist("/Game/Maps/" + name): U.EditorAssetLibrary.delete_asset("/Game/Maps/" + name)
        if not LS.new_level("/Game/Maps/" + name, False): raise RuntimeError(f"no new level {name}, an old one is in the way")
W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); p = AS.spawn_actor_from_class(U.PlayerStart, U.Vector(0, 200, 100), U.Rotator(roll=0, pitch=0, yaw=-90))
for f in sorted(os.listdir(D)):
    n = f[:-5]
    if not f.endswith(".umap") or n == "Main" or n.startswith("Test_") or n == "TEST" or (want and n not in want + ["LIGHT"]): continue
    x = U.EditorLevelUtils.add_level_to_world(W, "/Game/Maps/" + n, U.LevelStreamingAlwaysLoaded); U.log(f"BY {name} + {n} {'ok' if x else 'FAILED'}")
LS.save_all_dirty_levels(); U.log(f"BY {name} done")
