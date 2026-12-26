"""rep.py   the sheets for MANAGER -> checks/LIGHT/report/: film.jpg (film frame | ours), store.jpg (real photo | ours | Cycles, path traced, same scene | real photo)"""
import cv2, os, time, numpy as np
R = "C:/Backyard/checks/"; O = R + "LIGHT/report/"; os.makedirs(O, exist_ok=True); W, H = 960, 540
def fit(p, t, w=W, h=H):
    im = cv2.imread(p) if isinstance(p, str) else p
    if im is None: im = np.full((h, w, 3), 60, np.uint8); t += " MISSING"
    a, b = im.shape[:2]; k = max(w / b, h / a); im = cv2.resize(im, (int(b * k + .5), int(a * k + .5)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_CUBIC); y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2; im = im[y:y + h, x:x + w].copy()
    cv2.putText(im, t, (10, 24), 0, .65, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(im, t, (10, 24), 0, .65, (255, 255, 255), 1, cv2.LINE_AA); return im
at = lambda p: time.strftime(" %H:%M", time.localtime(os.path.getmtime(p))) if os.path.exists(p) else ""
def film(names=("f0005", "f0330", "f0605", "f0820", "f1000", "f1240", "f1500", "f1757"), D=R + "LIGHT/a/"):
    for k in range(0, len(names), 4): cv2.imwrite(O + f"film{k//4+1}.jpg", np.vstack([np.hstack([fit(R + f"../assets/light/film_true/{n}.png", n + " film"), fit(D + n + ".png", n + " game" + at(D + n + ".png"))]) for n in names[k:k + 4]]), [1, 90])
def store(D=R + "LIGHT/ao/"):
    P = R + "SHOPS/photos/"; t = cv2.imread(R + "LIGHT/gr2/all.jpg"); cy = lambda i: t[i * 540:(i + 1) * 540, :960] if t is not None else None; r = []      # rows of gr2.py: door aisle counter shelf veg street
    for n, i, a, b in (("aisle", 1, "boston", "shelf7"), ("shelf", 3, "cans", "sauces"), ("counter", 2, "store1880", "counter7"), ("veg", 4, "veg", "peppers"), ("street", 5, "window2", "window1")):
        r.append(np.hstack([fit(P + a + ".jpg", "real photo"), fit(D + n + "_all.png", n + " game" + at(D + n + "_all.png")), fit(cy(i), n + " Cycles reference"), fit(P + b + ".jpg", "real photo")]))
    cv2.imwrite(O + "store.jpg", np.vstack(r), [1, 88])
if __name__ == "__main__": film(); store(); print(os.listdir(O))
