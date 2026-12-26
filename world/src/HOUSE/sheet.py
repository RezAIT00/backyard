"""sheet.py OUT.jpg LEFT[:ax[:ay[:zoom]]] OURS[:..] RIGHT[:..]   photo | ours | photo, 2256 x 540 like checks/SHOPS/cmp_produce.jpg. ax, ay = what part of the picture stays (0 left/top .. 1), zoom > 1 = closer. Prints brightness of the three"""
import sys, cv2, numpy as np
R = "C:/Backyard/checks/HOUSE/"
def cut(a, w, h=540):
    p = a.split(":"); f = next(q for q in (R + p[0], R + "photos/" + p[0] + ".jpg", R + "ue3/" + p[0] + ".png") if cv2.imread(q, 0) is not None); i = cv2.imread(f); ax, ay, z = [float(x) for x in p[1:] + [".5", ".5", "1"][len(p) - 1:]]
    H, W = i.shape[:2]; s = min(W / w, H / h) / z; cw, ch = int(w * s), int(h * s); x, y = int((W - cw) * ax), int((H - ch) * ay); return cv2.resize(i[y:y + ch, x:x + cw], (w, h), interpolation=cv2.INTER_AREA if s > 1 else cv2.INTER_CUBIC)
T = [cut(a, w) for a, w in zip(sys.argv[2:5], (640, 960, 640))]; b = np.zeros((540, 8, 3), np.uint8); cv2.imwrite(R + sys.argv[1], np.hstack([T[0], b, T[1], b, T[2]]), [cv2.IMWRITE_JPEG_QUALITY, 93])
for n, t in zip(("left", "ours", "right"), T): g = cv2.cvtColor(t, cv2.COLOR_BGR2GRAY); print(n, "dark 5 %", int(np.percentile(g, 5)), "middle", int(np.median(g)), "bright 95 %", int(np.percentile(g, 95)), "white", f"{(g > 250).mean():.1%}", "saturation", int(cv2.cvtColor(t, cv2.COLOR_BGR2HSV)[..., 1].mean()))
