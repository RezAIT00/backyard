"""Master materials of the house in /Game/HOUSE. Owner: HOUSE.   ./ue.sh ue_house.py x
M_HouseGlass   thin clear or tinted glass, sharp reflection that grows at a flat angle, casts no shadow (window, tumbler, bottle, picture glass). trans = colour of the light that passes. spec 1 = a pane (both faces, 8 % straight on, 40 % at 75 degrees). back=0: faces seen from behind do not mirror (only the frontmost layer mirrors the room, every other one mirrors the open sky)
M_HouseTumbler a drinking glass with water: bends the light like the real one (traced through its shape, picks up what is on the screen behind it, windows of the room as mirror images). Mesh = closed hull from prep.py
M_HouseDirt    dust, wipes and smears on a pane as its own sheet: lit from the side the mesh normals point to (outside) and seen from both sides, like the film's glass
M_HouseScreen  insect mesh: threads close up, a grey veil from further away
M_HouseLamp    frosted glass of a ceiling lamp. glow 0 or 1 (the game sets it), strength = radiance in film units when on
M_HouseSlab    a baked slab of concrete with scanned sand, pebbles and pits on top (dcol, dn: tiling scan, size = metres it covers, dmean = its mean colour). Put on single meshes by world/src/HOUSE/over.json
M_HouseUsed    a baked front with the marks of use on top (used = R grease, G grime or rubbed thin, B dried water and dust; painted by world/src/HOUSE/used.py). Kitchen fronts by their place in the room, door=1: the back door by its own place, so the marks turn with it
M_HousePlant   leaves of the plants in the rooms: like Core/M_Leaf, with the film's gloss and relief pictures, and light through the leaf without the sun rule (these stand in the shade, there it made them 2 x too pale)"""
import unreal as U, sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue_materials as M
ME, AT, EA, SM, BM, ST = M.ME, M.AT, M.EA, U.MaterialShadingModel, U.BlendMode, U.MaterialSamplerType; D = "/Game/HOUSE/"; PP = U.TranslucencyLightingMode.TLM_SURFACE_PER_PIXEL_LIGHTING
class G(M.G):
    def __init__(s, name, shading, **props):
        p = D + name; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else AT.create_asset(name, D[:-1], U.Material, U.MaterialFactoryNew()); s.p = p; M.wipe(s.m); s.x = 0
        for k, v in {**dict(shading_model=shading, blend_mode=BM.BLEND_TRANSLUCENT, two_sided=True, translucency_lighting_mode=PP, used_with_instanced_static_meshes=True), **props}.items(): s.m.set_editor_property(k, v)
    def fixed(g, col):
        """colour of a see-through sheet. fixed=1: sun and sky on it are a number (light = radiance of a white card there) instead of live light. The engine prepares no fine shadow pages for see-through sheets, a sun-lit pane showed a black wedge in every second frame (r.Shadow.Virtual.TranslucentQuality=1 would cure it for all, but builds every shader anew). Only for sheets that stand in the sun; one that turns away (the door) gets live light"""
        k = g.hlsl("return F*smoothstep(.985,.999,abs(N.y));", 1, F=g.sp("fixed", 0), N=g.n("VertexNormalWS"))      # only while the sheet stands parallel to the back wall: a door that turns goes over to live light
        g.out(g.hlsl("return B*(1-F);", 3, B=col, F=k), "BASE_COLOR"); g.out(g.hlsl("return B*L*F;", 3, B=col, L=(g.vp("light", 15.5, 14.3, 12.5, 1), ""), F=k), "EMISSIVE_COLOR")
