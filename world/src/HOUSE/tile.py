"""tile.py OUT.jpg names...   puts pictures of checks/HOUSE/ue3 on one 1920 x 1080 sheet (4 per sheet: OUT_0.jpg ...)"""
import sys, os; from PIL import Image
D = "C:/Backyard/checks/HOUSE/"; n = sys.argv[2:]
for k in range(0, len(n), 4):
    S = Image.new("RGB", (1920, 1080))
    for i, a in enumerate(n[k:k + 4]):
        if os.path.exists(f"{D}ue3/{a}.png"): im = Image.open(f"{D}ue3/{a}.png").convert("RGB"); im.thumbnail((960, 540)); S.paste(im, ((i % 2) * 960, i // 2 * 540))
    S.save(f"{D}{sys.argv[1]}_{k // 4}.jpg", quality=91)
