"""look at a raw GLB with sun and sky at real size.  ./bl.sh - ../../world/src/STREET/hero/glbview.py UID length rz NAME dist height side [NAME ...]   side = degrees around the car (0 front +y)   -> checks/STREET/cars/raw_NAME.jpg"""
import bpy, sys, math; from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--") + 1:]; uid, L, rz = a[0], float(a[1]), float(a[2]); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
bpy.ops.import_scene.gltf(filepath=f"C:/Backyard/assets/other/objaverse/{uid}.glb"); O = [o for o in S.objects if o.type == "MESH"]; bpy.context.view_layer.update()
def box(): P = [o.matrix_world @ Vector(c) for o in O for c in o.bound_box]; return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])
lo, hi = box(); d = hi - lo; print("BY size", d); s = L / max(d.x, d.y); T = Matrix.Rotation(math.radians(rz), 4, "Z") @ Matrix.Scale(s, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
for o in [o for o in S.objects if o.parent is None]: o.matrix_world = T @ o.matrix_world
bpy.context.view_layer.update(); lo, hi = box(); print("BY now", lo, hi, "tris", sum(len(o.data.loop_triangles) or len(o.data.polygons) for o in O))
S.render.engine = "CYCLES"; S.cycles.samples = 40; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 960, 640; S.render.image_settings.file_format = "JPEG"
try: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(q, "use", True) for q in p.devices]; S.cycles.device = "GPU"
except Exception as e: print("BY cpu", e)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.45, .62, .95, 1); b.inputs[1].default_value = .9
l = bpy.data.lights.new("s", "SUN"); l.energy = 4.2; l.angle = .01; l.color = (1, .9, .76); o = bpy.data.objects.new("s", l); S.collection.objects.link(o); o.rotation_euler = Vector((-.45, .62, .64)).to_track_quat("Z", "Y").to_euler()
bpy.ops.mesh.primitive_plane_add(size=60); m = bpy.data.materials.new("g"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.12, .12, .12, 1); bpy.context.object.data.materials.append(m)
for i in range(4 - 1, len(a) - 3, 4):
    n, D, h, si = a[i], float(a[i + 1]), float(a[i + 2]), math.radians(float(a[i + 3])); u = Vector((math.sin(si), math.cos(si), 0)); e = u.x * (hi.x - lo.x) / 2, u.y * (hi.y - lo.y) / 2; tip = Vector((e[0], e[1], .8)); c = bpy.data.cameras.new(n); c.angle = math.radians(62); c.clip_start = .02; q = bpy.data.objects.new(n, c); S.collection.objects.link(q); q.location = tip + u * D + Vector((0, 0, h - .8)); q.rotation_euler = (tip - q.location).to_track_quat("-Z", "Y").to_euler(); S.camera = q
    S.render.filepath = f"C:/Backyard/checks/STREET/cars/raw_{n}.jpg"; bpy.ops.render.render(write_still=True); print("BY raw", n)
