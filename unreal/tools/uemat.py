"""Materials for NEW areas, import this inside Blender:  sys.path.insert(0, r"C:/Backyard/unreal/tools"); import uemat
Every material made here looks the same in Cycles and in Unreal, because Unreal gets the same maps and numbers.
  uemat.tile("TOWN_brick_red", "red_brick_04", size=2.0, tint=(1,.9,.85))       Poly Haven texture, tiles over the mesh's active UV. UV unit = 1 metre, so size=2.0 repeats every 2 m
  uemat.tile("TOWN_sign", files=dict(base=".../a.png", orm=".../b.png", n=".../c_dx.png"), size=1)   own files. orm = R ambient occlusion, G roughness, B metal. n = DirectX normal (green down)
  uemat.flat("TOWN_paint", (r,g,b), rough=.5, metal=0)                          plain colour as a tile material (linear rgb)
  uemat.glass("TOWN_window", rough=.02)
  uemat.glow("TOWN_lamp", (1,.85,.6), strength=4, tex=None)                      glows: bulbs, shades, tubes, signs. Real lamps: world/lights/AREA.json, see lamps() in ue_area.py
  uemat.kind(mat, "atlas" | "vc" | "leaf")                                      your own node material: baked to a texture atlas, to vertex colours, or leaf texture x tint
  uemat.box_uv(obj)                                                             metre UVs by dominant face direction. Tile materials need metre UVs
  uemat.metre_uv_check(obj)                                                     prints the texel stretch, 1.0 = right
Optional corner or point colour attribute "Col" (linear, 0..1) multiplies a tile material's colour: use it for dirt, damp and sun-bleach, it is what keeps big walls from looking fake."""
import bpy, json, os, subprocess, sys, numpy as np
ROOT = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); T = ROOT + "/unreal/tools"
def ph(id, res="2k"):
    d = f"{ROOT}/assets/ph/{id}"
    def find(*k): return next((f"{d}/{f}" for f in sorted(os.listdir(d)) if f"_{res}." in f and any(x in f.lower() for x in k)), None) if os.path.isdir(d) else None
    if not (find("_diff", "_col") and find("nor_dx") and find("_arm_")): subprocess.run([PY, T + "/ph.py", "texture", id, res], check=True)
    return dict(base=find("_diff", "_col"), orm=find("_arm_"), n=find("nor_dx"))
PY = os.environ.get("BYPY", "C:/Python314/python.exe")
def _new(name):
    m = bpy.data.materials.get(name) or bpy.data.materials.new(name); m.use_nodes = True; m.node_tree.nodes.clear(); return m
def tile(name, id=None, res="2k", size=2.0, tint=(1, 1, 1), rough_mul=1.0, rough_add=0.0, metal=1.0, bump=1.0, var=.08, var_size=1.8, files=None):
    f = files or (ph(id, res) if id else {}); m = _new(name); t = m.node_tree; N, L = t.nodes, t.links; m["ue"] = "tile"
    m["tile"] = json.dumps(dict(f, tile=1 / size, tint=list(tint), rough_mul=rough_mul, rough_add=rough_add, metal=metal, bump=bump, var=var, var_size=var_size * 100)); o = N.new("ShaderNodeOutputMaterial"); p = N.new("ShaderNodeBsdfPrincipled"); L.new(p.outputs[0], o.inputs[0]); uv = N.new("ShaderNodeUVMap"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / size,) * 3; L.new(uv.outputs[0], mp.inputs[0])
    def img(k, cs):
        if not f.get(k): return None
        i = N.new("ShaderNodeTexImage"); i.image = bpy.data.images.load(f[k], check_existing=True); i.image.colorspace_settings.name = cs; L.new(mp.outputs[0], i.inputs[0]); return i
    def mul(a, b):
        x = N.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; s = [i for i in x.inputs if i.type == "RGBA"]
        for q, v in zip(s, (a, b)):
            if hasattr(v, "is_linked"): L.new(v, q)
            else: q.default_value = v
        return next(q for q in x.outputs if q.type == "RGBA")
    b, r, n = img("base", "sRGB"), img("orm", "Non-Color"), img("n", "Non-Color"); at = N.new("ShaderNodeAttribute"); at.attribute_name = "Col"; at.attribute_type = "GEOMETRY"
    c = mul(b.outputs[0] if b else (1, 1, 1, 1), (*tint, 1)); L.new(c, p.inputs["Base Color"]); m["has_col"] = 0; m["col_nodes"] = json.dumps([c.node.name, at.name])
    if r:
        s = N.new("ShaderNodeSeparateColor"); L.new(r.outputs[0], s.inputs[0]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY_ADD"; k.use_clamp = True; k.inputs[1].default_value = rough_mul; k.inputs[2].default_value = rough_add; L.new(s.outputs[1], k.inputs[0]); L.new(k.outputs[0], p.inputs["Roughness"]); k = N.new("ShaderNodeMath"); k.operation = "MULTIPLY"; k.inputs[1].default_value = metal; L.new(s.outputs[2], k.inputs[0]); L.new(k.outputs[0], p.inputs["Metallic"])
    if n:                                                                       # DirectX -> Blender: flip green
        s = N.new("ShaderNodeSeparateColor"); L.new(n.outputs[0], s.inputs[0]); q = N.new("ShaderNodeMath"); q.operation = "SUBTRACT"; q.inputs[0].default_value = 1; L.new(s.outputs[1], q.inputs[1]); j = N.new("ShaderNodeCombineColor"); L.new(s.outputs[0], j.inputs[0]); L.new(q.outputs[0], j.inputs[1]); L.new(s.outputs[2], j.inputs[2]); k = N.new("ShaderNodeNormalMap"); k.inputs[0].default_value = bump; L.new(j.outputs[0], k.inputs[1]); L.new(k.outputs[0], p.inputs["Normal"])
    return m
def use_col(m):
    """call for tile materials whose meshes carry the Col attribute, so the Cycles preview shows it too (meshes without it would turn black)"""
    t = m.node_tree; a, b = json.loads(m["col_nodes"]); c = t.nodes[a]; x = t.nodes.new("ShaderNodeMix"); x.data_type = "RGBA"; x.blend_type = "MULTIPLY"; x.inputs[0].default_value = 1; s = [i for i in x.inputs if i.type == "RGBA"]; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); t.links.new(next(q for q in c.outputs if q.type == "RGBA"), s[0]); t.links.new(t.nodes[b].outputs["Color"], s[1]); t.links.new(next(q for q in x.outputs if q.type == "RGBA"), p.inputs["Base Color"]); return m
