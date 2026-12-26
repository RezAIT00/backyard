"""Cycles look at the parked cars on WORLD's road. ./bl.sh ../../world/blend/HS_CARS.blend ../../world/src/STREET/hero/carlook.py CAR NAME x y z tx ty tz hfov [NAME ...]  (car's own frame, nose -y)   -> checks/STREET/cars/cy_NAME.jpg"""
import bpy, sys, math; sys.path.insert(0, "C:/Backyard/world/src/STREET/hero"); import numpy as np, cars_store as C; from mathutils import Vector
a = sys.argv[sys.argv.index("--") + 1:]; S = bpy.context.scene; S.render.engine = "CYCLES"; S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.resolution_x, S.render.resolution_y = 960, 640; S.render.image_settings.file_format = "JPEG"
try: p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.get_devices(); [setattr(d, "use", True) for d in p.devices]; S.cycles.device = "GPU"
except Exception as e: print("BY cpu", e)
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); t = w.node_tree; tc = t.nodes.new("ShaderNodeTexCoord"); sp = t.nodes.new("ShaderNodeSeparateXYZ"); r = t.nodes.new("ShaderNodeValToRGB"); t.links.new(tc.outputs["Generated"], sp.inputs[0]); t.links.new(sp.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0]); r.color_ramp.elements[0].color = (.16, .13, .11, 1); r.color_ramp.elements[0].position = .16; r.color_ramp.elements[1].color = (.16, .33, .75, 1); r.color_ramp.elements[1].position = 1; e = r.color_ramp.elements.new(.24); e.color = (.75, .82, .95, 1); b.inputs[1].default_value = 1.
l = bpy.data.lights.new("s", "SUN"); l.energy = 4.2; l.angle = .01; l.color = (1, .9, .76); o = bpy.data.objects.new("s", l); S.collection.objects.link(o); o.rotation_euler = Vector((-.35, -.62, .60)).to_track_quat("Z", "Y").to_euler()
T = C._T; me = bpy.data.meshes.new("road"); me.from_pydata(T.reshape(-1, 3).tolist(), [], np.arange(len(T) * 3).reshape(-1, 3).tolist()); m = bpy.data.materials.new("g"); m.use_nodes = True; q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Base Color"].default_value = (.11, .108, .105, 1); q.inputs["Roughness"].default_value = .85; me.materials.append(m); S.collection.objects.link(bpy.data.objects.new("road", me))
for mt in bpy.data.materials:
    if not mt.use_nodes or mt.name == "g": continue
    T_ = mt.node_tree
    for p_ in [n for n in T_.nodes if n.type == "BSDF_PRINCIPLED"]:
        inp = p_.inputs["Base Color"]; at = T_.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; mu = T_.nodes.new("ShaderNodeVectorMath"); mu.operation = "MULTIPLY"
        if inp.is_linked: T_.links.new(inp.links[0].from_socket, mu.inputs[0])
        else: mu.inputs[0].default_value = inp.default_value[:3]
        T_.links.new(at.outputs["Color"], mu.inputs[1]); T_.links.new(mu.outputs[0], inp)
M = bpy.data.objects["HS_CARS_" + a[0]].matrix_world
for i in range(1, len(a) - 7, 8):
    n, (x, y, z, tx, ty, tz, h) = a[i], map(float, a[i + 1:i + 8]); c = bpy.data.cameras.new(n); c.angle = math.radians(h); c.clip_start = .02; q = bpy.data.objects.new(n, c); S.collection.objects.link(q); p = M @ Vector((x, y, z)); q.location = p; q.rotation_euler = ((M @ Vector((tx, ty, tz))) - p).to_track_quat("-Z", "Y").to_euler(); S.camera = q; S.render.filepath = f"C:/Backyard/checks/STREET/cars/cy_{n}.jpg"; bpy.ops.render.render(write_still=True); print("BY cy", n)
