"""Builds assets/objaverse_index.json for unreal/tools/objv.py from the public Objaverse 1.0 annotation files (Hugging Face, allenai/objaverse). LVIS subset, only CC-BY and CC0. Run once: python objv_index.py"""
import os, json, gzip, urllib.request, concurrent.futures as cf, time
ROOT = os.path.expanduser("~/demos/backyard-pov"); B = "https://huggingface.co/datasets/allenai/objaverse/resolve/main/"; UA = {"User-Agent": "asset-fetch/1.0"}
def get(p):
    for n in range(5):
        try: return json.loads(gzip.decompress(urllib.request.urlopen(urllib.request.Request(B + p, headers=UA), timeout=180).read()))
        except Exception as e: err = e; time.sleep(2 * n + 1)
    raise err
L = get("lvis-annotations.json.gz"); P = get("object-paths.json.gz"); cat = {}
for c, us in L.items():
    for u in us: cat.setdefault(u, []).append(c.lower())
print("lvis", len(cat), "objects", len(P), "categories", len(L), flush=True); I = {}; lics = {}
def part(d):
    out = {}; lc = {}
    for u, m in get(f"metadata/{d}.json.gz").items():
        if u not in cat: continue
        lc[m.get("license")] = lc.get(m.get("license"), 0) + 1
        if m.get("license") not in ("by", "cc0") or m.get("isAgeRestricted"): continue
        th = sorted(m.get("thumbnails", {}).get("images", []), key=lambda t: abs(t["width"] - 256)); g = m.get("archives", {}).get("glb") or {}; us = m.get("user", {})
        out[u] = dict(n=m.get("name") or "", by=us.get("displayName") or us.get("username") or "", lic=m["license"], url=m.get("viewerUrl") or "", faces=m.get("faceCount") or 0, tex=g.get("textureCount") or 0, sz=g.get("size") or 0, likes=m.get("likeCount") or 0, tags=[t.get("name", "") for t in m.get("tags", [])][:12], th=th[0]["url"] if th else "", c=cat[u], p=P[u])
    return out, lc
D = sorted({P[u].split("/")[1] for u in cat if u in P}); print("parts", len(D), flush=True)
with cf.ThreadPoolExecutor(10) as ex:
    for i, (o, lc) in enumerate(ex.map(part, D)):
        I.update(o)
        for k, v in lc.items(): lics[k] = lics.get(k, 0) + v
        if i % 20 == 0: print(i, len(I), flush=True)
q = os.path.join(ROOT, "assets", "objaverse_index.json"); json.dump(I, open(q + ".tmp", "w", encoding="utf-8")); os.replace(q + ".tmp", q); print("DONE", len(I), lics, os.path.getsize(q) / 1e6, "MB")
