"""compare.py OUT row ...   row = photo,mine,photo[,x0:y0:x1:y1 crop of photo 1 (0..1)[,crop of photo 2]]: my picture between two real ones, same height, to judge the way the owner does"""
import sys; from PIL import Image, ImageDraw
D = "C:/Backyard/checks/"; W, H = 860, 560; rows = []
for a in sys.argv[2:]:
    p = a.split(","); S = Image.new("RGB", (3 * W, H + 22)); d = ImageDraw.Draw(S)
    for i, f in enumerate(p[:3]):
        im = Image.open(D + ("WORLD/photos/" + f + ".jpg" if i != 1 else f)).convert("RGB"); c = p[3 + i // 2] if len(p) > 3 + i // 2 and i != 1 else None
        if c: q = [float(x) for x in c.split(":")]; im = im.crop((int(q[0] * im.width), int(q[1] * im.height), int(q[2] * im.width), int(q[3] * im.height)))
        s = max(W / im.width, H / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); x, y = (im.width - W) // 2, (im.height - H) // 2; S.paste(im.crop((x, y, x + W, y + H)), (i * W, 0)); d.text((i * W + 6, H + 4), "MINE  " + f if i == 1 else "photo " + f, fill="yellow" if i == 1 else "white")
    rows.append(S)
o = Image.new("RGB", (3 * W, len(rows) * (H + 22))); [o.paste(s, (0, k * (H + 22))) for k, s in enumerate(rows)]; o.save(sys.argv[1], quality=90)
