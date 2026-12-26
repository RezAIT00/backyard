"""bintex.py   old bin plastic from the scan ambientCG Plastic018B (CC0): rain streaks, dried drops, scratches -> assets/STREET/STREET_binplast_{base,orm,dx}.png (light, the colour comes from the vertex colour)"""
import cv2, numpy as np; A = "C:/Backyard/assets/"; D = A + "acg/Plastic018B/Plastic018B_2K-PNG_"
c, r, n = [cv2.imread(D + k + ".png") for k in ("Color", "Roughness", "NormalDX")]; g = lambda i: i[..., 1].astype("f4") / 255; c, r = g(c), g(r); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
wrap = lambda x, s: cv2.GaussianBlur(np.tile(x, (3, 3))[1024:5120, 1024:5120], (0, 0), s)[1024:3072, 1024:3072]
drop = ss(.60, .78, r); film = ss(.30, .60, wrap(r, 5)) * (1 - drop); L = np.clip(1 + 1.5 * (c / c.mean() - 1), .5, 1.4)
b = .80 * L * (1 + .10 * film); base = np.stack([b * (1 - .10 * film - .27 * drop), b * (1 - .045 * film - .20 * drop), b * (1 - .14 * drop)], 2)          # b g r: film pale and warm, drops brown
print("base", base.mean((0, 1)).round(3), base.std((0, 1)).round(3)); cv2.imwrite(A + "STREET/STREET_binplast_base.png", (np.clip(base, 0, 1) * 255 + .5).astype("u1"))
ro = np.clip(.38 + .62 * r, .3, .92); cv2.imwrite(A + "STREET/STREET_binplast_orm.png", np.stack([ro * 0, ro, ro * 0 + 1], 2).__mul__(255).astype("u1")); cv2.imwrite(A + "STREET/STREET_binplast_dx.png", n)
