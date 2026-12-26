"""Masters of the creek's new look (hero patch CREEKP) in /Game/CREEK: M_CrkGround, M_CrkProp, M_CrkWater. The same maths as world/src/CREEK/patch/pmat.py has for Cycles. Owner: CREEK.   ./ue.sh ue_crk.py [ground prop water]"""
import unreal as U, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue_materials as M, ue_creek_materials as C
G, SM, T, SRC, PH, D, R = C.G, C.SM, C.T, C.SRC, C.PH, C.D, C.R; ACG = R + "/assets/acg/"
_n = {}; exec(open(R + "/world/src/CREEK/patch/pnum.py", encoding="utf-8").read(), _n); GROUND = [(k, *v) for k, v in _n["GROUND"].items()]; LITTER2 = _n["LITTER2"]      # same numbers as the Cycles look
def maps(id):
    if id.startswith("ms_"): d = R + "/assets/ms/_made/CREEK/" + id[3:]; return d + "_b.jpg", d + "_n.png", d + "_orm.png"      # Megascans, packed by patch/ms_pics.py. In the game only, never into a public place
    if id.startswith("Moss"): d = f"{ACG}{id}/{id}_2K-JPG_"; return d + "Color.jpg", d + "NormalDX.jpg", SRC + f"crk_moss{int(id[-1])}_orm.png"
    f = f"{PH}{id}/{id}_"; b = f + "Diffuse_2k.jpg"; return b if os.path.exists(b) else f + "diff_2k.jpg", f + "nor_dx_2k.jpg", f + "arm_2k.jpg"
# one projection per pixel, chosen by the normal. Where two sides meet they cross fade over some degrees (dither, the temporal upscaler makes a soft blend of it): a hard switch cut leaves and pebbles in two along a line.
# DT: the dither of this pixel. The derivatives of the picture come from the ground position (DX, DY), or the mip level would jump where neighbours took different sides
DT = "float dt=frac(52.9829189*frac(dot(Parameters.SvPosition.xy+5.588238*float(View.StateFrameIndexMod8),float2(.06711056,.00583715)))); "
SIDE = DT + "float kk=floor(atan2(V.y+1e-5,V.x)/.7853982+.5+clamp((N1-.5)*2.6,-.46,.46)+(dt-.5)*.06)*.7853982; float2 d=float2(cos(kk),sin(kk)); float2 r=float2(-d.y,d.x); bool top=abs(V.z)>.74+(N1-.5)*.60+(dt-.5)*.02; "      # border between two sides = rough line of the noise, only as much dither as smooths its edge: a wide dithered fade stayed visible as a fine mesh
PROJ = SIDE + "float3 p=P*.01; float2 u= top ? p.xy : float2(dot(p.xy,r),-p.z*1.25); "
def dd(g, wp):
    """ddx and ddy of the ground position, from engine nodes (known exactly, also at the edge of an object)"""
    if not hasattr(g, "ddp"): g.ddp = [g.n(k) for k in ("DDX", "DDY")]; [g.link(wp, e) for e in g.ddp]
    return g.ddp
def side_uv(g, wp, vn, nb, code, off=0.):
    """-> uv, its ddx, its ddy of a picture projected from the side the ground faces. code = 'return ...' made from u, without the offset"""
    return [g.hlsl(PROJ + code + (f"+{off};" if q is wp else ";"), 2, P=q, V=vn, N1=(nb, "G")) for q in (wp, *dd(g, wp))]
def stex(g, name, asset, kind, uv):
    """texture with given derivatives"""
    e = g.ctex(name, asset, kind, uv[0]); e.set_editor_property("mip_value_mode", U.TextureMipValueMode.TMVM_DERIVATIVE)
    for q, names in zip(uv[1:], (("DDX(UVs)", "CoordinatesDX", "DDX"), ("DDY(UVs)", "CoordinatesDY", "DDY"))): assert any(U.MaterialEditingLibrary.connect_material_expressions(q, "", e, n) for n in names), (name, names)
    return e
