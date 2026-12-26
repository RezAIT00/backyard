"""leaftone.py     brings the leaves of the street trees to the colour of the film's trees (film f1240, f1260, f0465 against ours, linear light): the untouched pictures stay in assets/flora/tex/raw, FL_<tree>_col.jpg is made new from them
measured 25.12.: oak half as bright in the film (Y .116 to .214) and bluer (B/G .64 to .44); maple as bright, bluer (.62 to .37); linden bluer (.64 to .37); hornbeam less yellow (R/G .56 to .75). part of the blue is haze, so not the whole way"""
import cv2, numpy as np, os, shutil
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../assets/flora/tex/")
K = dict(oak=(.68, .70, 1.), maple=(.92, .96, 1.5), linden=(.95, .97, 1.5), hornb=(.80, .97, 1.12))
for k, g in K.items():
    f, r = f"{D}FL_{k}_col.jpg", f"{D}raw/FL_{k}_col.jpg"
    if not os.path.exists(r): shutil.copy2(f, r)
    I = cv2.imread(r)[..., ::-1].astype(np.float32) / 255; l = np.where(I <= .04045, I / 12.92, ((I + .055) / 1.055) ** 2.4)
    if g[2] > 1.3: l[..., 2] += .012 * l[..., 1]      # there is almost no blue in the scan to lift
    l = np.clip(l * g, 0, 1); o = np.where(l <= .0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - .055); cv2.imwrite(f, (o[..., ::-1] * 255 + .5).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 94]); m = l.sum(2) > .02; print(k, l[m].mean(0).round(3))
