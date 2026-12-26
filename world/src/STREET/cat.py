"""python cat.py TAG "Category" ["Category"...]   contact sheet of Commons category pages (reference only);  python cat.py get TAG INDEX NAME [width]"""
import sys, json, re, html, os, io, time, urllib.request, urllib.parse, urllib.error; from concurrent.futures import ThreadPoolExecutor
D = os.path.expanduser("~/demos/backyard-pov/checks/STREET/photos"); UA = {"User-Agent": "reference-photo-lookup/1.0"}
def load(u, n=4):
    for i in range(n):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=40).read()
        except urllib.error.HTTPError as e:
            if e.code != 429 or i == n - 1: raise
            time.sleep(min(20, float(e.headers.get("Retry-After") or 5) + 1))
if sys.argv[1] == "get":
    r = json.load(open(f"{D}/c_{sys.argv[2]}.json", encoding="utf-8"))[int(sys.argv[3])]; w = sys.argv[5] if len(sys.argv) > 5 else "1280"
    b = load(re.sub(r"/\d+px-", "/" + w + "px-", r["thumb"]), 6); open(f"{D}/{sys.argv[4]}.jpg", "wb").write(b)
    open(D + "/LINKS.md", "a", encoding="utf-8").write(f"- {sys.argv[4]}: https://commons.wikimedia.org/wiki/File:{urllib.parse.quote(r['file'].replace(' ', '_'))}\n"); print("ok", sys.argv[4], len(b))
else:
    from PIL import Image, ImageDraw
    P, subs = [], []
    for c in sys.argv[2:]:
        try: h = load("https://commons.wikimedia.org/wiki/Category:" + urllib.parse.quote(c.replace(" ", "_"))).decode()
        except Exception as e: print("NO", c, e); continue
        subs += [html.unescape(x) for x in re.findall(r'title="Category:([^"]+)"', h)]
        for m in re.finditer(r'<a href="/wiki/File:[^"]+"[^>]*title="File:([^"]+)"[^>]*><img[^>]*src="([^"]+)"', h): P.append(dict(file=html.unescape(m[1]), thumb=m[2]))
        for m in re.finditer(r'<a href="/wiki/File:([^"]+)" class="mw-file-description"[^>]*><img[^>]*src="([^"]+)"', h):
            f = urllib.parse.unquote(html.unescape(m[1])).replace("_", " ")
            if f not in [p["file"] for p in P]: P.append(dict(file=f, thumb=m[2]))
    P = [p for p in P if p["file"].lower().endswith(("jpg", "jpeg"))][:72]; json.dump(P, open(f"{D}/c_{sys.argv[1]}.json", "w", encoding="utf-8"))
    def g(p):
        try: im = Image.open(io.BytesIO(load(p["thumb"], 3))).convert("RGB"); im.thumbnail((250, 190)); return im
        except Exception as e: return None
    with ThreadPoolExecutor(4) as ex: I = list(ex.map(g, P))
    W = Image.new("RGB", (8 * 252, 192 * max(1, (len(P) + 7) // 8)))
    for i, im in enumerate(I):
        if im: W.paste(im, (i % 8 * 252, i // 8 * 192)); ImageDraw.Draw(W).text((i % 8 * 252 + 4, i // 8 * 192 + 4), str(i), fill=(255, 0, 0), font_size=24)
    W.save(f"{D}/c_{sys.argv[1]}.jpg", quality=85); print(sys.argv[1], len(P), "missing", sum(i is None for i in I), "subs", subs[:40])
