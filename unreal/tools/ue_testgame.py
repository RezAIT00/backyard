"""/Game/Maps/Test_GAME = GAME's test course (area Test_KIT) + the light"""
import unreal as U
EA = U.EditorAssetLibrary; LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); LS.new_level("/Game/Maps/Test_GAME", False); W = U.get_editor_subsystem(U.UnrealEditorSubsystem).get_editor_world(); AS.spawn_actor_from_class(U.PlayerStart, U.Vector(0, 0, 100), U.Rotator(roll=0, pitch=0, yaw=0))
for n in ("Test_KIT", "LIGHT", "SOUND"):
    if EA.does_asset_exist("/Game/Maps/" + n): U.log(f"BY + {n} {bool(U.EditorLevelUtils.add_level_to_world(W, '/Game/Maps/' + n, U.LevelStreamingAlwaysLoaded))}")
LS.save_all_dirty_levels(); U.log("BY Test_GAME done")
