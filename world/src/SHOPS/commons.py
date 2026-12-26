"""real photographs from Wikimedia Commons, only to compare with.  python commons.py search "general store interior" ["..."]   -> thumbs + list;   python commons.py get "File:..." name"""
import sys, json, urllib.error, urllib.request, urllib.parse, os, re, time
from concurrent.futures import ThreadPoolExecutor
O = os.path.expanduser("~/demos/backyard-pov/checks/SHOPS/photos"); UA = {"User-Agent": "reference-photo-lookup/1.0 (python urllib)"}
def api(**k):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(k, format="json"))
    for k in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            w = min(25, float(e.headers.get("Retry-After") or 3 * (k + 1))); print("busy, waiting", w); time.sleep(w)
    raise SystemExit("still too many requests, try later")
def info(p): i = p["imageinfo"][0]; m = i.get("extmetadata", {}); return dict(title=p["title"], thumb=i.get("thumburl"), page=i["descriptionurl"], w=i["width"], h=i["height"], lic=m.get("LicenseShortName", {}).get("value", "?"), by=re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()[:60], date=re.sub("<[^>]+>", "", m.get("DateTimeOriginal", {}).get("value", ""))[:20])
def search(q, n=24, w=500):
    r = api(action="query", generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=n, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=w); return [info(p) for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"])]
def load(u, f):
    for k in range(4):
        try: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()); return f
        except Exception as e: time.sleep(1.5 * (k + 1))
if sys.argv[1] == "search":
    from PIL import Image, ImageDraw; L = []; seen = set(); tmp = O + "/thumbs"; os.makedirs(tmp, exist_ok=True)
    for q in sys.argv[2:]:
        for x in search(q):
            if x["title"] not in seen and x["w"] >= 1200: seen.add(x["title"]); L.append(x)
    k0 = len([f for f in os.listdir(tmp)]) and max(int(f[:4]) for f in os.listdir(tmp)) + 1; L = L[:60]
    with ThreadPoolExecutor(2) as ex: fs = list(ex.map(lambda t: load(t[1]["thumb"], f"{tmp}/{k0 + t[0]:04d}.jpg"), enumerate(L)))
    S = Image.new("RGB", (6 * 330, ((len(L) + 5) // 6) * 250), "white"); d = ImageDraw.Draw(S)
    for i, f in enumerate(fs):
        if not f: continue
        try: im = Image.open(f).convert("RGB")
        except Exception: continue
        im.thumbnail((322, 236)); x, y = i % 6 * 330, i // 6 * 250; S.paste(im, (x, y)); d.rectangle((x, y, x + 40, y + 14), fill="yellow"); d.text((x + 3, y + 1), str(k0 + i), fill="black")
    S.save(f"{O}/search_{k0}.jpg", quality=88); J = json.load(open(O + "/list.json")) if os.path.exists(O + "/list.json") else {}; J.update({str(k0 + i): x for i, x in enumerate(L)}); json.dump(J, open(O + "/list.json", "w"), indent=1); print(k0, len(L), f"search_{k0}.jpg")
else:      # get N name N name
    J = json.load(open(O + "/list.json")); P = O + "/photos.json"; K = json.load(open(P)) if os.path.exists(P) else {}
    for n, nm in zip(sys.argv[2::2], sys.argv[3::2]):
        x = J[n]; r = api(action="query", titles=x["title"], prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1920); y = info(next(iter(r["query"]["pages"].values()))); print(nm, load(y["thumb"], f"{O}/{nm}.jpg"), y["lic"], y["by"]); K[nm] = {k: y[k] for k in ("title", "page", "lic", "by", "w", "h", "date")}
    json.dump(K, open(P, "w"), indent=1)
