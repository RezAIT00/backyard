"""Master materials of area CREEK in /Game/CREEK: M_CreekWater (single layer water, flows along the UV), M_CreekGround (5 layers by vertex weights, wet bands, puddles, caustics),
M_CreekProp (rocks, logs, planks: own textures + moss on top + wet band at the water line). Owner: CREEK.   ./ue.sh ue_creek_materials.py x
All of them know the height of the nearest water from T_h_water (made by world/src/CREEK/tex.py)."""
import unreal as U, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue_materials as M
ME, AT, EA, SM, BM, ST = M.ME, M.AT, M.EA, U.MaterialShadingModel, U.BlendMode, U.MaterialSamplerType; D = "/Game/CREEK/"; R = os.path.expanduser("~/demos/backyard-pov").replace("\\", "/"); SRC = R + "/assets/creek/"; PH = R + "/assets/ph/"
class G(M.G):
    def __init__(s, name, shading=None, blend=None, two=False, nanite=True, **props):
        p = D + name; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name, D[:-1], U.Material, U.MaterialFactoryNew()); s.p = p; M.wipe(s.m); s.x = 0
        if shading: s.m.set_editor_property("shading_model", shading)
        if blend: s.m.set_editor_property("blend_mode", blend)
        s.m.set_editor_property("two_sided", two); s.m.set_editor_property("used_with_nanite", nanite); s.m.set_editor_property("used_with_instanced_static_meshes", True)
        for k, v in props.items(): s.m.set_editor_property(k, v)
    def ctex(s, name, asset, kind, uv):
        e = s.n("TextureSampleParameter2D", parameter_name=name, sampler_source=U.SamplerSourceMode.SSM_WRAP_WORLD_GROUP_SETTINGS); e.set_editor_property("texture", EA.load_asset(asset)); e.set_editor_property("sampler_type", getattr(ST, "SAMPLERTYPE_" + kind)); s.link(uv, e, "UVs"); return e
def flat_import(f, name):
    q = D + "Textures/" + name; t = U.AssetImportTask()
    for k, v in dict(filename=f, destination_path=D + "Textures", destination_name=name, automated=True, replace_existing=True, save=False).items(): t.set_editor_property(k, v)
    AT.import_asset_tasks([t]); a = EA.load_asset(q); a.set_editor_property("srgb", False); a.set_editor_property("compression_settings", U.TextureCompressionSettings.TC_GRAYSCALE); a.set_editor_property("mip_gen_settings", U.TextureMipGenSettings.TMGS_NO_MIPMAPS); a.set_editor_property("never_stream", True); a.set_editor_property("address_x", U.TextureAddress.TA_CLAMP); a.set_editor_property("address_y", U.TextureAddress.TA_CLAMP); EA.save_asset(q, False); return q
def textures():
    flat_import(SRC + "h_water.png", "T_h_water")
    for f, r in (("n_ripple", "n"), ("n_flow", "n"), ("foam", "h"), ("caustic", "h")): M.texture(SRC + f + ".png", D + "Textures", r)
def T(n): return D + "Textures/T_" + n
WH = "float2 q=float2((P.x*.01+310)/300,(200+P.y*.01)/610); "                                     # film x = X/100, film y = -Y/100
def height_above_water(g, wp):
    """metres above the nearest water surface. Far from water: large"""
    e = g.n("TextureSampleParameter2D", parameter_name="h_water", sampler_source=U.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS); e.set_editor_property("texture", EA.load_asset(T("h_water"))); e.set_editor_property("sampler_type", ST.SAMPLERTYPE_LINEAR_GRAYSCALE); g.link(g.hlsl(WH + "return q;", 2, P=wp), e, "UVs")
    return g.hlsl("float w=H*10-10; return w<-9.9 ? 9 : P.z*.01-w;", 1, H=(e, "R"), P=wp)
