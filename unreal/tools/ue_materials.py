"""Master materials in /Game/Core. Rebuilt from this file, never edited by hand. Imported by ue_area.py; run alone to rebuild all."""
import sys, time, unreal as U
ONLY, PENDING, LATER = [], [], []      # used when this file runs alone, see the end
ME = U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); EA = U.EditorAssetLibrary; MP = U.MaterialProperty; ST = U.MaterialSamplerType
def wipe(m):
    """empties a material graph. The engine's own delete_all skips every second node (it walks the list while it removes from it): old nodes stay, and a second ThinTranslucentMaterialOutput makes the material fail (grey checkerboard)"""
    for _ in range(60):
        if not ME.get_num_material_expressions(m): break
        ME.delete_all_material_expressions(m)
class G:
    """tiny helper around the material graph"""
    def __init__(s, name, shading=None, blend=None, two=False, usage=True, **props):
        p = "/Game/Core/" + name; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name, "/Game/Core", U.Material, U.MaterialFactoryNew()); s.p = p
        wipe(s.m); s.x = 0
        if shading: s.m.set_editor_property("shading_model", shading)
        if blend: s.m.set_editor_property("blend_mode", blend)
        s.m.set_editor_property("two_sided", two)
        if usage: s.m.set_editor_property("used_with_nanite", True); s.m.set_editor_property("used_with_instanced_static_meshes", True)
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
        s.__dict__.setdefault("outs", {})[prop] = a
        a, o = a if isinstance(a, tuple) else (a, ""); assert ME.connect_material_property(a, o, getattr(MP, "MP_" + prop)), prop
    def done(s):
        if ONLY and s.p.split("/")[-1] not in ONLY: return s.m
        leaf = s.__dict__.pop("leaf", None); b = s.__dict__.get("outs", {}).get("BASE_COLOR")
        if leaf and b is not None: s.out(s.hlsl(LEAF + "return saturate(B+T*max(1-F/PI,0)*saturate(1+nl*2.5));", 3, B=b, **leaf), "BASE_COLOR")      # second half of leaf_light()
        ME.recompile_material(s.m)
        for i in range(1 if LATER else 10):      # another job can hold the old file open: try again, and never call it saved when it is not
            if EA.save_asset(s.p, False): return s.m
            if LATER: PENDING.append(s); return s.m
            time.sleep(4)
        U.log_error(f"BY {s.p} NOT SAVED, the old file is still in use"); return s.m
def saved(wait=420):
    """tries every second to write what could not be written, and never calls it saved when it is not"""
    t = time.time()
    while PENDING and time.time() - t < wait:
        for s in PENDING[:]:
            if EA.save_asset(s.p, False): U.log(f"BY {s.p} saved after {time.time()-t:.0f} s"); PENDING.remove(s)
        time.sleep(.3)
    for s in PENDING: U.log_error(f"BY {s.p} NOT SAVED, the old file is still in use")
    PENDING.clear()
LIN = "float3 c=C.rgb; return lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c));"     # vertex colours are stored sRGB encoded in 8 bits
SUN = (-.434084, -.694680, .573576)      # direction to the sun in Unreal axes, never moves
LEAF = "float nl=-dot(N,L); float x=saturate(-dot(V,L)); float d=1-.64*x*x; float e=max(saturate((nl+.5)/2.25)*.36/(d*d),1e-3); float F=nl>0?clamp(nl/e,.4,4.5):clamp(.05/e,.4,PI); "
def leaf_light(g, trans):
    """THE rule for light through a leaf, petal, curtain, washing: connect the result to SUBSURFACE_COLOR of a two-sided foliage material. trans = share of the light that comes out on the other side (film: Translucent colour x its mix weight, linear).
    Sun: the engine sends light through a leaf mostly straight on (1.9 x too much looking into the sun, 0.25 x from the side). The film's leaves spread it evenly in all directions. The sun stands still, so the ratio is known at every pixel and divided out (F).
    Sky and bounce: the engine lets only 1/pi x F of the light from behind through, leaves in shade came out at 0.4 x the film. A leaf that turns its shady side to us gets no sun on that side, so what is missing goes into its surface colour there (done() does it, nothing to call); a sunlit side gets no sun through it, so there F may be pi."""
    k = dict(T=trans, N=g.n("PixelNormalWS"), V=g.n("CameraVectorWS"), L=g.c(*SUN)); g.leaf = k
    return g.hlsl(LEAF + "return saturate(T*F);", 3, **k)
