import bpy, sys, numpy as np, time; sys.path.insert(0, r"C:/Backyard/world/src/STREET"); import mb
m = mb.MB(); m.bx(0, 1, 0, 1, 0, 1, "a"); m.cyl(3, 0, 0, 1, .3, "a"); m.tube([(0, 0, 3), (1, 0, 3), (1, 1, 4)], .1, "a"); m.beam((0, 0, 5), (1, 1, 6), .1, .2, "a"); m.sweep([(0, 0), (.1, 0), (.1, .1), (0, .1)], [(0, 0, 7), (1, 0, 7), (1, 1, 7)], "a", closed=True); m.lathe([(0, 0), (.2, 0), (.2, .3)], "a", x=5)
t = time.time(); b = np.random.rand(20000, 6); m.boxes(np.sort(b.reshape(-1, 3, 2), 2).reshape(-1, 6), "a"); me = m.mesh("x", {"a": bpy.data.materials.new("a")}); print("tris", m.tris(), time.time() - t)
no = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get("vector", no); no = no.reshape(-1, 3); (P, n, *_), (P3, n3, *_) = m.cat(); w = np.concatenate([n.reshape(-1, 3), n3.reshape(-1, 3)]); print("normal err", np.abs(no - w).max(1).mean(), np.abs(no - w).max())
# winding must agree with the normal
f = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); print("bad winding quads", ((f * n.mean(1)).sum(1) < -1e-9).sum(), "of", len(P)); f = np.cross(P3[:, 1] - P3[:, 0], P3[:, 2] - P3[:, 0]); print("bad tris", ((f * n3.mean(1)).sum(1) < -1e-12).sum(), len(P3))
