"""look.py: the hero house in Cycles with the film's sun, sky and exposure, the real street round it and FLORA's real plants. FLORA's cyc.py (frozen copy cyc_flora.py) loads all that, I add my blend.
  cd unreal/tools; ./bl.sh - ../../world/src/STREET/hero/look.py [view ...] [w=1280] [s=96] [ev=0] [plants=0] [blend=PATH] [pre=r1_] [old=1]      -> checks/STREET/hero/PRE+view.jpg"""
import sys, json, math, os; ROOT = "C:/Backyard"; H = ROOT + "/world/src/STREET/hero"; sys.path[:0] = [ROOT + "/world", H]
import plan, numpy as np; av = sys.argv[sys.argv.index("--") + 1:]; KV = dict(a.split("=", 1) for a in av if "=" in a); W = [a for a in av if "=" not in a]
exec(open(H + "/views.py").read()); OUT_ = ROOT + "/checks/STREET/hero"; os.makedirs(OUT_, exist_ok=True)
def cam(n, x, y, tx, ty, tz, hf=66., h=1.68, ev=-2.6): z = float(plan.z(x, y)) + h; d = (tx - x, ty - y, float(plan.z(tx, ty)) + tz - z); return dict(name=KV.get("pre", "") + n, pos=[x, y, z], fwd=list(d), up=[0, 0, 1], hfov=hf, ev=ev)
S = [cam(k, *v) for k, v in VIEWS.items() if not W or k in W]
PL = json.load(open(ROOT + "/world/src/STREET/S5_plants.json"))["plants"] if os.path.exists(ROOT + "/world/src/STREET/S5_plants.json") else []
job = dict(out=OUT_, world=[] if KV.get("street") == "0" else ["WORLD", "STREET", "FRONT"], box=[-30, -52, 28, -14.5], plant=[] if KV.get("plants") == "0" else ["FL_STREET", "FL_JOINT", "FL_FRONT", "FL_HERO_HOME"], far=26, put=[p[:6] for p in PL] if KV.get("plants") != "0" else [], shots=S)
json.dump(job, open(H + "/job.json", "w"))
def INLOT(P): return (P[:, 0] > -13) & (P[:, 0] < 11.0) & (P[:, 1] < -29.62) & (P[:, 1] > -50)
def PAVED(P): return np.any([(P[:, 0] > a) & (P[:, 0] < c) & (P[:, 1] > b) & (P[:, 1] < d) for a, b, c, d in NOGRASS], axis=0)
def KEEP(mesh, X):
    P = X[:, :3, 3]; k = INLOT(P)
    if KV.get("old"): return X
    return X[~(k & (PAVED(P) if mesh[0] == "G" else np.ones(len(P), bool)))]
def USE(A, n): return not (A == "STREET" and (("_S5" in n and not KV.get("old")) or not any(q in n for q in ("S4", "S5", "S6", "N5", "_A_")) or "_r_" in n))
def MINE():
    import uemat; b_ = KV.get("blend", ROOT + "/world/blend/HH_S5.blend")
    if os.path.exists(b_) and not KV.get("old"):
        with bpy.data.libraries.load(b_) as (a, b): b.collections = [c for c in a.collections if c == "HH_S5"]
        c = b.collections[0]; sc.collection.children.link(c); used = {s for o in c.objects if o.type == "MESH" for s in o.data.materials if s}
        hascol = {s.name for o in c.objects if o.type == "MESH" and "Col" in o.data.color_attributes for s in o.data.materials if s}
        for m in used:
            if m.get("ue") != "glass" and m.name in hascol:
                try: uemat.use_col(m)
                except Exception: colmul(m)
        for o in c.objects:
            if o.get("ue_hidden"): o.hide_render = True
        say("mine", len(c.objects), "objects", sum(len(o.data.polygons) for o in c.objects if o.type == "MESH"), "faces")
    for m in bpy.data.materials:                                            # thin sheet of glass: mirror by angle, the rest straight through, like M_Glass in Unreal
        if m.get("ue") != "glass" and not m.name.startswith("g_"): continue
        t = m.node_tree; L = t.links; dk = "screen" in m.name; t.nodes.clear(); o = N(t, "OutputMaterial"); fr = N(t, "Fresnel"); fr.inputs[0].default_value = 1.52; ml = N(t, "Math", operation="MULTIPLY"); ml.inputs[1].default_value = 1.75; L.new(fr.outputs[0], ml.inputs[0]); gl = N(t, "BsdfGlossy"); gl.inputs["Roughness"].default_value = .012; tr = N(t, "BsdfTransparent"); tr.inputs[0].default_value = (.93, .96, .945, 1); mx = N(t, "MixShader"); L.new(ml.outputs[0], mx.inputs[0]); L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        if dk: tr.inputs[0].default_value = (1, 1, 1, 1); df = N(t, "BsdfDiffuse"); df.inputs[0].default_value = (.05, .052, .055, 1); ml.operation = "ADD"; fr.inputs[0].default_value = 1.05; ml.inputs[1].default_value = .42; L.new(df.outputs[0], mx.inputs[2])
def colmul(m):
    t = m.node_tree; p = next((n for n in t.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if not p: return
    q = p.inputs["Base Color"]; at = N(t, "Attribute", attribute_name="Col"); src = q.links[0].from_socket if q.links else None; c = mix(t, src if src else tuple(q.default_value[:3]), at.outputs[0]); t.links.new(c, q)
T = open(H + "/cyc_flora.py").read()
def rep(a, b): 
    global T
    assert T.count(a) == 1, (T.count(a), a); T = T.replace(a, b)
rep("        if len(X):\n            o = proto(q[\"mesh\"])", "        X = KEEP(q['mesh'], X)\n        if len(X):\n            o = proto(q[\"mesh\"])")
rep('if r["name"].startswith("WF_") or', 'if not USE(A, r["name"]) or r["name"].startswith("WF_") or')
rep('cam = bpy.data.cameras.new("R")', 'MINE(); cam = bpy.data.cameras.new("R")')
sys.argv = sys.argv[:sys.argv.index("--") + 1] + [H + "/job.json"] + [f"{k}={v}" for k, v in KV.items() if k in ("w", "s", "ev")]
exec(compile(T, "cyc", "exec"))