COS = "float c=max(abs(dot(normalize(V),normalize(N))),.2); "
def glass():
    g = G("M_HouseGlass", SM.MSM_THIN_TRANSLUCENT); v = g.n("CameraVectorWS"); n = g.n("VertexNormalWS")
    K = g.hlsl("return S*(F>0?1:B);", 1, S=g.sp("spec", 1), F=g.n("TwoSidedSign"), B=g.sp("back", 1))
    T = g.hlsl(COS + "return .92*lerp(T,pow(max(T,.001),min(1/c,2.5)),P);", 3, V=v, N=n, T=(g.vp("trans", .93, .95, .94, 1), ""), P=g.sp("path", 0))      # path=1: thick or coloured glass gets darker where one looks along the wall
    # LIGHT's exact pane (M.pane), but a face with spec 0 mirrors NOTHING: layers behind the first one mirror the open sky, and in a dim room even 1 % of that is brighter than the table
    i = dict(V=v, N=g.n("PixelNormalWS"), C=g.vp("col", 0, 0, 0, 1), K=K, Z=K)
    g.out(g.hlsl(M.PANE + "return Z>.005?saturate(max(C,.04)/k):C;", 3, **i), "BASE_COLOR"); g.out(g.hlsl(M.PANE + "return Z>.005?1-k:0;", 1, **i), "METALLIC"); g.out(K, "SPECULAR"); g.out(g.sp("rough", .03), "ROUGHNESS"); g.out(g.sp("opacity", 0), "OPACITY")
    g.link(g.hlsl(M.PANE + "if(Z<=.005) return T/.92; " + M.PASS, 3, T=T, **i), g.n("ThinTranslucentMaterialOutput"), "TransmittanceColor"); g.done()
OUTN = dict(tangent_space_normal=False, allow_front_layer_translucency=False)      # only the frontmost see-through layer gets a sharp mirror image: that must be the glass, not the dust in front of it
def outward(g): return g.op("Multiply", g.op("Multiply", g.n("VertexNormalWS"), g.n("TwoSidedSign")), g.sp("flip", 1))                      # flip=-1 if the mesh normals point into the house. The engine turns the normal towards the eye on back faces: turn it back, light must come from outside
def dirt():
    g = G("M_HouseDirt", SM.MSM_DEFAULT_LIT, **OUTN); v = g.n("CameraVectorWS"); n = g.n("VertexNormalWS"); t = g.tex("dirt", "Masks")
    side = g.hlsl("return dot(V,N)*F>0;", 1, V=v, N=n, F=g.sp("flip", 1)); g.fixed(g.hlsl("return lerp(I,O,S);", 3, S=side, I=(g.vp("inside", .47, .45, .41, 1), ""), O=(g.vp("outside", .22, .21, .19, 1), ""))); g.out(g.c(1), "ROUGHNESS"); g.out(g.c(0), "SPECULAR"); g.out(outward(g), "NORMAL")
    g.out(g.hlsl(COS + "return min((pow(T.r,P)*R+T.g*G+T.b*B+H)/c,.65);", 1, V=v, N=n, T=(t, "RGB"), R=g.sp("k_r", .055), G=g.sp("k_g", .05), B=g.sp("k_b", .09), H=g.sp("haze", .0025), P=g.sp("power", 1)), "OPACITY"); g.done()
def screen():
    g = G("M_HouseScreen", SM.MSM_DEFAULT_LIT, **OUTN); v = g.n("CameraVectorWS"); n = g.n("VertexNormalWS"); wp = g.n("WorldPosition")
    g.fixed((g.vp("col", .045, .045, .047, 1), "")); g.out(g.c(.8), "ROUGHNESS"); g.out(g.c(.2), "SPECULAR"); g.out(outward(g), "NORMAL")
    g.out(g.hlsl(COS + "float a=1-pow(.73,1/c); float2 q=float2(P.x+P.y,P.z)/PI_; float2 w=max(fwidth(q),1e-4); float2 d=abs(frac(q)-.5); float2 l=smoothstep(.5-.075-w*.5,.5-.075+w*.5,d); float t=max(l.x,l.y)*.92; return lerp(t,a,smoothstep(.22,.5,max(w.x,w.y)));", 1, V=v, N=n, P=wp, PI_=g.sp("pitch_cm", .14)), "OPACITY"); g.done()
