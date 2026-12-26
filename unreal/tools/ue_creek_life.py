"""CREEK's living materials: ./ue.sh ue_creek_life.py x      reeds (wind), swim (ducks, fish: rigid body on an orbit), fly (dragonflies), drift (falling leaves), midge. All motion is in the vertex shader, no actors tick."""
import sys; sys.path.insert(0, "C:/Backyard/unreal/tools")
import unreal as U, ue_materials as M, ue_wind as WI, ue_creek_materials as K
SM, G = U.MaterialShadingModel, K.G; H = "float hash(float n){return frac(sin(n*12.9898)*43758.5453);}"
P0 = lambda g: WI._pos(g)
def cen(g): return g.hlsl("return V.rgb;", 3, V=g.vp("centre", 0, 0, 0, 1))
def look(g, v, trans, rough=.5, spec=.35):
    b = g.hlsl(M.LIN, C=v); g.out(b, "BASE_COLOR"); g.out(g.sp("rough", rough), "ROUGHNESS"); g.out(g.sp("spec", spec), "SPECULAR")
    if trans: g.out(g.hlsl("return min(B*S*K.rgb,.8);", 3, B=b, S=g.sp("trans", trans), K=g.vp("sss", 1.25, 1.35, .55, 1)), "SUBSURFACE_COLOR")
    return b
def reed():
    g = G("M_CreekReed", SM.MSM_TWO_SIDED_FOLIAGE, two=True); v = g.n("VertexColor"); u = g.n("TextureCoordinate"); r = g.n("PerInstanceRandom"); b = g.hlsl("float3 c=C.rgb; c=lerp(c/12.92,pow((c+0.055)/1.055,2.4),step(0.04045,c)); return c*(.78+.44*R)*lerp(float3(1.12,1,.8),float3(.9,1,1.05),frac(R*7.3));", 3, C=v, R=r)
    g.out(b, "BASE_COLOR"); g.out(g.sp("rough", .5), "ROUGHNESS"); g.out(g.sp("spec", .35), "SPECULAR"); g.out(g.hlsl("return min(B*S*float3(1.25,1.35,.5),.8);", 3, B=b, S=g.sp("trans", .9)), "SUBSURFACE_COLOR"); g.out(WI.blade(g, g.hlsl("float w=1-U.y; return w*w*L;", 1, U=u, L=g.sp("bend", 3.)), g.hlsl("return U.x*6.2832+R*6.2832;", 1, U=u, R=r), 1.), "WORLD_POSITION_OFFSET"); g.done()
SWIM = """float q=T*W+ph*6.2832; float2 o=float2(A.x*cos(q)+A.x*.22*cos(q*2.3+ph*9),A.y*sin(q)+A.y*.25*sin(q*1.7+ph*5)); float2 v=float2(-A.x*sin(q)-A.x*.506*sin(q*2.3+ph*9),A.y*cos(q)+A.y*.425*cos(q*1.7+ph*5))*sign(W); float2 d=normalize(v);"""
def swim():
    g = G("M_CreekSwim", SM.MSM_DEFAULT_LIT, nanite=False, tangent_space_normal=False); v = g.n("VertexColor"); look(g, v, 0, .55, .3); a = dict(T=g.n("Time"), W=g.sp("speed", .05), ph=g.sp("phase", 0), A=g.vp("orbit", 100, 100, 0, 1)); n = g.n("VertexNormalWS")
    g.out(g.hlsl(SWIM + "float3 l=P-C; l.y+=WG*sin(T*WF-l.x*WK)*saturate(-l.x*.09+.15); float3 r=float3(d.x*l.x-d.y*l.y,d.y*l.x+d.x*l.y,l.z); return float3(o+r.xy-(P-C).xy,BO*sin(T*1.9+ph*20));", 3, P=P0(g), C=cen(g), WG=g.sp("wag", 0), WF=g.sp("wag_freq", 9), WK=g.sp("wag_wave", .3), BO=g.sp("bob", .25), **a), "WORLD_POSITION_OFFSET"); g.out(n, "NORMAL"); g.done()      # VertexNormalWS does not follow, see turned() for the light
