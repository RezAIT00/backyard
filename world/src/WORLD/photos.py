"""photos.py: real reference photos (Wikimedia Commons, only to look at) -> checks/WORLD/photos + links.md.  photos.py find "words" ... prints candidates | photos.py get key "File:..." ... """
import sys, os, re, json; R = "C:/Backyard"; sys.path.insert(0, R + "/world/src/STREET"); import commons; api, get = commons.api, (lambda u: commons.get(u, 12))
D = R + "/checks/WORLD/photos/"
def find(q, n=11):
    j = api(generator="search", gsrsearch=q + " filetype:bitmap", gsrnamespace=6, gsrlimit=n, prop="imageinfo", iiprop="url|size|extmetadata", iiurlwidth=330, iiextmetadatafilter="LicenseShortName|Artist")
    return [(p["title"], p["imageinfo"][0]) for p in sorted(j.get("query", {}).get("pages", {}).values(), key=lambda p: p["index"]) if p["imageinfo"][0]["width"] > 1500]
if sys.argv[1] == "sheet":                                                    # contact sheet of a search, to choose by eye
    from PIL import Image, ImageDraw; import io; L = []
    for q in sys.argv[3:]:
        try: F = find(q)
        except BaseException as e: print("skip query", q, e, flush=True); continue
        for t, i in F:
            try: L.append((t, Image.open(io.BytesIO(get(i["thumburl"]))).convert("RGB")))
            except BaseException as e: print("skip", t, e)
    if not L: raise SystemExit("nothing found")
    o = Image.new("RGB", (6 * 320, 250 * -(-len(L) // 6)))
    for k, (t, im) in enumerate(L): im.thumbnail((320, 225)); o.paste(im, (k % 6 * 320, k // 6 * 250)); ImageDraw.Draw(o).text((k % 6 * 320 + 4, k // 6 * 250 + 230), f"{k} {t[5:52]}", fill="white")
    o.save(sys.argv[2], quality=85); json.dump([t for t, _ in L], open(sys.argv[2] + ".json", "w")); print(len(L))
if sys.argv[1] == "get":                                                      # get SHEET.jpg.json key:index ...
    T = json.load(open(sys.argv[2]))
    for a in sys.argv[3:]:
        k, i = a.split(":"); t = T[int(i)]; j = api(titles=t, prop="imageinfo", iiprop="url|extmetadata", iiurlwidth=1920, iiextmetadatafilter="LicenseShortName|Artist"); p = next(iter(j["query"]["pages"].values()))["imageinfo"][0]; open(D + k + ".jpg", "wb").write(get(p["thumburl"])); m = p["extmetadata"]; open(D + "links.md", "a", encoding="utf-8").write(f"- {k}.jpg: {p['descriptionurl']} ({m.get('LicenseShortName', {}).get('value')}, {re.sub('<[^>]+>', '', m.get('Artist', {}).get('value', ''))[:60]})\n"); print(k, t)
