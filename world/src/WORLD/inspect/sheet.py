"""sheet.py FOLDER PATCH [n0 n1]    four finding pictures per sheet (middle 960x700 of each, the finding sits in the centre), captioned from the finding lists. Into FOLDER/s/"""
import sys, cv2, numpy as np, os, glob, json
d, patch = sys.argv[1:3]; O = os.path.dirname(os.path.abspath(d)); KD = dict(f="float", z="zfight", p="poke", h="holes"); L = {k: json.load(open(f"{O}/{patch}_{v}.json")) for k, v in KD.items() if os.path.exists(f"{O}/{patch}_{v}.json")}
F = sorted(f for e in ("jpg", "png") for f in glob.glob(d + "/*." + e) if "_warm" not in f); a, b = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (0, len(F)); os.makedirs(d + "/s", exist_ok=True)
def cell(f):
    n = os.path.basename(f)[:-4]; im = cv2.imread(f); h, w = im.shape[:2]; s = 1600 / w; im = cv2.resize(im, (1600, round(h * s)), interpolation=cv2.INTER_AREA) if abs(s - 1) > .01 else im; h, w = im.shape[:2]; c = im[h // 2 - 350:h // 2 + 350, w // 2 - 480:w // 2 + 480].copy()
    for p, q in (((480, 0), (480, 22)), ((480, 699), (480, 678)), ((0, 350), (22, 350)), ((959, 350), (938, 350))): cv2.line(c, p, q, (0, 0, 255), 3)
    r = L.get(n[0], [])[int(n[1:])] if n[1:].isdigit() and int(n[1:]) < len(L.get(n[0], [])) else None; t = [n] if r is None else [f"{n} {r['kind']} {r['gap'] * 1000:.1f}mm at {r['at'][0]:.2f} {r['at'][1]:.2f} {r['at'][2]:.2f} size {r['size'][0]:.2f} {r['size'][1]:.2f} {r['size'][2]:.2f}", f"{r['a'].split(':')[-1]} / {r['b'].split(':')[-1]} [{r.get('mat', '')}]"]
    for i, x in enumerate(t): cv2.putText(c, x[:95], (30, 26 + 24 * i), 0, .62, (0, 0, 0), 4, cv2.LINE_AA); cv2.putText(c, x[:95], (30, 26 + 24 * i), 0, .62, (0, 255, 255), 1, cv2.LINE_AA)
    return c
for i in range(a, b, 4):
    C = [cell(f) for f in F[i:i + 4]]; C += [np.zeros_like(C[0])] * (4 - len(C)); cv2.imwrite(f"{d}/s/{i:03d}.jpg", np.vstack([np.hstack(C[:2]), np.hstack(C[2:])]), [1, 90])
