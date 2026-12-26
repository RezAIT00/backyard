"""photos.py (Commons categories): real photographs from Wikimedia Commons, only to compare with (checks/YARD/photos + links.md)"""
import urllib.request, urllib.parse, json, re, sys, os, time
D = "C:/Backyard/checks/YARD/photos/"; UA = {"User-Agent": "Mozilla/5.0 (reference image fetch script)"}
Q = dict(lawn=["Lawns", "Lawns in the United States", "Lawn weeds"], yard=["Backyards", "Backyards in the United States"], clover=["Trifolium repens (habitus)", "Trifolium repens"], fence=["Wooden fences", "Wooden fences in the United States", "Weathered wood"], shed=["Garden sheds"], maple=["Acer platanoides (bark)", "Acer platanoides (leaves)"], ivy=["Hedera helix on fences"], wash=["Clothes lines"])      # Commons categories
def api(**k): return json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(k, format="json", action="query")), headers=UA), timeout=25))
from concurrent.futures import ThreadPoolExecutor
def look(a):
    k, q = a
    try: r = api(generator="categorymembers", gcmtitle="Category:" + q, gcmtype="file", gcmlimit=40, prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=1280)
    except Exception as e: print(k, q, e); return []
    return [(k, p["title"], p["imageinfo"][0]) for p in r.get("query", {}).get("pages", {}).values() if p["imageinfo"][0]["width"] >= 1400 and p["imageinfo"][0]["mime"] == "image/jpeg"][:7]
def get(a):
    i, (k, t, f) = a; n = f"{k}_{i:03d}.jpg"
    for w in range(3):
        try: open(D + n, "wb").write(urllib.request.urlopen(urllib.request.Request(f["thumburl"], headers=UA), timeout=30).read()); break
        except Exception as e: time.sleep(1.5 + w * 2); n0 = str(e)
    else: print(n, n0); return None
    m = f["extmetadata"]; g = lambda x: re.sub("<[^>]+>", "", m.get(x, {}).get("value", "")).strip()[:80]; return f"| {n} | [{t[5:80]}]({f['descriptionurl']}) | {g('Artist')} | {g('LicenseShortName')} |"
if __name__ == "__main__":
    os.makedirs(D, exist_ok=True)
    have = set(); R = []
    for k, v in Q.items():
        if k in have: continue
        for q in v: R += look((k, q)); time.sleep(25)
    s = set(); R = [x for x in R if not (x[1] in s or s.add(x[1]))]; print(len(R))
    with ThreadPoolExecutor(1) as ex: L = [x for x in ex.map(get, enumerate(R, 200)) if x]
    new = not os.path.exists(D + "links.md"); open(D + "links.md", "a", encoding="utf8").write(("Real photographs, only for comparing, nothing of them goes into the game.\n\n| file | source | author | licence |\n|---|---|---|---|" if new else "") + "\n" + "\n".join(L)); print(len(L), "photos")
