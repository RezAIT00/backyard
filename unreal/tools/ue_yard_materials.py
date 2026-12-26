"""Garden materials of the film (area YARD), in /Game/YARD/. Rebuilt from this file. Imported by ue_yard.py; alone:  ./ue.sh ue_yard_materials.py [name name...]
Others may use them: M_Blade (vertex colour = blade colour, a = light let through; uv0 = wind weight, phase/2pi; custom data dryness, tone, shade), M_SoilBit (vertex colour x tone), M_Soil (vertex colour wear, moss, dry, density; world position)."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import unreal as U, ue_materials as M, ue_wind as WI
EA = U.EditorAssetLibrary; ME = U.MaterialEditingLibrary; SM = U.MaterialShadingModel; BM = U.BlendMode; F = "/Game/YARD"
PH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "scene/backyard-pov-scene/assets").replace("\\", "/")
T_ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "export/tex").replace("\\", "/") + "/"
class G(M.G):
    """as ue_materials.G, but in my own folder"""
    def __init__(s, name, shading=None, blend=None, two=False, folder=F, **props):
        p = folder + "/" + name; s.m = EA.load_asset(p) if EA.does_asset_exist(p) else M.AT.create_asset(name, folder, U.Material, U.MaterialFactoryNew()); s.p = p; M.wipe(s.m); s.x = 0
        for k, v in dict(shading_model=shading or SM.MSM_DEFAULT_LIT, blend_mode=blend or BM.BLEND_OPAQUE, two_sided=two, used_with_nanite=True, used_with_instanced_static_meshes=True, **props).items(): s.m.set_editor_property(k, v)
    def done(s):
        for k in ("used_with_voxels", "used_with_nanite_voxels"):
            try: s.m.set_editor_property(k, True); break
            except Exception: pass
        return super().done()
    def cd(s, i, d=0.): return s.n("PerInstanceCustomData", data_index=i, const_default_value=d)
    def lin(s): v = s.n("VertexColor"); return s.hlsl(M.LIN, C=v), v
    def cut(s, e, *o):     # a float4 or float3 node -> chosen channels
        return s.link(e, s.n("ComponentMask", r="r" in o[0], g="g" in o[0], b="b" in o[0], a="a" in o[0]))
def soil_tex(): return {k: M.texture(f"{PH}/ph/{f}", F + "/Textures", r) for k, f, r in (("farm", "farm_soil/farm_soil_Diffuse_2k.jpg", "base"), ("farm_n", "farm_soil/farm_soil_nor_gl_2k.jpg", "n"), ("mud", "brown_mud_02/brown_mud_02_Diffuse_2k.jpg", "base"), ("dead", "withered_grass/withered_grass_Diffuse_2k.jpg", "base"))}
def blade():
    """film LAWN/build.py blade_mat: straw by dryness, blue-dark by shade, tone per clump; light through the leaf; paler underside"""
    g = G("M_Blade", SM.MSM_TWO_SIDED_FOLIAGE, two=True); c, v = g.lin(); sd = g.n("TwoSidedSign"); d, t, s = g.cd(0, .3), g.cd(1, 1.), g.cd(2, 0.)
    ao = g.hlsl("return exp(-K*saturate(Cv)*(1-saturate(U.x/H)));", 1, H=g.sp("sward_h", .045), Cv=g.cd(3, 0.), U=g.n("TextureCoordinate", coordinate_index=1), K=g.sp("sward_depth", 1.8)); g.out(ao, "AMBIENT_OCCLUSION")      # light lost between the blades; no 4th custom value = none
    q = g.hlsl("""float3 c=C; float k=smoothstep(.18,1.,D)*.62, l=dot(c,float3(.3,.6,.1)); c=lerp(c,float3(1.42,1.02,.50)*pow(max(l,1e-4),.85),k); c=lerp(c,c*float3(.80,.92,1.),S*.5); return c*max(T,.35)*pow(Ao,Pw);""", 3, C=c, D=d, T=t, S=s, Ao=ao, Pw=g.sp("sward_dark", .5))
    g.out(g.hlsl("float m=A*.86; return (Sd>0?q:q*float3(1.08,1.06,1.12)+float3(.008,.010,.007))*(1-m)*K;", 3, q=q, A=(v, "A"), Sd=sd, K=g.sp("diffuse", 1.)), "BASE_COLOR")
    g.out(M.leaf_light(g, g.hlsl("return min(q*float3(2.05,2.05,.85),.9)*A*.86*K*pow(Ao,P);", 3, q=q, A=(v, "A"), K=g.sp("through", 1.), Ao=ao, P=g.sp("sward_back", 2.))), "SUBSURFACE_COLOR")      # what shines through a blade, sun or sky, had to come past its neighbours first
    g.out(g.hlsl("return Sd>0?.36:.56;", 1, Sd=sd), "ROUGHNESS"); g.out(g.hlsl("return (Sd>0?.375:.21)*(1-A*.86)*K;", 1, Sd=sd, A=(v, "A"), K=g.sp("spec", 1.)), "SPECULAR")     # film: IOR 1.42 = F0 .030, and the gloss only has the share that is not let through
    uv = g.n("TextureCoordinate"); w = g.cut(uv, "r"); ph = g.op("Multiply", g.cut(uv, "g"), g.c(6.28318)); g.out(WI.blade(g, w, ph), "WORLD_POSITION_OFFSET"); return g.done()
def soilbit():
    g = G("M_SoilBit"); c, v = g.lin(); g.out(g.hlsl("return C*max(T,.35);", 3, C=c, T=g.cd(1, 1.)), "BASE_COLOR"); g.out(g.c(.93), "ROUGHNESS"); g.out(g.c(.25), "SPECULAR"); return g.done()
def mulch():
    """heaps of the same scanned bark (mulch.py). The chips of a heap carry their own tone in the vertex colour: r grey .. red-brown, g brightness / 2, b light that gets down to it"""
    chip("M_Mulch", True)
def chip(name="M_Chip", heap=False):
    """bark mulch: photo-scanned bark. Per chip: weathered grey .. fresh red-brown, and brightness"""
    R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/assets/ph/bark_debris_01/bark_debris_01_"; g = G(name); v = g.n("VertexColor") if heap else None; X = [M.texture(R + f, F + "/Textures", r) for f, r in (("Diffuse_2k.jpg", "base"), ("nor_dx_2k.jpg", "n"), ("arm_2k.jpg", "orm"))]
    def tx(k, t, kind): e = g.tex(k, kind); e.set_editor_property("texture", t); return e
    a, n, o = tx("col", X[0], "Color"), tx("n", X[1], "Normal"), tx("arm", X[2], "Masks"); g.out(g.hlsl("float l=dot(C,float3(.3,.6,.1)); float3 c=lerp(l*float3(1.28,.98,.74),C*float3(1.12,.92,.80),smoothstep(.25,.9,R)); return c*max(T*Q,.3)*lerp(.55,1,A)*.95*lerp(.55,1,H);", 3, C=(a, "RGB"), R=(v, "R") if heap else g.cd(0, .5), T=(v, "G") if heap else g.cd(1, 1.), A=(o, "R"), H=(v, "B") if heap else g.c(1.), Q=g.c(2. if heap else 1.)), "BASE_COLOR")
    if heap: g.out(g.hlsl("return lerp(.35,1,H)*A;", 1, H=(v, "B"), A=(o, "R")), "AMBIENT_OCCLUSION")
    g.out(g.hlsl("return clamp(R,.6,1);", 1, R=(o, "G")), "ROUGHNESS"); g.out((n, "RGB"), "NORMAL"); g.out(g.c(.25), "SPECULAR"); return g.done()
NOISE = """struct BYN { float h(float3 p) { p=frac(p*float3(.1031,.1030,.0973)); p+=dot(p,p.yzx+33.33); return frac((p.x+p.y)*p.z); }
 float g(float3 i,float3 f) { int k=(int)(h(i)*12); float2 q=k<4?f.xy:k<8?f.xz:f.yz; return ((k&1)?-q.x:q.x)+((k&2)?-q.y:q.y); }
 float n(float3 p) { float3 i=floor(p),f=p-i,u=f*f*f*(f*(f*6-15)+10); float2 e=float2(0,1); return .5+.491*lerp(lerp(lerp(g(i,f),g(i+e.yxx,f-e.yxx),u.x),lerp(g(i+e.xyx,f-e.xyx),g(i+e.yyx,f-e.yyx),u.x),u.y),lerp(lerp(g(i+e.xxy,f-e.xxy),g(i+e.yxy,f-e.yxy),u.x),lerp(g(i+e.xyy,f-e.xyy),g(i+e.yyy,f-e.yyy),u.x),u.y),u.z); }
 float fb(float3 p,int o,float r) { float a=1,s=0,t=0; for(int i=0;i<o;i++) { s+=a*n(p); t+=a; a*=r; p=p*2+17.1; } return s/t; } }; BYN B; """          # gradient noise with the spread of Blender's Noise Texture, so the film's thresholds hold (detail d = d+1 octaves)
BIRCH = NOISE.replace("BYN B; ", "") + """struct BK : BYN { float len(float3 o) { return max(smoothstep(.655,.70,n(o*float3(15,15,165))),.8*smoothstep(.67,.72,n(o*float3(31,31,300)+7.3))); } float pat(float3 o) { return fb(o*7,4,.5); }
 float crk(float3 o) { return smoothstep(.03,.26,abs(fb(o*float3(62,62,34)+1.9,3,.55)-.5)*2); } float dot_(float3 o) { return smoothstep(.66,.72,n(o*float3(90,90,330)+4.1)); }
 float hgt(float3 o,float r) { float p=smoothstep(.61,.67,pat(o)); p=max(p,1-smoothstep(-.1,.5,o.z)); return r>.014?lerp(-.0007*len(o),.0012+.0035*crk(o),p):.0004*dot_(o)+.0008*fb(o*float3(150,150,60),2,.5); } }; BK K;
