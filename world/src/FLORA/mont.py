"""mont.py OUT cols width FILE...: contact sheet with names"""
import sys, os; from PIL import Image, ImageDraw
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = sys.argv[4:]; T = []
for f in F:
    i = Image.open(f).convert("RGB"); h = w * 9 // 16; k = max(w / i.width, h / i.height); i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS); x, y = (i.width - w) // 2, (i.height - h) // 2; i = i.crop((x, y, x + w, y + h)); ImageDraw.Draw(i).text((6, 4), os.path.basename(f), fill=(255, 60, 60)); T.append(i)
h = w * 9 // 16; r = -(-len(T) // c); S = Image.new("RGB", (c * w, r * h))
for k, i in enumerate(T): S.paste(i, (k % c * w, k // c * h))
S.save(o, quality=90)
