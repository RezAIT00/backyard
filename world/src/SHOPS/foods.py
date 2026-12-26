"""Food photographs for my packaging: modelled food, studio light, Cycles, on nothing (transparent).  bl.sh - ../../world/src/SHOPS/foods.py [names]  -> tex/food/NAME.png"""
import bpy, sys, os, math, random, time; sys.path.insert(0, r"C:/Backyard/world/src/SHOPS"); import numpy as np, bring; from mathutils import Vector, Matrix, Euler, noise
O = bring.ROOT + "/world/src/SHOPS/tex/food/"; os.makedirs(O, exist_ok=True); sc = bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; COL = sc.collection; R = random.Random(5); PX = int(os.environ.get("PX", 768))
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); bg.inputs[0].default_value = (.95, .97, 1, 1); bg.inputs[1].default_value = .55
def area(p, e, s, c=(1, 1, 1)): l = bpy.data.lights.new("a", "AREA"); l.energy = e; l.size = s; l.color = c; o = bpy.data.objects.new("a", l); COL.objects.link(o); o.location = p; o.rotation_euler = (-Vector(p)).to_track_quat("-Z", "Y").to_euler()
area((-.5, .55, .7), 9, .35, (1, .97, .92)); area((.7, -.2, .5), 3, .5); area((0, -.6, .35), 1.2, .6)
cam = bpy.data.objects.new("c", bpy.data.cameras.new("c")); COL.objects.link(cam); sc.camera = cam; cam.data.clip_start = .001; cam.data.lens = 85; sc.render.film_transparent = True; sc.view_settings.view_transform = "Standard"; sc.view_settings.look = "None"; sc.view_settings.exposure = float(os.environ.get("EV", .25))
KEEP = set(bpy.data.objects); MT = {}
def mat(c1, c2=None, rough=.35, sss=.0, scale=60, coat=0., bump=0., bscale=300, trans=0., metal=0., spread=.5, per=.25):
    """two colours mixed by noise, every piece a little different"""
    k = (c1, c2, rough, sss, scale, coat, bump, bscale, trans, metal, spread, per)
    if k in MT: return MT[k]
    m = bpy.data.materials.new("m"); m.use_nodes = True; t = m.node_tree; p = next(n for n in t.nodes if n.type == "BSDF_PRINCIPLED"); N, L = t.nodes, t.links; g = N.new("ShaderNodeTexCoord"); oi = N.new("ShaderNodeObjectInfo"); n = N.new("ShaderNodeTexNoise"); n.noise_dimensions = "4D"; n.inputs["Scale"].default_value = scale; n.inputs["Detail"].default_value = 5; L.new(g.outputs["Object"], n.inputs["Vector"]); ml = N.new("ShaderNodeMath"); ml.operation = "MULTIPLY"; ml.inputs[1].default_value = 50; L.new(oi.outputs["Random"], ml.inputs[0]); L.new(ml.outputs[0], n.inputs["W"])
    r = N.new("ShaderNodeValToRGB"); r.color_ramp.elements[0].position = .5 - spread / 2; r.color_ramp.elements[1].position = .5 + spread / 2; r.color_ramp.elements[0].color = (*c1, 1); r.color_ramp.elements[1].color = (*(c2 or c1), 1); L.new(n.outputs["Fac" if "Fac" in n.outputs else 0], r.inputs[0]); h = N.new("ShaderNodeHueSaturation"); mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 1 - per; mr.inputs["To Max"].default_value = 1 + per; L.new(oi.outputs["Random"], mr.inputs[0]); L.new(mr.outputs[0], h.inputs["Value"]); L.new(r.outputs[0], h.inputs["Color"]); L.new(h.outputs[0], p.inputs["Base Color"])
    p.inputs["Roughness"].default_value = rough; p.inputs["Coat Weight"].default_value = coat; p.inputs["Coat Roughness"].default_value = .08; p.inputs["Transmission Weight"].default_value = trans; p.inputs["Metallic"].default_value = metal; p.inputs["IOR"].default_value = 1.4
    if sss: p.inputs["Subsurface Weight"].default_value = sss; p.inputs["Subsurface Radius"].default_value = (.004, .002, .001); p.inputs["Subsurface Scale"].default_value = 1.
    if bump: b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = bump; b.inputs["Distance"].default_value = .001; q = N.new("ShaderNodeTexNoise"); q.inputs["Scale"].default_value = bscale; q.inputs["Detail"].default_value = 6; L.new(g.outputs["Object"], q.inputs["Vector"]); L.new(q.outputs[0], b.inputs["Height"]); L.new(b.outputs[0], p.inputs["Normal"])
    MT[k] = m; return m
def grid(fn, nu, nv, m, cu=False, cv=False, thick=0., sub=0):
    P = [fn(i / (nu if cu else nu - 1), j / (nv if cv else nv - 1)) for j in range(nv) for i in range(nu)]; f = [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) % nv * nu + (i + 1) % nu, (j + 1) % nv * nu + i) for j in range(nv if cv else nv - 1) for i in range(nu if cu else nu - 1)]; me = bpy.data.meshes.new("g"); me.from_pydata([tuple(p) for p in P], [], f); me.materials.append(m); me.shade_smooth(); return (me, thick, sub)