ROT = lambda deg: (__import__("math").cos(deg), __import__("math").sin(deg))
def noise(g, wp, size, name): return stex(g, name, T("crk_noise"), "LINEAR_COLOR", [g.hlsl(f"return (P.xy+P.zz*float2(.71,.43))*.01/{8*size};", 2, P=q) for q in (wp, *dd(g, wp))])      # own uv code without given derivatives: pale dots along every edge (LIGHT, 25 Dec 14:05)
WET = "float e=.02+.11*N1; float k=1-smoothstep(e*.45,e,H); float uw=smoothstep(0.,-.10,H); "
def ground():
    g = G("M_CrkGround", SM.MSM_DEFAULT_LIT, tangent_space_normal=False); wp = g.n("WorldPosition"); t = g.n("Time"); v = g.n("VertexColor"); tc = g.n("TextureCoordinate"); vn = g.n("VertexNormalWS"); h = C.height_above_water(g, wp); ca = C.caustics(g, wp, t); na, nb, nc = noise(g, wp, .9, "na"), noise(g, wp, .14, "nb"), noise(g, wp, .55, "nc"); w = g.hlsl(M.LIN, C=v); X = {}
    def layer(key, id, size, rot, off):
        c, s = ROT(rot); uv = side_uv(g, wp, vn, nb, f"return float2(u.x*{c:.4f}-u.y*{s:.4f},u.x*{s:.4f}+u.y*{c:.4f})/{size}", off); b, n, o = maps(id); return [stex(g, f"{key}_{k}", M.texture(f, "/Game/Shared/Textures", r).get_path_name(), kd, uv) for k, f, r, kd in (("base", b, "base", "COLOR"), ("n", n, "n", "NORMAL"), ("orm", o, "orm", "MASKS"))]
    for i, (k, id, size, tint) in enumerate(GROUND): X[k] = layer(k, id, size, i * .9 + .2, i * .23)
    X["l2"] = layer("litter2", LITTER2[0], LITTER2[1], 2.1, .3); F = "float f=smoothstep(.45,.55,NC); "; W_ = dict(path=(w, "x"), mud=(w, "y"), gravel=(w, "z"), moss=(tc, "x"))
    f = {k: g.hlsl(f"float w=W.{W_[k][1]}; float q=w*1.7-.52+(O.r-.6)*.45+(N2-.5)*2.0; return smoothstep(.16,.44,q)*step(.01,w);", 1, W=W_[k][0], O=(X[k][2], "RGB"), N2=(nb, "G")) for k in W_}
    ORDER = ("moss", "path", "mud", "gravel"); tint = {k: (g.vp(k + "_tint", *q, 1), "") for k, _, _, q in GROUND}
    def stack(ix, first, tinted):
        c = g.hlsl(F + first, 3, A=(X["litter"][ix], "RGB"), B=(X["l2"][ix], "RGB"), NC=(nc, "B"), **(dict(T=tint["litter"]) if tinted else {}))
        for k in ORDER: c = g.hlsl("return lerp(C,B*T,F);" if tinted else "return lerp(C,B,F);", 3, C=c, B=(X[k][ix], "RGB"), F=f[k], **(dict(T=tint[k]) if tinted else {}))
        return c
    b = stack(0, "return lerp(A*T,B*float3(%g,%g,%g),f);" % LITTER2[2], True); o = stack(2, "return A;", False); n = stack(1, "return lerp(A,B,f);", False)
    g.out(g.hlsl(WET + "float3 c=B*(.45+1.1*N1)*lerp(1,.46,k); c=lerp(c,c*float3(.97,.95,.84),uw)*(.5+.5*O.r); c*=lerp(1,.66+2.2*CA,uw*saturate(.9+H*.9)); return c;", 3, B=b, H=h, N1=(na, "R"), O=o, CA=ca), "BASE_COLOR"); g.out(g.hlsl(WET + "return lerp(O.g,O.g*.40+.06,k);", 1, O=o, H=h, N1=(na, "R")), "ROUGHNESS"); g.out(g.hlsl(WET + "return lerp(lerp(.28,.08,MF),.5,k);", 1, H=h, N1=(na, "R"), MF=f["moss"]), "SPECULAR"); g.out(g.hlsl("return O.r;", 1, O=o), "AMBIENT_OCCLUSION")
    g.out(g.hlsl(SIDE + "float2 t=N.xy*K; float3 q=top?float3(t,0):float3(r*t.x,-t.y); return normalize(V+q);", 3, N=n, V=vn, N1=(nb, "G"), K=g.sp("bump", 1.1)), "NORMAL"); g.done()
