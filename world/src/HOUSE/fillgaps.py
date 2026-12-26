"""fillgaps.py AREA...   (plain Python, after the bake, before the import) pixels of the baked sheets that no face ever reached are exactly black in colour and roughness.
Thin faces (chips, crumbs) pick them up as black dashes, and from far away they darken every seam. Each takes the pixel of the nearest baked place, in all three pictures. Four sheets at once, 5 to 10 s each. Running it twice changes nothing"""
import sys, os, glob, json, cv2, numpy as np; from concurrent.futures import ThreadPoolExecutor
T = "C:/Backyard/unreal/export/tex/"; cv2.setNumThreads(2)
def one(p):
    I = {k: cv2.imread(f"{p}_{k}.png", cv2.IMREAD_UNCHANGED) for k in ("base", "orm", "n")}; b, o = I["base"], I["orm"]
    if b is None or o is None or b.shape[:2] != o.shape[:2]: return f"{os.path.basename(p)} skipped"
    hole = (b[..., :3].max(2) == 0) & (o[..., :3].max(2) == 0); s = hole.mean()
    if not hole.any() or hole.all(): return f"{os.path.basename(p)} nothing to fill"
    _, l = cv2.distanceTransformWithLabels(hole.astype(np.uint8), cv2.DIST_L2, 5, labelType=cv2.DIST_LABEL_PIXEL); at = np.zeros(l.max() + 1, np.int64); q = np.nonzero(~hole.ravel())[0]; at[l.ravel()[q]] = q; src = at[l[hole]]
    for k, i in I.items():
        if i is None or i.shape[:2] != hole.shape: continue
        i[hole] = i.reshape(-1, i.shape[2])[src]; t = f"{p}_{k}.tmp.png"; assert cv2.imwrite(t, i, [cv2.IMWRITE_PNG_COMPRESSION, 3]); os.replace(t, f"{p}_{k}.png")
    return f"{os.path.basename(p)} filled {s:.0%}"
WISH = {"PROPS_small_coir": {"shape": "area"}}      # the door mat's fibres: Nanite dropped them from 1.5 m on and left a sheet of brown card. "area" = fewer but wider ones
def wish(a):
    f = T + f"../{a}.json"; J = json.load(open(f, encoding="utf8")); n = 0
    for r in J["meshes"]:
        w = WISH.get(r["name"], {})
        if any(r.get(k) != v for k, v in w.items()): r.update(w); n += 1; print("WISH", r["name"], w)
    if n: json.dump(J, open(f + ".tmp", "w", encoding="utf8")); os.replace(f + ".tmp", f)
if __name__ == "__main__":
    [wish(a) for a in sys.argv[1:] if any(k.startswith(a + "_") for k in WISH)]
    P = sorted({f[:-9] for a in sys.argv[1:] for f in glob.glob(f"{T}{a}_[0-9]*_base.png")})
    with ThreadPoolExecutor(4) as x: [print("GAPS", r, flush=True) for r in x.map(one, P)]
