"""One wind for every material. Owner: YARD. The film's core/wind.py as HLSL: a light breeze (.205) with gust fronts that cross the land along (.94,-.34) at 3.6 m/s, calm in the lee of the house. Endless: gusts are drawn from time.
  import ue_wind;   g = an M.G material graph (ue_materials.G)
  ue_wind.grass(g, height=6.5, amount=1)      short grass, flowers, weeds: bends by height above the mesh's pivot (local z, cm). height = where the weight is 1
  ue_wind.plant(g, height=100, amount=1)      bushes, tall flowers, hedges: soft bend + shiver
  ue_wind.tree(g, height=800, amount=1)       whole tree as one mesh or assembly, no vertex data needed: trunk, limbs, twigs and leaves by local position
  ue_wind.weights(g, W, PH)                   film trees: W = float3 metres at full gust for limb / branch / twig, PH = float3 phases (what the film stored)
  each returns a float3 for g.out(x, "WORLD_POSITION_OFFSET").   ue_wind.at(g, P=None) -> strength 0..1 at a world position, for your own things
Distance: also set component.world_position_offset_disable_distance (cm), that is what saves the time: grass 1500, bushes 4000, trees 9000. Amplitudes are honest: 2 mm in the calm, 1 to 2 cm for a grass tip in a gust.
/Game/Core/MPC_Wind (parameter collection, game code may set it): Amount (1 = film), Gusts (1), Foot (xyz cm + radius cm of the player's feet: grass gives way there)."""
import unreal as U
EA = U.EditorAssetLibrary; P = "/Game/Core/MPC_Wind"
def collection():
    if EA.does_asset_exist(P): return EA.load_asset(P)
    c = U.AssetToolsHelpers.get_asset_tools().create_asset("MPC_Wind", "/Game/Core", U.MaterialParameterCollection, U.MaterialParameterCollectionFactoryNew()); S, V = [], []
    for n, d in (("Amount", 1.), ("Gusts", 1.)): s = U.CollectionScalarParameter(); s.set_editor_property("parameter_name", n); s.set_editor_property("default_value", d); S.append(s)
    v = U.CollectionVectorParameter(); v.set_editor_property("parameter_name", "Foot"); v.set_editor_property("default_value", U.LinearColor(0, 0, -99999, 0)); V.append(v)
    c.set_editor_property("scalar_parameters", S); c.set_editor_property("vector_parameters", V); EA.save_asset(P, False); return c
