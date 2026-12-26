"""sheet.py OUT.jpg COLUMNS WIDTH names...   game pictures from checks/SHOPS/ue on one sheet with their names"""
import sys, os; from PIL import Image, ImageDraw
D = "C:/Backyard/checks/SHOPS/"; o, c, w, L = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4:]; h = w * 9 // 16; S = Image.new("RGB", (c * (w + 5), -(-len(L) // c) * (h + 5)))
for i, n in enumerate(L):
    if not os.path.exists(D + f"ue/{n}.png"): print("no", n); continue
    im = Image.open(D + f"ue/{n}.png").convert("RGB").resize((w, h), 1); ImageDraw.Draw(im).text((6, 4), n, fill="red"); S.paste(im, ((i % c) * (w + 5), (i // c) * (h + 5)))
S.save(D + o, quality=90)
