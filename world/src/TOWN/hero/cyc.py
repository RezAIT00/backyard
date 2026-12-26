"""Cycles look with the film's sun, its sky picture and its eye (AgX, exposure 2^EV). Import and call shoot(cams, out, w, spp)"""
import bpy, math, json, numpy as np; from mathutils import Vector, Matrix
R = "C:/Backyard/"
def dirt_mask(t, L, mx, k, tex=None):
    """the same sum as LIGHT's M_Glass (ue_materials.py), so that the dust looks here as it will in the game"""
    i = t.nodes.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(tex or R + "assets/light/glass_dirt.png", check_existing=True); i.image.colorspace_settings.name = "sRGB" if tex else "Non-Color"; s = t.nodes.new("ShaderNodeSeparateColor"); L.new(i.outputs[0], s.inputs[0]); v = None
    def ma(op, a, b):
        x = t.nodes.new("ShaderNodeMath"); x.operation = op
        for q, w in zip(x.inputs, (a, b)): (L.new(w, q) if hasattr(w, "is_linked") else setattr(q, "default_value", w))
        return x.outputs[0]
    for o, w in zip(s.outputs, (.055, .05, .09)): e = ma("MULTIPLY", o, w); v = e if v is None else ma("ADD", v, e)
    g = t.nodes.new("ShaderNodeNewGeometry"); d = t.nodes.new("ShaderNodeVectorMath"); d.operation = "DOT_PRODUCT"; L.new(g.outputs["Incoming"], d.inputs[0]); L.new(g.outputs["Normal"], d.inputs[1]); L.new(ma("MINIMUM", ma("MULTIPLY", ma("DIVIDE", ma("ADD", v, .0025), ma("MAXIMUM", ma("ABSOLUTE", d.outputs["Value"], 0), .18)), k), .6), mx.inputs[0])
def setup(spp=48, w=1280, h=720):
    sc = bpy.context.scene; sc.render.engine = "CYCLES"; p = bpy.context.preferences.addons["cycles"].preferences; p.compute_device_type = "OPTIX"; p.refresh_devices()
    for d in p.devices: d.use = d.type == "OPTIX"
    sc.cycles.device = "GPU"; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.denoiser = "OPENIMAGEDENOISE"; sc.cycles.max_bounces = 8; sc.cycles.transparent_max_bounces = 16; sc.cycles.sample_clamp_indirect = 60; sc.render.use_persistent_data = True; sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100; sc.view_settings.view_transform = "AgX"
    if "SUN" not in bpy.data.objects:
        l = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", "SUN")); l.data.energy = 60; l.data.angle = .0093; l.data.color = (1, .905, .77); az, el = math.radians(32), math.radians(35); l.rotation_euler = Vector((-math.sin(az) * math.cos(el), math.cos(az) * math.cos(el), math.sin(el))).to_track_quat("Z", "Y").to_euler(); sc.collection.objects.link(l)
        W = bpy.data.worlds.new("W"); sc.world = W; W.use_nodes = True; t = W.node_tree; b = next(n for n in t.nodes if n.type == "BACKGROUND"); e = t.nodes.new("ShaderNodeTexEnvironment"); e.image = bpy.data.images.load(R + "scene/backyard-pov-scene/assets/light/sky.exr", check_existing=True); t.links.new(e.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1.
        for m in bpy.data.materials:                                  # panes: clear with real reflections
            if m.get("ue") == "glass" and m.node_tree and not m.get("cyc") and not m.library:          # linked materials cannot take a local picture
                m["cyc"] = 1; t = m.node_tree; o = next(x for x in t.nodes if x.type == "OUTPUT_MATERIAL"); q = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED"); a, g, mx, f = t.nodes.new("ShaderNodeBsdfTransparent"), t.nodes.new("ShaderNodeBsdfGlossy"), t.nodes.new("ShaderNodeMixShader"), t.nodes.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.75; g.inputs["Roughness"].default_value = .0; a.inputs[0].default_value = (.86, .89, .87, 1)
                L = t.links; L.new(f.outputs[0], mx.inputs[0]); L.new(a.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); df = t.nodes.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (.5, .47, .4, 1); m2 = t.nodes.new("ShaderNodeMixShader"); dirt_mask(t, L, m2, json.loads(m.get("own", "{}")).get("num", {}).get("dirt", 1.), json.loads(m.get("own", "{}")).get("tex", {}).get("dirt_tex")); L.new(mx.outputs[0], m2.inputs[1]); L.new(df.outputs[0], m2.inputs[2]); L.new(m2.outputs[0], o.inputs[0])
    c = bpy.data.objects.get("CAM") or bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM"))
    if c.name not in sc.collection.objects: sc.collection.objects.link(c)
    sc.camera = c; c.data.clip_start = .02; c.data.clip_end = 900; return sc, c
def shoot(cams, out, spp=48, w=1280, h=720):
    sc, c = setup(spp, w, h)
    for n, k in cams.items():
        p = Vector(k["pos"]); c.location = p; c.rotation_euler = (Vector(k["to"]) - p).to_track_quat("-Z", "Y").to_euler(); c.data.angle = math.radians(k.get("fov", 78)); sc.view_settings.exposure = k.get("ev", -2.6); sc.render.image_settings.file_format = "JPEG"; sc.render.image_settings.quality = 93; sc.render.filepath = f"{out}{n}.jpg"; bpy.ops.render.render(write_still=True); print("SHOT", n, flush=True)
