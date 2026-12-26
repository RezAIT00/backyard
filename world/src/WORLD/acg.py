"""acg.py ID[:4K] ...    ambientCG (CC0) textures -> assets/acg/ID/*.jpg, several at once"""
import sys, os, io, zipfile, urllib.request, concurrent.futures as cf; D = "C:/Backyard/assets/acg/"
def one(a):
    i, r = (a.split(":") + ["2K"])[:2]; o = D + i
    if os.path.isdir(o) and any(f"_{r}-" in f for f in os.listdir(o)): return i, "there"
    for ext in ("JPG", "PNG"):
        try: b = urllib.request.urlopen(urllib.request.Request(f"https://ambientcg.com/get?file={i}_{r}-{ext}.zip", headers={"User-Agent": "blender-asset-fetch/1.0"}), timeout=280).read(); break
        except Exception as e: b = None; err = e
    if b is None: return i, str(err)
    os.makedirs(o, exist_ok=True); z = zipfile.ZipFile(io.BytesIO(b))
    for n in z.namelist():
        if n.lower().endswith((".jpg", ".png")) and "/" not in n and ".." not in n: open(f"{o}/{n}", "wb").write(z.read(n))
    return i, [n for n in os.listdir(o)]
if __name__ == "__main__":
    for r in cf.ThreadPoolExecutor(5).map(one, sys.argv[1:]): print(*r, flush=True)
