"""signback.py: what a paper sign in the window looks like from inside: the print shines through, pale and mirrored, paper glows. TAG sheet -> tex/SIGNB_base.png + SIGNB.json {key: [u0,v0,u1,v1]}. python signback.py"""
import json, os, numpy as np
from PIL import Image, ImageFilter
T = os.path.dirname(os.path.abspath(__file__)) + "/tex/"; J = json.load(open(T + "TAG.json")); im = Image.open(T + "TAG_base.png").convert("RGB"); S = im.width; R = np.random.default_rng(3)
JP = json.load(open(T + "POSTER.json")); J.update(JP); IP = Image.open(T + "POSTER_base.png").convert("RGB")
K = [f"w{i}" for i in range(8)] + [f"poster{i}" for i in range(6)] + ["n_supper", "n_cat", "n_yard", "n_open"]; W, H = 2048, 2048; O = Image.new("RGB", (W, H), (200, 190, 170)); D = {}; x = y = 0; row = 0
for k in K:
    u0, v0, u1, v1, w, h = J[k]; q = IP if k in JP else im; Q = q.width; c = q.crop((round(u0 * Q), round((1 - v1) * Q), round(u1 * Q), round((1 - v0) * Q))); f = 500 / c.width if k[0] == "w" else 330 / c.width if k[0] == "p" else 250 / c.width; c = c.resize((int(c.width * f), int(c.height * f)), Image.LANCZOS)
    if x + c.width + 8 > W: x = 0; y += row + 8; row = 0
    a = np.asarray(c.filter(ImageFilter.GaussianBlur(1.6))).astype(np.float32) / 255; a = np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); pa = np.float32((.86, .80, .66)); a = pa * (.40 + .60 * a / max(a.max(), .5))      # ink blocks light, paper warms it
    n = np.asarray(Image.fromarray((R.random((a.shape[0] // 5 + 2, a.shape[1] // 5 + 2)) * 255).astype(np.uint8)).resize(c.size, Image.BICUBIC)).astype(np.float32)[..., None] / 255; fib = np.asarray(Image.fromarray((R.random((a.shape[0], a.shape[1] // 9 + 2)) * 255).astype(np.uint8)).resize(c.size, Image.BICUBIC)).astype(np.float32)[..., None] / 255
    a = a * (.86 + .14 * n + .06 * (fib - .5)); hh, ww = a.shape[:2]; yy, xx = np.mgrid[0:hh, 0:ww]
    for cx, cy in ((0, 0), (ww, 0), (0, hh), (ww, hh)): d = (np.abs((xx - cx) + (yy - cy) * (1 if (cx > 0) == (cy > 0) else -1)) < 26) & (np.abs(xx - cx) < 46) & (np.abs(yy - cy) < 46); a[d] *= np.float32((.62, .56, .42))      # tape seen through the paper
    a = np.where(a <= .0031308, a * 12.92, 1.055 * np.clip(a, 0, 1) ** (1 / 2.4) - .055); O.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (x, y)); D[k] = [(x + 1) / W, 1 - (y + hh - 1) / H, (x + ww - 1) / W, 1 - (y + 1) / H]; x += ww + 8; row = max(row, hh)
assert y + row <= H, (y, row); O.save(T + "SIGNB_base.png"); json.dump(D, open(T + "SIGNB.json", "w")); O.resize((1024, 1024)).save(T + "../../../../checks/SHOPS/signback_look.jpg"); print(y + row)
