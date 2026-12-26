"""reference photographs from Wikimedia Commons, only to look at.   python commons.py find OUT.jpg "words"|cat:Category_name ... | python commons.py get NAME "File:..." ...   -> checks/HOUSE/photos/NAME.jpg + links.md"""
import sys, json, io, time, urllib.request, urllib.parse, urllib.error
from PIL import Image, ImageDraw
D = "C:/Backyard/checks/HOUSE/photos/"; UA = {"User-Agent": "reference-photo-fetch/1.0"}; API = "https://commons.wikimedia.org/w/api.php?"; END = time.time() + float(__import__("os").environ.get("SECS", 100))
def raw(u):
    for i in range(6):
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=20).read()
            if b"too-busy" not in b[:200] and b"ratelimited" not in b[:300]: return b
        except urllib.error.HTTPError as e:
            if e.code not in (429, 503): raise
            time.sleep(min(float(e.headers.get("retry-after") or 5), 60) + 1); continue      # do what the server asks for
        time.sleep(2 + 2 * i)
    raise RuntimeError("busy")
def q(**k): return json.loads(raw(API + urllib.parse.urlencode(dict(format="json", action="query", **k))))
if sys.argv[1] == "cats":
    for w in sys.argv[2:]: print(w, [(c["*"], c["files"]) for c in q(list="allcategories", acprefix=w, aclimit=80, acprop="size")["query"]["allcategories"] if c["files"] > 5]); time.sleep(1.5)
elif sys.argv[1] == "find":
    X = {}
    for w in sys.argv[3:]:
        try:
            if w.startswith("cat:"): r = q(generator="categorymembers", gcmtitle="Category:" + w[4:], gcmtype="file", gcmlimit=int(__import__("os").environ.get("MAX", 40)), prop="imageinfo", iiprop="url", iiurlwidth=250); [X.setdefault(p["title"], p) for p in r.get("query", {}).get("pages", {}).values()]; continue
            r = q(generator="search", gsrsearch=w + " filetype:bitmap", gsrnamespace=6, gsrlimit=20, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=250)
            for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]): X.setdefault(p["title"], p)
        except Exception as e: print("search failed", w, str(e)[:80])
        time.sleep(1.5)
    R = []
    for t, p in X.items():
        if len(R) >= int(__import__("os").environ.get("MAX", 56)) or time.time() > END: break
        try: R.append((t, Image.open(io.BytesIO(raw(p["imageinfo"][0]["thumburl"]))).convert("RGB")))
        except Exception as e: print("no thumb", t[:50], str(e)[:50])
        time.sleep(.4)
    S = Image.new("RGB", (8 * 250, max(1, (len(R) + 7) // 8) * 190), "white"); d = ImageDraw.Draw(S)
    for i, (t, im) in enumerate(R): im.thumbnail((246, 186)); S.paste(im, (i % 8 * 250, i // 8 * 190)); d.rectangle((i % 8 * 250, i // 8 * 190, i % 8 * 250 + 20, i // 8 * 190 + 13), fill="white"); d.text((i % 8 * 250 + 3, i // 8 * 190 + 1), str(i), fill="red"); print(i, t)
    S.save(sys.argv[2])
else:
    for n, t in zip(sys.argv[2::2], sys.argv[3::2]):
        p = next(iter(q(titles=t, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=1600)["query"]["pages"].values()))["imageinfo"][0]; Image.open(io.BytesIO(raw(p["thumburl"]))).convert("RGB").save(f"{D}{n}.jpg", quality=92); m = p["extmetadata"]; s = f"- {n}.jpg {t} ({m.get('LicenseShortName', {}).get('value')}) {p['descriptionurl']}"; print(s[:220]); open(D + "links.md", "a", encoding="utf8").write(s + "\n"); time.sleep(1.5)
