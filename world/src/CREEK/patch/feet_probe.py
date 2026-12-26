import bpy, sys, numpy as np
sys.argv = [sys.argv[0], "--", "none"] if False else sys.argv
R = "C:/Backyard"; O = R + "/assets/other/objaverse/"; K = dict(t07="5741fb8e4fe6430f95b41f2e50066fee", t08="6d790f49abe145a29ddb30e3f082d6a2", t09="79e169c9dea74e6b9905d5cfb4b433ca", t15="eedbce8757f54374a5f1b7f34c3feead", t25="a4701fddd2a248bd87c38e1aecf90526", beech="370e9dc12784494f9166f8be12c44ef6", mossy="f2bebd100dc94f9c8745a47dcf004661", pine="481dec023faa4edd900784f7862e9e1a", birch="6fdbf160d2ee4e058da7b16d4443f33c", hon="420e9076623e4806bbe4d30853bb3bff")
for o in list(bpy.data.objects): bpy.data.objects.remove(o)
for k in K:
    bpy.ops.import_scene.gltf(filepath=O + K[k] + ".glb"); P = []; ms = [o for o in bpy.data.objects if o.type == "MESH"]
    for o in ms: a = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", a); m = np.array(o.matrix_world); P.append(a.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3])
    P = np.concatenate(P); lo, hi = P.min(0), P.max(0); H = hi[2] - lo[2]; print("BY", k, "H", round(float(H), 2), "x", lo.round(2).tolist(), hi.round(2).tolist(), "imgs", len(bpy.data.images))
    for f in np.arange(.05, 1, .075):
        q = P[np.abs(P[:, 2] - lo[2] - f * H) < .01 * H]
        if len(q) < 20: continue
        c = np.median(q[:, :2], 0); r = np.hypot(*(q[:, :2] - c).T); print("BY   ", round(float(f), 3), len(q), "c", c.round(2).tolist(), "r10/50/90", np.percentile(r, [10, 50, 90]).round(2).tolist())
    np.savez(R + f"/checks/CREEK/crops/feetpts_{k}.npz", P=P[::10].astype("f4"))
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    bpy.data.orphans_purge(do_recursive=True)
