"""sheet.py OUT.jpg name...   left: the film's own frame (from its still or video), right: Unreal. names like f0330"""
import sys, os; from PIL import Image, ImageDraw
H = os.path.expanduser("~/demos/backyard-pov/checks/"); L = sys.argv[2:]; W, Q = 960, 540; o = Image.new("RGB", (2 * W, Q * len(L)))
for i, n in enumerate(L):
    for k, p in enumerate((H + "film/" + n + ".jpg", H + "ue/" + n + ".png")):
        if os.path.exists(p): o.paste(Image.open(p).convert("RGB").resize((W, Q), Image.LANCZOS), (k * W, i * Q))
    ImageDraw.Draw(o).text((8, i * Q + 8), n, fill="red")
o.save(sys.argv[1], quality=88)
