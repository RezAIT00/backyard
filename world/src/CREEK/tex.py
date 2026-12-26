"""python tex.py    makes assets/creek/*.png: tileable water normals, foam, caustics, leaf film, and the water height map h_water.png (16 bit, metres = v*10-10, u=(x+310)/300, v=(200-y)/610)"""
import sys, numpy as np, cv2; from PIL import Image; from scipy import ndimage as nd
sys.path.insert(0, r"C:/Backyard/world"); import plan
O = r"C:/Backyard/assets/creek/"; R = np.random.default_rng(5)
def spec(n, f0, bw, ax=1., ay=1., seed=0):
    """tileable noise with energy around f0 cycles per tile. ax, ay stretch it"""
    r = np.random.default_rng(seed); f = np.fft.fftfreq(n) * n; X, Y = np.meshgrid(f, f); k = np.hypot(X * ax, Y * ay) + 1e-6; a = np.exp(-(np.log(k / f0) / bw) ** 2); h = np.fft.ifft2(np.fft.fft2(r.standard_normal((n, n))) * a).real; return h / h.std()
def normal(h, strength):
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * strength; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * strength; n = np.stack([-gx, -gy, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True); return n
def sv(a, name): Image.fromarray(np.clip(a * 255 + .5, 0, 255).astype("uint8")).save(O + name); print(name, a.shape, flush=True)
def worley(n, c, seed):
    r = np.random.default_rng(seed); p = r.random((c * c, 2)); g = np.stack(np.meshgrid(np.arange(c), np.arange(c)), -1).reshape(-1, 2); p = (g + p) / c; q = np.concatenate([p + (i, j) for i in (-1, 0, 1) for j in (-1, 0, 1)]); from scipy.spatial import cKDTree; t = cKDTree(q); y, x = np.mgrid[0:n, 0:n] / n; d, _ = t.query(np.stack([x.ravel(), y.ravel()], 1), k=3); return [(d[:, i] * c).reshape(n, n) for i in range(3)]
N = 1024
# small choppy ripples: sharp crests
h = .8 * spec(N, 8, .42, seed=1) + .34 * spec(N, 17, .42, seed=2) + .10 * spec(N, 36, .4, seed=3) + .02 * spec(N, 80, .4, seed=4); h = -np.log1p(np.exp(-h * 1.3)); sv(normal(h, 11.) * .5 + .5, "n_ripple.png")
# water running over stones: long in the flow direction (u), braided
h = .7 * spec(N, 7, .5, 2.6, 1., 11) + .4 * spec(N, 18, .5, 2.2, 1., 12) + .16 * spec(N, 46, .5, 1.6, 1., 13); y, x = np.mgrid[0:N, 0:N]; w1, w2 = spec(N, 4, .5, seed=21) * 14, spec(N, 4, .5, seed=22) * 14; h = nd.map_coordinates(h, [(y + w1) % N, (x + w2) % N], order=1, mode="grid-wrap"); h = -np.log1p(np.exp(-h * 1.2)); sv(normal(h, 10.) * .5 + .5, "n_flow.png")
# foam: bubbles in lace. R = foam pattern (threshold it), G = small bubbles, B = floating dust and pollen
w = worley(N, 13, 31); a = w[1] - w[0]; w = worley(N, 31, 32); b = w[1] - w[0]; w3 = worley(N, 90, 33); c = w3[1] - w3[0]; lace = np.clip(1 - a * 2.2, 0, 1) * .6 + np.clip(1 - b * 2.0, 0, 1) * .4; lace = lace * (.65 + .35 * np.clip(spec(N, 5, .6, seed=35) * .5 + .5, 0, 1)); lace = (lace - lace.min()) / np.ptp(lace); bub = np.clip(1 - c * 1.6, 0, 1); d = worley(N, 60, 36)[0]; dust = (d < .10 + .05 * spec(N, 6, .6, seed=37)).astype(float); dust = nd.gaussian_filter(dust, .7, mode="wrap"); sv(np.stack([lace, bub, dust], -1), "foam.png")
# caustics: two layers are multiplied with min() in the shader
def caus(sd, c):
    y, x = np.mgrid[0:N, 0:N]; g = 22 * spec(N, 4, .5, seed=sd), 22 * spec(N, 4, .5, seed=sd + 1); w = worley(N, c, sd + 2); a = nd.map_coordinates(w[1] - w[0], [(y + g[0]) % N, (x + g[1]) % N], order=1, mode="grid-wrap"); return np.exp(-a * 7.) + .35 * np.exp(-a * 2.2)
A, B = caus(41, 7), caus(51, 9); sv(np.stack([A / A.max(), B / B.max(), nd.gaussian_filter(np.random.default_rng(3).random((N, N)), 1.2, mode="wrap") * 0 + (spec(N, 8, .8, seed=61) * .18 + .5)], -1), "caustic.png")
# water height
W, H = 1024, 2048; X = -310 + (np.arange(W) + .5) / W * 300; Y = 200 - (np.arange(H) + .5) / H * 610; X, Y = np.meshgrid(X, Y); v = np.full(X.shape, -10.); d = plan.dist(plan._CREEK, X, Y)[0] < 14
u, s = plan.creek_uv(X[d], Y[d]); z = plan._water_s(s); z[np.abs(u) > plan.creek_hw(s) + 5] = -10; v[d] = z; do, so = plan.dist(plan.OUTLET, X, Y); m = do < np.minimum(2.2, np.abs(v + 10) * 0 + 2.2); m &= (v < -9.9) | (do < 1.5); v[m] = plan.outlet_water(so[m]); m = plan.pond_e(X, Y) < 1.45; v[m] = plan.POND_Z
cv2.imwrite(O + "h_water.png", np.clip((v + 10) / 10 * 65535, 0, 65535).astype(np.uint16)); print("h_water", (v > -9.9).mean())
