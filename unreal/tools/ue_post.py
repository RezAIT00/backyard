"""The film's eye (post/eye.py) as Unreal post process materials, /Game/LIGHT/PP_*. Owner: LIGHT. Imported by ue_light.py.
Chain, all before bloom, small pictures only (user scene textures), units: film radiance (pre-exposure taken out, sun disc clipped at 200):
  by_g0 1/4  by_g1 1/8  by_g2 1/16  by_g3 1/32  by_g4 by_g5 1/64      scene, blurred to sigma 0.12 .35 1.03 3.07 9.07 25.4 degrees
  by_sun 1/256     visible share of the sun's disc, measured in the picture
  by_veil 1/8      glare = the film's CIE veil as a sum of those gaussians + the veil of the sun itself
  by_l0 1/8        log2 brightness and its square, by_l1 by_l2 blurred, by_l3 by_ab = guided filter a, b   (local adaptation)
Then PP_eye, right after the tone mapper's place: scene*(1-tot)+veil, exposure, vignette, local adaptation, colour adaptation, tone curve. PP_grain after it: soft edge of vision, grain (the film's sharpening is left out on purpose: our picture is sharper than the film's to begin with, world/src/LIGHT/bands.py, and it made thin lines flicker).
PP_eye must NOT sit in BL_REPLACING_TONEMAPPER: the engine runs that one as a single pass that never gets user scene textures (PostProcessing.cpp, HighestPriorityMaterial), so glare and local adaptation were silently missing until 25 Dec 08:20. PP_pass keeps that place cheaply, PP_eye reads the picture before it as post process input 2.
Helper pictures hold negative numbers: r.SceneColorFormat must be 4 at every quality level (scal.py)."""
import unreal as U, ue_materials as M
PD = "/Game/LIGHT/"
H = """
#define S(i,u) SceneTextureLookup(ClampSceneTextureUV(ViewportUVToSceneTextureUV(u,i),i),i,true)
#define MIR(u) (1-abs(1-abs(u)))
float2 uv=GetViewportUV(Parameters); float FX=.5*View.ViewToClip[0][0]; float AS=View.ViewSizeAndInvSize.x*View.ViewSizeAndInvSize.w; float2 P=float2(1,AS); // one picture width = P in uv
"""
SUN = "float3 SD=normalize(float3(-0.434084,-0.694680,0.573576)); float3 sv=mul(SD,(float3x3)View.TranslatedWorldToView); float2 suv=float2(.5,.5)+float2(sv.x*View.ViewToClip[0][0],-sv.y*View.ViewToClip[1][1])/max(sv.z,.05)*.5; float2 ro=float2(.5*View.ViewToClip[0][0],.5*View.ViewToClip[1][1])*tan(radians(.2665))/max(sv.z,.2);\n"
W = (.00785, .00714, .0189, .00959, .02595)     # fit_glare.py: weights of the gaussians 1..5, times P['glare']
GL = .55; TOT = sum(W) * GL
def blur(src, R, step, sig):   # gaussian, step and sigma as a share of the picture's width
    return H + f"""float3 c=0; float w=0; for(int y=-{R};y<={R};y++) for(int x=-{R};x<={R};x++) {{ float2 d=float2(x,y)*{step}; float k=exp(-.5*dot(d,d)/({sig}*{sig})); c+=k*S(A.ID,MIR(uv+d*P)).rgb; w+=k; }} return c/w;"""
def blur1(axis, pre=""):
    q = "S(A.ID,MIR(uv+d*P)).rg" if not pre else "ab(S(A.ID,MIR(uv+d*P)).rg)"
    return H + f"""{pre} float2 c=0; float w=0; for(int i=-9;i<=9;i++) {{ float2 d=float2({'i,0' if axis == 'x' else '0,i'})*.0075; float k=exp(-.5*dot(d,d)/(.0314*.0314)); {'float2 s=S(A.ID,MIR(uv+d*P)).rg; float v=max(s.y-s.x*s.x,0); float a=v/(v+.55); c+=k*float2(a,s.x-a*s.x);' if pre else 'c+=k*S(A.ID,MIR(uv+d*P)).rg;'} w+=k; }} return float3(c/w,0);"""
