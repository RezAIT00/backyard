"""quick look without Blender: C:/Python314/python.exe gl.py glb UID length rz OUT.jpg x y z tx ty tz hfov [x y z ...]     or as module: draw(batches, views, out) with batches = [(P (T,3,3), N, C, U, picture or None, rough, metal, alpha)]"""
import sys, os, io, json, struct, math, numpy as np; HH = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HH); import glbcar as GC
from PIL import Image
VS = "#version 330\nin vec3 p; in vec3 n; in vec3 c; in vec2 u; uniform mat4 V; out vec3 P, N, C; out vec2 U; void main(){P=p;N=n;C=c;U=u;gl_Position=V*vec4(p,1);}"
FS = """#version 330
in vec3 P, N, C; in vec2 U; uniform vec3 E, S; uniform sampler2D T; uniform vec4 M; out vec4 o; uniform int flat_;
vec3 sky(vec3 d){ float h=d.z; vec3 s=mix(vec3(.62,.74,.92),vec3(.16,.33,.72),pow(clamp(h,0,1),.6))*1.1; vec3 g=vec3(.10,.095,.085); vec3 c=mix(g,s,smoothstep(-.02,.03,h)); float b=smoothstep(.02,.0,abs(h-.12)-.10)*step(0,sin(d.x*3.+d.y*2.)+.2); return mix(c,vec3(.20,.16,.13),b*.7);}
void main(){ vec3 n=normalize(N); vec3 v=normalize(E-P); if(flat_==1) n=normalize(cross(dFdx(P),dFdy(P))); if(dot(n,v)<0) n=-n; vec4 t=M.x>.5?texture(T,U):vec4(1); vec3 b=pow(t.rgb,vec3(M.x>.5?2.2:1.))*C; float r=M.y,m=M.z; vec3 h=normalize(S+v); float nl=max(dot(n,S),0); float nh=max(dot(n,h),0); float a=r*r; float D=a*a/(3.14*pow(nh*nh*(a*a-1)+1,2)); vec3 f0=mix(vec3(.04),b,m); float F=pow(1-max(dot(n,v),0),5); vec3 f=f0+(1-f0)*F*(1-r*.8); vec3 rf=sky(reflect(-v,n)); vec3 amb=mix(vec3(.12,.11,.10),vec3(.42,.52,.70),n.z*.5+.5)*.55; vec3 c=b*(1-m)*(amb+nl*vec3(2.5,2.25,1.9))+f*(mix(rf,amb,r)+min(D,30.)*.25*nl*vec3(2.5,2.25,1.9)); c=c*.70; c=c*(2.51*c+.03)/(c*(2.43*c+.59)+.14); o=vec4(pow(clamp(c,0,1),vec3(1/2.2)),M.w); }"""
def draw(B, views, out, size=(960, 640), cols=2, sun=(-.45, -.62, .64), flat=False):
    import moderngl as mg; X = mg.create_standalone_context(); pr = X.program(vertex_shader=VS, fragment_shader=FS); W, H = size; fbo = X.framebuffer([X.renderbuffer((W, H), 3, samples=4)], X.depth_renderbuffer((W, H), samples=4)); rs = X.framebuffer([X.renderbuffer((W, H), 3)]); L = []; pr["S"] = tuple(np.array(sun) / np.linalg.norm(sun)); pr["flat_"] = int(flat)
    for P, N, C, U, im, r, m, a in B:
        n = len(P) * 3; C = np.broadcast_to(np.asarray(C, "f4"), (len(P), 3, 3)); d = np.concatenate([np.asarray(q, "f4").reshape(n, -1) for q in (P, N, C, U if U is not None else np.zeros((len(P), 3, 2)))], 1); t = None
        if im is not None: im = im.convert("RGB"); t = X.texture(im.size, 3, im.transpose(Image.FLIP_TOP_BOTTOM).tobytes(), alignment=1); t.build_mipmaps(); t.anisotropy = 8
        L.append((X.vertex_array(pr, [(X.buffer(d.astype("f4").tobytes()), "3f 3f 3f 2f", "p", "n", "c", "u")]), t, (float(t is not None), r, m, a)))
    L.sort(key=lambda q: -q[2][3]); T = []
    for v in views:
        x, y, z, tx, ty, tz, h = v; e = np.array([x, y, z], float); f = np.array([tx, ty, tz]) - e; f /= np.linalg.norm(f); s = np.cross(f, [0, 0, 1]); s /= np.linalg.norm(s); u = np.cross(s, f); V = np.eye(4); V[:3, :3] = [s, u, -f]; V[:3, 3] = -V[:3, :3] @ e; k = 1 / math.tan(math.radians(h) / 2); n_, f_ = .03, 200; Q = np.array([[k, 0, 0, 0], [0, k * W / H, 0, 0], [0, 0, (f_ + n_) / (n_ - f_), 2 * f_ * n_ / (n_ - f_)], [0, 0, -1, 0]])
        fbo.use(); fbo.clear(.55, .66, .82, 1); X.enable(mg.DEPTH_TEST); X.enable(mg.BLEND); X.blend_func = mg.SRC_ALPHA, mg.ONE_MINUS_SRC_ALPHA; pr["V"].write((Q @ V).T.astype("f4").tobytes()); pr["E"] = tuple(e)
        for a, t, q in L: pr["M"] = q; t and t.use(); a.render()
        X.copy_framebuffer(rs, fbo); T.append(Image.frombytes("RGB", (W, H), rs.read(components=3, alignment=1)).transpose(Image.FLIP_TOP_BOTTOM))
    R = (len(T) + cols - 1) // cols; S = Image.new("RGB", (W * min(cols, len(T)), H * R)); [S.paste(t, (i % cols * W, i // cols * H)) for i, t in enumerate(T)]; S.save(out, quality=90); print("gl", out, S.size)
def ground(s=8): g = np.array([[(-s, -s, 0), (s, -s, 0), (s, s, 0)], [(-s, -s, 0), (s, s, 0), (-s, s, 0)]], float); return (g, np.broadcast_to([0, 0, 1.], g.shape), (.10, .10, .105), None, None, .9, 0, 1)
def glb(uid, L, rz, drop=()):
    f = f"C:/Backyard/assets/other/objaverse/{uid}.glb"; b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; J = json.loads(b[20:20 + n]); D = b[28 + n:]; IM = {}
    for m in J["materials"]:
        t = m.get("pbrMetallicRoughness", {}).get("baseColorTexture") or m.get("emissiveTexture") or m.get("extensions", {}).get("KHR_materials_pbrSpecularGlossiness", {}).get("diffuseTexture")
        if t: v = J["bufferViews"][J["images"][J["textures"][t["index"]]["source"]]["bufferView"]]; o = v.get("byteOffset", 0); IM[m["name"]] = Image.open(io.BytesIO(D[o:o + v["byteLength"]]))
    out = []
    for nm, mt, P, N, U, I in GC.parts(f, L, rz, drop): out.append((P[I], N[I], (1, 1, 1), U[I], IM.get(mt), .5, 0, .35 if "glass" in mt.lower() else 1)); print(nm, mt, len(I), P.min(0).round(2), P.max(0).round(2), IM[mt].size if mt in IM else "-")
    return out
if __name__ == "__main__":
    a = sys.argv[2:]; v = list(map(float, a[4:])); draw(glb(a[0], float(a[1]), float(a[2])) + [ground()], [v[i:i + 7] for i in range(0, len(v), 7)], a[3])
