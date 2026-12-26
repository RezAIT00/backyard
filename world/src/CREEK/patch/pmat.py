"""materials of the hero patch: the tile JSON for Unreal (masters M_CrkGround, M_CrkProp, M_CrkWater in unreal/tools/ue_crk.py) and the same thing as Cycles nodes, so that look development tells the truth"""
import bpy, json, ck, uemat
R = ck.R; PH = R + "/assets/ph/"; ACG = R + "/assets/acg/"
from pnum import GROUND, LITTER2
def maps(id):
    if id.startswith("ms_"): d = R + "/assets/ms/_made/CREEK/" + id[3:]; return d + "_b.jpg", d + "_n.png", d + "_orm.png", None      # Megascans, in the game only
    if id.startswith("Moss"): d = f"{ACG}{id}/{id}_2K-JPG_"; return d + "Color.jpg", d + "NormalDX.jpg", R + f"/assets/creek/crk_moss{int(id[-1])}_orm.png", None
    f = uemat.ph(id); return f["base"], f["n"], f["orm"], None
class K:
    """small node helper"""
    def __init__(s, m): m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.L = s.t.links; s.geo = s.n("NewGeometry"); s.P = s.geo.outputs["Position"]; s.o = s.n("OutputMaterial")
    def n(s, typ, **k):
        n = s.t.nodes.new("ShaderNode" + typ); [setattr(n, a, v) for a, v in k.items()]; return n
    def put(s, v, i):
        if hasattr(v, "is_linked"): s.L.new(v, i)
        else: i.default_value = v if not isinstance(v, (tuple, list)) or len(v) != 3 or i.type != "RGBA" else (*v, 1)
    def m(s, op, a, b=0., c=None, clamp=False):
        n = s.n("Math", operation=op, use_clamp=clamp); s.put(a, n.inputs[0]); s.put(b, n.inputs[1]); c is None or s.put(c, n.inputs[2]); return n.outputs[0]
    def ss(s, a, b, x): n = s.n("MapRange", interpolation_type="SMOOTHSTEP"); s.put(x, n.inputs[0]); s.put(a, n.inputs[1]); s.put(b, n.inputs[2]); return n.outputs[0]
    def mix(s, a, b, f=1., mode="MIX"):
        x = s.n("Mix", data_type="RGBA", blend_type=mode); q = [i for i in x.inputs if i.type == "RGBA"]; s.put(f, x.inputs[0]); s.put(a, q[0]); s.put(b, q[1]); return next(o for o in x.outputs if o.type == "RGBA")
    def fmix(s, a, b, f): n = s.n("Mix", data_type="FLOAT"); s.put(f, n.inputs[0]); s.put(a, n.inputs[2]); s.put(b, n.inputs[3]); return n.outputs[0]
    def scale(s, c, k): v = s.n("VectorMath", operation="SCALE"); s.put(c, v.inputs[0]); s.put(k, v.inputs["Scale"]); return v.outputs[0]
    def img(s, f, vec, cs="sRGB", box=False):
        i = s.n("TexImage"); i.image = bpy.data.images.load(f, check_existing=True); i.image.colorspace_settings.name = cs
        if box: i.projection = "BOX"; i.projection_blend = .25
        s.put(vec, i.inputs[0]); return i.outputs[0]
    def sep(s, c): n = s.n("SeparateColor"); s.put(c, n.inputs[0]); return n.outputs
    def world(s, size, rot=0., off=(0, 0, 0)): m = s.n("Mapping"); s.put(s.P, m.inputs[0]); m.inputs["Scale"].default_value = (1 / size,) * 3; m.inputs["Rotation"].default_value = (0, 0, rot); m.inputs["Location"].default_value = off; return m.outputs[0]
    def noise(s, size, ch=0, vec=None):
        """seamless noise picture shared with Unreal, bumps about `size` metres wide"""
        i = s.n("TexImage", projection="BOX" if vec is None else "FLAT", projection_blend=.3 if vec is None else 0.); i.image = bpy.data.images.load(R + "/assets/creek/crk_noise.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; q = s.n("VectorMath", operation="SCALE"); s.put(vec or s.P, q.inputs[0]); q.inputs["Scale"].default_value = 1 / (8 * size); s.put(q.outputs[0], i.inputs[0]); return s.sep(i.outputs[0])[ch]
    def nor(s, c, k=1.):
        q = s.sep(c); j = s.n("CombineColor"); s.put(q[0], j.inputs[0]); s.put(s.m("SUBTRACT", 1., q[1]), j.inputs[1]); s.put(q[2], j.inputs[2]); n = s.n("NormalMap"); s.put(j.outputs[0], n.inputs[1]); s.put(k, n.inputs[0]); return n.outputs[0]
    def hw(s):
        """metres above the water surface nearby"""
        x = s.n("SeparateXYZ"); s.put(s.P, x.inputs[0]); c = s.n("CombineXYZ"); s.put(s.m("MULTIPLY_ADD", x.outputs[0], 1 / 300, 310 / 300), c.inputs[0]); s.put(s.m("MULTIPLY_ADD", x.outputs[1], 1 / 610, 1 - 200 / 610), c.inputs[1]); i = s.n("TexImage", extension="EXTEND"); i.image = bpy.data.images.load(R + "/assets/creek/h_water.png", check_existing=True); i.image.colorspace_settings.name = "Non-Color"; s.put(c.outputs[0], i.inputs[0]); w = s.m("MULTIPLY_ADD", i.outputs[0], 10., -10.); return s.m("SUBTRACT", x.outputs[2], w)
    def out(s, base, rough, normal=None, spec=.35, trans=None):
        p = s.n("BsdfPrincipled"); s.put(base, p.inputs["Base Color"]); s.put(rough, p.inputs["Roughness"]); s.put(spec, p.inputs["Specular IOR Level"]); normal is None or s.put(normal, p.inputs["Normal"]); s.L.new(p.outputs[0], s.o.inputs[0]); return p
    def wet(s, h, n1):
        """dry 0 .. soaked 1 near the water line, 1 under water"""
        e = s.m("MULTIPLY_ADD", n1, .11, .02); return s.m("SUBTRACT", 1., s.ss(s.m("MULTIPLY", e, .45), e, h))
def ground(name):
    m = ck.own(uemat.tile(name, "dry_decay_leaves", size=2.), "M_CrkGround"); k = K(m); at = k.n("Attribute", attribute_name="Col"); w = k.sep(at.outputs[0]); uv = k.n("UVMap"); u = k.n("SeparateXYZ"); k.put(uv.outputs[0], u.inputs[0]); W = dict(path=w[0], mud=w[1], gravel=w[2], moss=u.outputs[0]); n1, n2 = k.noise(.9), k.noise(.14, 1); h = k.hw(); C = N = O = Rg = None
    for i, (a, (id, size, tint)) in enumerate(GROUND.items()):
        b, n, o, rg = maps(id); v = k.world(size, i * .9 + .2, (i * .37, i * .21, 0)); c = k.mix(k.img(b, v, box=True), tint, 1., "MULTIPLY"); nn = k.img(n, v, "Non-Color", True); q = k.sep(k.img(o, v, "Non-Color", True)); ao = q[0]; ro = q[1] if rg is None else k.sep(k.img(rg, v, "Non-Color", True))[0]
        if a == "litter":                                    # second leaf layer, other scale and turn, so that no repeat shows
            id2, size2, tint2 = LITTER2; b, n, _, _ = maps(id2); v2 = k.world(size2, 2.1, (.3, .7, 0)); f = k.ss(.45, .55, k.noise(.55, 2)); c = k.mix(c, k.mix(k.img(b, v2, box=True), tint2, 1., "MULTIPLY"), f); nn = k.mix(nn, k.img(n, v2, "Non-Color", True), f); C, N, O, Rg = c, nn, ao, ro; continue
        g = k.m("ADD", k.m("MULTIPLY_ADD", W[a], 1.7, -.52), k.m("ADD", k.m("MULTIPLY", k.m("SUBTRACT", ao, .6), .45), k.m("MULTIPLY", k.m("SUBTRACT", n2, .5), 2.0))); f = k.m("MULTIPLY", k.ss(.16, .44, g), k.m("GREATER_THAN", W[a], .01)); C, N, O, Rg = k.mix(C, c, f), k.mix(N, nn, f), k.fmix(O, ao, f), k.fmix(Rg, ro, f)
    we = k.wet(h, n1); C = k.scale(C, k.m("MULTIPLY_ADD", n1, 1.1, .45)); C = k.scale(C, k.fmix(1., .46, we)); C = k.mix(C, k.mix(C, (.97, .95, .84), 1., "MULTIPLY"), k.ss(0., -.10, h)); C = k.scale(C, k.m("MULTIPLY_ADD", O, .5, .5)); k.out(C, k.fmix(Rg, k.m("MULTIPLY_ADD", Rg, .40, .06), we), k.nor(N, 1.1), k.fmix(.28, .5, we)); return m
def dress(m, moss=.5, tint=(1, 1, 1), desat=0., vary=.5, wet=.5, bump=1., mosscol=1., grain=0.):
    """tile material (scan or texture) -> look of M_CrkProp: colour differs from piece to piece, moss on top, wet line"""
    j = json.loads(m["tile"]); size = 1 / j.get("tile", 1); ck.own(m, "M_CrkProp", num=dict(moss=moss, desat=desat, vary=vary, wet_dark=wet, metal=0, grain=grain), vec=dict(tint=[*tint, 1])); k = K(m); uv = k.n("UVMap"); mp = k.n("Mapping"); k.put(uv.outputs[0], mp.inputs[0]); mp.inputs["Scale"].default_value = (1 / size,) * 3; v = mp.outputs[0]; j = json.loads(m["tile"])
    at = k.n("Attribute", attribute_name="Col"); rnd = k.n("ObjectInfo").outputs["Random"]; n1, n2 = k.noise(.45), k.noise(.035, 1); h = k.hw(); b = k.img(j["base"], v); q = k.sep(k.img(j["orm"], v, "Non-Color")) if j.get("orm") else None; hs = k.n("HueSaturation"); k.put(1 - desat, hs.inputs["Saturation"]); k.put(b, hs.inputs["Color"]); c = k.mix(hs.outputs[0], tint, 1., "MULTIPLY"); r2 = k.m("FRACT", k.m("MULTIPLY", rnd, 17.31)); r3 = k.m("FRACT", k.m("MULTIPLY", rnd, 5.77))
    ramp = k.n("ValToRGB"); e = ramp.color_ramp; e.interpolation = "LINEAR"; pal = [(0, (1.0, .87, .71)), (.22, (.92, .84, .70)), (.45, (.74, .76, .74)), (.65, (1.18, 1.02, .80)), (.85, (.62, .58, .52)), (1, (1.02, .82, .67))]
    while len(e.elements) < len(pal): e.elements.new(.5)
    for el, (p, cc) in zip(e.elements, pal): el.position = p; el.color = (*cc, 1)
    k.put(r2, ramp.inputs[0]); c = k.mix(c, k.mix(c, ramp.outputs[0], 1., "MULTIPLY"), vary); c = k.scale(c, k.m("MULTIPLY_ADD", r3, .5 * vary, 1 - .25 * vary)); c = k.mix(c, at.outputs[0], 1., "MULTIPLY")
    nz = k.n("SeparateXYZ"); k.put(k.geo.outputs["Normal"], nz.inputs[0]); near = k.m("SUBTRACT", 1.45, k.ss(.3, 1.6, h)); a = k.m("ADD", k.m("ADD", nz.outputs[2], k.m("MULTIPLY", k.m("SUBTRACT", n1, .5), 4.2)), k.m("MULTIPLY", k.m("SUBTRACT", n2, .5), 2.4)); lev = k.m("MULTIPLY", k.m("MULTIPLY", near, moss), k.m("MULTIPLY_ADD", rnd, 1.3, .25)); mo = k.m("MULTIPLY", k.ss(k.m("MULTIPLY_ADD", lev, -2., 2.10), k.m("MULTIPLY_ADD", lev, -2., 2.55), a), k.ss(.03, .13, h), clamp=True) if moss > 0 else 0.
    if moss > 0:
        d = f"{ACG}Moss002/Moss002_2K-JPG_"; mv = k.world(.55); mc = k.mix(k.mix(k.img(d + "Color.jpg", mv, box=True), (.76 * mosscol, .50 * mosscol, 1.3), 1., "MULTIPLY"), (.080, .066, .026), k.ss(.50, .70, k.noise(.12, 2))); c = k.mix(c, mc, mo)
    we = k.m("MULTIPLY", k.wet(h, n1), k.m("SUBTRACT", 1., k.m("MULTIPLY", mo, .5))) if moss > 0 else k.wet(h, n1); c = k.scale(c, k.fmix(1., wet, we)); c = k.mix(c, k.mix(c, (1., .93, .66), 1., "MULTIPLY"), k.ss(0., -.10, h)); ro = q[1] if q else .7; ro = k.fmix(ro, k.m("MULTIPLY_ADD", ro, .35, .05), we); ro = k.fmix(ro, .95, mo) if moss > 0 else ro; no = k.nor(k.img(j["n"], v, "Non-Color"), bump) if j.get("n") else None
    if moss > 0:
        bp = k.n("Bump"); bp.inputs["Distance"].default_value = .006; k.put(mo, bp.inputs["Strength"]); k.put(k.noise(.007, 1), bp.inputs["Height"]); no is None or k.put(no, bp.inputs["Normal"]); no = bp.outputs[0]
    k.out(c, ro, no, .4 if moss <= 0 else k.fmix(k.fmix(.35, .5, we), .15, mo)); return m
def prop(name, id=None, size=2., files=None, **o): return dress(uemat.tile(name, id, size=size, metal=0, files=files), **o)
def scan(key, id, only, name=None, tris=0, **o):
    """meshes of one Poly Haven object at real size on our prop material"""
    if "stone" in (name or ""): o.setdefault("grain", .5)      # speckles of 2 to 12 mm: from half a metre the pictures are too smooth
    ck.bring.M[key] = ("ph", id, 0, "r", dict(only=only, **(dict(tris=tris) if tris else {}))); ms = ck.bring.get(key)
    for me in ms:
        for m in me.materials:
            if m and m.get("ue") == "tile" and not m.get("crk"): dress(m, **o); m["crk"] = 1; m.name = (name or "CREEKP_" + id)
    return ms
def msrock(k, part=None, name="CREEKP_stone_ms", **o):
    """Megascans rock (ms_conv.py, ms_pics.py) at real size. part = numbers of the loose pieces to take, None = all. Licence: stays inside the game, never into a public place"""
    import numpy as np; o.setdefault("grain", .4); Z = np.load(R + "/assets/ms/_made/CREEK/rocks.npz"); P_, T_, U_, N_ = (Z[f"{k}|{q}"] for q in "PTUN"); O_ = R + "/assets/ms/_made/CREEK/" + k
    if part is not None: l = pieces(P_, T_); m = np.isin(l, part); T_, U_ = T_[m], U_[m]; u, inv = np.unique(T_, return_inverse=True); P_, T_ = P_[u], inv.reshape(-1, 3)
    P_ = P_ - [(P_[:, 0].min() + P_[:, 0].max()) / 2, (P_[:, 1].min() + P_[:, 1].max()) / 2, P_[:, 2].min()]; m = prop(name + "_" + k, files=dict(base=O_ + "_b.jpg", orm=O_ + "_orm.png", n=O_ + "_n.png"), size=1, **o); return ck.mesh(f"ckp_ms_{k}_{'' if part is None else part[0]}", P_, T_, uv=U_.reshape(-1, 2), mats=[m])
def pieces(P_, T_):
    """number of the loose piece every triangle belongs to, biggest first (points at the same place count as one)"""
    import numpy as np; _, w = np.unique(np.round(P_, 4), axis=0, return_inverse=True); w = w.ravel(); t = w[T_]; l = np.arange(w.max() + 1)
    while True:
        m = l[t].min(1); n = l.copy(); [np.minimum.at(n, t[:, i], m) for i in range(3)]; n = n[n]
        if (n == l).all(): break
        l = n
    q = l[t[:, 0]]; u, inv, c = np.unique(q, return_inverse=True, return_counts=True); r = np.empty(len(u), int); r[np.argsort(-c)] = np.arange(len(u)); return r[inv.ravel()]
def water(name="CREEKP_water"):
    m = uemat.glass(name); m["own"] = json.dumps(dict(parent="/Game/CREEK/M_CrkWater")); k = K(m); at = k.sep(k.n("Attribute", attribute_name="Col").outputs[0]); uv = k.n("UVMap").outputs[0]; fo, sp, ch = at[0], at[1], at[2]
    def flow(size, sx, sy): q = k.n("Mapping"); k.put(uv, q.inputs[0]); q.inputs["Scale"].default_value = (sx / size, sy / size, 1); return q.outputs[0]
    b = k.n("Bump"); b.inputs["Distance"].default_value = .02; hh = k.m("ADD", k.m("MULTIPLY", k.noise(1., 0, flow(.22, .55, 1.)), k.m("MULTIPLY_ADD", sp, .9, .05)), k.m("MULTIPLY", k.noise(1., 1, flow(.05, .6, 1.)), k.m("MULTIPLY", sp, .30))); k.put(hh, b.inputs["Height"]); b.inputs["Strength"].default_value = .55
    g = k.n("BsdfGlass"); g.inputs["IOR"].default_value = 1.33; g.inputs["Roughness"].default_value = .015; k.put(b.outputs[0], g.inputs["Normal"]); tr = k.n("BsdfTransparent"); tr.inputs[0].default_value = (.93, .95, .95, 1); lp = k.n("LightPath"); sh = k.n("MixShader"); k.put(k.m("MAXIMUM", lp.outputs["Is Shadow Ray"], lp.outputs["Is Diffuse Ray"]), sh.inputs[0]); k.L.new(g.outputs[0], sh.inputs[1]); k.L.new(tr.outputs[0], sh.inputs[2])
    d = k.n("BsdfDiffuse"); d.inputs[0].default_value = (.66, .68, .66, 1); st = k.m("ADD", k.m("MULTIPLY", k.noise(1., 2, flow(.030, .07, 1.)), .55), k.m("ADD", k.m("MULTIPLY", k.noise(1., 0, flow(.12, .30, 1.)), .30), k.m("MULTIPLY", k.noise(1., 1, flow(.009, .15, 1.)), .15))); so = k.m("ADD", k.m("MULTIPLY", k.noise(1., 1, flow(.040, .8, 1.)), .45), k.m("ADD", k.m("MULTIPLY", k.noise(1., 0, flow(.013, 1., 1.)), .30), k.m("MULTIPLY", k.noise(1., 2, flow(.15, .8, 1.)), .25))); st = k.fmix(st, so, ch); T_ = k.m("MULTIPLY_ADD", fo, -.46, .84); ff = k.m("MULTIPLY", k.m("MULTIPLY", k.ss(T_, k.m("ADD", T_, .30), st), k.ss(.02, .12, fo)), .90, clamp=True); s2 = k.n("MixShader"); k.put(ff, s2.inputs[0]); k.L.new(sh.outputs[0], s2.inputs[1]); k.L.new(d.outputs[0], s2.inputs[2]); k.L.new(s2.outputs[0], k.o.inputs[0]); v = k.n("VolumeAbsorption"); v.inputs["Color"].default_value = (.80, .66, .30, 1); v.inputs["Density"].default_value = 2.2; k.L.new(v.outputs[0], k.o.inputs[1]); return m
