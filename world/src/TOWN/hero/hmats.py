"""Materials of the hero shops, added to kit.MD.
Tiles from scans: bricks, bricksp (the same faces with old paint on them), mortar, limestone, cement.
Baked (class atlas): layered old paint on wood or iron. There the vertex colour Col is not a colour but R = wear, G = dirt, B = which board (shifts the scan), and UV are metres with u along the grain."""
from kit import *; import kit, bpy, uemat
IMG = {}; BAKED = {}; CLOTH = set()
def ph2(id, size, res="2k", **k): return lambda nm: uemat.tile(nm, id, res, size=size, **k)
MD["bricks"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "bricks_base.jpg", orm=TW + "bricks_orm.jpg", n=TW + "bricks_n.jpg"), size=1, var=.0)
MD["bricksp"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "bricksp_base.jpg", orm=TW + "bricks_orm.jpg", n=TW + "bricks_n.jpg"), size=1, var=.0)
MD["bricksq"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "bricksq_base.jpg", orm=TW + "bricks_orm.jpg", n=TW + "bricks_n.jpg"), size=1, var=.0)
MD["shopboard"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "shopboard_base.jpg", orm=TW + "print_orm.png"), size=1, var=.0, rough_add=.18)
MD["mortar"] = ph2("rough_concrete", .36, tint=(.69, .66, .73), var=.05, bump=.8); MD["cement"] = ph2("scuffed_cement", 1.6, tint=(1.22, 1.52, 2.15), var=.06); MD["limestone"] = ph2("concrete_wall_008", 1.9, tint=(1.12, 1.09, 1.04), var=.05)
import stonefix                                                              # light stone and granite: values and soft occlusion there, the same as in the game
def stone(k):
    v = stonefix.STONE[k]
    def make(nm):
        m = uemat.tile(nm, v["id"], v["res"], size=v["size"], tint=v["tint"], var=.05); t = json.loads(m["tile"]); t["orm"] = stonefix.orm(k); m["tile"] = json.dumps(t); return m
    return make
MD["ashlar"] = stone("ashlar"); MD["gran"] = stone("gran")
class N:
    """short hand for shader nodes"""
    def __init__(s, name, ue="atlas"):
        s.m = m = bpy.data.materials.new(name); m.use_nodes = True; s.t = m.node_tree; s.t.nodes.clear(); s.o = s.t.nodes.new("ShaderNodeOutputMaterial"); s.p = s.t.nodes.new("ShaderNodeBsdfPrincipled"); s.t.links.new(s.p.outputs[0], s.o.inputs[0]); m["ue"] = ue
    def n(s, k, **a): x = s.t.nodes.new("ShaderNode" + k); [setattr(x, q, v) for q, v in a.items()]; return x
    def put(s, i, v):
        if hasattr(v, "is_linked"): s.t.links.new(v, i)
        else: i.default_value = v if not (isinstance(v, tuple) and len(v) == 3 and i.type == "RGBA") else (*v, 1)
    def ma(s, op, a, b=0., c=0., clamp=False): x = s.n("Math", operation=op, use_clamp=clamp); [s.put(i, v) for i, v in zip(x.inputs, (a, b, c))]; return x.outputs[0]
    def mix(s, f, a, b, mode="MIX"): x = s.n("Mix", data_type="RGBA", blend_type=mode); I = [i for i in x.inputs if i.type == "RGBA"]; s.put(x.inputs[0], f); s.put(I[0], a); s.put(I[1], b); return next(q for q in x.outputs if q.type == "RGBA")
    def ss(s, x, a, b, lo=0., hi=1.): r = s.n("MapRange", interpolation_type="SMOOTHSTEP"); [s.put(i, v) for i, v in zip(r.inputs, (x, a, b, lo, hi))]; return r.outputs[0]
    def noise(s, v, scale, detail=4., rough=.55): x = s.n("TexNoise"); s.put(x.inputs["Vector"], v); x.inputs["Scale"].default_value = scale; x.inputs["Detail"].default_value = detail; x.inputs["Roughness"].default_value = rough; return x.outputs[0]
    def mapv(s, v, loc=(0, 0, 0), sc=(1, 1, 1)): x = s.n("Mapping"); s.put(x.inputs[0], v); s.put(x.inputs[1], loc); s.put(x.inputs[3], sc); return x.outputs[0]
    def img(s, f, v):
        x = s.n("TexImage"); x.image = bpy.data.images.load(f, check_existing=True); x.image.colorspace_settings.name = "Non-Color"; s.put(x.inputs[0], v); q = s.n("SeparateColor"); s.t.links.new(x.outputs[0], q.inputs[0]); return q.outputs
