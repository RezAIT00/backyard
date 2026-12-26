"""ba.py PATCH NAME   before (book) and after (inspect/NAME/n012) side by side, three numbers per sheet: inspect/NAME/s/ba0.jpg"""
import sys, cv2, glob, os, json, numpy as np
R = "C:/Backyard/"; p, n = sys.argv[1:3]; d = f"{R}checks/WORLD/inspect/{n}"; L = {x["n"]: x for x in json.load(open(f"{R}checks/WORLD/inspect/book_{p}.json", encoding="utf-8"))}; os.makedirs(d + "/s", exist_ok=True); C = []
for f in sorted(glob.glob(d + "/n[0-9]*.*")):
    k = int(os.path.basename(f)[1:4]); a, b = cv2.imread(f"{R}board/faults/{L[k]['pic']}"), cv2.imread(f); a, b = (cv2.resize(i, (960, 540), interpolation=cv2.INTER_AREA) for i in (a, b)); cv2.putText(a, f"{k} {L[k]['owner']} before", (8, 24), 0, .7, (0, 255, 255), 2); cv2.putText(b, f"{k} now", (8, 24), 0, .7, (0, 255, 255), 2); C.append(np.hstack([a, b]))
for i in range(0, len(C), 3): cv2.imwrite(f"{d}/s/ba{i // 3}.jpg", np.vstack(C[i:i + 3]), [1, 90]); print(f"{d}/s/ba{i // 3}.jpg")
