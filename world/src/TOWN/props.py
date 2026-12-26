"""Things that stand about: street furniture, market goods, prints, brought models"""
from facade import *
sys.path.insert(0, RT + "/world/src/SHOPS"); import bring
MD["paper"] = fl(.9); MD["printA"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "printA_base.jpg", orm=TW + "print_orm.png"), size=1, var=0., rough_mul=1.); MD["printB"] = lambda nm: uemat.tile(nm, files=dict(base=TW + "printB_base.jpg", orm=TW + "print_orm.png"), size=1, var=0.)
PR = json.load(open(RT + "/world/src/TOWN/prints.json")); BK, GR = (.022, .024, .022), (.018, .055, .034); WD = (.62, .42, .25)
def printq(m, kind, i, a, b, c, d, col=(1, 1, 1)):
    """picture i of a kind on the quad a b c d (bottom left, bottom right, top right, top left)"""
    L = PR[kind]; s, u0, v0, u1, v1 = L[int(i) % len(L)]; m.quad(a, b, c, d, "print" + "AB"[s], col, uv=(u0, v0, u1, v1))
def asp(kind, i): L = PR[kind]; _, u0, v0, u1, v1 = L[int(i) % len(L)]; return (v1 - v0) / (u1 - u0)
def card(m, kind, i, x, y, z, w, lean=8., rz=0., t=.004, foot=False):
    """upright printed card, foot at z, front to -y, leaning back"""
    h = w * asp(kind, i); m.push(Tm(x, y, z, rz=rz) @ Tm(rx=-lean)); m.box(-w / 2, w / 2, .0022, t + .0022, 0, h, "matte", (.42, .36, .27), b=0); printq(m, kind, i, (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)); L = PR[kind]; s_, u0, v0, u1, v1 = L[int(i) % len(L)]; m.quad((w / 2, t + .0044, 0), (-w / 2, t + .0044, 0), (-w / 2, t + .0044, h), (w / 2, t + .0044, h), "print" + "AB"[s_], (.44, .40, .32), uv=(u1, v0, u0, v1)); m.pop(); return h          # the print shows through the back, mirrored
def pbox(m, kind, i, x, y, z, w, d, h, rz=0.):
    """box printed on the front and with plain sides in a matching colour"""
    rg = RG(int(i) * 7 + 1); m.push(Tm(x, y, z, rz=rz)); m.box(-w / 2, w / 2, .0025, d, 0, h, "satin", np.array([(.34, .27, .18), (.50, .47, .40), (.22, .06, .045), (.07, .10, .15), (.30, .22, .07), (.12, .15, .11)][int(rg.integers(6))]) * rg.uniform(.7, 1.1), b=.002); printq(m, kind, i, (-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, h), (-w / 2, 0, h)); printq(m, kind, i, (w / 2 + .002, 0, 0), (w / 2 + .002, d, 0), (w / 2 + .002, d, h), (w / 2 + .002, 0, h)); printq(m, kind, i, (-w / 2 - .002, d, 0), (-w / 2 - .002, 0, 0), (-w / 2 - .002, 0, h), (-w / 2 - .002, d, h)); printq(m, kind, i, (w / 2, d + .002, 0), (-w / 2, d + .002, 0), (-w / 2, d + .002, h), (w / 2, d + .002, h)); m.pop()
