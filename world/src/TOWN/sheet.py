"""python sheet.py OUT.jpg cols width file file ..."""
import sys, os; from PIL import Image, ImageDraw
o, C, W, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; T = [Image.open(f).convert("RGB") for f in L]; T = [t.resize((W, int(W * t.height / t.width)), Image.LANCZOS) for t in T]; h = max(t.height for t in T); S = Image.new("RGB", (C * W, (len(T) + C - 1) // C * h)); D = ImageDraw.Draw(S)
for i, t in enumerate(T): S.paste(t, (i % C * W, i // C * h)); D.text((i % C * W + 4, i // C * h + 3), os.path.basename(L[i]).rsplit(".", 1)[0], fill=(255, 60, 40))
S.save(o, quality=88)
