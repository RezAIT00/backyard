import sys, glob, os, numpy as np; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from rayview import picture, tris; from PIL import Image, ImageDraw
R = "C:/Backyard"; L = sys.argv[1:] or [os.path.basename(p)[:-4] for p in sorted(glob.glob(R + "/assets/creek/feet/*.npz"))]; W = 400; S = Image.new("RGB", (W * 5, W * 2 * ((len(L) + 4) // 5)))
for i, k in enumerate(L):
    q = np.load(f"{R}/assets/creek/feet/{k}.npz"); P, C = q["P"].astype(float), q["C"].astype(float); F = tris(*P.shape[:2]); V = P.reshape(-1, 3); C = C.reshape(-1, 3)
    for j, a in enumerate((.4, 2.9)): im = Image.fromarray(picture(V, F, C, (9 * np.cos(a), 9 * np.sin(a), 4.2), (0, 0, 1.3), (W, W), 48)); ImageDraw.Draw(im).text((6, 6), k, fill=(255, 0, 0)); S.paste(im, (i % 5 * W, (i // 5 * 2 + j) * W))
S.save(R + "/checks/CREEK/crops/feet_grid.jpg", quality=90)
