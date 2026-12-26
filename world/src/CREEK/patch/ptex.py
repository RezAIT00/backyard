"""noise and moss maps shared by Cycles and Unreal -> assets/creek/crk_noise.png (R,G,B = three seamless fractal noises, 8 cells per tile, mean .5, spread like Blender's), crk_moss1_orm.png, crk_moss2_orm.png"""
import numpy as np, cv2
D = "C:/Backyard/assets/"; N = 1024; r = np.random.default_rng(1)
def per(cells):
    g = r.uniform(-1, 1, (cells, cells)); u = np.arange(N) / N * cells; i = u.astype(int); a = u - i; a = a * a * a * (a * (a * 6 - 15) + 10); j = (i + 1) % cells; A = g[np.ix_(i, i)] * (1 - a)[None] + g[np.ix_(i, j)] * a[None]; B = g[np.ix_(j, i)] * (1 - a)[None] + g[np.ix_(j, j)] * a[None]; return A * (1 - a)[:, None] + B * a[:, None]
def fbm(): v = sum(per(8 * 2 ** o) * .55 ** o for o in range(5)); return np.clip(.5 + v / v.std() * .125, 0, 1)
cv2.imwrite(D + "creek/crk_noise.png", (np.stack([fbm(), fbm(), fbm()], -1) * 255 + .5).astype(np.uint8))
for i, m in ((1, "Moss001"), (2, "Moss002")): p = f"{D}acg/{m}/{m}_2K-JPG_"; ao, ro = (cv2.imread(p + k + ".jpg", 0) for k in ("AmbientOcclusion", "Roughness")); cv2.imwrite(f"{D}creek/crk_moss{i}_orm.png", np.stack([ao * 0, ro, ao], -1)); print(m, ao.mean() / 255, ro.mean() / 255, (cv2.imread(p + "Color.jpg")[..., ::-1].reshape(-1, 3) / 255).mean(0).round(3))
P = D + "ph/"
import glob
for t in ("dry_decay_leaves", "forest_ground_06", "mud_forest", "river_small_rocks"): a = cv2.imread(glob.glob(f"{P}{t}/*_arm_2k.jpg")[0])[..., ::-1]; c = cv2.imread(glob.glob(f"{P}{t}/*iff*_2k.jpg")[0])[..., ::-1] / 255.; print(t, "ao rough", (a.reshape(-1, 3).mean(0) / 255).round(2), "linear colour", (np.where(c < .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)).reshape(-1, 3).mean(0).round(3))
