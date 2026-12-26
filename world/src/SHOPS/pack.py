"""Fewer materials. Called by kit.Shop.save(), nothing looks different afterwards.
tints(): materials that differ only in their tint become one, the tint moves into the Col colours of the mesh.
sheets(): the pictures of downloaded models (BR_*) go together onto 4096 sheets AREA_pkN, their UVs move with them."""
import bpy, os, sys, json, hashlib, numpy as np
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + "/pylib"); import uemat
ROOT = uemat.ROOT; OUT = ROOT + "/assets/conv/pack"; SIZE, CAP = 4096, 1024
def _tile(m): return json.loads(m["tile"]) if m and m.get("ue") == "tile" else None
def _mi(me): a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("material_index", a); return a
def _tot(me): a = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get("loop_total", a); return a
def _uv(me): a = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].uv.foreach_get("vector", a); return a.reshape(-1, 2)
def _col(me):
    """corner colours, made when the mesh has none"""
    z = me.color_attributes.get("Col")
    if z is None: return np.ones((len(me.loops), 4), np.float32)
    c = np.empty(len(z.data) * 4, np.float32); z.data.foreach_get("color", c); c = c.reshape(-1, 4)
    if z.domain == "CORNER": return c
    vi = np.empty(len(me.loops), np.int32); me.loops.foreach_get("vertex_index", vi); return c[vi]
def _setcol(me, c):
    z = me.color_attributes.get("Col")
    if z is not None and (z.domain != "CORNER" or z.data_type != "FLOAT_COLOR"): me.color_attributes.remove(z); z = None
    if z is None: z = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
    z.data.foreach_set("color", np.clip(c, 0, 1).astype(np.float32).ravel())
def _slots(me):
    """same material twice in the list -> once"""
    ms = list(me.materials); seen = {}; mp = np.array([seen.setdefault(m, len(seen)) for m in ms] or [0], np.int32)
    if len(seen) == len(ms): return
    mi = mp[np.minimum(_mi(me), len(ms) - 1)]; me.materials.clear(); [me.materials.append(m) for m in seen]; me.polygons.foreach_set("material_index", mi)
def tints(meshes, keep=("floor", "tile", "rug", "collider")):
    G = {}; used = {m for me in meshes for m in me.materials if m}
    for m in sorted(used, key=lambda m: m.name):
        d = _tile(m)
        if not d or d.get("parent") or any(k in m.name for k in keep): continue
        t = d.pop("tint"); d.pop("var", 0); d.pop("var_size", 0); G.setdefault(json.dumps(d, sort_keys=True), []).append((m, np.array(t, float)))
    to = {}
    for g in G.values():
        if len(g) < 2: continue
        top = np.max([t for _, t in g], 0); m0 = max(g, key=lambda x: x[1].sum())[0]; d = json.loads(m0["tile"]); d["tint"] = [float(x) for x in top]; c = m0.copy(); c.name = m0.name + "_x"; c["tile"] = json.dumps(d); bm = c.node_tree.nodes.get(json.loads(c["col_nodes"])[0]); [i for i in bm.inputs if i.type == "RGBA"][1].default_value = (*top, 1)      # base x tint
        for m, t in g: to[m] = (c, t / np.maximum(top, 1e-9), bool(m.get("has_col")))
    for me in meshes:
        hit = [i for i, m in enumerate(me.materials) if m in to]
        if not hit: continue
        ix = np.repeat(_mi(me), _tot(me)); c = _col(me)
        for i in hit: q, f, _ = to[me.materials[i]]; c[ix == i, :3] *= f; me.materials[i] = q
        _setcol(me, c); _slots(me)
    return len(to), len({c for c, _, _ in to.values()})