PAL = "float3 pal(float x){return 1;}"
def prop():
    """scans and planks: own textures by UV, colour differs from piece to piece, moss on top, wet line"""
    g = G("M_CrkProp", SM.MSM_DEFAULT_LIT); wp = g.n("WorldPosition"); t = g.n("Time"); v = g.n("VertexColor"); vn = g.n("VertexNormalWS"); rnd = g.n("PerInstanceRandom"); uv = g.op("Multiply", g.n("TextureCoordinate"), g.sp("tile", 1)); b = g.tex("base", uv=uv); o = g.tex("orm", "Masks", uv=uv); n = g.tex("n", "Normal", uv=uv); h = C.height_above_water(g, wp); ca = C.caustics(g, wp, t); na, nb, nc = noise(g, wp, .45, "na"), noise(g, wp, .035, "nb"), noise(g, wp, .12, "nc")
    muv = side_uv(g, wp, vn, nb, "return u/.55"); mc, mn, mo_ = maps("Moss002"); mb = stex(g, "moss_base", M.texture(mc, "/Game/Shared/Textures", "base").get_path_name(), "COLOR", muv); mno = stex(g, "moss_n", M.texture(mn, "/Game/Shared/Textures", "n").get_path_name(), "NORMAL", muv)
    mo = g.hlsl("float near=1.45-smoothstep(.3,1.6,H); float a=N.z+(N1-.5)*4.2+(N2-.5)*2.4; float l=near*K*(.25+1.3*R); return K<=0?0:smoothstep(2.10-2*l,2.55-2*l,a)*smoothstep(.03,.13,H);", 1, N=vn, N1=(na, "R"), N2=(nb, "G"), R=rnd, K=g.sp("moss", .5), H=h)
    col = g.hlsl("""float l=dot(B,float3(.3,.55,.15)); float3 c=lerp(B,l.xxx,D)*T; float r2=frac(R*17.31), r3=frac(R*5.77); float3 q[6]={float3(1.0,.87,.71),float3(.92,.84,.70),float3(.74,.76,.74),float3(1.18,1.02,.80),float3(.62,.58,.52),float3(1.02,.82,.67)}; float p[6]={0,.22,.45,.65,.85,1};
float3 m=q[5]; for(int i=0;i<5;i++) if(r2>=p[i]&&r2<p[i+1]) m=lerp(q[i],q[i+1],(r2-p[i])/(p[i+1]-p[i])); c=lerp(c,c*m,VA)*(1-.25*VA+.5*VA*r3); return c*C;""", 3, B=(b, "RGB"), D=g.sp("desat", 0), T=(g.vp("tint", 1, 1, 1, 1), ""), R=rnd, VA=g.sp("vary", .5), C=g.hlsl(M.LIN, C=v))
    gr = stex(g, "grain_t", T("crk_grain"), "LINEAR_COLOR", muv); gm = g.hlsl("float f=1-smoothstep(2.,9.,D*.01); return K*f;", 1, K=g.sp("grain", 0.), D=g.n("PixelDepth"))      # pgrain.py: mineral grains and pits
    col = g.hlsl("return B*max(.25,1+K*(G.r-.5)*2);", 3, B=col, G=(gr, "RGB"), K=gm)
    col = g.hlsl("float3 m=lerp(MB*float3(.76*MC,.50*MC,1.3),float3(.080,.066,.026),smoothstep(.50,.70,N3)); return lerp(B,m,MO);", 3, B=col, MB=(mb, "RGB"), MO=mo, N3=(nc, "B"), MC=g.sp("moss_col", 1.))
    g.out(g.hlsl(WET + "k*=1-.5*MO; float3 c=B*lerp(1,WE,k); c=lerp(c,c*float3(1,.93,.66),uw); c*=lerp(1,.66+2.2*CA*saturate(V.z+.5),uw); return c;", 3, B=col, H=h, N1=(na, "R"), MO=mo, WE=g.sp("wet_dark", .5), CA=ca, V=vn), "BASE_COLOR"); g.out(g.hlsl(WET + "k*=1-.5*MO; float r=saturate(O.g*RM+RA); return max(lerp(lerp(r,r*.35+.05,k),.95,MO),.06);", 1, O=(o, "RGB"), RM=g.sp("rough_mul", 1), RA=g.sp("rough_add", 0), H=h, N1=(na, "R"), MO=mo), "ROUGHNESS")
    g.out(g.hlsl(WET + "return lerp(lerp(.35,.5,k),.15,MO);", 1, H=h, N1=(na, "R"), MO=mo), "SPECULAR"); g.out(g.op("Multiply", (o, "B"), g.sp("metal", 0)), "METALLIC"); g.out(g.hlsl("return lerp(O.r,1,MO*.6);", 1, O=(o, "RGB"), MO=mo), "AMBIENT_OCCLUSION"); g.out(g.hlsl("float2 gn=-(G.gb-.5)*2*GK; return normalize(float3(lerp(N.xy*K+gn,MN.xy*1.3+N.xy*.3,MO),N.z));", 3, G=(gr, "RGB"), GK=gm, N=(n, "RGB"), MN=(mno, "RGB"), K=g.sp("bump", 1), MO=mo), "NORMAL"); g.done()
