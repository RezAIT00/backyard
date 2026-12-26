"""close-ups of pictures of a set, side by side:  $Y crop.py SET OUT.jpg n009:420,130,300[,200] ...   (x, y, width[, height] in a picture 960 wide; a path with / is taken as it is)"""
import cv2, numpy as np, sys, os
R = "C:/Backyard/checks/WORLD/inspect/"; S, out, *P = sys.argv[1:]; o = []
for p in P:
    n, b = p.rsplit(":", 1); x, y, w, *h = map(float, b.split(",")); h = h[0] if h else w * 2 / 3; f = n if "/" in n else f"{R}{S}/{n}"; f += "" if f[-4:] in (".jpg", ".png") else ".jpg"
    i = cv2.imread(f); k = i.shape[1] / 960; j = i[int(max(y, 0) * k):int((y + h) * k), int(max(x, 0) * k):int((x + w) * k)]; s = min(940 / j.shape[1], 627 / j.shape[0]); j = cv2.resize(j, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC); q = np.zeros((630, 944, 3), np.uint8); q[:j.shape[0], :j.shape[1]] = j; cv2.putText(q, os.path.basename(n), (8, 30), 0, 1, (0, 255, 255), 2); o.append(q)
if len(o) % 2: o.append(o[0] * 0)
f = out if "/" in out else f"{R}{S}/s/{out}"; os.makedirs(os.path.dirname(f), exist_ok=True); cv2.imwrite(f, np.vstack([np.hstack(o[i:i + 2]) for i in range(0, len(o), 2)]), [1, 88]); print(f)
