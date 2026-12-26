"""python refs.py search "words" [n]     contact sheet of Wikimedia Commons photos (reference only, never used in the game)
python refs.py get NAME "File:Title.jpg"   full reference -> checks/STREET/photos/NAME.jpg + line in LINKS.md"""
import sys, json, urllib.request, urllib.parse, os, io
from concurrent.futures import ThreadPoolExecutor
D = os.path.expanduser("~/demos/backyard-pov/checks/STREET/photos"); UA = {"User-Agent": "reference-photo-lookup/1.0"}
def api(**k): k.update(format="json", action="query"); return json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(k), headers=UA), timeout=30))
def load(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
if sys.argv[1] == "search":
    from PIL import Image, ImageDraw
    n = int(sys.argv[3]) if len(sys.argv) > 3 else 20; r = api(generator="search", gsrsearch=sys.argv[2] + " filetype:bitmap", gsrnamespace=6, gsrlimit=n, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=420); P = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]); out = []
    def g(p):
        try: im = Image.open(io.BytesIO(load(p["imageinfo"][0]["thumburl"]))).convert("RGB"); im.thumbnail((400, 300)); return im
        except Exception as e: return None
    with ThreadPoolExecutor(4) as ex: I = list(ex.map(g, P))
    W = Image.new("RGB", (5 * 405, 305 * ((len(P) + 4) // 5)))
    for i, (p, im) in enumerate(zip(P, I)):
        if im: W.paste(im, (i % 5 * 405, i // 5 * 305)); ImageDraw.Draw(W).text((i % 5 * 405 + 5, i // 5 * 305 + 5), str(i), fill=(255, 0, 0), font_size=26)
        print(i, p["title"], p["imageinfo"][0]["width"], p["imageinfo"][0]["extmetadata"].get("LicenseShortName", {}).get("value"))
    W.save(f"{D}/s_{sys.argv[4] if len(sys.argv) > 4 else 'search'}.jpg", quality=85)
else:
    p = next(iter(api(titles=sys.argv[3], prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=1920)["query"]["pages"].values())); i = p["imageinfo"][0]; open(f"{D}/{sys.argv[2]}.jpg", "wb").write(load(i["thumburl"])); open(D + "/LINKS.md", "a", encoding="utf-8").write(f"- {sys.argv[2]}: {p['title']} | {i['extmetadata'].get('LicenseShortName', {}).get('value')} | {i['descriptionurl']}\n"); print("ok", sys.argv[2])