def ob(me, X=None):
    me, th, sub = me if isinstance(me, tuple) else (me, 0, 0); o = bpy.data.objects.new("o", me); COL.objects.link(o); o.matrix_world = X or Matrix()
    if th: s = o.modifiers.new("s", "SOLIDIFY"); s.thickness = th; s.offset = 0
    if sub: s = o.modifiers.new("u", "SUBSURF"); s.levels = s.render_levels = sub
    return o
def blob(a, b, c, m, bend=0., n=0., ns=60., res=20, seed=0, flat=0.):
    """ellipsoid, bent like a bean, bumpy like a puff"""
    def f(u, v):
        t, q = u * 2 * math.pi, (v - .5) * math.pi * .998; d = Vector((math.cos(q) * math.cos(t), math.cos(q) * math.sin(t), math.sin(q))); k = 1 + n * noise.noise(d * ns * .02 + Vector((seed * 3.1, 0, 0))) + n * .5 * noise.noise(d * ns * .05 + Vector((seed * 7.7, 5, 0))); x, y, z = d.x * a * k, d.y * b * k, d.z * c * k; return (x, y + bend * x * x / a, max(z, -c * (1 - flat)) if flat else z)
    return grid(f, res, res // 2 + 1, m, cu=True)
def lathe(P, m, n=72): return grid(lambda u, v: (lambda r, z: (r * math.cos(u * 2 * math.pi), r * math.sin(u * 2 * math.pi), z))(*[np.interp(v * (len(P) - 1), range(len(P)), [p[i] for p in P]) for i in (0, 1)]), n, (len(P) - 1) * 6 + 1, m, cu=True)
CER = lambda: mat((.86, .86, .84), None, .12, per=0, coat=.5)
def bowl(r=.075, h=.05, m=None): ob(lathe([(r * .45, 0), (r * .46, .004), (r * .75, h * .35), (r * .95, h * .75), (r, h), (r * 1.012, h + .001), (r * 1.0, h - .002), (r * .93, h * .74), (r * .72, h * .38), (r * .4, .008), (0, .007)], m or CER()))
def dome(r, h0, h1): return lambda x, y: h0 + (h1 - h0) * max(0, 1 - (x * x + y * y) / (r * r)) ** .8
def scatter(ms, r, z, size, n=2, tilt=25, sc_=(.9, 1.1), lay=2, back=1.):
    """pieces lying on a height function, closest packing by dart throwing, several layers"""
    for l in range(lay):
        P = []; k = 0
        while k < 9000 and len(P) < 900:
            k += 1; a = R.uniform(0, 2 * math.pi); q = r * (1 - .10 * (lay - 1 - l)) * math.sqrt(R.random()); x, y = q * math.cos(a), q * math.sin(a); s = size * (.80 if l else .9)
            if all((x - u) ** 2 + (y - v) ** 2 > s * s for u, v in P): P.append((x, y))
        for x, y in P:
            e = .001; g = Vector((-(z(x + e, y) - z(x - e, y)) / (2 * e), -(z(x, y + e) - z(x, y - e)) / (2 * e), 1)).normalized(); X = Matrix.Translation((x, y, z(x, y) - (lay - 1 - l) * size * (.45 if r > .0735 or z(0, 0) < .035 else .30) + R.uniform(0, .25) * size)) @ g.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Euler((math.radians(R.gauss(0, tilt)), math.radians(R.gauss(0, tilt)), R.uniform(0, 6.3))).to_matrix().to_4x4() @ Matrix.Scale(R.uniform(*sc_), 4); ob(R.choice(ms), X)
def liquid(r, z, m): ob(grid(lambda u, v: (r * v * math.cos(u * 6.2832), r * v * math.sin(u * 6.2832), z + .0012 * v ** 14), 64, 24, m, cu=True))
def tube(P, r, m, n=10, cap=True):
    c = bpy.data.curves.new("t", "CURVE"); c.dimensions = "3D"; s = c.splines.new("NURBS"); s.points.add(len(P) - 1); [setattr(s.points[i], "co", (*p, 1)) for i, p in enumerate(P)]; s.use_endpoint_u = True; s.order_u = 4; c.bevel_depth = r; c.bevel_resolution = 4; c.use_fill_caps = cap; c.materials.append(m); o = bpy.data.objects.new("t", c); COL.objects.link(o); return o
def shoot(name, r=.09, el=38, z=.03, az=-90, lens=85):
    d = Vector((math.cos(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(az)) * math.cos(math.radians(el)), math.sin(math.radians(el)))); cam.data.lens = lens; cam.location = Vector((0, 0, z)) + d * r * 2 * lens / 36 * 1.08; cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); t = time.time(); bring.render(O + name + ".png", PX, PX, 96); print("BY food", name, round(time.time() - t, 1)); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in KEEP]