def foot():
    """bark of the scanned tree feet (patch/pfeet.py): at the join the picture as it runs round the trunk above, further down projected from the nearest of 8 sides with a soft change, so that nothing is pulled in hollows and on the flanks of roots. Same pictures and tint as the trunk. Vertex alpha .9 .. 1 = how much is projected"""
    g = G("M_CrkFoot", SM.MSM_DEFAULT_LIT, tangent_space_normal=False); wp = g.n("WorldPosition"); vn = g.n("VertexNormalWS"); tc = g.n("TextureCoordinate"); v = g.n("VertexColor"); nb = noise(g, wp, .14, "nb"); K = g.sp("size", 1.)
    PICK = SIDE + "bool pr=saturate((A-.9)*10.)>clamp(.5+(N1-.5)*2.4+(dt-.5)*.08,.03,.97); "; code = PICK + "float3 p=P*.01/K; float2 u= top ? float2(dot(p.xy,r),dot(p.xy,d)) : float2(dot(p.xy,r),-p.z); return pr ? u : U;"; du = [g.n(k) for k in ("DDX", "DDY")]; [g.link(tc, e) for e in du]
    uv = [g.hlsl(code, 2, P=p, U=u, V=vn, N1=(nb, "G"), A=(v, "A"), K=K) for p, u in zip((wp, *dd(g, wp)), (tc, *du))]; W = "/Engine/EngineResources/WhiteSquareTexture"; b = stex(g, "base", W, "COLOR", uv); n = stex(g, "n", "/Game/Core/T_n", "NORMAL", uv); r = stex(g, "rough", W, "COLOR", uv)
    g.out(g.hlsl(M.LIN.replace("return", "float3 k=", 1).rstrip() + " return B*T.rgb*k;" if M.LIN.count("return") == 1 else "float3 c=C.rgb; float3 k=lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c)); return B*T.rgb*k;", 3, C=v, B=(b, "RGB"), T=(g.vp("tint", 1, 1, 1, 1), "")), "BASE_COLOR"); g.out(g.hlsl("return saturate(R);", 1, R=(r, "R")), "ROUGHNESS"); g.out(g.sp("spec", .3), "SPECULAR")
    g.out(g.hlsl(PICK + "float3 q= top ? float3(r*t.x+d*t.y,0) : float3(r*t.x,-t.y); return pr ? normalize(V+q) : normalize(mul(float3(t,N.z),Parameters.TangentToWorld));".replace("float3 q=", "float2 t=N.xy; float3 q="), 3, N=(n, "RGB"), V=vn, N1=(nb, "G"), A=(v, "A")), "NORMAL"); g.done()