float3 ob=float3(P.x,-P.y,P.z)*.01; float rad=V.r*V.r*.17; float fa=saturate(1.7-length(E-P)*.01*.00085/.0032); """      # fa: 1 up to 2.5 m, 0 from 6.4 m
def aff(g, src, a, b, c, d, ox=0., oy=0.):
    """(a x + b y + ox, c x + d y + oy) from engine nodes only (from ue_world_materials.py)"""
    X = g.op("ComponentMask", src, r=True, g=False, b=False, a=False); Y = g.op("ComponentMask", src, r=False, g=True, b=False, a=False); k = lambda u, v: g.n("Constant2Vector", r=float(u), g=float(v)); return g.op("Add", g.op("Add", g.op("Multiply", X, k(a, c)), g.op("Multiply", Y, k(b, d))), k(ox, oy))
def soil():
    """film soil_mat: crumbly soil and mud, dead stems between the shoots, damp and moss"""
    T = soil_tex(); g = G("M_Soil"); P = g.n("WorldPosition", world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); c, v = g.lin()
    uv = lambda sz, r: aff(g, P, math.cos(r) / sz * .01, math.sin(r) / sz * .01, -math.sin(r) / sz * .01, math.cos(r) / sz * .01, 0., 1.)      # same place as before, but from engine nodes: in a Custom node every edge of a blade got one pixel of the coarsest picture
    def tx(k, u, kind="Color"): e = g.tex(k, kind, uv=u); e.set_editor_property("texture", T[k]); return e
    u1 = uv(1.7, .4); a, b, w, n = tx("farm", u1), tx("mud", uv(1.15, 1.9)), tx("dead", uv(1.3, 2.6)), tx("farm_n", u1, "Normal")
    c0 = g.hlsl(NOISE + """float3 p=float3(P.x,-P.y,P.z)*.01; float wear=V.r,moss=V.g,dry=V.b; float f=saturate((B.fb(p*1.7,3,.5)-.42)/.16);
float3 s=lerp(a,b,f)*lerp(float3(.30,.325,.37),float3(.62,.655,.72),saturate((wear-.3)/.6)); float3 c=lerp(s,w*float3(.24,.24,.23),(1-saturate((wear-.25)/.5))*.72); c=lerp(c,c*float3(.50,.48,.46),saturate(.55-dry)*.8); return lerp(c,float3(.055,.066,.018),moss*.65);""", 3, P=P, V=c, a=(a, "RGB"), b=(b, "RGB"), w=(w, "RGB"))
    sw = g.n("RayTracingQualitySwitch"); g.link(c0, sw, "Normal"); g.link(g.hlsl("return lerp(C,float3(.050,.078,.022),saturate(D));", 3, C=c0, D=(v, "A")), sw, "RayTraced"); g.out(sw, "BASE_COLOR")      # blades are not in the ray tracing world: there the ground itself is as green as the lawn, so shade gets the lawn's light back
    g.m.set_editor_property("tangent_space_normal", False)
    g.out(g.hlsl(NOISE + """float2 U=float2(cos(.4),sin(.4)),W=float2(-sin(.4),cos(.4)); U.y=-U.y; float2 d=U*N.x+float2(W.x,W.y)*N.y; d=float2(cos(.4)*N.x+sin(.4)*N.y,-sin(.4)*N.x+cos(.4)*N.y);
float3 p=float3(P.x,-P.y,P.z)*.95; float e=.35,h=B.fb(p,3,.65); float2 k=float2(B.fb(p+float3(e,0,0),3,.65)-h,B.fb(p+float3(0,e,0),3,.65)-h)/e*.40*saturate(1-Z/600); d-=k; return normalize(G*max(N.z,.2)+float3(d.x,-d.y,0));""", 3, N=(n, "RGB"), P=P, G=g.n("VertexNormalWS"), Z=g.n("PixelDepth")), "NORMAL")
    g.out(g.hlsl("return exp(-1.8*saturate(D));", 1, D=(v, "A")), "AMBIENT_OCCLUSION"); g.out(g.c(.95), "ROUGHNESS"); g.out(g.c(.2), "SPECULAR"); g.done(); g = G("M_lawn_grass"); g.out(g.c(.05, .08, .02), "BASE_COLOR"); return g.done()
TREE_WPO = WI.CORE + """float3 lag=float3(-.8,-.3,0),fr=float3(.36,.78,1.65)*6.2832,ln=float3(1,.75,.55),os=float3(.34,.5,.75),o=0; float2 pp=P0.xy*float2(.01,-.01); float s=0; float2 D=0; for(int i=0;i<3;i++) { s=W.at(T+lag[i],pp,K); D=W.dir(T+lag[i],pp); float f=(PH[i]*.04775+.85)*fr[i],l=pow(s,1.6)*ln[i],q=s*os[i];
 float a=sin(T*f+PH[i])*q,c=sin(T*f*.83+PH[i]*1.7)*q*.7,z=sin(T*f*1.21+PH[i]*2.3)*q*.8-l*.25; o+=float3(D*l+float2(.94,.34)*a+float2(-.34,.94)*c,z)*w3[i]*100; }
float3 r=P-P0; float an=pow(s,1.6)*lean*(lph*.12+.6); o+=float3(D*r.z,-dot(r.xy,D))*an; float ph=V.g*6.2832+lph; float A2=(W.ss(.16,.85,s)*.42+s*.10)*(sin(T*3.1+ph*3)*.38+.62), f=(sin(ph*7)*.18+1)*23.2;
float roll=(sin(T*f+ph)*.62+sin(T*f*1.73+ph*2.1)*.38)*A2, pitch=(sin(T*f*.81+ph*1.3)*.75+sin(T*f*.31+ph*4)*.5)*A2*.8; return (o+N*((Va-.5)*32*roll+V.b*16*pitch)*sc)*A;"""
FALL = """float per=PH.x, H=w3.z*100, t=frac(T/per+PH.y)*per, D=w3.z/.85, k=saturate(t/D), q=1-k; float2 W2=float2(.94,.34), S2=float2(-.34,.94); float a=(D-min(t,D))*PH.z, sw=t*3.0+PH.y*50; float3 L2=P-P0;
float g=smoothstep(0,.25,t)*(1-smoothstep(per-1.5,per-.1,t)); float c=cos(a*.45),s=sin(a*.45); L2=float3(L2.x*c-L2.y*s,L2.x*s+L2.y*c,L2.z); float r=(sin(sw)*.9+a*.0)*pow(q,.35)*step(t,D)+a*(PH.z>3.6?1:0); c=cos(r); s=sin(r); L2=float3(L2.x,L2.y*c-L2.z*s,L2.y*s+L2.z*c);
return P0+L2*g+float3(-W2*q*w3.y*100+S2*cos(sw)*26*pow(q,.5)*step(t,D),H*q+abs(sin(sw))*5*q)-P;"""
def tree_leaf(name="M_TreeLeaf", fall=False):
    """film TREES/lib.py leaf_mat: scan / its mean, own colour above, below and through, tint and age per shoot, yellowing, tar spots, damage"""
    g = G(name, SM.MSM_TWO_SIDED_FOLIAGE, two=True); c, v = g.lin(); uv = g.n("TextureCoordinate"); t = g.tex("col", uv=uv); tt = g.tex("trans_tex", "Color", uv=uv); tt.set_editor_property("sampler_type", U.MaterialSamplerType.SAMPLERTYPE_LINEAR_COLOR); tt.set_editor_property("texture", EA.load_asset(F + "/Textures/T_maple_trans_2k") or tt.get_editor_property("texture"))
    nt = g.tex("nor", "Normal", uv=uv); sd = g.n("TwoSidedSign"); tint, age, lph = g.cd(0, .5), g.cd(1, .05), g.cd(8, 0.); vec = lambda n, *d: (g.vp(n, *d, 1), "")
    q = g.hlsl(NOISE + """float2 uv=UV; if(uv.x<-.5) { int k=(int)round(-uv.x-2); return k==0?float4(.20,.17,.045,0):k==1?float4(.19,.08,.042,0):k==2?float4(.165,.12,.065,0):k==3?float4(.09,.05,.035,0):k==4?float4(.13,.075,.035,0):float4(.13,.105,.08,0); }
