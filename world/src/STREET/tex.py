"""STREET's own tile textures (made here, CC0). Neutral and light, because colour comes from the vertex colour Col. python tex.py -> assets/STREET/*.png"""
import numpy as np, os
from PIL import Image
O = os.path.expanduser("~/demos/backyard-pov/assets/STREET"); os.makedirs(O, exist_ok=True); N = 1024
def noise(seed, fx, fy, p=1.0, n=N):
    """tileable noise: random phases, spectrum cut around fx, fy cycles per tile, falling with power p"""
    r = np.random.default_rng(seed); w = np.fft.rfft2(r.normal(size=(n, n))); ky = np.fft.fftfreq(n) * n; kx = np.fft.rfftfreq(n) * n; k = np.sqrt((kx[None] / fx) ** 2 + (ky[:, None] / fy) ** 2); a = np.where(k > 0, 1 / np.maximum(k, .35) ** p * np.exp(-(k / 8) ** 2), 0); a[0, 0] = 0; x = np.fft.irfft2(w * a, (n, n)); return x / x.std()
ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def save(name, base, rough, h=None, ao=None, metal=0., depth=1.0):
    b = np.clip(base, 0, 1); b = b if b.ndim == 3 else np.repeat(b[..., None], 3, 2); Image.fromarray((np.where(b > .0031308, 1.055 * b ** (1 / 2.4) - .055, b * 12.92) * 255).round().astype("u1")).save(f"{O}/STREET_{name}_base.png")
    o = np.stack([np.ones((N, N)) if ao is None else np.clip(ao, 0, 1), np.clip(rough, 0, 1), np.full((N, N), metal) if np.isscalar(metal) else metal], 2); Image.fromarray((o * 255).round().astype("u1")).save(f"{O}/STREET_{name}_orm.png")
    if h is not None: gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * depth; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * depth; n = np.stack([-gx, -gy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True); Image.fromarray(((n * .5 + .5) * 255).round().astype("u1")).save(f"{O}/STREET_{name}_dx.png")     # image rows go down = V down, DirectX green down
# paint on wood, 1 m tile, grain along U: brush marks, raised grain, hairline cracks, small chips showing grey wood
g = noise(1, 3, 90, .9); br = noise(2, 2, 160, .6); bl = noise(3, 5, 5, 1.6); cr = noise(4, 5, 70, .8); ch = noise(5, 14, 40, 1.2); chip = ss(2.55, 2.75, ch + .35 * bl); crack = ss(2.3, 2.9, cr)
b = .86 + .018 * g + .012 * br + .030 * bl; b = b * (1 - .35 * crack); b = np.stack([b, b * (1 - .0), b], 2); wood = np.stack([.44 + .05 * g, .41 + .05 * g, .37 + .05 * g], 2); b = b * (1 - chip[..., None]) + wood * chip[..., None]
save("paint", b, .52 + .05 * bl + .03 * br + .35 * chip + .1 * crack, .5 * g + .35 * br - 3.0 * chip - 1.6 * crack, 1 - .4 * crack, depth=.055)
# smooth paint for trim, doors, metal: orange peel, dust in soft patches, fine scratches
b1 = noise(11, 4, 4, 1.6); o1 = noise(12, 120, 120, .4); sc = ss(2.4, 3., noise(13, 6, 200, .7)); save("smooth", .88 + .02 * b1 - .05 * sc, .36 + .05 * b1 + .12 * sc, o1 * .5 - sc, depth=.018)
# raw wood, 1 m tile, grain along U: rings, fibre, checks, a few knots
y = np.linspace(0, 1, N, endpoint=False)[:, None]; w = noise(21, 1.2, 3, 1.8); f = noise(22, 2, 220, .5); r = np.sin(2 * np.pi * (y * 9 + .55 * w)) * .5 + .5; k = np.sin(2 * np.pi * (y * 26 + .9 * w)) * .5 + .5; ck = ss(2.2, 2.9, noise(23, 2.5, 120, .7)); bl = noise(24, 3, 5, 1.6)
b = .70 + .10 * (r - .5) + .07 * (k - .5) + .035 * f + .05 * bl; b *= 1 - .6 * ck; save("rawwood", np.stack([b * 1.02, b, b * .965], 2), .80 + .05 * f - .06 * r, r * .5 + .6 * f - 3 * ck, 1 - .6 * ck, depth=.10)
# asphalt shingle granules, .5 m tile
a = noise(31, 260, 260, .2); bb = noise(32, 60, 60, .8); r = np.random.default_rng(33); lite = r.random((N, N)); b = .72 + .13 * a + .05 * bb; b = np.where(lite > .985, b + .22, b); b = np.where(lite < .02, b * .6, b); t = noise(34, 90, 90, .5) * .02; save("granule", np.stack([b + t, b, b - t], 2), .93 + .03 * a, a + .4 * bb, depth=.22)
# woven cloth, .25 m tile
x = np.linspace(0, 1, N, endpoint=False); X, Y = np.meshgrid(x, x); n = 96; wv = np.where(((X * n).astype(int) + (Y * n).astype(int)) % 2 == 0, np.abs(np.sin(np.pi * X * n)), np.abs(np.sin(np.pi * Y * n))); sl = noise(41, 3, 200, .5) + noise(42, 200, 3, .5); save("cloth", .74 + .16 * (wv - .6) + .03 * sl, .92 + .03 * sl, wv + .15 * sl, .75 + .25 * wv, depth=.5)
# fired clay / rough brick face, .5 m tile
a = noise(51, 60, 60, .8); p = ss(1.8, 2.6, noise(52, 90, 90, .5)); bl = noise(53, 5, 5, 1.6); save("clay", .72 + .05 * a + .06 * bl - .22 * p, .88 + .04 * a, a - 2 * p, 1 - .5 * p, depth=.16)
# plaster / wall paint inside, 1 m
a = noise(61, 40, 40, .9); bl = noise(62, 3, 3, 1.8); save("plaster", .86 + .012 * a + .02 * bl, .86 + .03 * a, a, depth=.03)
# galvanised / aged bare metal, .5 m
a = noise(71, 14, 14, 1.2); f = noise(72, 180, 180, .4); bl = noise(73, 4, 4, 1.6); save("galv", .62 + .05 * a + .02 * f + .03 * bl, .46 + .07 * a + .06 * bl, f * .4 + a * .3, metal=np.clip(.92 - .12 * ss(1.2, 2.5, bl), 0, 1), depth=.03)
print(os.listdir(O))
