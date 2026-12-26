"""EXR of look.py -> jpg through the film's eye.   python see.py [ev=-2.6] NAME ..   ev= forces the exposure, else the eye chooses"""
import sys; P = "C:/Backyard/source-repo/prompts/backyard-pov/generations/opus-5.6-claude-code-team/source/post"; sys.path.insert(0, P)
import numpy as np, cv2, eye, adapt, exrio; exrio.BPY = "C:/Users/you/AppData/Local/Programs/Blender/blender-5.2.1-windows-x64/5.2/python/bin/python.exe"; D = "C:/Backyard/checks/CREEK/look/"; ev = next((float(a[3:]) for a in sys.argv if a.startswith("ev=")), None)
for n in [a for a in sys.argv[1:] if "=" not in a]:
    rgb = exrio.read(D + n + ".exr")[0]; st = adapt.still_state(rgb, 70.0, ev, None, 1, 0.0, True); y = eye.finish(rgb, st); y = y[0] if isinstance(y, tuple) else y; cv2.imencode(".jpg", np.clip(np.rint(y[:, :, ::-1] * 255), 0, 255).astype(np.uint8), [1, 94])[1].tofile(D + n + ".jpg"); print("see", n, "ev", round(st["ev"], 2), "mean", np.round(rgb.reshape(-1, 3).mean(0), 2))
