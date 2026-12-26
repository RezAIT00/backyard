"""reference photos from Openverse (free licences), only to look at -> checks/CREEK/photos + links.md.   python photos_ov.py N "query" ["query" ..]"""
import sys, json, urllib.request, urllib.parse, os, re, time
sys.stdout.reconfigure(encoding="utf-8", line_buffering=True); D = "C:/Backyard/checks/CREEK/photos/"; UA = {"User-Agent": "reference-photo-fetcher/1.0"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
for q in sys.argv[2:]:
    try: R = json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(dict(q=q, page_size=20, category="photograph", size="large"))))["results"]
    except Exception as e: print("search failed", q, e, getattr(e, "headers", {}).get("Retry-After") if hasattr(e, "headers") else ""); time.sleep(10); continue
    n = 0; print("#", q, len(R))
    for i in R:
        f = re.sub(r"[^A-Za-z0-9]+", "_", (i["title"] or "x"))[:44].strip("_") + "_" + i["id"][:4] + ".jpg"
        if n >= int(sys.argv[1]) or os.path.exists(D + f) or (i.get("width") or 0) < 900: continue
        try: open(D + f, "wb").write(get(i["url"])); open(D + "links.md", "a", encoding="utf8").write(f"- {f}: {i['foreign_landing_url']} ({i['license']} {i['license_version']}, {i['creator']})\n"); print(f, i["width"], i["height"]); n += 1; time.sleep(.4)
        except Exception as e: print("failed", f, e)
    time.sleep(2)
