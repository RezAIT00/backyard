"""peek.py: look at one builder mesh (mb.MB) in a second, no Blender, no Unreal.  show(m, out, views=[(yaw, pitch, dist, (x, y, z), fov)...], tex={material: png}). Sun from the upper left, no shadows"""
import numpy as np, cv2, numba as nb, math
COL = dict(P_meter=(.30, .33, .35), P_galv=(.62, .63, .64), P_black=(.03, .03, .03), P_brass=(.55, .40, .16), WP_shelter_glass=None)
@nb.njit(cache=True)
def ras(S, Z, UV, C, N, M, zb, out, tx, tw, W, H):
    for t in range(len(S)):
        a, b, c = S[t]; ar = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if abs(ar) < 1e-9: continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(W - 1, int(max(a[0], b[0], c[0])) + 1); y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(H - 1, int(max(a[1], b[1], c[1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                px, py = x + .5, y + .5; w1 = ((px - a[0]) * (c[1] - a[1]) - (py - a[1]) * (c[0] - a[0])) / ar; w2 = ((b[0] - a[0]) * (py - a[1]) - (b[1] - a[1]) * (px - a[0])) / ar; w0 = 1 - w1 - w2
                if w0 < 0 or w1 < 0 or w2 < 0: continue
                iz = w0 * Z[t, 0] + w1 * Z[t, 1] + w2 * Z[t, 2]
                if iz <= zb[y, x]: continue
                zb[y, x] = iz; q = np.array([w0 * Z[t, 0], w1 * Z[t, 1], w2 * Z[t, 2]]) / iz; n = q[0] * N[t, 0] + q[1] * N[t, 1] + q[2] * N[t, 2]; n = n / (np.sqrt((n * n).sum()) + 1e-9); l = max(0., n[0] * -.45 + n[1] * -.60 + n[2] * .66); k = .32 + .16 * n[2] + .85 * l; col = q[0] * C[t, 0] + q[1] * C[t, 1] + q[2] * C[t, 2]
                if M[t] >= 0: u = q[0] * UV[t, 0, 0] + q[1] * UV[t, 1, 0] + q[2] * UV[t, 2, 0]; v = 1 - (q[0] * UV[t, 0, 1] + q[1] * UV[t, 1, 1] + q[2] * UV[t, 2, 1]); s = tx[M[t], int(v * tw) % tw, int(u * tw) % tw]; col = col * s
                out[y, x] = col * k
def show(m, out, views, tex={}, size=(760, 1000)):
    (P, n, uv, c, k), (P3, n3, uv3, c3, k3) = m.cat(); f = lambda a, b: np.concatenate([a[:, [0, 1, 2]], a[:, [0, 2, 3]], b]); P, n, uv, c = f(P, P3), f(n, n3), f(uv, uv3), f(c, c3); k = np.concatenate([k, k, k3]); nm = {v: q for q, v in m.keys.items()}; T = [cv2.imread(p)[:, :, ::-1].astype(np.float32) / 255 for p in tex.values()]; tw = 2048; tx = np.stack([cv2.resize(t, (tw, tw)) ** 2.2 for t in T]) if T else np.zeros((1, tw, tw, 3), np.float32); keep = np.array([COL.get(nm[i], 1) is not None for i in k]); P, n, uv, c, k = P[keep], n[keep], uv[keep], c[keep], k[keep]
    M = np.array([list(tex).index(nm[i]) if nm[i] in tex else -1 for i in k]); C = np.stack([(c[..., 0:1] * (1 - .6 * c[..., 1:2])) * np.array(COL[nm[i]]) if nm[i].startswith("P_") else c[j] for j, i in enumerate(k)]) if False else c.copy()
    for i, q in nm.items():
        s = k == i
        if q.startswith("P_"): C[s] = c[s][..., :1] * np.array(COL.get(q, (.4, .4, .4)))[None, None] + c[s][..., 1:2] * np.array([.30, .10, 0]) * .5
    ims = []; W, H = size
    for yaw, pitch, dist, at, fov in views:
        a, b = math.radians(yaw), math.radians(pitch); fw = np.array([math.sin(a) * math.cos(b), math.cos(a) * math.cos(b), -math.sin(b)]); r = np.array([math.cos(a), -math.sin(a), 0]); u = np.cross(r, fw); eye = np.array(at) - fw * dist; q = P - eye; d = q @ fw; F = H / 2 / math.tan(math.radians(fov) / 2); ok = d.min(1) > .02; S = np.stack([W / 2 + q @ r / np.maximum(d, .01) * F, H / 2 - q @ u / np.maximum(d, .01) * F], -1); o = np.full((H, W, 3), .5); zb = np.zeros((H, W)); ras(S[ok], 1 / d[ok], uv[ok], C[ok], n[ok], M[ok], zb, o, tx.astype(np.float64), tw, W, H); ims.append((np.clip(o, 0, 1) ** (1 / 2.2) * 255).astype(np.uint8)[:, :, ::-1])
    cv2.imwrite(out, np.hstack(ims), [1, 92])