float ti=tint+.18*sin(V.g*69.1+lph*3), val=ti*.55+.72, warm=ti*.36+.82; float n=.5, spot=0, rim=0; [branch] if(Z<700) { n=B.fb(float3(uv*46,ti*9),2,.5); float2 p=(uv+float2(ti*7.3,ti*3.1+age*5))*15, ip=floor(p); float md=9; float2 mc=0; for(int j=-1;j<=1;j++) for(int i=-1;i<=1;i++) { float2 cc=ip+float2(i,j); float2 h=float2(B.h(float3(cc,1)),B.h(float3(cc,2))); float d=length(cc+h-p); if(d<md) { md=d; mc=float2(B.h(float3(cc,3)),B.h(float3(cc,4))); } }
 md+=(n-.5)*.22; float sz=mc.y*.17+.07; float on=(mc.x+age*.10>.915)?spots:0; spot=on*(1-smoothstep(-.02,.02,md-sz)); rim=smoothstep(-.10,-.01,md-sz); }
float ye=smoothstep(.30,.72,age+(n-.5)*.5), hurt=max(spot*.92,V.r); float th=TT*2; if(vein>1) th=pow(max(th,1e-3),vein); float3 k=max(TX/mean,1e-4), m=float3(val*warm,val,val), cc;
if(S>1.5) { float3 q0=float3(th*1.03,th,th); cc=lerp(q0*trn*m,sqrt(q0)*float3(.42,.27,.012),ye); cc=lerp(cc,float3(.045,.013,.002)*lerp(float3(2.4,3,3.2),1,rim),hurt); return float4(cc,1); }
if(Sd>0) { float3 q0=pow(k,.9); cc=lerp(q0*top*m,sqrt(q0)*float3(.36,.27,.035),ye); return float4(lerp(cc,float3(.10,.045,.016)*lerp(float3(2.4,3,3.2),1,rim),hurt),1); }
float3 q0=pow(k,.55); cc=lerp(q0*bot*m,sqrt(q0)*float3(.42,.35,.10),ye); cc=lerp(cc,float3(.12,.06,.025)*lerp(float3(2.4,3,3.2),1,rim),hurt); return float4(vein>1?cc*(th*.55+.45):cc,1);""", 4, UV=uv, V=c, TX=(t, "RGB"), TT=(tt, "R"), tint=tint, age=age, lph=lph, Sd=sd, Z=g.n("PixelDepth"), S=g.c(1.), vein=g.sp("vein", 1.), spots=g.sp("spots", 1.), mean=vec("mean", .182, .344, .019), top=vec("top", .038, .082, .020), bot=vec("bot", .088, .132, .058), trn=vec("trn", .112, .205, .0095))
    # the same node a second time for the light that comes through
    code = q.get_editor_property("code"); ins = {}
    q2 = g.hlsl(code, 4, UV=uv, V=c, TX=(t, "RGB"), TT=(tt, "R"), tint=tint, age=age, lph=lph, Sd=sd, Z=g.n("PixelDepth"), S=g.c(2.), vein=g.sp("vein", 1.), spots=g.sp("spots", 1.), mean=vec("mean", .182, .344, .019), top=vec("top", .038, .082, .020), bot=vec("bot", .088, .132, .058), trn=vec("trn", .112, .205, .0095))
    g.out(g.cut(q, "rgb"), "BASE_COLOR"); g.out(M.leaf_light(g, g.hlsl("return Q.rgb*Q.a*K;", 3, Q=q2, K=g.sp("through", 1.))), "SUBSURFACE_COLOR"); g.out(g.hlsl("return UV.x<-.5?.5:Sd>0?.40:.62;", 1, UV=uv, Sd=sd), "ROUGHNESS"); g.out(g.hlsl("return UV.x<-.5?.4:(Sd>0?.375:.21)*K;", 1, UV=uv, Sd=sd, K=g.sp("spec", .55)), "SPECULAR")
    g.out(g.hlsl("if(UV.x<-.5) return float3(0,0,1); return normalize(float3(N.x*K,-N.y*K,max(N.z,.05)));", 3, UV=uv, N=(nt, "RGB"), K=g.sp("bump", 0.)), "NORMAL")
    b = WI._base(g, None, False); a3 = lambda i: g.op("AppendVector", g.op("AppendVector", g.cd(i), g.cd(i + 1)), g.cd(i + 2))
    if fall: g.out(g.hlsl(FALL, 3, P=b["P"], T=b["T"], P0=WI._pivot(g), PH=g.op("AppendVector", g.op("AppendVector", g.cd(2, 90), g.cd(3)), g.cd(6, 3)), w3=g.op("AppendVector", g.op("AppendVector", g.c(0.), g.cd(5, 1)), g.cd(4, 4))), "WORLD_POSITION_OFFSET"); return g.done()
    g.out(g.hlsl(TREE_WPO, 3, **b, P0=WI._pivot(g), w3=a3(2), PH=a3(5), lph=lph, sc=g.cd(9, 1.), V=c, Va=(v, "A"), N=g.n("VertexNormalWS"), lean=g.sp("lean", .27), A=g.sp("wind", 1.)), "WORLD_POSITION_OFFSET"); return g.done()
def tree_tex(f, r): return M.texture(f"{PH}/{f}", F + "/Textures", r)
def inst(name, parent, tex={}, num={}, vec={}):
    q = f"{F}/{name}"; m = EA.load_asset(q) if EA.does_asset_exist(q) else M.AT.create_asset(name, F, U.MaterialInstanceConstant, U.MaterialInstanceConstantFactoryNew()); ME.set_material_instance_parent(m, EA.load_asset(parent))
    for p, t in tex.items(): ME.set_material_instance_texture_parameter_value(m, p, t)
    for p, x in num.items(): ME.set_material_instance_scalar_parameter_value(m, p, x)
    for p, x in vec.items(): ME.set_material_instance_vector_parameter_value(m, p, U.LinearColor(*x, 1))
    ME.update_material_instance(m); EA.save_asset(q, False); return m
def leaf():
    c2, t2, c4, t4, n4, b1, bt = [tree_tex("trees/" + f, r) for f, r in (("maple_2k.jpg", "base"), ("maple_trans_2k.jpg", "h"), ("maple_4k.jpg", "base"), ("maple_trans_4k.jpg", "h"), ("maple_nor_4k.jpg", "n"), ("birch_1k.jpg", "base"), ("birch_trans_1k.jpg", "h"))]; tree_leaf(); p = F + "/M_TreeLeaf"
    inst("MI_leaf_maple", p, dict(col=c2, trans_tex=t2)); inst("MI_leaf_maple_near", p, dict(col=c4, trans_tex=t4, nor=n4), dict(vein=1.9, bump=1.1), dict(bot=(.066, .100, .040), trn=(.076, .145, .0062))); inst("MI_leaf_maple_hero", p, dict(col=c4, trans_tex=t4, nor=n4), dict(vein=2.4, bump=1.1, spots=0.), dict(bot=(.066, .100, .040), trn=(.076, .145, .0062)))
    inst("MI_leaf_birch", p, dict(col=b1, trans_tex=bt), {}, dict(mean=(.178, .306, .062), top=(.036, .067, .025), bot=(.066, .096, .052), trn=(.064, .118, .017)))
    a = tree_tex("trees/maple_autumn_2k.jpg", "base"); g = G("M_Fallen", SM.MSM_TWO_SIDED_FOLIAGE, two=True); vc, v = g.lin(); uv = g.n("TextureCoordinate"); t = g.tex("col", uv=uv); sd = g.n("TwoSidedSign")
    q = g.hlsl("""if(UV.x<-.5) return UV.x>-6.5?float3(.13,.075,.035)/(1-tr):float3(.13,.105,.08)/(1-tr); float v=max(TX.r,max(TX.g,TX.b)); float3 c=(v-(v-TX)*(R*.25+sat))*gain; c=lerp(c,ink*((TX.r*.3+TX.g*.6)/.31*.8+.2),.86*useink); c*=R*.5+.75; c=lerp(c,float3(.07,.035,.015),V.r); c=lerp(c,float3(.30,.24,.14),Sd>0?0:.4); c/=1-tr;
