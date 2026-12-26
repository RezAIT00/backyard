"""xmat.py: a material written once as a Python function, built as HLSL for Unreal and as nodes for Cycles. The same maps and numbers give the same look in both.
def road(B): a = B.tex("b0", 3.0); return dict(base=..., rough=..., ao=..., n=(x, y, z))        B is the backend; uv in metres, v up
values: X with .d = 1 or 3. + - * / work, also with numbers. Functions of B: lerp(a, b, t) sstep(lo, hi, x) sat mn mx pw(a, e) lum(c) v3(a, b, c), x.r x.g x.b x.a; tex(name, size_m, rot=0..3, off=(u, v)) colour, orm(...) linear masks, nrm(...) normal as x, y, z with y up; uniq(name) map over the whole patch; vc vertex colour (linear) .r .g .b .a"""
class X:
    def __init__(s, B, v, d): s.B, s.v, s.d = B, v, d
    def __add__(a, b): return a.B.op("+", a, b)
    __radd__ = __add__
    def __mul__(a, b): return a.B.op("*", a, b)
    __rmul__ = __mul__
    def __sub__(a, b): return a.B.op("-", a, b)
    def __rsub__(a, b): return a.B.op("-", b, a)
    def __truediv__(a, b): return a.B.op("/", a, b)
    def __neg__(a): return a.B.op("*", a, -1.)
    def __getattr__(s, k):
        if k in "rgba" and len(k) == 1: return s.B.ch(s, "rgba".index(k))
        raise AttributeError(k)
def num(b): return isinstance(b, (int, float))
class Base:
    def sat(s, x): return s.mn(s.mx(x, 0.), 1.)
    def sstep(s, a, b, x): t = s.sat((x - a) / (b - a)); return t * t * (3. - 2. * t)
    def lerp(s, a, b, t): return a + (b - a) * t if not num(a) or not num(b) else t * (b - a) + a
    def lum(s, c): return c.r * .3 + c.g * .59 + c.b * .11
    def mixn(s, a, b, t): return tuple(s.lerp(p, q, t) for p, q in zip(a, b))
    def addn(s, a, b, k=1.): return (a[0] + b[0] * k, a[1] + b[1] * k, a[2])
class HL(Base):
    """collects statements; code(out) gives the body of a Custom node"""
    def __init__(s): s.L, s.T, s.k, s.ins = [], {}, 0, {}
    def let(s, d, e): s.k += 1; s.L.append(f"float{d if d > 1 else ''} t{s.k}={e};"); return X(s, f"t{s.k}", d)
    def _s(s, a): return f"{a:.6g}" + ("" if "." in f"{a:.6g}" or "e" in f"{a:.6g}" else ".0") if num(a) else a.v
    def op(s, o, a, b): d = max(1 if num(a) else a.d, 1 if num(b) else b.d); return s.let(d, f"{s._s(a)}{o}({s._s(b)})")
    def ch(s, x, i): return X(s, x.v + "." + "rgba"[i], 1) if x.d > 1 else x
    def mn(s, a, b): return s.let(max(getattr(a, "d", 1), getattr(b, "d", 1)), f"min({s._s(a)},{s._s(b)})")
    def mx(s, a, b): return s.let(max(getattr(a, "d", 1), getattr(b, "d", 1)), f"max({s._s(a)},{s._s(b)})")
    def pw(s, a, e): return s.let(a.d, f"pow(max({a.v},1e-5),{s._s(e)})")
    def v3(s, a, b, c): return s.let(3, f"float3({s._s(a)},{s._s(b)},{s._s(c)})")
    def _t(s, kind, name, size, rot, off):
        k = (kind, dict(c="b_", m="orm_", u="", n="n_", nu="n_")[kind] + name, size, rot, off)
        if k not in s.T: s.T[k] = f"S{len(s.T)}"
        return s.T[k]
    def tex(s, name, size=1., rot=0, off=(0, 0)): return X(s, s._t("c", name, size, rot, off), 3)
    def orm(s, name, size=1., rot=0, off=(0, 0)): return X(s, s._t("m", name, size, rot, off), 3)
    def uniq(s, name): return X(s, s._t("u", name, 0, 0, (0, 0)), 4)
    def nrm(s, name, size=1., rot=0, off=(0, 0)):
        v = s._t("n" if size else "nu", name, size, rot, off); x, y = f"{v}.x", f"(-{v}.y)"; x, y = ((x, y), (f"(-{y})", x), (f"(-{x})", f"(-{y})"), (y, f"(-{x})"))[rot]; return X(s, x, 1), X(s, y, 1), X(s, f"{v}.z", 1)
    @property
    def vc(s): s.ins["VC"] = 1; return X(s, "VC", 4)
    @property
    def pos(s): s.ins["UVM"] = 1; return X(s, "UVM", 3)                       # .r metres along, .g metres across (0 .. 22)
    def finish(s, o): return "".join(s.L) + "return " + (f"float3({s._s(o[0])},-({s._s(o[1])}),max({s._s(o[2])},.05))" if isinstance(o, tuple) else s._s(o)) + ";"