def caustics(g, wp, t):
    a = g.ctex("caus", T("caustic"), "LINEAR_COLOR", g.hlsl("return P.xy*.01/1.9+float2(.021,.034)*T;", 2, P=wp, T=t)); b = g.ctex("caus2", T("caustic"), "LINEAR_COLOR", g.hlsl("return P.yx*.01/1.55+float2(-.037,.018)*T;", 2, P=wp, T=t))
    return g.hlsl("return min(A,B);", 1, A=(a, "R"), B=(b, "G"))
WET = """float k=1-smoothstep(.015, .07+.16*N1, H); float uw=smoothstep(.0,-.05,H); """     # k wet, uw under water
def ground():
    g = G("M_CreekGround", SM.MSM_DEFAULT_LIT, tangent_space_normal=False); wp = g.n("WorldPosition"); t = g.n("Time"); v = g.n("VertexColor"); tc = g.n("TextureCoordinate"); vn = g.n("VertexNormalWS"); h = height_above_water(g, wp); c = caustics(g, wp, t)
    L = [("litter", "forest_leaves_03", 1.7), ("path", "rock_ground_02", 2.1), ("mud", "brown_mud_03", 1.9), ("gravel", "ganges_river_pebbles", 1.25), ("moss", "forrest_ground_01", 1.8)]; S = {}
    for i, (n, f, size) in enumerate(L):
        d = f"{PH}{f}/{f}_"; uv = g.hlsl(f"float2 u=P.xy*.01; return float2(u.x*{[1, .94, .9, .97, .8][i]}+u.y*{[0, .34, -.43, .24, .6][i]}, u.y*{[1, .94, .9, .97, .8][i]}-u.x*{[0, .34, -.43, .24, .6][i]})/S;", 2, P=wp, S=g.sp(n + "_size", size)); X = {}
        for p, role, kind in (("base", "Diffuse_2k.jpg", "COLOR"), ("orm", "arm_2k.jpg", "MASKS"), ("n", "nor_dx_2k.jpg", "NORMAL")):
            fp = d + role; fp = fp if os.path.exists(fp) else d + role.replace("Diffuse", "diff"); a = M.texture(fp, "/Game/Shared/Textures", p); X[p] = g.ctex(f"{n}_{p}", a.get_path_name(), kind, uv)
        S[n] = X
    ns = g.ctex("noise", T("caustic"), "LINEAR_COLOR", g.hlsl("return P.xy*.01/7.3;", 2, P=wp)); ns2 = g.ctex("noise2", T("caustic"), "LINEAR_COLOR", g.hlsl("return P.yx*.01/1.7;", 2, P=wp)); n1 = g.hlsl("return saturate(.5+(A-.5)*1.6+(B-.5)*.9);", 1, A=(ns, "B"), B=(ns2, "B"))
    col = g.hlsl(M.LIN, C=v)
    # weights sharpened by the height (ambient occlusion) of each layer
    w = g.hlsl("float m=saturate(U.x+(N1-.5)*.5*step(.02,U.x)); float4 w=float4(C.r,C.g,C.b,m); float l=saturate(1-max(max(w.x,w.y),max(w.z,w.w))); float4 a=w*1.0+(float4(A1,A2,A3,A4)-.6)*.55*step(.004,w)+(N1-.5)*.25*step(.004,w); a-=9*(1-step(.004,w)); float b=l+(A0-.6)*.55; float k=max(max(max(a.x,a.y),max(a.z,a.w)),b)-.22; a=max(a-k,0); b=max(b-k,0); return a/(a.x+a.y+a.z+a.w+b);", 4,
               C=col, U=tc, N1=n1, A0=(S["litter"]["orm"], "R"), A1=(S["path"]["orm"], "R"), A2=(S["mud"]["orm"], "R"), A3=(S["gravel"]["orm"], "R"), A4=(S["moss"]["orm"], "R"))
    tint = {n: (g.vp(n + "_tint", *q), "") for n, q in dict(litter=(.62, .56, .44, 1), path=(.62, .53, .42, 1), mud=(.60, .50, .38, 1), gravel=(.78, .72, .60, 1), moss=(.33, .40, .19, 1)).items()}
    base = g.hlsl("float l=1-W.x-W.y-W.z-W.w; return B0*T0*l+B1*T1*W.x+B2*T2*W.y+B3*T3*W.z+B4*T4*W.w;", 3, W=w, **{f"B{i}": (S[n]["base"], "RGB") for i, (n, _, _) in enumerate(L)}, **{f"T{i}": tint[n] for i, (n, _, _) in enumerate(L)})
    orm = g.hlsl("float l=1-W.x-W.y-W.z-W.w; return O0*l+O1*W.x+O2*W.y+O3*W.z+O4*W.w;", 3, W=w, **{f"O{i}": (S[n]["orm"], "RGB") for i, (n, _, _) in enumerate(L)})
    nm = g.hlsl("float l=1-W.x-W.y-W.z-W.w; return N0*l+N1*W.x+N2*W.y+N3*W.z+N4*W.w;", 3, W=w, **{f"N{i}": (S[n]["n"], "RGB") for i, (n, _, _) in enumerate(L)})
    pud = g.hlsl("float p=1-U.y; return smoothstep(.42,.58,p+(.55-O.r)*.25+(N1-.5)*.12)*step(.02,p);", 1, U=tc, O=orm, N1=n1)
    g.out(g.hlsl(WET + "k=max(k*.95,PU); float3 b=B*(.82+.36*N1); b*=lerp(1,.40,k); b=lerp(b,b*float3(.95,1.0,.62)+float3(.006,.008,.001),uw*saturate(-H*2.2)); b*=lerp(1,.62+2.6*CA,uw*saturate(.9+H*.9)); return b;", 3, B=base, H=h, N1=n1, PU=pud, CA=c), "BASE_COLOR")
    g.out(g.hlsl(WET + "float r=lerp(O.g,O.g*.55+.10,k*(1-uw)); return lerp(max(r,.08),.045,PU);", 1, O=orm, H=h, N1=n1, PU=pud), "ROUGHNESS"); g.out((orm, "") if False else g.hlsl("return O.r;", 1, O=orm), "AMBIENT_OCCLUSION"); g.out(g.hlsl(WET + "return lerp(.28,.5,max(k,PU));", 1, H=h, N1=n1, PU=pud), "SPECULAR")
    g.out(g.hlsl("float2 t=N.xy*K*(1-PU); return normalize(lerp(float3(V.xy+t*V.z,V.z),float3(0,0,1),PU));", 3, N=nm, V=vn, PU=pud, K=g.sp("bump", 1.15)), "NORMAL"); g.done()
