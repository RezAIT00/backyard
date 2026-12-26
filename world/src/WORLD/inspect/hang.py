"""hang.py HOME|STORE|MILL [step=.12]   which plants hang too low over ground where one walks or drives: pavement and drives 2.4 m, road 3.0 m (4.3 m on Mill Road and Main Street), looking up from a net of points. One line per plant: its place, lowest leaf, over what, how much area. Processor only; start through q.py nul. Writes checks/WORLD/inspect/hang_NAME.txt"""
import sys, os, subprocess, tempfile, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); N = sys.argv[1]; st = float(next((a[5:] for a in sys.argv if a.startswith("step=")), .12))
box = dict(HOME=[(-24, -30, -3, 24, -13, 9)], STORE=[(92, -296, -8, 142, -268, 6)], MILL=[(240, -60, -6, 285, -20, 9), (255, -110, -7, 290, -60, 8), (262, -165, -8, 300, -110, 8), (270, -220, -9, 306, -165, 7), (278, -268, -9, 312, -220, 7)])[N]; out = {}
def net(b):
    """points on road, pavement and drives, their height: needs shapely, so in the other Python"""
    x, y = np.meshgrid(np.arange(b[0], b[3], st), np.arange(b[1], b[4], st)); x, y = x.ravel(), y.ravel(); r = shapely.contains_xy(S.C, x, y); p = shapely.contains_xy(S.PV, x, y) & ~r; dv = np.zeros(len(x), bool)
    for d in S.DRIVES: dv |= np.hypot(x - d["x"], y - d["y"]) < d.get("w", 3.) / 2 + .4
    k = r | p | dv; x, y, r, p = x[k], y[k], r[k], p[k]; return x, y, np.asarray(plan.z(x, y), float), np.where(r, 0, np.where(p, 1, 2))
if len(sys.argv) > 2 and sys.argv[2] == "net":
    sys.path[:0] = [H + "/..", H + "/../../.."]; o = sys.argv[3]; sys.argv = ["x"]; import shapes as S, shapely, plan; np.savez(o, **{f"{i}_{j}": a for i, b in enumerate(box) for j, a in enumerate(net(b))}); sys.exit()
sys.path[:0] = [H]; import load, checks as K
tmp = os.path.join(tempfile.gettempdir(), f"hang_{N}.npz"); subprocess.run(["C:/Python314/python.exe", "-X", "utf8", "-W", "ignore", os.path.abspath(__file__), N, "net", tmp, f"step={st}"], check=True, env={k: v for k, v in os.environ.items() if k not in ("__PYVENV_LAUNCHER__", "PYTHONHOME", "PYTHONPATH", "VIRTUAL_ENV")}); G = np.load(tmp)
lv = open(load.ROOT + "/board/hero/.HOME.levels").read().split(); lv2 = open(load.ROOT + "/board/hero/.STORE.levels").read().split(); keep = [l for l in dict.fromkeys(lv + lv2) if l.startswith("FL_") or l in ("TREES", "PLANTS", "YARD")]
load.levels = lambda p: keep
for i_, b in enumerate(box):
    W, t = load.load("HOME" if N != "STORE" else "STORE", (b[:3], b[3:])); s = K.Scene(W, t); x, y, z, kd = (G[f"{i_}_{j}"] for j in range(4)); r = kd == 0; kind = np.array(["road", "pavement", "drive"])[kd]; lim = np.where(r, 4.3 if N != "HOME" else 3.0, 2.4); a = np.full(len(x), .5); go = np.arange(len(x))      # from .5 m: grass and the lowest twigs beside the edge are no branches
    for deep in range(3):
        d, tr, ins = t.ray(np.c_[x[go], y[go], z[go] + a[go]], np.tile([0, 0, 1.], (len(go), 1)), 6.); g = np.isfinite(d) & (a[go] + d < lim[go])
        for i, di, ti, ii in zip(go[g], d[g], tr[g], ins[g]):
            nm = s.name(t.base[ii] + t.tc[ti])
            if ":M_" in nm: continue                                            # coarse stand-ins of trees for reflections, never seen themselves
            c = np.asarray(t.M[ii]).reshape(3, 4)[:, 3]; h = a[i] + di; q = out.setdefault((nm, round(float(c[0]), 1), round(float(c[1]), 1), kind[i]), [9., 0, 0, 0]); q[1] += 1 if deep == 0 else 0
            if h < q[0]: q[0], q[2], q[3] = h, x[i], y[i]
        a[go[g]] += d[g] + .02; go = go[g]
L = sorted(((v, k) for k, v in out.items() if v[1] * st * st > .05), key=lambda q: q[0][0]); f = open(f"{load.ROOT}/checks/WORLD/inspect/hang_{N}.txt", "w"); f.write(f"{N}: plants lower than 2.4 m over pavement and drives, {3.0 if N == 'HOME' else 4.3} m over the road\nlowest m | over | lowest at x y | area m2 | plant | its place x y\n")
for v, k in L: f.write(f"{v[0]:.2f} | {k[3]} | {v[2]:.1f} {v[3]:.1f} | {v[1] * st * st:.1f} | {k[0]} | {k[1]} {k[2]}\n")
f.close(); print(len(L), "plants in", N); print(open(f.name).read()[:3500])
