"""python sheet.py OUT.jpg cols width file..."""
import sys; from PIL import Image, ImageDraw; import os
o, n, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); F = [f for f in sys.argv[4:] if os.path.exists(f)]; I = [Image.open(f).convert("RGB") for f in F]; h = max(int(w * i.size[1] / i.size[0]) for i in I); S = Image.new("RGB", (n * w, -(-len(I) // n) * h)); D = ImageDraw.Draw(S)
for i, (f, m) in enumerate(zip(F, I)): S.paste(m.resize((w, int(w * m.size[1] / m.size[0]))), (i % n * w, i // n * h)); D.text((i % n * w + 4, i // n * h + 3), os.path.basename(f)[:-4], fill=(255, 60, 0))
S.save(o, quality=88)
