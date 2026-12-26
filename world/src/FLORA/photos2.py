"""photos2.py [KIND ...]: real photographs through the Openverse search (openly licensed), only to compare with -> checks/FLORA/photos + links.md. Slow on purpose."""
import urllib.request, urllib.parse, urllib.error, json, os, sys, time
D = "C:/Backyard/checks/FLORA/photos/"; UA = {"User-Agent": "Mozilla/5.0 (reference image fetch script)"}
Q = dict(pit="street tree sidewalk tree pit", hedgerow="clipped hedge sidewalk house", tree="maple street tree sidewalk", trunk="maple tree trunk base roots grass", oak="oak tree lawn", oaktrunk="oak tree trunk bark", up="looking up tree canopy leaves sunlight", lawn="front lawn suburban house", grass="lawn grass clover dandelion", hedge="hedge front yard sidewalk", bed="tulip flower bed front yard", weeds="weeds sidewalk crack", town="main street small town sidewalk tree", grate="tree grate sidewalk", creek="wooden footbridge creek forest", ferns="forest floor ferns moss log", woods="spring woodland path undergrowth")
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
        if c >= 7 or (r.get("width") or 0) < 900: continue
        f = f"{k}_{c:02d}.jpg"
        try: b = get(r["url"])
        except Exception as e: print(k, str(e)[:80], flush=True); time.sleep(1.5); continue
        if b[:2] != b"\xff\xd8" or len(b) > 12e6: continue
        open(D + f, "wb").write(b); c += 1; n += 1; open(D + "links.md", "a", encoding="utf8").write(f"\n| {f} | [{(r.get('title') or '')[:70]}]({r.get('foreign_landing_url')}) | {(r.get('creator') or '')[:60]} | {r.get('license')} {r.get('license_version') or ''} |"); time.sleep(1.)
    print(k, c, flush=True); time.sleep(4)
print(n, "photos")
