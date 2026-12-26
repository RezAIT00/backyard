"""Packs the textures of small brought models (BR_* tile materials whose UVs stay inside one picture) into shared 4096 sheets, so that thirty materials become one or two. Called by build.py at the end of a full build"""
import bpy, json, os, numpy as np, bring, uemat
from kit import RT
S, G = 4096, 8
def lin(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)
def srgb(a): return np.where(a <= .0031308, a * 12.92, 1.055 * np.maximum(a, 0) ** (1 / 2.4) - .055)
def pad(a, g): return np.pad(a, ((g, g), (g, g), (0, 0)), mode="edge")
def pic(path, cap, cs):
    im = bpy.data.images.load(path, check_existing=False); im.colorspace_settings.name = cs; a = bring._read(im, cap)[..., :3]; bpy.data.images.remove(im); return a
def glass():
    """the many glass materials of brought models become three"""
    k = {}
    for me in {o.data for o in bpy.data.objects if o.type == "MESH"}:
        for i, m in enumerate(me.materials):
            if not m or not m.name.startswith("BR_") or m.get("ue") != "glass": continue
            p = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"].default_value; q = "clear" if min(p[:3]) > .6 else "wine" if p[0] > .3 else "dark"
            if q not in k: k[q] = uemat.glass("TOWN_glass_" + q, rough=.05, col=dict(clear=(.95, .95, .93), wine=(.55, .06, .05), dark=(.06, .06, .06))[q])
            me.materials[i] = k[q]
def run(limit=1.02):
    glass()
    ms = {m.name: m for m in bpy.data.materials if m.name.startswith("BR_") and m.get("ue") == "tile"}; use = {n: [] for n in ms}; bad = {}; big = {}
    for me in {o.data for o in bpy.data.objects if o.type == "MESH"}:
        k = [m.name if m else "" for m in me.materials]
        if not any(n in ms for n in k): continue
        uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get("uv", uv); uv = uv.reshape(-1, 2); mi = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", mi); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", lt); lm = np.repeat(mi, lt); pi = np.repeat(np.arange(len(lt)), lt)
        lo = np.full((len(lt), 2), 9e9); np.minimum.at(lo, pi, uv); sh = np.floor(lo + 1e-3); uv = uv - sh[pi]       # every face back into the first picture
        sz = max(me.vertices[i].co.length for i in range(0, len(me.vertices), max(1, len(me.vertices) // 200)))
        for i, n in enumerate(k):
            q = lm == i
            if n not in ms or not q.any(): continue
            if not json.loads(ms[n]["tile"]).get("base"): uv[q] = .5                # plain colour: any point of the cell does
            if uv[q].max() > limit: bad[n] = float(uv[q].max())
            use[n].append((me, i, q, uv)); big[n] = max(big.get(n, 0), sz)
    todo = []
    for n, m in ms.items():
        if n in bad or not use[n]: continue
        t = json.loads(m["tile"]); w = max([bpy.data.images.load(t[c], check_existing=True).size[0] for c in ("base",) if t.get(c)] or [64]); todo.append((min(w, 256 if big[n] < .13 else 512 if big[n] < .50 else 1024, S) if t.get("base") else 64, n, t))
    todo.sort(key=lambda a: (-a[0], a[1])); sheets = []; pos = {}; x = y = h = 0; k = 0
    for s, n, t in todo:                                              # shelves, biggest first
        if x + s > S: x, y = 0, y + h; h = 0
        if y + s > S: x = y = h = 0; k += 1
        pos[n] = (k, x, y, s); x += s; h = max(h, s)
    import hashlib; sig = hashlib.md5(json.dumps([(s, n, t, pos[n]) for s, n, t in todo], sort_keys=True).encode()).hexdigest(); sf = f"{RT}/assets/town/town_atlas.sig"; same = os.path.exists(sf) and open(sf).read() == sig
    for k in range(k + 1 if todo else 0):
        p = f"{RT}/assets/town/town_atlas{k}"; mk = lambda: sheets.append(uemat.tile(f"TOWN_atlas{k}", files=dict(base=p + "_base.png", orm=p + "_orm.png", n=p + "_n.png"), size=1, var=.03))
        if same: mk(); continue
        A = np.full((S, S, 3), .5, np.float32); O = np.ones((S, S, 3), np.float32) * (1, .7, 0); N = np.ones((S, S, 3), np.float32) * (.5, .5, 1)
        for s, n, t in todo:
            if pos[n][0] != k: continue
            _, x, y, s = pos[n]; q = s - 2 * G; f = lambda key, cs, d: d if not t.get(key) else pic(t[key], s, cs); r = lambda a: pad(a[(np.arange(q) * a.shape[0] // q)][:, np.arange(q) * a.shape[1] // q], G)
            A[y:y + s, x:x + s] = srgb(np.clip(lin(r(f("base", "sRGB", np.ones((4, 4, 3), np.float32)))) * np.array(t["tint"]), 0, 1)); o = r(f("orm", "Non-Color", np.array([[[1, .6, 0]]], np.float32))).copy(); o[..., 1] = np.clip(o[..., 1] * t["rough_mul"] + t["rough_add"], 0, 1); O[y:y + s, x:x + s] = o; N[y:y + s, x:x + s] = r(f("n", "Non-Color", np.array([[[.5, .5, 1]]], np.float32)))
        bring._save(A, p + "_base.png", True); bring._save(O, p + "_orm.png", False); bring._save(N, p + "_n.png", False); mk()
    open(sf, "w").write(sig); new = {}
    for n, (k, x, y, s) in pos.items():
        for me, i, q, uv in use[n]: uv[q] = (np.array([x, y]) + G + np.clip(uv[q], 0, 1) * (s - 2 * G)) / S; new[me.name] = (me, uv); me.materials[i] = sheets[k]
    for me, u in new.values(): me.uv_layers[0].data.foreach_set("uv", u.astype(np.float32).ravel())
    print("T atlas:", len(pos), "materials on", len(sheets), "sheets, left alone:", {n: round(v, 1) for n, v in bad.items()}, flush=True)