def _cells(sizes):
    """squares of powers of two onto sheets, biggest first, along a Z curve: always fits without gaps -> [(sheet, x, y)]"""
    u = min(sizes); n = SIZE // u; pos = 0; out = []
    for s in sizes:
        k = (s // u) ** 2; pos = -(-pos // k) * k; sh, q = divmod(pos, n * n); x = y = 0
        for b in range(16): x |= (q >> (2 * b) & 1) << b; y |= (q >> (2 * b + 1) & 1) << b
        out.append((sh, x * u, y * u)); pos += k
    return out
def _place(area, want):
    """a picture keeps its place for ever: an export that still waits for its import must find the sheet it was made with. want = [(name, size)] biggest first -> [(sheet, x, y)]"""
    f = f"{OUT}/{area}.layout.json"
    if not os.path.exists(f): lay = {n: [*c, s] for (n, s), c in zip(want, _cells([s for _, s in want]))}
    else:
        lay = json.load(open(f)); u = 64; N = SIZE // u; occ = {}
        def grid(k): return occ.setdefault(k, np.zeros((N, N), bool))
        for sh, x, y, s in lay.values(): grid(sh)[y // u:(y + s) // u, x // u:(x + s) // u] = True
        for n, s in want:
            if n in lay and lay[n][3] == s: continue
            k = s // u; sh = 0
            while True:
                g = grid(sh); q = next(((x, y) for y in range(0, N, k) for x in range(0, N, k) if not g[y:y + k, x:x + k].any()), None)
                if q: break
                sh += 1
            g[q[1]:q[1] + k, q[0]:q[0] + k] = True; lay[n] = [sh, q[0] * u, q[1] * u, s]
    json.dump(lay, open(f, "w")); return [tuple(lay[n][:3]) for n, _ in want]
def sheets(area, meshes, cap=CAP):
    from PIL import Image; Image.MAX_IMAGE_PIXELS = None
    ext = {}
    for me in meshes:
        if not me.uv_layers: continue
        ix = uv = None
        for i, m in enumerate(me.materials):
            d = _tile(m) if m and m.name.startswith("BR_") else None
            if not d or d.get("parent"): continue
            if ix is None: ix = np.repeat(_mi(me), _tot(me)); uv = _uv(me)
            a = uv[ix == i] * d["tile"]; e = ext.setdefault(m, [d, 9., -9., len(a)])
            if len(a): e[1] = min(e[1], float(a.min())); e[2] = max(e[2], float(a.max()))
    it = []
    for m, (d, lo, hi, _) in ext.items():
        f = d.get("base")
        if lo < -.02 or hi > 1.02 or not f: continue
        with Image.open(f) as im: s = max(im.size)
        if s <= 2048: it.append((m, d, max(64, min(s, 2048 if s > cap * 1.5 and m.get("big") else cap))))
    if len(it) < 3: return 0, 0
    it.sort(key=lambda x: (-x[2], x[0].name)); os.makedirs(OUT, exist_ok=True); ce = _place(area, [(x[0].name, x[2]) for x in it]); ns = max(c[0] for c in ce) + 1
    key = hashlib.md5(json.dumps([[d, s, c, os.path.getmtime(d["base"])] for (m, d, s), c in zip(it, ce)], sort_keys=True).encode()).hexdigest(); kf = f"{OUT}/{area}.key"; fresh = os.path.exists(kf) and open(kf).read() == key
    pad = lambda s: max(2, s // 128)
    if not fresh:
        def cell(j):
            (m, d, s), k = it[j], ce[j]; p = pad(s); r = {}; w = s - 2 * p
            def g(f, mode):
                with Image.open(f) as im: return np.asarray(im.convert(mode).resize((w, w), Image.LANCZOS), np.float32) / 255
            b = g(d["base"], "RGB"); t = np.array(d["tint"])
            if abs(t - 1).max() > .004: l = np.where(b < .04045, b / 12.92, ((b + .055) / 1.055) ** 2.4) * t; l = np.clip(l, 0, 1); b = np.where(l < .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055)
            o = g(d["orm"], "RGB") if d.get("orm") else np.ones((w, w, 3), np.float32) * [1, .6, 0]; o = np.stack([o[..., 0], np.clip(o[..., 1] * d["rough_mul"] + d["rough_add"], 0, 1), o[..., 2] * d["metal"]], -1); q = g(d["n"], "RGB") if d.get("n") else np.ones((w, w, 3), np.float32) * [.5, .5, 1]
            if abs(d.get("bump", 1) - 1) > .01: q = np.concatenate([(q[..., :2] - .5) * d["bump"] + .5, q[..., 2:]], -1)
            for c, a in (("base", b), ("orm", o), ("n", q)): r[c] = np.pad((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8), ((p, p), (p, p), (0, 0)), "edge")
            return j, r
        S = {(k, c): np.full((SIZE, SIZE, 3), v, np.uint8) for k in range(ns) for c, v in (("base", 128), ("orm", (255, 160, 0)), ("n", (128, 128, 255)))}
        with ThreadPoolExecutor(6) as ex:
            for j, r in ex.map(cell, range(len(it))): sh, x, y = ce[j]; s = it[j][2]; [S[sh, c].__setitem__((slice(y, y + s), slice(x, x + s)), r[c]) for c in r]
            list(ex.map(lambda kc: Image.fromarray(S[kc]).save(f"{OUT}/{area}_pk{kc[0]}_{kc[1]}.png", compress_level=1), list(S)))
        open(kf, "w").write(key)
    new = []
    for k in range(ns): q = uemat.tile(f"PK_{area}_{k}", files={c: f"{OUT}/{area}_pk{k}_{c}.png" for c in ("base", "orm", "n")}, size=1, var=.04); new.append(q)
    to = {m: (new[c[0]], c, s, d["tile"]) for (m, d, s), c in zip(it, ce)}
    for me in meshes:
        hit = [i for i, m in enumerate(me.materials) if m in to]
        if not hit: continue
        ix = np.repeat(_mi(me), _tot(me)); uv = _uv(me)
        for i in hit:
            q, (sh, x, y), s, t = to[me.materials[i]]; p = pad(s); k = ix == i; a = np.clip(uv[k] * t, 0, 1); uv[k] = np.stack([(x + p + a[:, 0] * (s - 2 * p)) / SIZE, 1 - (y + p + (1 - a[:, 1]) * (s - 2 * p)) / SIZE], 1); me.materials[i] = q
        me.uv_layers[0].uv.foreach_set("vector", uv.astype(np.float32).ravel()); _slots(me)
    return len(it), ns
def run(area, meshes):
    a = sheets(area, meshes); b = tints(meshes)
    for q in [m for m in bpy.data.materials if m.name.startswith(f"PK_{area}_") and m.users and m.get("ue") == "tile"]:      # tones painted on fruit must show in Cycles as well; whoever has none gets white
        us = [me for me in meshes if q.name in [z.name for z in me.materials if z]]
        if any(me.color_attributes.get("Col") for me in us) and not q.get("colon"): uemat.use_col(q); q["colon"] = 1; [_setcol(me, _col(me)) for me in us if me.color_attributes.get("Col") is None]
    print(f"BY pack {area}: {a[0]} model materials -> {a[1]} sheets, {b[0]} tints -> {b[1]}")