# ---------- brought models as instances
BM, BN = {}, {}
_MS = lambda n: ("ov", f"../../ms/{n}/{n}")          # Megascans things (GLB); size, mode h = height, m = longest side, r = as it is
bring.M.update(ms_can=(*_MS("trash_can_ucynedrfa_mid"), 0, "r", dict(tex=2048)), ms_canopen=(*_MS("urban_trash_dustbin_open_metal_old_yf3kfem_mid"), 0, "r", dict(tex=2048)), ms_bench=(*_MS("urban_japanese_street_bench_wood_weathered_xfcsab1sc_mid"), 0, "r", dict(tex=2048)), ms_benchmid=(*_MS("urban_european_park_bench_wood_medium_01_yflndib_mid"), 0, "r", dict(tex=2048)), ms_newspaper=(*_MS("urban_trash_newspaper_crumpled_01_yeilajv_mid"), 0, "r", dict(tex=1024)))
def msplant(name, tint=(1, 1, 1)):
    """all variants of a scanned plant (assets/ms, FBX, finest) as Blender meshes with one leaf material, foot at the origin. Kept in assets/conv"""
    import glob, re; f = f"{bring.CONV}/{name}.blend"; key = "msp_" + name
    if key in BM: return BM[key]
    if os.path.exists(f):
        with bpy.data.libraries.load(f) as (a, b): b.meshes = sorted(a.meshes)
        BM[key] = list(b.meshes); return BM[key]
    d = f"{RT}/assets/ms/{name}"; g = lambda q: next(p for p in glob.glob(f"{d}/*_{q}.jpg") if "Billboard" not in p); src = bpy.data.materials.new("src_" + name); src.use_nodes = True; nd, L = src.node_tree.nodes, src.node_tree.links; b = next(n for n in nd if n.type == "BSDF_PRINCIPLED")
    for q, sk, cs in (("BaseColor", "Base Color", "sRGB"), ("Roughness", "Roughness", "Non-Color"), ("Opacity", "Alpha", "Non-Color"), ("Normal", None, "Non-Color")):
        t = nd.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(g(q) if q != "BaseColor" else f"{RT}/assets/town/msp_{name}.jpg"); t.image.colorspace_settings.name = cs
        if sk: L.new(t.outputs[0], b.inputs[sk])
        else: nn = nd.new("ShaderNodeNormalMap"); L.new(t.outputs[0], nn.inputs["Color"]); L.new(nn.outputs[0], b.inputs["Normal"])
    q, kind, _ = bring._conv(src, name, 0, 1024); out = []
    for p in sorted(glob.glob(f"{d}/*_LOD0.fbx")):
        old = set(bpy.data.objects); bpy.ops.import_scene.fbx(filepath=p); V, F, U = [], [], []; n = 0
        for o in [o for o in bpy.data.objects if o not in old]:
            if o.type == "MESH":
                me = o.data; me.calc_loop_triangles(); v = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", v); W = np.array(o.matrix_world); v = v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]; t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", t); l = np.empty(len(t), np.int32); me.loop_triangles.foreach_get("loops", l); uv = np.empty(len(me.loops) * 2); me.uv_layers[0].data.foreach_get("uv", uv); V.append(v); F.append(t.reshape(-1, 3) + n); U.append(uv.reshape(-1, 2)[l]); n += len(v)
            bpy.data.objects.remove(o)
        V, F, U = np.concatenate(V), np.concatenate(F), np.concatenate(U); me = bpy.data.meshes.new("%s_%s" % (name[:14], re.search(r"Var([A-Z]+)_", p).group(1))); me.from_pydata(V.tolist(), [], F.tolist()); me.uv_layers.new(name="UVMap").data.foreach_set("uv", U.astype(np.float32).ravel()); me.polygons.foreach_set("use_smooth", np.ones(len(F), bool)); me.materials.append(q); me.update(); out.append(me); print("MSP", me.name, len(F), "tris, size", np.ptp(V, 0).round(2), "low", V[:, 2].min().round(3), kind, flush=True)
    bpy.data.libraries.write(f, set(out), fake_user=True); BM[key] = out; return out
def has(key):
    try: return bool(get(key))
    except Exception as e: print("NO MODEL", key, str(e)[:120]); BM[key] = []; return False
def get(key, **k):
    if key not in BM: BM[key] = bring.get(key, **k) or []
    return BM[key]
def bput(key, mw, col=0, **k):
    """places a brought model (list of meshes) at a 4x4 in film space"""
    try: L = get(key, **k)
    except Exception as e: print("NO MODEL", key, str(e)[:160]); BM[key] = L = []
    n = BN[key] = BN.get(key, 0) + 1; nm = key.replace("ov:", "o_").replace("ph:", "p_")[:18]
    for j, me in enumerate(L): obj(f"b_{nm}_{j}_{n}", me, mw, **(dict(ue_col=1) if col else {}))
def bsize(key, **k):
    L = get(key, **k); V = np.array([v.co[:] for me in L for v in me.vertices]) if L else np.zeros((1, 3)); return V.min(0), V.max(0)
def meshin(m, me, mt, col, T=None):
    """draws a Blender mesh into m with one of our materials"""
    me.calc_loop_triangles(); V = np.empty(len(me.vertices) * 3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3); F = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get("vertices", F); m.push(np.eye(4) if T is None else T); m.add(V, F.reshape(-1, 3), mt, col=col(V) if callable(col) else col, sm=True); m.pop()
_P = {}
def proto(name, f, *a):
    if name not in _P: m = M(); f(m, *a); _P[name] = Proto(m, name)
    return _P[name]
class msbench:
    """scanned park bench instead of bench(), same place and front (-y). The side with the high back is found from the mesh"""
    def put(s, mw, **k): L = get("ms_benchmid"); V = np.array([v.co[:] for me in L for v in me.vertices]); bput("ms_benchmid", mw @ Tm(rz=0 if V[V[:, 2] > .7, 1].mean() > 0 else 180), col=0)
# ---------- furniture. origin on the ground, front to -y
def bench(m, L=1.85):
    pr = [(-.30, .43), (-.18, .425), (-.06, .425), (.06, .43), (.17, .44)]                                      # seat slats y z
    for y, z in pr: m.box(-L / 2, L / 2, y - .05, y + .05, z, z + .030, "oak", np.array(WD) * RG(int(y * 100) + 50).uniform(.8, 1.05), b=.006)
    for k, (y, z) in enumerate(((.245, .55), (.275, .67), (.305, .79))): m.push(Tm(0, y, z, rx=-14)); m.box(-L / 2, L / 2, -.014, .014, -.05, .05, "oak", np.array(WD) * RG(k).uniform(.8, 1.05), b=.006); m.pop()
    for s in (-1, 1):
        x = s * (L / 2 - .12); T = lambda P, r=.016: m.tube([(x, a, b) for a, b in P], r, "iron", BK, n=8)
        T([(-.34, 0), (-.30, .05), (-.29, .22), (-.33, .34), (-.31, .42), (-.1, .415), (.1, .415), (.22, .44), (.27, .60), (.34, .86)], .019); T([(.34, 0), (.30, .05), (.20, .24), (.18, .42)], .019); T([(-.30, .42), (-.34, .56), (-.30, .66), (-.16, .67), (.10, .64), (.28, .66)]); q = np.linspace(0, 4.6, 14); T([(-.05 + .095 * (1 - t / 6) * math.cos(t + 2), .21 + .095 * (1 - t / 6) * math.sin(t + 2)) for t in q], .010); T([(-.29, .20), (0, .14), (.25, .16)], .012)
        for y in (-.34, .34): m.box(x - .04, x + .04, y - .05, y + .05, 0, .018, "iron", BK, b=.004)
