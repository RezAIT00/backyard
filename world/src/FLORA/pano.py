"""pano.py thumbs NAME.. | get NAME.. | crop NAME out yaw pitch hfov     real 360 degree photographs of Poly Haven (CC0) cut to our lens, to compare with"""
import sys, site; sys.path.append(site.getusersitepackages())
import urllib.request, os, math, numpy as np; from PIL import Image; from concurrent.futures import ThreadPoolExecutor; Image.MAX_IMAGE_PIXELS = None
D = "C:/Backyard/checks/FLORA/photos/"; UA = {"User-Agent": "Mozilla/5.0 (reference image fetch script)"}
def get(u, f):
    if not os.path.exists(f):
        try: open(f + ".p", "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120).read()); os.replace(f + ".p", f)
        except Exception as e: print(u, e); return None
    return f
_L = {}
def crop(n, yaw, pitch, h=78, w=1280):
    """yaw 0 = middle of the panorama, positive to the right; pitch up positive"""
    
    if n not in _L: _L.clear(); _L[n] = np.asarray(Image.open(f"{D}th/{n}_8k.jpg").convert("RGB"))
    P = _L[n]; H, W = P.shape[:2]; hh = w * 9 // 16; f = w / 2 / math.tan(math.radians(h) / 2); x, y = np.meshgrid(np.arange(w) - w / 2 + .5, hh / 2 - .5 - np.arange(hh)); a, b = math.radians(yaw), math.radians(pitch); Y = f * math.cos(b) - y * math.sin(b); Z = f * math.sin(b) + y * math.cos(b); lon = np.arctan2(x, Y) + a; lat = np.arctan2(Z, np.hypot(x, Y)); u = ((lon / (2 * np.pi) + .5) % 1) * W - .5; v = (.5 - lat / np.pi) * H - .5
    i, j = np.floor(u).astype(int), np.floor(v).astype(int); p, q = (u - i)[..., None], (v - j)[..., None]; g = lambda jj, ii: P[np.clip(jj, 0, H - 1), ii % W].astype("f4"); return Image.fromarray(np.clip((g(j, i) * (1 - p) + g(j, i + 1) * p) * (1 - q) + (g(j + 1, i) * (1 - p) + g(j + 1, i + 1) * p) * q, 0, 255).astype("u1"))
if __name__ == "__main__":
    a = sys.argv
    if a[1] == "thumbs":
        with ThreadPoolExecutor(4) as ex: F = [f for f in ex.map(lambda n: get(f"https://cdn.polyhaven.com/asset_img/thumbs/{n}.png?width=640&height=320", f"{D}th/{n}.png"), a[2:]) if f]
        c = 5; r = -(-len(F) // c); S = Image.new("RGB", (c * 384, r * 192)); from PIL import ImageDraw; d = ImageDraw.Draw(S)
        for k, f in enumerate(F): S.paste(Image.open(f).convert("RGB").resize((384, 192)), (k % c * 384, k // c * 192)); d.text((k % c * 384 + 4, k // c * 192 + 2), os.path.basename(f)[:-4], fill="yellow")
        S.save(D + "_th.jpg", quality=88)
    if a[1] == "get":
        for n in a[2:]:
            if get(f"https://dl.polyhaven.org/file/ph-assets/HDRIs/extra/Tonemapped%20JPG/{n}.jpg", f"{D}th/{n}_8k.jpg"): open(D + "links.md", "a", encoding="utf8").write(f"\n| pano {n} | [Poly Haven {n}](https://polyhaven.com/a/{n}) | Poly Haven | CC0 |"); print(n, os.path.getsize(f"{D}th/{n}_8k.jpg") // 1000, "KB")
    if a[1] == "crop":                                    # crop NAME:yaw:pitch:hfov:out ...
        for q in a[2:]: n, y, p, h, o = q.split(":"); crop(n, float(y), float(p), float(h)).save(D + o, quality=92)
