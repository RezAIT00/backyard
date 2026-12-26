"""./bl.sh - ../../world/src/STREET/prev.py OUTPREFIX label:x,y,lookx,looky[,pitch[,hfov]] ...    quick Cycles look at world/blend/STREET.blend from eye height, no Unreal needed"""
import sys, os, math; H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, os.path.join(H, "../..")]; import bpy, numpy as np, plan
from mathutils import Matrix, Vector
a = sys.argv[sys.argv.index("--") + 1:]; bpy.ops.wm.open_mainfile(filepath=os.path.join(H, "../../blend/STREET.blend")); S = bpy.context.scene; sys.path.insert(0, os.path.join(H, "../../../unreal/tools")); import uemat
for m in bpy.data.materials:
    try: uemat.use_col(m)
    except Exception: pass
V = [(q.split(":")[0], [float(v) for v in q.split(":")[1].split(",")]) for q in a[1:]]; out = os.path.abspath(a[0])
def near(o): t = o.matrix_world.translation; bb = [o.matrix_world @ Vector(c) for c in (o.bound_box[0], o.bound_box[6])]; return any(min(bb[0].x, bb[1].x) - 45 < v[0] < max(bb[0].x, bb[1].x) + 45 and min(bb[0].y, bb[1].y) - 45 < v[1] < max(bb[0].y, bb[1].y) + 45 for _, v in V)
for o in list(bpy.data.objects):
    if not near(o): o.hide_render = True
g = np.arange(-60, 60.1, 1.); gm = bpy.data.materials.new("g"); gm.use_nodes = True; p = next(n for n in gm.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Base Color"].default_value = (.05, .08, .02, 1); p.inputs["Roughness"].default_value = .9
seen = []
for _, v in V:
    if any(abs(v[0] - p[0]) < 45 and abs(v[1] - p[1]) < 45 for p in seen): continue
    seen.append(v); X, Y = np.meshgrid(g + v[0], g + v[1]); Z = plan.z(X.ravel(), Y.ravel()) - .004 * len(seen); n = len(g); i = np.arange(n * n).reshape(n, n); me = bpy.data.meshes.new("g"); me.from_pydata(np.stack([X.ravel(), Y.ravel(), Z], 1).tolist(), [], np.stack([i[:-1, :-1], i[:-1, 1:], i[1:, 1:], i[1:, :-1]], -1).reshape(-1, 4).tolist()); me.materials.append(gm); S.collection.objects.link(bpy.data.objects.new("g", me))
w = bpy.data.worlds.new("w"); S.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); sk = w.node_tree.nodes.new("ShaderNodeTexSky"); sk.sun_disc = False; sk.sun_elevation = math.radians(35); w.node_tree.links.new(sk.outputs[0], bg.inputs[0]); bg.inputs[1].default_value = .16
s = bpy.data.lights.new("s", "SUN"); s.energy = 4.2; s.angle = .01; s.color = (1, .93, .82); so = bpy.data.objects.new("s", s); az = math.radians(32); d = Vector((-math.sin(az) * math.cos(.61), math.cos(az) * math.cos(.61), math.sin(.61))); so.rotation_euler = d.to_track_quat("Z", "Y").to_euler(); S.collection.objects.link(so)
S.render.engine = "CYCLES"; S.cycles.samples = 48; S.cycles.use_denoising = True; S.cycles.max_bounces = 6; S.render.resolution_x, S.render.resolution_y = 1600, 900; S.render.image_settings.file_format = "JPEG"; S.render.use_persistent_data = True; S.view_settings.exposure = .3
try: P = bpy.context.preferences.addons["cycles"].preferences; P.compute_device_type = "OPTIX"; P.get_devices(); [setattr(q, "use", True) for q in P.devices]; S.cycles.device = "GPU"
except Exception as e: print(e)
c = bpy.data.cameras.new("c"); c.sensor_width = 36; c.clip_start = .05; co = bpy.data.objects.new("c", c); S.collection.objects.link(co); S.camera = co
for l, v in V:
    x, y, lx, ly = v[:4]; pt = v[4] if len(v) > 4 else 0; c.lens = 18 / math.tan(math.radians((v[5] if len(v) > 5 else 78) / 2)); co.location = (x, y, float(plan.z(x, y)) + 1.68); f = Vector((lx - x, ly - y, math.tan(pt) * math.hypot(lx - x, ly - y))); co.rotation_euler = f.to_track_quat("-Z", "Y").to_euler(); S.render.filepath = f"{out}_{l}.jpg"; bpy.ops.render.render(write_still=True); print("BY", l)