PANE = """K=max(K,.01); float c=clamp(abs(dot(V,N)),.04,1); float ct=sqrt(1-(1-c*c)/2.25); float rs=(c-1.5*ct)/(c+1.5*ct), rp=(1.5*c-ct)/(1.5*c+ct); float r=.5*(rs*rs+rp*rp), Ff=2*r/(1+r);
 float s=pow(1-c,5), f0=max((Ff-s)/max(1-s,1e-3),.08)*K, A=.08*K, q=max(dot(C,float3(.33,.34,.33)),.04), a=q+f0, k=clamp((a-sqrt(max(a*a-4*A*q,0)))/(2*max(A,1e-4)),.05,1); """
PASS = "float n=saturate(abs(dot(V,N))+1e-5); return pow(pow(max(T,1e-3)/.92,1/ct)/max((1-f0)*(1-pow(1-n,5)),1e-6),n);"      # after PANE: value for TransmittanceColor, T = what passes straight on
def pane(g, col, spec, trans):
    """THE mirror of a window pane or thin glass (thin translucent material). Both faces of real glass together mirror 8 % seen straight on, 16 % at 60 degrees, 40 % at 75; the engine's formula gives only .66 to .7 of that when one looks along a shop front. Sets BASE_COLOR, METALLIC and SPECULAR so that exactly the real amount comes out and the dust (opacity x col) keeps its colour.
    trans = what passes in all, seen straight on (film .88). Returns the node for ThinTranslucentMaterialOutput.TransmittanceColor"""
    i = dict(V=g.n("CameraVectorWS"), N=g.n("PixelNormalWS"), C=col, K=spec)
    g.out(g.hlsl(PANE + "return saturate(max(C,.04)/k);", 3, **i), "BASE_COLOR"); g.out(g.hlsl(PANE + "return 1-k;", 1, **i), "METALLIC"); g.out(spec, "SPECULAR")
    # the engine takes the mirrored share off twice (in and out; a pane loses it once) and raises this value to 1/cos of the angle. So: what shall pass, to the power of cos. Never above 1 at the end (the old short form reached 100 at .3 degrees: green sparks on every glass edge)
    return g.hlsl(PANE + PASS, 3, T=trans, **i)
