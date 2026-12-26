"""foodphotos.py: real food photographs for the packages, only CC0 / public domain, from Wikimedia Commons.
python foodphotos.py find name=query ...   -> tex/real/cand/NAME_i.jpg + contact sheet checks/SHOPS/z_foodcand.jpg;   python foodphotos.py take NAME=i ...  -> tex/real/NAME.jpg (1400 px) + tex/real/sources.json"""
import sys; A = sys.argv
import json, os, re, time, urllib.parse, urllib.request, urllib.error
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw
D = os.path.dirname(os.path.abspath(__file__)) + "/tex/real/"; UA = {"User-Agent": "reference-photo-lookup/1.0 (python urllib)"}; os.makedirs(D + "cand", exist_ok=True); L = D + "cand/list.json"; J = json.load(open(L)) if os.path.exists(L) else {}
def api(**k):
    u = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode(dict(k, format="json"))
    for t in range(14):
        try:
            j = json.load(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30))
            if "error" not in j: return j
            print(str(j["error"])[:160].encode("ascii", "replace").decode(), flush=True); time.sleep(6 + 4 * t)
        except urllib.error.HTTPError as e: time.sleep(min(30, float(e.headers.get("Retry-After") or 4 + 2 * t)))
        except Exception: time.sleep(2)
    return {}
def load(u, f):
    for t in range(4):
        try: open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()); return f
        except Exception: time.sleep(2 * (t + 1))
def find(nq):
    n, q = nq; time.sleep(1.2); r = api(action="query", generator="search", gsrsearch=q + " filetype:bitmap haslicense:unrestricted", gsrnamespace=6, gsrlimit=25, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=400); o = []
    for p in sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]):
        i = p["imageinfo"][0]; m = i.get("extmetadata", {}); lic = m.get("LicenseShortName", {}).get("value", "?")
        if re.search("cc0|public domain|^pd", lic, re.I) and min(i["width"], i["height"]) >= 900: o.append(dict(title=p["title"], page=i["descriptionurl"], lic=lic, by=re.sub("<[^>]+>", "", m.get("Artist", {}).get("value", "?")).strip()[:60], thumb=i["thumburl"]))
    o = o[:7]; [load(x["thumb"], f"{D}cand/{n}_{k}.jpg") for k, x in enumerate(o)]; return n, o
if A[1] == "find":
    with ThreadPoolExecutor(1) as ex: [J.__setitem__(n, o) for n, o in ex.map(find, [a.split("=", 1) for a in A[2:] if not J.get(a.split("=")[0])])]
    json.dump(J, open(L, "w"), indent=1); N = [a.split("=")[0] for a in A[2:]]; S = Image.new("RGB", (1960, 170 * len(N)), "white"); d = ImageDraw.Draw(S)
    for y, n in enumerate(N):
        d.text((4, y * 170 + 60), n, fill="black")
        for k in range(len(J[n])):
            try: im = Image.open(f"{D}cand/{n}_{k}.jpg").convert("RGB"); im.thumbnail((262, 164)); S.paste(im, (90 + k * 266, y * 170)); d.text((94 + k * 266, y * 170 + 3), str(k), fill="yellow", stroke_width=2, stroke_fill="black")
            except Exception: pass
    S.save(D + "../../../../../checks/SHOPS/z_foodcand.jpg", quality=85); print({n: len(J[n]) for n in N})
else:
    K = json.load(open(D + "sources.json")) if os.path.exists(D + "sources.json") else {}
    def take(a):
        n, k = a.split("="); x = J[n][int(k)]; load(re.sub(r"/\d+px-", "/1280px-", x["thumb"]), D + n + ".jpg"); return n, x
    with ThreadPoolExecutor(3) as ex: [K.__setitem__(n, {k: x[k] for k in ("title", "page", "lic", "by")}) for n, x in ex.map(take, A[2:])]
    json.dump(K, open(D + "sources.json", "w"), indent=1); print(len(K), [n for n in K if not os.path.exists(D + n + ".jpg")])