if(yellow>.5) { float l=dot(c,float3(.2126,.7152,.0722)); c=lerp(float3(1.70,.84,.33),float3(1.45,.93,.33),saturate((l-.08)/.32))*l*.85; } return c;""", 3, UV=uv, TX=(t, "RGB"), V=vc, R=g.cd(0, .5), Sd=sd, sat=g.sp("sat", .6), tr=g.sp("tr", .22), useink=g.sp("useink", 1.), yellow=g.sp("yellow", 0.), gain=(g.vp("gain", .5, .36, .3, 1), ""), ink=(g.vp("ink", .3, .17, .078, 1), ""))
    tr = g.sp("tr", .22); g.out(g.hlsl("return C*(1-tr);", 3, C=q, tr=tr), "BASE_COLOR"); g.out(M.leaf_light(g, g.hlsl("return UV.x<-.5?0:C*tr*(Y>.5?1:float3(1.3,.95,.45)*(1-tr));", 3, C=q, tr=tr, UV=uv, Y=g.sp("yellow", 0.))), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .62), "ROUGHNESS"); g.out(g.c(.27), "SPECULAR"); g.done(); p = F + "/M_Fallen"
    inst("MI_fallen_yellow", p, dict(col=a), dict(sat=.62, rough=.55, tr=.30, useink=0., yellow=1.), dict(gain=(.62, .60, .7))); inst("MI_fallen_tan", p, dict(col=a), dict(sat=.60, rough=.65, tr=.22)); inst("MI_fallen_brown", p, dict(col=a), dict(sat=.60, rough=.7, tr=.15), dict(gain=(.26, .18, .20), ink=(.150, .080, .040))); inst("MI_fallen_birch_f", p, dict(col=b1), dict(sat=.75, rough=.6, tr=.28, useink=0.), dict(gain=(1.75, .85, .35))); inst("MI_fallen_twig", p, dict(col=a), dict(tr=.01, rough=.75))
TRUNK = """float3 L=float3(.35,.55,.10); float lum=dot(TX,L), gr=saturate((TX.g/((TX.r+TX.b)*.5+.002)-1.02)*2.2); float3 nt=lum*float3(1.22,1,.80); float3 c=lerp(TX,nt,gr*(1-ms*.85)); c=lerp(c,nt,.25); c=lerp(c,nt*float3(1.25,1.3,1.42),HG*HG*.30);
c*=1.35*lerp(.80,1.16,smoothstep(.36,.64,B.fb(ob*float3(5,5,2.2)+3.1,3,.5))); """      # scan with the tone made even (trunk.py): moss only where ms allows it, dry silver on the ridges, broad light and dark
def bark():
    """the maple's trunk up to 2.75 m: photo scan as geometry and picture (trunk.py). It does not move in the wind. vertex colour r soil and damp at the foot, g moss, b bare old wood in the knot hole, a hollows"""
    X = [M.texture(T_ + f"YARD_trunk_{k}.png", F + "/Textures", r) for k, r in (("base", "base"), ("n", "n"), ("orm", "orm"))]; g = G("M_TrunkBark"); c, v = g.lin(); P = g.n("WorldPosition")
    def tx(k, t, kind): e = g.tex(k, kind); e.set_editor_property("texture", t); return e
    a, n, o = tx("col", X[0], "Color"), tx("n", X[1], "Normal"), tx("orm", X[2], "Masks")
    g.out(g.hlsl(NOISE + "float3 ob=float3(P.x,-P.y,P.z)*.01; float ms=V.g; " + TRUNK + "c=lerp(c,float3(.060,.043,.030)*(.7+.6*HG),V.r*.75); c=lerp(c,float3(.045,.030,.020)*(.6+.8*B.fb(ob*float3(160,160,30),3,.5)),V.b); return c;", 3, P=P, V=c, TX=(a, "RGB"), HG=(o, "B")), "BASE_COLOR")
    g.out(g.hlsl("return min(R,A);", 1, R=(o, "R"), A=(v, "A")), "AMBIENT_OCCLUSION"); g.out(g.hlsl("return clamp(R,.55,1);", 1, R=(o, "G")), "ROUGHNESS"); g.out((n, "RGB"), "NORMAL"); g.out(g.c(.3), "SPECULAR"); return g.done()
