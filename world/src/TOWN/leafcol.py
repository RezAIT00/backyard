"""the plant scans' colour files are far too dark (FLORA measured it): linear = value^1.3 x gain, a leaf gets .10 green, a little blue; blossoms keep their own gain. Writes assets/town/msp_NAME.jpg for props.msplant (Blender has no PIL). python leafcol.py NAME..."""
import sys, glob, numpy as np; from PIL import Image
R = "C:/Backyard/assets/"
for name in sys.argv[1:]:
    g = lambda q: next(p for p in glob.glob(f"{R}ms/{name}/*_{q}.jpg") if "Billboard" not in p); v = (np.asarray(Image.open(g("BaseColor")).convert("RGB"), "f4") / 255) ** 1.3; o = np.asarray(Image.open(g("Opacity")).convert("RGB").resize((v.shape[1], v.shape[0])), "f4")[..., 0] > 200; leaf = o & (v[..., 1] > v[..., 2])
    k = .10 / float(v[..., 1][leaf].mean()); fl = np.clip((v[..., 2] - v[..., 1]) / .1, 0, 1)[..., None]; v = v * (k * (1 - fl) + min(k, 1.25) * fl) * [.92, 1, 1]; v[..., 2] += .2 * np.minimum(v[..., 1], .15) * (1 - fl[..., 0]); v += .30 * fl * (v.mean(-1, keepdims=True) - v); v = np.clip(v, 0, 1)
    print("LEAF", name, "gain", round(k, 2), "leaf", v[leaf].mean(0).round(3), "blossom", v[o & (fl[..., 0] > .8)].mean(0).round(3) if (fl[..., 0] > .8).any() else None); Image.fromarray((np.where(v < .0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - .055) * 255 + .5).astype("u1")).save(f"{R}town/msp_{name}.jpg", quality=95)