def paint(name, top, old=(.55, .52, .44), under="wood", gloss=.38, chalk=.25, keep=.10, dirt=1., foot_h=.32, hand=None, scan=False):
    """keep = where the paint starts to let go (bigger = more bare wood). Paint goes where water lies (upper faces, joints, the foot) and where hands go (hand = (x, z) in the object's own frame), not everywhere the same"""
    def make(nm):
        g = N(nm); at = g.n("Attribute"); at.attribute_name = "Col"; at.attribute_type = "GEOMETRY"; sp = g.n("SeparateColor"); g.t.links.new(at.outputs[0], sp.inputs[0]); wr, dt, bd = sp.outputs; q_ = g.n("SeparateXYZ"); g.put(q_.inputs[0], g.n("UVMap").outputs[0]); uv = g.n("CombineXYZ"); g.put(uv.inputs[0], q_.outputs[1]); g.put(uv.inputs[1], q_.outputs[0]); uv = uv.outputs[0]; ob = g.n("TexCoord").outputs["Object"]
        cv = g.n("CombineXYZ"); g.put(cv.inputs[0], g.ma("MULTIPLY", bd, 7.31)); g.put(cv.inputs[1], g.ma("MULTIPLY", bd, 3.77)); u1 = g.n("VectorMath", operation="ADD"); g.put(u1.inputs[0], uv); g.put(u1.inputs[1], cv.outputs[0]); u1 = u1.outputs[0]
        S = 1 / .762 if under == "wood" else 1 / 1.3; W = g.img(TW + ("wear_wood.png" if under == "wood" else "wear_metal.png"), g.mapv(u1, sc=(S, S, S))); W2 = g.img(TW + ("wear_wood.png" if under == "wood" else "wear_metal.png"), g.mapv(u1, loc=(.37, .61, 0), sc=(S * .53, S * .71, S)))
        be = g.n("Bevel", samples=6); be.inputs[0].default_value = .005; geo = g.n("NewGeometry"); dp = g.n("VectorMath", operation="DOT_PRODUCT"); g.put(dp.inputs[0], be.outputs[0]); g.put(dp.inputs[1], geo.outputs["Normal"]); edge = g.ss(g.ma("SUBTRACT", 1., dp.outputs["Value"]), .03, .30)
        ao = g.n("AmbientOcclusion", samples=12); ao.inputs["Distance"].default_value = .06; aoc = g.ss(ao.outputs["AO"], .30, .92, 1., 0.)
        big = g.noise(ob, 1.3, 3.); mid = g.noise(ob, 6., 4.); nz = g.n("SeparateXYZ"); g.put(nz.inputs[0], geo.outputs["Normal"]); up = g.ss(nz.outputs[2], .30, .85); wear = g.ma("ADD", g.ma("MULTIPLY", wr, .78), g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", edge, .22), g.ma("ADD", g.ma("MULTIPLY", up, .30), g.ma("MULTIPLY", aoc, .10))), g.ma("MULTIPLY", g.ma("SUBTRACT", mid, .5), .50)), clamp=True)
        sx = g.n("SeparateXYZ"); g.put(sx.inputs[0], ob); foot = g.ss(g.ma("ADD", sx.outputs[2], g.ma("MULTIPLY", g.ma("SUBTRACT", mid, .5), .35)), .02, foot_h, 1., 0.); wear = g.ma("ADD", wear, g.ma("MULTIPLY", foot, .55), clamp=True); 
        if hand: hx = g.ma("DIVIDE", g.ma("SUBTRACT", sx.outputs[0], hand[0]), .10); hz = g.ma("DIVIDE", g.ma("SUBTRACT", sx.outputs[2], hand[1]), .27); hd = g.ma("POWER", 2.718, g.ma("MULTIPLY", g.ma("ADD", g.ma("MULTIPLY", hx, hx), g.ma("MULTIPLY", hz, hz)), -1.)); wear = g.ma("ADD", wear, g.ma("MULTIPLY", hd, .62), clamp=True)
        thr = g.ma("ADD", keep - .055, g.ma("MULTIPLY", wear, .68)); f = g.ma("ADD", g.ma("MULTIPLY", W[0], .72), g.ma("MULTIPLY", W2[0], .28)); d = g.ma("SUBTRACT", f, thr); pt = g.ss(d, -.008, .008); rm = g.ss(g.noise(ob, 3.1, 3.), .42, .62); oldr = g.ss(d, g.ma("ADD", -.012, g.ma("MULTIPLY", rm, .015 if scan else .011)), g.ma("ADD", .012, g.ma("MULTIPLY", rm, .022 if scan else .016))); prim = g.ss(W[1], .46, .54) if under == "wood" else g.ss(mid, .55, .6)
        # colours: chalky, faded, brushed top coat; an older coat at the edge of every chip; primer; then wood or rust
        br = g.noise(g.mapv(u1, sc=(1.2, 210., 1.)), 1., 3., .6); t0 = np.array(top); fade = g.mix(g.ma("MULTIPLY", g.ss(big, .35, .75), chalk), tuple(t0), tuple(np.clip(t0 * .72 + .17, 0, 1))); fade = g.mix(g.ma("MULTIPLY", g.ss(br, .3, .75), .10), fade, tuple(t0 * .72)); fade = g.mix(g.ma("MULTIPLY", g.ma("SUBTRACT", bd, .5, 0), .16), fade, tuple(np.clip(t0 * 1.5 + .02, 0, 1)))
        if under == "wood": base = g.mix(g.ss(W[2], .30, .72), (.070, .062, .054), (.265, .240, .205)); base = g.mix(g.ma("MULTIPLY", g.ss(mid, .45, .75), .45), base, (.20, .145, .095))
        else: base = g.mix(g.ss(W[2], .25, .75), (.040, .018, .011), (.125, .052, .024))
        if scan and under == "wood":          # what lies bare is a photograph of old painted planks (Megascans wdvlbdds, 2 m wide): grey wood, rests of white lead, cracks along the grain
            cv2_ = g.n("CombineXYZ"); g.put(cv2_.inputs[0], q_.outputs[0]); g.put(cv2_.inputs[1], q_.outputs[1]); u3 = g.n("VectorMath", operation="ADD"); g.put(u3.inputs[0], cv2_.outputs[0]); g.put(u3.inputs[1], cv.outputs[0]); MSD = RT + "/assets/ms/painted_wooden_planks_wdvlbdds_2k/Painted_Wooden_Planks_wdvlbdds_2K_"
            def pic(k, col): x = g.n("TexImage"); x.image = bpy.data.images.load(MSD + k + ".jpg", check_existing=True); x.image.colorspace_settings.name = "sRGB" if col else "Non-Color"; g.put(x.inputs[0], g.mapv(u3.outputs[0], sc=(.5, .5, .5))); return x.outputs[0]
            sc_ = pic("BaseColor", True); lum = g.n("SeparateColor"); g.put(lum.inputs[0], sc_); lu = lum.outputs[1]; hgt = pic("Displacement", False); gy = g.n("RGBToBW"); g.put(gy.inputs[0], sc_); under_c = g.mix(1., g.mix(.62, sc_, gy.outputs[0]), (.345, .312, .276), "MULTIPLY"); fib = g.noise(g.mapv(u1, sc=(5., 330., 1.)), 1., 4., .68); under_c = g.mix(1., under_c, g.mix(g.ss(fib, .34, .66), (.46, .43, .40), (1.22, 1.20, 1.17)), "MULTIPLY"); under_c = g.mix(1., under_c, g.mix(g.ss(hgt, .62, .74), (.70, .68, .66), (1.12, 1.12, 1.12)), "MULTIPLY"); under_c = g.mix(g.ma("MULTIPLY", g.ss(hgt, .575, .640, 1., 0.), .70), under_c, (.045, .038, .032)); under_c = g.mix(g.ss(lu, .22, .44, 1., 0.), under_c, g.mix(1., base, (1.15, 1.05, .95), "MULTIPLY")); base = g.mix(g.ma("MULTIPLY", g.ss(big, .40, .62), .55), under_c, base); base = g.mix(g.ma("MULTIPLY", g.ss(d, -.22, -.02, 1., 0.), .45), base, g.mix(1., base, (.52, .47, .42), "MULTIPLY"))
            rim = g.ma("MULTIPLY", g.ma("MULTIPLY", g.ss(d, -.085, -.020), g.ma("SUBTRACT", 1., pt)), .62); base = g.mix(rim, base, g.mix(1., base, (.30, .27, .24), "MULTIPLY"))          # the paint is a millimetre thick and lifts: a thin shadow lies under its edge
            prim = g.ma("MULTIPLY", prim, .22); old_ = g.mix(.55, tuple(np.array(old) * .62), g.mix(1., sc_, tuple(np.array(old) * 1.25), "MULTIPLY"))
        else: hgt = None; old_ = tuple(np.array(old) * .62)          # a pale line all round every spot of rust looks drawn
        c = g.mix(g.ma("MULTIPLY", g.ma("MULTIPLY", prim, .75), g.ma("ADD", .12, g.ma("MULTIPLY", g.ss(d, -.10, -.015), .88))), base, (.50, .47, .41) if under == "wood" else (.23, .07, .035)); c = g.mix(pt, c, old_); c = g.mix(g.ma("MULTIPLY", pt, oldr), c, fade)
        drip = g.ss(g.noise(g.mapv(ob, sc=(26., 26., 1.1)), 1., 4., .6), .50, .74); grime = g.ma("MULTIPLY", g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", aoc, .62), g.ma("ADD", g.ma("MULTIPLY", dt, .60), g.ma("MULTIPLY", foot, .45))), g.ma("ADD", g.ma("MULTIPLY", hd if hand else 0., .35), g.ma("MULTIPLY", drip, .26))) if False else g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", aoc, .62), g.ma("ADD", g.ma("MULTIPLY", dt, .60), g.ma("ADD", g.ma("MULTIPLY", foot, .45), g.ma("MULTIPLY", hd, .30) if hand else 0.))), g.ma("ADD", g.ma("MULTIPLY", drip, .26), g.ma("MULTIPLY", g.ss(mid, .45, .8), .22))), dirt, clamp=True); c = g.mix(g.ma("MULTIPLY", grime, .80), c, (.048, .040, .031))
        # what the rain throws up from the pavement: a pale brown veil with a ragged upper edge and single spots above it
        zsp = g.ma("ADD", sx.outputs[2], g.ma("ADD", g.ma("MULTIPLY", g.ma("SUBTRACT", g.noise(g.mapv(ob, sc=(9., 9., 2.)), 1., 3.), .5), .34), g.ma("MULTIPLY", g.ma("SUBTRACT", big, .5), .20))); veil = g.ss(zsp, .03, .30, 1., 0.); spots = g.ma("MULTIPLY", g.ss(g.noise(ob, 190., 1.), .66, .72), g.ss(zsp, .10, .62, 1., 0.)); c = g.mix(g.ma("ADD", g.ma("MULTIPLY", veil, .42), g.ma("MULTIPLY", spots, .45), clamp=True), c, (.165, .140, .108))
        g.put(g.p.inputs["Base Color"], c); ro = g.ma("ADD", g.ma("MULTIPLY", pt, gloss - .82), .82); ro = g.ma("ADD", ro, g.ma("ADD", g.ma("MULTIPLY", grime, .30), g.ma("MULTIPLY", g.ma("SUBTRACT", big, .5), .30)), clamp=True); g.put(g.p.inputs["Roughness"], ro)
        h = g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", g.ss(d, -.011, .011), .00065), g.ma("MULTIPLY", W[2], .00022)), g.ma("ADD", g.ma("MULTIPLY", br, .00010), g.ma("MULTIPLY", g.noise(ob, 55., 2.), .00022))); h = g.ma("ADD", h, g.ma("MULTIPLY", hgt, g.ma("ADD", .00035, g.ma("MULTIPLY", g.ma("SUBTRACT", 1., pt), .0016)))) if hgt is not None else h; bp = g.n("Bump"); bp.inputs["Strength"].default_value = 1.; bp.inputs["Distance"].default_value = 1.; g.put(bp.inputs["Height"], h); g.put(g.p.inputs["Normal"], bp.outputs[0]); return g.m
    MD[name] = make; kit.GRAIN.add(name); BAKED[name] = top