def wood():
    """film bark_mat and birch_mat"""
    d, r, n, h = [tree_tex("ph/tree_bark_03/tree_bark_03_" + f, k) for f, k in (("Diffuse_2k.jpg", "base"), ("Rough_2k.jpg", "h"), ("nor_gl_2k.jpg", "n"), ("Displacement_2k.png", "h"))]
    for name in ("M_Bark", "M_BirchBark"):
        g = G(name); c, v = g.lin(); P = g.n("WorldPosition", world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS); uv = g.n("TextureCoordinate")
        def tx(k, t, kind): e = g.tex(k, kind, uv=uv); e.set_editor_property("texture", t); return e
        if name == "M_Bark":
            # film's form and young twigs; old wood (thick) has the colours of a real silver maple: dry silver ridges, brown flanks, near-black furrows, thin flakes and cracks from two more scans, lichen and moss on the side away from the sun, dark runs of rain, a torn knot hole (MANAGER 11:35: "grey modelling clay")
            A2 = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/assets/ph/"; X = {k: M.texture(A2 + q, F + "/Textures", r) for k, q, r in (("flake", "bark_platanus/bark_platanus_Diffuse_2k.jpg", "base"), ("flake_n", "bark_platanus/bark_platanus_nor_dx_2k.jpg", "n"), ("strip", "bark_willow_02/bark_willow_02_Diffuse_2k.jpg", "base"), ("strip_n", "bark_willow_02/bark_willow_02_nor_dx_2k.jpg", "n"), ("lich", "jolcham_oak_bark_01/jolcham_oak_bark_01_Diffuse_2k.jpg", "base"))}
            T, Ro, N, H = tx("col", d, "Color"), tx("ro", r, "LinearColor"), tx("nor", n, "Normal"), tx("hgt", h, "LinearColor"); uv0 = uv; at = lambda a, b, c, e: g.hlsl(f"return U*float2({a},{b})+float2({c},{e});", 2, U=uv0)
            uv = at(4, 3, .13, .4); FC, FN = tx("flake", X["flake"], "Color"), tx("flake_n", X["flake_n"], "Normal"); uv = at(2, 2, .37, .1); SC, SN = tx("strip", X["strip"], "Color"), tx("strip_n", X["strip_n"], "Normal"); uv = at(1, .5, .2, .3); LI = tx("lich", X["lich"], "Color"); uv = uv0
            KNOT = "float3 kq=ob-float3(-4.167,10.345,1.42); float kr=length(float2(kq.x,kq.z*.92)), kn=(B.fb(ob*55,3,.6)-.5)*.034, kin=(1-smoothstep(.050,.062,kr+kn))*step(kq.y,.16)*step(-.2,kq.y), kri=(1-smoothstep(.074,.098,kr+kn*1.4))*step(kq.y,.16)*step(-.2,kq.y);"
            q = g.hlsl(NOISE + """float3 ob=float3(P.x,-P.y,P.z)*.01; float rad=V.r*V.r*.17; float big=B.fb(ob*5,4,.5), fine=B.fb(ob*130,3,.5), len=smoothstep(.66,.72,B.fb(ob*900,2,.5)); float old=smoothstep(.030,.062,rad);
float v=max(TX.r,max(TX.g,TX.b)); float3 dif=(v-(v-TX)*.40)*1.18*float3(1.07,.98,.88); dif=lerp(float3(.040,.031,.024),dif,smoothstep(.496,.568,H));
float t=saturate((H-.50)/.17+(fine-.5)*.25), fl=clamp(dot(FC,float3(.33,.34,.33))/.0725,.25,2.3), st=clamp(dot(SC,float3(.33,.34,.33))/.199,.3,2.2); float w2=B.fb(ob*float3(9,9,3)+4.1,3,.5), run=smoothstep(.54,.66,B.fb(ob*float3(13,13,.9)+9.7,4,.55));
float3 ridge=lerp(float3(.250,.215,.178),float3(.330,.318,.292),smoothstep(.42,.62,w2)), flank=lerp(float3(.115,.080,.054),float3(.140,.118,.096),smoothstep(.40,.60,big)); float3 bk=lerp(float3(.020,.0145,.0105),flank,smoothstep(.02,.34,t)); bk=lerp(bk,ridge,smoothstep(.34,.92,t));
float3 hue=lerp(1,FC/max(dot(FC,float3(.33,.34,.33)),1e-3),.35); bk*=pow(fl,.62)*pow(st,.55)*hue*.96; bk*=lerp(1,.52,run*.85); float shade=saturate(.5-.62*dot(NW,float3(-.434,-.695,.35)));
float lm=smoothstep(.030,.10,LI.g-LI.r*.55-LI.b*.25)*smoothstep(.47,.60,B.fb(ob*3.1+2.3,4,.55)+shade*.14-.05)*smoothstep(.25,.6,t); bk=lerp(bk,float3(.30,.325,.245)*(.55+.55*fl*.8),lm*.72);
float ms=smoothstep(.55,.70,B.fb(ob*float3(6,6,3.5)+7.7,4,.55)+shade*.16-.06+.16*saturate(.55-ob.z)); bk=lerp(bk,float3(.050,.066,.018)*(fine*1.4+.35),ms*(1-smoothstep(.45,.9,t)*.7)*.8); bk*=lerp(.62,1,smoothstep(-.20,.10,ob.z+(big-.5)*.2));
dif=lerp(dif,bk,old); float3 y=lerp(float3(.150,.105,.055),float3(.215,.188,.150),smoothstep(.0016,.006,rad)); y=lerp(y,float3(.36,.29,.19),len*.55)*(big*.7+.5+fine*.3); float3 c=lerp(y,dif,smoothstep(.013,.045,rad+(big-.5)*.02));
c=lerp(c,float3(.36,.38,.31),smoothstep(.60,.68,big+(fine-.5)*.35)*smoothstep(.006,.02,rad)*.55*(1-old)); c=lerp(c,float3(.38,.27,.055),smoothstep(.66,.71,B.fb(ob*11,5,.5)+(fine-.5)*.3)*smoothstep(.008,.02,rad)*lerp(.6,.35,old)); c=lerp(c,float3(.085,.110,.022)*(fine*1.3+.35),V.g*smoothstep(.62,.86,fine+big*.7)*(1-old*.5));
""" + KNOT + """ float gr=.55+.75*B.fb(ob*float3(210,210,26),3,.55); c=lerp(c,float3(.155,.112,.076)*gr*fl,kri*.85); c=lerp(c,float3(.020,.0145,.011)*gr*(.6+.6*smoothstep(-.03,.05,kq.z)),kin); return lerp(c,float3(.115,.036,.022),bud);""", 3, P=P, V=c, bud=(v, "A"), TX=(T, "RGB"), H=(H, "R"), FC=(FC, "RGB"), SC=(SC, "RGB"), LI=(LI, "RGB"), NW=g.n("VertexNormalWS"))
            g.out(g.hlsl("return clamp(R*.5+.42,.6,1);", 1, R=(Ro, "R")), "ROUGHNESS"); g.out(g.hlsl("float r=V.r*V.r*.17,k=smoothstep(.012,.06,r)*1.4,o=smoothstep(.030,.062,r); return normalize(float3(float2(N.x,-N.y)*k+(A.xy*1.15+S.xy*.8)*o,max(N.z,.1)));", 3, N=(N, "RGB"), A=(FN, "RGB"), S=(SN, "RGB"), V=c), "NORMAL"); g.out(g.c(.3), "SPECULAR")
            g.out(g.hlsl("float o=smoothstep(.030,.062,V.r*V.r*.17); return lerp(1,lerp(.35,1,saturate((H-.49)/.12)),o);", 1, V=c, H=(H, "R")), "AMBIENT_OCCLUSION")
        else:
            # the film's colours, plus what real birch has close up (photos birch_104, 105): short dark dashes, cracked crust in the dark patches, grey clouds, pale dots on the brown branches. All fade out before they get finer than a pixel
            g.m.set_editor_property("tangent_space_normal", False); a = dict(P=P, V=c, E=g.n("CameraPositionWS"), D=g.sp("detail", 1.))
            q = g.hlsl(BIRCH + """float big=K.pat(ob), dash=K.fb(ob*float3(1,1,9)*9,2,.5), fine=K.fb(ob*90,3,.5); float3 w=lerp(float3(.62,.58,.50),float3(.80,.78,.72),big); w*=lerp(1,lerp(float3(.74,.77,.80),1,smoothstep(.41,.50,K.fb(ob*float3(15,15,34)+3.7,3,.55))),D*.8); w=lerp(w,float3(.13,.105,.085),smoothstep(.60,.66,dash)*.75);
w=lerp(w,float3(.115,.088,.066)*(fine+.5),lerp(.07,K.len(ob),fa)*D); float base=1-smoothstep(-.15,.55,ob.z+(big-.5)*1.4); float cr=lerp(.6,K.crk(ob),fa); float3 dk=lerp(float3(.032,.027,.022),float3(.21,.185,.155)*(fine+.45),cr);
w=lerp(w,lerp(float3(.075,.062,.05)*(fine*1.4+.3),dk*.8,D),base); w=lerp(w,lerp(float3(.10,.08,.065),dk,D),smoothstep(.63,.69,big)); float3 br=float3(.105,.055,.038)*(fine+.6); br=lerp(br,float3(.24,.18,.135),K.dot_(ob)*fa*.7*D); float js=K.fb(ob*float3(150,150,13)+5.3,3,.55), jk=saturate(V.b*4); float jo=smoothstep(.12,.90,V.b+((js-.5)*1.25+(fine-.5)*.35+(big-.5)*.35)*jk); w=lerp(w,dk*.95,jo); br=lerp(br,dk*1.1,jo*.9); return lerp(br,w,smoothstep(.009,.019,rad+(big-.5)*.012));""", 3, **a)
            g.out(g.hlsl(BIRCH + """if(fa*D<=.01) return normalize(N); float s=.0012, h=K.hgt(ob,rad); float3 gr=float3(K.hgt(ob+float3(s,0,0),rad)-h,-(K.hgt(ob+float3(0,s,0),rad)-h),K.hgt(ob+float3(0,0,s),rad)-h)/s; gr-=N*dot(gr,N); return normalize(N-gr*fa*D*min(1,1.2/max(length(gr),1e-3)));""", 3, N=g.n("VertexNormalWS"), **a), "NORMAL"); g.out(g.c(.62), "ROUGHNESS"); g.out(g.c(.35), "SPECULAR")
        g.out(q, "BASE_COLOR"); u1, u2, u3 = [g.n("TextureCoordinate", coordinate_index=i) for i in (1, 2, 3)]
        g.out(WI.weights(g, g.op("AppendVector", u1, g.cut(u2, "r")), g.op("AppendVector", g.cut(u2, "g"), u3)), "WORLD_POSITION_OFFSET"); g.done()
