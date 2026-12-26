"""jointfit.py HOME|STORE ...   every weed of world/weeds.json that lies in a measured patch goes into a joint, a crack or the edge of the paving that is REALLY there (rays 1 cm apart, 30 cm round the weed) -> assets/flora/out/jointfit.json {index: [x, y, z of the joint's floor, degrees the joint runs, share of 34 cm in it, z of the slabs, slope x, slope y, 1 joint 0 soil] or null = no joint near, no weed}. plantings.py joints reads it. Run after WORLD, STREET or TOWN laid new paving.
cd unreal/tools; python q.py chk --max 600 -- ../../assets/WORLD_py/Scripts/python.exe -X utf8 ../../world/src/FLORA/jointfit.py HOME STORE"""
import sys, json, os, numpy as np, time
R = "C:/Backyard"; [sys.path.insert(0, R + p) for p in ("/world", "/world/src/FLORA", "/world/src/WORLD/inspect")]; import load, foot
F = R + "/assets/flora/out/jointfit.json"; O = json.load(open(F)) if os.path.exists(F) else {}; A = np.array([w[:4] for w in json.load(open(R + "/world/weeds.json"))], float); s0 = load.sources; load.sources = lambda p, n: [q for q in s0(p, n) if not q[4]]
K = 30; g = np.arange(-K, K + 1) * .01; gx, gy = np.meshgrid(g, g); m = 2 * K + 1; ds = np.hypot(gx, gy); c = slice(3, -3)
TH = np.radians(np.arange(0, 180, 5)); TT = np.arange(-17, 18)
def lie(j, h, ok, groove, so):
    """way the joint runs at cell j (degrees, share of 34 cm that lie in it), height and slope of the slabs beside it, 1 = joint, 0 = soil beside paving"""
    k = ok | np.roll(ok, 1, 0) | np.roll(ok, -1, 0) | np.roll(ok, 1, 1) | np.roll(ok, -1, 1); a = np.rint(j[0] + np.sin(TH)[:, None] * TT).astype(int); b = np.rint(j[1] + np.cos(TH)[:, None] * TT).astype(int); inn = (a >= 3) & (a < m - 3) & (b >= 3) & (b < m - 3); v = np.where(inn, k[np.clip(a, 0, m - 1), np.clip(b, 0, m - 1)], 0).sum(1) / np.maximum(inn.sum(1), 12); near = [q for q in range(len(TH)) if v[q] > v.max() - .03]; q = near[len(near) // 2] if max(near) - min(near) < 18 else near[0]
    z0, n = float(h[j]), (0., 0.); near_ = np.hypot(gx - gx[j], gy - gy[j]) < .10; J = groove[j] or so[near_].mean() < .35      # little soil round it: a joint filled with soil, not the edge of a lawn
    if J:
        w = (np.hypot(gx - gx[j], gy - gy[j]) < .13) & ~k & ~so & (h - z0 > -.02) & (h - z0 < .055)
        for _ in range(3):
            if w.sum() < 15: break
            M = np.stack([np.ones(w.sum()), gx[w] - gx[j], gy[w] - gy[j]], 1); co = np.linalg.lstsq(M, h[w], rcond=None)[0]; f = co[0] + co[1] * (gx - gx[j]) + co[2] * (gy - gy[j]); z0 = float(co[0]); n = (float(np.clip(co[1], -.2, .2)), float(np.clip(co[2], -.2, .2))); w = w & (np.abs(h - f) < .008)
    return [int(round(np.degrees(TH[q]))), round(float(v[q]), 2), round(z0, 4), round(n[0], 3), round(n[1], 3), int(J)]
for P in [a for a in sys.argv[1:] if a in load.BOX]:
    W, t = load.load(P); lo, hi = [np.array(v, float) for v in load.BOX[P]]; t0 = time.time(); I = np.nonzero(((A[:, :2] > lo[:2] + .32) & (A[:, :2] < hi[:2] - .32)).all(1))[0]; soil = np.array([bool(foot.SOIL.search(str(n))) for n in W["names"]] + [True]); st = dict(stay=0, moved=0, gone=0); far = []
    for i in I:
        x, y, z = A[i, :3]; o = np.c_[(x + gx).ravel(), (y + gy).ravel(), np.full(m * m, z + .25)]; d, tri, ins = t.ray(o, np.tile([0., 0, -1], (m * m, 1)), 1.); h = np.where(ins >= 0, z + .25 - d, np.nan).reshape(m, m); n = np.where(ins >= 0, t.tmesh[np.maximum(ins, 0)], -1).reshape(m, m); so = soil[n]; h = np.where(np.isfinite(h), h, z - .5)
        S = np.stack([np.roll(h, (a, b), (0, 1)) for a in (-3, 0, 3) for b in (-3, 0, 3) if a or b]); up = np.sort(S, 0)[-3]; groove = (up - h > .004) & (up - h < .09) & ~so      # at least three of eight neighbours 3 cm away are higher: a joint, a crack, the foot of a kerb
        T = np.stack([np.roll(so, (a, b), (0, 1)) for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1))]); edge = so & (~T).any(0) & (h > z - .12)      # the soil right beside the paving
        ok = (groove | edge) & (np.abs(h - z) < .10); ok[:3] = ok[-3:] = False; ok[:, :3] = ok[:, -3:] = False
        if not ok.any(): O[str(i)] = None; st["gone"] += 1; continue
        q = np.where(ok, ds, 9.); j = np.unravel_index(q.argmin(), q.shape); mv = q[j] > .015; st["moved" if mv else "stay"] += 1; far.append(q[j]); O[str(i)] = [round(float(x + gx[j]), 3), round(float(y + gy[j]), 3), round(float(h[j]), 4), *lie(j, h, ok, groove, so)]
    print(P, len(I), "weeds", st, f"median way {np.median(far) * 100:.1f} cm, {time.time() - t0:.0f} s", flush=True)
json.dump(O, open(F, "w"))
