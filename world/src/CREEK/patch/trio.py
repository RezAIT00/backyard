"""our picture between two real photos.   python trio.py OUT.jpg H OURS.jpg PHOTO_A PHOTO_B [OURS A B ..]   photos by a piece of their file name, "name@x0,y0,x1,y1" = crop in parts of the picture. One row per view"""
import sys, glob, os, cv2, numpy as np
P = "C:/Backyard/checks/CREEK/photos/"; H = int(sys.argv[2]); a = sys.argv[3:]; rows = []
def rd(f): return cv2.imdecode(np.fromfile(f, np.uint8), 1)
def ph(n, W):
    n, _, c = n.partition("@"); im = rd(next(f for f in sorted(glob.glob(P + "*.jpg")) if n.lower() in os.path.basename(f).lower())); h, w = im.shape[:2]
    if c: x0, y0, x1, y1 = (float(q) for q in c.split(",")); im = im[int(y0 * h):int(y1 * h), int(x0 * w):int(x1 * w)]; h, w = im.shape[:2]
    s = max(W / w, H / h); im = cv2.resize(im, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); y, x = (im.shape[0] - H) // 2, (im.shape[1] - W) // 2; return im[y:y + H, x:x + W]
for i in range(0, len(a), 3): o = rd(a[i]); W = int(o.shape[1] * H / o.shape[0]); W = min(W, int(H * 1.5)); o = cv2.resize(o, (int(o.shape[1] * H / o.shape[0]), H), interpolation=cv2.INTER_AREA); x = (o.shape[1] - W) // 2; o = o[:, x:x + W]; g = np.zeros((H, 6, 3), np.uint8); rows.append(np.hstack([ph(a[i + 1], W), g, o, g, ph(a[i + 2], W)])); rows.append(np.zeros((6, rows[0].shape[1], 3), np.uint8))
cv2.imencode(".jpg", np.vstack(rows[:-1]), [1, 92])[1].tofile(sys.argv[1])
