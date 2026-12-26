"""contact sheet of pictures.   python sheet.py OUT.jpg COLS W FILE .."""
import sys, cv2, numpy as np
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.resize(cv2.imread(f), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for f in sys.argv[4:]]
while len(I) % c: I.append(I[0] * 0)
cv2.imwrite(o, np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)]))
