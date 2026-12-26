"""python loc.py TAG "words" ["words"...]     contact sheet of Library of Congress photos (reference only);  python loc.py get TAG INDEX NAME"""
import sys, json, urllib.request, urllib.parse, os, io; from concurrent.futures import ThreadPoolExecutor
D = os.path.expanduser("~/demos/backyard-pov/checks/STREET/photos"); UA = {"User-Agent": "reference-photo-lookup/1.0"}; load = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=45).read()
fix = lambda u: ("https:" + u if u.startswith("//") else u).split("#")[0]
if sys.argv[1] == "get":
    r = json.load(open(f"{D}/l_{sys.argv[2]}.json", encoding="utf-8"))[int(sys.argv[3])]; b = load(fix(r["image_url"][-1])); open(f"{D}/{sys.argv[4]}.jpg", "wb").write(b); open(D + "/LINKS.md", "a", encoding="utf-8").write(f"- {sys.argv[4]}: {r['title']} | Library of Congress | {r['id']}\n"); print("ok", sys.argv[4], len(b))
else:
    from PIL import Image, ImageDraw
    P = []
    for q in sys.argv[2:]:
        try: P += [r for r in json.loads(load("https://www.loc.gov/photos/?" + urllib.parse.urlencode(dict(q=q, fo="json", c=25))))["results"] if r.get("image_url")]
        except Exception as e: print(q, e)
    P = [dict(title=r["title"], id=r["id"], image_url=r["image_url"]) for r in P]; json.dump(P, open(f"{D}/l_{sys.argv[1]}.json", "w", encoding="utf-8"))
    def g(p):
        try: im = Image.open(io.BytesIO(load(fix(p["image_url"][min(1, len(p["image_url"]) - 1)])))).convert("RGB"); im.thumbnail((330, 250)); return im
        except Exception as e: return None
    with ThreadPoolExecutor(5) as ex: I = list(ex.map(g, P))
    W = Image.new("RGB", (6 * 335, 255 * max(1, (len(P) + 5) // 6)))
    for i, (p, im) in enumerate(zip(P, I)):
        if im: W.paste(im, (i % 6 * 335, i // 6 * 255)); ImageDraw.Draw(W).text((i % 6 * 335 + 5, i // 6 * 255 + 5), str(i), fill=(255, 0, 0), font_size=26)
    W.save(f"{D}/l_{sys.argv[1]}.jpg", quality=85); print(sys.argv[1], len(P), [(i, p["title"][:38]) for i, p in enumerate(P)])
