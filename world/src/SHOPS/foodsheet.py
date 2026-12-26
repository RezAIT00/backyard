from PIL import Image, ImageDraw; import glob, os
f = sorted(glob.glob("tex/food/*.png")); S = Image.new("RGB", (8 * 240, (len(f) + 7) // 8 * 250), (70, 110, 150)); d = ImageDraw.Draw(S)
for i, p in enumerate(f): im = Image.open(p).convert("RGBA").resize((236, 236), Image.LANCZOS); S.paste(im, (i % 8 * 240, i // 8 * 250), im); d.text((i % 8 * 240 + 4, i // 8 * 250 + 236), os.path.basename(p)[:-4])
S.save("../../../checks/SHOPS/food_sheet.jpg", quality=90)