def prop():
    """rocks, logs, planks. uv = the mesh's own"""
    for name, two in (("M_CreekProp", False), ("M_CreekPropThin", True)):
        g = G(name, SM.MSM_DEFAULT_LIT, two=two); wp = g.n("WorldPosition"); t = g.n("Time"); v = g.n("VertexColor"); vn = g.n("VertexNormalWS"); uv = g.op("Multiply", g.n("TextureCoordinate"), g.sp("tile", 1)); b = g.tex("base", uv=uv); o = g.tex("orm", "Masks", uv=uv); n = g.tex("n", "Normal", uv=uv); h = height_above_water(g, wp); c = caustics(g, wp, t); rnd = g.n("PerInstanceRandom")
        ns = g.ctex("noise", T("caustic"), "LINEAR_COLOR", g.hlsl("return (P.xy+P.zz*float2(.7,.4))*.01/1.3+R*7;", 2, P=wp, R=rnd)); fine = g.ctex("fine", T("foam"), "LINEAR_COLOR", g.hlsl("return (P.xy+P.zx*float2(.6,.5))*.01/.33;", 2, P=wp)); n1 = (ns, "B"); fg = (fine, "G")
        moss = g.hlsl("float a=smoothstep(.15,.85,N.z+(N1-.5)*1.7+(F-.5)*.3); float near=1+.9*(1-smoothstep(.2,1.4,H)); return saturate(a*K*near*lerp(.45,1.25,R)*smoothstep(.01,.12,H))*smoothstep(.2,.42,a*K*near*lerp(.45,1.25,R)+(F-.5)*.25);", 1, N=vn, N1=n1, F=fg, K=g.sp("moss", .6), H=h, R=rnd)
        col = g.hlsl("float l=dot(B,float3(.3,.55,.15)); return lerp(B,l.xxx,D)*T*C*(.86+.28*N1);", 3, B=(b, "RGB"), D=g.sp("desat", 0), T=(g.vp("tint", 1, 1, 1, 1), ""), C=g.hlsl(M.LIN, C=v), N1=n1)
        col = g.hlsl("return lerp(B,lerp(float3(.018,.032,.006),float3(.085,.125,.022),F*.75+(N1-.5)*.8),MO);", 3, B=col, MO=moss, F=fg, N1=n1)
        g.out(g.hlsl(WET + "float3 b=B*lerp(1,WE,k); b=lerp(b,b*float3(.85,.95,.5)+float3(.004,.007,.0),uw*.75); b*=lerp(1,.66+2.4*CA*saturate(V.z+.5),uw); return b;", 3, B=col, H=h, N1=n1, CA=c, V=vn, WE=g.sp("wet_dark", .42)), "BASE_COLOR")
        g.out(g.hlsl(WET + "float r=saturate(O.g*RM+RA); r=lerp(r,.95,MO*.9); return max(lerp(r,r*.32+.05,k*(1-uw)*(1-MO*.7)),.06);", 1, O=(o, "RGB"), RM=g.sp("rough_mul", 1), RA=g.sp("rough_add", 0), MO=moss, H=h, N1=n1), "ROUGHNESS"); g.out(g.hlsl("return lerp(.4,.2,MO);", 1, MO=moss), "SPECULAR"); g.out(g.op("Multiply", (o, "B"), g.sp("metal", 0)), "METALLIC"); g.out((o, "R"), "AMBIENT_OCCLUSION")
        g.out(g.hlsl("float2 e=N.xy*K; float2 m=float2(ddx(F),ddy(F)); return normalize(float3(e*(1-MO*.75),N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1), MO=moss, F=fg), "NORMAL"); g.done()
def water():
    """uv = metres along the flow, metres across. Vertex colour: r foam, g speed / 2 m/s, b still water (pond, pools)"""
    g = G("M_CreekWater", SM.MSM_SINGLE_LAYER_WATER, nanite=False); wp = g.n("WorldPosition"); t = g.n("Time"); tc = g.n("TextureCoordinate"); C = g.hlsl(M.LIN, C=g.n("VertexColor")); f0 = g.hlsl("return frac(T*.42);", 1, T=t); f1 = g.hlsl("return frac(T*.42+.5);", 1, T=t); bl = g.hlsl("return abs(1-2*A);", 1, A=f0)
    def fl(f, size, add): return g.hlsl(f"return (U-float2(C.g*2*F/.42,0))/{size}+{add};", 2, U=tc, C=C, F=f)
    A = [g.ctex(f"flow{i}", T("n_flow"), "NORMAL", fl(f, 2.3, a)) for i, (f, a) in enumerate(((f0, 0.), (f1, .37)))]; B = [g.ctex(f"rip{i}", T("n_ripple"), "NORMAL", fl(f, .95, a)) for i, (f, a) in enumerate(((f0, .11), (f1, .71)))]; F = [g.ctex(f"foam{i}", T("foam"), "LINEAR_COLOR", fl(f, 1.15, a)) for i, (f, a) in enumerate(((f0, .2), (f1, .55)))]
    W1 = g.ctex("wind1", T("n_ripple"), "NORMAL", g.hlsl("return P.xy*.01/3.1+T*float2(.016,.011);", 2, P=wp, T=t)); W2 = g.ctex("wind2", T("n_ripple"), "NORMAL", g.hlsl("return P.yx*.01/1.7+T*float2(-.021,.017);", 2, P=wp, T=t)); gu = g.ctex("gust", T("caustic"), "LINEAR_COLOR", g.hlsl("return P.xy*.01/27+T*float2(.004,.003);", 2, P=wp, T=t)); du = g.ctex("dust", T("foam"), "LINEAR_COLOR", g.hlsl("return P.xy*.01/1.9+T*float2(.0011,.0007);", 2, P=wp, T=t))
    n = g.hlsl("float2 a=lerp(A0.xy,A1.xy,W), b=lerp(B0.xy,B1.xy,W); float s=C.g*2; float k=saturate(s*1.1); float2 m=(a*(.10+.62*k)+b*(.05+.40*k*k+.3*C.r))*(1-C.b)*KF; float gst=smoothstep(.42,.72,G); m+=(W1.xy*.6+W2.xy*.4)*(.012+.10*gst)*lerp(.35,1,C.b)*KW; return normalize(float3(m,1));", 3, A0=(A[0], "RGB"), A1=(A[1], "RGB"), B0=(B[0], "RGB"), B1=(B[1], "RGB"), W=bl, C=C, G=(gu, "B"), W1=(W1, "RGB"), W2=(W2, "RGB"), KF=g.sp("flow_bump", .8), KW=g.sp("wind_bump", 1))
    fo = g.hlsl("float l=lerp(F0.r,F1.r,W); float a=saturate(C.r); float f=smoothstep(1-a*.95,1-a*.95+.30,l+.12*(lerp(F0.g,F1.g,W)-.5))*smoothstep(.01,.08,a); return f*(.35+.65*a);", 1, F0=(F[0], "RGB"), F1=(F[1], "RGB"), W=bl, C=C); d = g.hlsl("return D.b*C.b*smoothstep(.45,.62,G)*K;", 1, D=(du, "RGB"), C=C, G=(gu, "R"), K=g.sp("dust", .55))
    g.out(g.hlsl("return lerp(float3(.62,.62,.57),float3(.42,.40,.20),step(F,D));", 3, F=fo, D=d), "BASE_COLOR"); g.out(g.hlsl("return saturate(max(F*.9,D));", 1, F=fo, D=d), "OPACITY"); g.out(g.hlsl("return lerp(R,.55,saturate(F));", 1, R=g.sp("rough", .035), F=fo), "ROUGHNESS"); g.out(g.c(.255), "SPECULAR"); g.out(g.c(0), "METALLIC"); g.out(n, "NORMAL")
    s = g.n("SingleLayerWaterMaterialOutput"); g.link(g.hlsl("return V.rgb*.01;", 3, V=g.vp("scatter", .020, .021, .011, 1)), s, "ScatteringCoefficients"); g.link(g.hlsl("return V.rgb*.01;", 3, V=g.vp("absorb", .50, .40, .72, 1)), s, "AbsorptionCoefficients"); g.link(g.sp("phase", .2), s, "PhaseG"); g.link(g.sp("behind", 1), s, "ColorScaleBehindWater")
    g.out(g.sp("refract", 1.2), "REFRACTION"); g.m.set_editor_property("refraction_method", U.RefractionMode.RM_PIXEL_NORMAL_OFFSET); g.done()
if __name__ == "__main__":
    M.default_orm(); textures(); a = [x for x in sys.argv[1:] if x in ("ground", "prop", "water")] or ["ground", "prop", "water"]
    for f in a: globals()[f](); U.log(f"BY creek material {f} ok")
