"""uvfake.py  test of unreal/tools/uvturn.py without Blender: stand-in objects, planar patches, some squashed as Blender's packer does it, and crumbs in a wall"""
import sys, types, numpy as np; sys.path.insert(0, "C:/Backyard/unreal/tools"); import uvturn
class Seq:
    def __init__(s, **k): s.k = k; s.n = len(next(iter(k.values())))
    def __len__(s): return s.n
    def foreach_get(s, a, out): out[:] = s.k[a].ravel()
    def foreach_set(s, a, x): s.k[a] = np.array(x).reshape(s.k[a].shape)
def obj(V, F, U):
    lt = np.array([len(f) for f in F]); me = types.SimpleNamespace(vertices=Seq(co=V.astype(np.float32)), loops=Seq(vertex_index=np.concatenate(F)), polygons=Seq(loop_total=lt, loop_start=np.r_[0, np.cumsum(lt)[:-1]]), uv_layers={"BK": types.SimpleNamespace(uv=Seq(vector=U.astype(np.float32)))}, update=lambda: None); return types.SimpleNamespace(data=me, matrix_world=np.eye(4))
rng = np.random.default_rng(2); V, F, U0, U1 = [], [], [], []; n = 0; x0 = 0
for k in range(40):                                                              # planks, half of them turned by the packer: wrong (squashed) and right ones
    w, h = (8, 2.6) if k == 0 else (rng.uniform(.5, 3.5), rng.uniform(.05, .3)); g = np.array([(w * a / 6, h * b / 3) for b in range(4) for a in range(7)]); q = [np.array([b * 7 + a, b * 7 + a + 1, b * 7 + a + 8, b * 7 + a + 7]) for b in range(3) for a in range(6)]; V.append(np.c_[g[:, 0], np.full(28, k * 1.), g[:, 1]]); F += [f + n for f in q]; n += 28; l = np.concatenate(q); U0.append(g[l]); turned = k % 2 == 0; s = .1
    if turned: t = np.stack([g[:, 0] / w * h, g[:, 1] / h * w], 1)                # squashed into the turned box
    else: t = g
    U1.append(t[l] * s + [x0, 0]); x0 += (h if turned else w) * s + .01
o = obj(np.concatenate(V), F, np.concatenate(U0)); B = uvturn.get([o]); o.data.uv_layers["BK"].uv.foreach_set("vector", np.concatenate(U1).astype(np.float32)); print("mend", uvturn.mend([o], B)); w = uvturn.get([o])[0]; i = uvturn.islands(o.data, B[0]); print("after: worst", uvturn.fit(B[0], w, i).max().round(4)); a, b = np.array([w[i == j].min(0) for j in range(40)]), np.array([w[i == j].max(0) for j in range(40)]); print("boxes overlap:", sum(bool(((a[p] < b[q] - 1e-6) & (b[p] > a[q] + 1e-6)).all()) for p in range(40) for q in range(p)))
g = 60; X, Z = np.meshgrid(np.linspace(0, .6, g), np.linspace(0, .3, g)); Y = -.004 * (((X - .3) ** 2 + (Z - .15) ** 2) < .02 ** 2); V = np.c_[X.ravel(), Y.ravel(), Z.ravel()]; F = [np.array([b * g + a, b * g + a + 1, (b + 1) * g + a + 1, (b + 1) * g + a]) for b in range(g - 1) for a in range(g - 1)]      # a wall with a chip, steep faces cut loose
l = np.concatenate(F); U = V[l][:, [0, 2]].copy(); st = np.array([np.ptp(V[f][:, 1]) > .001 for f in F]); R = np.repeat(st, 4); U[R] = V[l][R][:, [1, 2]] * 3 + 5 + np.repeat(np.arange(len(F)), 4)[R][:, None] * .1; o = obj(V, F, U); print("patches before", uvturn.islands(o.data, uvturn.get([o])[0]).max() + 1, "joined", uvturn.join(o)); w = uvturn.get([o])[0]; print("patches after", uvturn.islands(o.data, w).max() + 1, "largest error", np.abs(w - V[l][:, [0, 2]]).max())
