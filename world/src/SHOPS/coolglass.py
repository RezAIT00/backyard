"""tex/coolglass.png: what hands and cloths leave on the glass of cooler doors. Four different doors (.61 x 1.62 m) side by side; seen from the front, handle on the right.
Uses TOWN's painter of old shop glass (TOWN/hero/glass_tex.py) with my sizes: hands at the handle of a cooler (1.0 m above the lower edge), no rain indoors, breath of the cold along the bottom.   python coolglass.py"""
import cv2, numpy as np
R = "C:/Backyard/"; s = open(R + "world/src/TOWN/hero/glass_tex.py", encoding="utf-8").read(); s = s[:s.rindex("cv2.imwrite(")]      # only its functions, writes nothing there
for a, b in (("rg.normal(.26, .15) % H", "rg.normal(.98, .17) % H"), ("((Y - .22) / .16)", "((Y - .98) / .22)"), ("((Y - .27) / .17)", "((Y - .98) / .24)")): assert a in s, a; s = s.replace(a, b)
i = s.index("    A = np.clip(np.dstack([R, G, B]), 0, 1)"); s = s[:i] + "    return R, G, n1, n2, X, Y\n"; ns = {}; exec(s, ns); out = []
for k, seed in enumerate((21, 34, 55, 89)):
    D, G, n1, n2, X, Y = ns["make"]("x", seed, .61, 1.62, True); fog = .30 * np.exp(-Y / (.10 + .05 * np.clip(n1, -1, 1.5))) * np.clip(.8 + .4 * n2, 0, 2); A = np.clip(np.dstack([D * .8, G * 1.1, fog]), 0, 1); out.append(cv2.resize(A.astype(np.float32), (1024, 2048), interpolation=cv2.INTER_AREA))
A = np.hstack(out); A = np.where(A <= .0031308, A * 12.92, 1.055 * A ** (1 / 2.4) - .055); cv2.imwrite(R + "world/src/SHOPS/tex/coolglass.png", (A[..., ::-1] * 255 + .5).astype(np.uint8), [16, 3]); cv2.imwrite(R + "checks/SHOPS/z_cg.jpg", cv2.resize((A[..., ::-1] * 255).astype(np.uint8), (1400, 700), interpolation=cv2.INTER_AREA))