class BL(Base):
    """Blender nodes. files: name -> path; whole = (L, W) metres of the patch for uniq"""
    def __init__(s, mat, files, whole):
        import bpy; s.b = bpy; mat.use_nodes = True; s.t = mat.node_tree; s.t.nodes.clear(); s.f, s.w = files, whole; s.uv = s.t.nodes.new("ShaderNodeUVMap"); s.uv.uv_map = "UVMap"; s.C = {}; s._vc = None
    def new(s, k, **p):
        n = s.t.nodes.new(k)
        for a, v in p.items(): setattr(n, a, v)
        return n
    def put(s, sock, a):
        if num(a): sock.default_value = a if not hasattr(sock.default_value, "__len__") else (a, a, a) if len(sock.default_value) == 3 else (a, a, a, 1)
        else: s.t.links.new(a.v, sock)
    def math(s, o, a, b, c=None):
        d = max(1 if num(a) else min(a.d, 3), 1 if num(b) else min(b.d, 3))
        if d == 1: n = s.new("ShaderNodeMath", operation=o); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return X(s, n.outputs[0], 1)
        n = s.new("ShaderNodeVectorMath", operation=dict(POWER="POWER").get(o, o)); s.put(n.inputs[0], a); s.put(n.inputs[1], b); return X(s, n.outputs[0], 3)
    def op(s, o, a, b): return s.math({"+": "ADD", "-": "SUBTRACT", "*": "MULTIPLY", "/": "DIVIDE"}[o], a, b)
    def mn(s, a, b): return s.math("MINIMUM", a, b)
    def mx(s, a, b): return s.math("MAXIMUM", a, b)
    def pw(s, a, e):
        if a.d == 1: return s.math("POWER", s.mx(a, 1e-5), e)
        return s.v3(*[s.math("POWER", s.mx(s.ch(a, i), 1e-5), e) for i in range(3)])
    def ch(s, x, i):
        if x.d == 1: return x
        if i == 3: return X(s, x.a_, 1)
        k = (id(x.v), i, "ch")
        if k not in s.C: n = s.new("ShaderNodeSeparateXYZ"); s.t.links.new(x.v, n.inputs[0]); s.C.update({(id(x.v), j, "ch"): (n.outputs[j], x.v) for j in range(3)})
        return X(s, s.C[k][0], 1)
    def v3(s, a, b, c): n = s.new("ShaderNodeCombineXYZ"); [s.put(n.inputs[i], v) for i, v in enumerate((a, b, c))]; return X(s, n.outputs[0], 3)
    def _img(s, name, size, rot, off, col, whole=False):
        k = (name, size, rot, off, whole)
        if k in s.C: return s.C[k]
        i = s.b.data.images.load(s.f[name], check_existing=True); i.colorspace_settings.name = "sRGB" if col else "Non-Color"; i.alpha_mode = "CHANNEL_PACKED"; n = s.new("ShaderNodeTexImage", image=i, interpolation="Linear"); m = s.new("ShaderNodeMapping"); s.t.links.new(s.uv.outputs[0], m.inputs["Vector"])
        m.inputs["Scale"].default_value = (1 / s.w[0], 1 / s.w[1], 1) if whole else (1 / size, 1 / size, 1); m.inputs["Rotation"].default_value = (0, 0, -rot * 1.5707963); m.inputs["Location"].default_value = (*off, 0); s.t.links.new(m.outputs[0], n.inputs[0]); s.C[k] = n; return n
    def _x(s, n, d=3): x = X(s, n.outputs[0], d); x.__dict__["a_"] = n.outputs[1]; return x
    def tex(s, name, size=1., rot=0, off=(0, 0)): return s._x(s._img("b_" + name, size, rot, off, True))
    def orm(s, name, size=1., rot=0, off=(0, 0)): return s._x(s._img("orm_" + name, size, rot, off, False))
    def uniq(s, name): return s._x(s._img(name, 0, 0, (0, 0), False, True), 4)
    def nrm(s, name, size=1., rot=0, off=(0, 0)):
        c = s._x(s._img("n_" + name, size, rot, off, False, not size)); x, y, z = c.r * 2. - 1., -(c.g * 2. - 1.), c.b * 2. - 1.; return ((x, y, z), (-y, x, z), (-x, -y, z), (y, -x, z))[rot]
    @property
    def pos(s): return X(s, s.uv.outputs[0], 3)
    @property
    def vc(s):
        if s._vc is None: n = s.new("ShaderNodeVertexColor", layer_name="Col"); s._vc = s._x(n, 4)
        return s._vc
    def finish(s, o):
        p = s.new("ShaderNodeBsdfPrincipled"); u = s.new("ShaderNodeOutputMaterial"); s.t.links.new(p.outputs[0], u.inputs[0]); s.put(p.inputs["Base Color"], o["base"]); s.put(p.inputs["Roughness"], o["rough"]); p.inputs["Specular IOR Level"].default_value = o.get("spec", .5)
        n = s.new("ShaderNodeNormalMap"); n.uv_map = "UVMap"; x, y, z = o["n"]; s.t.links.new(s.v3(x * .5 + .5, y * .5 + .5, z * .5 + .5).v, n.inputs["Color"]); s.t.links.new(n.outputs[0], p.inputs["Normal"])
