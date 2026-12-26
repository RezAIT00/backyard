"""Downloads ambientCG leaf and flower scans (CC0) into assets/other/acg/NAME/.   python get_leaves.py list | python get_leaves.py LeafSet001 ..."""
import sys, os, io, json, zipfile, urllib.request
R = os.path.expanduser("~/demos/backyard-pov/assets/other/acg"); os.makedirs(R, exist_ok=True)
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={"User-Agent": "asset-fetch/1.0"}), timeout=180).read()
if sys.argv[1] == "list":
    out = []
    for q in ("leaf", "flower", "foliage", "grass", "needle", "moss"):
        j = json.loads(get(f"https://ambientcg.com/api/v2/full_json?q={q}&limit=100&include=imageData,tagData")); out += [(a["assetId"], a.get("dataType"), ",".join(a.get("tags", []))[:90], a.get("previewImage", {}).get("256-PNG")) for a in j["foundAssets"]]
    out = sorted(set(out)); json.dump(out, open(R + "/list.json", "w")); [print(*o[:3]) for o in out]
else:
    for n in sys.argv[1:]:
        d = f"{R}/{n}"
        if os.path.isdir(d) and len(os.listdir(d)) > 1: continue
        for v in ("2K-JPG", "1K-JPG"):
            try: z = zipfile.ZipFile(io.BytesIO(get(f"https://ambientcg.com/get?file={n}_{v}.zip"))); break
            except Exception as e: print(n, v, e); z = None
        if not z: continue
        os.makedirs(d, exist_ok=True)
        for m in z.namelist():
            if m.lower().endswith((".jpg", ".png")) and any(k in m for k in ("Color", "Opacity", "NormalGL", "Roughness", "Displacement")): open(d + "/" + os.path.basename(m), "wb").write(z.read(m))
        print(n, os.listdir(d))