def scan(k, X, s=1.): [ob(me, X @ Matrix.Scale(s, 4)) for me in bring.get(k)]
T = lambda x, y, z, rx=0, ry=0, rz=0: Matrix.Translation((x, y, z)) @ Euler([math.radians(a) for a in (rx, ry, rz)]).to_matrix().to_4x4()
def beans(c1, c2, a=.0085, b=.0052, c=.0045, bend=.28, rough=.16, name=None, spread=.5): bowl(); m = mat(c1, c2, rough, sss=.12, scale=40, coat=.35, spread=spread, per=.18); scatter([blob(a, b, c, m, bend, .05, seed=i) for i in range(4)], .068, dome(.07, .040, .058), a * 1.55, lay=3)
def flake(m, s, seed, bend=.35): return grid(lambda u, v: (lambda t, q: (lambda k: (q * k * math.cos(t), q * k * math.sin(t) * .8, bend * (q * q) / s * .6 + s * .16 * noise.noise(Vector((q * math.cos(t) / s * 1.6 + seed * 9, q * math.sin(t) / s * 1.6, seed)))))(1 + .28 * noise.noise(Vector((math.cos(t) * 1.3 + seed * 5, math.sin(t) * 1.3, 0)))))(u * 6.2832, v * s), 28, 8, m, cu=True, thick=.0009)
def ring(m, a, b, seed): return grid(lambda u, v: (lambda t, q, n: ((a + (b + n) * math.cos(q)) * math.cos(t), (a + (b + n) * math.cos(q)) * math.sin(t), (b + n) * 1. * math.sin(q)))(u * 6.2832, v * 6.2832, .0004 * noise.noise(Vector((math.cos(u * 6.2832) * 3 + seed * 9, math.sin(u * 6.2832) * 3, v * 3)))), 30, 12, m, cu=True, cv=True)
MILK = lambda: mat((.92, .91, .87), None, .08, sss=.4, per=0, coat=.3); BASIL = lambda: mat((.03, .16, .02), (.07, .28, .04), .35, scale=30, bump=.4, bscale=80)
def leaf(x, y, z, s=.022, rz=0): ob(grid(lambda u, v: ((u - .5) * 2 * s * .62 * math.sin(math.pi * min(1, v * .96 + .02)) ** .75, (v - .5) * 2 * s, s * .5 * abs(u - .5) + s * .22 * math.sin(v * 3) + .0008 * math.sin(v * 30) * abs(u - .5)), 14, 20, BASIL(), thick=.0005), T(x, y, z, 8, 0, rz))
def F_kidney(): beans((.16, .012, .008), (.26, .03, .018))
def F_black(): beans((.006, .005, .007), (.02, .014, .016), .0065, .0045, .004, .15)
def F_pinto(): beans((.50, .27, .16), (.16, .06, .035), spread=.22)
def F_white(): beans((.78, .70, .55), (.86, .80, .66), .008, .0052, .0046)
def F_chick(): beans((.72, .47, .20), (.80, .58, .29), .0056, .0052, .0052, 0., .3)
def F_peas(): beans((.10, .28, .03), (.17, .38, .05), .0046, .0046, .0045, 0., .2)
def F_corn(): beans((.88, .50, .04), (.92, .62, .09), .0052, .0042, .0036, 0., .2)
def F_lentil(): beans((.20, .13, .06), (.30, .20, .09), .0034, .0034, .0016, 0., .4)
def F_mixed():
    bowl(); a = [blob(.0046, .0046, .0045, mat((.10, .28, .03), (.17, .38, .05), .2, sss=.1, coat=.3)), blob(.0052, .0042, .0036, mat((.88, .50, .04), (.92, .62, .09), .2, sss=.1, coat=.3)), blob(.0055, .005, .005, mat((.88, .22, .02), (.92, .30, .04), .25, sss=.1, coat=.3), 0, .0, flat=.2), grid(lambda u, v: (v * .016 - .008, .003 * math.cos(u * 6.2832), .003 * math.sin(u * 6.2832)), 12, 6, mat((.09, .24, .04), (.14, .33, .06), .25, coat=.3), cu=True)]; scatter(a, .068, dome(.07, .040, .058), .0085, lay=3)
def F_rice(): bowl(); scatter([blob(.0042, .0011, .0011, mat((.88, .86, .78), (.93, .92, .87), .3, sss=.3), .0, res=10) for _ in range(2)], .068, dome(.07, .040, .062), .0037, lay=3, tilt=35)
def cereal(ms, size, berry=1, lay=2):
    bowl(.08, .052); liquid(.0755, .040, MILK()); scatter(ms, .064, dome(.072, .041, .056), size, lay=lay, tilt=30)
    if berry:
        for x, y, a in ((.022, -.028, 20), (-.012, -.038, 120), (.004, -.012, 250)): scan("strawberry", T(x, y, .056, R.uniform(-60, 60), 70, a), .62)
def F_flakes(): m = mat((.62, .27, .05), (.82, .47, .13), .5, sss=.1, scale=90, bump=.5, bscale=500, per=.2); cereal([flake(m, .0125, i) for i in range(6)], .0145, lay=3)
def F_rings(): m = mat((.66, .36, .12), (.78, .50, .20), .6, scale=200, bump=.8, bscale=900); cereal([ring(m, .0058, .0028, i) for i in range(4)], .0125, lay=3)
def F_choco(): m = mat((.055, .02, .008), (.10, .038, .015), .5, scale=200, bump=.9, bscale=700); cereal([blob(.0065, .0062, .006, m, 0, .12, 90, seed=i) for i in range(4)], .0112, 0, lay=3)
def F_puffs():
    c = [((.75, .06, .07), (.86, .15, .12)), ((.88, .50, .05), (.93, .62, .10)), ((.16, .10, .50), (.28, .17, .62)), ((.20, .48, .08), (.32, .60, .14))]; cereal([blob(.0055, .0054, .0052, mat(a, b, .55, scale=150, bump=.7, bscale=800), 0, .1, 80, seed=i) for i, (a, b) in enumerate(c)], .0100, 0, lay=3)
