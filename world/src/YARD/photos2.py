"""photos2.py: real photographs by word search (Wikimedia Commons), only to compare with"""
import photos as P, time, re
Q = dict(lawnnear=["grass lawn tree shadow dappled sunlight", "mowed grass close up lawn summer", "lawn with clover patches"], fencenear=["weathered wooden privacy fence", "old cedar fence backyard"], shednear=["old wooden garden shed backyard"], crown=["maple tree crown from below sunlight leaves"], washnear=["laundry on clothesline garden sunlight"])
R = []
for k, v in Q.items():
    for q in v:
        try:
            r = P.api(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=12, prop="imageinfo", iiprop="url|size|extmetadata|mime", iiurlwidth=1280)
            x = sorted(r.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"])
            R += [(k, p["title"], p["imageinfo"][0]) for p in x if p["imageinfo"][0]["width"] >= 1400 and p["imageinfo"][0]["mime"] == "image/jpeg"][:5]
        except Exception as e: print(q, e)
        time.sleep(12)
s = set(); R = [x for x in R if not (x[1] in s or s.add(x[1]))]; L = []
for a in enumerate(R, 300):
    t = P.get(a); time.sleep(2)
    if t: L.append(t)
open(P.D + "links.md", "a", encoding="utf8").write("\n" + "\n".join(L)); print(len(L), "of", len(R))