def fly():
    g = G("M_CreekFly", SM.MSM_TWO_SIDED_FOLIAGE, two=True, nanite=False); v = g.n("VertexColor"); look(g, v, .5, .3, .5)
    g.out(g.hlsl("struct S{float h(float n){return frac(sin(n*12.9898)*43758.5453);}}; S s; float t=T/PE+ph*37; float k=floor(t), f=smoothstep(0,.30,frac(t)); float3 a=float3(s.h(k+ph),s.h(k*1.7+ph+3),s.h(k*2.3+ph+7))*2-1, b=float3(s.h(k+1+ph),s.h((k+1)*1.7+ph+3),s.h((k+1)*2.3+ph+7))*2-1; float3 m=lerp(a,b,f)*A.rgb; float2 e=(b-a).xy*A.xy; float2 d=normalize(e+float2(.01,0)); float3 l=P-C; l.z+=(1-U.y)*sin(T*170+U.x*3.1)*2.6; float3 r=float3(d.x*l.x-d.y*l.y,d.y*l.x+d.x*l.y,l.z); m+=float3(sin(T*3.1+ph*9),sin(T*2.7+ph*4),sin(T*4.3+ph))*1.4; return m+r-(P-C);", 3, P=P0(g), C=cen(g), T=g.n("Time"), PE=g.sp("period", 2.6), ph=g.sp("phase", 0), A=g.vp("orbit", 120, 90, 25, 1), U=g.n("TextureCoordinate")), "WORLD_POSITION_OFFSET"); g.done()
def drift():
    """uv = the vertex's own place on its leaf in units of 10 cm, vertex blue = phase"""
    g = G("M_CreekDrift", SM.MSM_TWO_SIDED_FOLIAGE, two=True, nanite=False); v = g.n("VertexColor"); g.out(g.hlsl("float3 c=float3(C.rg,C.r*.18); return c*c;", 3, C=v), "BASE_COLOR"); g.out(g.hlsl("float3 c=float3(C.rg,C.r*.18); return c*c*1.3;", 3, C=v), "SUBSURFACE_COLOR"); g.out(g.c(.55), "ROUGHNESS"); g.out(g.c(.3), "SPECULAR")
    g.out(g.hlsl("float p=C.b; float t=frac(T/PE*(.8+.4*frac(p*17))+p); float2 q=(float2(U.x,1-U.y))*10; float3 piv=P-float3(q.x,-q.y,0); float s=smoothstep(0,.02,t)*(1-smoothstep(.97,1,t)); float w=T*(1.1+frac(p*31)*1.3)+p*40; float a=w*.7, b=.9*sin(w*1.7), c=.8*sin(w*1.3+2); float3 X=float3(cos(a),sin(a),b), Y=float3(-sin(a),cos(a),c); X=normalize(X); Y=normalize(Y-X*dot(X,Y)); float3 n=piv+float3(38*sin(w)+t*70,30*cos(w*.8+p*9)-t*25,-t*HE)+(X*q.x-Y*q.y)*s; return n-P;", 3, P=P0(g), C=v, U=g.n("TextureCoordinate"), T=g.n("Time"), PE=g.sp("period", 9), HE=g.sp("height", 700)), "WORLD_POSITION_OFFSET"); g.done()
def midge():
    """uv = corner in units of 1 cm, colour = three phases"""
    g = G("M_CreekMidge", SM.MSM_TWO_SIDED_FOLIAGE, two=True, nanite=False); v = g.n("VertexColor"); g.out(g.c(.42, .38, .30), "BASE_COLOR"); g.out(g.c(.5, .45, .33), "SUBSURFACE_COLOR"); g.out(g.c(.6), "ROUGHNESS"); g.out(g.c(.2), "SPECULAR")
    g.out(g.hlsl("float2 q=float2(U.x,1-U.y); float3 piv=P-float3(q.x,-q.y,0); float3 h=C.rgb*6.2832; float3 m=float3(sin(T*(1.3+C.g)+h.x)+.5*sin(T*4.7+h.y),cos(T*(1.1+C.b)+h.y)+.5*sin(T*5.3+h.z),1.3*sin(T*(1.7+C.r)+h.z)+.6*sin(T*6.1+h.x))*13; float3 d=normalize(E-piv-m); float3 X=normalize(cross(d,float3(0,0,1))), Y=cross(X,d); return piv+m+X*q.x+Y*q.y-P;", 3, P=P0(g), C=v, U=g.n("TextureCoordinate"), T=g.n("Time"), E=g.n("CameraPositionWS")), "WORLD_POSITION_OFFSET"); g.done()
def sway():
    """hangs from `centre` and swings a little"""
    g = G("M_CreekSway", SM.MSM_DEFAULT_LIT, two=True, nanite=False); v = g.n("VertexColor"); look(g, v, 0, .9, .15); g.out(g.hlsl("float l=max(C.z-P.z,0); float a=A*sin(T*W)*(.6+.4*sin(T*.23)); float b=A*.45*sin(T*W*.93+1); return float3(l*a,l*b,l*(a*a+b*b)*.5);", 3, P=P0(g), C=cen(g), T=g.n("Time"), A=g.sp("amp", .03), W=g.sp("freq", 1.2)), "WORLD_POSITION_OFFSET"); g.done()
for f in (sway, reed, swim, fly, drift, midge): f(); U.log(f"BY creek life {f.__name__} ok")
