"""reference photographs with free licences (Openverse), only to look at: checks/HOUSE/photos/NN.jpg and links.md.   python photos.py find OUT.jpg "words" ... | python photos.py get ID ..."""
import sys, os, json, urllib.request, urllib.parse, io, time
D = "C:/Backyard/checks/HOUSE/photos/"; UA = {"User-Agent": "reference-photo-fetch/1.0"}; API = "https://api.openverse.org/v1/images/"
def raw(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
if sys.argv[1] == "find":
    from PIL import Image, ImageDraw
    X = {}
    for w in sys.argv[3:]:
        for x in json.loads(raw(API + "?" + urllib.parse.urlencode(dict(q=w, page_size=18, category="photograph"))))["results"]: X[x["id"]] = x
        time.sleep(1.2)
    R = []
    for i, x in X.items():
        try: R.append((x, Image.open(io.BytesIO(raw(x["thumbnail"]))).convert("RGB")))
        except Exception as e: print("no thumb", str(e)[:60]); 
        if len(R) >= 48: break
        time.sleep(.15)
    S = Image.new("RGB", (8 * 250, max(1, (len(R) + 7) // 8) * 190), "white"); d = ImageDraw.Draw(S)
    for i, (x, im) in enumerate(R): im.thumbnail((246, 186)); S.paste(im, (i % 8 * 250, i // 8 * 190)); d.rectangle((i % 8 * 250, i // 8 * 190, i % 8 * 250 + 20, i // 8 * 190 + 13), fill="white"); d.text((i % 8 * 250 + 3, i // 8 * 190 + 1), str(i), fill="red"); print(i, x["id"], x["license"], (x["title"] or "")[:50])
    S.save(sys.argv[2])
else:
    for i in sys.argv[2:]:
        x = json.loads(raw(API + i + "/")); n = len([f for f in os.listdir(D) if f.endswith(".jpg")]) + 1
        try: b = raw(x["url"])
        except Exception: b = raw(x["thumbnail"])
        from PIL import Image
        im = Image.open(io.BytesIO(b)).convert("RGB"); im.thumbnail((1600, 1200)); im.save(f"{D}{n:02d}.jpg", quality=90); s = f"- {n:02d}.jpg {x['title']} ({x['license']} {x.get('license_version') or ''}) {x['foreign_landing_url']}"; print(s[:200]); open(D + "links.md", "a", encoding="utf8").write(s + "\n"); time.sleep(1)
