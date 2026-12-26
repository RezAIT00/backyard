"""photos.py: real photographs from Wikimedia Commons, only to compare with (checks/FLORA/photos + links.md)"""
import urllib.request, urllib.parse, json, re, sys, os, time
D = "C:/Backyard/checks/FLORA/photos/"; UA = {"User-Agent": "Mozilla/5.0 (reference image fetch script)"}
Q = dict(street=["tree lined residential street sidewalk spring United States", "suburban street sidewalk grass strip trees", "street trees residential neighborhood May"], lawn=["front lawn house grass suburb", "lawn grass close up dandelion", "mown lawn closeup"], hedge=["boxwood hedge front yard house", "privet hedge sidewalk"], weeds=["weeds sidewalk crack", "grass growing in pavement cracks curb"], bed=["tulips front garden house bed", "foundation planting shrubs house"], tree=["linden tree street trunk base", "red maple street tree trunk sidewalk", "maple tree spring leaves street"], town=["main street small town sidewalk street tree storefront", "street tree pit sidewalk grate shop"], cherry=["cherry tree bloom front yard"])
def api(**k): return json.load(urllib.request.urlopen(urllib.request.Request("https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(k, format="json", action="query")), headers=UA), timeout=25))
from concurrent.futures import ThreadPoolExecutor
def look(a):
    k, q = a
    try: r = api(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=9, prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=1280)
    except Exception as e: print(k, q, e); return []
    return [(k, p["title"], p["imageinfo"][0]) for p in r.get("query", {}).get("pages", {}).values() if p["imageinfo"][0]["width"] >= 1400 and p["imageinfo"][0]["mime"] == "image/jpeg"]
def get(a):
    i, (k, t, f) = a; n = f"{k}_{i:03d}.jpg"
    for w in range(3):
        try: open(D + n, "wb").write(urllib.request.urlopen(urllib.request.Request(f["thumburl"], headers=UA), timeout=30).read()); break
        except Exception as e: time.sleep(1.5 + w * 2); n0 = str(e)
    else: print(n, n0); return None
    m = f["extmetadata"]; g = lambda x: re.sub("<[^>]+>", "", m.get(x, {}).get("value", "")).strip()[:80]; return f"| {n} | [{t[5:80]}]({f['descriptionurl']}) | {g('Artist')} | {g('LicenseShortName')} |"
if __name__ == "__main__":
    Q.update(oak=["oak tree spring leaves street sunlight", "Quercus rubra trunk", "oak tree looking up canopy"], up=["looking up maple canopy leaves sunlight", "maple tree crown from below"], grate=["street tree grate sidewalk"])
    have = {os.path.basename(f).split("_")[0] for f in os.listdir(D)}; R = []
    for k, v in Q.items():
        if k in have: continue
        for q in v: R += look((k, q)); time.sleep(2.5)
    s = set(); R = [x for x in R if not (x[1] in s or s.add(x[1]))]; print(len(R))
    with ThreadPoolExecutor(2) as ex: L = [x for x in ex.map(get, enumerate(R, 100)) if x]
    new = not os.path.exists(D + "links.md"); open(D + "links.md", "a", encoding="utf8").write("" if not new else "Real photographs, only for comparing, nothing of them goes into the game.\n\n| file | source | author | licence |\n|---|---|---|---|\n" + "\n".join(L)); print(len(L), "photos")
