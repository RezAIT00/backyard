"""./bl.sh - ../../world/src/CREEK/peek.py PART[,PART] OUT.jpg cx cy cz dist yaw pitch [OUT2.jpg ...]    builds only some parts and renders them in Cycles, without touching CREEK.blend"""
import sys, math; sys.path.insert(0, r"C:/Backyard/world/src/CREEK"); import ck, bpy, importlib
a = sys.argv[sys.argv.index("--") + 1:]; ck.start(); [importlib.import_module("b_" + p).build() for p in a[0].split(",")]; import uemat
for m in bpy.data.materials:
    if m.get("ue") == "tile" and any("Col" in me.color_attributes for me in bpy.data.meshes if m.name in [q.name for q in me.materials if q]): uemat.use_col(m)
for m in bpy.data.materials:
    if m.get("ue") == "glass" and "Water" not in m.get("own", ""): q = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); q.inputs["Transmission Weight"].default_value = 0; at = m.node_tree.nodes.new("ShaderNodeAttribute"); at.attribute_name = "Col"; m.node_tree.links.new(at.outputs["Color"], q.inputs["Base Color"]); q.inputs["Roughness"].default_value = .6
sc = bpy.context.scene; cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); sc.collection.objects.link(cam); sc.camera = cam; cam.data.lens_unit = "FOV"; cam.data.angle = math.radians(66); w, h = 1280, 720
W = bpy.data.worlds.new("w"); sc.world = W; W.use_nodes = True; bg = next(n for n in W.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.7, .82, 1, 1); bg.inputs[1].default_value = .8; l = bpy.data.objects.new("s", bpy.data.lights.new("s", "SUN")); l.data.energy = 4; l.data.angle = .01; l.rotation_euler = (math.radians(55), 0, math.radians(32)); sc.collection.objects.link(l); bring = ck.bring; sc.view_settings.view_transform = "AgX"
for i in range(1, len(a) - 6, 7):
    q = a[i + 1]; cx, cy, cz, d, yaw, pit = map(float, [q.lstrip("s"), *a[i + 2:i + 7]])
    if q[0] == "s": import cground as g; x, y, hh = map(float, g.path_at(cx, cy)); cx, cy, cz, yaw = x, y, cz + float(g.gz(x, y)[0]), yaw + math.degrees(hh)      # sS off dz: on the path, yaw against the walking direction
    f = ck.Vector((math.cos(math.radians(yaw)) * math.cos(math.radians(pit)), math.sin(math.radians(yaw)) * math.cos(math.radians(pit)), math.sin(math.radians(pit)))); cam.location = ck.Vector((cx, cy, cz)) - f * d; cam.rotation_euler = f.to_track_quat("-Z", "Y").to_euler(); bring.render(a[i], w, h, 16)