def lamp():
    g = G("M_HouseLamp", SM.MSM_DEFAULT_LIT, blend_mode=BM.BLEND_OPAQUE, two_sided=False, used_with_nanite=True); g.out((g.vp("col", .78, .76, .72, 1), ""), "BASE_COLOR"); g.out(g.sp("rough", .32), "ROUGHNESS"); v = g.n("CameraVectorWS"); n = g.n("VertexNormalWS")
    g.out(g.hlsl("return C*S*O*(.55+.45*saturate(dot(V,N)));", 3, C=(g.vp("lampcol", 1, .74, .44, 1), ""), S=g.sp("strength", 3), O=g.sp("glow", 0), V=v, N=n), "EMISSIVE_COLOR"); g.done()
def plant():
    g = G("M_HousePlant", SM.MSM_TWO_SIDED_FOLIAGE, blend_mode=BM.BLEND_MASKED, used_with_nanite=True); v = g.n("VertexColor"); t = g.tex("col"); b = g.op("Multiply", (t, "RGB"), g.op("Multiply", g.hlsl(M.LIN, C=v), g.c(4))); g.out(g.hlsl("return B*K;", 3, B=b, K=g.sp("k", .62)), "BASE_COLOR")
    g.out(g.hlsl("return saturate(T*C/M*K);", 3, T=(g.vp("trans", .04, .08, .01, 1), ""), C=(t, "RGB"), M=(g.vp("mean", .2, .2, .2, 1), ""), K=g.sp("through", .25)), "SUBSURFACE_COLOR")
    r = g.tex("rough_tex", "Masks"); g.out(g.hlsl("return clamp(R*K+B,.08,1);", 1, R=(r, "R"), K=g.sp("rough_mul", 1), B=g.sp("rough_add", 0)), "ROUGHNESS"); g.out(g.sp("spec", .1), "SPECULAR")
    n = g.tex("nor", "Normal"); g.out(g.hlsl("return normalize(float3(N.x*K,-N.y*K,N.z));", 3, N=(n, "RGB"), K=g.sp("bump", 1)), "NORMAL")      # the film's pictures have their green the other way up
    a = g.tex("alpha", "LinearColor", default="/Engine/EngineResources/WhiteSquareTexture"); a.set_editor_property("sampler_type", ST.SAMPLERTYPE_COLOR); g.out((a, "R"), "OPACITY_MASK"); g.done()
def steady(e, dx, dy):
    """the sampler gets how fast its position changes from engine nodes. Worked out behind a Custom node it is the difference to the neighbour pixel, and at an edge that is another object: pale dots of the coarsest picture (found by LIGHT, STORE 34)"""
    e.set_editor_property("mip_value_mode", U.TextureMipValueMode.TMVM_DERIVATIVE)
    for q, names in ((dx, ("DDX(UVs)", "CoordinatesDX", "DDX")), (dy, ("DDY(UVs)", "CoordinatesDY", "DDY"))): assert any(ME.connect_material_expressions(q, "", e, n) for n in names), names
    return e