def make():
    SM = U.MaterialShadingModel; BM = U.BlendMode
    # baked atlas: base, orm (R translucency, G roughness, B metal), normal
    for name, cloth in (("M_Atlas", 0), ("M_AtlasCloth", 1)):
        g = G(name, SM.MSM_TWO_SIDED_FOLIAGE if cloth else SM.MSM_DEFAULT_LIT, two=True); b = g.tex("base"); o = g.tex("orm", "Masks"); n = g.tex("n", "Normal")
        g.out(g.op("Multiply", (b, "RGB"), (g.vp("tint", 1, 1, 1, 1), "")), "BASE_COLOR"); g.out((o, "G"), "ROUGHNESS"); g.out((o, "B"), "METALLIC"); g.out((n, "RGB"), "NORMAL"); g.out(g.sp("spec", .5), "SPECULAR")
        if cloth: g.out(leaf_light(g, g.hlsl("float w=min(R,.8); return min(B*w/(1-w)*T,.75);", 3, B=(b, "RGB"), R=(o, "R"), T=(g.vp("trans_tint", 1.15, 1.08, .96, 1), ""))), "SUBSURFACE_COLOR")      # the bake holds base = (1-w) x cloth colour and w = share of the translucent half: this gives back what the film lets through (curtain .47 .40 .29)
        g.done()
    # dense small things: colour and roughness per vertex
    g = G("M_VC", SM.MSM_DEFAULT_LIT, two=True); v = g.n("VertexColor"); g.out(g.op("Multiply", g.hlsl(LIN, C=v), (g.vp("tint", 1, 1, 1, 1), "")), "BASE_COLOR"); g.out((v, "A"), "ROUGHNESS"); g.out(g.sp("metal", 0), "METALLIC"); g.out(g.sp("spec", .5), "SPECULAR"); g.done()
    # leaves: texture x vertex tint (stored / 4), light through the leaf, wind
    g = G("M_Leaf", SM.MSM_TWO_SIDED_FOLIAGE, BM.BLEND_MASKED, two=True); v = g.n("VertexColor"); t = g.tex("col"); tint = g.op("Multiply", g.hlsl(LIN, C=v), g.c(4)); b = g.op("Multiply", (t, "RGB"), tint)
    g.out(b, "BASE_COLOR"); tr = g.vp("trans", .25, .3, .05, 1); g.out(leaf_light(g, g.op("Multiply", (tr, ""), g.op("Divide", (t, "RGB"), (g.vp("mean", .2, .2, .2, 1), "")))), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .55), "ROUGHNESS"); g.out(g.sp("spec", .4), "SPECULAR")
    a = g.tex("alpha", "LinearColor", default="/Engine/EngineResources/WhiteSquareTexture"); a.set_editor_property("sampler_type", ST.SAMPLERTYPE_COLOR); g.out((a, "R"), "OPACITY_MASK"); g.done()
    # window and drinking glass, thin sheet as in the film: 2R/(1+R) mirror with R .042, slight green tint, the room or the garden clear behind it. trans = what passes, dirt = how much dust and dried rain (0 clean, 1 the film's windows; needs a UV that runs 0..1 over the pane), opacity = extra even film of col
    import os
    gd = texture(os.path.expanduser("~/demos/backyard-pov/assets/light/pane_dirt.png"), "/Game/Core", "h", "T_glass_dirt")      # world/src/LIGHT/pane_dirt.py; the film's own picture made coin-sized rings on big panes
    g = G("M_Glass", SM.MSM_THIN_TRANSLUCENT, BM.BLEND_TRANSLUCENT, two=True, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING); d = g.tex("dirt_tex", "LinearColor", default="/Game/Core/T_glass_dirt")
    g.out(g.hlsl("return saturate(O+K*min((D.r*.055+D.g*.05+D.b*.09+.0025)/max(abs(dot(V,N)),.18),.6));", 1, O=g.sp("opacity", 0), K=g.sp("dirt", 0), D=(d, "RGB"), V=g.n("CameraVectorWS"), N=g.n("PixelNormalWS")), "OPACITY")
    g.out(g.sp("rough", .02), "ROUGHNESS"); g.link(pane(g, g.vp("col", .5, .48, .45, 1), g.sp("spec", 1), g.vp("trans", .88, .90, .885, 1)), g.n("ThinTranslucentMaterialOutput"), "TransmittanceColor"); g.done()
    # tiling surface for everything new: base, orm (R ambient occlusion, G roughness, B metal), normal, plus slow tint variation in world space so the tiling does not show
    g = G("M_Tile", SM.MSM_DEFAULT_LIT, two=True); uv = g.op("Multiply", g.n("TextureCoordinate"), g.sp("tile", 1)); b = g.tex("base", uv=uv); o = g.tex("orm", "Masks", uv=uv); n = g.tex("n", "Normal", uv=uv); v = g.n("VertexColor"); wp = g.n("WorldPosition")
    var = g.hlsl("float3 p=P/max(S,1); float a=dot(sin(p*1.0+sin(p.yzx*1.7)),float3(.33,.33,.33)); float b=dot(sin(p*3.7+sin(p.zxy*2.9)),float3(.33,.33,.33)); return 1+K*(a*.65+b*.35);", 1, P=wp, S=g.sp("var_size", 180), K=g.sp("var", .08))
    g.out(g.op("Multiply", g.op("Multiply", g.op("Multiply", (b, "RGB"), (g.vp("tint", 1, 1, 1, 1), "")), var), g.hlsl(LIN, C=v)), "BASE_COLOR")
    g.out(g.hlsl("return saturate(R*K+B);", 1, R=(o, "G"), K=g.sp("rough_mul", 1), B=g.sp("rough_add", 0)), "ROUGHNESS"); g.out(g.op("Multiply", (o, "B"), g.sp("metal", 1)), "METALLIC"); g.out((o, "R"), "AMBIENT_OCCLUSION")
    g.out(g.hlsl("return normalize(float3(N.xy*K, N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1)), "NORMAL"); g.done()
    # glowing things: strength in film radiance
    g = G("M_Glow", SM.MSM_DEFAULT_LIT, two=True); uv = g.op("Multiply", g.n("TextureCoordinate"), g.sp("tile", 1)); b = g.tex("base", uv=uv); v = g.n("VertexColor"); q = g.op("Multiply", g.op("Multiply", (b, "RGB"), (g.vp("glow", 1, .85, .6, 1), "")), g.hlsl(LIN, C=v))
    g.out(g.op("Multiply", (b, "RGB"), (g.vp("tint", .6, .6, .6, 1), "")), "BASE_COLOR"); g.out(g.op("Multiply", q, g.sp("strength", 4)), "EMISSIVE_COLOR"); g.out(g.sp("rough_add", .4), "ROUGHNESS"); g.done()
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
    C = U.TextureCompressionSettings; a.set_editor_property("srgb", role in ("base", "col")); a.set_editor_property("compression_settings", dict(orm=C.TC_MASKS, n=C.TC_NORMALMAP).get(role, C.TC_BC7 if role in ("base", "col") else C.TC_DEFAULT)); a.set_editor_property("virtual_texture_streaming", False)
    if not EA.save_asset(q, False):      # held open by a running job
        import types
        PENDING.append(types.SimpleNamespace(p=q)); LATER or saved(40)
    return a
if __name__ == "__main__":
    ONLY[:] = [x for x in sys.argv[1:] if x.startswith("M_")]      # ue_materials.py M_Atlas M_Leaf = only these
    LATER[:] = [1]; default_orm(); make(); saved(); U.log("BY materials done")