def F_oats(): bowl(); m = mat((.68, .52, .33), (.80, .66, .46), .8, scale=200, bump=.6, bscale=900); scatter([flake(m, .0045, i, .15) for i in range(5)], .068, dome(.07, .040, .060), .0054, lay=3, tilt=35); scan("strawberry", T(.01, -.02, .060, 60, 20, 30), .6)
PAS = lambda: mat((.86, .60, .24), (.90, .68, .32), .4, sss=.25, scale=30, coat=.15, per=.08)
def sauce(r, z, h):
    m = mat((.50, .035, .010), (.62, .065, .018), .2, sss=.15, scale=60, coat=.4, bump=.6, bscale=120, per=0); ob(grid(lambda u, v: (lambda t, q: (q * math.cos(t) * (1 + .16 * noise.noise(Vector((math.cos(t) * 1.5, math.sin(t) * 1.5, 4)))), q * math.sin(t) * (1 + .16 * noise.noise(Vector((math.cos(t) * 1.5, math.sin(t) * 1.5, 4)))), z + h * (1 - (v ** 3)) + .004 * noise.noise(Vector((q * math.cos(t) * 90, q * math.sin(t) * 90, 1))) * (1 - v ** 6)))(u * 6.2832, v * r), 90, 40, m, cu=True))
def F_penne():
    bowl(.085, .04); m = PAS(); g = [grid(lambda u, v, l=l: (lambda t: (.0052 * math.cos(t), .0052 * math.sin(t), (v - .5) * l + (.0045 * math.cos(t)) * (1))) (u * 6.2832), 24, 8, m, cu=True, thick=.0011) for l in (.030, .033)]; [o[0].transform(Matrix.Rotation(math.pi / 2, 4, "Y")) for o in g]; scatter(g, .072, dome(.078, .034, .058), .0175, lay=3, tilt=18); sauce(.045, .050, .014); leaf(.004, -.012, .067, .016, 30); leaf(-.012, -.004, .066, .014, 130)
def F_fusilli():
    bowl(.085, .04); m = PAS(); g = grid(lambda u, v: ((v - .5) * .034, .0062 * (u - .5) * 2 * math.cos(v * 15), .0062 * (u - .5) * 2 * math.sin(v * 15)), 7, 60, m, thick=.0014); scatter([g], .074, dome(.080, .034, .064), .0165, lay=3, tilt=20)
def F_elbow():
    bowl(.08, .05); m = PAS(); g = grid(lambda u, v: (lambda a, t: ((.0085 + .0034 * math.cos(t)) * math.cos(a), (.0085 + .0034 * math.cos(t)) * math.sin(a), .0034 * math.sin(t)))(v * 2.6, u * 6.2832), 14, 14, m, cu=True, thick=.0009); [g[0].transform(Matrix.Translation((0, -.004, 0)))]; scatter([g], .068, dome(.074, .042, .064), .0115, lay=3, tilt=30); ch = mat((.90, .47, .06), (.94, .58, .12), .25, sss=.3, coat=.4, per=0); liquid(.074, .046, ch)
def F_spag():
    bowl(.09, .034); m = PAS()
    for i in range(110):
        r0 = R.uniform(.02, .066); a0 = R.uniform(0, 6.3); z0 = .024 + .030 * (1 - (r0 / .072) ** 2) + R.uniform(-.006, .006); k = R.uniform(.5, 1.); tube([((r0 + .012 * math.sin(j * .9 + i)) * math.cos(a0 + j * k * .35), (r0 + .012 * math.sin(j * .9 + i)) * math.sin(a0 + j * k * .35), z0 + .005 * math.sin(j * 1.3 + i * 2)) for j in range(16)], .00105, m)
    sauce(.045, .044, .016); leaf(.0, -.006, .063, .017, 60); leaf(.012, .004, .062, .014, 170)
