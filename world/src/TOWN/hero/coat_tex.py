"""assets/town/town_oldcoat_{base,orm,n}.jpg: old brushed oil paint, neutral (colour comes from the tint), .75 m tile, 2048 px = .37 mm. Brush marks run along v.   (system python)"""
import cv2, numpy as np
R = "C:/Backyard/assets/town/town_oldcoat_"; N = 2048; PX = .75 / N; rg = np.random.default_rng(8)
def G(su, sv):          # noise that repeats at the edges, su sv = size in mm across and along the brush marks
    f = np.fft.rfft2(rg.normal(0, 1, (N, N))); ky, kx = np.fft.fftfreq(N)[:, None], np.fft.rfftfreq(N)[None]; a = np.fft.irfft2(f * np.exp(-2 * np.pi ** 2 * ((kx * su * .001 / PX) ** 2 + (ky * sv * .001 / PX) ** 2)), (N, N)); return (a - a.mean()) / a.std()
ss = lambda x, a, b: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
br = .55 * G(.35, 26) + .45 * G(.9, 40); big = G(38, 60); mid = G(7, 12); fine = G(.45, .6); gr = G(.6, 1.2)
# hair cracks: long ones along the wood below, short ones across
def ridge(a, w): return np.exp(-(a / w) ** 2)
wob = G(2.2, 5); c1 = ridge(G(3.2, 90) + .05 * wob, .016) * ss(G(12, 22), .5, 1.4); c2 = ridge(G(24, 3.6) + .05 * wob, .014) * ss(G(5, 9), 1.1, 1.8); cr = np.clip(np.maximum(c1, c2 * .8), 0, 1)
pits = ss(G(.9, .9), 2.5, 3.0); specks = ss(G(.55, .55), 2.75, 3.1)
h = .030 * br + .020 * mid + .010 * fine - .11 * cr - .10 * pits          # millimetres
b = 1 + .045 * br + .07 * big + .05 * mid + .03 * fine; chalk = np.clip(.10 + .10 * big + .06 * mid + .05 * br, 0, 1); b = b * (1 - .55 * cr) * (1 - .35 * pits); c = np.repeat((b * .5)[..., None], 3, 2); c = c * (1 - chalk[..., None]) + np.array([.74, .73, .70]) * chalk[..., None]; c = c * (1 - .5 * specks[..., None]) + np.array([.80, .78, .72]) * .5 * specks[..., None]
c = c / c.mean() * .5; print("mean", c.mean((0, 1)), c.min(), c.max())
ro = np.clip(.60 + .10 * chalk * 3 + .05 * mid + .03 * br + .12 * cr, .3, .95); gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * PX * 1000); gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * PX * 1000); n = np.stack([-gx, -gy, np.ones_like(h)], 2); n /= np.linalg.norm(n, axis=2, keepdims=True)          # y down = DirectX
s = np.where(c < .0031308, c * 12.92, 1.055 * np.clip(c, 0, 1) ** (1 / 2.4) - .055); w = lambda k, a: cv2.imwrite(R + k + ".jpg", (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)[..., ::-1], [1, 95])
w("base", s); w("orm", np.stack([1 - .5 * cr, ro, 0 * ro], 2)); w("n", n * .5 + .5); print("normal slope", np.abs(gx).mean(), np.abs(gx).max())
