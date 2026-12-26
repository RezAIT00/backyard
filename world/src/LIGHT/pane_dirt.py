"""python pane_dirt.py   assets/light/pane_dirt.png = default dirt of M_Glass: TOWN's shop pane picture (assets/town/shopglass.png, stored with the sRGB curve) back to plain linear numbers. The film's own picture (glass_dirt.png) stays for the film's panes only: its drops become 1 to 2 cm rings on a big pane"""
import cv2, numpy as np
R = "C:/Backyard/assets/"; a = cv2.imread(R + "town/shopglass.png")[:, :, :3].astype(np.float32) / 255
a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); a[:, :, 2] *= .7; cv2.imwrite(R + "light/pane_dirt.png", (a * 255 + .5).astype(np.uint8)); f = cv2.imread(R + "light/glass_dirt.png")[:, :, :3] / 255.
for n, q in (("new", a), ("film", f)): o = q[:, :, 2] * .055 + q[:, :, 1] * .05 + q[:, :, 0] * .09 + .0025; print(n, "mean opacity", round(float(o.mean()), 4), "p99", round(float(np.percentile(o, 99)), 4))
s = lambda q: np.clip((q[:, :, 2] * .055 + q[:, :, 1] * .05 + q[:, :, 0] * .09) / .08, 0, 1); cv2.imwrite(R + "../checks/LIGHT/_gd.png", (np.hstack([cv2.resize(s(f).astype(np.float32), (900, 900), interpolation=3), cv2.resize(s(a).astype(np.float32), (900, 900), interpolation=3)]) * 255).astype(np.uint8))
