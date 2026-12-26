"""sheet.py OUT W file ...   contact sheet, 2 per row (w = width of one)"""
import sys; from PIL import Image
o, w, *f = sys.argv[1:]; w = int(w); h = w * 9 // 16; S = Image.new("RGB", (2 * w, -(-len(f) // 2) * h))
for k, a in enumerate(f): im = Image.open(a).convert("RGB"); im.thumbnail((w, h)) if im.width > w or im.height > h else None; S.paste(im, (k % 2 * w, k // 2 * h))
S.save(o, quality=90)