def chair(m, col=(.05, .16, .13)):
    """folding bistro chair"""
    for s in (-1, 1): m.tube([(s * .19, -.20, .0), (s * .19, .12, .45), (s * .19, .22, .86)], .010, "metal", col, n=8); m.tube([(s * .175, .22, .0), (s * .175, -.18, .45)], .010, "metal", col, n=8)
    [m.box(-.19, .19, y - .021, y + .021, .445, .458, "metal", np.array(col) * 1.05, b=.004) for y in np.linspace(-.17, .13, 7)]
    for z, y in ((.80, .215), (.70, .19)): m.box(-.19, .19, y - .008, y + .006, z - .035, z + .035, "metal", np.array(col) * 1.05, b=.004)
    m.tube([(-.19, .22, .86), (0, .235, .885), (.19, .22, .86)], .010, "metal", col, n=8); m.tube([(-.175, .12, .11), (.175, .12, .11)], .007, "metal", col, n=6)
def ctable(m, col=(.05, .16, .13)):
    m.lathe([(.001, .715), (.33, .715), (.345, .722), (.345, .738), (.33, .742), (.001, .742)], "metal", np.array(col) * 1.1, n=36, cap=False); m.tube([(0, 0, .05), (0, 0, .715)], .022, "iron", BK, n=12)
    for a in range(3): t = a * 2.094; m.tube([(0, 0, .16), (.12 * math.cos(t), .12 * math.sin(t), .11), (.25 * math.cos(t), .25 * math.sin(t), .025), (.29 * math.cos(t), .29 * math.sin(t), .012)], .013, "iron", BK, n=8)
def planter(m, k=0):
    """round stone tub or half barrel full of flowers"""
    rg = RG(k + 40)
    if k % 2: m.lathe([(.34, 0), (.40, .20), (.41, .30), (.37, .52), (.34, .52), (.33, .46)], "oak", (.38, .28, .19), n=22, sm=False, cap=False); [m.lathe([(r, z), (r + .006, z + .002), (r + .006, z + .04), (r - .002, z + .042)], "iron", (.30, .25, .2), n=22, cap=False) for r, z in ((.368, .08), (.412, .27), (.385, .43))]; R0, Z0 = .33, .46
    else: m.lathe([(.26, 0), (.27, .05), (.22, .07), (.22, .10), (.36, .22), (.42, .42), (.44, .50), (.47, .51), (.47, .56), (.40, .56), (.39, .50)], "stone", np.array(STO) * .95, n=30, cap=False); R0, Z0 = .39, .51
    m.fan([(R0 * math.cos(t), R0 * math.sin(t), Z0) for t in np.linspace(0, 6.283, 21)[:-1]], "matte", (.032, .022, .014))
    nr, na = 15, 54; V = np.array([(R0 * (1.02 - q / nr) * math.cos(t), R0 * (1.02 - q / nr) * math.sin(t), Z0 - .03) for q in range(nr + 1) for t in np.arange(na) / na * 6.2832]); V[:, 2] += .035 * vn(V, 9., 3) + .030 * vn(V, 34., 4) + .012 * vn(V, 90., 5); V[:na, 2] = Z0 - .02
    m.add(V, [(i * na + j, i * na + (j + 1) % na, (i + 1) * na + (j + 1) % na, (i + 1) * na + j) for i in range(nr) for j in range(na)], "matte", col=np.array((.040, .027, .017)) * (.45 + 1.1 * vn(V, 46., 7))[:, None], sm=False)      # crumbly earth
def newsbox(m, k=0):
    c = [(.03, .07, .24), (.30, .03, .025), (.035, .14, .07)][k]; m.box(-.24, .24, -.20, .20, .36, 1.12, "metal", c, b=.02); m.lathe([(.05, .05), (.045, .36)], "metal", c, n=12); m.box(-.2, .2, -.19, .19, 0, .05, "metal", np.array(c) * .8, b=.01); m.box(-.24, .24, -.24, -.19, .50, .96, "metal", np.array(c) * 1.1, b=.012); m.quad((-.18, -.2405, .55), (.18, -.2405, .55), (.18, -.2405, .92), (-.18, -.2405, .92), "matte", (.05, .05, .05)); printq(m, "news" if k != 1 else "mag", k, (-.165, -.242, .57), (.165, -.242, .57), (.165, -.242, .90), (-.165, -.242, .90)); m.quad((-.18, -.249, .55), (.18, -.249, .55), (.18, -.249, .92), (-.18, -.249, .92), "glass"); m.box(-.10, .10, -.275, -.24, .965, .985, "chrome", (.6, .6, .6), b=.004); printq(m, "paperbox", k, (-.225, -.2015, .985), (.225, -.2015, .985), (.225, -.2015, 1.105), (-.225, -.2015, 1.105)); m.box(-.06, .06, -.215, -.19, 1.13, 1.24, "galv", (.5, .5, .5), b=.006)
    m.box(-.25, .25, -.21, .21, 1.11, 1.135, "metal", np.array(c) * 1.1, b=.008)