def aff(g, src, a, b, c, d, ox=0., oy=0.):
    """(a x + b y + ox, c x + d y + oy) from engine nodes only. In a Custom node the engine cannot work out how fast a texture position changes, takes the difference to the neighbour pixel, and at every edge that is another object: a line of one pixel with the coarsest picture (the dotted kerb, STORE 34; found by LIGHT)"""
    X = g.op("ComponentMask", src, r=True, g=False, b=False, a=False); Y = g.op("ComponentMask", src, r=False, g=True, b=False, a=False); k = lambda u, v: g.n("Constant2Vector", r=float(u), g=float(v)); return g.op("Add", g.op("Add", g.op("Multiply", X, k(a, c)), g.op("Multiply", Y, k(b, d))), k(ox, oy))
def unreal(name, fn, G, asset, whole=(44., 22.), **props):
    """builds the master in Unreal. G = a graph helper as in ue_world_materials.G, asset(map name) = path of its texture. Texture parameters are named like the maps"""
    g = G(name, **props); uv0 = g.n("TextureCoordinate"); g2 = None; S = {}; outs = {}
    for ch in ("base", "rough", "ao", "n", "spec"):
        B = HL(); o = fn(B); v = o.get(ch)
        if v is None: continue
        if num(v): outs[ch] = g.c(v); continue
        body = B.finish(v); ins = {}
        for (kind, nm, size, rot, off), var in B.T.items():
            if var + "." not in body and var + ")" not in body and var not in body: continue
            k = (kind, nm, size, rot, off)
            if k not in S:
                if kind in ("u", "nu"): uv = aff(g, uv0, 1 / whole[0], 0, 0, 1 / whole[1], 0, 1 - 1 / whole[1])
                else: c, q = ((1, 0), (0, 1), (-1, 0), (0, -1))[rot]; uv = aff(g, uv0, c / size, -q / size, q / size, c / size, q / size + off[0], 1 - c / size - off[1])
                S[k] = g.tex(nm, dict(c="Color", m="Masks", u="LinearColor", n="Normal", nu="Normal")[kind], uv=uv, default=asset(nm))
                if kind in ("u", "nu"): import unreal as U_; S[k].set_editor_property("sampler_source", U_.SamplerSourceMode.SSM_CLAMP_WORLD_GROUP_SETTINGS)      # the last flags stick out over the end of the map: the shared wrap sampler ignores the texture's own clamp
            ins[var] = (S[k], "RGBA" if kind == "u" else "RGB")
        if "UVM" in B.ins: ins["UVM"] = g.hlsl("return float3(A.x,1-A.y,0);", 3, A=uv0)
        if "VC" in B.ins: v_ = g.n("VertexColor"); ins["VC"] = g.hlsl("float3 c=C.rgb; return float4(lerp(c/12.92, pow((c+0.055)/1.055, 2.4), step(0.04045, c)),A);", 4, C=v_, A=(v_, "A"))
        outs[ch] = g.hlsl(body, 3 if isinstance(v, tuple) else v.d, **ins)
    for ch, p in dict(base="BASE_COLOR", rough="ROUGHNESS", ao="AMBIENT_OCCLUSION", n="NORMAL", spec="SPECULAR").items():
        if ch in outs: g.out(outs[ch], p)
    g.done()
