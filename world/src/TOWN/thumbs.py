"""contact sheet of Poly Haven thumbnails: python thumbs.py OUT.jpg cols id id ..."""
import sys, io, urllib.request, concurrent.futures as cf; from PIL import Image, ImageDraw
o, C, L = sys.argv[1], int(sys.argv[2]), sys.argv[3:]; UA = {"User-Agent": "blender-asset-fetch/1.0"}; W = 200
def g(i):
    try: return Image.open(io.BytesIO(urllib.request.urlopen(urllib.request.Request(f"https://cdn.polyhaven.com/asset_img/thumbs/{i}.png?width={W}&height={W}", headers=UA), timeout=30).read())).convert("RGBA")
    except Exception as e: return None
with cf.ThreadPoolExecutor(16) as ex: T = list(ex.map(g, L))
S = Image.new("RGB", (C * W, (len(L) + C - 1) // C * (W + 12)), "white"); D = ImageDraw.Draw(S)
for k, im in enumerate(T):
    x, y = k % C * W, k // C * (W + 12)
    if im: im.thumbnail((W, W)); S.paste(im, (x, y), im)
    D.text((x + 2, y + W), f"{L[k]}", fill="red")
S.save(o, quality=85)
