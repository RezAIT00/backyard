import unreal as U,sys
U.get_editor_subsystem(U.LevelEditorSubsystem).load_level(sys.argv[1])
for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
    if isinstance(a,U.StaticMeshActor) and "dome" not in a.get_actor_label(): continue
    U.log(f"BY {a.get_class().get_name()} {a.get_actor_label()} {a.get_actor_location()} {a.get_actor_scale3d()}")
m=U.EditorAssetLibrary.load_asset("/Game/LIGHT/M_Sky"); U.log(f"BY {m} {m.get_editor_property('is_sky')} {m.get_editor_property('shading_model')}")