def ddp(g, P): L = [g.n(k) for k in ("DDX", "DDY")]; [g.link(P, e) for e in L]; return L
def slab():
    g = G("M_HouseSlab", SM.MSM_DEFAULT_LIT, blend_mode=BM.BLEND_OPAQUE, two_sided=True, used_with_nanite=True); b = g.tex("base"); o = g.tex("orm", "Masks"); n = g.tex("n", "Normal")
    wp = g.n("WorldPosition"); N = g.n("VertexNormalWS"); sz = g.sp("size", 2); uv, dx, dy = [g.hlsl("float3 q=abs(N); return (q.z>.6?P.xy:q.x>q.y?P.yz:P.xz)/(100*S);", 2, P=q, N=N, S=sz) for q in [wp] + ddp(g, wp)]; d = steady(g.tex("dcol", uv=uv), dx, dy); e = steady(g.tex("dn", "Normal", uv=uv), dx, dy)
    g.out(g.hlsl("float3 r=clamp(D/M,.3,2.2); return saturate(B*T*lerp(1,r,K));", 3, B=(b, "RGB"), D=(d, "RGB"), M=(g.vp("dmean", 1, 1, 1, 1), ""), T=(g.vp("tint", 1, 1, 1, 1), ""), K=g.sp("grain", .7)), "BASE_COLOR"); g.out(g.sp("spec", .35), "SPECULAR"); g.out((o, "B"), "METALLIC")
    g.out(g.hlsl("float l=dot(D/M,float3(.33,.34,.33)); return clamp(R+(1-l)*.18*K,.2,1);", 1, R=(o, "G"), D=(d, "RGB"), M=(g.vp("dmean", 1, 1, 1, 1), ""), K=g.sp("grain", .7)), "ROUGHNESS")
    g.out(g.hlsl("return normalize(float3(N.xy+D.xy*K,N.z));", 3, N=(n, "RGB"), D=(e, "RGB"), K=g.sp("bump", 1)), "NORMAL"); g.done()
def used():
    g = G("M_HouseUsed", SM.MSM_DEFAULT_LIT, blend_mode=BM.BLEND_OPAQUE, two_sided=True, used_with_nanite=True); b = g.tex("base"); o = g.tex("orm", "Masks"); n = g.tex("n", "Normal"); P = g.op("LinearInterpolate", g.n("WorldPosition"), g.op("Add", g.n("LocalPosition"), (g.vp("at", 0, 0, 0, 0), "RGB")), g.sp("door", 0))
    N = g.n("VertexNormalWS")
    uv = g.hlsl("""float3 p=P*.01; if(D>.5) return float2(saturate((p.x+.46)/.92)*.499+(p.y<.1381?.5:0),1-p.z/2.05); bool back=abs(N.y)>abs(N.x); float u=back?(p.x-1.70)/3.2:(p.z<1?(p.y-.70)/3.2:(p.y-.10)/4.6),v=p.z<1?p.z/.875:(p.z-1.44)/.8; if(abs(N.z)>.6||u<.002||u>.998||v<.002||v>.998) return .999; return float2(u,((back?0:1)+(p.z<1?0:2)+1-v)*.25);""", 2, P=P, N=N, D=g.sp("door", 0))
    dx, dy = [g.hlsl("""float3 d=E*.01; float z=P.z*.01; if(D>.5) return float2(d.x/.92*.499,-d.z/2.05); bool back=abs(N.y)>abs(N.x); return float2(back?d.x/3.2:d.y/(z<1?3.2:4.6),-d.z/(z<1?.875:.8)*.25);""", 2, E=q, P=P, N=N, D=g.sp("door", 0)) for q in ddp(g, P)]; m = steady(g.tex("used", "Masks", uv=uv), dx, dy)
    q = dict(M=(m, "RGB"), K=g.sp("amount", 1), F=g.hlsl("return D>.5?1:step(abs(N.z),.6);", 1, N=N, D=g.sp("door", 0)))
    g.out(g.hlsl("float a=K*F,d=(M.g*2-1)*a; float3 c=B*(d>0?1-.55*d:1-.45*d); c=lerp(c,c*.75+float3(.10,.092,.078),saturate(M.b*a)*.55); return saturate(c*(1-.10*M.r*a));", 3, B=(b, "RGB"), **q), "BASE_COLOR")
    g.out(g.hlsl("float a=K*F,r=lerp(R,GR,saturate(M.r*a)*.85); r=lerp(r,.74,saturate(M.b*a)*.8); return clamp(r+max(M.g*2-1,0)*a*.12,.06,1);", 1, R=(o, "G"), GR=g.sp("grease", .24), **q), "ROUGHNESS"); g.out((o, "B"), "METALLIC"); g.out(g.sp("spec", .5), "SPECULAR"); g.out((n, "RGB"), "NORMAL"); g.done()
