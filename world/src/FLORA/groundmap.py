"""groundmap.py HOME|STORE     height of the ground the game really has (everything but plants), one ray per 2.5 cm -> assets/flora/out/ground_PATCH.npz. scatter.save() sets every plant on it. Run again when WORLD, STREET or TOWN changed the ground:
cd unreal/tools; python q.py chk --max 900 -- ../../assets/WORLD_py/Scripts/python.exe -X utf8 ../../world/src/FLORA/groundmap.py HOME"""
import re, sys, numpy as np, time
R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/WORLD/inspect"); sys.path.insert(0, R + "/world"); sys.path.insert(0, R + "/world/src/FLORA"); import load, plan
P = sys.argv[1]; s0 = load.sources; load.sources = lambda p, n: [q for q in s0(p, n) if not q[4]]; W, t = load.load(P); lo, hi = [np.array(x, float) for x in load.BOX[P]]; ST = .025; t0 = time.time()
x = np.arange(lo[0] + ST / 2, hi[0], ST); y = np.arange(lo[1] + ST / 2, hi[1], ST); Z = np.empty((len(y), len(x)), "f4"); N = np.empty((len(y), len(x)), "i2"); D = np.array([0., 0, -1])
plant = np.array(W["plant"])
for a in range(0, len(y), 200):
    Y, X = np.meshgrid(y[a:a + 200], x, indexing="ij"); g = np.asarray(plan.z(X.ravel(), Y.ravel())); O = np.c_[X.ravel(), Y.ravel(), g + .45]; d, tri, ins = t.ray(O, np.tile(D, (len(O), 1)), 6.); h = ins >= 0; m = np.where(h, t.tmesh[np.maximum(ins, 0)], -1)
    Z[a:a + 200] = np.where(h, O[:, 2] - d, np.nan).reshape(Y.shape); N[a:a + 200] = m.reshape(Y.shape)
# a chair seat, a bicycle bar, a table is no paving: where the ray stopped on something that stands in the soil's way, look for the soil below it. Air of more than CLEAR between the two = grass grows there (HOME 74). A wheel, a foot, a solid base still cuts
import foot; CLEAR = .07; soil = np.array([bool(foot.SOIL.search(str(n))) for n in W["names"]] + [False]); jj, ii = np.nonzero(~soil[N] & (N >= 0)); G0 = np.asarray(plan.z(x[ii], y[jj])); built = np.array([bool(re.search(r"kerb|base|wall|floor|slab|walk|drive|step|road|deck|porch|path|fence|house|skirt|_r_", str(n), re.I)) for n in W["names"]] + [True]); k = (Z[jj, ii] > G0 + .10) & ~built[N[jj, ii]]; jj, ii, G0 = jj[k], ii[k], G0[k]; n = len(jj); down = np.tile(D, (n, 1)).astype(float)
def up(tri, ins): c = t.corners(tri, ins); return np.cross(c[:, 1] - c[:, 0], c[:, 2] - c[:, 0])[:, 2]
q = np.random.default_rng(1).choice(len(y) * len(x), 4000); _, tr_, in_ = t.ray(np.c_[x[q % len(x)], y[q // len(x)], np.full(4000, 2.)], np.tile(D, (4000, 1)), 9.); h = in_ >= 0; sg = np.sign(np.median(np.sign(up(tr_[h], in_[h]))))
top = Z[jj, ii].astype(float); last = top.copy(); face = np.ones(n); zs = np.full(n, np.nan); ms = np.full(n, -1); act = np.arange(n); cur = top - .0015
for _ in range(24):
    d, tri, ins = t.ray(np.c_[x[ii[act]], y[jj[act]], cur[act]], down[act], 1.5); h = ins >= 0; act, d, tri, ins = act[h], d[h], tri[h], ins[h]
    if not len(act): break
    z = cur[act] - d; m = t.tmesh[ins]; g = soil[m]; zs[act[g]] = z[g]; ms[act[g]] = m[g]; o = ~g; last[act[o]] = z[o]; face[act[o]] = (up(tri, ins) * sg)[o]; act = act[o]; cur[act] = z[o] - .0015
sheet = np.array([bool(re.search(r"chair|bench|bike|bicycle|table|stool|swing|barrow|tricycle", str(n), re.I)) for n in W["names"]] + [False])[N[jj, ii]]      # webbing, slats and seats are often one sheet without a lower side
free = np.isfinite(zs) & (last - zs > CLEAR) & ((face < 0) | sheet) & (np.abs(zs - G0) < .15); Z[jj[free], ii[free]] = zs[free]; N[jj[free], ii[free]] = ms[free]; print(f"under things: {n} cells looked at, {free.sum()} are soil with air above ({free.sum() * ST * ST:.1f} m2)")
np.savez(f"{R}/assets/flora/out/ground_{P}.npz", x0=x[0], y0=y[0], st=ST, z=Z, n=N, names=np.array(W["names"])); print("ground map", Z.shape, f"{time.time() - t0:.0f} s, no ground {np.isnan(Z).mean() * 100:.2f} %")
if P == "HOME":
    for xx in (-9., 3., 12.):
        i = int((xx - x[0]) / ST); print("x", xx)
        for yy in np.r_[np.arange(-19.6, -16.6, .1), np.arange(-28.6, -26.8, .1)]: j = int((yy - y[0]) / ST); print(f"  y {yy:7.2f} real {Z[j, i]:7.3f} plan {float(plan.z(np.array([xx]), np.array([yy]))[0]):7.3f} {W['names'][N[j, i]] if N[j, i] >= 0 else '-'}")
