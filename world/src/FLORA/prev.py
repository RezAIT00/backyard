"""quick look without any 3D program: orthographic point splat with sun and sky shade. prev.py out.jpg tree|mesh names..."""
import numpy as np, sys, fl, trees, sprays
from PIL import Image
LC = {}
def leafrgb(k):
    if k not in LC: LC[k] = sprays.gen.LV[k]["lin"] if k in sprays.gen.LV else np.array([.2, .2, .2])
    return LC[k]
def pts(m, X=None, dens=1, r=np.random.default_rng(0)):
    V, T, N, U, C, S = m.get(); a, b, c = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2; n = np.maximum(1, (ar * dens).astype(int)); i = np.repeat(np.arange(len(T)), n); u, v = r.random(len(i)), r.random(len(i)); f = u + v > 1; u[f], v[f] = 1 - u[f], 1 - v[f]
    p = a[i] + (b - a)[i] * u[:, None] + (c - a)[i] * v[:, None]; q = N[T[i, 0]]; col = C[T[i, 0], :3].copy(); sl = S[i]
    for k, s in enumerate(m.slots):
        if s[0] == "leaf": col[sl == k] *= leafrgb(s[1])
        elif s[0] == "tile": col[sl == k] *= np.array([.17, .14, .11])
    return p, q, col
def splat(P, N, C, px, W, H, cx, z0, az=.4, el=.0):
    ca, sa = np.cos(az), np.sin(az); x = P[:, 0] * ca - P[:, 1] * sa - cx; y = P[:, 0] * sa + P[:, 1] * ca; z = P[:, 2]; ce, se = np.cos(el), np.sin(el); zz = z * ce + y * se * 1.; d = y * ce - z * se
    i = (x * px + W / 2).astype(int); j = (H - 20 - (zz - z0) * px).astype(int); ok = (i >= 0) & (i < W) & (j >= 0) & (j < H); i, j, d = i[ok], j[ok], d[ok]; L = fl.nrm(np.array([-.6, -.55, .75])); n = N[ok]; nx = np.stack([n[:, 0] * ca - n[:, 1] * sa, n[:, 0] * sa + n[:, 1] * ca, n[:, 2]], 1); sh = .35 + .3 * nx[:, 2] + .9 * np.abs(nx @ L); o = np.argsort(-d); k = j[o] * W + i[o]; im = np.zeros((H * W, 3)); im[:] = (.55, .68, .85); dd = d[o]; im[k] = C[ok][o] * sh[o][:, None] * 2.4 * np.clip(1.15 - .06 * (dd - dd.min()), .4, 1.2)[:, None]
    return im.reshape(H, W, 3)
def show(im, f): Image.fromarray((np.clip(im, 0, 1) ** (1 / 2.2) * 255).astype("u1")).save(f, quality=90)
def treepts(m, pl, sp, dens=2500, sub=1.):
    p, n, c = pts(m, dens=dens); A = [(p, n, c)]; SPM = sprays.make(sp)
    for k, X in pl.items():
        q, nn, cc = pts(SPM[int(k[-2:])], dens=dens)
        for M in X: A.append((q @ M[:3, :3].T + M[:3, 3], fl.nrm(nn @ M[:3, :3].T), cc))
    return [np.concatenate([a[i] for a in A]) for i in range(3)]
if __name__ == "__main__":
    ims = []; N = {q[0]: q for q in trees.names()}
    for nm in sys.argv[2:]:
        if nm.startswith("T_"): _, k, v, ov = N[nm]; m, pl, inf = trees.tree(k, v, ov, .02); P, NN, C = treepts(m, pl, trees.SP[k]["spray"], 900 if inf["h"] > 8 else 4000); h = inf["h"] * 1.12; px = 860 / h; ims.append(splat(P, NN, C, px, int(min(1000, max(300, inf["r"] * 2.5 * px))), 900, 0, -.1))
        else: sp, v = nm.split(":"); m = sprays.make(sp)[int(v)]; P, NN, C = pts(m, dens=3e6); lo, hi = m.bounds(); px = 560 / max(hi - lo); ims.append(splat(P - (lo + hi) / 2 * [1, 1, 0], NN, C, px, 600, 600, 0, lo[2] - .05, 0., .5))
    H = max(i.shape[0] for i in ims); show(np.concatenate([np.pad(i, ((0, H - i.shape[0]), (0, 6), (0, 0))) for i in ims], 1), sys.argv[1])