PLANT = WI.CORE + """float h=max(P.z+20,0)/H, w=pow(min(h,1.8),1.5); float s=W.at(T,p,K); float2 D=W.dir(T,p); float f=dot(P,float3(.11,.09,.07)); float sw=pow(s,1.4)*7*(1+.35*sin(T*1.9+f*.3)), sh=s*1.1*saturate(h*2.5);
return (float3(D*(sw*w),-sw*w*w*.12)+float3(sin(T*10.9+f),sin(T*8.8+f*1.3+2),sin(T*13.5+f*.8+4)*.7)*sh)*A;"""
def plants():
    """the beds: whole shrubs are one mesh each, so they bend by height above the ground and shiver by place; leaves, petals and stems share one formula and stay together"""
    for name in ("M_PlantLeaf", "M_PlantLeafCut", "M_PlantStem"):
        lf = name != "M_PlantStem"; g = G(name, SM.MSM_TWO_SIDED_FOLIAGE if lf else SM.MSM_DEFAULT_LIT, BM.BLEND_MASKED if name[-3:] == "Cut" else None, two=True); c, v = g.lin()
        if name[-3:] == "Cut": a = g.tex("alpha", "Color"); g.out((a, "R"), "OPACITY_MASK")
        if lf:
            t = g.tex("col"); g.out(g.op("Multiply", (t, "RGB"), g.op("Multiply", c, g.c(4))), "BASE_COLOR"); g.out(M.leaf_light(g, g.hlsl("float3 w=float3(.3,.6,.1); float l=dot(C,w)/max(dot(M,w),1e-4); return T*min(C/max(M,1e-4),l*float3(1.5,1.5,1.25));", 3, T=(g.vp("trans", .25, .3, .05, 1), ""), C=(t, "RGB"), M=(g.vp("mean", .2, .2, .2, 1), ""))), "SUBSURFACE_COLOR"); g.out(g.sp("rough", .55), "ROUGHNESS"); g.out(g.sp("spec", .12), "SPECULAR")
            uv = g.n("TextureCoordinate"); k2 = lambda x, y: g.n("Constant2Vector", r=x, g=y); tx, ty = g.tex("col", uv=g.op("Add", uv, k2(.0016, 0.))), g.tex("col", uv=g.op("Add", uv, k2(0., .0016)))      # veins lie a little deeper than the blade between them: relief out of the leaf picture itself
            g.out(g.hlsl("float3 w=float3(.3,.6,.1); float l=dot(C,w); float2 d=clamp((float2(dot(X,w),dot(Y,w))-l)/max(l,.02)*K,-.6,.6); return normalize(float3(d,1));", 3, C=(t, "RGB"), X=(tx, "RGB"), Y=(ty, "RGB"), K=g.sp("vein", 1.6)), "NORMAL")
        else: g.out(c, "BASE_COLOR"); g.out((v, "A"), "ROUGHNESS")
        g.out(g.hlsl(PLANT, 3, **WI._base(g, None, False), H=g.sp("wind_height", 130.), A=g.sp("wind", 1.)), "WORLD_POSITION_OFFSET"); g.done()
def washing():
    """towel, shirt and socks on the line: they swing from the line and ripple. d = cm below the line itself (it sags, parabola through its points), nothing moves where the pegs hold"""
    g = G("M_Washing", SM.MSM_TWO_SIDED_FOLIAGE, two=True); b = g.tex("base"); o = g.tex("orm", "Masks"); n = g.tex("n", "Normal"); g.out((b, "RGB"), "BASE_COLOR"); g.out((o, "G"), "ROUGHNESS"); g.out((n, "RGB"), "NORMAL"); g.out(M.leaf_light(g, g.op("Multiply", (b, "RGB"), (o, "R"))), "SUBSURFACE_COLOR")
    g.out(g.hlsl(WI.CORE + """float lx=P.x*.01, d=max((3.214055+lx*(-.508163+lx*.0354739))*100-2.4-P.z,0)*step(430,P.x); float s=W.at(T,p,K), s1=W.at(T-.5,p,K); p=float2(.866,-.4995)*dot(p,float2(.866,-.4995)); s=W.at(T,p,K); s1=W.at(T-.5,p,K); float2 D=W.dir(T,p); float x=(P.x*.866+P.y*.4995)*.049; float a=pow(s1,1.4)*.85+s*.16*sin(T*2.6+x)+s*.07*sin(T*4.3+x*2.1); float r=s*pow(d*.014,1.3)*3.2*(sin(T*7.1+x*3.1-d*.09)+.6*sin(T*11.3+x*5.3-d*.13)); return float3(D*(sin(a)*d+r),(1-cos(a))*d)*A;""", 3, **WI._base(g, None, False), A=g.sp("wind", 1.)), "WORLD_POSITION_OFFSET"); g.done()
LH = "struct BYL { float h(float n) { return frac(sin(n*91.345+7.1)*47453.5453); } }; BYL B; "
HOP = LH + """float u=T*Rt+Ph, k=floor(u), f=frac(u); float3 a,b,z; 
a=float3((B.h(k*1.7+Ph)-.5)*R,(B.h(k*2.9+Ph+.3)-.5)*R,(B.h(k*4.1+Ph)-.5)*Zr)*200; b=float3((B.h((k+1)*1.7+Ph)-.5)*R,(B.h((k+1)*2.9+Ph+.3)-.5)*R,(B.h((k+1)*4.1+Ph)-.5)*Zr)*200; z=float3((B.h((k-1)*1.7+Ph)-.5)*R,(B.h((k-1)*2.9+Ph+.3)-.5)*R,0)*200;
float s=smoothstep(0,Mv,f), j=Fl>.5?5:.7; float3 c=lerp(a,b,s)+float3(sin(T*5.1+Ph),sin(T*4.3+Ph*2),sin(T*(Fl>.5?9:6.7)+Ph)*(Fl>.5?1.6:1))*j; c.z+=4*s*(1-s)*length(b-a)*.12; float2 d=normalize(lerp(normalize(a.xy-z.xy+1e-3),normalize(b.xy-a.xy+1e-3),smoothstep(0,.18,f))+1e-4);
float3 L=P-P0; float3 l=float3(L.x,-L.y,L.z); if(Fl>.5&&V.b>.5) { float A=.35+.95*sin(T*72+Ph), q=abs(l.x); l=float3(sign(l.x)*q*cos(A),l.y,l.z+q*sin(A)); } return P0+c+float3(float2(-d.y,d.x)*l.x+d*l.y,l.z)-P;"""
CROW = """float an=T*Sp*100/(R*100)+Ph*6.2832; float2 e=float2(cos(an),sin(an)), d=float2(-e.y,e.x); float3 c=float3(e*R*100,H*100+260*sin(an*3+Ph*9)); float3 L=P-P0; float3 l=float3(L.x,-L.y,L.z); float fl=smoothstep(-.35,.1,sin(T*.55+Ph*20)), t=T*20.1+Ph*30; float A1=.16+.62*sin(t)*fl, A2=(-.10+.55*sin(t-.9))*fl, sx=sign(l.x), x=abs(l.x), z=l.z;
if(Tg>.75) { float q=x-21; x=21+q*cos(A2); z+=q*sin(A2); } if(Tg>.25) { float q=x-4.5,zz=z-2; x=4.5+q*cos(A1)-zz*sin(A1); z=2+q*sin(A1)+zz*cos(A1); } float bk=-.22, xx=sx*x; float x2=xx*cos(bk)-z*sin(bk), z2=xx*sin(bk)+z*cos(bk); return P0+c+float3(float2(-d.y,d.x)*x2+d*l.y,z2)-P;"""
GNAT = """float t=T*Pc*.55+Ph; float3 c=float3(sin(t*5.3)+.6*sin(t*9.1+1.3)+.35*sin(t*17+Ph),sin(t*4.7+2)+.6*sin(t*8.3+Ph)+.35*sin(t*15.1),0)*R*38; c.z=(sin(t*2.9+Ph*3)+.7*sin(t*7.7+1))*H*48; return c-(P-P0)*.25;"""      # half the first speed (at 1 m/s nobody saw them), 3/4 of the size (at 1.45 x they were stars with four points)
SEED = """float L=Ln*100,f=frac(T*52/L+Ph); float2 d=float2(.94,.34); float3 q=P-P0; float a=T*.5+Ph*40,c=cos(a),s=sin(a); float g=smoothstep(0,.04,f)*(1-smoothstep(.96,1,f)); q=float3(q.x*c-q.y*s,q.x*s+q.y*c,q.z)*g; return P0+q+float3(d*(f-.5)*L+float2(-d.y,d.x)*30*sin(T*.6+Ph*50),(sin(T*.8+Ph*30)+.5*sin(T*1.9+Ph*70))*Bo*100)-P;"""
def life():
    """bees, hoverflies, butterflies, gnats, fluff, crows and falling leaves fly in the vertex shader; the finches only get their colours, GAME flies them"""
    o = f"{PH}/other/LIFE/"; tb, tw, tf = [M.texture(o + f"{k}/{k}_Image_0.png", F + "/Textures", "base") for k in ("syrphus_ribesii", "pieris_small", "emberiza_calandra")]
    base = lambda g: dict(P=WI._pos(g), P0=WI._pivot(g), T=g.n("Time"))
    def hop(g): g.out(g.hlsl(HOP, 3, **base(g), R=g.cd(0, .3), Zr=g.cd(1, .1), Rt=g.cd(2, .3), Ph=g.cd(3), Mv=g.sp("move", .35), Fl=g.sp("flap", 0.), V=g.n("VertexColor")), "WORLD_POSITION_OFFSET")
    def skin(g, trans=0.):
        t = g.tex("col"); v = g.n("VertexColor"); c = g.hlsl("float3 c=lerp(TX*tint,V,vc); float m=max(c.r,max(c.g,c.b)); return m-(m-c)*sat;", 3, TX=(t, "RGB"), tint=(g.vp("tint", 1, 1, 1, 1), ""), V=g.hlsl(M.LIN, C=v), vc=g.sp("vc", 0.), sat=g.sp("sat", 1.)); tr = g.sp("trans", trans)
        g.out(g.hlsl("return C*(1-K);", 3, C=c, K=tr), "BASE_COLOR"); g.out(g.sp("rough", .6), "ROUGHNESS"); g.out(g.sp("spec", .3), "SPECULAR"); return c, tr
    g = G("M_LifeHop", SM.MSM_TWO_SIDED_FOLIAGE, two=True); c, tr = skin(g); g.out(M.leaf_light(g, g.op("Multiply", c, tr)), "SUBSURFACE_COLOR"); hop(g); g.done()
    g = G("M_LifeWing", SM.MSM_DEFAULT_LIT, BM.BLEND_TRANSLUCENT, two=True, translucency_lighting_mode=U.TranslucencyLightingMode.TLM_SURFACE); g.out(g.c(.75, .72, .65), "BASE_COLOR"); g.out(g.sp("opacity", .16), "OPACITY"); g.out(g.c(.6), "ROUGHNESS"); hop(g); g.done()
    g = G("M_LifeCrow", SM.MSM_DEFAULT_LIT, two=True); skin(g); g.out(g.hlsl(CROW, 3, **base(g), R=g.cd(0, 90), H=g.cd(1, 50), Sp=g.cd(2, 9), Ph=g.cd(3), Tg=(g.n("VertexColor"), "A")), "WORLD_POSITION_OFFSET"); g.done()
    g = G("M_Bird", SM.MSM_TWO_SIDED_FOLIAGE, two=True); c, tr = skin(g); g.out(M.leaf_light(g, g.op("Multiply", c, tr)), "SUBSURFACE_COLOR"); g.done()
    for nm, b, s_, w, ins in (("M_LifeGnat", (.05, .04, .03), (.275, .225, .15), GNAT, ("R", "H", "Pc", "Ph")), ("M_LifeSeed", (.38, .37, .35), (.49, .48, .45), SEED, ("Ln", "Ph", "Bo"))):
        g = G(nm, SM.MSM_TWO_SIDED_FOLIAGE, two=True); g.out(g.c(*b), "BASE_COLOR"); g.out(M.leaf_light(g, g.c(*s_)), "SUBSURFACE_COLOR"); g.out(g.c(.5), "ROUGHNESS"); g.out(g.hlsl(w, 3, **base(g), **{k: g.cd(i, .5) for i, k in enumerate(ins)}), "WORLD_POSITION_OFFSET"); g.done()
    h = F + "/M_LifeHop"; inst("MI_life_bee", h, dict(col=tb), dict(rough=.7), dict(tint=(.50, .27, .10))); inst("MI_life_hoverfly", h, dict(col=tb), dict(rough=.45, spec=.5, move=.12), dict(tint=(1, .82, .5))); inst("MI_life_white", h, dict(col=tw), dict(rough=.65, spec=.2, sat=.42, trans=.45, move=1., flap=1.), dict(tint=(1.12, 1.12, 1.08)))
    inst("MI_life_crow", F + "/M_LifeCrow", {}, dict(vc=1., rough=.42, spec=.5)); inst("MI_life_finch", F + "/M_Bird", dict(col=tf), dict(rough=.78, spec=.2, sat=1.05), dict(tint=(.736, .68, .626))); inst("MI_life_finch_wing", F + "/M_Bird", {}, dict(vc=1., rough=.6, trans=.30))
    t2 = [EA.load_asset(F + "/Textures/" + k) for k in ("T_maple_2k", "T_maple_trans_2k")]; tree_leaf("M_FallLeaf", True); inst("MI_leaf_fall", F + "/M_FallLeaf", dict(col=t2[0], trans_tex=t2[1]))