def soup(m, bits): bowl(.082, .048); liquid(.0765, .040, m); bits()
def F_tomsoup(): soup(mat((.60, .070, .012), (.66, .10, .02), .12, sss=.2, per=0, coat=.4), lambda: (ob(grid(lambda u, v: (lambda a, r: (r * math.cos(a), r * math.sin(a), .0408))(u * 7.5, .010 + u * .026 + (v - .5) * .006 * math.sin(math.pi * u)), 60, 4, MILK())), leaf(.0, -.004, .044, .015, 40), leaf(-.012, .006, .044, .012, 150)))
def F_noodle():
    def bits():
        m = PAS(); [tube([(x + .012 * math.sin(j * 1.2 + i) + j * .003 - .015, y + .010 * math.cos(j * 1.5 + i * 3), .0405 + .0015 * math.sin(j * 2 + i)) for j in range(10)], .0017, m) for i in range(46) for x, y in [(lambda a, q: (q * math.cos(a), q * math.sin(a)))(R.uniform(0, 6.3), .055 * math.sqrt(R.random()))]]
        c = mat((.88, .22, .02), (.92, .32, .05), .25, coat=.3); scatter([lathe([(0, .0), (.0062, 0), (.0066, .0006), (.0062, .0026), (0, .0028)], c, 24)], .060, lambda x, y: .0405, .024, lay=1, tilt=10); scatter([blob(.0042, .0042, .004, mat((.10, .28, .03), (.17, .38, .05), .2, coat=.3))], .062, lambda x, y: .041, .021, lay=1); scatter([blob(.009, .006, .005, mat((.78, .60, .40), (.86, .72, .53), .5, sss=.2, bump=.6, bscale=200), 0, .3, 120, seed=i) for i in range(3)], .055, lambda x, y: .040, .028, lay=1)
    soup(mat((.80, .46, .08), (.84, .54, .13), .08, sss=.1, per=0, coat=.4, trans=.3), bits)
def F_chili(): bowl(.082, .048); sauce(.076, .038, .010); scatter([blob(.0085, .0052, .0045, mat((.16, .012, .008), (.26, .03, .018), .16, coat=.4), .28, seed=i) for i in range(3)], .066, dome(.07, .041, .050), .0165, lay=1); scatter([blob(.004, .0035, .003, mat((.20, .08, .04), (.27, .12, .06), .5, bump=.6), 0, .4, 150, seed=i) for i in range(3)], .066, dome(.07, .042, .051), .0095, lay=1); leaf(0, 0, .056, .011, 20)
def chips(m, s, n=2, tri=False):
    if tri: g = [grid(lambda u, v, i=i: (lambda a, b: ((a - .5 * (1 - b)) * s * 1.9, (b - .4) * s * 1.7, s * .22 * math.sin(a * 3 + i) + s * .1 * noise.noise(Vector((a * 3, b * 3, i)))))(u * (1 - v), v), 14, 14, m, thick=.0014) for i in range(4)]
    else: g = [grid(lambda u, v, i=i: (lambda t, q: (q * math.cos(t) * 1.12, q * math.sin(t) * .9, (q * q / s) * (.42 * math.cos(2 * t + i * .3)) + s * .10 * noise.noise(Vector((q * math.cos(t) / s * 2 + i * 9, q * math.sin(t) / s * 2, i)))))(u * 6.2832, v * s), 36, 10, m, cu=True, thick=.0010) for i in range(6)]
    scatter(g, .080, dome(.085, .006, .050), s * 1.15, lay=3, tilt=32)
def F_chips(): chips(mat((.82, .50, .12), (.90, .66, .24), .38, sss=.15, scale=50, coat=.15, bump=.4, bscale=300, per=.1), .026); shoot("chips", .095, 42, .026)
def F_nacho(): chips(mat((.82, .46, .10), (.90, .60, .19), .6, sss=.1, scale=120, bump=.7, bscale=700, per=.1), .024, tri=True); shoot("nacho", .095, 42, .026)
def F_popcorn():
    m = mat((.90, .84, .66), (.93, .90, .80), .6, sss=.3, scale=60, per=.05); m2 = mat((.90, .60, .16), (.92, .82, .55), .5, sss=.3, scale=90, per=.05); g = [blob(.009, .009, .008, R.choice((m, m, m2)), 0, 1.1, 150, res=40, seed=i) for i in range(8)]; scatter(g, .078, dome(.083, .008, .055), .0145, lay=3, tilt=90); shoot("popcorn", .095, 40, .028)
def F_pretzel():
    m = mat((.26, .085, .02), (.45, .18, .05), .25, scale=50, coat=.4, per=.12); s = mat((.92, .92, .92), None, .2, trans=.3)
    def one(X):
        o = tube([(.022 * math.sin(t) * (1 + .15 * math.cos(2 * t)), .018 * math.cos(t) + .006 * math.cos(2.0 * t), .002 * math.sin(3 * t)) for t in np.linspace(-2.6, 2.6, 26)] , .0030, m); p = tube([(-.0118, -.0165, 0), (-.004, -.004, .003), (.008, .012, .002), (.012, .017, 0)], .0028, m); q = tube([(.0118, -.0165, 0), (.004, -.004, -.001), (-.008, .012, .002), (-.012, .017, 0)], .0028, m); [setattr(z, "matrix_world", X) for z in (o, p, q)]
    for l in range(3):
        for _ in range(26 - l * 5): a, q = R.uniform(0, 6.3), .072 * math.sqrt(R.random()); one(T(q * math.cos(a), q * math.sin(a), .004 + l * .012 + .02 * (1 - q / .08), R.gauss(0, 22), R.gauss(0, 22), R.uniform(0, 360)))
    shoot("pretzel", .095, 45, .02)
def F_cookies():
    for i, (x, y, z, rx, a) in enumerate(((-.05, .02, .0, 0, 0), (.045, .03, .0, 0, 90), (-.004, -.02, .0, 0, 200), (-.02, .01, .016, 6, 40), (.03, -.008, .017, -8, 150), (0, .03, .034, 0, 260))): scan("cookie_a", T(x, y, z, rx, 0, a))
    shoot("cookies", .092, 36, .022)
