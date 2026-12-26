"""photos7.py NAME ...   reference photos from iNaturalist (only cc0 / cc-by): thumbnails into photos/th/i_NAME_k.jpg, then  photos7.py get NAME k ...  fetches the big one and notes author and licence in links.md"""
import sys, json, os, time, urllib.request, urllib.parse
D = "C:/Backyard/checks/FLORA/photos/"; UA = {"User-Agent": "reference-photo-fetch/1.0"}
Q = dict(plantain="Plantago major", dandelion="Taraxacum officinale", poa="Poa annua", knotweed="Polygonum aviculare", spurge="Euphorbia maculata", crab="Digitaria sanguinalis", privet="Ligustrum ovalifolium", petunia="Petunia × atkinsiana", pansy="Viola × wittrockiana", ivy="Hedera helix", bighyd="Hydrangea macrophylla", purslane="Portulaca oleracea")
def api(**k): return json.load(urllib.request.urlopen(urllib.request.Request("https://api.inaturalist.org/v1/observations?" + urllib.parse.urlencode(k), headers=UA), timeout=40))
def save(u, f): open(f, "wb").write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read())
a = sys.argv[1:]
if a[0] == "get":
    J = json.load(open(D + f"th/i_{a[1]}.json"))
    for k in map(int, a[2:]): p = J[k]; f = f"i_{a[1]}_{k}.jpg"; save(p["url"].replace("medium", "large"), D + f); open(D + "links.md", "a", encoding="utf-8").write(f"- {f}: https://www.inaturalist.org/observations/{p['id']} | {p['by']} | {p['lic']}\n"); print(f, p["lic"])
else:
    os.makedirs(D + "th", exist_ok=True)
    for n in a:
        J = []; r = api(taxon_name=Q[n], photo_license="cc0,cc-by", per_page=60, order_by="votes", quality_grade="research" if n not in ("petunia", "pansy", "bighyd", "privet") else "any")
        for o in r["results"]:
            for p in o["photos"][:2]:
                if p.get("license_code") in ("cc0", "cc-by"): J.append(dict(id=o["id"], url=p["url"].replace("square", "medium"), lic=p["license_code"], by=p["attribution"]))
        J = J[:24]; json.dump(J, open(D + f"th/i_{n}.json", "w"))
        for k, p in enumerate(J):
            try: save(p["url"], D + f"th/i_{n}_{k:02d}.jpg")
            except Exception as e: print(n, k, e)
        print(n, len(J), flush=True); time.sleep(1.5)
