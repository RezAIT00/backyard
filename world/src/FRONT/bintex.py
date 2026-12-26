"""takes the graffiti (a known cartoon figure, words) and the city logo off the two scanned bins.  python bintex.py  -> assets/house/bin_a.png (green), bin_b.png (teal)"""
import cv2, numpy as np; R = "C:/Backyard/assets/"
def clean(src, out, boxes, thr, everywhere=None):
    a = cv2.imread(R + "conv/tex/" + src); h, w = a.shape[:2]; k = w / 800; m = np.zeros((h, w), np.uint8); lab = cv2.cvtColor(a, cv2.COLOR_BGR2LAB).astype(np.float32)
    for x0, y0, x1, y1 in boxes:
        s = np.s_[int(y0 * k):int(y1 * k), int(x0 * k):int(x1 * k)]; d = np.linalg.norm((lab[s] - np.median(lab[s].reshape(-1, 3), 0)) * (.6, 1, 1), axis=2); m[s] = np.maximum(m[s], (d > thr).astype(np.uint8) * 255)
    if everywhere: hsv = cv2.cvtColor(a, cv2.COLOR_BGR2HSV); m |= cv2.inRange(hsv, (0, 120, 90), (8, 255, 255)) | cv2.inRange(hsv, (172, 120, 90), (180, 255, 255)) | cv2.inRange(a, (215, 215, 215), (255, 255, 255))
    m = cv2.dilate(m, np.ones((5, 5), np.uint8), iterations=2); b = cv2.inpaint(a, m, 5, cv2.INPAINT_TELEA); n = np.random.default_rng(1).normal(0, 2.2, (h, w, 1)); b = np.where(m[..., None] > 0, np.clip(b + n, 0, 255), b).astype(np.uint8); cv2.imwrite(R + "house/" + out, b); return b
b = clean("f_bin2_0_base.png", "bin_b.png", [(340, 45, 610, 245), (0, 80, 60, 245), (605, 120, 668, 225), (530, 280, 605, 350), (600, 375, 668, 432), (600, 532, 668, 585), (200, 612, 260, 662), (195, 690, 440, 748), (30, 575, 60, 602)], 9, True)
g = clean("f_bin_0_base.png", "bin_a.png", [(58, 728, 110, 788)], 16)
q = cv2.imread(R + "house/bin_a.png"); assert q.shape[0] == 1024; h_ = np.zeros(q.shape[:2], np.uint8); h_[372:401, 303:331] = 1     # a white sticker on the lid with the sign of a real company: drawn new from the plastic round it
# the tips of the sticker lie on the next patch of the layout (0:22, 54:86); the edge towards it gets that patch's tone, so no seam shows
bg = np.abs(q.astype(int) - (75, 75, 75)).max(2) < 8; m = cv2.dilate(((q.min(2) > 205) & (h_ > 0)).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=3) & h_ & ~bg; m[384:396, 325:337] = (~bg)[384:396, 325:337]; n_ = np.zeros_like(m); n_[54:86, 0:22] = 1; m |= cv2.dilate(((q.min(2) > 186) & (n_ > 0)).astype(np.uint8), np.ones((3, 3), np.uint8), iterations=2) & n_ & ~bg; rim = (m > 0) & (cv2.dilate(bg.astype(np.uint8), np.ones((3, 3), np.uint8)) > 0); rim[:, :320] = 0; m[rim] = 0; q[rim] = (160, 181, 158); f = q.astype(np.float32); ok = ((~bg) & (m == 0)).astype(np.float32); v = np.where(m[..., None] > 0, 0, f); W_ = ok.copy()
for _ in range(1500):                                                                    # soft membrane over the hole, the grey between the patches does not count
    a_ = cv2.blur(v * W_[..., None], (3, 3)); b_ = cv2.blur(W_, (3, 3)); n_ = np.where(b_ > 1e-6, 1, 0); v = np.where(m[..., None] > 0, a_ / np.maximum(b_, 1e-6)[..., None], f); W_ = np.where(m > 0, n_, ok).astype(np.float32)
q = np.where(m[..., None] > 0, np.clip(v + np.random.default_rng(2).normal(0, 2.2, m.shape + (1,)), 0, 255), f).astype(np.uint8); cv2.imwrite(R + "house/bin_a.png", q); g = q
cv2.imwrite(R + "../checks/HOUSE/bintex.jpg", np.hstack([cv2.resize(b, (800, 800)), cv2.resize(g, (800, 800))]))
