"""photos3.py: a few reference photographs from Wikimedia Commons, only to compare with -> checks/FLORA/photos/c_KIND_n.jpg + links.md"""
import sys, re; sys.path.insert(0, "../STREET"); import commons
D = "../../../checks/FLORA/photos/"; Q = dict(pit="tree pit street", grate="tree grate sidewalk", hedge="privet hedge", linden="street trees sidewalk shops")
C = dict(tubger=("Pelargonium in pots", "Pelargonium × hortorum cultivars", "Flower pots with Pelargonium"), tub=("Planters in the United States", "Flower planters", "Flower tubs", "Plant containers"), pansy=("Viola × wittrockiana in pots", "Viola × wittrockiana cultivars"), azalea=("Rhododendron (azaleas) in the United States", "Azaleas", "Rhododendron subgenus Tsutsusi"), kerbweed=("Plants growing in pavement cracks", "Plants in pavement cracks", "Weeds"), hydtub=("Hydrangea macrophylla in pots", "Hydrangea macrophylla"))
for k in sys.argv[1:] or C:
  for cat in C[k]:
    J = commons.api(generator="categorymembers", gcmtitle="Category:" + cat, gcmtype="file", gcmlimit=14, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1280); n = 0
    for p in J.get("query", {}).get("pages", {}).values():
        i = p["imageinfo"][0]; m = i.get("extmetadata", {})
        if i["width"] < 1000 or i["width"] < i["height"] or n >= 4: continue
        b = commons.get(i["thumburl"])
        if b[:2] != b"\xff\xd8": continue
        open(f"{D}c_{k}_{n}.jpg", "wb").write(b); open(D + "links.md", "a", encoding="utf8").write(f"\n| c_{k}_{n}.jpg | [{p['title'][5:75]}]({i['descriptionurl']}) | {re.sub('<[^>]*>', '', m.get('Artist', {}).get('value', ''))[:50].strip()} | {m.get('LicenseShortName', {}).get('value', '')} |"); n += 1
    print(k, cat, len(J.get('query', {}).get('pages', {})), n, J.get('error', {}).get('code', ''), flush=True)
    if n: break