def F_cracker():
    m = mat((.80, .50, .19), (.88, .64, .32), .6, scale=70, bump=.5, bscale=500, per=.08)
    def f(u, v): x, y = u - .5, v - .5; k = min((abs(((u * 5) % 1) - .5) ** 2 + abs(((v * 5) % 1) - .5) ** 2) ** .5 / .09, 1); e = .0012 * math.sin(u * 90) * (abs(y) > .47) ; return (x * .05 + .0012 * math.sin(v * 80) * (abs(x) > .47), y * .05 + e, .0012 * noise.noise(Vector((x * 9, y * 9, 0))) - .0011 * (1 - k))
    g = grid(f, 81, 81, m, thick=.0028)
    for i, (x, y, z, rx, ry, a) in enumerate(((-.035, .01, .002, 0, 0, 12), (.03, .02, .002, 0, 0, -20), (-.005, -.015, .006, 4, 3, 50), (-.02, .012, .011, 0, 6, 25), (.02, -.002, .0125, 5, -5, -8), (.0, .012, .018, 0, 0, 66), (-.004, -.002, .023, 3, 4, 10))): ob(g, T(x, y, z, rx, ry, a))
    shoot("cracker", .072, 40, .012)
def F_coffee(): ob(lathe([(0, .036), (.05, .026), (.074, .002)], mat((.02, .008, .004), None, .6, per=0))); m = mat((.045, .016, .007), (.085, .032, .013), .28, scale=60, coat=.35, per=.3); g = grid(lambda u, v: (lambda t, q: (.0062 * math.cos(q) * math.cos(t), .0044 * math.cos(q) * math.sin(t), max(.0030 * math.sin(q), -.0008) if not (abs(math.cos(q) * math.sin(t)) < .16 and math.sin(q) < 0) else .0002))(u * 6.2832, (v - .5) * 3.13), 40, 24, m, cu=True); scatter([g], .078, dome(.083, .004, .045), .0088, lay=3, tilt=80); shoot("coffee", .092, 42, .02)
def F_peanut(): m = mat((.70, .42, .16), (.80, .54, .25), .45, scale=60, bump=.3, per=.15); scatter([blob(.0088, .0048, .0046, m, 0, .12, seed=i) for i in range(4)], .078, dome(.083, .004, .045), .0118, lay=3, tilt=40); shoot("peanut", .092, 42, .02)
def F_almond(): m = mat((.30, .13, .045), (.45, .22, .09), .55, scale=90, bump=.7, bscale=200, per=.15); g = grid(lambda u, v: (lambda t, q: (.0115 * math.sin(q) , .0062 * math.cos(q) * math.cos(t) * (1 - .35 * math.sin(q)), .0036 * math.cos(q) * math.sin(t) * (1 - .3 * math.sin(q))))(u * 6.2832, (v - .5) * 3.13), 24, 16, m, cu=True); scatter([g], .078, dome(.083, .004, .045), .0128, lay=3, tilt=30); shoot("almond", .092, 42, .02)
def F_candy():
    g = [blob(.0070, .0070, .0042, mat(c, None, .12, coat=1., per=.05), seed=i) for i, c in enumerate(((.62, .012, .02), (.90, .36, .01), (.88, .68, .02), (.03, .34, .06), (.02, .12, .52), (.30, .03, .36)))]; scatter(g, .078, dome(.083, .004, .045), .0130, lay=3, tilt=35); shoot("candy", .092, 42, .02)
def F_choc():
    m = mat((.050, .018, .008), (.060, .022, .010), .22, coat=.2, per=.05)
    def sq(u, v): k = max(abs(u - .5), abs(v - .5)) * 2; return ((u - .5) * .030, (v - .5) * .030, .006 * min(1, (1 - k) * 5) + .0008 * math.sin(math.pi * u) * math.sin(math.pi * v))
    g = grid(sq, 40, 40, m); [ob(g, T(i * .0302 - .045, j * .0302 - .03, .006 + .0, 0, 0, 0)) for i in range(4) for j in range(3)]; [ob(g, T(.02 + .012 * i, -.03 + i * .012, .018 + i * .008, 14, 10, 20 + 25 * i)) for i in range(2)]; shoot("choc", .080, 42, .010)
def F_peachc():
    bowl(.08, .045); m = mat((.88, .36, .03), (.95, .55, .09), .13, sss=.4, scale=45, coat=.7, bump=.25, bscale=90, per=.05, spread=.9)
    def sl(u, v): a = (v - .5) * 2.35; k = max(0, math.cos((v - .5) * 3.05)) ** .55; q = u * 6.2832; x, y = math.cos(q), math.sin(q); w = .0135 * k; h = .0062 * k; return ((.0215 + (x * w * .62 if x > 0 else x * w * .45)) * math.cos(a) - .019, (.0215 + (x * w * .62 if x > 0 else x * w * .45)) * math.sin(a), (abs(y) ** .75) * (1 if y > 0 else -1) * h * (1 - .45 * max(0, x)))
    scatter([grid(sl, 28, 30, m, cu=True)], .060, dome(.07, .038, .052), .0215, lay=3, tilt=16)
