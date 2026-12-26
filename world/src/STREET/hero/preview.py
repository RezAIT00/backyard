"""quick close-ups of my own blend with sun and sky.  ./bl.sh ../../world/blend/HH_S5.blend ../../world/src/STREET/hero/preview.py NAME x y z tx ty tz hfov [NAME ...]   -> checks/STREET/hero/pv_NAME.jpg (heights above plan.z)"""
import bpy, sys, math; sys.path.insert(0, "C:/Backyard/world"); import plan; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 960, 640; S.render.image_settings.file_format = "JPEG"
try: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"
except Exception as e: print("BY cpu", e)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (.45, .62, .95, 1); b.inputs[1].default_value = .9
l = bpy.data.lights.new("s", "SUN"); l.energy = 4.2; l.angle = .01; l.color = (1, .9, .76); o = bpy.data.objects.new("s", l); S.collection.objects.link(o); o.rotation_euler = Vector((-.45, .62, .64)).to_track_quat("Z", "Y").to_euler()
g = bpy.data.meshes.new("g"); g.from_pydata([(-13, -45, plan.z(-1, -34) - .02), (11, -45, plan.z(-1, -34) - .02), (11, -20, plan.z(-1, -31) - .02), (-13, -20, plan.z(-1, -31) - .02)], [], [(0, 1, 2, 3)]); m = bpy.data.materials.new("g"); m.use_nodes = True; next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs[0].default_value = (.06, .11, .03, 1); g.materials.append(m); S.collection.objects.link(bpy.data.objects.new("g", g))
for mt in bpy.data.materials:                                                        # wear painted into the Col attribute times the texture, as in Unreal
    if not mt.use_nodes or mt.name == "g": continue
    T = mt.node_tree
    for p_ in [n for n in T.nodes if n.type == "BSDF_PRINCIPLED"]:
        inp = p_.inputs["Base Color"]; at = T.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; mu = T.nodes.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"
        if inp.is_linked: T.links.new(inp.links[0].from_socket, mu.inputs[0])
        else: mu.inputs[0].default_value = inp.default_value[:3]
        T.links.new(at.outputs["Color"], mu.inputs[1]); T.links.new(mu.outputs[0], inp)
for i in range(0, len(a) - 7, 8):
    n, (x, y, z, tx, ty, tz, h) = a[i], map(float, a[i + 1:i + 8]); c = bpy.data.cameras.new(n); c.angle = math.radians(h); c.clip_start = .02; q = bpy.data.objects.new(n, c); S.collection.objects.link(q); p = Vector((x, y, plan.z(x, y) + z)); q.location = p; q.rotation_euler = (Vector((tx, ty, plan.z(tx, ty) + tz)) - p).to_track_quat("-Z", "Y").to_euler(); S.camera = q
    S.render.filepath = f"C:/Backyard/checks/STREET/hero/pv_{n}.jpg"; bpy.ops.render.render(write_still=True); print("BY pv", n)
