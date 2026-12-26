"""real photos of small woodland creeks from Wikimedia Commons, only as reference -> checks/CREEK/photos + links.md.   python photos.py "query" [n]  adds the first n results"""
import sys, json, urllib.request, urllib.error, urllib.parse, os, re, time
D = "C:/Backyard/checks/CREEK/photos/"; UA = {"User-Agent": "reference-photo-fetcher/1.0"}
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True)
def get(u):
    for k in range(6):      # one at a time, waits as long as the server asks
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or k == 5: raise
            time.sleep(max(int(e.headers.get("Retry-After") or 0), 20 * (k + 1)))
for q in sys.argv[2:]:      # "cat:Name" = the files of a category, else a search
    p = dict(action="query", format="json", generator="categorymembers", gcmtitle="Category:" + q[4:], gcmtype="file", gcmlimit=int(sys.argv[1]), prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1280) if q.startswith("cat:") else dict(action="query", format="json", generator="search", gsrsearch="filetype:bitmap " + q, gsrnamespace=6, gsrlimit=int(sys.argv[1]), prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=1280)
    try: R = json.loads(get("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(p))).get("query", {}).get("pages", {})
    except Exception as e: print("search failed", q, e); continue
    for k in R.values():
        i = k["imageinfo"][0]; f = re.sub(r"[^A-Za-z0-9]+", "_", k["title"][5:])[:60].strip("_") + ".jpg"
        if i["width"] < 1100 or os.path.exists(D + f): continue
        try: open(D + f, "wb").write(get(i["thumburl"])); lic = i["extmetadata"].get("LicenseShortName", {}).get("value", "?"); open(D + "links.md", "a", encoding="utf8").write(f"- {f}: {i['descriptionurl']} ({lic})\n"); print(f, i["width"], i["height"]); time.sleep(3)
        except Exception as e: print("failed", f, e)
