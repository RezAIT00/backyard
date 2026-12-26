"""photos6.py KIND ...: reference photographs from Wikimedia Commons by full text search, only to compare with -> checks/FLORA/photos/s_KIND_n.jpg + links.md"""
import sys, re, time; sys.path.insert(0, "../STREET"); import commons
D = "../../../checks/FLORA/photos/"
Q = dict(ger="red pelargonium flower pot street", pansy="tulips pansies planter", azalea="azalea shrub garden", azaleaclose="pink azalea flowers", kerbweed="weeds pavement", kerbweed2="dandelion pavement", hedge="privet hedge", tubhyd="hydrangea in pot street", petunia="white petunias planter")
for k in sys.argv[1:] or Q:
    for t_ in range(6):
      J = commons.api(generator="search", gsrsearch=Q[k] + " filetype:bitmap", gsrnamespace=6, gsrlimit=16, prop="imageinfo", iiprop="url|extmetadata|size", iiurlwidth=1280); n = 0
      if "error" not in J: break
      time.sleep(12)
    for p in sorted(J.get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 99)):
        i = p["imageinfo"][0]; m = i.get("extmetadata", {})
        if i["width"] < 1000 or i["width"] < i["height"] or n >= 5: continue
        b = commons.get(i["thumburl"])
        if b[:2] != b"\xff\xd8": continue
        open(f"{D}s_{k}_{n}.jpg", "wb").write(b); open(D + "links.md", "a", encoding="utf8").write(f"\n| s_{k}_{n}.jpg | [{p['title'][5:75]}]({i['descriptionurl']}) | {re.sub('<[^>]*>', '', m.get('Artist', {}).get('value', ''))[:50].strip()} | {m.get('LicenseShortName', {}).get('value', '')} |"); n += 1
    print(k, len(J.get('query', {}).get('pages', {})), n, J.get('error', {}).get('code', ''), flush=True)