def aboard(m, k=0):
    for s in (-1, 1):
        m.push(Tm(0, s * .19, 0, rx=-s * 13) if s < 0 else Tm(0, .19, 0, rz=180, rx=0) @ Tm(rx=13)); w, h = .30, .98; fc = (.40, .24, .13); [m.box(*q, "oak", fc, b=.005) for q in ((-w, -w + .045, -.012, .012, 0, h), (w - .045, w, -.012, .012, 0, h), (-w, w, -.012, .012, h - .05, h), (-w, w, -.012, .012, .10, .15))]; printq(m, "chalk", k + (s > 0) * 2, (-w + .04, -.004, .15), (w - .04, -.004, .15), (w - .04, -.004, h - .05), (-w + .04, -.004, h - .05)); m.quad((w - .04, .004, .15), (-w + .04, .004, .15), (-w + .04, .004, h - .05), (w - .04, .004, h - .05), "matte", (.03, .03, .03)); m.pop()
def binp(m):
    m.lathe([(.22, .06), (.23, .80)], "metal", (.03, .03, .03), n=20, cap=False); [m.box(-.022, .022, -.275, -.255, .06, .84, "oak", np.array(WD) * .9, b=.004) if False else (m.push(Tm(rz=t)), m.box(-.030, .030, -.275, -.255, .06, .84, "oak", np.array(WD) * RG(int(t)).uniform(.75, 1.), b=.004), m.pop()) for t in np.arange(0, 360, 18.)]; [m.lathe([(.25, z), (.285, z), (.285, z + .03), (.25, z + .03)], "iron", BK, n=28, cap=False) for z in (.10, .72)]; m.lathe([(.29, .84), (.30, .86), (.29, .90), (.17, .95), (.15, .94), (.15, .86)], "iron", BK, n=28, cap=False)
