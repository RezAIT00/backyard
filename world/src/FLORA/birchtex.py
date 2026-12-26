"""tileable birch bark (colour, normal DirectX, roughness): chalk white with thin peeling edges, dark lenticels lying across, black rough patches. 1.2 m x 1.2 m"""
import numpy as np, fl, os
from PIL import Image
from scipy.ndimage import gaussian_filter as gf
r = np.random.default_rng(4); S = 2048; w = dict(mode="wrap")
n = lambda sy, sx, k=0: (lambda a: (a - a.mean()) / a.std())(gf(r.normal(size=(S, S)), (sy, sx), **w))
base = np.array([.62, .575, .51]); h = n(9, 90) * .35 + n(3, 40) * .2; tone = 1 + .10 * n(60, 200) + .05 * n(4, 60); col = base[None, None] * tone[..., None]; pink = np.clip(n(80, 140) - .4, 0, 1.5)[..., None]; col = col * (1 - .25 * pink * np.array([.1, .55, .9]))
D = np.zeros((S, S)); Y, X = np.mgrid[-14:15, -150:151]
for i in range(900):      # lenticels
    L, t = r.uniform(12, 95) * (1 if r.random() < .8 else 1.5), r.uniform(1.6, 5.5); y, x = r.integers(0, S, 2); k = np.clip(1.4 - (np.abs(X) / L) ** 2.5 - (np.abs(Y + 2 * np.sin(X / 23 + i)) / t) ** 2, 0, 1); D[np.ix_((y + Y[:, 0]) % S, (x + X[0]) % S)] = np.maximum(D[np.ix_((y + Y[:, 0]) % S, (x + X[0]) % S)], k * r.uniform(.55, 1))
B = np.clip((n(26, 60) + .55 * n(8, 14) - 1.75) * 1.8, 0, 1); cr = np.clip(np.abs(n(14, 7)) * -4 + .9, 0, 1) * B; peel = n(5, 170); e = np.clip((np.roll(peel, 3, 0) - peel) * 3 - .5, 0, 1)
dark = np.clip(D + B * .92, 0, 1)[..., None]; col = col * (1 - dark) + dark * (np.array([.055, .045, .038]) * (1 + .5 * n(3, 3))[..., None]); col = col * (1 - .35 * e[..., None]); col = np.clip(col, .012, .85)
H = h * .5 - D * 1.3 + B * (1.6 + .9 * n(6, 5)) - cr * 2 + e * .9; gy, gx = np.gradient(gf(H, 1.1, **w)); nx, ny = -gx * 1.1, -gy * 1.1; N = np.stack([nx, ny, np.ones_like(nx)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)      # DirectX: green points down the picture
sr = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-6) ** (1 / 2.4) - .055); d = fl.ROOT + "/assets/flora/tex/"
Image.fromarray((sr(col) * 255).astype("u1")).save(d + "FL_birchbark_col.jpg", quality=94); Image.fromarray(((N * .5 + .5) * 255).astype("u1")).save(d + "FL_birchbark_nor.png"); Image.fromarray((np.clip(.62 + .22 * dark[..., 0] + .05 * h, 0, 1) * 255).astype("u1")).save(d + "FL_birchbark_rough.jpg", quality=92); print("ok", col.mean((0, 1)))