CORE = """
struct BYWIND {
 float hash(float n) { return frac(sin(n*127.1)*43758.5453); }
 float ss(float a,float b,float x) { x=saturate((x-a)/(b-a)); return x*x*(3-2*x); }
 float gust(float t,float gk) {
  float g=.205+.050*sin(t*.71+.6)+.036*sin(t*1.37+2.1)+.020*sin(t*3.1+.4)+.011*sin(t*5.3+1.9), h=0, c=floor(t/11);
  for(int i=-1;i<=1;i++) { float k=c+i; float t0=(k+.2+.6*hash(k))*11, a=hash(k+31.7); a=a<.18?-.10:.07+.50*pow(a,2.2); float u=t-t0, r=u<0?lerp(.8,1.4,hash(k+7.3)):lerp(1.5,2.4,hash(k+3.9)); h+=a*exp(-u*u/(r*r)); }
  return clamp(h*gk*(1+.11*sin(t*4.1+1)+.06*sin(t*7.3+2.2))+g,.03,1); }
 float at(float t,float2 p,float2 k) {
  float a=p.x*.94-p.y*.34+4, c=p.x*.34+p.y*.94, m=a-t*3.6; float late=a/3.6+sin(c*.62+.5)*.18+sin(c*1.37+2)*.08;
  float e=.95+.10*sin(m*1.1+c*.7+t*.3)+.07*sin(m*2.3-c*1.6+t*.5+1); float2 q=max(abs(p-float2(.9,-4.7))-float2(6.5,4.7),0); return clamp(gust(t-late,k.y)*e*lerp(.55,1,ss(0,4,length(q)))*k.x,.02,1); }
 float2 dir(float t,float2 p) { float v=.16*sin(t*.53+p.x*.21+.4)+.10*sin(t*1.21-p.y*.33+2), c=1-v*v*.5; return float2(c*.94+v*.34,-(-c*.34+v*.94)); }     // Unreal axes, y mirrored
 float3 foot(float3 P,float4 F,float w) { float2 d=P.xy-F.xy; float l=length(d), r=max(F.w,1), k=ss(1,.45,l/r)*step(abs(P.z-F.z),40)*step(1,F.w); return float3(d/max(l,1)*k*1.6,-k*4.2)*saturate(w); }
}; BYWIND W; float2 p=float2(P.x,-P.y)*.01; float2 K=float2(Amount,Gusts);
"""
GRASS = CORE + """float s=W.at(T,p,K); float2 D=W.dir(T,p); float l=pow(s,1.6)*2.1, tr=s*.42; float x=w*(l*(sin(ph*3)*.3+.85)+tr*sin(T*(sin(ph*7)*2.4+12.4)+ph)), y=w*tr*.55*sin(T*9.1+ph*2.3);
return (float3(D*x+float2(-D.y,D.x)*y,-.3*abs(x)))*A+W.foot(P,Foot,w);"""
PLANT = CORE + """float h=max(L.z,0)/H, w=pow(min(h,1.6),1.5); float s=W.at(T,p,K); float2 D=W.dir(T,p); float R=dot(floor(P0*.13),float3(1.7,2.3,3.1)); float f=T*(5.2+1.4*sin(R))+dot(L,float3(.11,.09,.07))+R;
float sw=pow(s,1.4)*H*.055*(1+.35*sin(f*.36+1)), sh=s*min(H*.012,.9); return (float3(D*(sw*w),-sw*w*w*.12)+float3(sin(f*2.1),sin(f*1.7+2),sin(f*2.6+4)*.7)*sh*saturate(h*2))*A;"""
TREE = CORE + """float h=saturate(L.z/H); float r=length(L.xy)/H; float2 D=W.dir(T,p); float R=dot(floor(P0*.13),float3(1.7,2.3,3.1)); float s0=W.at(T-.8,P0.xy*float2(.01,-.01),K), s1=W.at(T-.3,p,K), s=W.at(T,p,K); float3 q=L/H; float u=H*.01;
float tk=pow(h,1.8)*u*2.2; float3 o=float3(D*(pow(s0,.6)*s0*tk+tk*.34*s0*sin(T*2.0+R)),0);                                        // the whole tree, slow
float lp=dot(sin(q*5.1+R),float3(1,1.3,.8))*2.2, lb=saturate(r*4)*saturate(h*3)*u*1.4; o+=(float3(D*s1*.7,-.35*s1)+float3(D,0)*(.5*sin(T*4.6+lp))+float3(-D.y,D.x,0)*(.35*sin(T*3.9+lp*1.7))+float3(0,0,.4*sin(T*5.4+lp*2.3)))*lb*s1;    // limbs
float tp=dot(L,float3(.031,.027,.037)); o+=(float3(D,0)*(.6+sin(T*9.8+tp))+float3(0,0,.8*sin(T*12.1+tp*1.7)))*s*lb*.45;                       // twigs
float fp=dot(L,float3(.41,.37,.53)); o+=float3(sin(T*21+fp),sin(T*18+fp*1.3+2),sin(T*25+fp*.8+4))*(W.ss(.16,.85,s)*.42+s*.10)*leaf; return o*A;"""
WEIGHTS = CORE + """float3 lag=float3(-.8,-.3,0),fr=float3(.36,.78,1.65)*6.2832,ln=float3(1,.75,.55),os=float3(.34,.5,.75),o=0; for(int i=0;i<3;i++) { float s=W.at(T+lag[i],p,K); float2 D=W.dir(T+lag[i],p); float f=(PH[i]*.04775+.85)*fr[i],l=pow(s,1.6)*ln[i],q=s*os[i];
 float a=sin(T*f+PH[i])*q,c=sin(T*f*.83+PH[i]*1.7)*q*.7,z=sin(T*f*1.21+PH[i]*2.3)*q*.8-l*.25; o+=float3(D*l+float2(.94,.34)*a+float2(-.34,.94)*c,z)*w3[i]*100; } return o*A;"""
