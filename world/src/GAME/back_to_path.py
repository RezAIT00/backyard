"""back_to_path.py    writes back_to_path.json: from many spots of the house and the garden "Back to the path" (hold R); feet must be on the floor (z near 0) and the picture must come back"""
import json
H = "C:/Backyard"; C = []; t = 1.0; C.append(dict(t=t, key="Enter")); t += 4
P = [("backdoor", -1.77, -.45, 0), ("doorline", 0, -.7, 0), ("outside", .9, .6, -.1), ("frontdoor", 1.2, -8.6, 0), ("front_out", 1.2, -9.9, -.1), ("sidegate", -6.4, -1.9, -.2), ("hall", .2, -7.2, 0), ("lawn", 5, 9, -.2), ("street", 12, -23, -.27), ("kitchen", 3.1, -1.5, 0)]
for n, x, y, z in P:
    C += [dict(t=round(t, 2), place=[x, y, z, 90]), dict(t=round(t + .8, 2), key="R", hold=1.0, say=n + " before"), dict(t=round(t + 3.2, 2), shot=n + "_a.png", say=n + " after"), dict(t=round(t + 5, 2), shot=n + "_b.png", say=n + " end")]; t += 5.6
json.dump(dict(out=H + "/checks/GAME/topath", cues=C), open(H + "/world/src/GAME/back_to_path.json", "w"), indent=0); print(len(C), "cues", round(t), "s")
