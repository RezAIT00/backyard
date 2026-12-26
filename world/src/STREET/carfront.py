"""./bl.sh - ../../world/src/STREET/carfront.py OUT.jpg   nose and tail of every car type close up, to look for badges; lists small loose parts near the middle"""
import sys, os, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../../../unreal/tools")]; import bpy, bmesh, numpy as np
from mathutils import Vector
import uemat
bpy.ops.wm.open_mainfile(filepath=H + "/cars.blend"); S = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; T = "pickup90 crewcab sedan60 sedan80 hatch stepside van suv".split()
for m in bpy.data.materials:
    try: uemat.use_col(m)
    except Exception: pass
for i, t in enumerate(T):
    for g in ("solid", "glass"):
        me = bpy.data.meshes.get(f"CAR_{t}_{g}")
        if not me: continue
        o = bpy.data.objects.new(t + g, me); S.collection.objects.link(o); o.location = (i * 3.2, 0, 0); o2 = bpy.data.objects.new(t + g + "b", me); S.collection.objects.link(o2); o2.location = (i * 3.2, 30, 0); o2.rotation_euler = (0, 0, math.pi)
    me = bpy.data.meshes[f"CAR_{t}_solid"]; bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); seen = set(); L = []
    for v in bm.verts:
        if v in seen: continue
        st, c = [v], []; seen.add(v)
        while st:
            a = st.pop(); c.append(a)
            for e in a.link_edges:
                b = e.other_vert(a)
                if b not in seen: seen.add(b); st.append(b)
        P = np.array([q.co for q in c]); lo, hi = P.min(0), P.max(0); d = hi - lo
        if abs((lo[0] + hi[0]) / 2) < .25 and d[0] < .5 and d[2] < .3 and abs(lo[1] + hi[1]) / 2 > 1.3 and lo[2] > .45: L.append((np.round((lo + hi) / 2, 2).tolist(), np.round(d, 2).tolist(), len(c)))
    print("BY", t, L[:14]); bm.free()
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; next(n for n in w.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.8, .85, .9, 1); s = bpy.data.lights.new("s", "SUN"); s.energy = 2.5; so = bpy.data.objects.new("s", s); so.rotation_euler = (.9, .2, .3); S.collection.objects.link(so)
S.render.engine = "CYCLES"; S.cycles.samples = 32; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 900, 560; S.render.image_settings.file_format = "JPEG"; S.render.use_persistent_data = True
try: P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(q, "use", True) for q in P.devices]; S.cycles.device = "GPU"
except Exception as e: print(e)
c = bpy.data.cameras.new("c"); co = bpy.data.objects.new("c", c); S.collection.objects.link(co); S.camera = co; c.lens = 38; out = os.path.abspath(sys.argv[sys.argv.index("--") + 1])
for i, t in enumerate(T):
    for j in (0, 1): co.location = (i * 3.2 + .5, -4.6 + 30 * j, 1.35); co.rotation_euler = (Vector((i * 3.2, -2 + 30 * j, .8)) - co.location).to_track_quat("-Z", "Y").to_euler(); S.render.filepath = f"{out}_{t}_{j}.jpg"; bpy.ops.render.render(write_still=True)
print("BY done")
