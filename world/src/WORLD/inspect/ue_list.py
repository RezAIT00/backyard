"""ue_list.py LEVEL LEVEL ...   writes what a level really holds: checks/WORLD/inspect/levels/LEVEL.json = [mesh path, label, visible, instances, [x y z rx ry rz sx sy sz], materials, start of its copies in LEVEL.xf (float32, 10 each: place, quaternion, scale; -1 = more than 30000, see the .inst file)]. Reads only, saves nothing."""
import unreal as U, sys, json, os, time, array
OUT = "C:/Backyard/checks/WORLD/inspect/levels"; os.makedirs(OUT, exist_ok=True); LS = U.get_editor_subsystem(U.LevelEditorSubsystem)
for L in sys.argv[1:]:
    t0 = time.time()
    if not LS.load_level("/Game/Maps/" + L): U.log("BY cannot open " + L); continue
    R = []; A = array.array('f')
    for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors():
        for c in a.get_components_by_class(U.StaticMeshComponent):
            m = c.get_editor_property("static_mesh")
            if not m: continue
            x = c.get_world_transform(); p, r, s = x.translation, x.rotation.rotator(), x.scale3d; n = c.get_instance_count() if isinstance(c, U.InstancedStaticMeshComponent) else 0
            vis = bool(c.get_editor_property("visible")) and not c.get_editor_property("hidden_in_game") and not a.get_editor_property("hidden")
            at = -1
            if 0 < n <= 30000:
                at = len(A)
                for i in range(n): q = c.get_instance_transform(i, True); a_, b_, d_ = q.translation, q.rotation, q.scale3d; A.extend((a_.x, a_.y, a_.z, b_.x, b_.y, b_.z, b_.w, d_.x, d_.y, d_.z))
            R.append([m.get_path_name().split(".")[0], a.get_actor_label(), vis, n, [round(v, 4) for v in (p.x, p.y, p.z, r.roll, r.pitch, r.yaw, s.x, s.y, s.z)], [str(q.get_name()) if q else "" for q in c.get_materials()], at])
    O = [[a.get_class().get_name(), a.get_actor_label()] for a in U.get_editor_subsystem(U.EditorActorSubsystem).get_all_level_actors() if not a.get_components_by_class(U.StaticMeshComponent)]
    A.tofile(open(f"{OUT}/{L}.xf", "wb")); json.dump(dict(mesh=R, other=O), open(f"{OUT}/{L}.json", "w")); U.log(f"BY list {L} {len(R)} meshes {sum(not r[2] for r in R)} hidden, {len(O)} other, {time.time() - t0:.0f} s")
