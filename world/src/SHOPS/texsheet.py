import os, sys, glob
from PIL import Image, ImageDraw
R = os.path.expanduser("~/demos/backyard-pov/assets/ph/"); L = []
for d in sorted(os.listdir(R)):
    f = [x for x in glob.glob(R + d + "/*") if os.path.isfile(x) and ("_diff" in x.lower() or "_col" in x.lower()) and x.endswith((".jpg", ".png")) and os.path.basename(x).lower().startswith(d.lower())]
    if f: L.append((d, f[0]))
W = 9; S = Image.new("RGB", (W * 210, (len(L) + W - 1) // W * 215), "white"); D = ImageDraw.Draw(S)
for i, (d, f) in enumerate(L): im = Image.open(f).convert("RGB"); im.thumbnail((206, 200)); S.paste(im, (i % W * 210, i // W * 215)); D.text((i % W * 210 + 2, i // W * 215 + 201), d, fill="black")
S.save(os.path.expanduser("~/demos/backyard-pov/checks/SHOPS/tex.jpg")); print(len(L))