def material(kind, name):
    """(slot kind, slot name) of my exports -> asset path"""
    if name == "LAWN_walk": return F + "/M_lawn_grass"            # invisible, its name tells the feet what they walk on
    if name == "fall": return F + "/MI_leaf_fall"
    if kind == "ms": return F + "/MI_ms_" + name
    if name == "clover" and EA.does_asset_exist(F + "/MI_blade_clover"): return F + "/MI_blade_clover"
    if kind == "life" and name in ("gnat", "seed"): return F + "/M_Life" + name.title()
    if kind == "life" or name.startswith("LIFE_"): return F + ("/M_LifeWing" if name == "LIFE_wing" else "/MI_life_" + name.replace("LIFE_", ""))
    return F + "/" + (dict(blade="M_Blade", soilbit="M_SoilBit", soil="M_Soil", chip="M_Chip", mulch="M_Mulch", bark="M_TrunkBark").get(kind) or (("MI_leaf_" if name[:5] in ("maple", "birch") and name != "birch_f" else "MI_fallen_") + name if kind == "leaf" else dict(maple="M_Bark", birch="M_BirchBark")[name] if kind == "wood" else "M_SoilBit"))
def bath():
    """water in the bird bath: the film's glass came out of the bake as a metal mirror without a direction (a star of streaks). LIGHT's glass, weaker mirror (water 2 %), a little green"""
    p = "/Game/YARD/Meshes/YARD_birdbath_water"; me = EA.load_asset(p)
    if me is None: U.log_error("BY no " + p); return
    inst("MI_bath_water", "/Game/Core/M_Glass", {}, dict(spec=.55, rough=.03), dict(col=(.30, .30, .22), trans=(.74, .78, .68))); q = me.get_editor_property("nanite_settings"); q.set_editor_property("enabled", False); me.set_editor_property("nanite_settings", q); me.set_material(0, EA.load_asset(F + "/MI_bath_water")); U.log(f"BY bath water saved {EA.save_loaded_asset(me, False)}")
def plank():
    """raised bed: the baked colour has 3 mm points. On top a scan of weathered wood along every board (box turned by 4.7 degrees), soil splashed up at the foot, green in the lowest hand's breadth"""
    g = G("M_YardPlank"); b, o, n = g.tex("base"), g.tex("orm", "Masks"), g.tex("n", "Normal"); P = g.n("WorldPosition"); N = g.n("VertexNormalWS")
    uv = g.hlsl("""float2 c=P.xy*float2(.01,-.01)-float2(6.305,8.598),X=float2(.9966,-.082),Y=float2(.082,.9966); float2 l=float2(dot(c,X),dot(c,Y)),q=abs(float2(dot(float2(N.x,-N.y),X),dot(float2(N.x,-N.y),Y))); float z=P.z*.01; float row=floor((z+.19)/.118);
float2 u=abs(l.x)>.40&&abs(l.y)>.85?float2(q.x>q.y?l.y:l.x,z)+.31*sign(l):abs(l.x)>.40?float2(abs(N.z)>.6?l.x:z,l.y)+float2(row*.37+sign(l.x)*.21,row*.53):float2(abs(N.z)>.6?l.y:z,l.x)+float2(row*.29+sign(l.y)*.17,row*.61); return u/S;""", 2, P=P, N=N, S=g.sp("size", .55)); d = g.tex("dcol", uv=uv); e = g.tex("dn", "Normal", uv=uv)
    g.out(g.hlsl("float3 r=clamp(D/M,.12,2.4); float z=P.z*.01; float gr=dot(B,float3(.3,.6,.1)); float3 c=lerp(B,gr*float3(1.12,1.,.82),.45)*lerp(1,r,K); float f=saturate((-.09-z)/.12+(r.x-1)*.35); c=lerp(c,c*float3(.62,.60,.50),f); return saturate(c);", 3, B=(b, "RGB"), D=(d, "RGB"), M=(g.vp("dmean", 1, 1, 1, 1), ""), P=P, K=g.sp("grain", .85)), "BASE_COLOR"); g.out(g.c(.3), "SPECULAR")
    g.out(g.hlsl("float l=dot(D/M,float3(.33,.34,.33)); return clamp(R+(1-l)*.15,.45,1);", 1, R=(o, "G"), D=(d, "RGB"), M=(g.vp("dmean", 1, 1, 1, 1), "")), "ROUGHNESS"); g.out(g.hlsl("return normalize(float3(N.xy+D.xy*K,N.z));", 3, N=(n, "RGB"), D=(e, "RGB"), K=g.sp("bump", 1)), "NORMAL"); return g.done()