def footmats():
    """MI_CrkFoot_BARK with pictures and tint of the trunk's bark, put on every H_ckfeet mesh. After ue_flora.py mesh small_ckfeet and bark"""
    EA, ME = U.EditorAssetLibrary, U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); f = D + "Materials"; o = U.load_object(None, f"{D}M_CrkFoot.M_CrkFoot"); assert o, "no M_CrkFoot"; X = {}; n = 0
    for a in U.AssetRegistryHelpers.get_asset_registry().get_assets_by_path("/Game/FLORA/Meshes"):
        nm = str(a.asset_name)
        if not nm.startswith("H_ckfeet_"): continue
        k = nm.split("_")[2]
        if k not in X:
            w = "MI_CrkFoot_" + k; src = U.load_object(None, f"/Game/FLORA/Materials/MI_bark_{k}.MI_bark_{k}"); own = U.load_object(None, f"{f}/MI_CrkBark_{k}.MI_CrkBark_{k}") if EA.does_asset_exist(f"{f}/MI_CrkBark_{k}") else src; x = U.load_object(None, f"{f}/{w}.{w}") if EA.does_asset_exist(f"{f}/{w}") else AT.create_asset(w, f, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(x, o)
            for t in ("base", "n", "rough"): ME.set_material_instance_texture_parameter_value(x, t, ME.get_material_instance_texture_parameter_value(src, t))
            ME.set_material_instance_vector_parameter_value(x, "tint", ME.get_material_instance_vector_parameter_value(own, "tint")); ME.set_material_instance_scalar_parameter_value(x, "size", dict(maple=1., oak=1.15, birch=1.2, pine=1.1, platan=1.3).get(k, 1.)); ME.update_material_instance(x); EA.save_loaded_asset(x, False); X[k] = x
        m = U.load_object(None, f"/Game/FLORA/Meshes/{nm}.{nm}"); [m.set_material(i, X[k]) for i in range(len(m.static_materials))]; EA.save_loaded_asset(m, False); n += 1
    U.log(f"BY crk feet materials {sorted(X)} on {n} meshes")
def water():
    """real waves are in the mesh (patch/pbuild.py), here come the fine moving ones. uv = metres along, across. colour r foam, g speed/2, b still"""
    g = G("M_CrkWater", SM.MSM_SINGLE_LAYER_WATER, nanite=False); wp = g.n("WorldPosition"); t = g.n("Time"); tc = g.n("TextureCoordinate"); c = g.hlsl(M.LIN, C=g.n("VertexColor")); f0 = g.hlsl("return frac(T*.5);", 1, T=t); f1 = g.hlsl("return frac(T*.5+.5);", 1, T=t); bl = g.hlsl("return abs(1-2*A);", 1, A=f0)
    fl = lambda f, sx, sy, add: g.hlsl(f"return (U-float2(C.g*2*F/.5,0))/float2({sx},{sy})+{add};", 2, U=tc, C=c, F=f)
    A = [g.ctex(f"flow{i}", T("n_flow"), "NORMAL", fl(f, 1.9, 1.3, a)) for i, (f, a) in enumerate(((f0, 0.), (f1, .37)))]; B = [g.ctex(f"rip{i}", T("n_ripple"), "NORMAL", fl(f, .75, .5, a)) for i, (f, a) in enumerate(((f0, .11), (f1, .71)))]; F = [[g.ctex(f"foam{j}{i}", T("crk_noise"), "LINEAR_COLOR", fl(f, sx, sy, a + j * .31)) for i, (f, a) in enumerate(((f0, .2), (f1, .55)))] for j, (sx, sy) in enumerate(((3.43, .24), (3.2, .96), (.40, .32), (.104, .104)))]
    W1 = g.ctex("wind1", T("n_ripple"), "NORMAL", g.hlsl("return P.xy*.01/2.3+T*float2(.012,.009);", 2, P=wp, T=t))
    n = g.hlsl("float2 a=lerp(A0.xy,A1.xy,W), b=lerp(B0.xy,B1.xy,W); float s=saturate(C.g*2); float2 m=(a*(.05+.75*s)+b*(.03+.55*s*s))*K+W1.xy*.035; return normalize(float3(m,1));", 3, A0=(A[0], "RGB"), A1=(A[1], "RGB"), B0=(B[0], "RGB"), B1=(B[1], "RGB"), W=bl, C=c, W1=(W1, "RGB"), K=g.sp("flow_bump", .62))
    fo = g.hlsl("float a=lerp(A0.b,A1.b,W), b=lerp(B0.r,B1.r,W), d=lerp(D0.g,D1.g,W), e=lerp(E0.r,E1.r,W); float s=lerp(a*.65+b*.35,d*.55+e*.45,C.b); float t=.84-.46*C.r; return smoothstep(t,t+.30,s)*smoothstep(.02,.12,C.r)*.90;", 1, W=bl, C=c, **{f"{n}{i}": (F[j][i], "RGB") for j, n in enumerate("ABDE") for i in (0, 1)})
    g.out(g.hlsl("return float3(.66,.68,.66);", 3, F=fo), "BASE_COLOR"); g.out(fo, "OPACITY"); g.out(g.hlsl("return lerp(R,.6,saturate(F*1.5));", 1, R=g.sp("rough", .03), F=fo), "ROUGHNESS"); g.out(g.c(.255), "SPECULAR"); g.out(g.c(0), "METALLIC"); g.out(n, "NORMAL")
    s = g.n("SingleLayerWaterMaterialOutput"); g.link(g.hlsl("return V.rgb*.01;", 3, V=g.vp("scatter", .012, .012, .006, 1)), s, "ScatteringCoefficients"); g.link(g.hlsl("return V.rgb*.01;", 3, V=g.vp("absorb", .30, .46, .86, 1)), s, "AbsorptionCoefficients"); g.link(g.sp("phase", .2), s, "PhaseG"); g.link(g.sp("behind", 1), s, "ColorScaleBehindWater"); g.out(g.hlsl("float s=saturate(C.g*2); return 1+(R-1)*lerp(.22,1,saturate(V.z*1.9-.25))*(1-.65*s);", 1, R=g.sp("refract", 1.018), V=g.n("CameraVectorWS"), C=c), "REFRACTION")      # seen at a shallow angle or where it runs fast the offset pulled the bed into vertical streaks like a curtain
    g.m.set_editor_property("refraction_method", U.RefractionMode.RM_PIXEL_NORMAL_OFFSET); g.done()
def litter():
    """leaves on the wood floor are dull and let no light through: FLORA's leaf material as parent, own numbers. After ue_flora.py mesh small_ck (that puts the living leaf back)"""
    EA, ME = U.EditorAssetLibrary, U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); n = 0
    for nm in [f"L_ck{k}_{c}" for k, l in (("floor", "abcde"), ("drift", "abc"), ("few", "abcde"), ("bit", "abcdef")) for c in l]:
        m = U.load_object(None, f"/Game/FLORA/Meshes/{nm}.{nm}")
        for i, q in enumerate(m.static_materials):
            o = q.material_interface; k = o.get_name() if o else ""
            if not k.startswith("MI_L"): continue
            w = "MI_CrkLitter_" + k.split("_", 2)[2]; f = D + "Materials"; x = U.load_object(None, f"{f}/{w}.{w}") if EA.does_asset_exist(f"{f}/{w}") else AT.create_asset(w, f, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(x, o); w.endswith("_maple") and ME.set_material_instance_texture_parameter_value(x, "col", M.texture(R + "/assets/creek/crk_mapledead.jpg", D + "Textures", "col")); ME.set_material_instance_scalar_parameter_value(x, "rough", .93); ME.set_material_instance_scalar_parameter_value(x, "spec", .10); ME.update_material_instance(x); EA.save_loaded_asset(x, False); m.set_material(i, x); n += 1
        EA.save_loaded_asset(m, False)
    U.log(f"BY crk litter slots {n}")
def bark():
    """pale bark in full sun burned out white next to the shade: own darker instances for my forest trees only (texture mean x tint = about .12, .10, .08 for both; FLORA's maple is .23, her platan .08). After ue_flora.py trees T_ck"""
    EA, ME = U.EditorAssetLibrary, U.MaterialEditingLibrary; AT = U.AssetToolsHelpers.get_asset_tools(); f = D + "Materials"; n = 0
    for k, tint, names in (("platan", (1.25, 1.50, 1.70), ("T_ckbeech_a", "T_ckbeech_b", "T_ckpole_b")), ("maple", (.47, .47, .55), ("T_ckmaple_a", "T_ckmaple_b", "T_ckmaple_c", "T_ckpole_a"))):
        w = "MI_CrkBark_" + k; o = U.load_object(None, f"/Game/FLORA/Materials/MI_bark_{k}.MI_bark_{k}"); old = ME.get_material_instance_vector_parameter_value(o, "tint"); U.log(f"BY crk bark {k} FLORA tint {old.r:.2f} {old.g:.2f} {old.b:.2f} params {[str(q) for q in ME.get_vector_parameter_names(o)]}")
        x = U.load_object(None, f"{f}/{w}.{w}") if EA.does_asset_exist(f"{f}/{w}") else AT.create_asset(w, f, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(x, o); ME.set_material_instance_vector_parameter_value(x, "tint", U.LinearColor(*tint, 1)); ME.update_material_instance(x); EA.save_loaded_asset(x, False)
        for nm in names:
            m = U.load_object(None, f"/Game/FLORA/Meshes/{nm}.{nm}")
            for i, q in enumerate(m.static_materials):
                if q.material_interface and q.material_interface.get_name() in ("MI_bark_" + k, w): m.set_material(i, x); n += 1
            EA.save_loaded_asset(m, False)
    U.log(f"BY crk bark slots {n}")
if __name__ == "__main__":
    M.default_orm(); C.textures(); [M.texture(SRC + f"crk_{k}.png", D + "Textures", "h") for k in ("noise", "grain")]
    for f in [x for x in sys.argv[1:] if x in ("ground", "prop", "water", "litter", "bark", "foot", "footmats")] or ["ground", "prop", "water"]: globals()[f](); U.log(f"BY crk material {f} ok")