def _k(g):
    c = collection(); r = {}
    for n in ("Amount", "Gusts", "Foot"): e = g.n("CollectionParameter"); e.set_editor_property("collection", c); e.set_editor_property("parameter_name", n); r[n] = e
    return r
def _pos(g): return g.n("WorldPosition", world_position_shader_offset=U.WorldPositionIncludedOffsets.WPT_EXCLUDE_ALL_SHADER_OFFSETS)
def _base(g, P=None, foot=True): k = _k(g); d = dict(P=P or _pos(g), T=g.n("Time"), Amount=k["Amount"], Gusts=k["Gusts"]); d.update(dict(Foot=(k["Foot"], "")) if foot else {}); return d
def _local(g): return g.n("LocalPosition") if hasattr(U, "MaterialExpressionLocalPosition") else g.n("PreSkinnedPosition")
def _pivot(g): t = g.n("TransformPosition", transform_source_type=U.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_INSTANCE if hasattr(U.MaterialPositionTransformSource, "TRANSFORMPOSSOURCE_INSTANCE") else U.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_LOCAL, transform_type=U.MaterialPositionTransformSource.TRANSFORMPOSSOURCE_WORLD); g.link(g.c(0., 0., 0.), t); return t
def at(g, P=None): return g.hlsl(CORE + "return W.at(T,p,K);", 1, **_base(g, P, False))
def blade(g, w, ph, amount=1.): return g.hlsl(GRASS, 3, **_base(g), w=w, ph=ph, A=g.sp("wind", amount))
def grass(g, height=6.5, amount=1.):
    L = _local(g); w = g.hlsl("return pow(clamp(L.z/H,0,2.2),1.7);", 1, L=L, H=g.sp("wind_height", height)); ph = g.hlsl("return dot(floor(L.xy*.9),float2(1.7,2.9))+R*6.2832;", 1, L=L, R=g.n("PerInstanceRandom")); return blade(g, w, ph, amount)
def plant(g, height=100., amount=1.): return g.hlsl(PLANT, 3, **_base(g, None, False), P0=_pivot(g), L=_local(g), H=g.sp("wind_height", height), A=g.sp("wind", amount))
def tree(g, height=800., amount=1., leaf=1.): return g.hlsl(TREE, 3, **_base(g, None, False), P0=_pivot(g), L=_local(g), H=g.sp("wind_height", height), A=g.sp("wind", amount), leaf=g.sp("wind_leaf", leaf))
def weights(g, W, PH, P=None, amount=1.): return g.hlsl(WEIGHTS, 3, **_base(g, P, False), w3=W, PH=PH, A=g.sp("wind", amount))
if __name__ == "__main__":
    import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ue_materials as M
    U.log("BY nodes " + str([n for n in dir(U) if n.startswith("MaterialExpression") and any(k in n for k in ("LocalPos", "PreSkinned", "PerInstance", "TransformPos", "AtmosphereLight", "PixelNormal", "TwoSided", "PerInstanceCustom", "VertexInterp", "ObjectPosition", "PreviousFrame"))])); U.log("BY src " + str([x for x in dir(U.MaterialPositionTransformSource) if x.startswith("TRANS")])); U.log("BY wpo " + str([x for x in dir(U.WorldPositionIncludedOffsets) if x.startswith("WPT")]))
    collection(); SM = U.MaterialShadingModel
    for n, f in (("grass", grass), ("plant", plant), ("tree", tree)): g = M.G("M_WindTest_" + n, SM.MSM_TWO_SIDED_FOLIAGE, two=True); g.out(g.c(.1, .2, .05), "BASE_COLOR"); g.out(f(g), "WORLD_POSITION_OFFSET"); g.done()
    U.log("BY wind done")
