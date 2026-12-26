"""takes the old house S5 (house, fence, car, bins, plants pots ...) out of the level STREET: its place belongs to level HH_S5 now. Runs in a chain:  ./hero.sh HOME - ../../world/src/STREET/hero/ue_drop_s5.py
Only the level file changes, a new full import of STREET brings the old house back until lots.py leaves S5 out"""
import unreal as U
LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); LS.load_level("/Game/Maps/STREET"); gone, inst = [], 0
IN = lambda p: -1290 < p.x < 1095 and 2962 < p.y < 5040
for a in list(AS.get_all_level_actors()):
    if "by" not in [str(t) for t in a.tags]: continue
    n = a.get_actor_label()
    if "_S5_" in n or n.endswith("_S5"): gone.append(n); AS.destroy_actor(a); continue
    for c in a.get_components_by_class(U.InstancedStaticMeshComponent):
        BOX = (lambda p: -1290 < p.x < 1095 and 2560 < p.y < 2962) if "mailbox" in n else (lambda p: False)      # the brick letter box "155" on the verge: this house has its box on the wall
        if "car" in n or "plate" in n: BOX = lambda p: 8400 < p.x < 14200 and 27400 < p.y < 29300                                   # Main Street before the grocer: the cars of HS_CARS stand there
        k = [i for i in range(c.get_instance_count()) if IN(c.get_instance_transform(i, True).translation) or BOX(c.get_instance_transform(i, True).translation)]
        if k: a.modify(); c.modify(); inst += len(k); U.log(f"BY S5 {n} minus {len(k)} of {c.get_instance_count()}"); [c.remove_instance(i) for i in reversed(k)]
LS.save_current_level(); U.log(f"BY S5 out of STREET: {len(gone)} actors {gone}, {inst} instances"); U.log("BY actors S5 removed")