BICUBIC = """struct BC { float3 f(uint id, float2 u) { float2 n=GetSceneTextureViewSize(id).xy; float2 p=u*n-.5; float2 i=floor(p),f=p-i; float2 w0=(1-f)*(1-f)*(1-f)/6,w1=(4-6*f*f+3*f*f*f)/6,w3=f*f*f/6,w2=1-w0-w1-w3; float2 g0=w0+w1,g1=w2+w3; float2 h0=(i-.5+w1/g0)/n, h1=(i+1.5+w3/g1)/n;
 return 0; } };"""
def bic(t): return f"""{{ uint id={t}.ID; float2 n=GetSceneTextureViewSize(id).xy; float2 p=uv*n-.5; float2 i=floor(p),f=p-i; float2 w0=(1-f)*(1-f)*(1-f)/6,w1=(4-6*f*f+3*f*f*f)/6,w3=f*f*f/6,w2=1-w0-w1-w3; float2 g0=w0+w1,g1=w2+w3; float2 h0=(i-.5+w1/g0)/n,h1=(i+1.5+w3/g1)/n; b=g0.y*(g0.x*S({t}.ID,h0).rgb+g1.x*S({t}.ID,float2(h1.x,h0.y)).rgb)+g1.y*(g0.x*S({t}.ID,float2(h0.x,h1.y)).rgb+g1.x*S({t}.ID,h1).rgb); }}"""
def eye_params():
    """/Game/LIGHT/MPC_eye, scalar "warm": how much the eye is still used to warm room light, 0..1. ByEye sets it (max of two low passes of "indoors", 3.5 s and .5 s, as film post/adapt.py); -1 = nobody set it, then it is guessed from the exposure"""
    p = PD + "MPC_eye"; c = M.EA.load_asset(p) if M.EA.does_asset_exist(p) else M.AT.create_asset("MPC_eye", PD[:-1], U.MaterialParameterCollection, U.MaterialParameterCollectionFactoryNew())
    if not any(str(x.get_editor_property("parameter_name")) == "warm" for x in c.get_editor_property("scalar_parameters")): q = U.CollectionScalarParameter(); q.set_editor_property("parameter_name", "warm"); q.set_editor_property("default_value", -1.); c.set_editor_property("scalar_parameters", [q]); U.log(f"BY MPC_eye saved {M.EA.save_loaded_asset(c, False)}")
    return c
def pp(name, code, out, div, loc, pri, inputs, scene=None, slot=0, warm=False):
    """one post process material. inputs: letter -> user scene texture name, scene: letter for the scene colour"""
    p = PD + name; g = M.G.__new__(M.G); g.p = p; g.m = M.EA.load_asset(p) if M.EA.does_asset_exist(p) else M.AT.create_asset(name, PD[:-1], U.Material, U.MaterialFactoryNew()); M.wipe(g.m); g.x = 0
    for k, v in dict(material_domain=U.MaterialDomain.MD_POST_PROCESS, blendable_location=getattr(U.BlendableLocation, loc), blendable_priority=pri, disable_pre_exposure_scale=True, user_scene_texture=out or "None", user_texture_divisor=U.IntPoint(div, div)).items(): g.m.set_editor_property(k, v)
    ins = {k: g.n("UserSceneTexture", user_scene_texture=v, filtered=True, clamped=True) for k, v in inputs.items()}
    if scene: ins[scene] = g.n("SceneTexture", scene_texture_id=getattr(U.SceneTextureId, f"PPI_POST_PROCESS_INPUT{slot}"), filtered=True)
    if warm: ins["WARM"] = g.n("CollectionParameter", collection=eye_params(), parameter_name="warm")
    g.out(g.hlsl(code, 3, **ins), "EMISSIVE_COLOR"); return g.done()