def scan():
    """a tiling scan laid on from the six sides (boards inside the shed, weave of the grill cover) x vertex colour x tint. size = metres per tile, turn = 1: grain lies down instead of standing"""
    g = G("M_YardScan"); c, v = g.lin(); P = g.n("WorldPosition"); N = g.n("VertexNormalWS")
    X, Y, Z = [g.cut(P, k) for k in "rgb"]; m = lambda a, k: g.op("Divide", g.op("Multiply", a, g.c(k * .01)), g.sp("size", 1.)); W = lambda p, q: g.op("AppendVector", g.op("LinearInterpolate", p, q, g.sp("turn", 0.)), g.op("LinearInterpolate", q, p, g.sp("turn", 0.))); U3 = [W(*q) for q in ((m(X, 1), m(Y, -1)), (m(Y, -1), m(Z, -1)), (m(X, 1), m(Z, -1)))]      # three finished pictures, then the choice: a texture position chosen in a Custom node gives one wrong pixel at every edge
    pick = lambda k, kind: g.hlsl("float3 n=abs(N); return n.z>.62?A:n.x>n.y?B:C;", 3, N=N, **{q: (g.tex(k, kind, uv=u), "RGB") for q, u in zip("ABC", U3)}); d, e = pick("dcol", "Color"), pick("dn", "Normal"); g.m.set_editor_property("tangent_space_normal", False)
    g.out(g.hlsl("return saturate(C*T*lerp(1,clamp(D/M,.05,3),K));", 3, C=c, T=(g.vp("tint", 1, 1, 1, 1), ""), D=d, M=(g.vp("dmean", .2, .2, .2, 1), ""), K=g.sp("grain", 1.)), "BASE_COLOR"); g.out(g.sp("rough", .85), "ROUGHNESS"); g.out(g.sp("spec", .25), "SPECULAR")
    g.out(g.hlsl("float3 n=abs(N); float3 T=n.z<=.62&&n.x>n.y?float3(0,-1,0):float3(1,0,0),B=n.z>.62?float3(0,-1,0):float3(0,0,-1); float2 q=lerp(D.xy,D.yx,F); return normalize(N+(T*q.x+B*q.y)*K);", 3, N=N, D=e, K=g.sp("bump", 1.), F=g.sp("turn", 0.)), "NORMAL"); return g.done()
def clover():
    """leaves of clover sit at 3 to 6 cm, over the 4.5 cm where grass counts as open: the darkness under the roof of leaves was missing (linear 1.5 x Cycles, darkest tenth 2.5 x)"""
    m = inst("MI_blade_clover", F + "/M_Blade", {}, dict(sward_h=.075, sward_depth=2.6, sward_dark=.75, sward_back=2.)); n = 0
    for i in range(10):
        me = EA.load_asset(f"/Game/LAWN/Meshes/LAWN_clover_{i:02d}")
        if me: me.set_material(0, m); n += EA.save_loaded_asset(me, False)
    U.log(f"BY clover meshes {n}")
def shedglass():
    """shed window: a film of dust in front of the dark, spider-web grey, still mirrors a little"""
    p = "/Game/YARD/Meshes/YARD_shed_glass"; me = EA.load_asset(p); inst("MI_shed_glass", "/Game/HOUSE/M_HouseGlass", {}, dict(spec=1., rough=.10, opacity=.008), dict(col=(.34, .32, .27), trans=(.74, .73, .67)))
    q = me.get_editor_property("nanite_settings"); q.set_editor_property("enabled", False); me.set_editor_property("nanite_settings", q); me.set_material(0, EA.load_asset(F + "/MI_shed_glass")); U.log(f"BY shed glass saved {EA.save_loaded_asset(me, False)}")
    p = "/Game/YARD/Meshes/YARD_shed_dirt"; me = EA.load_asset(p) if EA.does_asset_exist(p) else None
    if me:      # dust, wiped places and dried rain on the pane, its own sheet 4 mm outside
        t = M.texture(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/assets/YARD_panedirt.png", F + "/Textures", "orm"); inst("MI_shed_dirt", "/Game/HOUSE/M_HouseDirt", dict(dirt=t), dict(k_r=.21, k_g=.03, k_b=.05, haze=.001, flip=1.), dict(outside=(.30, .28, .24), inside=(.30, .28, .24)))
        q = me.get_editor_property("nanite_settings"); q.set_editor_property("enabled", False); me.set_editor_property("nanite_settings", q); me.set_material(0, EA.load_asset(F + "/MI_shed_dirt")); U.log(f"BY shed dirt saved {EA.save_loaded_asset(me, False)}")
def ms():
    """scanned plants cut out along their outline (msplants.py): dandelions, dead leaves on the beds, grass clumps. vertex colour r wind weight, g phase, b height above the root / .25 m, a light let through; custom data 0 = tone. Pictures: assets/flora/tex, made by FLORA's ms.py"""
    R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))).replace("\\", "/") + "/assets/flora/tex/FL_ms"; g = G("M_MsPlant", SM.MSM_TWO_SIDED_FOLIAGE, two=True); v = g.n("VertexColor"); sd = g.n("TwoSidedSign"); X = {k: (M.texture(R + k + "_col.jpg", F + "/Textures", "base"), M.texture(R + k + "_nor.jpg", F + "/Textures", "n")) for k in ("dan", "dl1", "dl2", "dl3", "gc1", "gc2", "gc3")}
    a, n = g.tex("col"), g.tex("nor", "Normal"); a.set_editor_property("texture", X["dan"][0]); n.set_editor_property("texture", X["dan"][1])
    q = g.hlsl("return C*max(T,.35)*Tint*lerp(Foot,1,smoothstep(0,.22,H));", 3, C=(a, "RGB"), T=g.cd(0, 1.), H=(v, "B"), Foot=g.sp("foot", 1.), Tint=(g.vp("tint", 1, 1, 1, 1), ""))
    g.out(g.hlsl("return q*(1-A)*(Sd>0?1:Un);", 3, q=q, A=(v, "A"), Sd=sd, Un=g.sp("under", 1.12)), "BASE_COLOR"); g.out(M.leaf_light(g, g.hlsl("return min(q*float3(1.5,1.6,.75),.9)*A*K;", 3, q=q, A=(v, "A"), K=g.sp("through", 1.))), "SUBSURFACE_COLOR")
    g.out(g.sp("rough", .6), "ROUGHNESS"); g.out(g.sp("spec", .3), "SPECULAR"); g.out(g.hlsl("return normalize(float3(N.xy*K,max(N.z,.2)));", 3, N=(n, "RGB"), K=g.sp("bump", 1.)), "NORMAL")
    g.out(WI.blade(g, g.hlsl("return V;", 1, V=(v, "R")), g.hlsl("return V*6.28318;", 1, V=(v, "G"))), "WORLD_POSITION_OFFSET"); g.done()
    for k, r, ft in (("dan", .72, .75), ("dl1", .60, 1.), ("dl2", .57, 1.), ("dl3", .60, 1.), ("gc1", .6, .45), ("gc2", .6, .45), ("gc3", .6, .45)): inst("MI_ms_" + k, F + "/M_MsPlant", dict(col=X[k][0], nor=X[k][1]), dict(rough=r, foot=ft))
ALL = dict(ms=ms, scan=scan, chip=chip, mulch=mulch, bark=bark, blade=blade, soilbit=soilbit, soil=soil, leaf=leaf, wood=wood, plants=plants, washing=washing, life=life, plank=plank, clover=clover)
if __name__ == "__main__":
    q = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/world/src/YARD/late_names.txt"; more = open(q).read().split() if os.path.exists(q) else []; more and os.remove(q)      # masters added while this job was already waiting
    for k in ([x for x in dict.fromkeys(sys.argv[1:] + more) if x in ALL] or ALL): ALL[k](); U.log("BY yard material " + k)
    p = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))) + "/world/src/YARD/late.py"      # small extra job for the next start, done once
    if os.path.exists(p): os.replace(p, p[:-3] + "_done.py"); exec(compile(open(p[:-3] + "_done.py", encoding="utf8").read(), p, "exec"), {"__name__": "late"})
