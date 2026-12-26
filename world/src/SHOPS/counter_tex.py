"""tex/CTOP_base/_orm/_n.png: the counter top of the grocer, .678 m (customer edge left) x 3.152 m (v 1.424 at the bottom), three oak boards under old varnish.
Varnish gone where goods and hands slide, cup rings, crossing scratches, a wiped smear, dark hand film at the clerk's side. Dirt works on roughness first.  python counter_tex.py
Oak: Poly Haven oak_veneer_01 (CC0). Scans: ambientCG SurfaceImperfections004/006, Scratches002/003, Smear007 (CC0)."""
import cv2, numpy as np
R = "C:/Backyard/"; W, H = 1024, 4096; w, h = .678, 3.152; O = R + "world/src/SHOPS/tex/CTOP_"; rg = np.random.default_rng(12)
lin = lambda a: np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); srgb = lambda a: np.where(a < .0031308, a * 12.92, 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055)
X, Y = np.meshgrid((np.arange(W) + .5) / W * w, h - (np.arange(H) + .5) / H * h); X, Y = X.astype(np.float32), Y.astype(np.float32); V = Y + 1.424
def pic(f, g=1): a = cv2.imread(R + f, g); a = (a[..., ::-1] if g else a).astype(np.float32) / 255; return a
def lay(a, size, ox=0., oy=0., turn=0., tile=True):
    """picture a (size metres wide) laid over the top with its corner at ox, oy"""
    c, s = np.cos(np.radians(turn)), np.sin(np.radians(turn)); k = a.shape[1] / size; x, y = X - ox, Y - oy; u, v = (x * c + y * s) * k, (-x * s + y * c) * k; a = cv2.GaussianBlur(a, (0, 0), max(.01, k * w / W * .45)); return cv2.remap(a, u.astype(np.float32), v.astype(np.float32), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP if tile else cv2.BORDER_CONSTANT)
def nz(sx, sy=None): sy = sy or sx; n = cv2.GaussianBlur(rg.normal(0, 1, (H // 4, W // 4)).astype(np.float32), (0, 0), sx / w * W / 4, sigmaY=sy / h * H / 4); n = cv2.resize(n, (W, H), interpolation=cv2.INTER_CUBIC); return (n - n.mean()) / n.std()
P = "assets/ph/oak_veneer_01/oak_veneer_01_"; oak, arm, nor = lin(pic(P + "Diffuse_2k.jpg")), pic(P + "arm_2k.jpg"), pic(P + "nor_dx_2k.jpg"); B = np.minimum((X / (w / 3)).astype(int), 2); base = np.zeros((H, W, 3), np.float32); rough = np.zeros((H, W), np.float32); N = np.zeros((H, W, 3), np.float32)
for i in range(3):      # three boards, each from another place of the oak
    m = B == i; q = [lay(a, 1.5, .37 * i + .1, .81 * i, 180 * (i == 1)) for a in (oak, arm[..., 1], nor)]; base[m] = q[0][m] * (1., .94, 1.05)[i]; rough[m] = q[1][m]; N[m] = q[2][m]
n1, n2, n3 = nz(.10, .22), nz(.02, .05), nz(.003, .02); g = lambda x, c, s: np.exp(-((x - c) / s) ** 2)
lum = base.mean(2); lum = (lum - cv2.GaussianBlur(lum, (0, 0), 40)) / lum.std(); st = nz(.0022, .10); st2 = nz(.006, .035)
wear = .95 * g(X, .15, .15) * (.22 + .9 * g(V, 2.95, .55) + .5 * g(V, 1.95, .35)) + .60 * g(X, 0, .030); wear = wear * (1 + .30 * n1) - .30 + .10 * n2 + .13 * st + .10 * st2 - .07 * lum; wear = np.clip(wear * 1.9, 0, 1); wear = wear * wear * (3 - 2 * wear) * .86      # goes along the grain, the hard dark grain keeps its varnish longest
film = np.clip(.75 * g(X, w, .10) * (1 + .4 * n1) + .10 * n1, 0, 1); joint = np.minimum(abs(X - w / 3), abs(X - 2 * w / 3)); gap = np.exp(-(joint / .0011) ** 2); near = np.exp(-(joint / .007) ** 2)
tone = base.mean(2, keepdims=True); base = tone + (base - tone) * .62; var, bare = np.array((.38, .275, .20)), np.array((.74, .66, .56)); c = base * (var * (1 - wear[..., None]) + bare * wear[..., None]) * 1.15
op = lambda n, t="Opacity": pic(f"assets/acg/{n}/{n}_2K-JPG_{t}.jpg", 0)
r4, r6, s2, s3, sm = op("SurfaceImperfections004"), op("SurfaceImperfections006"), op("Scratches002"), op("Scratches003"), op("Smear007")
rings = np.maximum(lay(r6, .42, .10, .62, 20) * (abs(Y - .82) < .26), lay(r4[1000:], .44, .30, 2.28, -35, False) * .9); rings = np.clip(rings * 1.5, 0, 1)
scr = np.clip(lay(s2, .55, .05, .3, 15) * 1.3 * np.clip(.35 + wear + .3 * n1, 0, 1) + lay(s3, .40, .2, .1, 80) * .9, 0, 1); wipe = np.clip(lay(sm, .62, 0, .4, 82) - .35, 0, 1) * np.clip(.5 + .6 * nz(.16, .3), 0, 1)
c = c * (1 - .30 * rings[..., None] * (.5, .7, .9)) * (1 - .30 * film[..., None] * (.6, .8, 1.)) * (1 - .82 * gap[..., None]) * (1 - .28 * near[..., None]) + (scr * .055 * (1 - .4 * wear))[..., None] * np.array((1., .86, .66))
o = .27 + .22 * (rough - rough.mean()) + .03 * n1; o = o * (1 - wear) + (.60 + .10 * n2 * .3) * wear + .20 * rings + .22 * scr + .13 * wipe * (1 - wear) - .05 * film + .3 * gap; o = np.clip(o, .16, .85)
hh = -1.6 * gap - .10 * scr + .05 * n3 * wear; gx, gy = np.gradient(hh, axis=1) * .9, np.gradient(hh, axis=0) * .9; N = N * 2 - 1; N[..., :2] = N[..., :2] * (.45 + .75 * wear[..., None]); N[..., 0] -= gx; N[..., 1] -= gy; N[..., 2] = np.maximum(N[..., 2], .3); N /= np.linalg.norm(N, axis=2, keepdims=True)
sv = lambda n, a: cv2.imwrite(O + n + ".png", (np.clip(a, 0, 1)[..., ::-1] * 255 + .5).astype(np.uint8), [16, 3])
sv("base", srgb(c)); sv("orm", np.dstack([1 - .6 * gap, o, np.zeros_like(o)])); sv("n", N * .5 + .5); print("mean colour", c.mean((0, 1)).round(3), "rough", o.mean().round(3), np.percentile(o, (5, 95)).round(2))
v = np.hstack([srgb(np.clip(c, 0, 1)), np.dstack([o] * 3), N * .5 + .5]); v = np.rot90(v, 1); cv2.imwrite(R + "checks/SHOPS/z_ct.jpg", cv2.resize((v[..., ::-1] * 255).clip(0, 255).astype(np.uint8), (1800, 1350), interpolation=cv2.INTER_AREA))
