"""small studio photographs of toys for the printed boxes in the dime store window -> assets/town/pack/0..13.jpg (read by prints.py).   ./bl.sh - ../../world/src/TOWN/packshots.py [numbers]"""
import sys; sys.path[:0] = [r"C:/Backyard/world/src/TOWN"]
from props import *; import kit, bring; from mathutils import Vector, Matrix; from mathutils.bvhtree import BVHTree
OUT = RT + "/assets/town/pack"; os.makedirs(OUT, exist_ok=True); [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; area("PACK"); S = bpy.context.scene; av = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
from toys import *
def scene(k):
    rg = RG(400 + k); m = M(); ex = []
    if k in (0, 7):
        lorry(m, k, rg)
        v = ((.30, -.52, .20), (.0, 0, .060), 32)
    elif k in (1, 8): bput("ov:6d523d60eaf14b4097bcc953db69f8d2", Tm(rz=-92 if k == 1 else -128), size=.3, mode="h"); v = ((.0 if k == 1 else .06, -.95, .24), (0, 0, .15), 24)
    elif k == 2: [block(m, x, y, z, .04, r_, WOOD[(i * 2 + 1) % 5]) for i, (x, y, z, r_) in enumerate(((-.07, 0, 0, 8), (-.022, .006, 0, -5), (.03, -.004, 0, 11), (.082, .01, 0, -12), (-.045, .003, .04, -9), (.006, 0, .04, 6), (.056, .004, .04, -4), (-.02, .002, .08, 14), (.03, .004, .08, -8), (.004, .002, .12, 20), (-.09, -.075, 0, 35), (.055, -.085, 0, -28)))]; v = ((.12, -.60, .22), (0, 0, .066), 26)
    elif k == 3: rocket(m, 0, 0, .0, .30); rocket(m, -.10, .06, 0, .18, YEL); rocket(m, .105, .05, 0, .20, (.03, .25, .12)); v = ((.0, -.80, .10), (0, 0, .150), 28)
    elif k == 4:
        for i in range(26): r = rg.uniform(.010, .016); a, d = rg.uniform(0, 6.28), .085 * math.sqrt(rg.random()); ex.append((d * math.cos(a), d * math.sin(a) * .9, r, [WOOD[i % 4], (.75, .72, .66), (.02, .25, .30), (.35, .05, .25)][i % 4]))
        P = []
        for x, y, r, c in ex:
            if all(math.hypot(x - q[0], y - q[1]) > r + q[2] for q in P): P.append((x, y, r)); ball(m, x, y, r, c); m.push(Tm(x, y, r, rx=rg.uniform(0, 180), rz=rg.uniform(0, 180))); [m.lathe([(r * 1.004 * math.cos(q), r * 1.004 * math.sin(q)) for q in np.linspace(z0, z0 + .16, 4)], "gloss", (.75, .72, .66), n=40, cap=False) for z0 in (-.5, .1)]; m.pop()
        v = ((.03, -.34, .20), (0, 0, .006), 30)
    elif k == 6: [bput("cookie_a", Tm(x, y, z, rz=r_, rx=rx)) for x, y, z, r_, rx in ((0, 0, 0, 0, 0), (.012, .004, .016, 50, 0), (-.006, 0, .032, 120, 0), (.004, .005, .048, 200, 0), (-.085, -.02, 0, 70, 0), (.075, -.052, .036, 10, 66))]; v = ((.02, -.42, .20), (0, 0, .025), 30)
    elif k == 9:
        for i in range(15):
            m.push(Tm(rg.normal(0, .002), rg.normal(0, .002), i * .0152, rz=(i % 2) * 90 + rg.uniform(-3, 3) + 30))
            for q in (-.025, 0, .025):
                if i < 2 or q == 0 or rg.random() < .72: m.box(-.0375, .0375, q - .0122, q + .0122, 0, .015, "oak", np.array(CRM) * rg.uniform(.75, 1.1), b=.0012)
            m.pop()
        m.push(Tm(.085, -.05, 0, rz=50)); m.box(-.0375, .0375, -.0122, .0122, 0, .015, "oak", CRM, b=.0012); m.pop(); v = ((.05, -.72, .20), (0, 0, .110), 26)
    elif k == 10: rocket(m, -.03, 0, .06, .26, NAVY); ball(m, .09, .12, .07, (.62, .30, .06), z=.12); m.push(Tm(.09, .12, .19, rx=18, ry=14)); m.lathe([(.092, 0), (.125, .001), (.125, -.001), (.092, 0)], "gloss", (.7, .55, .3), n=64, cap=False); m.pop(); ball(m, -.13, .10, .022, (.6, .6, .56), z=.26); v = ((.0, -.85, .16), (0, 0, .185), 28)
    elif k == 11: [ball(m, *q, WOOD[i % 5]) for i, q in enumerate((x, y, .0095) for x in np.arange(-.10, .11, .0196) for y in np.arange(-.10, .11, .0196) if math.hypot(x, y) < .085)]; [ball(m, *q, WOOD[(i * 3 + 1) % 5], z=.0135) for i, q in enumerate((x, y, .0095) for x in np.arange(-.05, .06, .0196) for y in np.arange(-.05, .06, .0196) if math.hypot(x, y) < .055)]; v = ((.02, -.36, .24), (0, 0, .008), 30)
    elif k == 13:
        for x, y, s, c1, c2, rx in ((-.05, .02, 1., RED, CRM, 14), (.062, -.02, .78, NAVY, YEL, -11)): m.push(Tm(x, y, 0, rx=rx, ry=rx * .5)); pr = [(.001, 0), (.004, .004), (.020, .030), (.042, .046), (.046, .054), (.040, .062), (.018, .070), (.006, .076), (.0055, .108), (.008, .112), (.001, .116)]; [m.lathe([(a * s, b_ * s) for a, b_ in pr[i:i + 2]], "gloss", c1 if i % 2 else c2, n=56, cap=False) for i in range(len(pr) - 1)]; m.pop()
        v = ((.02, -.52, .20), (0, 0, .048), 28)
    if m.F: finish(m, f"p{k}")
    return v
BG = {0: (.55, .60, .56), 1: (.62, .46, .20), 2: (.12, .30, .42), 3: (.03, .07, .20), 4: (.62, .55, .40), 6: (.50, .20, .06), 7: (.62, .50, .22), 8: (.20, .34, .30), 9: (.42, .10, .06), 10: (.02, .03, .10), 11: (.70, .66, .55), 13: (.55, .56, .46)}
for k in [int(a) for a in av if a.isdigit()] or sorted(BG):
    [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]; pos, to, fov = scene(k); c = M(); t = np.linspace(0, math.pi / 2, 12); pr = [(-1.6, 0)] + [(.55 + .4 * math.sin(q), .4 - .4 * math.cos(q)) for q in t] + [(.95, 2.2)]; X = np.array([(x, y, z) for y, z in pr for x in (-2.5, 2.5)]); c.add(X, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(pr) - 1)], "matte", col=BG[k], sm=True); finish(c, "bg")
    def light(p, s, e, c_=(1, 1, 1)): l = bpy.data.lights.new("l", "AREA"); l.size = s; l.energy = e; l.color = c_; o = bpy.data.objects.new("l", l); S.collection.objects.link(o); o.location = p; o.rotation_euler = (Vector(to) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
    d = np.linalg.norm(np.array(pos) - to); light((-d * .9, -d * .7, d * 1.2), d * .5, 26 * d * d, (1, .95, .87)); light((d * 1.1, -d * .8, d * .6), d * 1.2, 9 * d * d, (.88, .94, 1))
    S.world = S.world or bpy.data.worlds.new("w"); S.world.use_nodes = True; next(n for n in S.world.node_tree.nodes if n.type == "BACKGROUND").inputs[0].default_value = (.12, .12, .12, 1)
    cam = bpy.data.cameras.new("c"); cam.angle = math.radians(fov); co = bpy.data.objects.new("c", cam); S.collection.objects.link(co); co.location = pos; co.rotation_euler = (Vector(to) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); S.camera = co
    S.render.engine = "CYCLES"; S.cycles.samples = 96; S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = 512; S.render.resolution_percentage = 100; S.view_settings.view_transform = "Standard"; S.render.image_settings.file_format = "JPEG"; S.render.image_settings.quality = 94; S.render.filepath = f"{OUT}/{k}.jpg"; bpy.ops.render.render(write_still=True); print("PACK", k, flush=True)