def make():
    B, AFTER = "BL_SCENE_COLOR_BEFORE_BLOOM", "BL_SCENE_COLOR_AFTER_TONEMAPPING"; L = []
    L.append(pp("PP_g0", H + "float2 t=GetSceneTextureViewSize(A.ID).zw; float3 c=0; for(int i=0;i<4;i++) c+=min(S(A.ID,uv+t*float2(i&1?1:-1,i&2?1:-1)).rgb*View.OneOverPreExposure,200); return max(c*.25,0);", "by_g0", 4, B, 0, {}, "A"))
    L.append(pp("PP_g1", blur("A", 3, .0021, .00374), "by_g1", 8, B, 1, dict(A="by_g0")))
    L.append(pp("PP_g2", blur("A", 3, .0068, .0103), "by_g2", 16, B, 2, dict(A="by_g1")))
    L.append(pp("PP_g3", blur("A", 4, .0165, .0313), "by_g3", 32, B, 3, dict(A="by_g2")))
    L.append(pp("PP_g4", blur("A", 5, .038, .0927), "by_g4", 64, B, 4, dict(A="by_g3")))
    L.append(pp("PP_g5", blur("A", 7, .080, .276), "by_g5", 64, B, 5, dict(A="by_g4")))
    L.append(pp("PP_sun", H + SUN + "float n=0,k=0; if(sv.z>.05) for(int i=0;i<48;i++) { float r=sqrt((i+.5)/48)*.9,a=i*2.39996; float2 u=suv+ro*r*float2(cos(a),sin(a)); if(all(u==saturate(u))) { k+=1; n+=saturate((dot(S(A.ID,u).rgb*View.OneOverPreExposure,float3(.2126,.7152,.0722))-200)/1500); } } float2 e=min(suv,1-suv)/P; return float3(n/max(k,1)*smoothstep(-.001,.023,min(e.x,e.y)),0,0);", "by_sun", 256, B, 6, {}, "A"))
    acc = "".join(f"{bic(t)} c+=b*{w};" for t, w in zip("ABCDE", W))
    L.append(pp("PP_veil0", H + "float3 c=0,b;" + acc + f" return c*{GL}*float3(1.05,1,.93);", "by_veil0", 8, B, 7, dict(A="by_g1", B="by_g2", C="by_g3", D="by_g4", E="by_g5")))
    L.append(pp("PP_veil", H + SUN + """float3 c=S(A.ID,uv).rgb; float vis=S(B.ID,float2(.5,.5)).r; float3 d=normalize(float3((uv.x-.5)*2/View.ViewToClip[0][0],-(uv.y-.5)*2/View.ViewToClip[1][1],1));
 float th=degrees(acos(clamp(dot(d,sv),-1,1))); float front=smoothstep(75,48,degrees(acos(clamp(sv.z,-1,1)))); float u=max(th,.3),v=sqrt(th*th+49);
#define GG(q) (2.6/pow(q+.25,3)+5/pow(q+.4,2)+.12/q)
 float g=((GG(u)-GG(v))*.34*vis+GG(v)*.34*.55*vis)*front; return c+g*float3(60,54.3,46.2)*float3(1.05,1,.93);""", "by_veil", 8, B, 8, dict(A="by_veil0", B="by_sun")))
    L.append(pp("PP_l0", H + f"""float2 t=GetSceneTextureViewSize(A.ID).zw; float3 v=S(B.ID,uv).rgb; float2 c=0; for(int i=0;i<4;i++) {{ float3 s=S(A.ID,uv+t*float2(i&1?1:-1,i&2?1:-1)).rgb*{1 - TOT}+v; float l=clamp(log2(max(dot(s,float3(.2126,.7152,.0722))*View.PreExposure,1e-5)/.18),-10,7); c+=float2(l,l*l); }} return float3(c*.25,0);""", "by_l0", 8, B, 9, dict(A="by_g0", B="by_veil")))
    L.append(pp("PP_l1", blur1("x"), "by_l1", 8, B, 10, dict(A="by_l0"))); L.append(pp("PP_l2", blur1("y"), "by_l2", 8, B, 11, dict(A="by_l1")))
    L.append(pp("PP_l3", blur1("x", " "), "by_l3", 8, B, 12, dict(A="by_l2"))); L.append(pp("PP_l4", blur1("y"), "by_ab", 8, B, 13, dict(A="by_l3")))
    L.append(pp("PP_eye", H + f"""
#define LUM(q) dot(q,float3(.2126,.7152,.0722))
 float ex=EyeAdaptationLookup(); float ev=log2(max(ex,1e-6)); float3 s=max(S(A.ID,uv).rgb,0)*View.OneOverPreExposure; float3 v=s*{1 - TOT}+S(B.ID,uv).rgb; v=min(v,400);
 float3 dir=normalize(float3((uv.x-.5)*2/View.ViewToClip[0][0],(uv.y-.5)*2/View.ViewToClip[1][1],1)); float ec=degrees(acos(clamp(dir.z,-1,1)));
 v*=ex*exp2(-.05*smoothstep(20,47,ec));
 // local adaptation: guided-filter base in stops round middle grey, soft knees, slopes .60 above +1.35 and .40 below -1.7
 float l=clamp(log2(max(LUM(v),1e-5)/.18),-10,7); float2 ab=S(C.ID,uv).rg; float sh=ev-log2(View.PreExposure); float b=ab.x*(l-sh)+ab.y+sh;
 float c=b-(1-.60)*.8*log(1+exp(min((b-1.35)/.8,40))); c=-c; c=-(c-(1-.40)*.8*log(1+exp(min((c-1.7)/.8,40)))); v*=exp2(c-b);
 // partial colour adaptation to the warm light of a room, fades out toward bright windows
 float ins=WARM<0?smoothstep(-2.0,-.4,ev):saturate(WARM); float3 tc=float3(1.33,.945,.57); tc/=LUM(tc); v*=exp(-.70*log(tc)*(1-smoothstep(.1,1.9,b))*ins);
 // cone response
 v*=float3(1.012,1,.985); float3 a=v*.94+.06*dot(v,float3(.34,.52,.14)); float n=1.18, S0=.18*pow((1-.472)/.472,1/n); float3 y=1/(1+pow(S0/max(a,1e-6),n)); float L=LUM(a); float yl=1/(1+pow(S0/max(L,1e-6),n)); float3 e=yl*pow(max(a/max(L,1e-6),0),.47);
 float w=.55*(1-smoothstep(.70,.95,yl)); y=lerp(y,e,w); y=(y-.007)/(.962-.007); float g=LUM(y); float3 k=(y-g)*1.22*(1-.30*smoothstep(.80,1,g)); float m=max(abs(k.r),max(abs(k.g),abs(k.b))); k*=1/(1+max(m-.22,0)*1.5); float gr=max(k.g-max(k.r,k.b),0); k.r+=gr*.07; k.g-=gr*.07*.3; k=saturate(g+k);
 // this picture is stored with 6/6/5 bits per octave (the smoother's format, every material writes in the format it reads) and rounded DOWN: 1 level of red and green and 2 of blue were lost, everything a little yellow. One random step before the rounding: the mean is exact, no bands
 float2 px=floor(uv*View.ViewSizeAndInvSize.xy); float f8=View.StateFrameIndexMod8*11.37; float3 h=frac(sin(float3(dot(px,float2(12.9898,78.233)),dot(px,float2(39.346,11.135)),dot(px,float2(73.156,52.235)))+f8)*43758.5453); return k+exp2(floor(log2(max(k,1e-4))))*float3(1,1,2)/64*h*.999;""", None, 0, AFTER, 0, dict(B="by_veil", C="by_ab"), "A", 2, True))
    L.append(pp("PP_pass", H + "return saturate(S(A.ID,uv).rgb);", None, 0, "BL_REPLACING_TONEMAPPER", 0, {}, "A"))
    L.append(pp("PP_grain", H + """
#define LUM(q) dot(q,float3(.2126,.7152,.0722))
 float2 t=float2(1,1)*P/1920; float3 c=S(A.ID,uv).rgb; float3 q=0; float W0=0; for(int y=-1;y<=1;y++) for(int x=-1;x<=1;x++) if(x||y) { float k=exp(-.5*(x*x+y*y)*1.2*1.2/(.95*.95)); q+=k*S(A.ID,uv+t*1.2*float2(x,y)).rgb; W0+=k; } q/=W0; float3 bl=(c+q*1.6)/2.6;
 float3 dir=normalize(float3((uv.x-.5)*2/View.ViewToClip[0][0],(uv.y-.5)*2/View.ViewToClip[1][1],1)); float ec=degrees(acos(clamp(dir.z,-1,1))); float soft=smoothstep(16,46,ec); float3 o=lerp(c,bl,saturate(soft*1.2)); float Y=LUM(o);
 float2 px=floor(uv*View.ViewSizeAndInvSize.xy); float f=View.StateFrameIndexMod8*17.13; float4 h=frac(sin(float4(dot(px,float2(12.9898,78.233)),dot(px,float2(39.346,11.135)),dot(px,float2(73.156,52.235)),dot(px,float2(26.651,37.477)))+f)*43758.5453); float n=(h.x+h.y+h.z+h.w-2)*1.73; float am=.0032*(.30+1.15*exp(-((Y-.24)/.26)*((Y-.24)/.26)))*(1-.75*smoothstep(.75,1,Y)); float3 z=saturate(o+am*n); return z+exp2(floor(log2(max(z,1e-4))))*float3(1,1,2)/64*frac(h.yzx*61.7)*.999; // rounded down again on the way out, see PP_eye""", None, 0, AFTER, 1, {}, "A"))
    return L
