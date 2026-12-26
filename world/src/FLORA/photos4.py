"""photos2.py [KIND ...]: real photographs through the Openverse search (openly licensed), only to compare with -> checks/FLORA/photos + links.md. Slow on purpose."""
import urllib.request, urllib.parse, urllib.error, json, os, sys, time
D = "C:/Backyard/checks/FLORA/photos/"; UA = {"User-Agent": "Mozilla/5.0 (reference image fetch script)"}
Q = dict(tubger="red geranium planter pot street", tubpansy="tulips pansies flower planter street", tubhyd="hydrangea pot sidewalk", azaleas="azalea bush blooming front yard", kerbweed="weeds growing in sidewalk crack", pavedand="dandelion pavement crack", boxhedge="clipped privet hedge sidewalk", tubivy="stone urn planter flowers ivy trailing")
def get(u, t=30): return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=t).read()
have = {f.split("_")[0] for f in os.listdir(D)}; n = 0
for k in (sys.argv[1:] or Q):
    if k in have: continue
    try: R = json.loads(get("https://api.openverse.org/v1/images/?" + urllib.parse.urlencode(dict(q=Q[k], page_size=20, category="photograph"))))["results"]
    except urllib.error.HTTPError as e:
        print(k, e, flush=True)
        if e.code == 429: print("rate limit, stop"); break
        continue
    c = 0
    for r in R:
        if c >= 5 or (r.get("width") or 0) < 900: continue
        f = f"{k}_{c:02d}.jpg"
        try: b = get(r["url"])
        except Exception as e: print(k, str(e)[:80], flush=True); time.sleep(1.5); continue
        if b[:2] != b"\xff\xd8" or len(b) > 12e6: continue
        open(D + f, "wb").write(b); c += 1; n += 1; open(D + "links.md", "a", encoding="utf8").write(f"\n| {f} | [{(r.get('title') or '')[:70]}]({r.get('foreign_landing_url')}) | {(r.get('creator') or '')[:60]} | {r.get('license')} {r.get('license_version') or ''} |"); time.sleep(1.)
    print(k, c, flush=True); time.sleep(4)
print(n, "photos")
