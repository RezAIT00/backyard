"""python ov.py "words" TAG [page]    contact sheet of free photos through Openverse (reference only). Results are kept in photos/s_TAG.json;  python ov.py get TAG INDEX NAME"""
import sys, json, urllib.request, urllib.parse, os, io; from concurrent.futures import ThreadPoolExecutor
D = os.path.expanduser("~/demos/backyard-pov/checks/STREET/photos"); UA = {"User-Agent": "reference-photo-lookup/1.0"}; 
import time, urllib.error
def load(u):
    for i in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == 4: raise
            time.sleep(min(int(e.headers.get("Retry-After") or 20), 70))
if sys.argv[1] == "get":
    r = json.load(open(f"{D}/s_{sys.argv[2]}.json", encoding="utf-8"))[int(sys.argv[3])]
    try: b = load(r["url"])
    except Exception as e: b = load(r["thumbnail"]); print("only the small one", e)
    open(f"{D}/{sys.argv[4]}.jpg", "wb").write(b); open(D + "/LINKS.md", "a", encoding="utf-8").write(f"- {sys.argv[4]}: {r['title']} by {r['creator']} | {r['license']} {r['license_version']} | {r['foreign_landing_url']}\n"); print("ok", sys.argv[4], len(b))
else:
    from PIL import Image, ImageDraw
    P = json.loads(load("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(dict(q=sys.argv[1], page_size=20, page=sys.argv[3] if len(sys.argv) > 3 else 1, category="photograph"))))["results"]; json.dump(P, open(f"{D}/s_{sys.argv[2]}.json", "w", encoding="utf-8"))
    def g(p):
        try: im = Image.open(io.BytesIO(load(p["url"].replace("_b.jpg", "_n.jpg") if "staticflickr" in p["url"] else p["thumbnail"]))).convert("RGB"); im.thumbnail((400, 300)); return im
        except Exception as e: return None
    with ThreadPoolExecutor(5) as ex: I = list(ex.map(g, P))
    W = Image.new("RGB", (5 * 405, 305 * max(1, (len(P) + 4) // 5)))
    for i, (p, im) in enumerate(zip(P, I)):
        if im: W.paste(im, (i % 5 * 405, i // 5 * 305)); ImageDraw.Draw(W).text((i % 5 * 405 + 5, i // 5 * 305 + 5), str(i), fill=(255, 0, 0), font_size=28)
    W.save(f"{D}/s_{sys.argv[2]}.jpg", quality=85); print(sys.argv[2], len(P), [(i, p["title"][:30], p["width"], p["source"]) for i, p in enumerate(P)][:20])