def paperstack(m, rg, n=14, page=0, w=.36, tie=True):
    """a bundle of folded newspapers (The Valley Clarion), fold to the front (-y), the upper half of the front page on top, tied with string"""
    s, u0, v0, u1, v1 = PR["news"][page % len(PR["news"])]; vm = v1 - (v1 - v0) * .5; d = w * asp("news", page) / 2; NX = 10; z = 0.; X = np.linspace(-.5, .5, NX + 1); pr = "print" + "AB"[s]
    for i in range(n):
        th = rg.uniform(.0062, .0082); r = th * .48; a = np.linspace(-np.pi / 2, -3 * np.pi / 2, 7); ys = np.array([d / 2, d / 6, -d / 6]); Y = np.r_[ys, -d / 2 + r + r * np.cos(a), ys[::-1]]; Z = np.r_[0 * ys, th / 2 + th / 2 * np.sin(a), 0 * ys + th]; K = len(Y); T_ = Tm(rg.normal(0, .0028), rg.normal(0, .0022), z, rz=rg.normal(0, .7)); m.push(T_)
        bow = lambda x, y: .0016 * np.sin(x * 9 + i * .6) * (y / d + .5) * min(1, i / 4) + .0030 * (i / n) ** 2 * (np.abs(x) * 2) ** 2; V = np.array([(x * w, y, z_ + bow(x, y)) for x in X for y, z_ in zip(Y, Z)]); id_ = lambda q, k: q * K + k % K
        U = np.array([(u0 + (u1 - u0) * (x + .5), vm - .004 * (v1 - v0) if k < 3 else vm + (v1 - vm) * np.clip((Y[k] + d / 2) / d, 0, 1) - (.012 * (v1 - v0) * (9 - k) / 6 if k < 10 else 0)) for x in X for k in range(K)]); c = np.array((.70, .675, .60)) * rg.uniform(.86, 1.04); top = i == n - 1
        ink = [k for k in range(3, K - 1 if top else 9)]; m.add(V, [(id_(q, k), id_(q + 1, k), id_(q + 1, k + 1), id_(q, k + 1)) for q in range(NX) for k in range(K) if k not in ink], "paper", col=c); m.add(V, [(id_(q, k), id_(q + 1, k), id_(q + 1, k + 1), id_(q, k + 1)) for q in range(NX) for k in ink], pr, uv=U, col=(1, 1, 1) if top else (.88, .87, .85), sm=True)
        [m.add(V, [(id_(q, k), id_(q, k + 1), id_(q, K - 2 - k), id_(q, K - 1 - k))[::-1 if q else 1] for k in range(K // 2 - 1)], "paper", col=c * .93) for q in (0, NX)]; m.pop(); z += th + .0003
    if tie:
        for hx, hy, ax in ((w / 2 + .006, 0, 0), (0, d / 2 + .005, 1)): e = lambda t, u: (t, .004, u) if ax == 0 else (.006, t, u); h = hx + hy; m.tube([e(-h, .002), e(-h, z - .002), e(-h + .004, z + .0024), e(-h / 3, z + .0030), e(h / 3, z + .0030), e(h - .004, z + .0024), e(h, z - .002), e(h, .002)], .0013, "linen", (.36, .27, .16), n=6)
        m.tube(spl([(-.012, .010, z + .0042), (.004, .001, z + .0062), (.010, -.006, z + .0046), (.030, -.013, z + .0036), (.052, -.010, z + .0030)], 4), .0012, "linen", (.36, .27, .16), n=5)
    return z
def bikerack(m, n=5):
    for i in range(n): x = (i - (n - 1) / 2) * .75; t = np.linspace(0, math.pi, 11); m.tube([(x, -.32, 0)] + [(x, -.32 * math.cos(q), .52 + .30 * math.sin(q)) for q in t] + [(x, .32, 0)], .024, "galv", (.62, .64, .64), n=10)
    [m.tube([(-(n - 1) * .375 - .2, y, .03), ((n - 1) * .375 + .2, y, .03)], .02, "galv", (.6, .6, .6), n=8) for y in (-.32, .32)]
def globelamp(m):
    import special; special.globe(m, 0, 0, 0, 3.05, (.018, .045, .032))
def crate(m, w=.50, d=.36, h=.24, col=(.72, .56, .38), seed=0):
    rg = RG(seed); C_ = lambda: np.array(col) * rg.uniform(.75, 1.08); t = .011
    for i in range(3): z = .012 + i * (h - .012) / 3; [m.box(-w / 2, w / 2, y, y + t, z + .004, z + (h - .012) / 3 - .006, "planks", C_(), b=.002) for y in (-d / 2, d / 2 - t)]; [m.box(x, x + t, -d / 2 + t, d / 2 - t, z + .004, z + (h - .012) / 3 - .006, "planks", C_(), b=.002) for x in (-w / 2, w / 2 - t)]
    [m.box(-w / 2, w / 2, -d / 2 + i * d / 4 + .004, -d / 2 + (i + 1) * d / 4 - .004, 0, .012, "planks", C_(), b=0) for i in range(4)]; [m.box(sx * (w / 2 - .02) - .012, sx * (w / 2 - .02) + .012, sy * (d / 2 - .02) - .012, sy * (d / 2 - .02) + .012, .012, h + .01, "planks", C_(), b=.002) for sx in (-1, 1) for sy in (-1, 1)]
def fill(key, mw, w, d, z, r, n, rg, layers=2, **k):
    """heaps round goods into a crate: layers of a loose grid"""
    c = 0
    for l in range(layers):
        x = -w / 2 + r * (1 + l % 2 * .8)
        while x < w / 2 - r * .8:
            y = -d / 2 + r * (1 + l % 2 * .8)
            while y < d / 2 - r * .8:
                if c < n: bput(key, mw @ Tm(x + rg.normal(0, r * .10), y + rg.normal(0, r * .10), z + l * r * 1.35 + rg.uniform(-.1, .1) * r, rz=rg.uniform(0, 360), rx=rg.uniform(-18, 18), ry=rg.uniform(-18, 18)), **k); c += 1
                y += 2.05 * r
            x += 2.05 * r
def bunting(m, a, b, sag=.5, step=.34, seed=0):
    """string of little flags"""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = max(3, int(L / step)); t = np.linspace(0, 1, n + 1); P = a + (b - a) * t[:, None]; P[:, 2] -= sag * 4 * t * (1 - t); m.tube(P, .004, "cloth", (.7, .68, .6), n=5); cs = [(.55, .05, .04), (.80, .74, .60), (.05, .16, .30), (.70, .45, .08), (.06, .25, .14)]; rg = RG(seed); d = (b - a) / L; nrm = np.array([-d[1], d[0], 0])
    for i in range(n):
        p, q = P[i] + (P[i + 1] - P[i]) * .12, P[i] + (P[i + 1] - P[i]) * .88; sw = rg.uniform(-.09, .09); v = (p + q) / 2 + nrm * sw - [0, 0, .24]; mid = (p + q) / 2 + nrm * (sw * .3 + .01) - [0, 0, .10]; c = np.array(cs[(i + seed) % 5]) * rg.uniform(.85, 1.1); F = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]; V = [p, (p + v) / 2 - [0, 0, 0], v, q, mid]; F = [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]; m.add(V, F, "cloth", col=c); m.add(V, [f[::-1] for f in F], "cloth", col=c)
def stripecloth(m, P, n, c0, c1, mt="cloth"):
    """striped sheet over a grid of points P[i][j] (i along the stripes' count)"""
    P = np.asarray(P, float); I, J = P.shape[:2]
    for i in range(I - 1): V = np.concatenate([P[i], P[i + 1]]); c = c0 if (i * n // (I - 1)) % 2 else c1; F = gridf(J, 2); m.add(V, F[:, ::-1], mt, col=c, sm=True); m.add(V - [0, 0, .003], F, mt, col=np.array(c) * .8, sm=True)
def stall(m, mw, kind=0, w=3.0, d=1.6):
    """market stall. goods are brought models"""
    rg = RG(kind + 5); c0, c1 = [((.48, .04, .035), (.82, .77, .66)), ((.05, .20, .12), (.82, .77, .66))][kind % 2]
    for sx in (-1, 1): [m.box(sx * w / 2 - .035, sx * w / 2 + .035, y - .035, y + .035, 0, h, "oak", (.55, .42, .28), b=.006) for y, h in ((-d / 2, 2.15), (d / 2, 2.45))]; m.box(sx * w / 2 - .02, sx * w / 2 + .02, -d / 2, d / 2, .72, .80, "oak", (.5, .38, .26)); m.push(Tm(sx * w / 2, 0, 2.30, rx=math.degrees(math.atan2(.30, d)))); m.box(-.02, .02, -d / 2 - .4, d / 2 + .1, -.03, .03, "oak", (.5, .38, .26)); m.pop()
    [m.box(-w / 2, w / 2, y - .02, y + .02, z, z + .06, "oak", (.5, .38, .26)) for y, z in ((-d / 2, 2.09), (d / 2, 2.39), (-d / 2, .66), (d / 2, .66))]; I = 25; U = np.linspace(-w / 2 - .25, w / 2 + .25, I); Vv = np.linspace(0, 1, 9); P = np.array([[(u, -d / 2 - .45 + (d + .55) * v, 2.12 + (.30 / d) * (d + .55) * v - .06 * math.sin(v * math.pi) * (1 + .3 * math.cos(u * 6)) + .03) for v in Vv] for u in U]); stripecloth(m, P, 14, c0, c1); q = np.array([[(u, -d / 2 - .45 - .012 * math.sin(u * 9) - .01 * k, 2.15 - .26 * k * (1 - .22 * abs(math.cos((i / (I - 1)) * 14 * math.pi)) * (k == 1))) for k in (0, .5, 1)] for i, u in enumerate(U)]); stripecloth(m, q[:, ::-1], 14, c0, c1)
    m.box(-w / 2 + .03, w / 2 - .03, -d / 2 - .05, d / 2 - .35, .76, .79, "planks", (.7, .55, .4), b=.003); u = np.linspace(-w / 2 + .02, w / 2 - .02, 60); g = np.array([[(x, -d / 2 - .06 - .012 * math.sin(x * 23) * (1 - z / .77), z) for x in u] for z in (.10, .4, .775)]).reshape(-1, 3); m.add(g, gridf(60, 3), "linen", col=[(.30, .10, .07), (.10, .20, .16)][kind % 2], sm=True)
    def tr(x, y, z, tilt=-16): return mw @ Tm(x, y, z, rx=tilt * -1)
    pick = [("apple", .040, .33), ("tomato", .040, .33), ("tangerine", .036, .33), ("pear", .042, .3), ("carrot", .035, .3), ("lemon", .035, .3)] if kind % 2 == 0 else [("loaf_a", .10, .3), ("bun", .05, .3), ("croissant_a", .07, .3), ("loaf_b", .11, .3), ("cinroll", .05, .3), ("bagel", .055, .3)]; cr = [proto(f"crate{i}", crate, .52, .38, .16, (.72, .56, .38), i) for i in range(3)]
    for i in range(5):
        for j in range(2):
            x = -w / 2 + .33 + i * (w - .66) / 4; y = -d / 2 + .18 + j * .42; T_ = mw @ Tm(x, y, .80 + j * .13 + .055, rx=14); cr[(i + j) % 3].put(T_); m.push(Tm(x, y, .80 + j * .13)); m.pop(); k_, r_, _ = pick[(i * 2 + j) % len(pick)]; has(k_) and fill(k_, T_, .48, .34, .05, r_, 26 if r_ < .06 else 9, rg, 2)
    for i in range(3): card(m, "card", 9 + i, -w / 2 + .6 + i * .9, -d / 2 - .075, 1.02, .20, 4)
    for i in range(2): cr[i].put(mw @ Tm(-w / 2 + .5 + i * 1.7, d / 2 + .3, .0, rz=rg.uniform(-20, 20)), ue_col=1)
    m.tube([(w / 2 - .5, d / 2, 2.4), (w / 2 - .5, d / 2 - .02, 1.95)], .004, "iron", BK, n=4); m.lathe([(.0, 1.80), (.12, 1.80), (.14, 1.83), (.14, 1.86)], "brass", (.6, .5, .3), n=18, at=(w / 2 - .5, d / 2 - .02, 0), cap=False)
def bicycle(m, col, seed=0):
    """own bicycle: x along, y width, wheels on the ground"""
    r = .335; cx = (-.52, .52); T = lambda P, rr=.014, c=col, mt="metal": m.tube(P, rr, mt, c, n=8)
    for x in cx:
        t = np.linspace(0, 2 * math.pi, 33)[:-1]; m.tube([(x + r * math.cos(a), 0, r + r * math.sin(a)) for a in t], .019, "rubber", (.025, .025, .025), n=8, closed=True); m.tube([(x + (r - .025) * math.cos(a), 0, r + (r - .025) * math.sin(a)) for a in t], .010, "chrome", (.65, .65, .65), n=6, closed=True); m.push(Tm(x, 0, r, rx=90)); m.lathe([(.018, -.045), (.022, 0), (.018, .045)], "chrome", (.6, .6, .6), n=10); m.pop()
        for i in range(18): a = i * 2 * math.pi / 18; m.tube([(x + .02 * math.cos(a + .9), .03 * (1 if i % 2 else -1), r + .02 * math.sin(a + .9)), (x + (r - .03) * math.cos(a), 0, r + (r - .03) * math.sin(a))], .0012, "chrome", (.7, .7, .7), n=3, cap=False)
        a = np.linspace(.3, 2.6, 9) if x < 0 else np.linspace(.6, 2.3, 8); m.sweep([(-.024, 0), (-.016, .012), (.016, .012), (.024, 0)], [(x + (r + .035) * math.cos(q), 0, r + (r + .035) * math.sin(q)) for q in a], "metal", col, up=(0, 1, 0)) if False else None
    bb, st, hd, hl = (-.06, 0, .28), (-.20, 0, .74), (.33, 0, .80), (.38, 0, .62); T([bb, st]); T([bb, hl], .016); T([(-.18, 0, .68), hd]); T([hd, hl], .018)
    for s in (-1, 1): T([(-.52, s * .05, r), (-.19, s * .015, .70)], .008); T([(-.52, s * .05, r), (-.07, s * .03, .28)], .009); T([(.40, s * .045, .56), (.46, s * .05, .42), (.52, s * .05, r)], .010)
    T([st, (-.23, 0, .83)], .012, (.6, .6, .6), "chrome"); m.box(-.36, -.12, -.07, .07, .83, .875, "rubber", (.10, .05, .025), b=.02); T([hd, (.31, 0, .92)], .011, (.6, .6, .6), "chrome"); T([(.20, -.28, .95), (.27, -.22, .955), (.31, 0, .93), (.27, .22, .955), (.20, .28, .95)], .010, (.6, .6, .6), "chrome"); [T([(.20, s * .28, .95), (.13, s * .29, .94)], .015, (.10, .05, .03), "rubber") for s in (-1, 1)]; m.push(Tm(-.06, .055, .28, rx=90)); m.lathe([(.09, 0), (.095, .004), (.09, .008)], "chrome", (.6, .6, .6), n=22); m.pop(); [T([(-.06, .06 * s, .28), (-.06 + .13 * s, .075 * s, .22 if s > 0 else .34)], .008, (.6, .6, .6), "chrome") or m.box(-.06 + .13 * s - .04, -.06 + .13 * s + .04, .075 * s, .075 * s + .09 * s, (.21 if s > 0 else .33), (.235 if s > 0 else .355), "rubber", (.04, .04, .04)) for s in (-1, 1)]; T([(-.52, .06, r + .035), (-.06, .06, .37)], .003, (.2, .18, .16)); T([(-.52, .06, r - .035), (-.06, .06, .19)], .003, (.2, .18, .16)); T([(-.08, .03, .28), (-.16, .20, .01)], .007, (.6, .6, .6), "chrome")
def bikeproto(k): return proto(f"bike{k}", bicycle, [(.30, .03, .025), (.03, .10, .20), (.05, .16, .09), (.62, .50, .30)][k % 4])
def pallet(m, seed=0):
    rg = RG(seed); C_ = lambda: np.array((.62, .52, .40)) * rg.uniform(.6, 1.0); [m.box(-.6, .6, y, y + .095, .105, .125, "planks", C_(), b=.002) for y in np.linspace(-.4, .305, 6)]; [m.box(x - .05, x + .05, -.4, .4, .02, .105, "planks", C_(), b=.002) for x in (-.55, 0, .55)]; [m.box(-.6, .6, y, y + .095, 0, .02, "planks", C_(), b=.002) for y in (-.4, -.05, .305)]
def dumpster(m):
    c = (.035, .12, .075); m.prism([(-.95, .18), (.95, .18), (.95, 1.25), (-.95, 1.25)], -.55, .55, "metal", c, back=True); [m.box(x - .03, x + .03, -.60, -.55, .2, 1.22, "metal", c, b=.004) for x in np.linspace(-.8, .8, 5)]; m.box(-1.0, 1.0, -.62, .60, 1.20, 1.27, "metal", c, b=.008); m.push(Tm(0, .58, 1.28, rx=-7)); [m.box(s * .49 - .47, s * .49 + .47, -1.2, 0, 0, .035, "rubber", (.03, .03, .03), b=.012) for s in (-1, 1)]; m.pop(); [m.box(s * 1.0 - .05, s * 1.0 + .05, -.4, .4, .75, .85, "metal", c, b=.008) for s in (-1, 1)]; [m.lathe([(.07, 0), (.08, .02), (.08, .14), (.07, .16)], "rubber", (.03, .03, .03), n=14, at=(x, y, 0)) for x in (-.8, .8) for y in (-.42, .42)]
def ashcan(m, k=0): m.lathe([(.21, .0), (.22, .03), (.24, .60), (.255, .605), (.255, .63)], "galv", (.55, .56, .56), n=26, cap=False); m.lathe([(.265, .61), (.27, .64), (.20, .70), (.05, .73), (.001, .73)], "galv", (.5, .51, .51), n=26, cap=False); [m.lathe([(r, z), (r + .008, z + .01), (r, z + .02)], "galv", (.5, .5, .5), n=26, cap=False) for r, z in ((.227, .2), (.232, .4))]; m.tube([(-.05, 0, .73), (-.04, 0, .77), (.04, 0, .77), (.05, 0, .73)], .008, "galv", (.5, .5, .5), n=6)
def workshop(m, bm, x0, x1, y0, y1, h, op):
    """inside of the garage: bench, tyres, tool boards, lift with a covered car"""
    f = lambda P: np.array((.42, .44, .40)) * (1 - .4 * fb(P, .8, 4))[:, None]; m.quad((x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0), "concrete", col=lambda P: np.array((.42, .40, .37)) * (1 - .5 * fb(P, .9, 5))[:, None], n=(8, 8)); m.quad((x0, y1, h), (x1, y1, h), (x1, y0, h), (x0, y0, h), "planks", (.5, .46, .4)); m.quad((x0, y1, 0), (x1, y1, 0), (x1, y1, h), (x0, y1, h), "pbrick", col=f, n=(6, 4)); m.quad((x0, y0, 0), (x0, y1, 0), (x0, y1, h), (x0, y0, h), "pbrick", col=f, n=(6, 4)); m.quad((x1, y1, 0), (x1, y0, 0), (x1, y0, h), (x1, y1, h), "pbrick", col=f, n=(6, 4)); a, e = op
    for i in range(4): y = y0 + 1.5 + i * 1.7; m.box(x0, x1, y - .06, y + .06, h - .25, h, "oak", (.45, .35, .26)); (i % 2 == 0) and (m.box(a + .8, a + 2.2, y - .05, y + .05, h - .42, h - .36, "metal", (.7, .7, .68)), m.tube([(a + .85, y, h - .44), (a + 2.15, y, h - .44)], .016, "emitcool", n=8), lamp(m, a + 1.5, y, h - .6, 2200, 4200, 7, mw=bm))
    m.box(x0 + .1, x1 - .1, y1 - .75, y1 - .05, .82, .88, "oak", (.42, .32, .22)); [m.box(x - .04, x + .04, y1 - .72, y1 - .1, 0, .82, "oak", (.4, .3, .2)) for x in np.linspace(x0 + .2, x1 - .2, 4)]; m.box(x0 + .5, x1 - .8, y1 - .04, y1 - .01, 1.2, 2.3, "ply", (.7, .6, .45)); rg = RG(3)
    for i in range(22): x = x0 + .7 + (x1 - x0 - 1.8) * rg.random(); z = rg.uniform(1.3, 2.0); l = rg.uniform(.12, .34); m.box(x - .012, x + .012, y1 - .06, y1 - .04, z, z + l, "galv" if rg.random() < .6 else "iron", (.5, .5, .5)); m.box(x - .03, x + .03, y1 - .065, y1 - .04, z + l - .04, z + l, "satin", [(.5, .04, .03), (.05, .05, .05), (.6, .4, .05)][i % 3])
    for i in range(3):
        for j in range(5 - i): m.push(Tm(x1 - .45, y0 + 1.2 + i * .9, .10 + j * .2)); m.lathe([(.18, -.09), (.31, -.10), (.335, -.05), (.335, .05), (.31, .10), (.18, .09)], "rubber", (.03, .03, .03), n=26, cap=False); m.pop()
    m.box(x0 + .2, x0 + .8, y0 + 1., y0 + 1.45, 0, 1.05, "gloss", (.40, .03, .025), b=.02); [m.box(x0 + .23, x0 + .77, y0 + .985, y0 + 1., z, z + .012, "chrome", (.7, .7, .7), b=0) for z in np.linspace(.15, .95, 6)]; shrouded(m, (a + e) / 2, y0 + 3.6, .0)
def shrouded(m, x, y, z, L=4.5, W=1.75, H_=1.42, rz=90, col=(.36, .35, .31), mt="linen", seed=1):
    """car under a canvas cover: closed skin over a car shaped height field"""
    U, V = np.meshgrid(np.linspace(-1, 1, 61), np.linspace(-1, 1, 33)); body = np.interp(U.ravel(), [-1, -.93, -.6, -.38, .28, .52, .93, 1], [.45, .84, .95, 1.42, 1.42, 1.0, .86, .5]).reshape(U.shape) * H_ / 1.42; e = np.abs(V); sh = np.where(e < .70, 1, 1 - ((e - .70) / .30) ** 2 * .30); Z = body * sh; edge = (np.abs(U) > .985) | (e > .985); Z = np.where(edge, .10, Z); Z = Z - .05 * np.abs(np.sin(U * 13 + V * 3)) * (e > .6) * (1 - edge); n = vn(np.c_[U.ravel() * 6, V.ravel() * 3, 0 * U.ravel()], 1., seed).reshape(U.shape); P = np.c_[(U * L / 2 * np.where(edge, 1.01, 1)).ravel(), (V * W / 2 * (1 - .10 * np.clip((Z - .85), 0, 1)) * np.where(edge, 1.03, 1)).ravel(), (Z - .03 * n).ravel()]; m.push(Tm(x, y, z, rz=rz)); m.add(P, gridf(61, 33), mt, col=np.array(col) * (.75 + .4 * n.ravel()[:, None]), sm=True); [m.lathe([(.30, -.08), (.33, -.06), (.33, .06), (.30, .08)], "rubber", (.03, .03, .03), n=20, cap=True) if False else (m.push(Tm(a, s * .78, .32, rx=90)), m.lathe([(.18, -.09), (.31, -.09), (.33, -.05), (.33, .05), (.31, .09), (.18, .09)], "rubber", (.03, .03, .03), n=22, cap=True), m.pop()) for a in (-1.35, 1.35) for s in (-1, 1)]; m.pop()
