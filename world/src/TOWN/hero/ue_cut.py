"""Takes the old grocer, dime store and the old street furniture of the STORE patch out of the level TOWN, because HS_TOWN stands there now. Needed only until TOWN is built again (build.py leaves them out itself).
./ue.sh ue_chain.py CUT ../../world/src/TOWN/hero/ue_cut.py TOWN"""
import unreal as U, json
B = json.load(open(r"C:/Backyard/world/src/TOWN/hero/cut.json")); LS = U.get_editor_subsystem(U.LevelEditorSubsystem); AS = U.get_editor_subsystem(U.EditorActorSubsystem); LS.load_level("/Game/Maps/TOWN"); n = [0, 0]; seen = {}
def inside(p):
    x, y = p.x / 100, -p.y / 100
    for i in ("grocer", "dime"):
        b = B[i]; dx, dy = x - b["p0"][0], y - b["p0"][1]; u, v = dx * b["eu"][0] + dy * b["eu"][1], dx * b["ev"][0] + dy * b["ev"][1]
        if -.12 < u < b["W"] + (.0 if i == "grocer" else -.05) + .02 and -.9 < v < b["D"] + .7: return True
        if -.12 < u < b["W"] + (8.6 if i == "grocer" else 0) and -3.4 < v <= -.2 : return True                        # pavement in front
    return False
for a in list(AS.get_all_level_actors()):
    l = a.get_actor_label(); C = a.get_components_by_class(U.InstancedStaticMeshComponent)
    if C:
        for c in C:
            k = [i for i in range(c.get_instance_count()) if inside(c.get_instance_transform(i, True).translation)]
            if k: seen[c.static_mesh.get_name() if c.static_mesh else l] = len(k); c.remove_instances(k); n[1] += len(k)
    elif isinstance(a, U.Light) and 103.6 < a.get_actor_location().x / 100 < 138.7 and a.get_actor_location().y / 100 > 286.5: seen["lamps"] = seen.get("lamps", 0) + 1; AS.destroy_actor(a); n[0] += 1
    elif isinstance(a, U.StaticMeshActor) and (inside(a.get_actor_location()) or "TOWN_grocer" in l or "TOWN_dime" in l or "door_grocer" in l or l.startswith("TOWN_carpark")): seen[l] = 1; AS.destroy_actor(a); n[0] += 1
U.log(f"BY CUT actors {n[0]} instances {n[1]} " + str(seen)[:1500]); import os, time; f = r"C:/Backyard/unreal/Backyard/Content/Maps/TOWN.umap"; t0 = time.time() - 2          # another job may hold the level open: look at the file itself, not at the answer
for k in range(20):
    LS.save_current_level()
    if os.path.getmtime(f) >= t0: U.log("BY CUT saved"); break
    time.sleep(3)
else: U.log_error("BY CUT NOT SAVED: TOWN.umap is held open")