# a drinking glass with water, traced: the mesh is only its closed outer hull (every pixel once, nothing to sort). All in cm, z from the foot. Ge = outer radius foot, top, inner radius foot, top; He = height, thickness of the foot, water level
TUM = """struct TG { float4 G; float3 H;
 float med(float3 p){ if(p.z<0||p.z>H.x) return 1; float r=length(p.xy); if(r>lerp(G.x,G.y,p.z/H.x)) return 1; if(p.z>H.y&&r<lerp(G.z,G.w,(p.z-H.y)/(H.x-H.y))) return p.z<H.z?1.333:1; return 1.5; }
 float cone(float3 o,float3 d,float za,float ra,float zb,float rb){ float k=(rb-ra)/(zb-za),c=ra+k*(o.z-za),a=dot(d.xy,d.xy)-k*k*d.z*d.z,b=dot(o.xy,d.xy)-c*k*d.z,q=dot(o.xy,o.xy)-c*c,D=b*b-a*q; if(D<0||abs(a)<1e-6) return 1e5; D=sqrt(D); float t=min((-b-D)/a,(-b+D)/a),u=max((-b-D)/a,(-b+D)/a); float z=o.z+d.z*t; if(t>1e-3&&z>=za&&z<=zb) return t; z=o.z+d.z*u; if(u>1e-3&&z>=za&&z<=zb) return u; return 1e5; }
 float pln(float3 o,float3 d,float z,float r){ if(abs(d.z)<1e-5) return 1e5; float t=(z-o.z)/d.z; return (t>1e-3&&length(o.xy+d.xy*t)<=r)?t:1e5; }
 float3 cn(float3 p,float k){ return normalize(float3(normalize(p.xy),-k)); }
 void go(inout float3 o,inout float3 d,out float3 T,out float3 R,out float F0){ T=1; R=d; F0=0; float n=1; bool first=true; float ko=(G.y-G.x)/H.x,ki=(G.w-G.z)/(H.x-H.y);
  [loop] for(int i=0;i<14;i++){ float3 N=float3(0,0,1); float t=cone(o,d,0,G.x,H.x,G.y),u; int w=0; u=cone(o,d,H.y,G.z,H.x,G.w); if(u<t){t=u;w=1;} u=pln(o,d,0,G.x); if(u<t){t=u;w=2;} u=pln(o,d,H.x,G.y); if(u<t){t=u;w=2;} u=pln(o,d,H.y,G.z); if(u<t){t=u;w=2;} u=pln(o,d,H.z,lerp(G.z,G.w,(H.z-H.y)/(H.x-H.y))); if(u<t){t=u;w=2;}
   if(t>9e4) break; if(n>1.4) T*=exp(-t*float3(.030,.012,.018)); o+=d*t; if(w<2) N=cn(o,w==0?ko:ki); if(dot(N,d)>0) N=-N; float m=med(o+d*.004); if(abs(m-n)<.01) continue;
   float c=-dot(N,d),e=n/m,s=1-e*e*(1-c*c); if(s<=0){ d=reflect(d,N); continue; }
   s=sqrt(s); float rs=(n*c-m*s)/(n*c+m*s),rp=(n*s-m*c)/(n*s+m*c),f=saturate(.5*(rs*rs+rp*rp)); if(first){ R=reflect(d,N); F0=f; first=false; } T*=1-f; d=normalize(e*d+(e*c-s)*N); n=m; } }
 float4 prj(float3 p,float3 A,float3 C){ return mul(float4(p+A-C+ResolvedView.TranslatedWorldCameraOrigin,1),ResolvedView.TranslatedWorldToClip); }
 float3 env(float3 o,float3 d,float3 A,float4 W0,float4 W1,float4 W2,float K){ if(d.y>-1e-3) return 1; float3 p=o+A; p+=d*(-p.y/d.y); float4 w[3]={W0,W1,W2}; float a=0; for(int i=0;i<3;i++){ float2 q=min(p.xz-w[i].xz,w[i].yw-p.xz); a=max(a,saturate(min(q.x,q.y)*.25)); } return lerp(float3(1,1,1),K*lerp(float3(.75,.95,.62),float3(1.35,1.6,1.9),saturate((p.z-110)/70)),a); }
}; TG g; g.G=Ge; g.H=He.xyz; float3 d=-normalize(V),o=P-A.xyz-d*.01,T,R; float F0; float3 o0=o; g.go(o,d,T,R,F0); """
MARCH = """float2 uv=0; float hit=0,st=.35,t0=0,t=.35; [loop] for(int i=0;i<28;i++){ float4 q=g.prj(o+d*t,A.xyz,C); float2 v=q.xy/q.w*float2(.5,-.5)+.5; if(any(v<.002)||any(v>.998)||q.w<1) break; uv=v; float z=CalcSceneDepth(ViewportUVToBufferUV(v)); if(q.w>z&&q.w-z<3+(t-t0)*1.5){ float a=t0,b=t; for(int j=0;j<5;j++){ float m=(a+b)*.5; q=g.prj(o+d*m,A.xyz,C); v=q.xy/q.w*float2(.5,-.5)+.5; if(q.w>CalcSceneDepth(ViewportUVToBufferUV(v))) b=m; else a=m; } q=g.prj(o+d*b,A.xyz,C); uv=q.xy/q.w*float2(.5,-.5)+.5; hit=1; break; } t0=t; st*=1.27; t+=st; } """
def tumbler():
    g = G("M_HouseTumbler", SM.MSM_UNLIT, two_sided=False); q = lambda: dict(V=g.n("CameraVectorWS"), P=g.n("WorldPosition"), C=g.n("CameraPositionWS"), A=(g.vp("axis", 0, 0, 0, 0), "RGBA"), Ge=(g.vp("radii", 3, 3.7, 2.8, 3.5, ), "RGBA"), He=(g.vp("heights", 13, 1, 9, 0), "RGBA"))
    u = g.hlsl(TUM + MARCH + "return float3(uv,hit);", 3, **q()); b = g.hlsl(TUM + "float4 c=g.prj(P-A.xyz,A.xyz,C); float4 e=g.prj(float3(0,0,.1),A.xyz,C); float2 v=e.xy/e.w*float2(.5,-.5)+.5; float w=ResolvedView.ViewToClip[0][0]*.5*(Ge.x*1.9)/e.w; return clamp(v+float2(w*S,0),.004,.996);", 2, S=g.c(1), **q())
    b2 = g.hlsl(TUM + "float4 e=g.prj(float3(0,0,.1),A.xyz,C); float2 v=e.xy/e.w*float2(.5,-.5)+.5; float w=ResolvedView.ViewToClip[0][0]*.5*(Ge.x*1.9)/e.w; return clamp(v-float2(w,0),.004,.996);", 2, **q())
    def scene(uv): e = g.n("SceneColor"); g.link(uv, e); return (e, "RGB")
    sd = g.n("SceneDepth"); rect = [(g.vp(n, *d), "RGBA") for n, d in (("win0", (-275, -155, 80, 202)), ("win1", (-30, 30, 25, 190)), ("win2", (189, 309, 110, 201)))]
    g.out(g.hlsl(TUM + """float3 a=.5*(S1+S2)*Am; float3 thru=lerp(a*g.env(o,d,A.xyz,W0,W1,W2,K),SC,U.z); float3 r=a*g.env(o0,R,A.xyz,W0,W1,W2,K); return max(T*thru+F0*r+0*Z,0);""", 3, U=u, SC=scene(g.hlsl("return U.xy;", 2, U=u)), S1=scene(b), S2=scene(b2), Am=g.sp("ambient", 1.6), K=g.sp("window", 14), W0=rect[0], W1=rect[1], W2=rect[2], Z=sd, **q()), "EMISSIVE_COLOR"); g.out(g.c(1), "OPACITY"); g.done()
glass(); dirt(); screen(); lamp(); plant(); slab(); used(); tumbler(); U.log("BY HOUSE materials done")