def canvas(name, x0, w, y0=-.06, proj=.62, let=.40):
    """old striped awning duck: Col = colour of the stripe. Sun comes through it (class cloth). x0, w = left edge and width of the stripes: every second one is sewn to the next with a flat double seam, there two layers lie on each other.
    Water runs from the wall (y0) to the front bar and leaves its dirt there; the runs are scans (ambientCG Leaking003, 004)"""
    def make(nm):
        g = N(nm, "cloth"); g.t.nodes.remove(g.p); at = g.n("Attribute"); at.attribute_name = "Col"; at.attribute_type = "GEOMETRY"; ob = g.n("TexCoord").outputs["Object"]; q = g.n("SeparateXYZ"); g.put(q.inputs[0], ob); X, Y, Z = q.outputs; t = g.ma("DIVIDE", g.ma("SUBTRACT", y0, Y), proj)          # 0 at the wall, 1 at the front bar
        big = g.noise(ob, 1.7, 3.); mid = g.noise(ob, 7., 4.); fine = g.noise(ob, 60., 3.); a = g.noise(g.mapv(ob, sc=(900., 30., 30.)), 1., 2.); b = g.noise(g.mapv(ob, sc=(30., 760., 760.)), 1., 2.); weave = g.ma("ADD", g.ma("MULTIPLY", a, .5), g.ma("MULTIPLY", b, .5))
        def leak(id, sx, off, L): cv = g.n("CombineXYZ"); g.put(cv.inputs[0], g.ma("MULTIPLY_ADD", X, 1 / sx, off)); g.put(cv.inputs[1], g.ma("SUBTRACT", .995, g.ma("DIVIDE", g.ma("MULTIPLY", t, proj), L))); return g.img(f"{RT}/assets/acg/{id}/{id}_2K-JPG_Opacity.jpg", cv.outputs[0])[0]
        run = g.ma("MAXIMUM", g.ma("MULTIPLY", leak("Leaking003", 1.9, .13, 1.55), g.ss(big, .42, .66)), g.ma("MULTIPLY", leak("Leaking004", 2.6, .57, 1.35), g.ss(big, .60, .40)))
        hem = g.ma("MULTIPLY", g.ss(g.ma("ADD", t, g.ma("MULTIPLY", g.ma("SUBTRACT", mid, .5), .35)), .78, 1.02), g.ss(mid, .25, .6)); mould = g.ma("MULTIPLY", g.ss(g.noise(ob, 130., 2.), .60, .72), g.ss(big, .44, .62)); dirt = g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", run, .62), g.ma("MULTIPLY", hem, .55)), g.ma("ADD", g.ma("MULTIPLY", mould, .22), g.ma("MULTIPLY", g.ss(mid, .40, .80), .20)), clamp=True)
        k = g.ma("PINGPONG", g.ma("SUBTRACT", X, x0), w * 1.0); two = g.ma("LESS_THAN", g.ma("ABSOLUTE", g.ma("SUBTRACT", g.ma("FLOORED_MODULO", g.ma("ADD", g.ma("SUBTRACT", X, x0), .02), 2 * w), .026)), .008); st = g.ma("LESS_THAN", g.ma("ABSOLUTE", g.ma("SUBTRACT", g.ma("ABSOLUTE", g.ma("SUBTRACT", g.ma("FLOORED_MODULO", g.ma("ADD", g.ma("SUBTRACT", X, x0), .02), 2 * w), .026)), .0065)), .0009)
        c = g.mix(g.ma("MULTIPLY", g.ss(big, .30, .75), .30), at.outputs[0], g.mix(.45, at.outputs[0], (.42, .40, .34))); c = g.mix(g.ma("MULTIPLY", weave, .30), c, g.mix(1., c, (.55, .55, .55), "MULTIPLY")); c = g.mix(g.ma("MULTIPLY", dirt, .78), c, (.060, .052, .038)); c = g.mix(g.ma("MULTIPLY", st, .5), c, (.30, .28, .22))
        d_ = g.n("BsdfDiffuse"); tr = g.n("BsdfTranslucent"); mx = g.n("MixShader"); g.put(d_.inputs[0], c); g.put(tr.inputs[0], g.mix(1., c, (1.10, 1.02, .88), "MULTIPLY")); g.put(mx.inputs[0], g.ma("MULTIPLY", let, g.ma("MULTIPLY", g.ma("SUBTRACT", 1., g.ma("MULTIPLY", dirt, .55)), g.ma("SUBTRACT", 1., g.ma("MULTIPLY", two, .62)))))
        bp = g.n("Bump"); bp.inputs["Strength"].default_value = 1.; bp.inputs["Distance"].default_value = 1.; g.put(bp.inputs["Height"], g.ma("ADD", g.ma("ADD", g.ma("MULTIPLY", weave, .00022), g.ma("MULTIPLY", two, .0007)), g.ma("MULTIPLY", g.noise(g.mapv(ob, sc=(16., 3.5, 3.5)), 1., 3.), .0030))); [g.put(z.inputs["Normal"], bp.outputs[0]) for z in (d_, tr)]
        g.t.links.new(d_.outputs[0], mx.inputs[1]); g.t.links.new(tr.outputs[0], mx.inputs[2]); g.t.links.new(mx.outputs[0], g.o.inputs[0]); return g.m
    MD[name] = make; BAKED[name] = (.18, .18, .13); CLOTH.add(name)
def fixed(name, f):
    """use_col of uemat only fits tiles: baked materials are taken as they are"""
    pass
_m = kit.mat
def mat(k):
    if k in MS: return MS[k]
    if k in MD:
        m = MD[k]("TOWN_" + k); m["ue"] == "tile" and uemat.use_col(m); MS[k] = m; return m
    return _m(k)
kit.mat = mat
