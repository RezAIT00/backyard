"""Master materials in /Game/Core. Rebuilt from this file, never edited by hand. Imported by ue_area.py; run alone to rebuild all."""
import unreal as U
ME = U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); EA = U.EditorAssetLibrary; MP = U.MaterialProperty; ST = U.MaterialSamplerType
class G:
    """tiny helper around the material graph"""
    def __init__(s, name, shading=None, blend=None, two=False, **props):
        p = "/Game/Core/" + name; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name, "/Game/Core", U.Material, U.MaterialFactoryNew()); s.p = p
        ME.delete_all_material_expressions(s.m); s.x = 0
        if shading: s.m.set_editor_property("shading_model", shading)
        if blend: s.m.set_editor_property("blend_mode", blend)
        s.m.set_editor_property("two_sided", two); s.m.set_editor_property("used_with_nanite", True); s.m.set_editor_property("used_with_instanced_static_meshes", True)
        for k, v in props.items(): s.m.set_editor_property(k, v)
    def n(s, cls, **p):
        s.x += 1; e = ME.create_material_expression(s.m, getattr(U, "MaterialExpression" + cls), -300 - 40 * (s.x % 30), 60 * s.x)
        for k, v in p.items(): e.set_editor_property(k, v)
        return e
    def link(s, a, b, i=""):
        a, o = a if isinstance(a, tuple) else (a, ""); assert ME.connect_material_expressions(a, o, b, i), (a, o, b, i); return b
    def op(s, cls, *a, **p):
        e = s.n(cls, **p); names = dict(Multiply="AB", Add="AB", Subtract="AB", Divide="AB", LinearInterpolate=("A", "B", "Alpha"), Power=("Base", "Exp"), Max="AB", Min="AB", AppendVector="AB", DotProduct="AB").get(cls, ("",))
        for x, i in zip(a, names): s.link(x, e, i)
        return e
    def c(s, *v): return s.n("Constant", r=v[0]) if len(v) == 1 else s.n("Constant3Vector", constant=U.LinearColor(*v, 1))
    def sp(s, name, d, group=""): return s.n("ScalarParameter", parameter_name=name, default_value=d, group=group)
    def vp(s, name, *d): return s.n("VectorParameter", parameter_name=name, default_value=U.LinearColor(*d))
    def tex(s, name, kind="Color", uv=None, default=None):
        d = default or dict(Color="/Engine/EngineResources/WhiteSquareTexture", LinearColor="/Game/Core/T_orm", Normal="/Game/Core/T_n", Masks="/Game/Core/T_orm")[kind]
        e = s.n("TextureSampleParameter2D", parameter_name=name, sampler_source=U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); t = EA.load_asset(d)
        if t: e.set_editor_property("texture", t)
        e.set_editor_property("sampler_type", getattr(ST, dict(Color="SAMPLERTYPE_COLOR", LinearColor="SAMPLERTYPE_LINEAR_COLOR", Normal="SAMPLERTYPE_NORMAL", Masks="SAMPLERTYPE_MASKS")[kind]))
        if uv: s.link(uv, e, "UVs")
        return e
    def hlsl(s, code, out=3, **ins):
        e = s.n("Custom", code=code, output_type={1: U.CustomMaterialOutputType.CMOT_FLOAT1, 2: U.CustomMaterialOutputType.CMOT_FLOAT2, 3: U.CustomMaterialOutputType.CMOT_FLOAT3, 4: U.CustomMaterialOutputType.CMOT_FLOAT4}[out])
        L = []
        for k in ins: ci = U.CustomInput(); ci.set_editor_property("input_name", k); L.append(ci)
        e.set_editor_property("inputs", L)
        for k, v in ins.items(): s.link(v, e, k)
        return e
    def out(s, a, prop):
        a, o = a if isinstance(a, tuple) else (a, ""); assert ME.connect_material_property(a, o, getattr(MP, "MP_" + prop)), prop
    def done(s): ME.recompile_material(s.m); EA.save_asset(s.p, False); return s.m
