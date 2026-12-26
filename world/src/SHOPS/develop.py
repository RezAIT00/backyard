"""Cycles EXR -> picture as the film's eye sees it, eyes settled and inside colour adaptation measured from the picture's own light.  python develop.py a.exr b.exr ...  -> a.jpg"""
import os, sys, math; H = os.path.dirname(os.path.abspath(__file__)); os.environ["BACKYARD_CORE"] = os.path.expanduser("~/demos/backyard-pov/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/core"); sys.path.insert(0, H + "/post")
import numpy as np, cv2, eye, adapt, exrio, json
from concurrent.futures import ThreadPoolExecutor
def one(a):
    p, rgb = a; hf = float(json.load(open(p[:-4] + ".json"))["hfov"]) if os.path.exists(p[:-4] + ".json") else 78.; ins = os.path.exists(p[:-4] + ".json") and json.load(open(p[:-4] + ".json")).get("inside", 1)
    s = adapt.still_state(rgb, hf); m = np.minimum(rgb, 1.0 * np.exp(np.log(eye.lum(rgb.astype(np.float32)) + 1e-4).mean()) * 8).reshape(-1, 3).mean(0); g = m / float(eye.LUMA @ m); s["tint"] = np.array(g) ** .75 if ins else None; y = eye.finish(rgb, s); cv2.imwrite(p[:-4] + ".jpg", np.clip(np.rint(y[:, :, ::-1] * 255), 0, 255).astype(np.uint8), [1, 93]); print(os.path.basename(p), "ev %.2f" % s["ev"], "tint", np.round(g, 2))
adapt.track(); f = sys.argv[1:]
for i in range(0, len(f), 3):
    with ThreadPoolExecutor(3) as ex: list(ex.map(one, [(p, exrio.read(p)[0].copy()) for p in f[i:i + 3]]))