def F_pineapple():
    m = mat((.90, .62, .08), (.94, .74, .20), .2, sss=.4, scale=40, coat=.5, bump=.4, bscale=150, per=.05); g = grid(lambda u, v: (lambda a, q: ((.026 + .014 * math.cos(q) + .0012 * math.sin(a * 24)) * math.cos(a), (.026 + .014 * math.cos(q) + .0012 * math.sin(a * 24)) * math.sin(a), .0050 * (abs(math.sin(q)) ** .5) * (1 if math.sin(q) > 0 else -1)))(u * 6.2832, v * 6.2832), 144, 20, m, cu=True, cv=True)
    [ob(g, T(*p)) for p in ((-.03, .015, .006, 0, 0, 0), (.032, .012, .006, 0, 0, 40), (0, -.012, .014, 8, 4, 80), (.004, .012, .024, -4, -3, 20))]; shoot("pineapple", .082, 40, .014)
def F_tuna():
    bowl(.075, .035); m = mat((.72, .42, .30), (.82, .60, .46), .4, sss=.3, scale=50, coat=.25, bump=.8, bscale=220, per=.12); scatter([blob(.016, .008, .0045, m, .2, .5, 110, res=28, seed=i) for i in range(7)], .062, dome(.068, .030, .050), .0125, lay=3, tilt=25); [ob(leaf_ and leaf_) for leaf_ in ()]; leaf(.0, -.012, .056, .013, 70); lem = [scan("lemon", T(.05, -.048, .012, 0, 60, 40), .62)]
def F_icecream():
    bowl(.07, .05)
    for i, (c1, c2, x, y, z) in enumerate((((.72, .20, .22), (.82, .38, .38), -.026, .012, .056), ((.11, .045, .02), (.17, .075, .035), .027, .012, .056), ((.88, .80, .60), (.91, .86, .70), .0, -.026, .058))): ob(blob(.033, .033, .030, mat(c1, c2, .4, sss=.3, scale=60, bump=.8, bscale=130, per=0, spread=.8), 0, .18, 190, res=90, seed=i + 3), T(x, y, z, 0, 0, i * 77))
    shoot("icecream", .088, 28, .050)
def F_pancake():
    ob(lathe([(0, 0), (.06, 0), (.085, .008), (.088, .009), (.085, .0065), (.06, -.002), (0, -.002)], CER())); m = mat((.42, .17, .045), (.62, .32, .11), .55, sss=.2, scale=25, bump=.3, per=.1); e = mat((.86, .64, .36), (.88, .70, .44), .6, sss=.3, per=.04)
    for i in range(5): z = .006 + i * .0115; X = T(R.gauss(0, .002), R.gauss(0, .002), z, R.gauss(0, 1.5), R.gauss(0, 1.5), R.uniform(0, 360)); ob(lathe([(0, .0108), (.052, .0108), (.0565, .0088)], m), X); ob(lathe([(.0565, .0088), (.0585, .0055), (.0565, .0020)], e), X); ob(lathe([(.0565, .002), (.05, 0), (0, 0)], m), X)
    s = mat((.30, .085, .010), None, .05, per=0, trans=.45, coat=1.); ob(grid(lambda u, v: (lambda t, q: (q * math.cos(t), q * math.sin(t), .0650 + .0022 * (1 - v ** 6) if v < .88 else .0672 - (v - .88) * .36 * (.5 + .5 * math.sin(t * 5))))(u * 6.2832, .034 * min(v / .88, 1) + .025 * max(0, min(v, 1) - .5) * (1 + .4 * math.sin(u * 6.2832 * 5))), 120, 40, s, cu=True)); b = mat((.92, .72, .24), None, .35, sss=.4, per=0); g = grid(lambda u, v: (lambda t, q: tuple(.009 * (abs(c) ** .35) * (1 if c > 0 else -1) * k for c, k in ((math.cos(q) * math.cos(t), 1), (math.cos(q) * math.sin(t), 1), (math.sin(q), .5))))(u * 6.2832, (v - .5) * 3.14), 40, 20, b, cu=True); ob(g, T(0, -.004, .0705, 3, 4, 25)); [scan("strawberry", T(x, y, .012, 40, 70, a), .7) for x, y, a in ((.068, -.02, 10), (.062, -.042, 100))]
    shoot("pancake", .100, 26, .036)
def F_sugar(): m = mat((.94, .94, .94), None, .5, sss=.4, scale=500, bump=1., bscale=1500, per=.02); g = grid(lambda u, v: (lambda t, q: tuple(.0078 * (abs(c) ** .22) * (1 if c > 0 else -1) for c in (math.cos(q) * math.cos(t), math.cos(q) * math.sin(t), math.sin(q))))(u * 6.2832, (v - .5) * 3.14), 40, 24, m, cu=True); scatter([g], .068, dome(.075, .008, .045), .019, lay=3, tilt=60); shoot("sugar", .085, 38, .022)
def F_bread():
    m = mat((.88, .74, .50), (.93, .84, .64), .8, sss=.3, scale=200, bump=.9, bscale=260, per=.03); c = mat((.42, .17, .045), (.56, .27, .08), .55, scale=40, bump=.4, per=.05)
    def prof(a): x, y = math.cos(a), math.sin(a); return (.052 * (abs(x) ** .5) * (1 if x > 0 else -1) * (1.08 if y > .3 else .96), .050 * (abs(y) ** .55) * (1 if y > 0 else -1) + (.012 * (1 - x * x) if y > 0 else 0))
    for i in range(4): X = T(-.018 + i * .013, .016 - i * .010, .052, 72, 0, 12 + i * 3); ob(grid(lambda u, v: (lambda p: (p[0] * v, p[1] * v, .0065))(prof(u * 6.2832)), 72, 20, m, cu=True), X); ob(grid(lambda u, v: (lambda p: (p[0] * (1 + .02 * math.sin(math.pi * v)), p[1] * (1 + .02 * math.sin(math.pi * v)), .0065 - .013 * v))(prof(u * 6.2832)), 72, 5, c, cu=True), X)
    shoot("bread", .090, 22, .045)