LIN = "float3 c=C.rgb; return lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c));"     # vertex colours are stored sRGB encoded in 8 bits
def make():
    SM = U.MaterialShadingModel; BM = U.BlendMode
    # baked atlas: base, orm (R translucency, G roughness, B metal), normal
    for name, cloth in (("M_Atlas", 0), ("M_AtlasCloth", 1)):
        g = G(name, SM.MSM_TWO_SIDED_FOLIAGE if cloth else SM.MSM_DEFAULT_LIT, two=True); b = g.tex("base"); o = g.tex("orm", "Masks"); n = g.tex("n", "Normal")
        g.out((b, "RGB"), "BASE_COLOR"); g.out((o, "G"), "ROUGHNESS"); g.out((o, "B"), "METALLIC"); g.out((n, "RGB"), "NORMAL")
        if cloth: g.out(g.op("Multiply", (b, "RGB"), (o, "R")), "SUBSURFACE_COLOR")
        g.done()
    # dense small things: colour and roughness per vertex
    g = G("M_VC", SM.MSM_DEFAULT_LIT, two=True); v = g.n("VertexColor"); g.out(g.hlsl(LIN, C=v), "BASE_COLOR"); g.out((v, "A"), "ROUGHNESS"); g.out(g.sp("metal", 0), "METALLIC"); g.done()
    # leaves: texture x vertex tint (stored / 4), light through the leaf, wind
    g = G("M_Leaf", SM.MSM_TWO_SIDED_FOLIAGE, BM.BLEND_MASKED, two=True); v = g.n("VertexColor"); t = g.tex("col"); tint = g.op("Multiply", g.hlsl(LIN, C=v), g.c(4)); b = g.op("Multiply", (t, "RGB"), tint)
    g.out(b, "BASE_COLOR"); tr = g.vp("trans", .25, .3, .05, 1); g.out(g.op("Multiply", (tr, ""), g.op("Multiply", g.op("Divide", (t, "RGB"), (g.vp("mean", .2, .2, .2, 1), "")), g.c(1))), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .55), "ROUGHNESS"); g.out(g.sp("spec", .4), "SPECULAR")
    a = g.tex("alpha", "LinearColor", default="/Engine/EngineResources/WhiteSquareTexture"); a.set_editor_property("sampler_type", ST.SAMPLERTYPE_COLOR); g.out((a, "R"), "OPACITY_MASK"); g.done()
    # window and drinking glass: thin, mostly reflection
    g = G("M_Glass", SM.MSM_DEFAULT_LIT, BM.BLEND_TRANSLUCENT, two=True, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); g.out(g.vp("col", .9, .95, .93, 1), "BASE_COLOR"); g.out(g.sp("rough", .02), "ROUGHNESS"); g.out(g.sp("opacity", .06), "OPACITY"); g.out(g.c(.5), "SPECULAR"); g.done()
    # tiling surface for everything new: base, orm (R ambient occlusion, G roughness, B metal), normal, plus slow tint variation in world space so the tiling does not show
    g = G("M_Tile", SM.MSM_DEFAULT_LIT, two=True); uv = g.op("Multiply", g.n("TextureCoordinate"), g.sp("tile", 1)); b = g.tex("base", uv=uv); o = g.tex("orm", "Masks", uv=uv); n = g.tex("n", "Normal", uv=uv); v = g.n("VertexColor"); wp = g.n("WorldPosition")
    var = g.hlsl("float3 p=P/max(S,1); float a=dot(sin(p*1.0+sin(p.yzx*1.7)),float3(.33,.33,.33)); float b=dot(sin(p*3.7+sin(p.zxy*2.9)),float3(.33,.33,.33)); return 1+K*(a*.65+b*.35);", 1, P=wp, S=g.sp("var_size", 180), K=g.sp("var", .08))
    g.out(g.op("Multiply", g.op("Multiply", g.op("Multiply", (b, "RGB"), (g.vp("tint", 1, 1, 1, 1), "")), var), g.hlsl(LIN, C=v)), "BASE_COLOR")
    g.out(g.hlsl("return saturate(R*K+B);", 1, R=(o, "G"), K=g.sp("rough_mul", 1), B=g.sp("rough_add", 0)), "ROUGHNESS"); g.out(g.op("Multiply", (o, "B"), g.sp("metal", 1)), "METALLIC"); g.out((o, "R"), "AMBIENT_OCCLUSION")
    g.out(g.hlsl("return normalize(float3(N.xy*K, N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1)), "NORMAL"); g.done()
def default_orm():
    """white AO, .7 rough, no metal"""
    if EA.does_asset_exist("/Game/Core/T_orm") and EA.does_asset_exist("/Game/Core/T_n"): return
    for nm, role, px in (("T_orm", "orm", (255, 178, 0)), ("T_n", "n", (128, 128, 255))): flat_tex(nm, role, px)
def flat_tex(nm, role, px):
    import struct, zlib, os
    p = os.path.join(U.Paths.project_saved_dir(), nm + ".png"); raw = b"".join(b"\0" + bytes(px) * 8 for _ in range(8)); ch = lambda t, d: struct.pack(">I", len(d)) + t + d + struct.pack(">I", zlib.crc32(t + d))
    open(p, "wb").write(b"\x89PNG\r\n\x1a\n" + ch(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 2, 0, 0, 0)) + ch(b"IDAT", zlib.compress(raw)) + ch(b"IEND", b"")); texture(p, "/Game/Core", role, nm)
def texture(path, folder, role, name=None):
    """imports one picture. role: base/col (sRGB), orm/rough/alpha (linear), n (normal, DirectX)"""
    import os
    name = name or "T_" + os.path.splitext(os.path.basename(path))[0].replace(".", "_").replace(" ", "_"); q = folder + "/" + name
    if EA.does_asset_exist(q) and os.path.getmtime(path) < os.path.getmtime(U.Paths.convert_relative_path_to_full(U.Paths.project_content_dir()) + q[6:] + ".uasset"): return EA.load_asset(q)
    t = U.AssetImportTask()
    for k, v in dict(filename=path, destination_path=folder, destination_name=name, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    AT.import_asset_tasks([t]); a = EA.load_asset(q)
    if a is None: U.log_error("BY texture failed " + path); return None
    C = U.TextureCompressionSettings; a.set_editor_property("srgb", role in ("base", "col")); a.set_editor_property("compression_settings", dict(orm=C.TC_MASKS, n=C.TC_NORMALMAP).get(role, C.TC_BC7 if role in ("base", "col") else C.TC_DEFAULT)); a.set_editor_property("virtual_texture_streaming", False); EA.save_asset(q, False); return a
if __name__ == "__main__": default_orm(); make(); U.log("BY materials done")