def flat(name, rgb, rough=.5, metal=0., var=.05):
    """plain colour. Writes a tiny orm picture so Unreal gets the exact roughness and metal"""
    d = ROOT + "/assets/flat"; os.makedirs(d, exist_ok=True); r, k = round(rough * 255), round(metal * 255); f = f"{d}/orm_{r}_{k}.png"
    if not os.path.exists(f):
        i = bpy.data.images.new("flat", 8, 8); i.colorspace_settings.name = "Non-Color"; i.pixels.foreach_set(np.tile(np.array([1, r / 255, k / 255, 1], np.float32), 64)); i.filepath_raw = f; i.file_format = "PNG"; i.save(); bpy.data.images.remove(i)
    return tile(name, files=dict(orm=f), size=1, tint=rgb, var=var)
def glow(name, rgb=(1, .85, .6), strength=4., tex=None, size=1., rough=.4):
    """lamp shades, bulbs, tubes, lit signs, screens. strength = radiance in film units: sky 3, sunlit white wall 16, lamp shade by day 3-6, tube 10-20. tex = picture multiplied in (metre UVs / size). It lights its surroundings a little through Lumen; real light comes from world/lights/AREA.json"""
    m = tile(name, files=dict(base=tex) if tex else {}, size=size, tint=(.6, .6, .6), rough_mul=0, rough_add=rough, var=0); d = json.loads(m["tile"]); d["parent"] = "/Game/Core/M_Glow"; d["num"] = dict(strength=strength); d["vec"] = dict(glow=[*rgb, 1]); m["tile"] = json.dumps(d)
    p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); p.inputs["Emission Color"].default_value = (*rgb, 1); p.inputs["Emission Strength"].default_value = strength; t = next((n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"), None)
    if t: m.node_tree.links.new(t.outputs[0], p.inputs["Emission Color"])
    return m
def glass(name, rough=.02, col=(.9, .95, .93)):
    m = _new(name); t = m.node_tree; o = t.nodes.new("ShaderNodeOutputMaterial"); p = t.nodes.new("ShaderNodeBsdfPrincipled"); t.links.new(p.outputs[0], o.inputs[0]); p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Transmission Weight"].default_value = 1; p.inputs["Roughness"].default_value = rough; p.inputs["IOR"].default_value = 1.1; m["ue"] = "glass"; return m
def kind(m, k): assert k in ("atlas", "vc", "leaf"); m["ue"] = k; return m
def box_uv(o, name="UVMap"):
    me = o.data; uv = me.uv_layers.get(name) or me.uv_layers.new(name=name); uv.active = uv.active_render = True; nl = len(me.loops); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", co); co = co.reshape(-1, 3) * np.array(o.matrix_world.to_scale(), np.float32); vi = np.empty(nl, np.int32); me.loops.foreach_get("vertex_index", vi); no = np.empty(len(me.polygons) * 3, np.float32); me.polygons.foreach_get("normal", no); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt)
    ax = np.repeat(np.abs(no.reshape(-1, 3)).argmax(1), lt); p = co[vi]; u = np.where(ax == 0, p[:, 1], p[:, 0]); v = np.where(ax == 2, p[:, 1], p[:, 2]); uv.uv.foreach_set("vector", np.stack([u, v], 1).astype(np.float32).ravel())
def metre_uv_check(o):
    me = o.data; me.calc_loop_triangles(); uv = me.uv_layers.active.uv; r = []
    for t in list(me.loop_triangles)[:2000]:
        a, b, c = (uv[i].vector for i in t.loops); u = abs((b.x - a.x) * (c.y - a.y) - (c.x - a.x) * (b.y - a.y)) / 2
        if t.area > 1e-6: r.append((u / t.area) ** .5)
    print("uv scale", o.name, "median", round(float(np.median(r)), 3), "p5", round(float(np.percentile(r, 5)), 3), "p95", round(float(np.percentile(r, 95)), 3)); return r
