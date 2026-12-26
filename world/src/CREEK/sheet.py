"""python sheet.py OUT.jpg w name name ...  puts pictures of checks/CREEK side by side, 2 per row"""
import sys; from PIL import Image, ImageDraw
D = r"C:/Backyard/checks/CREEK/"; o, w, n = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; I = [Image.open(D + q if "." in q else D + q + ".png").convert("RGB") for q in n]; h = round(w * I[0].size[1] / I[0].size[0]); S = Image.new("RGB", (w * 2 + 6, (h + 6) * ((len(I) + 1) // 2)))
for i, (m, q) in enumerate(zip(I, n)): S.paste(m.resize((w, h), Image.LANCZOS), ((i % 2) * (w + 6), (i // 2) * (h + 6))); ImageDraw.Draw(S).text(((i % 2) * (w + 6) + 8, (i // 2) * (h + 6) + 6), q, fill=(255, 255, 0))
S.save(D + o, quality=88)