def F_mug():
    ob(lathe([(0, 0), (.03, 0), (.038, .003), (.040, .045), (.041, .09), (.0425, .0915), (.0395, .0905), (.0375, .045), (.034, .008), (0, .007)], mat((.62, .05, .03), None, .15, per=0, coat=.6))); liquid(.0385, .078, mat((.035, .012, .005), None, .04, per=0, coat=1.)); tube([(.040, 0, .070), (.062, 0, .076), (.070, 0, .05), (.060, 0, .025), (.040, 0, .022)], .0052, mat((.62, .05, .03), None, .15, per=0, coat=.6)); F_coffee_beans(); shoot("mug", .092, 26, .045)
def F_coffee_beans(): m = mat((.045, .016, .007), (.085, .032, .013), .28, scale=60, coat=.35, per=.3); g = blob(.0062, .0044, .003, m); [ob(g, T(q * math.cos(a), q * math.sin(a), .003, R.gauss(0, 30), R.gauss(0, 30), R.uniform(0, 360))) for a, q in ((R.uniform(3.0, 6.4), R.uniform(.048, .085)) for _ in range(60))]
def F_milk():
    g = mat((.95, .97, .97), None, .02, trans=1., per=0); ob(lathe([(0, 0), (.030, 0), (.032, .003), (.037, .12), (.0375, .121), (.0360, .12), (.0305, .008), (0, .007)], g)); ob(lathe([(0, .0075), (.0302, .0085), (.0353, .100), (.0355, .1005), (0, .100)], MILK())); shoot("milk", .075, 14, .06)
def F_grapesj(): scan("grapes", T(0, 0, 0)); shoot("grapesj", .10, 25, .04)
def F_toms():
    for X in (T(-.036, .012, 0, 0, 0, 40), T(.036, .010, 0, 6, 0, 170), T(.002, -.024, 0, -10, 4, 260)): scan("tomato", X, .062 / max(bring.dims(bring.get("tomato"))))
    leaf(.052, -.034, .004, .016, -60); shoot("toms", .082, 30, .024)
def F_salsa(): bowl(); sauce(.068, .040, .014); [scatter([blob(.0055, .005, .004, mat(a, b, .25, coat=.4, sss=.1), 0, .35, 120, seed=i) for i in range(3)], .062, dome(.068, .042, .057), z, lay=1, tilt=60) for a, b, z in (((.62, .04, .015), (.72, .08, .03), .0115), ((.78, .72, .60), (.86, .82, .72), .019), ((.10, .26, .03), (.16, .36, .05), .018))]; leaf(.004, -.004, .061, .013, 30); leaf(-.01, .008, .060, .011, 160)
def F_pickle(): m = mat((.13, .20, .025), (.24, .32, .05), .25, sss=.2, scale=50, coat=.4, bump=.9, bscale=110, per=.1); [ob(blob(.030, .0088, .0085, m, .08, .10, 160, res=48, seed=i), T(*p)) for i, p in enumerate(((-.012, .02, .009, 0, 0, 10), (.01, .0, .009, 0, 0, -8), (-.01, -.02, .009, 0, 0, 14), (.002, .01, .024, 0, 0, 30), (-.004, -.010, .024, 0, 0, -20), (.0, .0, .038, 0, 5, 4)))]; shoot("pickle", .066, 34, .018)
def F_olive(): bowl(); m = mat((.22, .26, .05), (.32, .36, .09), .18, sss=.2, coat=.5, per=.12); r_ = mat((.66, .04, .02), None, .2, coat=.4, per=0); scatter([blob(.0088, .0072, .0072, m)], .066, dome(.07, .040, .056), .0138, lay=3, tilt=60)
SELF = {"none"} | {k[2:] for k in globals() if k.startswith("F_") and "shoot(" in open(__file__).read().split("def " + k + "(")[1].split("\ndef ")[0]}
if __name__ == "__main__":
    want = [x for x in sys.argv[sys.argv.index("--") + 1:] if x != "--"] or [k[2:] for k in globals() if k.startswith("F_") and k != "F_coffee_beans"]
    for k in want:
        try:
            globals()["F_" + k]()
            if k not in SELF or k == "olive": shoot(k)
        except Exception as e: import traceback; print("BY food FAILED", k, repr(e), traceback.format_exc().splitlines()[-3][:200]); [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o not in KEEP]
