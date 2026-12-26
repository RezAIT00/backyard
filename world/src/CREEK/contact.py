"""contact sheet: python contact.py OUT.jpg cols w h FILE.."""
import sys, cv2, numpy as np, os
o, n, W, H = sys.argv[1], *map(int, sys.argv[2:5]); T = []
for i, f in enumerate(sys.argv[5:]):
    a = cv2.imdecode(np.fromfile(f, np.uint8), 1); h, w = a.shape[:2]; s = min(W / w, H / h); b = np.zeros((H + 18, W, 3), np.uint8); c = cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); b[:c.shape[0], :c.shape[1]] = c; cv2.putText(b, f"{i} {os.path.basename(f)[:48]}", (4, H + 13), 0, .42, (255, 255, 255), 1); T.append(b)
while len(T) % n: T.append(np.zeros_like(T[0]))
cv2.imencode(".jpg", np.vstack([np.hstack(T[k:k + n]) for k in range(0, len(T), n)]), [1, 88])[1].tofile(o)
